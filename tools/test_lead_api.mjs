// Run with node --test tools/test_lead_api.mjs. No server or credentials needed.
import { beforeEach, test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { format } from 'node:util';
import { readFileSync } from 'node:fs';

const require = createRequire(import.meta.url);
const path = require.resolve('../api/lead.js');
const endpoint = 'https://relay.invalid/private-canary';
// The version the built page really sends, so a consent wording change that is
// not also accepted by api/lead.js fails here.
const consent_version = /CONSENT_VERSION="([^"]+)"/.exec(
  readFileSync(new URL('../index.html', import.meta.url), 'utf8'))[1];
const lead = { name: 'Synthetic Canary', phone: '6999999987', email: 'canary@example.invalid',
  consent: 'yes', consent_version };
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
    await deliver({ ...lead, name: ' A ', phone });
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
  await local({ ...lead, consent: '', dryRun: true }, 400);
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
  test('oversized ' + encoding + ' body', async () => {
    const body = { ...lead, notes: 'x'.repeat(1024 * 1024) };
    const json = JSON.stringify(body);
    await local(encoding === 'parsed' ? body : encoding === 'buffer' ? Buffer.from(json) : json, 413);
  });
}

for (const [field, value, unsafe] of [
  ['email', lead.email + '\r\nBcc: canary@example.invalid', /[\r\n]/],
  ['name', '=1+1', /^\s*[=+@-]/]
]) {
  test('prevent injection through ' + field, async () => {
    const result = await request({ ...lead, [field]: value });
    if (result.status === 400) return assert.equal(result.sent.length, 0);
    assert.equal(result.status, 200);
    assert.equal(result.sent.length, 1);
    assert.doesNotMatch(JSON.parse(result.sent[0].body)[field], unsafe);
  });
}

test('HTML error page with HTTP 200', async () => {
  upstream = () => new Response('<!doctype html><title>Error</title>' + sensitive,
    { headers: { 'Content-Type': 'text/html;charset=utf-8' } });
  await deliver(lead, 502);
});

for (const [label, body, status] of [
  ['sign-in page', '<html><head><title>Sign in - Google Accounts</title>', 502],
  ['missing deployment page', '<!DOCTYPE html><title>Page Not Found</title>', 502],
  ['JSON ok false', '{"ok":false}', 502],
  ['JSON result error', '{"result":"error","message":"no sheet"}', 502],
  ['JSON error field', '{"error":"locked"}', 502],
  ['JSON success', '{"result":"success","row":12}', 200],
  ['plain text', 'OK', 200],
  ['empty body', '', 200],
  ['HTML success page', '<html><title>Thanks</title><body>Saved, no error', 200],
  ['script with no return value',
    '<!doctype html><title>Error</title>The script completed but did not return anything.', 200]
]) {
  test('upstream 200 with ' + label + ' gives ' + status, async () => {
    upstream = () => new Response(body);
    await deliver(lead, status);
  });
}

test('sign-in redirect is a failure', async () => {
  upstream = () => Object.defineProperty(new Response('anything'), 'url',
    { value: 'https://accounts.google.com/v3/signin' });
  await deliver(lead, 502);
});

test('cleaning keeps legitimate values and neutralises the rest', async () => {
  const kept = await deliver({ ...lead, cc: '+91', city: 'Hubballi-Dharwad', name: "D'Souza" });
  assert.deepEqual([kept.cc, kept.city, kept.name], ['+91', 'Hubballi-Dharwad', "D'Souza"]);
  const phone = await deliver({ ...lead, cc: '91', phone: '+6999 999-987' });
  assert.equal(phone.phone, '+6999 999-987');
  const sent = await deliver({ ...lead, name: '-Ravi', city: ' \t@SUM(A1)', country: '+1+cmd',
    programme: 'one\r\ntwo', utm_source: '+1+cmd' });
  assert.deepEqual([sent.name, sent.city, sent.country, sent.programme, sent.utm_source],
    ["'-Ravi", "'@SUM(A1)", "'+1+cmd", 'one two', "'+1+cmd"]);
});

