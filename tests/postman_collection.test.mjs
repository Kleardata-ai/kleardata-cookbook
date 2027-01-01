import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import vm from 'node:vm';
import test from 'node:test';

const collection = JSON.parse(await readFile(new URL('../postman/kleardata.postman_collection.json', import.meta.url)));
const template = JSON.parse(await readFile(new URL('../postman/kleardata.postman_environment.example.json', import.meta.url)));
const pre = collection.event.find(x => x.listen === 'prerequest').script.exec.join('\n');
const post = collection.event.find(x => x.listen === 'test').script.exec.join('\n');
const specs = [
  ["xiaohongshu/note_search","/v2/native/social/xhs/notes/search","search",["query"],0],
  ["xiaohongshu/note_detail","/v2/native/social/xhs/notes/detail","detail",["note_id"],1],
  ["xiaohongshu/note_comments","/v1/native/social/xhs/notes/comments","comments",["note_id"],2],
  ["douyin/video_search","/v1/native/social/douyin/videos/search","douyin_search",["keyword"],4],
  ["douyin/video_detail","/v1/native/social/douyin/videos/detail","douyin_detail",["video_id"],5],
  ["kuaishou/video_search","/v1/native/social/kuaishou/videos/search","kuaishou_search",["keyword"],6],
  ["kuaishou/video_detail","/v2/native/social/kuaishou/videos/detail","kuaishou_detail",["photo_id"],7],
  ["wechat_channels/video_search","/v1/native/social/wechat-channels/videos/search","channels_search",["username","keyword"],8],
  ["wechat_channels/video_detail","/v1/native/social/wechat-channels/videos/detail","channels_detail",["object_id"],9],
];

function assertLocalizedResponse(english, chinese) {
  if (Array.isArray(chinese)) {
    assert.ok(Array.isArray(english));
    assert.equal(english.length, chinese.length);
    chinese.forEach((value, index) => assertLocalizedResponse(english[index], value));
  } else if (chinese && typeof chinese === 'object') {
    assert.deepEqual(Object.keys(english), Object.keys(chinese));
    for (const key of Object.keys(chinese)) assertLocalizedResponse(english[key], chinese[key]);
  } else if (typeof chinese === 'string' && /[\u3400-\u9fff]/u.test(chinese)) {
    assert.equal(typeof english, 'string');
    assert.ok(english.length > 0 && !/[\u3400-\u9fff]/u.test(english));
  } else assert.deepEqual(english, chinese);
}

function invocation(index = 0, state) {
  const item = structuredClone(collection.item[index]);
  const env = state ?? new Map(template.values.map(x => [x.key, x.value]));
  const local = new Map();
  const result = { skipped: false, next: undefined, failures: [], item, env, local };
  const replaceIn = text => text.replace(/\{\{([^{}]+)\}\}/g, (match, key) =>
    key === '$guid' ? 'synthetic-original-key-' + index : local.get(key) ?? env.get(key) ?? match);
  const pm = {
    info: { requestName: item.name },
    environment: { get: key => env.get(key), set: (key, value) => env.set(key, value) },
    variables: { get: key => local.get(key) ?? env.get(key), set: (key, value) => local.set(key, value), replaceIn },
    request: { method: item.request.method, body: structuredClone(item.request.body), url: { toString: () => item.request.url.raw } },
    execution: { skipRequest: () => { result.skipped = true; }, setNextRequest: value => { result.next = value; } },
    test: (name, callback) => { try { callback(); } catch { result.failures.push(name); } },
  };
  result.pm = pm;
  result.execute = source => vm.runInNewContext(source, { pm }, { timeout: 1000 });
  result.ready = () => {
    env.set('api_key', 'synthetic-private-key');
    env.set('confirm_paid_request', 'true');
    if (pm.request.body) {
      const body = JSON.parse(pm.request.body.raw);
      const values = { query: '测试关键词', note_id: 'synthetic-note', keyword: '测试关键词', video_id: 'synthetic-video', photo_id: '9000001', username: 'v2_0123456789abcdef@finder', object_id: '9000000000000000001' };
      for (const field of specs.find(spec => spec[4] === index)[3]) body.input[field] = values[field];
      pm.request.body.raw = JSON.stringify(body);
    } else env.set('result_id', 'nsearch_synthetic');
  };
  result.respond = (code, payload) => {
    pm.response = { code, json: () => { if (payload instanceof Error) throw payload; return payload; } };
    result.execute(post);
  };
  return result;
}

