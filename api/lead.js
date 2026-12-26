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

function validLead({ name, phone, cc, email = '' }) {
  if (typeof name !== 'string' || !name.trim()) return false;
  if (typeof email !== 'string' || (email && !/@.*\./.test(email))) return false;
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
  try {
    if (typeof data === 'string' || Buffer.isBuffer(data)) data = JSON.parse(data);
  } catch (err) {
    return reply(400, 'parse', { error: 'invalid' });
  }
  if (data && data.company) return reply(204, 'honeypot');
  if (!data || !validLead(data)) return reply(400, 'validation', { error: 'invalid' });

  const ip = (req.headers['x-forwarded-for'] || '').split(',')[0].trim() ||
    req.socket?.remoteAddress || 'unknown';
  if (rateLimited(ip)) return reply(429, 'limit', { error: 'rate limited' });
  if (data.dryRun === true) return reply(200, 'dry_run', { ok: true, dryRun: true, validated: true });

  try {
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify(data)
    });
    if (!response.ok) return reply(502, 'upstream_status', { error: 'upstream failed' });
  } catch (err) {
    return reply(502, 'upstream_network', { error: 'upstream failed' });
  }
  return reply(200, 'forwarded', { ok: true });
};
