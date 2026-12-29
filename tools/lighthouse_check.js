// Mobile Lighthouse against every page: median of RUNS (default 3), exits 1
// below target. Lab data with simulated throttling, not field data.
//
//   node tools/lighthouse_check.js
//
// Env: BASE   test this server instead of the built-in one
//      PORT   built-in server port (default 8916)
//      PAGES  comma-separated subset
//      RUNS   runs per page
//      OUT    directory for each page's median JSON report
//
// The built-in server compresses text the way Vercel does. python -m http.server
// does not, and overstates load time several-fold. It still serves HTTP/1.1 from
// localhost, so treat the numbers as an approximation of the deployed site.
const fs = require('fs');
const http = require('http');
const os = require('os');
const path = require('path');
const zlib = require('zlib');

const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const ROOT = path.join(__dirname, '..');
const PORT = Number(process.env.PORT || 8916);
const RUNS = Number(process.env.RUNS || 3);
const PAGES = (process.env.PAGES || 'index.html,mba.html,mca.html,bba.html,bca.html,about.html,admissions.html,contact.html,404.html').split(',');
const MIN = { performance: 90, accessibility: 95, 'best-practices': 95, seo: 95 };
const MAX = { lcp: 2500, cls: 0.1 };

const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.svg': 'image/svg+xml', '.webp': 'image/webp',
  '.png': 'image/png', '.woff2': 'font/woff2', '.txt': 'text/plain', '.xml': 'application/xml' };
const COMPRESS = new Set(['.html', '.css', '.js', '.svg', '.txt', '.xml']);

function serve() {
  const cache = new Map();
  const server = http.createServer((req, res) => {
    const name = decodeURIComponent(req.url.split('?')[0]).replace(/\/$/, '/index.html');
    const file = path.join(ROOT, name);
    const ext = path.extname(file);
    if (!file.startsWith(ROOT + path.sep) || !TYPES[ext] || !fs.existsSync(file)) {
      res.writeHead(404).end();
      return;
    }
    const head = { 'content-type': TYPES[ext], 'cache-control': 'public, max-age=0, must-revalidate' };
    let body = cache.get(file);
    if (!body) {
      body = fs.readFileSync(file);
      if (COMPRESS.has(ext)) {
        body = zlib.brotliCompressSync(body, { params: { [zlib.constants.BROTLI_PARAM_QUALITY]: 5 } });
      }
      cache.set(file, body);
    }
    if (COMPRESS.has(ext)) head['content-encoding'] = 'br';
    head['content-length'] = body.length;
    res.writeHead(200, head).end(body);
  });
  return new Promise((ok, bad) => server.on('error', bad).listen(PORT, '127.0.0.1', () => ok(server)));
}

// Until the site is approved, robots.txt disallows everything on purpose, which
// fails this one audit. Score SEO without it and say so, rather than letting a
// deliberate block hide a real SEO regression.
function seoWithoutCrawlBlock(lhr) {
  const refs = lhr.categories.seo.auditRefs
    .filter(r => r.weight > 0 && r.id !== 'is-crawlable' && lhr.audits[r.id].score !== null);
  const total = refs.reduce((n, r) => n + r.weight, 0);
  return Math.round(100 * refs.reduce((n, r) => n + r.weight * lhr.audits[r.id].score, 0) / total);
}

function summarise(lhr) {
  if (lhr.runtimeError) throw new Error(lhr.runtimeError.message);
  const score = id => Math.round(lhr.categories[id].score * 100);
  const num = id => lhr.audits[id].numericValue;
  return {
    performance: score('performance'), accessibility: score('accessibility'),
    'best-practices': score('best-practices'), seo: score('seo'),
    blocked: lhr.audits['is-crawlable'].score === 0, seoOpen: seoWithoutCrawlBlock(lhr),
    lcp: num('largest-contentful-paint'), cls: num('cumulative-layout-shift'),
    tbt: num('total-blocking-time'), fcp: num('first-contentful-paint'),
    bytes: num('total-byte-weight'), bench: lhr.environment.benchmarkIndex,
  };
}

