import assert from 'node:assert/strict';
import { mkdtemp, readFile, writeFile, stat, readdir, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { authorizationScope, callbackResult, saveToken, refresh } from '../examples/authentication/oauth/nodejs/main.mjs';
import { readOAuthRecord, run } from '../examples/_shared/node_request.mjs';

const response = { token_type: 'Bearer', access_token: 'synthetic-access', refresh_token: 'synthetic-refresh', expires_in: 3600 };
for (const metadata of [
  { scopes_supported: ['account:read'] }, null, [], {}, { scopes_supported: 'account:read' },
  { scopes_supported: [] }, { scopes_supported: ['read', 'write'] }, { scopes_supported: [null] },
  ...['', 'read write', 'read\n', 'read"', 'read\\'].map(scope => ({ scopes_supported: [scope] })),
]) test('scope discovery accepts only one published permission: ' + JSON.stringify(metadata), async t => {
  const calls = [];
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    calls.push(url);
    assert.equal(options.method, 'GET');
    assert.equal(options.redirect, 'error');
    assert.equal(options.headers.Authorization, undefined);
    return new Response(JSON.stringify(metadata));
  });
  if (metadata?.scopes_supported?.[0] === 'account:read') assert.equal(await authorizationScope(), 'account:read');
  else await assert.rejects(authorizationScope());
  assert.deepEqual(calls, ['https://api.kleardata.ai/.well-known/oauth-authorization-server']);
});