test('consent must be affirmative and to a known wording', async () => {
  for (const change of [{ consent: undefined }, { consent: '' }, { consent: 'no' }, { consent: false },
    { consent_version: undefined }, { consent_version: 'unversioned' }]) {
    await local({ ...lead, ...change }, 400);
  }
  assert.equal((await deliver({ ...lead, consent: true })).consent, 'yes');
});

test('only allowed fields go upstream, with the server time', async t => {
  t.mock.timers.enable({ apis: ['Date'], now: 1000000 });
  const extra = { country: 'India', cc: '91', programme: 'MBA', city: 'Pune', start_when: 'undecided',
    source: 'reva-online-landing', utm_source: 'google', utm_medium: 'cpc', gclid: 'g1', fbclid: 'f1' };
  const sent = await deliver({ ...lead, ...extra, ts: '1999-01-01', hp_ref: '', email_suspect: 'x',
    page: 'https://onlinereva.in/mba.html?token=private&utm_source=google#secret',
    referrer: 'https://www.google.com/search?q=private', token: 'private', utm_private: 'x', nested: { a: 1 } });
  assert.deepEqual(sent, { ...lead, ...extra, ts: new Date(1000000).toISOString(),
    page: 'https://onlinereva.in/mba.html', referrer: 'https://www.google.com' });
  const odd = await deliver({ ...lead, page: 'javascript:alert(1)', referrer: { a: 1 } });
  assert.ok(!('page' in odd) && !('referrer' in odd));
});

test('an ordinary large enquiry is under the size limit', async () => {
  await deliver({ ...lead, page: 'x'.repeat(20 * 1024) });
});

const submission_id = 'a1b2c3d4e5f60718293a4b5c6d7e8f90';
const duplicate = { ok: true, duplicate: true };

test('a delivered submission_id is not forwarded again, nor rate limited', async t => {
  t.mock.timers.enable({ apis: ['Date'], now: 1000000 });
  const sent = await deliver({ ...lead, submission_id });
  assert.equal(sent.submission_id, submission_id);
  for (let i = 0; i < 6; i++) {
    assert.deepEqual((await local({ ...lead, submission_id }, 200)).body, duplicate);
  }
  await deliver({ ...lead, submission_id: submission_id + 'b' });
  t.mock.timers.tick(600000);
  await deliver({ ...lead, submission_id });
});

test('a refused enquiry is sent again on retry, not called a duplicate', async () => {
  upstream = () => new Response('{"status":"NOT_SAVED"}');
  const body = { ...lead, submission_id: 'refused-then-retried-1' };
  assert.equal((await request(body)).status, 502);
  assert.equal((await request(body)).status, 502);
  assert.equal(calls.length, 2);
});

test('a failed submission_id is forwarded on retry with the same id', async () => {
  const ok = upstream;
  upstream = () => new Response('', { status: 500 });
  await deliver({ ...lead, submission_id }, 502);
  upstream = ok;
  assert.equal((await deliver({ ...lead, submission_id })).submission_id, submission_id);
  assert.deepEqual((await local({ ...lead, submission_id }, 200)).body, duplicate);
});

test('a retry joins the same enquiry while it is still being sent', async () => {
  let release;
  upstream = () => new Promise(resolve => { release = () => resolve(new Response('OK')); });
  const first = request({ ...lead, submission_id });
  const second = request({ ...lead, submission_id });
  await new Promise(setImmediate);
  assert.equal(calls.length, 1);
  release();
  assert.deepEqual((await first).body, { ok: true });
  assert.deepEqual((await second).body, duplicate);
});

