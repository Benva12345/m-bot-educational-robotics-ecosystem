import { chromium } from 'playwright';
const [scene, times, out] = [process.argv[2], process.argv[3].split(',').map(Number), process.argv[4]];
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
const errs = []; p.on('pageerror', (e) => errs.push(String(e))); p.on('console', (m) => m.type() === 'error' && errs.push(m.text()));
await p.goto(`http://localhost:8765/web/index.html?scene=${scene}`);
await p.waitForFunction(() => window.ready === true, null, { timeout: 120000 }).catch((e) => console.log('timeout', errs));
for (const t of times) { await p.evaluate((t) => window.draw(t), t); await p.screenshot({ path: `${out}/${scene}_${t}.jpg`, quality: 80 }); }
console.log(scene, 'errors:', errs.slice(0, 3)); await b.close();
