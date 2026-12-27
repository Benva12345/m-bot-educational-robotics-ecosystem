// Fresh app screenshots for the video (demo mode). Run from the app dir: node <this> <outdir>
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
const OUT = process.argv[2]; mkdirSync(OUT, { recursive: true });
const srv = spawn('npx', ['vite', 'preview', '--port', '4174', '--strictPort'], { stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 3000));
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 400, height: 820 }, deviceScaleFactor: 2, hasTouch: true });
const B = 'http://localhost:4174/';
const shot = async (n) => { await page.waitForTimeout(600); await page.screenshot({ path: `${OUT}/${n}.png` }); console.log('shot', n); };
try {
  await page.goto(B); await page.getByText('Start demo').click(); await page.getByText('Hi explorer').waitFor();
  await shot('home');
  await page.getByRole('link', { name: /Robot/ }).first().click();
  await page.getByRole('button', { name: /Scan/ }).click(); await page.getByRole('button', { name: 'Connect' }).first().click();
  await page.getByText(/Connected to/).waitFor(); await page.getByText(/Distance/).first().waitFor();
  await shot('robot');
  await page.getByRole('link', { name: /Me/ }).first().click();
  await page.getByText(/Arm module attached/).click(); await page.waitForTimeout(800);
  await page.getByRole('link', { name: /Drive/ }).first().click();
  const grab = page.getByRole('button', { name: /Grab/ });
  if (await grab.count()) { await grab.first().click(); await page.waitForTimeout(1600); }
  await shot('drive_arm');
  await page.goto(B); await page.getByText('Hi explorer').waitFor();
  await page.getByRole('link', { name: /Code/ }).first().click(); await page.locator('.blocklySvg').waitFor();
  await shot('blockly');
  await page.goto(B); await page.getByText('Hi explorer').waitFor();
  await page.getByRole('button', { name: /Continue/ }).click(); await shot('lesson');
} catch (e) { console.error('FAIL', e); await page.screenshot({ path: `${OUT}/fail.png` }); }
await browser.close(); srv.kill();