test('a malformed submission_id is dropped, not the enquiry', async () => {
  for (const bad of [42, {}, 'short', 'x'.repeat(65), 'has spaces in it']) {
    const sent = await deliver({ ...lead, submission_id: bad }, 200, { forwarded: '192.0.2.' + (50 + calls.length) });
    assert.ok(!('submission_id' in sent));
  }
});

for (const text of ['ERROR: Could not save row', 'TypeError: x is not a function', 'Exception: no sheet',
  'Failed', 'Unable to open the file', '"error"', 'Internal Server Error', 'Submission failed', 'false',
  '{"message":"Row could not be saved"}', '{"success":"false"}', '{"success":0}', '{"ok":"0"}', '{"ok":"no"}',
  '{"status":"unsuccessful"}', '{"status":"FAILED"}', '{"status":500}', '{"result":"not_ok"}', 'Not submitted', "Row wasn't saved",
  'The enquiry was not added', '{"ok":true,"status":"error"}', '{"ok":true,"error":"locked"}', '{"status":"Error: no sheet"}',
  '{"status":"NOT_SAVED"}', '{"result":"not_submitted"}', '{"status":"SAVE_FAILED"}', '{"result":"notSaved"}', '{"status":"save-failed"}', 'ROW_NOT_ADDED']) {
  test('upstream failure: ' + text, async () => {
    upstream = () => new Response(text);
    assert.equal((await request(lead)).status, 502);
  });
}

test('upstream success is accepted', async () => {
  let client = 100, forwarded;
  for (const text of ['Success', 'OK', 'true', 'Row saved, no errors', 'Saved without error', '{"message":"Saved"}', '',
    '{"ok":true,"message":"Saved. Error count: 0"}', '{"success":true,"message":"Saved, duplicate: false"}',
    '{"success":"true","error":false}', '{"success":1,"error":null}', '{"status":200,"error":""}', '{"status":0}',
    '{"result":450}', '450', '{"status":"SUCCESS","message":"A previous failed row was replaced"}',
    'Saved. Errors: 0, duplicate: false', 'Saved. This was not a duplicate.', '{"status":"ROW_SAVED"}', '{"result":"no_errors"}', 'error-free']) {
    upstream = () => new Response(text);
    forwarded = `192.0.2.${++client}`;   // a new visitor each time, clear of the rate limit
    assert.equal((await request(lead, { forwarded })).status, 200, text);
  }
});

test('concurrent retries of a failed enquiry send it only once more', async () => {
  let attempt = 0;
  upstream = async () => {
    const first = ++attempt === 1;
    await new Promise(resolve => setTimeout(resolve, 5));
    return first ? new Response('', { status: 500 }) : Response.json({ ok: true });
  };
  const body = { ...lead, submission_id: 'concurrent-retry-1' };
  const statuses = (await Promise.all([request(body), request(body), request(body), request(body)])).map(r => r.status);
  assert.deepEqual(statuses.sort(), [200, 200, 200, 502]);
  assert.equal(calls.length, 2);
});

test('campaign tags holding an address or a query string are dropped', async () => {
  for (const value of ['/reset?sample-private', '/reset/private', 'reset?private', 'reset#private', '%2Freset%3Fprivate', 'reset%253Fprivate']) {
    const { sent } = await request({ ...lead, utm_term: value }, { forwarded: '192.0.2.' + value.length });
    assert.equal(JSON.parse(sent.at(-1).body).utm_term, undefined, value);
  }
  calls.length = 0;
  const { sent } = await request({ ...lead, utm_source: 'https://a.example/?k=private',
    utm_content: 'someone@private.example', utm_term: 'token=private&student=1', utm_id: 'k%3Dprivate', utm_campaign: 'what is an online mba?', utm_medium: 'cpc' });
  const forwarded = JSON.parse(sent[0].body);
  assert.ok(!JSON.stringify(forwarded).includes('private'));
  assert.equal(forwarded.utm_campaign, 'what is an online mba?');
  assert.equal(forwarded.utm_medium, 'cpc');
});
