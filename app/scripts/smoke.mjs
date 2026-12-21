// Smoke test of the built app in demo mode: node scripts/smoke.mjs (needs `npm run build`, playwright + a Chromium)
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
mkdirSync('screenshots', { recursive: true });
const srv = spawn('npx', ['vite', 'preview', '--port', '4173', '--strictPort'], { stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 2500));
const browser = await chromium.launch({ executablePath: process.env.CHROME ?? undefined, args: ['--no-sandbox'] });
const page = await browser.newPage({ viewport: { width: 420, height: 860 }, hasTouch: true });
const errors = []; page.on('pageerror', (e) => errors.push(String(e))); page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
const log = (s) => console.log('OK  ' + s);
try {
  await page.goto('http://localhost:4173/'); await page.getByText('Start demo').click();
  await page.getByText('Hi explorer').waitFor(); log('demo login -> child home');
  await page.screenshot({ path: 'screenshots/01-home.png' });
  await page.getByRole('link', { name: /Robot/ }).first().click();
  await page.getByRole('button', { name: /Scan/ }).click(); await page.getByRole('button', { name: 'Connect' }).first().click();
  await page.getByText(/Connected to/).waitFor(); await page.getByText(/Distance/).first().waitFor(); log('practice robot connected, telemetry shown');
  await page.getByRole('link', { name: /Drive/ }).first().click();
  const up = page.locator('.dbtn.up'); const b = await up.boundingBox();
  await page.mouse.move(b.x + 20, b.y + 20); await page.mouse.down(); await page.waitForTimeout(700);
  await page.screenshot({ path: 'screenshots/02-drive.png' }); await page.mouse.up(); log('drive held and released');
  await page.goto('http://localhost:4173/'); await page.getByText('Hi explorer').waitFor();
  await page.getByRole('button', { name: /Continue/ }).click(); // L1-A1 quiz
  for (const _ of [0, 1]) { // text steps
    await page.getByRole('button', { name: /Next/ }).click(); }
  await page.getByRole('button', { name: 'Distance' }).click(); await page.getByRole('button', { name: /Next/ }).click();
  await page.getByRole('button', { name: 'A rechargeable battery' }).click(); await page.screenshot({ path: 'screenshots/03-lesson.png' });
  await page.getByRole('button', { name: /Finish/ }).click(); await page.getByText('+20 XP').waitFor(); log('lesson completed, +20 XP');
  await page.goto('http://localhost:4173/'); await page.getByText('Hi explorer').waitFor();
  await page.getByRole('link', { name: /Code/ }).first().click(); await page.locator('.blocklySvg').waitFor(); await page.waitForTimeout(500);
  await page.screenshot({ path: 'screenshots/04-blockly.png' }); log('blockly workspace renders');
} catch (e) { console.error('FAIL', e); await page.screenshot({ path: 'screenshots/fail.png' }); process.exitCode = 1; }
console.log('console errors:', errors.filter((e) => !/favicon|manifest/.test(e)));
await browser.close(); srv.kill();
