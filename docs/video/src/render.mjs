// Render scenes to mp4: node render.mjs name:dur [name:dur ...]
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
mkdirSync('seg', { recursive: true });
const FPS = 30;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const arg of process.argv.slice(2)) {
  const [name, dur] = arg.split(':'); const n = Math.round(Number(dur) * FPS);
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto(`http://localhost:8765/web/index.html?scene=${name}`);
  await p.waitForFunction(() => window.ready === true, null, { timeout: 180000 });
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', `seg/new_${name}.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let f = 0; f < n; f++) {
    await p.evaluate((t) => window.draw(t), f / FPS);
    const buf = await p.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r)); await p.close();
  console.log(name, n, 'frames', ((Date.now() - t0) / 1000).toFixed(0) + 's');
}
await b.close();
