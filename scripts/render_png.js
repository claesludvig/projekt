// Renderar en HTML-fil till PNG. Användning: node scripts/render_png.js in.html ut.png
const { chromium } = require('playwright');
(async () => {
  const [inp, out] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 960, height: 600 }, deviceScaleFactor: 2 });
  await page.goto('file://' + require('path').resolve(inp));
  await page.locator('svg').screenshot({ path: out });
  await browser.close();
})();
