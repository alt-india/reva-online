// Run with node --test tools/test_lead_api.mjs. No server or credentials needed.
import { beforeEach, test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { format } from 'node:util';

const require = createRequire(import.meta.url);
const path = require.resolve('../api/lead.js');
const endpoint = 'https://relay.invalid/private-canary';
const lead = { name: 'Synthetic Canary', phone: '6999999987', email: 'canary@example.invalid' };
const ip = '192.0.2.17';
const sensitive = [endpoint, ...Object.values(lead), ip].join(' ');
let handler, calls, logs, upstream;

beforeEach(t => {
  const previous = process.env.LEAD_ENDPOINT;
  process.env.LEAD_ENDPOINT = endpoint;
  t.after(() => {
    if (previous === undefined) delete process.env.LEAD_ENDPOINT;
    else process.env.LEAD_ENDPOINT = previous;
  });

  calls = [];
  logs = [];
  upstream = () => Response.json({ ok: true, detail: sensitive });
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    calls.push({ url, ...options });
    return upstream(options);
  });
  for (const method of ['log', 'info', 'debug', 'warn', 'error', 'trace', 'dir']) {
    t.mock.method(console, method, (...args) => logs.push(format(...args)));
  }
  // Start each test with a cold rate-limit map, after installing the fetch stub.
  delete require.cache[path];
  handler = require(path);
});

async function request(body, { method = 'POST', forwarded = ip, remote = ip } = {}) {
  const req = { method, body, headers: { 'x-forwarded-for': forwarded },
    socket: { remoteAddress: remote } };
  const result = { headers: {} };
  const res = {
    setHeader(key, value) { result.headers[key.toLowerCase()] = value; },
    status(code) { result.status = code; return this; },
    json(value) { this.end(value); },
    end(value) { result.body = value; }
  };
  const start = calls.length;
  await handler(req, res);
  const output = JSON.stringify([result, logs]);
  for (const marker of ['relay.invalid', 'private-canary', 'Synthetic', 'canary',
    lead.phone, ip, forwarded, remote, body?.name, body?.phone, body?.email]) {
    if (typeof marker === 'string' && marker.length >= 5 && marker.trim()) {
      assert.ok(!output.includes(marker), 'response or console disclosed private data');
    }
  }
  assert.ok(Object.hasOwn(result, 'body'), 'response did not end');
  result.sent = calls.slice(start);
  return result;
}

async function local(body, status, options) {
  const result = await request(body, options);
  assert.equal(result.status, status);
  assert.equal(result.sent.length, 0);
  return result;
}

async function deliver(body, status = 200, options) {
  const result = await request(body, options);
  assert.equal(result.status, status);
  assert.deepEqual(result.body, status === 200 ? { ok: true } : { error: 'upstream failed' });
  assert.equal(result.sent.length, 1);
  const [call] = result.sent;
  assert.equal(call.url, endpoint);
  assert.equal(call.method, 'POST');
  assert.match(new Headers(call.headers).get('content-type'), /^text\/plain/i);
  return JSON.parse(call.body);
}

for (const method of ['GET', 'HEAD', 'PUT', 'PATCH', 'DELETE', 'OPTIONS']) {
  test(method + ' allows only POST', async () => {
    const result = await local(lead, 405, { method });
    assert.equal(result.headers.allow, 'POST');
  });
}

test('missing LEAD_ENDPOINT', async () => {
  delete process.env.LEAD_ENDPOINT;
  await local(lead, 503);
});

for (const field of ['hp_ref', 'company']) {
  test(field + ' silently discards even incomplete leads', async () => {
    for (const body of [lead, {}]) {
      const result = await local({ ...body, [field]: lead.name }, 204);
      assert.equal(result.body, undefined);
    }
  });
}

test('parsed, text and buffer submissions preserve the lead', async () => {
  const json = JSON.stringify(lead);
  for (const body of [{ ...lead, hp_ref: '', company: '' }, json, Buffer.from(json)]) {
    const sent = await deliver(body);
    for (const key of Object.keys(lead)) assert.equal(sent[key], lead[key]);
    assert.ok(!sent.email_suspect);
  }
});

test('empty, malformed and non-object bodies', async () => {
  for (const body of [undefined, null, '', '{' + lead.email, Buffer.from('{'), 'null',
    'false', '42', '"text"', '[]', {}]) await local(body, 400);
});

const invalid = {
  name: [undefined, null, '', ' \t ', 42, ['name']],
  email: [null, false, 123, {}],
  phone: [undefined, null, '', true, [lead.phone], '5999999999', '600000000', '99999999999'],
  cc: [true, {}, [44]]
};
for (const [field, values] of Object.entries(invalid)) {
  test('reject invalid ' + field, async () => {
    for (const value of values) await local({ ...lead, [field]: value }, 400);
  });
}

