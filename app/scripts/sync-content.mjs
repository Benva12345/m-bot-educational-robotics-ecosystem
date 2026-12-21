// Copies ../content/curriculum.json -> public/curriculum.json so the app serves the real curriculum.
// Falls back silently (loader uses the bundled sample) if the file is missing.
import { copyFileSync, existsSync, mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const src = resolve(root, '../content/curriculum.json');
mkdirSync(resolve(root, 'public'), { recursive: true });
if (existsSync(src)) { copyFileSync(src, resolve(root, 'public/curriculum.json')); console.log('content synced from', src); }
else console.warn('content/curriculum.json not found; app will use the bundled sample');
// Blockly media (cursors, icons) served locally so the app works offline / without CDN access.
import { cpSync } from 'node:fs';
const media = resolve(root, 'node_modules/blockly/media');
if (existsSync(media)) cpSync(media, resolve(root, 'public/blockly-media'), { recursive: true });
