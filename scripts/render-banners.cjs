// Renders posts/images/banners/*.html to PNG at 2400x1254. Usage: node scripts/render-banners.cjs [slug...]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const dir = path.join(__dirname, '..', 'posts', 'images', 'banners');
const only = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2400, height: 1254 }, deviceScaleFactor: 1 });
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.html'))) {
    const slug = f.slice(0, -5);
    if (only.length && !only.includes(slug)) continue;
    await p.goto('file://' + path.join(dir, f)); await p.waitForTimeout(700);
    await p.screenshot({ path: path.join(dir, slug + '.png') });
  }
  await b.close();
})();
