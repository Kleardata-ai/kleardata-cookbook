import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { main } from '../examples/xiaohongshu/comment_replies/nodejs/main.mjs';

for (const kind of ['success', 'continuation', 'missing-note', 'missing-parent', 'placeholder-parent', 'wrong-version', 'wrong-operation', 'pending', 'rejected', 'transport']) {
  test('reply CLI: ' + kind, async t => {
    const directory = await mkdtemp(join(tmpdir(), 'kleardata-replies-'));
    t.after(() => rm(directory, { recursive: true, force: true }));
    for (const [key, value] of Object.entries({ KLEARDATA_API_KEY: 'synthetic-key', KLEARDATA_BASE_URL: 'https://api.kleardata.ai' })) {
      const before = process.env[key]; process.env[key] = value;
      t.after(() => { if (before === undefined) delete process.env[key]; else process.env[key] = before; });
    }
    const body = { input: { note_id: 'synthetic-note-1', comment_id: 'synthetic-parent-1' }, max_credits: 8 };
    if (kind === 'continuation') body.input.start = 'synthetic-opaque-next-start';
    if (kind === 'missing-note') delete body.input.note_id;
    if (kind === 'missing-parent') delete body.input.comment_id;
    if (kind === 'placeholder-parent') body.input.comment_id = 'REPLACE_WITH_YOUR_COMMENT_ID';
    const path = join(directory, 'request.json'); await writeFile(path, JSON.stringify(body));
    const payload = JSON.parse(await readFile(new URL('../examples/xiaohongshu/comment_replies/response.example.json', import.meta.url)));
    if (kind === 'wrong-version') payload.meta.api_name += '.v2';
    if (kind === 'wrong-operation') payload.meta.api_name = 'social.xhs.note.comments';
    let stdout = '', stderr = '';
    t.mock.method(process.stdout, 'write', value => { stdout += value; return true; });
    t.mock.method(process.stderr, 'write', value => { stderr += value; return true; });
    const calls = [];
    t.mock.method(globalThis, 'fetch', async (...args) => {
      calls.push(args);
      if (kind === 'transport') throw new Error('must not expose synthetic-key');
      return new Response(JSON.stringify(payload), { status: kind === 'pending' ? 202 : kind === 'rejected' ? 400 : 200 });
    });

    const result = await main(['--input', path, '--idempotency-key', 'original-reply-page']);

    const local = ['missing-note', 'missing-parent', 'placeholder-parent'].includes(kind);
    assert.equal(result, local || kind === 'rejected' ? 1 : ['success', 'continuation'].includes(kind) ? 0 : 2);
    assert.equal(calls.length, local ? 0 : 1);
    assert.ok(!(stdout + stderr).includes('synthetic-key'));
    if (calls.length) {
      assert.equal(calls[0][0], 'https://api.kleardata.ai/v1/native/social/xhs/comments/replies');
      assert.equal(calls[0][1].headers['Idempotency-Key'], 'original-reply-page');
      assert.deepEqual(JSON.parse(calls[0][1].body), body);
      assert.equal(calls[0][1].redirect, 'manual');
    }
    if (['success', 'continuation'].includes(kind)) assert.deepEqual(JSON.parse(stdout), payload);
  });
}
