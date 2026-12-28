import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { main } from '../examples/xiaohongshu/note_comments/nodejs/main.mjs';

const root = new URL('../examples/xiaohongshu/note_comments/', import.meta.url);
const request = JSON.parse(await readFile(new URL('request.example.json', root)));
const success = JSON.parse(await readFile(new URL('response.example.json', root)));
const httpCases = JSON.parse(await readFile(new URL('fixtures/note_comments_http_cases.json', import.meta.url)));

async function invocation(t) {
  const directory = await mkdtemp(join(tmpdir(), 'kleardata-node-test-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  for (const [name, value] of Object.entries({
    KLEARDATA_API_KEY: 'synthetic-key', KLEARDATA_BASE_URL: 'https://api.kleardata.ai',
  })) {
    const previous = process.env[name];
    process.env[name] = value;
    t.after(() => {
      if (previous === undefined) delete process.env[name];
      else process.env[name] = previous;
    });
  }
  const input = structuredClone(request);
  input.input.note_id = 'synthetic-note-1';
  const path = join(directory, 'request.json');
  await writeFile(path, JSON.stringify(input));
  const output = { stdout: '', stderr: '' };
  t.mock.method(process.stdout, 'write', text => { output.stdout += text; return true; });
  t.mock.method(process.stderr, 'write', text => { output.stderr += text; return true; });
  const calls = [];
  t.mock.method(globalThis, 'fetch', async (...args) => {
    calls.push(args);
    return new Response(JSON.stringify(success));
  });
  return { input, path, output, calls, args: ['--input', path, '--idempotency-key', 'synthetic-page-1'] };
}

for (const empty of [false, true]) {
  test('one page preserves request, complete response and valid empty pages: ' + empty, async t => {
    const state = await invocation(t);
    const payload = structuredClone(success);
    if (empty) payload.data.data.comments = [];
    t.mock.method(globalThis, 'fetch', async (...args) => {
      state.calls.push(args);
      return new Response(JSON.stringify(payload));
    });

    assert.equal(await main(state.args), 0);

    assert.deepEqual(JSON.parse(state.output.stdout), payload);
    assert.equal(state.output.stderr, '');
    assert.equal(state.calls.length, 1);
    const [url, options] = state.calls[0];
    assert.equal(url, 'https://api.kleardata.ai/v1/native/social/xhs/notes/comments');
    assert.equal(options.method, 'POST');
    assert.equal(options.redirect, 'manual');
    assert.ok(options.signal instanceof AbortSignal);
    assert.deepEqual(JSON.parse(options.body), state.input);
    assert.equal(options.headers.Authorization, 'Bearer synthetic-key');
    assert.equal(options.headers['Idempotency-Key'], 'synthetic-page-1');
  });
}

for (const { status, exit_code: expected } of httpCases) {
  test('HTTP ' + status + ' is observable without retry or redirect', async t => {
    const state = await invocation(t);
    const payload = { error: { code: 'synthetic-error' }, job_id: 'synthetic-job' };
    t.mock.method(globalThis, 'fetch', async (...args) => {
      state.calls.push(args);
      return new Response(JSON.stringify(payload), { status, headers: { Location: 'https://example.invalid/credential-trap' } });
    });

    assert.equal(await main(state.args), expected);

    assert.deepEqual(JSON.parse(state.output.stdout), payload);
    assert.equal(state.calls.length, 1);
    assert.equal(state.calls[0][1].redirect, 'manual');
    assert.ok(state.output.stderr);
    assert.ok(!state.output.stderr.includes('synthetic-key'));
  });
}

for (const stage of ['fetch', 'body']) {
  test('unknown outcome during ' + stage + ' preserves identity without retry', async t => {
    const state = await invocation(t);
    t.mock.method(globalThis, 'fetch', async (...args) => {
      state.calls.push(args);
      if (stage === 'fetch') throw new Error('must not expose synthetic-key');
      return { status: 200, text: async () => { throw new Error('must not expose synthetic-key'); } };
    });

    assert.equal(await main(state.args), 2);

    assert.equal(state.calls.length, 1);
    assert.equal(state.output.stdout, '');
    assert.match(state.output.stderr, /original request and idempotency key/);
    assert.ok(!state.output.stderr.includes('synthetic-key'));
  });
}

