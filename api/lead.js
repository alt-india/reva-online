const windowMs = 10 * 60 * 1000;
// Best effort only. Each instance has its own Map, reset on cold start.
const submissions = new Map();
let nextCleanup = 0;

function rateLimited(ip) {
  const now = Date.now();
  const cutoff = now - windowMs;
  if (now >= nextCleanup) {
    for (const [address, times] of submissions) {
      if (times[times.length - 1] <= cutoff) submissions.delete(address);
    }
    nextCleanup = now + windowMs;
  }

  const recent = (submissions.get(ip) || []).filter(time => time > cutoff);
  if (recent.length >= 5) return true;
  recent.push(now);
  submissions.set(ip, recent);
  return false;
}

// Duplicate suppression, best effort. The page sends one submission_id for an
// unchanged form and repeats it on every retry. This Map remembers ids for ten
// minutes, but only inside this instance: a retry that reaches another instance,
// or arrives after a cold start, is forwarded again.
//
// It also cannot settle the ambiguous case. If the upstream times out it may
// still have saved the row, and a possible duplicate is better than a lost
// student, so the retry is forwarded.
//
// The reliable fix belongs in the receiving Google Apps Script, which this
// repository does not contain. It needs to store submission_id in its own
// column and, holding a LockService lock, skip the append (but still answer 200)
// when that id is already present. Until it does, duplicates remain possible.
const forwards = new Map(); // id -> { time, result: Promise<reason string> }

function submissionId(value) {
  return typeof value === 'string' && /^[A-Za-z0-9_-]{8,64}$/.test(value) ? value : null;
}

function previousForward(id) {
  const cutoff = Date.now() - windowMs;
  for (const [key, entry] of forwards) {
    if (entry.time > cutoff) break; // insertion order is time order
    forwards.delete(key);
  }
  return id ? forwards.get(id) : undefined;
}

// Google Apps Script answers HTTP 200 even when the script crashed or wants a
// sign-in, so the status alone would thank a student for a lost enquiry.
//
// The script's success body is not documented here, so this does not demand one:
// a wrong guess would reject every real enquiry. In JSON, a clear yes or no in
// ok, success, status or result decides, and a no wins over a yes. Words are read
// only when nothing there is clear, because "Saved. Error count: 0" is a success.
// Anything that does not read as a failure is accepted, including an empty body.
//
// One "Error" page is let through on purpose: "The script completed but did not
// return anything". There the script ran to the end, so the row was very likely
// saved, and a script with no return statement would answer that way every time.
const NO = /^(false|no|ko|nok|fail(ed|ure|s)?|errors?|exception|unsuccessful|not ?ok|invalid|denied|rejected|unauthori[sz]ed|forbidden|aborted|cancell?ed|timeout|timed out)$/;
const YES = /^(true|yes|ok|okay|success|successful|succeeded|done|saved|stored|added|created|received|submitted|accepted|completed?)$/;
const FAILURE = /\b(\w*(error|exception)s?|fail(ed|ure|ures|s)?|false|unsuccessful(ly)?|couldn't|could not|cannot|can't|unable to|invalid|denied|rejected|unauthori[sz]ed|forbidden|timed out)\b|(\bnot|n't) (been |be )?(ok|saved?|stored?|add(ed)?|created?|record(ed)?|received?|submit(ted)?|sen[dt]|accept(ed)?|process(ed)?|completed?|successful|found|allowed|authori[sz]ed)\b/i;
// Mentions of a failure that did not happen: "no errors", "Error count: 0", "duplicate: false".
const NOT_A_FAILURE = /\berrors? free\b|\b(no|without|zero|0) (any )?(errors?|failures?|exceptions?)\b|\b(errors?|failures?|failed|exceptions?)( count)?\s*[:=]\s*(0|none|no|null|false)(?=\s*([.,;)]|$))|\bduplicate\s*[:=]\s*false\b/gi;
// NOT_SAVED, not-saved and notSaved all read as "not Saved".
const spaced = value => value.replace(/[_-]+/g, ' ').replace(/([a-z])([A-Z])/g, '$1 $2').trim();
const readsAsFailure = value => typeof value === 'string' && FAILURE.test(spaced(value).replace(NOT_A_FAILURE, ''));

// true for a clear yes, false for a clear no, undefined for anything else. A bare
// number is not clear: in status or result it could be a code or a row number.
function verdict(value) {
  if (typeof value === 'boolean') return value;
  if (typeof value !== 'string') return undefined;
  const word = spaced(value).toLowerCase().replace(/[.!]+$/, '');
  return NO.test(word) ? false : YES.test(word) ? true : undefined;
}

