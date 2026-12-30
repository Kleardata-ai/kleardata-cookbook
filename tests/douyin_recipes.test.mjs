import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

for (const [recipe, path, field, cap] of [
  ['video_search', '/v1/native/social/douyin/videos/search', 'keyword', 17],
  ['video_detail', '/v1/native/social/douyin/videos/detail', 'video_id', 8],
]) {
  const root = new URL('../examples/douyin/' + recipe + '/', import.meta.url);
  const { main } = await import(new URL('nodejs/main.mjs', root));
  for (const kind of ['success', 'empty', 'continuation', 'missing', 'placeholder', 'invalid', 'wrong-operation', 'over-budget', 'pending', 'rejected', 'redirect', 'transport', 'bad-json', 'unknown-fields', 'limit', 'over-limit']) {
    if (recipe === 'video_detail' && ['empty', 'continuation'].includes(kind)) continue;
    test(recipe + ' entrypoint: ' + kind, async t => {
      const directory = await mkdtemp(join(tmpdir(), 'kleardata-douyin-'));
      t.after(() => rm(directory, { recursive: true, force: true }));
      for (const [key, value] of Object.entries({ KLEARDATA_API_KEY: 'synthetic-key', KLEARDATA_BASE_URL: 'https://api.kleardata.ai' })) {
        const previous = process.env[key]; process.env[key] = value;
        t.after(() => { if (previous === undefined) delete process.env[key]; else process.env[key] = previous; });
      }
      const body = JSON.parse(await readFile(new URL('request.example.json', root)));
      body.input[field] = field === 'keyword' ? '扫地机器人' : 'synthetic-video-1';
      if (kind === 'missing') delete body.input[field];
      if (kind === 'placeholder') body.input[field] = 'REPLACE_WITH_YOUR_INPUT';
      if (kind === 'invalid') body.input[field] = field === 'keyword' ? '📝'.repeat(101) : 'https://example.invalid/video/1';
      if (kind === 'limit') body.input[field] = field === 'keyword' ? '📝'.repeat(100) : 'a'.repeat(64);
      if (kind === 'over-limit') body.input[field] = field === 'keyword' ? '📝'.repeat(101) : 'a'.repeat(65);
      if (kind === 'continuation') Object.assign(body.input, { cursor: 'synthetic-opaque', search_id: 'synthetic-search', backtrace: 'synthetic-backtrace', sort_type: '0' });
      const payload = JSON.parse(await readFile(new URL('response.example.json', root)));
      if (kind === 'empty') payload.data.data.aweme_list = [];
      if (kind === 'wrong-operation') payload.meta.api_name = 'social.xhs.note.search.v2';
      if (kind === 'over-budget') payload.meta.credits_charged = cap + 1;
      if (kind === 'unknown-fields') payload.data.synthetic_extra = { nested: [null, { value: '保留原文' }], url: 'https://example.invalid/?a=1&signature=synthetic%2Bvalue' };
      if (kind === 'continuation') payload.meta.next_input = { ...body.input, cursor: 'synthetic-next' };
      const input = join(directory, 'request.json'); await writeFile(input, JSON.stringify(body));
      let stdout = '', stderr = '';
      t.mock.method(process.stdout, 'write', value => { stdout += value; return true; });
      t.mock.method(process.stderr, 'write', value => { stderr += value; return true; });
      const calls = [];
      t.mock.method(globalThis, 'fetch', async (...args) => {
        calls.push(args);
        if (kind === 'transport') throw new Error('must not disclose synthetic-key');
        if (kind === 'bad-json') return new Response('not-json');
        return new Response(JSON.stringify(payload), { status: { pending: 202, rejected: 403, redirect: 307 }[kind] ?? 200 });
      });
      const result = await main(['--input', input, '--idempotency-key', 'original-video-key']);
      const local = ['missing', 'placeholder', 'invalid', 'over-limit'].includes(kind);
      const success = ['success', 'empty', 'continuation', 'unknown-fields', 'limit'].includes(kind);
      assert.equal(result, local || ['rejected', 'redirect'].includes(kind) ? 1 : success ? 0 : 2);
      assert.equal(calls.length, local ? 0 : 1);
      assert.ok(!(stdout + stderr).includes('synthetic-key'));
      if (calls.length) {
        assert.equal(calls[0][0], 'https://api.kleardata.ai' + path);
        assert.equal(calls[0][1].method, 'POST');
        assert.equal(calls[0][1].headers['Idempotency-Key'], 'original-video-key');
        assert.equal(calls[0][1].redirect, 'manual');
        assert.deepEqual(JSON.parse(calls[0][1].body), body);
      }
      if (success) {
        assert.equal(payload.meta.api_name, 'social.douyin.video.' + recipe.replace('video_', ''));
        assert.deepEqual(JSON.parse(stdout), payload);
      }
    });
  }
}
