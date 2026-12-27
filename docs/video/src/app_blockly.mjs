import { chromium } from 'playwright';
const OUT = process.argv[2];
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1000, height: 700 }, deviceScaleFactor: 2 });
const B = 'http://localhost:4174/';
try {
  await page.goto(B); await page.getByText('Start demo').click(); await page.getByText('Hi explorer').waitFor();
  await page.getByRole('link', { name: /Me/ }).first().click();
  await page.getByText(/Arm module attached/).click(); await page.waitForTimeout(500);
  await page.getByRole('link', { name: /Code/ }).first().click(); await page.locator('.blocklySvg').waitFor();
  await page.waitForTimeout(500);
  const ws = await page.locator('.blocklySvg').first().boundingBox();
  const main = page.locator('.blocklyWorkspace:not(.blocklyFlyout .blocklyWorkspace) > .blocklyBlockCanvas > g.blocklyDraggable');
  let target = { x: ws.x + 330, y: ws.y + 40 };
  const add = async (cat, idx) => {
    await page.locator('.blocklyTreeRow, .blocklyToolboxCategory').filter({ hasText: cat }).first().click();
    await page.waitForTimeout(500);
    const b = await page.locator('.blocklyFlyout .blocklyBlockCanvas > g.blocklyDraggable').nth(idx).boundingBox();
    await page.mouse.move(b.x + 8, b.y + 8); await page.mouse.down();
    await page.mouse.move(b.x + 60, b.y + 40, { steps: 5 });
    await page.mouse.move(target.x + 8, target.y + 8, { steps: 12 }); await page.mouse.up();
    await page.waitForTimeout(400);
    const n = await main.count(); const last = await main.nth(n - 1).boundingBox();
    target = { x: last.x, y: last.y + last.height - 4 };
  };
  await add('Move', 0); await add('Arm', 1); await add('Move', 0); await add('Arm', 2);
  await page.mouse.click(ws.x + ws.width - 60, ws.y + ws.height - 40);
  await page.waitForTimeout(600);
  await page.screenshot({ path: `${OUT}/blockly_wide.png` }); console.log('ok', await main.count());
} catch (e) { console.error('FAIL', e); await page.screenshot({ path: `${OUT}/fail.png` }); }
await browser.close();