function upstreamProblem(url, text) {
  if (/^https:\/\/accounts\.google\.com\//.test(url)) return 'upstream_signin';
  if (/^\s*(<!doctype html|<html)/i.test(text)) {
    if (/script completed but/i.test(text)) return null;
    const title = (/<title[^>]*>([^<]*)/i.exec(text) || [])[1] || '';
    return /error|sign in|not found|denied|need (access|permission)|authori[sz]ation|unavailable|unable to open/i.test(title)
      ? 'upstream_error_page' : null;
  }
  let body;
  try { body = JSON.parse(text); } catch (err) { body = text; }
  if (!body || typeof body !== 'object') {
    const answer = verdict(body);
    return answer === false || (answer === undefined && readsAsFailure(body)) ? 'upstream_rejected' : null;
  }
  // ok and success are flags, so there 0 and 1 are a no and a yes.
  const flag = value => /^[01]$/.test(value) ? Number(value) === 1 : value;
  const outcomes = [flag(body.ok), flag(body.success), body.status, body.result];
  const answers = outcomes.map(verdict);
  if (/^[45]\d\d$/.test(body.status)) answers.push(false);
  // An error field holding a reason is a no. false, 0, "" and "none" are not.
  const error = body.error && !/^(false|0|none|no|null)$/i.test(String(body.error).trim());
  if (error || answers.includes(false)) return 'upstream_rejected';
  if (outcomes.some(readsAsFailure)) return 'upstream_rejected';
  if (answers.includes(true)) return null;
  return readsAsFailure(body.message) ? 'upstream_rejected' : null;
}

// Resolves to the log reason; 'forwarded' is the only success.
async function forward(endpoint, lead) {
  // Without a timeout a hanging upstream holds the function open until the
  // platform kills it, and the student sees nothing either way.
  const ac = new AbortController();
  const timer = setTimeout(() => ac.abort(), 10000);
  try {
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify(lead),
      signal: ac.signal
    });
    if (!response.ok) return 'upstream_status';
    // NOTE: 'forwarded' means delivered as far as we can observe. We cannot see
    // inside the script, so it is not proof that the lead was stored.
    return upstreamProblem(response.url, await response.text()) || 'forwarded';
  } catch (err) {
    return 'upstream_network';
  } finally {
    clearTimeout(timer);
  }
}

// A real enquiry is one or two kilobytes, more with long campaign tags.
const maxBytes = 32 * 1024;

function tooLarge(body) {
  const raw = typeof body === 'string' || Buffer.isBuffer(body) ? body : JSON.stringify(body) || '';
  return Buffer.byteLength(raw) > maxBytes;
}

// Enquiries end up in a spreadsheet and possibly an email. Line breaks could add
// email headers, and a cell starting with = + - or @ is run as a formula, so the
// first become spaces and the second get a leading apostrophe, the spreadsheet
// mark for plain text. A plain number such as +91 98765 43210 is left as it is:
// with only digits and phone punctuation it cannot call a function.
function cleanText(value) {
  const text = value.replace(/[\u0000-\u001f\u007f\u2028\u2029]+/g, ' ').trim();
  return /^[=+\-@]/.test(text) && !/^\+[\d\s().-]+$/.test(text) ? "'" + text : text;
}

// Every field sent upstream. Anything else in the request is dropped, so a
// private value in a URL or an invented field cannot travel with a lead. These
// names are what the receiving script knows: add to them, do not rename them.
// ts, page, referrer, consent and email_suspect are set in buildLead.
const CAMPAIGN_FIELDS = [ // main.js holds the same list
  'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'utm_id',
  'utm_source_platform', 'utm_creative_format', 'utm_marketing_tactic', 'gclid', 'fbclid'];
const FIELDS = ['name', 'phone', 'cc', 'country', 'email', 'programme', 'city', 'start_when',
  'source', 'consent_version', 'submission_id', ...CAMPAIGN_FIELDS];

