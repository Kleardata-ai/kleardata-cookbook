/** Request one page of Xiaohongshu comments without automatic retries. */
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { fileURLToPath } from 'node:url';

const API_NAME = 'social.xhs.note.comments';
const API_PATH = '/v1/native/social/xhs/notes/comments';
const ORIGINS = new Set(['https://api.kleardata.ai', 'https://api.kleardata.ai']);

export async function main(args = process.argv.slice(2)) {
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
      console.log('node nodejs/main.mjs --input request.json --idempotency-key <original-key>');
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
        || !Number.isSafeInteger(body.max_credits) || body.max_credits < 0
        || typeof body.input.note_id !== 'string' || !body.input.note_id.trim()
        || body.input.note_id.trim() === 'REPLACE_WITH_YOUR_NOTE_ID') {
      throw new Error('Invalid request');
    }
  } catch {
    console.error('Invalid request or configuration; check input, budget, origin and credentials.');
    return 1;
  }

  let response, text;
  try {
    response = await fetch(baseUrl + API_PATH, {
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
      || meta.api_name !== API_NAME || !Object.hasOwn(payload, 'data')
      || typeof meta.request_id !== 'string' || !meta.request_id
      || !Number.isSafeInteger(meta.credits_charged)
      || meta.credits_charged < 0 || meta.credits_charged > body.max_credits) {
    console.error('Response identity, structure or charge could not be verified. Keep the original key and saved response.');
    return 2;
  }
  return 0;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exitCode = await main();
}
