// Real-viewport visual and overflow check driving the installed Chrome.
// Headless Chrome's --window-size has a ~500px floor, which silently renders
// mobile widths wrong and produced a false overflow report. Puppeteer sets the
// viewport properly, so 320px really is 320px.
const puppeteer = require('puppeteer-core');
const path = require('path');

const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const BASE = process.env.BASE || 'http://127.0.0.1:8899';
const OUT = process.env.OUT || '/tmp/shots';
const PAGES = (process.env.PAGES || 'index.html,mba.html,mca.html,bba.html,bca.html,404.html').split(',');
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
          // Decorative glow and the logo marquee are meant to run past the edge.
          if (el.closest('.track, .glow')) return;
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
  await browser.close();
  if (shots.length) console.log('\nscreenshots:\n  ' + shots.join('\n  '));
  console.log(`\n${failures === 0 ? 'No horizontal overflow at any tested width.' : failures + ' viewport(s) overflow.'}`);
  process.exit(failures ? 1 : 0);
})().catch(e => { console.error('ERROR', e.message); process.exit(2); });
