// Draws static/images/og.png (1200x630) with the site title from hugo.toml,
// in Pretendard Bold from static/fonts/pretendard/.
//
// Usage (from site/, the Hugo root; playwright-core is not a repo dependency):
//   npm i --prefix /tmp/og playwright-core
//   NODE_PATH=/tmp/og/node_modules node tools/og-image/og.js
// It uses Playwright's cached Chromium (npx playwright install chromium once).
const { execSync } = require('child_process');
const path = require('path');
const { chromium } = require('playwright-core');

const root = path.resolve(__dirname, '../..');
const title = JSON.parse(execSync('hugo config --format json', { cwd: root })).title;
const css = 'file://' + path.join(root, 'static/fonts/pretendard/pretendardvariable-dynamic-subset.css');
const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const html = `<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="${css}">
<style>html,body{margin:0}body{width:1200px;height:630px;display:flex;align-items:center;justify-content:center;background:#fff;color:#222;font-family:"Pretendard Variable",sans-serif}
h1{font-size:120px;font-weight:700;letter-spacing:-0.02em;margin:0;white-space:nowrap}</style></head>
<body><h1>${esc(title)}</h1></body></html>`;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await page.setContent(html, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const ok = await page.evaluate(t => document.fonts.check('700 120px "Pretendard Variable"', t), title);
  const width = await page.evaluate(() => document.querySelector('h1').getBoundingClientRect().width);
  if (!ok) throw new Error('Pretendard did not load');
  if (width > 1100) throw new Error(`title is ${Math.round(width)}px wide, too wide for 1200px`);
  const out = path.join(root, 'static/images/og.png');
  await page.screenshot({ path: out });
  console.log(`wrote ${out}: "${title}", text width ${Math.round(width)}px`);
  await browser.close();
})().catch(e => { console.error(e.message); process.exit(1); });
