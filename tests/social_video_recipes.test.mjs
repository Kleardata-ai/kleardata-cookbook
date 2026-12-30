import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

const specs = [
  ['kuaishou', 'video_search', 'kuaishou_search', '/v1/native/social/kuaishou/videos/search', 'social.kuaishou.video.search', 'keyword', 24],
  ['kuaishou', 'video_detail', 'kuaishou_detail', '/v2/native/social/kuaishou/videos/detail', 'social.kuaishou.video.detail.v2', 'photo_id', 8],
  ['wechat_channels', 'video_search', 'channels_search', '/v1/native/social/wechat-channels/videos/search', 'social.wechat_channels.video.search', 'keyword', 17],
  ['wechat_channels', 'video_detail', 'channels_detail', '/v1/native/social/wechat-channels/videos/detail', 'social.wechat_channels.video.detail', 'object_id', 17],
];
const baseline = {
  kuaishou_search: { keyword: '合成话题' },
  kuaishou_detail: { photo_id: '9000001' },
  channels_search: { username: 'v2_0123456789abcdef@finder', keyword: '合成话题', raw: false },
  channels_detail: { object_id: '9000000000000000001', raw: false },
};
const inputs = JSON.parse(await readFile(new URL('./fixtures/social_video_inputs.json', import.meta.url)));

async function invoke(t, spec, input, kind = 'success') {
  const [domain, recipe, , path, apiName, , cap] = spec;
  const root = new URL('../examples/' + domain + '/' + recipe + '/', import.meta.url);
  const { main } = await import(new URL('nodejs/main.mjs', root));
  const directory = await mkdtemp(join(tmpdir(), 'cookbook-social-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  for (const [key, value] of Object.entries({ KLEARDATA_API_KEY: 'synthetic-key', KLEARDATA_BASE_URL: 'https://api.kleardata.ai' })) {
    const previous = process.env[key]; process.env[key] = value;
    t.after(() => { if (previous === undefined) delete process.env[key]; else process.env[key] = previous; });
  }
  const body = { input, max_credits: cap };
  const request = join(directory, 'request.json'); await writeFile(request, JSON.stringify(body));
  const payload = JSON.parse(await readFile(new URL('response.example.json', root)));
  if (kind === 'empty') payload.data.data[domain === 'kuaishou' ? 'mixFeeds' : 'items'] = [];
  if (kind === 'wrong-operation') payload.meta.api_name = 'social.douyin.video.search';
  if (kind === 'over-budget') payload.meta.credits_charged = cap + 1;
  if (kind === 'unknown-fields') payload.data.synthetic_extra = { values: [null, { text: '保持原样' }], url: 'https://example.invalid/?a=1&signature=synthetic%2Bvalue' };
  if (kind === 'continuation') payload.meta.next_input = { ...input, cursor: 'synthetic-next' };
  let raw = JSON.stringify(payload);
  if (kind === 'large-id') raw = raw.replaceAll('9000001', '9007199254740993123');
  let stdout = '', stderr = '';
  t.mock.method(process.stdout, 'write', value => { stdout += value; return true; });
  t.mock.method(process.stderr, 'write', value => { stderr += value; return true; });
  const calls = [];
  t.mock.method(globalThis, 'fetch', async (...args) => {
    calls.push(args);
    if (kind === 'transport') throw new Error('must not expose synthetic-key');
    if (kind === 'bad-json') return new Response('not-json');
    return new Response(raw, { status: { pending: 202, rejected: 403, redirect: 307 }[kind] ?? 200 });
  });
  const result = await main(['--input', request, '--idempotency-key', 'original-social-key']);
  assert.ok(!(stdout + stderr).includes('synthetic-key'));
  if (calls.length) {
    assert.equal(calls.length, 1);
    assert.equal(calls[0][0], 'https://api.kleardata.ai' + path);
    assert.equal(calls[0][1].method, 'POST');
    assert.equal(calls[0][1].headers['Idempotency-Key'], 'original-social-key');
    assert.equal(calls[0][1].redirect, 'manual');
    assert.deepEqual(JSON.parse(calls[0][1].body), body);
  }
  if (result === 0) {
    assert.equal(JSON.parse(stdout).meta.api_name, apiName);
    assert.equal(stdout, raw + '\n');
    if (kind === 'large-id') assert.ok(stdout.includes('9007199254740993123'));
  }
  return { result, calls };
}
for (const spec of specs) {
  for (const kind of ['success', 'empty', 'continuation', 'missing', 'placeholder', 'wrong-operation', 'over-budget', 'pending', 'rejected', 'redirect', 'transport', 'bad-json', 'unknown-fields', 'large-id']) {
    if (spec[1] === 'video_detail' && ['empty', 'continuation'].includes(kind)) continue;
    if (spec[0] !== 'kuaishou' && kind === 'large-id') continue;
    test(spec[2] + ': ' + kind, async t => {
      const input = { ...baseline[spec[2]] };
      if (kind === 'missing') delete input[spec[5]];
      if (kind === 'placeholder') input[spec[5]] = 'REPLACE_WITH_YOUR_INPUT';
      if (kind === 'continuation') input.cursor = 'synthetic-opaque';
      const { result, calls } = await invoke(t, spec, input, kind);
      const local = ['missing', 'placeholder'].includes(kind);
      const success = ['success', 'empty', 'continuation', 'unknown-fields', 'large-id'].includes(kind);
      assert.equal(result, local || ['rejected', 'redirect'].includes(kind) ? 1 : success ? 0 : 2);
      assert.equal(calls.length, local ? 0 : 1);
    });
  }
}
for (const item of inputs) {
  test(item.operation + ': ' + item.name, async t => {
    const spec = specs.find(spec => spec[2] === item.operation);
    const { result, calls } = await invoke(t, spec, item.input);
    assert.equal(result, item.valid ? 0 : 1);
    assert.equal(calls.length, item.valid ? 1 : 0);
  });
}
