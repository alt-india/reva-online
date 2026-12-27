// Renders the social share images (og-*.jpg, 1200x630) from the site's own
// artwork. Run only when the design or a programme name changes:
//   python3 -m http.server 8899 &  node tools/make_og_images.js
// The cards carry no fee or date, because a cached share image cannot be corrected.
const puppeteer = require('puppeteer-core');
const path = require('path');

const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const BASE = process.env.BASE || 'http://127.0.0.1:8899';
const OUT = process.env.OUT || path.join(__dirname, '..');
const CARDS = [
  ['home', 'Online degrees from<br>REVA University', 'MBA, MCA, BBA and BCA', 'REVA-University-student.webp'],
  ['mba', 'Online MBA', 'Master of Business Administration', 'mba_reva_student.webp'],
  ['mca', 'Online MCA', 'Master of Computer Applications', 'mca_reva_student.webp'],
  ['bba', 'Online BBA', 'Bachelor of Business Administration', 'bba_reva_student.webp'],
  ['bca', 'Online BCA', 'Bachelor of Computer Applications', 'bca_reva_student.webp'],
];

const html = (title, sub, img, home) => `<!DOCTYPE html><html><head><base href="${BASE}/">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0}
body{width:1200px;height:630px;overflow:hidden;position:relative;background:#121212;color:#fff;font-family:"Plus Jakarta Sans",sans-serif}
.disc{position:absolute;right:70px;bottom:-130px;width:560px;height:560px;border-radius:50%;background:#E22A27}
.who{position:absolute;right:350px;bottom:0;height:570px;transform:translateX(50%)}
.copy{position:absolute;left:72px;top:0;bottom:0;width:640px;display:flex;flex-direction:column;justify-content:center}
.logo{position:absolute;left:72px;top:60px;height:58px}
h1{font-size:${home ? 60 : 92}px;line-height:1.08;letter-spacing:-.03em;font-weight:700}
p{font-size:29px;color:#d2d0ce;margin-top:20px}
.foot{position:absolute;left:72px;bottom:60px;font-size:23px;color:#fff;font-weight:500}
</style></head><body><div class="disc"></div><img class="who" src="${img}">
<img class="logo" src="Reva-logo.svg"><div class="copy"><h1>${title}</h1><p>${sub}</p></div>
<div class="foot">UGC-entitled · NAAC A+</div></body></html>`;

(async () => {
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new' });
  const page = await browser.newPage();
  await page.setViewport({ width: 1200, height: 630 });
  for (const [key, title, sub, img] of CARDS) {
    await page.goto(`${BASE}/robots.txt`);
    await page.setContent(html(title, sub, img, key === 'home'), { waitUntil: 'networkidle0' });
    await page.evaluate(() => document.fonts.ready);
    const f = path.join(OUT, `og-${key}.jpg`);
    await page.screenshot({ path: f, type: 'jpeg', quality: 86 });
    console.log('wrote', f);
  }
  await browser.close();
})().catch(err => { console.error('ERROR', err.message); process.exit(1); });