for (const [recipe, path, slot, fields, index] of specs) {
  test('Collection matches the published recipe: ' + recipe, async () => {
    const request = JSON.parse(await readFile(new URL(`../examples/${recipe}/request.example.json`, import.meta.url)));
    const response = JSON.parse(await readFile(new URL(`../examples/${recipe}/response.example.json`, import.meta.url)));
    const item = collection.item[index];
    assert.equal(item.request.method, 'POST');
    assert.equal(item.request.url.raw, '{{base_url}}' + path);
    assert.deepEqual(JSON.parse(item.request.body.raw), request);
    assert.equal(item.response.length, 2);
    assert.deepEqual(JSON.parse(item.response[1].body), response);
    const english = JSON.parse(await readFile(new URL(`../examples/${recipe}/response.example.en.json`, import.meta.url)));
    assert.deepEqual(JSON.parse(item.response[0].body), english);
    assert.ok(!/[\u3400-\u9fff]/u.test(item.response[0].body));
    assert.match(item.response[0].name, /English, not live data/);
    assert.match(item.response[1].name, /中文合成数据/);
    assert.deepEqual(english.meta, response.meta);
    assertLocalizedResponse(english, response);
    const state = invocation(index); state.ready(); state.execute(pre); state.respond(200, english);
    assert.deepEqual(state.failures, []);
    assert.equal(item.request.header.find(x => x.key === 'Idempotency-Key').value, '{{request_key}}');
  });
  test('One-shot approval, original identity and explicit new-page boundary: ' + recipe, () => {
    const first = invocation(index); first.ready(); first.execute(pre);
    const key = first.env.get(slot + '_key');
    assert.equal(first.skipped, false);
    assert.equal(first.env.get('confirm_paid_request'), 'false');
    assert.equal(first.next, null);
    assert.equal(first.local.get('request_token'), 'synthetic-private-key');
    const repeat = invocation(index, first.env); repeat.ready(); repeat.execute(pre);
    assert.equal(repeat.env.get(slot + '_key'), key);
    assert.equal(repeat.local.get('request_key'), key);
    const changed = invocation(index, first.env); changed.ready();
    const body = JSON.parse(changed.pm.request.body.raw); body.input.extra_page = 2;
    changed.pm.request.body.raw = JSON.stringify(body);
    assert.throws(() => changed.execute(pre), /Input or key changed/);
    assert.equal(changed.skipped, true);
    assert.equal(changed.local.get('request_token'), '');
    assert.equal(changed.env.get(slot + '_key'), key);
  });
  test('Required fields and explicit approval stop before sending: ' + recipe, () => {
    for (const field of fields) {
      const state = invocation(index); state.ready();
      const body = JSON.parse(state.pm.request.body.raw); delete body.input[field];
      state.pm.request.body.raw = JSON.stringify(body);
      assert.throws(() => state.execute(pre));
      assert.equal(state.skipped, true);
      assert.equal(state.local.get('request_token'), '');
      assert.equal(state.env.get(slot + '_key'), '');
    }
    const denied = invocation(index); denied.ready(); denied.env.set('confirm_paid_request', 'false');
    assert.throws(() => denied.execute(pre));
    assert.equal(denied.skipped, true);
    assert.equal(denied.local.get('request_token'), '');
  });
  test('Original key cannot be cleared or replaced for a repeat: ' + recipe, () => {
    const original = invocation(index); original.ready(); original.execute(pre);
    for (const key of ['', 'synthetic-replacement']) {
      const next = invocation(index, new Map(original.env)); next.ready();
      next.env.set(slot + '_key', key);
      assert.throws(() => next.execute(pre), /Input or key changed/);
      assert.equal(next.local.get('request_token'), '');
    }
  });
}

for (const failure of ['approval', 'credential', 'origin', 'method', 'route', 'placeholder', 'budget', 'boolean-budget', 'key', 'binding', 'json', 'query-size']) {
  test('Invalid request cannot obtain a bearer token or send: ' + failure, () => {
    const state = invocation(); state.ready();
    if (failure === 'approval') state.env.set('confirm_paid_request', 'false');
    if (failure === 'credential') state.env.set('api_key', 'bad\nkey');
    if (failure === 'origin') state.env.set('base_url', 'https://other.example.invalid');
    if (failure === 'method') state.pm.request.method = 'GET';
    if (failure === 'route') state.item.request.url.raw = 'https://other.example.invalid/trap';
    if (failure === 'key') state.env.set('search_key', 'bad\nkey');
    if (failure === 'binding') state.env.set('search_binding', 'broken-json');
    if (failure === 'json') state.pm.request.body.raw = 'broken-json';
    if (['placeholder', 'budget', 'boolean-budget', 'query-size'].includes(failure)) {
      const body = JSON.parse(state.pm.request.body.raw);
      if (failure === 'placeholder') body.input.query = 'REPLACE_WITH_YOUR_QUERY';
      if (failure === 'budget') body.max_credits = -1;
      if (failure === 'boolean-budget') body.max_credits = true;
      if (failure === 'query-size') body.input.query = '📝'.repeat(201);
      state.pm.request.body.raw = JSON.stringify(body);
    }
    assert.throws(() => state.execute(pre));
    assert.equal(state.skipped, true);
    assert.equal(state.local.get('request_token'), '');
    assert.equal(state.env.get('confirm_paid_request'), 'false');
  });
}