test('domestic prefix bounds, numeric phone, formatting and one-character name', async () => {
  for (const phone of [6000000000, '7000000000', '80000-00000', '9999999999']) {
    await deliver({ name: ' A ', phone });
  }
});

for (const cc of [undefined, null, '', 91, ' +91 ', '0', '01', '1000', '++1', 'abc']) {
  test('domestic validation for country code ' + JSON.stringify(cc), async () => {
    await local({ ...lead, cc, phone: '123456' }, 400);
    await deliver({ ...lead, cc });
  });
}

for (const cc of [1, ' +44 ', '999']) {
  test('international digit bounds for ' + cc, async () => {
    for (const length of [5, 16]) await local({ ...lead, cc, phone: '1'.repeat(length) }, 400);
    for (const phone of ['012-345', '1'.repeat(15)]) await deliver({ ...lead, cc, phone });
  });
}

test('optional email and suspect flag', async () => {
  for (const email of [undefined, '', lead.email, 'missing-at.invalid', 'canary@localhost']) {
    const sent = await deliver({ ...lead, email });
    assert.equal(sent.email_suspect, email && email !== lead.email ? true : undefined);
  }
});

test('only boolean true bypasses forwarding after validation', async () => {
  await local({ dryRun: true }, 400);
  const result = await local({ ...lead, dryRun: true }, 200);
  assert.deepEqual(result.body, { ok: true, dryRun: true, validated: true });
  for (const dryRun of [false, 'true', 1]) await deliver({ ...lead, dryRun });
});

test('five per first forwarded IP in a rolling ten minutes, including dry runs', async t => {
  t.mock.timers.enable({ apis: ['Date'], now: 1000000 });
  const options = { forwarded: ' ' + ip + ', 192.0.2.99', remote: '192.0.2.99' };
  await local({}, 400, options);
  await local({ ...lead, hp_ref: 'bot' }, 204, options);
  await local({ ...lead, dryRun: true }, 200, options);
  t.mock.timers.tick(1);
  for (let i = 0; i < 4; i++) await deliver(lead, 200, options);
  t.mock.timers.tick(599998);
  await local(lead, 429);
  await deliver(lead, 200, { ...options, forwarded: '192.0.2.18' });
  t.mock.timers.tick(1);
  await deliver(lead);
  await local(lead, 429);
});

test('socket address fallback separates clients', async () => {
  const options = { forwarded: '' };
  for (let i = 0; i < 5; i++) await deliver(lead, 200, options);
  await local(lead, 429, options);
  await deliver(lead, 200, { forwarded: '', remote: '192.0.2.18' });
});

for (const status of [302, 400, 429, 500, 503]) {
  test('upstream ' + status + ' returns generic failure', async () => {
    upstream = () => new Response(sensitive, { status });
    await deliver(lead, 502);
  });
}

test('network exception stays private', async () => {
  upstream = () => { throw new Error(sensitive); };
  await deliver(lead, 502);
});

test('hanging fetch aborts at ten seconds', { timeout: 2000 }, async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  upstream = ({ signal }) => new Promise((resolve, reject) => {
    signal.addEventListener('abort', () => reject(new Error(sensitive)), { once: true });
  });
  const pending = deliver(lead, 502);
  t.mock.timers.tick(9999);
  assert.equal(calls[0].signal.aborted, false);
  t.mock.timers.tick(1);
  assert.equal(calls[0].signal.aborted, true);
  await pending;
});

for (const encoding of ['text', 'buffer', 'parsed']) {
  test('oversized ' + encoding + ' body', { todo: 'No request size check before forwarding' }, async () => {
    const body = { ...lead, notes: 'x'.repeat(1024 * 1024) };
    const json = JSON.stringify(body);
    await local(encoding === 'parsed' ? body : encoding === 'buffer' ? Buffer.from(json) : json, 413);
  });
}

for (const [field, value, unsafe] of [
  ['email', lead.email + '\r\nBcc: canary@example.invalid', /[\r\n]/],
  ['name', '=1+1', /^\s*[=+@-]/]
]) {
  test('prevent injection through ' + field, { todo: 'Forwards unsanitized ' + field }, async () => {
    const result = await request({ ...lead, [field]: value });
    if (result.status === 400) return assert.equal(result.sent.length, 0);
    assert.equal(result.status, 200);
    assert.equal(result.sent.length, 1);
    assert.doesNotMatch(JSON.parse(result.sent[0].body)[field], unsafe);
  });
}

test('HTML error page with HTTP 200', { todo: 'Only checks response.ok' }, async () => {
  upstream = () => new Response('<!doctype html><title>Error</title>' + sensitive,
    { headers: { 'Content-Type': 'text/html;charset=utf-8' } });
  await deliver(lead, 502);
});
