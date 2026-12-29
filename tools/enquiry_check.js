// Drives the enquiry form in the installed Chrome at phone and desktop sizes.
//   node tools/enquiry_check.js
// OUT=<dir> also saves screenshots. VERBOSE=1 lists passes too.
//
// It serves this checkout itself on a free port. A shared fixed port once meant
// another checkout's pages were being tested.
//
// Nothing real is sent: /api/lead is answered here, and every request to another
// host is blocked. The page's 12 second timeout is shortened so a run is quick.
const puppeteer = require('puppeteer-core');
const path = require('path');
const fs = require('fs');
const http = require('http');

const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const ROOT = path.join(__dirname, '..');
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml',
  '.webp': 'image/webp', '.png': 'image/png' };
const OUT = process.env.OUT;
const PAGES = ['index.html', 'mba.html', 'mca.html', 'bba.html', 'bca.html',
  'about.html', 'admissions.html', 'contact.html', '404.html'];
const SIZES = [
  { name: 'phone', width: 390, height: 844, isMobile: true, hasTouch: true },
  { name: 'small phone', width: 320, height: 568, isMobile: true, hasTouch: true },
  { name: 'desktop', width: 1280, height: 800 }
];
const PERSON = { name: 'Synthetic Person', phone: '6999999987', email: 'person@example.invalid', city: 'Testville' };
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

let passed = 0, failed = 0;
function check(ok, label, detail) {
  if (ok) passed++; else failed++;
  if (!ok || process.env.VERBOSE) {
    console.log((ok ? 'PASS ' : 'FAIL ') + label + (ok || detail === undefined ? '' : '  got ' + JSON.stringify(detail)));
  }
}

const OK = { status: 200, contentType: 'application/json', body: '{"ok":true}' };
const FAIL = { status: 502, contentType: 'application/json', body: '{"error":"upstream failed"}' };