test('An unsupported runtime cannot obtain the private credential', () => {
  const state = invocation(); state.ready(); delete state.pm.execution.skipRequest;
  assert.throws(() => state.execute(pre), /current Postman client/);
  assert.equal(state.local.get('request_token'), '');
});

for (const id of ['', '../trap', 'job?token=secret', 'display-nsearch_synthetic/extra']) {
  test('Saved-result GET rejects malformed identity: ' + id, () => {
    const state = invocation(3); state.ready(); state.env.set('result_id', id);
    assert.throws(() => state.execute(pre));
    assert.equal(state.skipped, true);
    assert.equal(state.local.get('request_token'), '');
  });
}

test('GET needs no paid approval and retains the exact original result identity', () => {
  const state = invocation(3); state.ready(); state.env.set('confirm_paid_request', 'false'); state.execute(pre);
  assert.equal(state.skipped, false);
  assert.equal(state.next, null);
  assert.equal(state.local.get('result_id'), 'nsearch_synthetic');
});

for (const requestId of ['nsearch_synthetic', 'display-nsearch_synthetic', 'synthetic-opaque-id']) {
  test('Native result recovery is independent of display-label text: ' + requestId, () => {
    const expected = requestId === 'display-nsearch_synthetic' ? 'nsearch_synthetic' : requestId;
    const payload = { data: [], meta: { api_name: 'social.xhs.note.search.v2', credits_charged: 8, request_id: requestId } };
    const paid = invocation(); paid.ready(); paid.execute(pre); paid.respond(200, payload);
    assert.deepEqual(paid.failures, []);
    assert.equal(paid.env.get('result_id'), expected);
    const saved = invocation(3); saved.ready(); saved.env.set('result_id', expected);
    saved.execute(pre); saved.respond(200, payload);
    assert.deepEqual(saved.failures, []);
    assert.equal(saved.env.get('result_id'), expected);
    assert.equal(saved.next, null);
  });
}

for (const [recipe, , , , index] of specs) {
  test('Confirmed envelope saves original ID and accepts an explicit empty business page: ' + recipe, async () => {
    const state = invocation(index); state.ready(); state.execute(pre);
    const fixture = JSON.parse(await readFile(new URL(`../examples/${recipe}/response.example.json`, import.meta.url)));
    fixture.data = []; state.respond(200, fixture);
    assert.deepEqual(state.failures, []);
    assert.equal(state.env.get('result_id'), fixture.meta.request_id);
    assert.equal(state.env.get('confirm_paid_request'), 'false');
  });
}

for (const mutation of ['api', 'charge', 'boolean-charge', 'missing-data', 'identity', 'invalid-json']) {
  test('Unverified response does not save a misleading result identity: ' + mutation, () => {
    const state = invocation(); state.ready(); state.execute(pre);
    const payload = { data: [], meta: { api_name: 'social.xhs.note.search.v2', credits_charged: 8, request_id: 'nsearch_synthetic' } };
    if (mutation === 'api') payload.meta.api_name = 'another.api';
    if (mutation === 'charge') payload.meta.credits_charged = 9;
    if (mutation === 'boolean-charge') payload.meta.credits_charged = true;
    if (mutation === 'missing-data') delete payload.data;
    if (mutation === 'identity') payload.meta.request_id = '';
    state.respond(200, mutation === 'invalid-json' ? new Error('invalid JSON') : payload);
    assert.equal(state.failures.length, 1);
    assert.equal(state.env.get('result_id'), '');
  });
}

test('Pending and terminal failures preserve the original job without automatic retry', () => {
  const state = invocation(); state.ready(); state.execute(pre);
  state.respond(202, { job_id: 'nsearch_synthetic', status: 'running', poll_after_seconds: 5 });
  assert.deepEqual(state.failures, []);
  assert.equal(state.env.get('result_id'), 'nsearch_synthetic');
  state.respond(409, { error: { code: 'native_request_closed', job_id: 'nsearch_synthetic' } });
  assert.equal(state.failures.length, 1);
  assert.equal(state.env.get('result_id'), 'nsearch_synthetic');
  assert.equal(state.next, null);
  assert.equal(state.env.get('confirm_paid_request'), 'false');
});

