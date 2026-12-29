// WCAG 2.2 AA audit with axe-core on every page, at a phone and a desktop width,
// in every state a visitor can open: menus, enquiry form and its result panels,
// accordions and elective tabs. Exits 1 on any violation, 2 if a state could not
// be opened, because an unopened menu would otherwise pass by being hidden.
//
// Env: BASE, PAGES, WIDTHS and CHROME narrow or redirect the run. VERBOSE=1 also
// lists best-practice findings and the contrast checks axe could not decide.
const puppeteer = require('puppeteer-core');
const axePath = require.resolve('axe-core/axe.min.js');

const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const BASE = process.env.BASE || 'http://127.0.0.1:8899';
const PAGES = (process.env.PAGES || 'index.html,mba.html,mca.html,bba.html,bca.html,about.html,admissions.html,contact.html,404.html').split(',');
const WIDTHS = (process.env.WIDTHS || '390,1280').split(',').map(Number);
const VERBOSE = process.env.VERBOSE === '1';
const WCAG = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'];

const wait = ms => new Promise(r => setTimeout(r, ms));
const visible = (page, sel) => page.$eval(sel, el => {
  const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
  return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none';
}).catch(() => false);

async function mustShow(page, sel, what) {
  if (!(await visible(page, sel))) throw new Error(`${what}: ${sel} is not visible`);
}

// Opened through the real controls, so a broken control fails the run.
async function openMenu(page) {
  if (await visible(page, '#menuToggle')) {
    await page.click('#menuToggle');
    await mustShow(page, '#menu', 'mobile menu');
  }
}

async function states(page) {
  const list = [['page', async () => {}]];
  if (await visible(page, '#menuToggle')) list.push(['mobile menu', openMenu]);
  const panels = await page.$$eval('#menu button[aria-controls]', bs => bs.map(b => b.getAttribute('aria-controls')));
  if (!panels.length) throw new Error('no menu panels found');
  for (const id of panels) {
    list.push([`menu ${id}`, async p => {
      await openMenu(p);
      await p.click(`#menu button[aria-controls="${id}"]`);
      await mustShow(p, '#' + id, 'menu panel');
    }]);
  }
  list.push(['enquiry form', async p => {
    await p.evaluate(() => document.querySelector('main .js-enquire').click());
    await mustShow(p, '#modal .sheet', 'enquiry form');
  }]);
  // The result panels are shown directly. Nothing is ever submitted.
  list.push(['enquiry form, errors', async p => {
    await p.evaluate(() => {
      document.querySelector('main .js-enquire').click();
      document.querySelectorAll('#lead .err, #lead .hint, #lead select, #failed').forEach(el => { el.hidden = false; });
      document.querySelector('#phone').setAttribute('aria-invalid', 'true');
    });
    await mustShow(p, '#failed', 'failure panel');
  }]);
  list.push(['enquiry form, sent', async p => {
    await p.evaluate(() => {
      document.querySelector('main .js-enquire').click();
      document.querySelector('#formBody').style.display = 'none';
      document.querySelector('#ok').style.display = 'block';
      document.querySelector('#ok').hidden = false;
    });
    await mustShow(p, '#ok', 'success panel');
  }]);
  if (await page.$('main details')) {
    list.push(['accordions open', p => p.$$eval('main details', ds => ds.forEach(d => { d.open = true; }))]);
  }
  const tabs = await page.$$eval('.el-tabs button', bs => bs.map(b => b.dataset.t));
  for (const t of tabs.slice(1)) {
    list.push([`elective tab ${t}`, async p => {
      await p.$eval(`.el-tabs button[data-t="${t}"]`, b => b.click());
      await mustShow(p, `.el-pane[data-t="${t}"]`, 'elective panel');
      const selected = await p.$$eval('.el-tabs [aria-selected="true"]', bs => bs.map(b => b.dataset.t).join());
      if (selected !== t) throw new Error(`tab ${t} opened but "${selected}" is marked selected`);
    }]);
  }
  return list;
}

async function open(browser, pg, w) {
  const page = await browser.newPage();
  // Reduced motion shows every section at once, so nothing is skipped as hidden.
  await page.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]);
  await page.setViewport({ width: w, height: 900 });
  await page.setRequestInterception(true);
  page.on('request', r => {
    if (r.method() !== 'GET' || r.url().includes('/api/')) return r.abort();
    return r.continue();
  });
  await page.goto(`${BASE}/${pg}`, { waitUntil: 'load', timeout: 30000 });
  await page.evaluate(() => document.fonts.ready);
  return page;
}

(async () => {
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new', args: ['--no-sandbox'] });
  let bad = 0, broken = 0, runs = 0;
  for (const pg of PAGES) {
    for (const w of WIDTHS) {
      const probe = await open(browser, pg, w);
      const list = await states(probe);
      await probe.close();
      for (const [name, enter] of list) {
        const page = await open(browser, pg, w);
        try {
          await enter(page);
          await wait(450);
          await page.addScriptTag({ path: axePath });
          const res = await page.evaluate(tags => axe.run(document, {
            runOnly: { type: 'tag', values: tags }, resultTypes: ['violations', 'incomplete'],
          }), VERBOSE ? [...WCAG, 'best-practice'] : WCAG);
          runs++;
          const isWcag = v => v.tags.some(t => WCAG.includes(t));
          const fails = res.violations.filter(isWcag);
          bad += fails.length;
          console.log(`${fails.length ? 'FAIL' : 'PASS'} ${pg} @${w} ${name}`);
          const show = (label, v) => {
            console.log(`  ${label} ${v.id} (${v.impact}): ${v.help}`);
            for (const n of v.nodes.slice(0, VERBOSE ? 50 : 6)) {
              const why = (n.any[0] || n.all[0] || n.none[0] || {}).message || '';
              console.log(`    ${n.target.join(' ')}  ${why}`);
            }
            if (!VERBOSE && v.nodes.length > 6) console.log(`    and ${v.nodes.length - 6} more`);
          };
          fails.forEach(v => show('violation', v));
          if (VERBOSE) {
            res.violations.filter(v => !isWcag(v)).forEach(v => show('best practice', v));
            res.incomplete.forEach(v => show('undecided', v));
          }
        } catch (err) {
          broken++;
          console.log(`ERROR ${pg} @${w} ${name}: ${err.message}`);
        }
        await page.close();
      }
    }
  }
  await browser.close();
  console.log(`\n${runs} audits, ${bad} violation(s), ${broken} state(s) that could not be checked.`);
  process.exit(broken ? 2 : bad ? 1 : 0);
})().catch(e => { console.error('ERROR', e.message); process.exit(2); });
