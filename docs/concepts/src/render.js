const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const dir = process.argv[2]; const files = fs.readdirSync(dir).filter(f => f.endsWith('.svg')).sort();
  const b = await chromium.launch(); const pg = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 520, height: 430 } });
  const svgs = files.map(f => fs.readFileSync(path.join(dir, f), 'utf8'));
  for (let i = 0; i < files.length; i++) {
    await pg.setContent(`<html><body style="margin:0">${svgs[i]}</body></html>`);
    await pg.screenshot({ path: path.join(dir, files[i].replace('.svg', '.png')) });
  }
  await pg.setViewportSize({ width: 1640, height: 900 });
  await pg.setContent(`<html><body style="margin:0;padding:8px;background:#f1f3f5;width:1620px">${svgs.map(s => `<div style="display:inline-block;margin:8px">${s}</div>`).join('')}</body></html>`);
  await pg.screenshot({ path: path.join(dir, 'all-concepts.png'), fullPage: true });
  await b.close(); console.log('ok', files.length);
})();
