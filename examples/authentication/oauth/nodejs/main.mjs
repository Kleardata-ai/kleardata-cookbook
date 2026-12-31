import { createHash, randomBytes, timingSafeEqual } from "node:crypto";
import { createServer } from "node:http";
import { open, rename, mkdir, unlink } from "node:fs/promises";

import { dirname, join } from 'node:path';
import { homedir } from 'node:os';
import { pathToFileURL } from 'node:url';
import { PRODUCTION_ORIGIN as BASE, readOAuthRecord } from '../../../_shared/node_request.mjs';

const TOKEN_FILE = process.env.KLEARDATA_OAUTH_TOKEN_FILE ?? join(homedir(), '.config/kleardata/cookbook-oauth.json');

class HttpError extends Error {
  constructor(status) { super(`HTTP ${status}`); this.status = status; }
}
export async function request(path, { data, token, form = false } = {}) {
  const headers = { Accept: "application/json" };
  if (data) headers["Content-Type"] = form ? "application/x-www-form-urlencoded" : "application/json";
  if (token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(BASE + path, {
    method: data ? "POST" : "GET", headers, redirect: "error", signal: AbortSignal.timeout(15000),
    body: data ? (form ? new URLSearchParams(data) : JSON.stringify(data)) : undefined,
  });
  if (!response.ok) throw new HttpError(response.status);
  return response.json();
}
export async function authorizationScope() {
  const scopes = (await request('/.well-known/oauth-authorization-server'))?.scopes_supported;
  if (!Array.isArray(scopes) || scopes.length !== 1 || typeof scopes[0] !== 'string'
      || !/^[\x21\x23-\x5b\x5d-\x7e]+$/.test(scopes[0]) || /[\r\n]/.test(scopes[0])) {
    throw new Error("Review the service's published OAuth scopes before authorizing");
  }
  return scopes[0];
}
export async function saveToken(clientId, data, path = TOKEN_FILE) {
  if (!data || typeof data.token_type !== "string" || data.token_type.toLowerCase() !== "bearer"
      || ![data.access_token, data.refresh_token].every((value) => typeof value === "string" && value.length > 0 && !/[^\x21-\x7e]/.test(value))
      || !Number.isInteger(data.expires_in) || data.expires_in <= 0) throw new Error("Invalid token response");
  const record = { api_origin: BASE, client_id: clientId, access_token: data.access_token,
    refresh_token: data.refresh_token, expires_at: Date.now() / 1000 + data.expires_in };
  await mkdir(dirname(path), { mode: 0o700, recursive: true });
  const temporary = path + '.' + randomBytes(12).toString('hex') + '.tmp';
  const file = await open(temporary, 'wx', 0o600);
  try {
    try { await file.writeFile(JSON.stringify(record)); await file.sync(); }
    finally { await file.close(); }
    await rename(temporary, path);
  } finally { await unlink(temporary).catch(error => { if (error.code !== 'ENOENT') throw error; }); }
  return record;
}
export function callbackResult(path, state) {
  let url;
  try { url = new URL(path, 'http://127.0.0.1'); } catch { return null; }
  const values = url.searchParams;
  const returned = Buffer.from(values.get('state') ?? '');
  const expected = Buffer.from(state);
  const codes = values.getAll('code'), errors = values.getAll('error');
  if (url.pathname !== '/callback' || values.getAll('state').length !== 1
      || returned.length !== expected.length || !timingSafeEqual(returned, expected)
      || !((codes.length === 1 && codes[0] && !errors.length)
        || (errors.length === 1 && errors[0] && !codes.length))) return null;
  return { code: codes[0] ?? '', error: Boolean(errors.length) };
}

async function login(path = TOKEN_FILE) {
  const scope = await authorizationScope();
  const state = randomBytes(32).toString("base64url");
  const verifier = randomBytes(64).toString("base64url");
  const challenge = createHash("sha256").update(verifier).digest("base64url");
  let finish;
  const callback = new Promise((resolve) => { finish = resolve; });
  const server = createServer((req, res) => {
    const value = callbackResult(req.url, state);
    if (!value) { res.writeHead(400).end(); return; }
    res.writeHead(200).end("You can close this window and return to the program.");
    finish(value);
  });
  server.requestTimeout = 5000;
  server.headersTimeout = 5000;
  await new Promise((resolve, reject) => { server.once("error", reject); server.listen(0, "127.0.0.1", resolve); });
  const timer = setTimeout(() => finish({ error: true }), 180000);
  let result, clientId, redirectUri;
  try {
    redirectUri = `http://127.0.0.1:${server.address().port}/callback`;
    clientId = (await request("/register", { data: {
      client_name: "KlearData Node.js example", redirect_uris: [redirectUri],
      grant_types: ["authorization_code", "refresh_token"], response_types: ["code"],
      token_endpoint_auth_method: "none", scope,
    } })).client_id;
    const url = BASE + "/authorize?" + new URLSearchParams({
      response_type: "code", client_id: clientId, redirect_uri: redirectUri,
      scope, resource: BASE + "/mcp", state,
      code_challenge: challenge, code_challenge_method: "S256",
    });
    console.log("Open this URL in your browser:\n" + url);
    result = await callback;
  } finally {
    clearTimeout(timer);
    server.closeAllConnections();
    await new Promise((resolve) => server.close(resolve));
  }
  if (result.error) throw new Error("Authorization denied or timed out");
  return saveToken(clientId, await request("/token", { form: true, data: {
    grant_type: "authorization_code", client_id: clientId, code: result.code,
    redirect_uri: redirectUri, code_verifier: verifier, resource: BASE + "/mcp",
  } }), path);
}
export async function refresh(record, path = TOKEN_FILE) {
  return saveToken(record.client_id, await request("/token", { form: true, data: {
    grant_type: "refresh_token", client_id: record.client_id,
    refresh_token: record.refresh_token, resource: BASE + "/mcp",
  } }), path);
}
export async function main(path = TOKEN_FILE) {
  let record;
  try { record = await readOAuthRecord(path); }
  catch (error) { if (error.code !== "ENOENT") throw error; record = await login(path); }
  if (record.expires_at <= Date.now() / 1000 + 60) record = await refresh(record, path);
  let usage;
  try { usage = await request("/v1/usage", { token: record.access_token }); }
  catch (error) {
    if (!(error instanceof HttpError) || error.status !== 401) throw error;
    record = await refresh(record, path);
    usage = await request("/v1/usage", { token: record.access_token });
  }
  console.log(JSON.stringify(Object.fromEntries(
    ["balance", "wallet_balance", "reserved_balance", "refund_holds"].map((key) => [key, usage[key]]),
  )));
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) main().catch((error) => {
  console.error(error instanceof HttpError ? `HTTP ${error.status}; see the tutorial's error guidance.`
    : "Network, callback or credential error; check the tutorial before retrying.");
  process.exitCode = 1;
});