// Only two crawl blocks are deliberate: robots.txt before approval, and noindex
// on the 404 page. Anything else, such as a stray noindex, must fail.
async function crawlBlock(base, page) {
  const get = async p => { const r = await fetch(`${base}/${p}`); return { text: await r.text(), tag: r.headers.get('x-robots-tag') || '' }; };
  const [robots, doc] = [await get('robots.txt'), await get(page)];
  const noindex = /<meta[^>]+name="robots"[^>]+noindex/i.test(doc.text) || /noindex/i.test(doc.tag);
  if (page === '404.html') return { allowed: true };
  if (noindex) return { allowed: false, why: 'page is marked noindex' };
  return { allowed: /^Disallow:\s*\/\s*$/mi.test(robots.text), why: 'crawling is blocked, but not by robots.txt' };
}

const median = values => [...values].sort((a, b) => a - b)[Math.floor(values.length / 2)];

(async () => {
  const { default: lighthouse } = await import('lighthouse');
  const { launch } = await import('chrome-launcher');
  const server = process.env.BASE ? null : await serve();
  const base = process.env.BASE || `http://127.0.0.1:${PORT}`;
  const load = () => os.loadavg()[0].toFixed(1);
  console.log(`Lighthouse mobile, simulated throttling, median of ${RUNS}`);
  console.log(`${base}${server ? ' (built-in, brotli)' : ''}  cpus=${os.cpus().length} load=${load()}\n`);
  console.log('page        perf a11y  bp  seo   LCP    CLS    TBT    FCP    KiB   perf runs   load');

  const failures = [];
  let blocked = false;
  for (const page of PAGES) {
    const runs = [];
    for (let i = 0; i < RUNS; i++) {
      // A fresh Chrome per run keeps the cache cold and runs independent.
      const chrome = await launch({ chromePath: CHROME, chromeFlags: ['--headless=new', '--no-sandbox'] });
      try {
        const { lhr } = await lighthouse(`${base}/${page}`, { port: chrome.port, logLevel: 'error',
          onlyCategories: Object.keys(MIN) });
        runs.push({ ...summarise(lhr), lhr });
      } finally {
        await chrome.kill();
      }
    }
    const m = {};
    for (const key of Object.keys(runs[0])) if (typeof runs[0][key] === 'number') m[key] = median(runs.map(r => r[key]));
    const block = runs.some(r => r.blocked) ? await crawlBlock(base, page) : null;
    if (block && block.allowed) { blocked = true; m.seo = m.seoOpen; }
    if (process.env.OUT) {
      const mid = runs.find(r => r.performance === m.performance);
      fs.writeFileSync(path.join(process.env.OUT, page.replace('.html', '.lh.json')), JSON.stringify(mid.lhr));
    }
    const miss = [...Object.keys(MIN).filter(k => m[k] < MIN[k]).map(k => `${k} ${m[k]} < ${MIN[k]}`),
      ...Object.keys(MAX).filter(k => m[k] > MAX[k]).map(k => `${k} ${+m[k].toFixed(3)} > ${MAX[k]}`)];
    if (block && !block.allowed) miss.push(block.why);
    if (miss.length) failures.push(`${page}: ${miss.join(', ')}`);
    const ms = v => `${(v / 1000).toFixed(2)}s`.padStart(6);
    console.log([page.padEnd(11), String(m.performance).padStart(4), String(m.accessibility).padStart(4),
      String(m['best-practices']).padStart(3), String(m.seo).padStart(4), ms(m.lcp), m.cls.toFixed(3).padStart(6),
      `${Math.round(m.tbt)}ms`.padStart(6), ms(m.fcp), String(Math.round(m.bytes / 1024)).padStart(6),
      '  ' + runs.map(r => r.performance).join('/').padEnd(10), load(), ` cpu=${Math.round(m.bench)}`].join(' '));
  }
  if (server) server.close();
  if (blocked) console.log('\nSEO excludes the is-crawlable audit where the block is deliberate: robots.txt before approval, noindex on the 404 page.');
  console.log(failures.length ? `\nBelow target:\n  ${failures.join('\n  ')}` : '\nAll pages meet every target.');
  process.exit(failures.length ? 1 : 0);
})().catch(err => { console.error('ERROR', err.message); process.exit(2); });