async function setup(t) {
  const dir = await mkdtemp(join(tmpdir(), 'kleardata-auth-test-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const path = join(dir, 'oauth.json');
  await saveToken('synthetic-client', response, path);
  return { path, dir };
}
for (const [path, expected] of [
  ['/callback?state=s&code=c', { code: 'c', error: false }],
  ['/callback?state=s&error=access_denied', { code: '', error: true }],
  ['http://[', null], ['/wrong?state=s&code=c', null], ['/callback?state=wrong&code=c', null],
  ['/callback?state=s&state=s&code=c', null], ['/callback?state=s&code=c&code=c', null],
  ['/callback?state=s&code=', null], ['/callback?state=s&code=c&error=e', null],
  ['/callback?state=s&error=e&error=e', null],
]) test('callback rejects forgery and ambiguity: ' + path, () => {
  assert.deepEqual(callbackResult(path, 's'), expected);
});

test('rotation saves the complete pair with private permissions', async t => {
  const { path, dir } = await setup(t);
  const record = await saveToken('synthetic-client', { ...response, access_token: 'rotated-access', refresh_token: 'rotated-refresh' }, path);
  assert.deepEqual(await readOAuthRecord(path), record);
  assert.equal(record.refresh_token, 'rotated-refresh');
  assert.equal(record.access_token, 'rotated-access');
  assert.equal((await stat(path)).mode & 0o777, 0o600);
  assert.deepEqual(await readdir(dir), ['oauth.json']);
});
for (const data of [null, [], {}, { ...response, expires_in: true }, { ...response, access_token: 'bad\nheader' }]) {
  test('invalid token response cannot clobber the saved pair: ' + JSON.stringify(data), async t => {
    const { path } = await setup(t);
    const before = await readFile(path, 'utf8');
    await assert.rejects(saveToken('synthetic-client', data, path));
    assert.equal(await readFile(path, 'utf8'), before);
  });
}
for (const mode of ['valid', 'expired', 'foreign', 'malformed', 'conflict', '401']) {
  test('recipe uses OAuth without refresh or paid retry: ' + mode, async t => {
    const { path, dir } = await setup(t);
    const record = await readOAuthRecord(path);
    if (mode === 'expired') record.expires_at = 0;
    if (mode === 'foreign') record.api_origin = 'https://other.example.invalid';
    if (mode === 'malformed') record.access_token = 'bad\nheader';
    await writeFile(path, JSON.stringify(record));
    for (const [name, value] of Object.entries({
      KLEARDATA_OAUTH_TOKEN_FILE: path,
      KLEARDATA_API_KEY: mode === 'conflict' ? 'synthetic-key' : '',
      KLEARDATA_BASE_URL: 'https://api.kleardata.ai',
    })) {
      const previous = process.env[name];
      process.env[name] = value;
      t.after(() => { if (previous === undefined) delete process.env[name]; else process.env[name] = previous; });
    }
    const requestPath = join(dir, 'request.json');
    await writeFile(requestPath, JSON.stringify({ input: { note_id: 'synthetic-note' }, max_credits: 8 }));
    const calls = [], output = [];
    t.mock.method(process.stdout, 'write', text => { output.push(text); return true; });
    t.mock.method(process.stderr, 'write', () => true);
    t.mock.method(globalThis, 'fetch', async (...args) => {
      calls.push(args);
      return new Response(JSON.stringify({ data: [], meta: { api_name: 'social.xhs.note.comments', request_id: 'synthetic-id', credits_charged: 8 } }), { status: mode === '401' ? 401 : 200 });
    });
    assert.equal(await run('comments', ['--input', requestPath, '--idempotency-key', 'original-key']), mode === 'valid' ? 0 : 1);
    assert.equal(calls.length, ['valid', '401'].includes(mode) ? 1 : 0);
    if (calls.length) {
      assert.equal(calls[0][1].headers.Authorization, 'Bearer synthetic-access');
      assert.equal(calls[0][1].headers['Idempotency-Key'], 'original-key');
    }
    assert.ok(!output.join('').includes('synthetic-access'));
  });
}
test('refresh sends a single form request to KlearData and preserves failed credentials', async t => {
  const { path } = await setup(t);
  const before = await readFile(path, 'utf8');
  const calls = [];
  t.mock.method(globalThis, 'fetch', async (...args) => { calls.push(args); return new Response('{}', { status: 400 }); });
  await assert.rejects(refresh(await readOAuthRecord(path), path));
  assert.equal(calls.length, 1);
  assert.equal(calls[0][0], 'https://api.kleardata.ai/token');
  assert.equal(calls[0][1].redirect, 'error');
  assert.equal(calls[0][1].headers['Content-Type'], 'application/x-www-form-urlencoded');
  assert.equal(calls[0][1].body.get('resource'), 'https://api.kleardata.ai/mcp');
  assert.equal(calls[0][1].body.get('grant_type'), 'refresh_token');
  assert.equal(await readFile(path, 'utf8'), before);
});

for (const mode of ['expired', '401']) test('usage flow refreshes once and prints only balances: ' + mode, async t => {
  const { main } = await import('../examples/authentication/oauth/nodejs/main.mjs');
  const { path } = await setup(t);
  if (mode === 'expired') {
    const record = await readOAuthRecord(path); record.expires_at = 0;
    await writeFile(path, JSON.stringify(record));
  }
  const calls = [], output = [];
  let reads = 0;
  t.mock.method(console, 'log', text => output.push(text));
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    calls.push(url);
    if (url.endsWith('/token')) {
      assert.equal(options.body.get('refresh_token'), 'synthetic-refresh');
      return new Response(JSON.stringify({ ...response, access_token: 'rotated-access', refresh_token: 'rotated-refresh' }));
    }
    assert.equal(url, 'https://api.kleardata.ai/v1/usage');
    reads += 1;
    if (mode === '401' && reads === 1) return new Response('{}', { status: 401 });
    assert.equal(options.headers.Authorization, 'Bearer rotated-access');
    return new Response(JSON.stringify({ balance: 100, wallet_balance: 105, reserved_balance: 5, refund_holds: 0 }));
  });
  await main(path);
  assert.equal(calls.filter(url => url.endsWith('/token')).length, 1);
  assert.equal(reads, mode === '401' ? 2 : 1);
  assert.deepEqual(JSON.parse(output.join('')), { balance: 100, wallet_balance: 105, reserved_balance: 5, refund_holds: 0 });
  assert.ok(!output.join('').includes('access'));
  assert.equal((await readOAuthRecord(path)).refresh_token, 'rotated-refresh');
});
