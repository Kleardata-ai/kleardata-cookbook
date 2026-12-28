import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

for (const operation of ['search', 'detail', 'comments']) {
  const recipe = 'note_' + operation;
  const root = new URL('../examples/xiaohongshu/' + recipe + '/', import.meta.url);
  const { main } = await import(new URL('nodejs/main.mjs', root));
  for (const kind of ['success', 'wrong-operation', 'missing-input', 'placeholder', 'over-budget', 'budget-limit', 'stale-version', 'unicode-query-limit']) {
    if (kind === 'unicode-query-limit' && operation !== 'search') continue;
    test(operation + ' entrypoint: ' + kind, async t => {
      const directory = await mkdtemp(join(tmpdir(), 'kleardata-recipe-'));
      t.after(() => rm(directory, { recursive: true, force: true }));
      const previous = { KLEARDATA_API_KEY: process.env.KLEARDATA_API_KEY, KLEARDATA_BASE_URL: process.env.KLEARDATA_BASE_URL };
      Object.assign(process.env, { KLEARDATA_API_KEY: 'synthetic-key', KLEARDATA_BASE_URL: 'https://api.kleardata.ai' });
      t.after(() => {
        for (const [key, value] of Object.entries(previous)) {
          if (value === undefined) delete process.env[key];
          else process.env[key] = value;
        }
      });
      const body = JSON.parse(await readFile(new URL('request.example.json', root)));
      const field = operation === 'search' ? 'query' : 'note_id';
      body.input[field] = operation === 'search' ? 'coffee' : 'synthetic-note-1';
      if (kind === 'missing-input') delete body.input[field];
      if (kind === 'placeholder') body.input[field] = 'REPLACE_WITH_YOUR_INPUT';
      if (kind === 'unicode-query-limit') body.input.query = '📝'.repeat(201);
      if (kind === 'budget-limit') body.max_credits = 1_000_000_001;
      const payload = JSON.parse(await readFile(new URL('response.example.json', root)));
      if (kind === 'stale-version') payload.meta.api_name = 'social.xhs.note.' + operation + (operation === 'comments' ? '.v2' : '');
      if (kind === 'wrong-operation') payload.meta.api_name = 'another.operation';
      if (kind === 'over-budget') payload.meta.credits_charged = body.max_credits + 1;
      const path = join(directory, 'request.json');
      await writeFile(path, JSON.stringify(body));
      let output = '';
      t.mock.method(process.stdout, 'write', text => { output += text; return true; });
      t.mock.method(process.stderr, 'write', () => true);
      const calls = [];
      t.mock.method(globalThis, 'fetch', async (...args) => {
        calls.push(args);
        return new Response(JSON.stringify(payload));
      });

      const result = await main(['--input', path, '--idempotency-key', 'original-' + operation]);

      const localRejection = ['missing-input', 'placeholder', 'budget-limit', 'unicode-query-limit'].includes(kind);
      assert.equal(result, localRejection ? 1 : kind === 'success' ? 0 : 2);
      assert.equal(calls.length, localRejection ? 0 : 1);
      if (calls.length) {
        assert.equal(calls[0][0], 'https://api.kleardata.ai' + (operation === 'comments' ? '/v1/native/social/xhs/notes/comments' : '/v2/native/social/xhs/notes/' + operation));
        assert.equal(calls[0][1].headers['Idempotency-Key'], 'original-' + operation);
        assert.deepEqual(JSON.parse(calls[0][1].body), body);
        assert.deepEqual(JSON.parse(output), payload);
      }
    });
  }
}
