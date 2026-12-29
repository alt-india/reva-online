// Real-viewport visual and overflow check driving the installed Chrome.
// Headless Chrome's --window-size has a ~500px floor, which silently renders
// mobile widths wrong and produced a false overflow report. Puppeteer sets the
// viewport properly, so 320px really is 320px.
const puppeteer = require('puppeteer-core');
const path = require('path');

const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const BASE = process.env.BASE || 'http://127.0.0.1:8899';
const OUT = process.env.OUT || '/tmp/shots';
const PAGES = (process.env.PAGES || 'index.html,mba.html,mca.html,bba.html,bca.html,about.html,admissions.html,contact.html,404.html').split(',');
const WIDTHS = (process.env.WIDTHS || '320,360,390,430,480,600,680,768,820,900,960,1024,1100,1280,1440,1920')
  .split(',').map(Number);

(async () => {
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new',
    args: ['--no-sandbox', '--hide-scrollbars'] });
  let failures = 0;
  const shots = [];
  for (const pg of PAGES) {
    for (const w of WIDTHS) {
      const page = await browser.newPage();
      await page.setViewport({ width: w, height: 900, deviceScaleFactor: 1 });
      await page.goto(`${BASE}/${pg}`, { waitUntil: 'networkidle2', timeout: 30000 });
      await new Promise(r => setTimeout(r, 400));
      const res = await page.evaluate(() => {
        const vw = window.innerWidth;
        const bad = [];
        document.querySelectorAll('body *').forEach(el => {
          const cs = getComputedStyle(el);
          if (cs.display === 'none' || cs.visibility === 'hidden') return;
          // Elements deliberately parked off-canvas (slide-out nav, skip link).
          if (el.closest('.modal, .skip-link')) return;
          // Content inside a horizontal scroller is reachable by scrolling it.
          // overflow:hidden is not excused: that is how real clipping hides.
          for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
            if (/auto|scroll/.test(getComputedStyle(p).overflowX)) return;
          }
          const r = el.getBoundingClientRect();
          if (r.width > 0 && r.height > 0 && r.right > vw + 1) {
            bad.push(`${el.tagName.toLowerCase()}.${String(el.className||'').split(' ')[0]}@${Math.round(r.right)}`);
          }
        });
        return { vw, scrollW: document.documentElement.scrollWidth, bad: bad.slice(0, 6), n: bad.length };
      });
      const over = res.scrollW > res.vw + 1 || res.n > 0;
      if (over) failures++;
      console.log(`${over ? 'FAIL' : 'PASS'} ${pg} @${w}  vw=${res.vw} scrollW=${res.scrollW} overflow=${res.n}` +
                  (res.n ? `  ${res.bad.join(' | ')}` : ''));
      if (process.env.SHOOT && [390, 1280].includes(w)) {
        // Scroll through once so reveal-on-scroll sections and lazy images load.
        await page.evaluate(async () => {
          for (let y = 0; y < document.body.scrollHeight; y += 400) {
            window.scrollTo({ top: y, behavior: 'instant' }); await new Promise(r => setTimeout(r, 60));
          }
          window.scrollTo({ top: 0, behavior: 'instant' }); await new Promise(r => setTimeout(r, 900));
        });
        const f = path.join(OUT, `${pg.replace('.html','')}-${w}.png`);
        await page.screenshot({ path: f, fullPage: process.env.FULL === '1' });
        shots.push(f);
      }
      await page.close();
    }
  }
  // Every banner fills the window, at the same height on every page. 640px is the
  // floor in style.css, for windows too short to fit the words.
  const BANNERS = [[320, 568], [360, 640], [390, 664], [390, 844], [430, 932], [768, 1024], [901, 640],
    [1024, 768], [1280, 640], [1366, 640], [1440, 800], [1440, 900], [1920, 1080]];
  for (const [w, h] of BANNERS) {
    const want = Math.max(h, 640);
    for (const pg of ['index', 'mba', 'mca', 'bba', 'bca', 'about', 'admissions', 'contact'].filter(p => PAGES.includes(`${p}.html`))) {
      const page = await browser.newPage();
      await page.setViewport({ width: w, height: h, deviceScaleFactor: 1 });
      await page.goto(`${BASE}/${pg}.html`, { waitUntil: 'networkidle2', timeout: 30000 });
      const got = await page.evaluate(() => {
        // On one column the duration and fee strip follows the banner.
        const first = document.querySelector('.p-hero-first');
        const el = first && first.getClientRects().length ? first : document.querySelector('.hero,.p-hero');
        const btn = el.querySelector('.hero-ctas .btn');
        const cta = btn.getBoundingClientRect();
        // What is painted at the button's corners: catches it being clipped or covered.
        const seen = [[cta.left + 6, cta.top + 6], [cta.right - 6, cta.bottom - 6]]
          .every(([x, y]) => btn.contains(document.elementFromPoint(x, y)));
        const box = el.getBoundingClientRect();
        const words = [...el.querySelectorAll('.hero-copy, .p-hero-copy, .p-hero-more')]
          .every(c => c.getBoundingClientRect().bottom <= box.bottom + 1);
        return { height: Math.round(box.height), cta: Math.round(cta.bottom), seen, words };
      });
      const ok = Math.abs(got.height - want) <= 1 && got.seen && got.words;
      if (!ok) failures++;
      console.log(`${ok ? 'PASS' : 'FAIL'} ${pg}.html banner @${w}x${h}  height=${got.height} want=${want} applyNowBottom=${got.cta} applyNowVisible=${got.seen} wordsInside=${got.words}`);
      await page.close();
    }
  }
  await browser.close();
  if (shots.length) console.log('\nscreenshots:\n  ' + shots.join('\n  '));
  console.log(`\n${failures === 0 ? 'No horizontal overflow at any tested width, and every banner fills the screen.' : failures + ' check(s) failed.'}`);
  process.exit(failures ? 1 : 0);
})().catch(e => { console.error('ERROR', e.message); process.exit(2); });