test('Saved result must match the requested identity', () => {
  const state = invocation(3); state.ready(); state.execute(pre);
  state.respond(200, { data: [], meta: { api_name: 'social.xhs.note.comments', credits_charged: 8, request_id: 'synthetic-another-job' } });
  assert.equal(state.failures.length, 1);
  assert.equal(state.env.get('result_id'), 'nsearch_synthetic');
});

test('Import defaults contain no credentials and scripts make no extra calls', () => {
  assert.equal(collection.item.length, 10);
  assert.equal(collection.info.version, '1.2.0');
  assert.equal(collection.item.reduce((count, item) => count + item.response.length, 0), 18);
  assert.equal(collection.protocolProfileBehavior.followRedirects, false);
  assert.equal(collection.auth.bearer[0].value, '{{request_token}}');
  assert.equal(template.values.find(x => x.key === 'api_key').type, 'secret');
  for (const entry of template.values) {
    assert.equal(entry.value, entry.key === 'base_url' ? 'https://api.kleardata.ai' : entry.key === 'confirm_paid_request' ? 'false' : '');
  }
  assert.ok(!/pm\.(?:sendRequest|require)|runRequest|console\.|setTimeout|setInterval/.test(pre + post));
  assert.ok(collection.item.every(item => item.request.url.raw.startsWith('{{base_url}}/')));
});

test('Optional body variables cannot change a saved request after binding', () => {
  const state = invocation(2); state.ready();
  const body = JSON.parse(state.pm.request.body.raw); body.input.cursor = '{{unbound_cursor}}';
  state.pm.request.body.raw = JSON.stringify(body);
  assert.throws(() => state.execute(pre), /literal JSON/);
  assert.equal(state.skipped, true);
  assert.equal(state.local.get('request_token'), '');
});

for (const status of [202, 409]) {
  test('An original-result read cannot switch job identity on HTTP ' + status, () => {
    const state = invocation(3); state.ready(); state.execute(pre);
    state.respond(status, status === 202 ? { job_id: 'another-job' } : { error: { job_id: 'another-job' } });
    assert.equal(state.failures.length, 1);
    assert.equal(state.env.get('result_id'), 'nsearch_synthetic');
  });
}

for (const [recipe, , , , index] of specs) {
  test('Response operation/cap and original-result recovery: ' + recipe, async () => {
    const fixture = JSON.parse(await readFile(new URL('../examples/' + recipe + '/response.example.json', import.meta.url)));
    for (const mutation of ['api', 'charge']) {
      const state = invocation(index); state.ready(); state.execute(pre);
      const wrong = structuredClone(fixture);
      if (mutation === 'api') wrong.meta.api_name = 'another.api';
      else wrong.meta.credits_charged = state.local.get('request_cap') + 1;
      state.respond(200, wrong);
      assert.equal(state.failures.length, 1);
      assert.equal(state.env.get('result_id'), '');
    }
    const saved = invocation(3); saved.ready();
    saved.env.set('result_id', fixture.meta.request_id);
    saved.execute(pre); saved.respond(200, fixture);
    assert.deepEqual(saved.failures, []);
    assert.equal(saved.next, null);
  });
}

test('Platform request slots retain each original identity independently', () => {
  const env = new Map(template.values.map(x => [x.key, x.value]));
  const retained = new Map();
  for (const [, , slot, , index] of specs) {
    const state = invocation(index, env); state.ready(); state.execute(pre);
    retained.set(slot, [env.get(slot + '_key'), env.get(slot + '_binding')]);
    for (const [name, [key, binding]] of retained) {
      assert.equal(env.get(name + '_key'), key);
      assert.equal(env.get(name + '_binding'), binding);
    }
  }
  assert.equal(new Set([...retained.values()].map(x => x[0])).size, specs.length);
});

for (const [index, field, value] of [
  [4, 'keyword', '📝'.repeat(101)],
  [5, 'video_id', '../wrong'],
  [8, 'username', '频道昵称'],
  [8, 'keyword', '📝'.repeat(101)],
  [8, 'raw', 'false'],
  [8, 'cursor', 'x'.repeat(4097)],
  [9, 'object_id', 'synthetic-doc-1'],
  [9, 'object_id', 9000001],
  [9, 'raw', 'false'],
  [9, 'object_nonce_id', 'doc-id'],
]) {
  test('Platform-specific input is rejected before a credential is attached: ' + index + '/' + field, () => {
    const state = invocation(index); state.ready();
    const body = JSON.parse(state.pm.request.body.raw); body.input[field] = value;
    state.pm.request.body.raw = JSON.stringify(body);
    assert.throws(() => state.execute(pre));
    assert.equal(state.skipped, true);
    assert.equal(state.local.get('request_token'), '');
    assert.equal(state.env.get('confirm_paid_request'), 'false');
  });
}
