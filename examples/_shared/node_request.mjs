/** Send one bounded public API request for a cookbook recipe. */
import { readFile } from 'node:fs/promises';
import { parseArgs } from 'node:util';

const CONTRACTS = {
  search: ['/v2/native/social/xhs/notes/search', 'social.xhs.note.search.v2', ['query']],
  detail: ['/v2/native/social/xhs/notes/detail', 'social.xhs.note.detail.v2', ['note_id']],
  comments: ['/v1/native/social/xhs/notes/comments', 'social.xhs.note.comments', ['note_id']],
  douyin_search: ['/v1/native/social/douyin/videos/search', 'social.douyin.video.search', ['keyword']],
  douyin_detail: ['/v1/native/social/douyin/videos/detail', 'social.douyin.video.detail', ['video_id']],
  kuaishou_search: ['/v1/native/social/kuaishou/videos/search', 'social.kuaishou.video.search', ['keyword']],
  kuaishou_detail: ['/v2/native/social/kuaishou/videos/detail', 'social.kuaishou.video.detail.v2', ['photo_id']],
  channels_search: ['/v1/native/social/wechat-channels/videos/search', 'social.wechat_channels.video.search', ['username', 'keyword']],
  channels_detail: ['/v1/native/social/wechat-channels/videos/detail', 'social.wechat_channels.video.detail', []],
};
export const PRODUCTION_ORIGIN = 'https://api.kleardata.ai';

export async function readOAuthRecord(path) {
  const record = JSON.parse(await readFile(path, 'utf8'));
  if (!record || Array.isArray(record) || record.api_origin !== PRODUCTION_ORIGIN
      || !['client_id', 'access_token', 'refresh_token'].every(field =>
        typeof record[field] === 'string' && record[field] && !/[^\x21-\x7e]/.test(record[field]))
      || typeof record.expires_at !== 'number' || !Number.isFinite(record.expires_at)) {
    throw new Error('Invalid KlearData OAuth record');
  }
  return record;
}

async function bearerToken() {
  const apiKey = (process.env.KLEARDATA_API_KEY ?? '').trim();
  const tokenFile = (process.env.KLEARDATA_OAUTH_TOKEN_FILE ?? '').trim();
  if (Boolean(apiKey) === Boolean(tokenFile)) throw new Error('Choose an API Key or OAuth token file');
  if (!tokenFile) return apiKey;
  const record = await readOAuthRecord(tokenFile);
  if (record.expires_at <= Date.now() / 1000 + 60) throw new Error('Run the OAuth quickstart before submitting');
  return record.access_token;
}

function validateChannelsInput(operation, input) {
  if (Object.hasOwn(input, 'raw') && typeof input.raw !== 'boolean') throw new Error('raw must be a JSON boolean');
  if (operation === 'channels_search') {
    if (input.username.length > 256 || !/^v2_[0-9a-fA-F]+@finder$/.test(input.username) || /[\r\n]/.test(input.username)) throw new Error('Use the exact finder username');
    if (input.cursor != null && (typeof input.cursor !== 'string' || input.cursor.length > 4096)) throw new Error('Use the returned opaque cursor');
    return;
  }
  const patterns = {
    object_id: [/^[0-9]*$/, 32],
    object_nonce_id: [/^[0-9]*$/, 32],
    export_id: [/^(?:export\/.+)?$/, 2048],
    share_url: [/^(?:https?:\/\/weixin\.qq\.com\/sph\/[A-Za-z0-9]+\/?(?:\?[^\s#]*)?(?:#[^\s]*)?)?$/, 256],
  };
  for (const [field, [pattern, limit]] of Object.entries(patterns)) {
    const value = Object.hasOwn(input, field) ? input[field] : '';
    if (typeof value !== 'string' || value.length > limit || !pattern.test(value)
        || /[\r\n]/.test(value)) throw new Error('Invalid Channels detail reference');
  }
  if (!['object_id', 'export_id', 'share_url'].some(field => input[field])) throw new Error('Supply a detail reference');
}

export async function run(operation, args = process.argv.slice(2)) {
  const [path, apiName, fields] = CONTRACTS[operation];
  let baseUrl, token, key, body;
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
    token = await bearerToken();
    key = values['idempotency-key'] ?? '';
    if (baseUrl !== PRODUCTION_ORIGIN || !token || !key.trim() || key.length > 128
        || /[^\x20-\x7e]/.test(token + key) || !values.input) {
      throw new Error('Invalid configuration');
    }
    body = JSON.parse(await readFile(values.input, 'utf8'));
    if (!body || Array.isArray(body) || typeof body !== 'object'
        || !body.input || Array.isArray(body.input) || typeof body.input !== 'object'
        || !Number.isSafeInteger(body.max_credits) || body.max_credits < 0 || body.max_credits > 1_000_000_000) {
      throw new Error('Invalid request');
    }
    for (const field of fields) {
      const value = body.input[field];
      if (typeof value !== 'string' || !value.trim() || value.trim().startsWith('REPLACE_WITH_')) {
        throw new Error('Invalid required input');
      }
    }
    if ((operation === 'search' && [...body.input.query].length > 200)
        || (fields.includes('keyword') && [...body.input.keyword].length > 100)
        || (fields.includes('video_id') && !/^[A-Za-z0-9_-]{1,64}$/.test(body.input.video_id))) {
      throw new Error('Use a valid keyword or exact video ID');
    }
    if (['channels_search', 'channels_detail'].includes(operation)) validateChannelsInput(operation, body.input);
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
        Authorization: 'Bearer ' + token,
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