// A campaign tag is a short label. One holding a web address, a path, a parameter or
// an email address can carry something private, so it is dropped. main.js does the same.
const PRIVATE_TAG = /^\s*\/|:\/\/|[@=]|[?#]\S|%(25)*(2f|3f|23|40|3d)/i;

// Consent texts this server accepts. When CONSENT_VERSION changes in build.py,
// add the new value here and keep the old one for pages already open. The tests
// post the version found in index.html, so forgetting this fails CI.
const CONSENT_VERSIONS = ['2026-12-27.1', '2026-12-29.1'];

function validConsent({ consent, consent_version }) {
  return (consent === 'yes' || consent === true) && CONSENT_VERSIONS.includes(consent_version);
}

function webAddress(value) {
  try {
    const url = new URL(value);
    return /^https?:$/.test(url.protocol) ? url : null;
  } catch (err) {
    return null;
  }
}

function buildLead(data) {
  const lead = {};
  for (const field of FIELDS) {
    const value = data[field];
    if (CAMPAIGN_FIELDS.includes(field) && PRIVATE_TAG.test(value)) continue;
    if (typeof value === 'string') lead[field] = cleanText(value).slice(0, 500);
    else if (typeof value === 'number') lead[field] = value;
  }
  // Never lose a lead over a malformed id.
  if (!submissionId(lead.submission_id)) delete lead.submission_id;
  // No query string or fragment, and only the site for a referrer.
  const page = webAddress(data.page), referrer = webAddress(data.referrer);
  if (page) lead.page = (page.origin + page.pathname).slice(0, 500);
  if (referrer) lead.referrer = referrer.origin.slice(0, 500);
  lead.consent = 'yes';
  lead.ts = new Date().toISOString(); // time of receipt; a visitor's clock can be wrong
  // Flag a questionable email rather than rejecting the enquiry. The phone
  // number is the channel that matters and it is already validated strictly.
  if (lead.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(lead.email)) lead.email_suspect = true;
  return lead;
}

function validLead({ name, phone, cc, email = '' }) {
  if (typeof name !== 'string' || !name.trim()) return false;
  if (typeof email !== 'string') return false;
  if (typeof phone !== 'string' && typeof phone !== 'number') return false;

  const digits = String(phone).replace(/\D/g, '');
  if (cc != null && typeof cc !== 'string' && typeof cc !== 'number') return false;
  const code = String(cc || '').trim().replace(/^\+/, '');
  const international = /^[1-9]\d{0,2}$/.test(code) && code !== '91';
  return international ? /^\d{6,15}$/.test(digits) : /^[6-9]\d{9}$/.test(digits);
}

module.exports = async (req, res) => {
  function reply(status, reason, body) {
    console.log(req.method, status, reason);
    if (status === 204) return res.status(status).end();
    return res.status(status).json(body);
  }

  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return reply(405, 'method', { error: 'method not allowed' });
  }
  const endpoint = process.env.LEAD_ENDPOINT;
  if (!endpoint) return reply(503, 'unconfigured', { error: 'not configured' });

  // The form sends JSON as text/plain. Also accept parsed JSON requests.
  let data = req.body;
  if (tooLarge(data)) return reply(413, 'size', { error: 'too large' });
  try {
    if (typeof data === 'string' || Buffer.isBuffer(data)) data = JSON.parse(data);
  } catch (err) {
    return reply(400, 'parse', { error: 'invalid' });
  }
  // Honeypot. Renamed from 'company', which browsers and password managers
  // autofill as an organisation field -- a real student could trip it. Accept
  // either name so an older cached page cannot bypass the trap.
  // 204 means "not stored". It tells a bot nothing, and main.js must never show
  // it as success: autofill can still put a real person here.
  if (data && (data.hp_ref || data.company)) return reply(204, 'honeypot');
  if (!data || !validLead(data)) return reply(400, 'validation', { error: 'invalid' });
  if (!validConsent(data)) return reply(400, 'consent', { error: 'invalid' });

  const lead = buildLead(data);
  const id = lead.submission_id;
  // Before the rate limit: repeating an enquiry we already delivered must not
  // turn into a "too many attempts" failure.
  let earlier;
  while (data.dryRun !== true && (earlier = previousForward(id))) {
    if (await earlier.result === 'forwarded') return reply(200, 'duplicate', { ok: true, duplicate: true });
    // It failed. Several retries may have been waiting on it: the first one back
    // sends again, and the rest find that new attempt here and wait for it.
    if (forwards.get(id) === earlier) break;
  }

  const ip = (req.headers['x-forwarded-for'] || '').split(',')[0].trim() ||
    req.socket?.remoteAddress || 'unknown';
  if (rateLimited(ip)) return reply(429, 'limit', { error: 'rate limited' });
  if (data.dryRun === true) return reply(200, 'dry_run', { ok: true, dryRun: true, validated: true });

  const result = forward(endpoint, lead);
  if (id) {
    forwards.delete(id); // re-insert so the Map stays in time order
    forwards.set(id, { time: Date.now(), result });
  }
  const reason = await result;
  if (reason !== 'forwarded') return reply(502, reason, { error: 'upstream failed' });
  return reply(200, reason, { ok: true });
};