(async () => {
  const server = http.createServer((req, res) => {
    const file = path.join(ROOT, path.basename(new URL(req.url, 'http://x').pathname));   // the site is flat
    fs.readFile(file, (err, body) => {
      res.writeHead(err ? 404 : 200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
      res.end(body);
    });
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const BASE = 'http://127.0.0.1:' + server.address().port;
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new', args: ['--no-sandbox'] });

  // reply: a response, 'hang', 'offline', or a function of the attempt number.
  async function open(size, url, { reply = OK, setup, referer } = {}) {
    const context = await browser.createBrowserContext();
    const page = await context.newPage();
    const { name, ...viewport } = size;
    await page.setViewport(viewport);
    const s = { page, sent: [], reply, errors: [], close: () => context.close() };
    page.on('pageerror', err => s.errors.push(String(err)));
    await page.setRequestInterception(true);
    page.on('request', async req => {
      const target = new URL(req.url());
      if (target.pathname === '/api/lead') {
        s.sent.push(JSON.parse(req.postData()));
        const answer = await (typeof s.reply === 'function' ? s.reply(s.sent.length) : s.reply);
        if (answer === 'hang') return;
        if (answer === 'offline') return req.abort('internetdisconnected').catch(() => {});
        await wait(120);
        return req.respond(answer).catch(() => {});
      }
      if (target.origin !== new URL(BASE).origin) return req.abort().catch(() => {});
      req.continue().catch(() => {});
    });
    await page.evaluateOnNewDocument(() => {
      const real = window.setTimeout;
      window.setTimeout = (fn, ms, ...rest) => real(fn, ms === 12000 ? 400 : ms, ...rest);
      window.events = [];
      window.gtag = (kind, name, params) => window.events.push({ name, ...params });
    });
    if (setup) await page.evaluateOnNewDocument(setup);
    await page.goto(BASE + '/' + url, { waitUntil: 'load', referer });
    return s;
  }
  const openForm = async page => {
    await page.evaluate(() => document.querySelector('main .js-enquire, .js-enquire').click());
    await page.waitForFunction(() => document.activeElement.id === 'name');
    await wait(400);   // opening animation
  };
  async function fill(page, values = PERSON) {
    for (const [id, value] of Object.entries(values)) {
      await page.$eval('#' + id, el => { el.value = ''; });
      await page.type('#' + id, value);
    }
    if (!await page.$eval('#consent', el => el.checked)) await page.click('#consent');
  }
  const submit = page => page.click('#leadSubmit');
  const state = page => page.evaluate(() => {
    const seen = q => { const el = document.querySelector(q); return !!el && el.getClientRects().length > 0; };
    return {
      ok: seen('#ok'), failed: seen('#failed'), form: seen('#formBody'), why: document.querySelector('#failedWhy').textContent,
      focus: document.activeElement.id || document.activeElement.className || document.activeElement.tagName,
      submits: [...document.querySelectorAll('#lead [type="submit"]')].filter(el => el.getClientRects().length)
        .map(el => el.textContent.trim() + (el.getAttribute('aria-disabled') === 'true' ? ' (busy)' : '')).join()
    };
  });
  const settled = page => page.waitForFunction(() =>
    [...document.querySelectorAll('#ok, #failed')].some(el => el.getClientRects().length));
  const shot = async (page, size, name) => {
    if (OUT) await page.screenshot({ path: path.join(OUT, `${name}-${size.width}.png`) });
  };

  for (const size of SIZES) {
    const at = label => `[${size.name}] ${label}`;

    // ---------------------------------------------------------- every trigger
    for (const file of PAGES) {
      const s = await open(size, file), { page } = s;
      const count = await page.$$eval('.js-enquire', els => els.length);
      let used = 0;
      const hidden = [];
      for (let i = 0; i < count; i++) {
        // Bring the trigger on screen the way a visitor would.
        const where = await page.evaluate(i => {
          const el = document.querySelectorAll('.js-enquire')[i];
          window.trigger = el;
          const panel = el.closest('.drop');
          return { panel: panel && panel.id, menu: !!el.closest('.site-header'), bar: !!el.closest('.m-bar') };
        }, i);
        if (where.menu) {
          if (size.width < 1024) await page.click('#menuToggle');
          if (where.panel) await page.click(`[aria-controls="${where.panel}"]`);
          await wait(100);
        }
        if (!where.menu) {
          await page.evaluate(bar => bar ? scrollTo({ top: 900, behavior: 'instant' })
            : window.trigger.scrollIntoView({ block: 'center', behavior: 'instant' }), where.bar);
          await wait(where.bar ? 500 : 60);
        }
        const point = await page.evaluate(() => {
          const r = window.trigger.getBoundingClientRect(), x = r.x + r.width / 2, y = r.y + r.height / 2;
          const hit = document.elementFromPoint(x, y);
          const rendered = r.width > 0 && getComputedStyle(window.trigger).visibility === 'visible';
          return { rendered, x, y, hit: !!hit && window.trigger.contains(hit), over: hit && (hit.id || hit.className) };
        });
        const label = at(`${file} trigger ${i} ${await page.evaluate(() => window.trigger.textContent.trim().slice(0, 24))}`);
        if (!point.rendered) {
          hidden.push(await page.evaluate(() => window.trigger.textContent.trim().replace(/\s+/g, ' ')));
          continue;   // not offered at this width
        }
        used++;
        check(point.hit, label + ': can be clicked', point);
        if (point.hit) await page.mouse.click(point.x, point.y);
        else await page.evaluate(() => window.trigger.click());
        await page.waitForFunction(() => document.activeElement.id === 'name', { timeout: 1500 }).catch(() => {});
        const opened = await page.evaluate(() => ({
          show: document.querySelector('#modal').classList.contains('show'), focus: document.activeElement.id,
          programme: document.querySelector('#programme').value,
          expected: window.trigger.dataset.prog || document.body.dataset.prog || ''
        }));
        check(opened.show && opened.focus === 'name', label + ': opens with focus on the name', opened);
        check(opened.programme === opened.expected, label + ': preselects the programme', opened);
        await page.keyboard.press('Escape');
        await wait(450);
        const closed = await page.evaluate(() => {
          const el = document.activeElement, r = el.getBoundingClientRect(), css = getComputedStyle(el);
          return { show: document.querySelector('#modal').classList.contains('show'),
            back: el === window.trigger || !!el.closest('.site-header'), focus: el.id || el.className || el.tagName,
            onScreen: r.width > 0 && r.right > 0 && r.left < innerWidth && css.visibility === 'visible' };
        });
        check(!closed.show, label + ': Escape closes');
        check(closed.back && closed.onScreen, label + ': focus returns somewhere visible', closed);
      }
      console.log(at(`${file}: ${used} of ${count} triggers offered and opened` + (hidden.length ? `; hidden at this width: ${hidden.join(', ')}` : '')));
      check(!s.errors.length, at(file + ': no page errors'), s.errors);
      await s.close();
    }

    // ---------------------------------------------------------- programme from one opener to the next
    for (const [file, own] of [['index.html', ''], ['mca.html', 'MCA']]) {
      const s = await open(size, file), { page } = s;
      const openWith = async named => {
        await page.evaluate(named => {
          const real = named && document.querySelector(`.js-enquire[data-prog="${named}"]`);
          const el = real || document.querySelector('main .js-enquire:not([data-prog])');
          // Only the homepage has a button that names a programme; elsewhere lend it to one.
          if (named && !real) el.dataset.prog = named;
          el.click();
          if (named && !real) delete el.dataset.prog;
        }, named);
        await page.waitForFunction(() => document.activeElement.id === 'name');
        return page.$eval('#programme', el => el.value);
      };
      const close = () => page.keyboard.press('Escape');
      const named = await openWith('MBA'); await close();
      const general = await openWith(); await close();
      check(named === 'MBA' && general === own, at(file + ': a named opener does not carry over to a general one'), { named, general });
      await openWith(); await page.select('#programme', 'BBA'); await close();
      const kept = await openWith(); await close();
      check(kept === 'BBA', at(file + ': a programme the visitor chose is kept'), kept);
      const latest = await openWith('MBA'); await close();
      const after = await openWith(); await close();
      check(latest === 'MBA' && after === own, at(file + ': a later named opener wins'), { latest, after });
      await s.close();
    }

    // ---------------------------------------------------------- focus trap, layout, input types
    {
      const s = await open(size, 'mba.html'), { page } = s;
      await openForm(page);
      await shot(page, size, 'form');
      for (const back of [false, true]) {
        const stops = [];
        if (back) await page.keyboard.down('Shift');
        for (let i = 0; i < 14; i++) {
          await page.keyboard.press('Tab');
          stops.push(await page.evaluate(() => document.querySelector('#modal').contains(document.activeElement)
            ? document.activeElement.id : 'OUTSIDE'));
        }
        if (back) await page.keyboard.up('Shift');
        check(!stops.includes('OUTSIDE') && stops.includes('leadSubmit') && stops.includes('mClose') && !stops.includes('hp_ref'),
          at('focus stays in the form, Tab ' + (back ? 'backwards' : 'forwards')), stops);
      }
      const layout = await page.evaluate(() => {
        const sheet = document.querySelector('.sheet'), box = sheet.getBoundingClientRect();
        const shown = [...sheet.querySelectorAll('input, select, button, a')].filter(el => el.getClientRects().length && !el.closest('.hp'));
        return {
          overflow: sheet.scrollWidth - sheet.clientWidth,
          outside: shown.filter(el => { const r = el.getBoundingClientRect(); return r.left < box.left || r.right > box.right + 1; }).map(el => el.id),
          small: shown.filter(el => el.matches('input:not([type=checkbox]), select') && parseFloat(getComputedStyle(el).fontSize) < 16).map(el => el.id),
          types: ['name', 'phone', 'email', 'city'].map(id => { const el = document.querySelector('#' + id); return [el.type, el.inputMode, el.autocomplete].join('/'); }).join(' '),
          reach: sheet.getBoundingClientRect().bottom <= innerHeight && sheet.getBoundingClientRect().top >= 0
        };
      });
      check(layout.overflow <= 0 && !layout.outside.length, at('no sideways overflow in the form'), layout);
      check(layout.reach, at('form fits the screen and scrolls inside itself'), layout);
      if (size.isMobile) check(!layout.small.length, at('fields are 16px, so iOS does not zoom'), layout.small);
      check(layout.types === 'text//name tel/numeric/tel-national email//email text//address-level2',
        at('fields ask for the right phone keyboard'), layout.types);
      await page.mouse.click(4, 4);
      check(!await page.$eval('#modal', el => el.classList.contains('show')), at('clicking outside closes'));
      await openForm(page);
      await page.click('#mClose');
      check(!await page.$eval('#modal', el => el.classList.contains('show')), at('close button closes'));
      await s.close();
    }

    // ---------------------------------------------------------- invalid fields
    {
      const s = await open(size, 'mba.html'), { page } = s;
      await openForm(page);
      const field = id => page.evaluate(id => {
        const el = document.querySelector('#' + id);
        const err = (el.getAttribute('aria-describedby') || '').split(' ').map(x => document.getElementById(x))
          .find(x => x && x.classList.contains('err'));
        const box = err && err.getBoundingClientRect(), sheet = document.querySelector('.sheet').getBoundingClientRect();
        return { invalid: el.getAttribute('aria-invalid') === 'true', message: err && !err.hidden ? err.textContent : '',
          focused: document.activeElement === el, inView: !!box && box.bottom <= sheet.bottom && (el.closest('.consent') || el.closest('.field').querySelector('label')).getBoundingClientRect().top >= sheet.top };
      }, id);
      const events = () => page.evaluate(() => window.events.splice(0).filter(e => e.name === 'enquiry_invalid').map(e => e.field).join());

      await submit(page);
      for (const id of ['name', 'phone', 'consent']) {
        const f = await field(id);
        check(f.invalid && f.message, at('empty form: message on ' + id), f);
      }
      check((await field('name')).focused, at('empty form: focus on the first problem'));
      const all = await events();
      check(all === 'name,phone,consent', at('empty form: enquiry_invalid for each'), all);
      await shot(page, size, 'errors');

      const cases = [
        ['name', async () => { await page.$eval('#name', el => { el.value = '   '; }); }],
        ['phone', async () => { await page.$eval('#phone', el => { el.value = ''; }); }],
        ['phone', async () => { await page.$eval('#phone', el => { el.value = ''; }); await page.type('#phone', '12345'); }],
        ['phone', async () => { await page.$eval('#phone', el => { el.value = ''; }); await page.type('#phone', '5999999999'); }],
        ['consent', async () => { await page.click('#consent'); }]
      ];
      for (const [id, spoil] of cases) {
        await fill(page);
        await spoil();
        await events();
        await submit(page);
        const f = await field(id), sentEvents = await events();
        check(f.invalid && f.message && f.focused && f.inView && sentEvents === id, at('only ' + id + ' is reported and focused'), { ...f, sentEvents });
      }
      await page.click('#consent');
      check(!(await field('consent')).invalid, at('fixing consent clears its message'));

      await page.select('#cc', 'other');
      await events();
      await submit(page);
      const country = await field('ccMore'), countryEvents = await events();
      check(country.invalid && country.focused && country.message && countryEvents === 'country', at('missing country is reported'), { ...country, countryEvents });
      await page.select('#ccMore', '977');
      check(!(await field('ccMore')).invalid, at('choosing a country clears its message'));
      await page.select('#cc', '91');

      for (const pasted of ['+91 69999 99987', '0091 6999999987', '06999999987', '69999-99987']) {
        await page.$eval('#phone', (el, text) => {
          el.value = ''; el.focus();
          const clipboardData = new DataTransfer(); clipboardData.setData('text', text);
          el.dispatchEvent(new ClipboardEvent('paste', { clipboardData, bubbles: true, cancelable: true }));
        }, pasted);
        const got = await page.$eval('#phone', el => el.value);
        check(got === PERSON.phone, at('pasting ' + pasted), got);
      }
      check(!s.sent.length, at('nothing is sent while a field is invalid'), s.sent.length);
      await s.close();
    }

    // ---------------------------------------------------------- success, double click, cleared afterwards
    {
      const s = await open(size, 'mba.html?token=private#secret'), { page } = s;
      await openForm(page);
      await fill(page);
      await page.click('#leadSubmit', { count: 2, delay: 5 });
      const busy = await state(page);
      check(busy.submits === 'Sending… (busy)' && busy.focus === 'leadSubmit', at('button shows it is sending'), busy);
      await page.keyboard.press('Enter');
      await settled(page);
      const done = await state(page);
      check(done.ok && !done.failed && !done.form && done.focus === 'ok', at('success panel shown and focused'), done);
      check(s.sent.length === 1, at('double click and Enter send once'), s.sent.length);
      const lead = s.sent[0];
      check(lead.name === PERSON.name && lead.phone === PERSON.phone && lead.cc === '91' && lead.programme === 'MBA' && lead.consent === 'yes'
        && lead.consent_version && /^[0-9a-f]{32}$/.test(lead.submission_id), at('payload is complete'), lead);
      check(!/private|secret/.test(JSON.stringify(lead)) && lead.page === BASE + '/mba.html', at('no query or fragment in the payload'), lead.page);
      const clipped = () => page.$$eval('.sheet .btn, .sheet h3', els => els.filter(el => el.getClientRects().length && el.scrollWidth > el.clientWidth).map(el => el.textContent.trim()));
      check(!(await clipped()).length, at('no clipped text in the success panel'), await clipped());
      await shot(page, size, 'success');
      await page.keyboard.press('Tab');
      check((await state(page)).focus === 'waBtn', at('Tab from the success panel reaches WhatsApp'));
      await page.keyboard.press('Escape');
      const links = await page.$$eval('#waBtn, #failedWa', as => as.map(a => a.href));
      check(links.every(href => !href.includes('text=')), at('closing the form clears the name from the WhatsApp links'), links);
      await openForm(page);
      const again = await page.evaluate(() => ['name', 'phone', 'email', 'city', 'startWhen'].map(id => document.getElementById(id).value).join('')
        + (document.querySelector('#consent').checked ? 'consent' : '') + '|' + document.querySelector('#programme').value);
      check(again === '|MBA' && (await state(page)).form && (await state(page)).submits === 'Request a callback', at('reopened form is empty with the programme set'), again);
      await s.close();
    }

    // ---------------------------------------------------------- failures and retries
    const failures = [
      ['502', FAIL, 2, /our side/],
      ['timeout', 'hang', 2, /our side/],
      ['offline', 'offline', 2, /offline/],
      ['429', { status: 429, contentType: 'application/json', body: '{}' }, 1, /many attempts/],
      ['400', { status: 400, contentType: 'application/json', body: '{}' }, 1, /could not be accepted/],
      ['honeypot 204', { status: 204 }, 1, /could not confirm/],
      ['200 HTML page', { status: 200, contentType: 'text/html', body: '<html>Sign in</html>' }, 1, /our side/]
    ];
    for (const [name, reply, attempts, message] of failures) {
      const s = await open(size, 'bca.html', { reply }), { page } = s;
      await openForm(page);
      await fill(page);
      if (name === 'honeypot 204') await page.$eval('#hp_ref', el => { el.value = 'autofilled'; });
      if (name === 'offline') await page.setOfflineMode(true);
      await submit(page);
      await settled(page);
      const f = await state(page);
      check(f.failed && !f.ok && !f.form && message.test(f.why) && f.focus === 'failed' && f.submits === 'Try again',
        at(name + ': failure replaces the form, with one submit button'), f);
      check(s.sent.length === attempts, at(name + ': number of attempts'), s.sent.length);
      check(await page.$eval('#name', el => el.value) === PERSON.name, at(name + ': details are kept'));
      const visible = await page.$eval('#failedWhy', el => { const r = el.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; });
      check(visible, at(name + ': message is on screen'));
      if (name === '502') await shot(page, size, 'failed');

      await page.setOfflineMode(false);
      if (name === '502') {
        await page.click('#failedRetry');
        check((await state(page)).submits === 'Sending… (busy)', at('Try again shows it is sending'));
        await page.waitForFunction(() => document.activeElement.id === 'failed');
        check((await state(page)).submits === 'Try again', at('a second failure is announced again'));
      }
      s.reply = OK;
      await page.click('#failed button[type="submit"]');
      check((await state(page)).focus === 'failedRetry', at(name + ': focus is kept during Try again'));
      await page.waitForFunction(() => document.activeElement.id === 'ok');
      check((await state(page)).ok, at(name + ': Try again succeeds'));
      const ids = new Set(s.sent.map(lead => lead.submission_id));
      check(ids.size === 1, at(name + ': same submission id throughout'), [...ids]);
      if (name === 'honeypot 204') check(s.sent[0].hp_ref === 'autofilled' && !s.sent[1].hp_ref, at('honeypot is emptied for the retry'));
      await s.close();
    }
    {
      const s = await open(size, 'bca.html', { reply: attempt => attempt === 1 ? FAIL : OK }), { page } = s;
      await openForm(page);
      await fill(page);
      await submit(page);
      await settled(page);
      check((await state(page)).ok && s.sent.length === 2, at('one 502 is retried without the visitor noticing'), s.sent.length);
      await s.close();
    }
    {
      const s = await open(size, 'bca.html', { reply: FAIL }), { page } = s;
      await openForm(page);
      await fill(page);
      await submit(page);
      await settled(page);
      await page.click('#failedEdit');
      const editing = await state(page);
      check(editing.form && !editing.failed && editing.focus === 'name' && editing.submits === 'Request a callback',
        at('Review my details returns to the form'), editing);
      await fill(page, { phone: '6999999988' });
      s.reply = OK;
      await submit(page);
      await settled(page);
      check((await state(page)).ok && s.sent[2].phone === '6999999988' && s.sent[2].submission_id !== s.sent[0].submission_id,
        at('a corrected number is a new submission, not a duplicate'), s.sent.map(lead => lead.submission_id));
      await s.close();
    }

    // ---------------------------------------------------------- closing while it is still sending
    for (const [edit, answer] of [[false, OK], [true, OK], [true, { status: 400, body: '{}' }]]) {
      let release;
      const held = new Promise(resolve => { release = resolve; });
      // Undo the shortened timeout, so the request is still waiting when the form reopens.
      const setup = () => { const short = window.setTimeout; window.setTimeout = (fn, ms, ...rest) => short(fn, ms === 12000 ? 12001 : ms, ...rest); };
      const s = await open(size, 'bca.html', { reply: () => held, setup }), { page } = s;
      await openForm(page);
      await fill(page);
      await submit(page);
      await page.keyboard.press('Escape');
      await openForm(page);
      if (edit) await page.$eval('#city', el => { el.value = 'Mysuru'; });
      release(answer);
      await page.waitForFunction(() => !document.querySelector('#leadSubmit[aria-disabled="true"]'));
      await wait(100);
      const now = await state(page);
      const city = await page.$eval('#city', el => el.value);
      const links = await page.$$eval('#waBtn, #failedWa', all => all.map(el => el.href));
      if (edit) check(now.form && !now.ok && city === 'Mysuru' && !links.some(href => href.includes('text=')),
        at('a late ' + answer.status + ' leaves a reopened, edited form and its WhatsApp links alone'), { now, city, links });
      else check(now.ok && !now.form, at('a late answer shows in a reopened, unchanged form'), now);
      await s.close();
    }

    // ---------------------------------------------------------- attribution across pages
    {
      // An http referrer, because Chrome withholds an https one from a local http page.
      const s = await open(size, 'index.html?utm_source=google&utm_campaign=mba-dec&gclid=g1&token=private&utm_content=https%3A%2F%2Fa.example%2F%3Fk%3Dprivate',
        { referer: 'http://www.google.com/search?q=private' }), { page } = s;
      await page.goto(BASE + '/mca.html', { referer: BASE + '/index.html' });
      await openForm(page);
      await fill(page);
      await submit(page);
      await settled(page);
      const a = s.sent[0];
      check(a.utm_source === 'google' && a.utm_campaign === 'mba-dec' && a.gclid === 'g1' && a.referrer === 'http://www.google.com'
        && !JSON.stringify(a).includes('private'), at('campaign and referrer survive a page change'), a);
      await page.goto(BASE + '/bba.html?utm_source=meta');
      const saved = await page.evaluate(() => sessionStorage.getItem('reva_attribution'));
      check(saved === '{"utm_source":"meta"}', at('a new campaign replaces the old one'), saved);
      await s.close();
    }
    for (const [name, setup] of [
      ['blocked', () => Object.defineProperty(window, 'sessionStorage', { get() { throw new Error('blocked'); } })],
      ['damaged', () => { if (!sessionStorage.getItem('reva_attribution')) sessionStorage.setItem('reva_attribution', '{nope'); }]
    ]) {
      const s = await open(size, 'mca.html?utm_source=google', { setup }), { page } = s;
      await openForm(page);
      await fill(page);
      await submit(page);
      await settled(page);
      check((await state(page)).ok && s.sent[0].utm_source === 'google' && !s.errors.length, at(name + ' storage does not break the form'), s.errors);
      await s.close();
    }

    // ---------------------------------------------------------- MBA specialization state
    {
      const s = await open(size, 'mba.html#finance-marketing'), { page } = s;
      const spec = () => page.evaluate(() => {
        const on = q => [...document.querySelectorAll(q)].filter(el => el.classList.contains('on'));
        return [location.hash, document.querySelector('#specTitle').textContent, on('.specs-inline a').map(a => a.hash).join(),
          on('.el-tabs button').map(b => b.dataset.t).join(), on('.el-pane').map(p => p.dataset.t).join()].join(' | ');
      });
      // Names come from the tabs, so a wording change does not look like a fault.
      const names = await page.$$eval('.el-tabs button', els => Object.fromEntries(els.map(b => [b.dataset.t, b.textContent])));
      const expect = id => `#${id} | ${names[id]} | #${id} | ${id} | ${id}`;
      const steps = [
        ['a specialization link', async () => {}, expect('finance-marketing')],
        ['another tab', () => page.evaluate(() => document.querySelector('.el-tabs [data-t="hr-marketing"]').click()), expect('hr-marketing')],
        ['a link under the heading', () => page.evaluate(() => document.querySelector('.specs-inline a[href="#finance-human-resource"]').click()), expect('finance-human-resource')],
        ['back', () => page.evaluate(() => history.back()), expect('hr-marketing')],
        ['back again', () => page.evaluate(() => history.back()), expect('finance-marketing')],
        ['forward', () => page.evaluate(() => history.forward()), expect('hr-marketing')]
      ];
      for (const [name, act, want] of steps) {
        await act();
        await wait(150);
        const got = await spec();
        check(got === want, at('MBA page agrees after ' + name), got);
      }
      const before = await page.evaluate(() => { document.querySelector('.el-tabs .on').focus(); return history.length; });
      for (const [key, want] of [['ArrowRight', 'finance-business-analytics'], ['ArrowLeft', 'hr-marketing'],
        ['Home', 'finance-business-analytics'], ['ArrowRight', 'finance-human-resource'], ['End', 'hr-marketing']]) {
        await page.keyboard.press(key);
        const got = await page.evaluate(() => ({
          focus: document.activeElement.dataset.t, hash: location.hash.slice(1), history: history.length,
          pane: [...document.querySelectorAll('.el-pane')].filter(p => p.getClientRects().length).map(p => p.dataset.t).join(),
          selected: [...document.querySelectorAll('.el-tabs [aria-selected="true"]')].map(b => b.dataset.t).join(),
          stops: [...document.querySelectorAll('.el-tabs button')].filter(b => b.tabIndex === 0).map(b => b.dataset.t).join()
        }));
        check([got.focus, got.hash, got.pane, got.selected, got.stops].every(v => v === want) && got.history === before,
          at('tabs: ' + key + ' moves to ' + want), got);
      }
      await s.close();
    }
  }

  await browser.close();
  server.close();
  console.log(`\n${passed + failed} checks: ${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})().catch(err => { console.error('ERROR', err); process.exit(2); });
