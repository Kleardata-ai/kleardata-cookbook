/** Send one bounded public API request for a cookbook recipe. */
import { readFile } from 'node:fs/promises';
import { parseArgs } from 'node:util';

const CONTRACTS = {
  search: ['/v2/native/social/xhs/notes/search', 'social.xhs.note.search.v2', 'query'],
  detail: ['/v2/native/social/xhs/notes/detail', 'social.xhs.note.detail.v2', 'note_id'],
  comments: ['/v1/native/social/xhs/notes/comments', 'social.xhs.note.comments', 'note_id'],
  douyin_search: ['/v1/native/social/douyin/videos/search', 'social.douyin.video.search', 'keyword'],
  douyin_detail: ['/v1/native/social/douyin/videos/detail', 'social.douyin.video.detail', 'video_id'],
};
const ORIGINS = new Set(['https://api.kleardata.ai', 'https://api.kleardata.ai']);

export async function run(operation, args = process.argv.slice(2)) {
  const [path, apiName, field] = CONTRACTS[operation];
  let baseUrl, apiKey, key, body;
  try {
    const { values } = parseArgs({
      args,
      options: {
        input: { type: 'string' },
        'idempotency-key': { type: 'string' },
        help: { type: 'boolean', short: 'h' },
      },
    });
    if (values.help) {
      console.log('Use the task entrypoint with --input request.json --idempotency-key <original-key>');
      return 0;
    }
    baseUrl = (process.env.KLEARDATA_BASE_URL ?? 'https://api.kleardata.ai').replace(/\/+$/, '');
    apiKey = (process.env.KLEARDATA_API_KEY ?? '').trim();
    key = values['idempotency-key'] ?? '';
    if (!ORIGINS.has(baseUrl) || !apiKey || !key.trim() || key.length > 128
        || /[^\x20-\x7e]/.test(apiKey + key) || !values.input) {
      throw new Error('Invalid configuration');
    }
    body = JSON.parse(await readFile(values.input, 'utf8'));
    if (!body || Array.isArray(body) || typeof body !== 'object'
        || !body.input || Array.isArray(body.input) || typeof body.input !== 'object'
        || !Number.isSafeInteger(body.max_credits) || body.max_credits < 0 || body.max_credits > 1_000_000_000) {
      throw new Error('Invalid request');
    }
    const value = body.input[field];
    if (typeof value !== 'string' || !value.trim() || value.trim().startsWith('REPLACE_WITH_')
        || (operation === 'search' && [...value].length > 200)) {
      throw new Error('Invalid required input');
    }
    if ((operation === 'douyin_search' && [...value].length > 100)
        || (field === 'video_id' && !/^[A-Za-z0-9_-]{1,64}$/.test(value))) {
      throw new Error('Use a valid keyword or exact video ID');
    }
  } catch {
    console.error('Invalid request or configuration; check input, budget, origin and credentials.');
    return 1;
  }

  let response, text;
  try {
    response = await fetch(baseUrl + path, {
      method: 'POST',
      redirect: 'manual',
      signal: AbortSignal.timeout(130_000),
      headers: {
        Authorization: 'Bearer ' + apiKey,
        'Idempotency-Key': key,
        Accept: 'application/json',
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    });
    // Reading the body shares the request deadline; receiving headers is not completion.
    text = await response.text();
  } catch {
    console.error('Outcome unknown: keep the original request and idempotency key. Check the original job before another paid request.');
    return 2;
  }
  process.stdout.write(text + '\n');
  if (response.status === 202) {
    console.error('Job pending: read the original result using status_url. Do not submit a new job.');
    return 2;
  }
  if (response.status !== 200) {
    console.error('HTTP ' + response.status + ': read error.code, hint and next_action before acting. No automatic retry was made.');
    return 1;
  }
  let payload;
  try {
    payload = JSON.parse(text);
  } catch {
    console.error('Invalid JSON response: outcome unconfirmed. Keep the original key and contact support.');
    return 2;
  }
  const meta = payload?.meta;
  if (!meta || typeof meta !== 'object' || Array.isArray(meta)
      || meta.api_name !== apiName || !Object.hasOwn(payload, 'data')
      || typeof meta.request_id !== 'string' || !meta.request_id
      || !Number.isSafeInteger(meta.credits_charged)
      || meta.credits_charged < 0 || meta.credits_charged > body.max_credits) {
    console.error('Response identity, structure or charge could not be verified. Keep the original key and saved response.');
    return 2;
  }
  return 0;
}