for (const broken of ['json', 'identity', 'budget', 'boolean-charge', 'missing-id']) {
  test('unverifiable success is rejected: ' + broken, async t => {
    const state = await invocation(t);
    const payload = structuredClone(success);
    if (broken === 'identity') payload.meta.api_name = 'another.operation';
    if (broken === 'budget') payload.meta.credits_charged = 9;
    if (broken === 'boolean-charge') payload.meta.credits_charged = true;
    if (broken === 'missing-id') delete payload.meta.request_id;
    t.mock.method(globalThis, 'fetch', async (...args) => {
      state.calls.push(args);
      return new Response(broken === 'json' ? 'not-json' : JSON.stringify(payload));
    });

    assert.equal(await main(state.args), 2);

    assert.equal(state.calls.length, 1);
    assert.ok(state.output.stderr);
  });
}

for (const invalid of ['origin', 'key', 'budget', 'placeholder', 'missing-note', 'empty-note', 'unicode-key', 'unicode-idempotency', 'control-key', 'control-idempotency', 'missing-file', 'json']) {
  test('invalid local input sends no request: ' + invalid, async t => {
    const state = await invocation(t);
    if (invalid === 'origin') process.env.KLEARDATA_BASE_URL = 'https://example.invalid';
    if (invalid === 'key') delete process.env.KLEARDATA_API_KEY;
    if (invalid === 'unicode-key') process.env.KLEARDATA_API_KEY = 'synthetic-凭据';
    if (invalid === 'unicode-idempotency') state.args[3] = 'synthetic-键';
    if (invalid === 'control-key') process.env.KLEARDATA_API_KEY = 'synthetic-\x01-key';
    if (invalid === 'control-idempotency') state.args[3] = 'synthetic-\x00-key';
    if (invalid === 'budget') state.input.max_credits = true;
    if (invalid === 'placeholder') state.input.input.note_id = 'REPLACE_WITH_YOUR_NOTE_ID';
    if (invalid === 'missing-note') delete state.input.input.note_id;
    if (invalid === 'empty-note') state.input.input.note_id = '  ';
    await writeFile(state.path, invalid === 'json' ? 'not-json' : JSON.stringify(state.input));
    if (invalid === 'missing-file') await rm(state.path);

    assert.equal(await main(state.args), 1);

    assert.equal(state.calls.length, 0);
    assert.match(state.output.stderr, /Invalid request or configuration/);
    assert.ok(!state.output.stderr.includes('synthetic-key'));
  });
}

test('complete next_input and arbitrary business data stay intact', async t => {
  const state = await invocation(t);
  state.input.input = { note_id: 'synthetic-note-1', cursor: 'opaque', sort: 'default' };
  await writeFile(state.path, JSON.stringify(state.input));
  const payload = structuredClone(success);
  payload.data = [{ complete_business_field: ['value', null, 3] }];
  t.mock.method(globalThis, 'fetch', async (...args) => {
    state.calls.push(args);
    return new Response(JSON.stringify(payload));
  });

  assert.equal(await main(state.args), 0);

  assert.deepEqual(JSON.parse(state.calls[0][1].body).input, state.input.input);
  assert.deepEqual(JSON.parse(state.output.stdout), payload);
  assert.equal(state.calls.length, 1);
});

test('default origin is KlearData and an explicit KlearData origin is preserved', async t => {
  const state = await invocation(t);
  delete process.env.KLEARDATA_BASE_URL;
  assert.equal(await main(state.args), 0);
  assert.equal(state.calls[0][0], 'https://api.kleardata.ai/v1/native/social/xhs/notes/comments');
  process.env.KLEARDATA_BASE_URL = 'https://api.kleardata.ai';
  assert.equal(await main(state.args), 0);
  assert.equal(state.calls[1][0], 'https://api.kleardata.ai/v1/native/social/xhs/notes/comments');
  assert.equal(state.calls.length, 2);
});

test('help is available without credentials or requests', async t => {
  const state = await invocation(t);
  delete process.env.KLEARDATA_API_KEY;
  assert.equal(await main(['--help']), 0);
  assert.match(state.output.stdout, /--idempotency-key/);
  assert.equal(state.calls.length, 0);
});
