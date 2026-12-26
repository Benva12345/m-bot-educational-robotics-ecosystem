# M-Bot app (React + TypeScript + Vite PWA + Capacitor)

One codebase: web/PWA (Chromebooks, desktop Chrome/Edge via Web Bluetooth), Android and iOS (Capacitor + `@capacitor-community/bluetooth-le`).

## Run
```bash
cd app
npm install
npm run dev          # http://localhost:5173  (demo mode if .env is empty)
npm test             # vitest: protocol, offline queue, levels, criteria, interpreter
npm run build        # sync content + tsc + vite build -> dist/
node scripts/smoke.mjs   # optional Playwright smoke test of dist/ (CHROME=/path/to/chrome if needed)
```
**Demo mode** (no `.env`): mock robot ("practice robot") + progress stored locally. Click *Start demo*. The practice robot implements the full BLE protocol (SPEC §4); with it on, the Drive/Robot screens show *Practice robot controls* (fake wall distance, line sensors, button) so every lesson can be completed without hardware.

**Cloud mode**: copy `.env.example` to `.env` and set `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY` (backend setup: `../backend/README.md`).

## Content (no code changes needed)
`npm run sync-content` (run by dev/build/test) copies `../content/curriculum.json` to `public/curriculum.json`; the app loads and validates it at start-up (falls back to `src/content/sample-curriculum.json`). To ship new content: edit the JSON, rebuild/redeploy, and re-seed the DB (`backend/seed`). Step kinds, completion-criteria keys (`motorsRunMs`, `stopsBeforeMm`, `usesBlocks`, ...) are evaluated by `src/content/criteria.ts`; unknown keys are shown as "not checked automatically" and never block.

## Layout
`src/ble` protocol, drivers (BLE + mock), RobotLink, recorder · `src/api` Supabase/demo backends, offline queue, level rules (mirror of SQL) · `src/content` loader/validation/criteria · `src/blocks` Blockly blocks + async interpreter · `src/screens`, `src/components`, `src/state`.

## Android
```bash
npm run build && npx cap add android && npx cap sync android
npx cap open android        # build/run from Android Studio
```
Add to `android/app/src/main/AndroidManifest.xml` (inside `<manifest>`):
```xml
<uses-permission android:name="android.permission.BLUETOOTH" android:maxSdkVersion="30" />
<uses-permission android:name="android.permission.BLUETOOTH_ADMIN" android:maxSdkVersion="30" />
<uses-permission android:name="android.permission.BLUETOOTH_SCAN" android:usesPermissionFlags="neverForLocation" />
<uses-permission android:name="android.permission.BLUETOOTH_CONNECT" />
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" android:maxSdkVersion="30" />
<uses-feature android:name="android.hardware.bluetooth_le" android:required="true" />
```
## iOS
```bash
npm run build && npx cap add ios && npx cap sync ios && npx cap open ios   # needs macOS + Xcode
```
In `ios/App/App/Info.plist` add `NSBluetoothAlwaysUsageDescription` ("M-Bot uses Bluetooth to drive your robot.") and `NSBluetoothPeripheralUsageDescription`. Children's apps: App Store "Kids" category / Google "Designed for Families" review applies (privacy policy, no ads/trackers; the app has none).

## PWA hosting (free static hosting)
`dist/` is a static site. Netlify, Cloudflare Pages or GitHub Pages: build command `npm run build`, publish `dist`. `public/_redirects` gives SPA fallback on Netlify/Cloudflare; on GitHub Pages copy `index.html` to `404.html`. Must be served over **HTTPS** (Web Bluetooth + service worker). Set `VITE_SUPABASE_*` as build env vars and add the site URL to Supabase *Auth → URL configuration*. Web Bluetooth works in Chrome/Edge/Opera on Android, Windows, macOS, ChromeOS; **not** in iOS Safari/Firefox (use the iOS app).

## Behaviour notes
- Rev B hardware: red + green LEDs (blue ignored), 4xAA battery (`batt_mV` 3600-6600). Add-on servo arm: enable in *Me* (`C arm 1`), then Drive shows Grab/Drop + slider (`A <pos>`); telemetry field 7 = arm position.
- Driving: `M` is sent every 100 ms only while a control is held; releasing, tab hide, blur or disconnect sends `S`; the robot's 600 ms deadman is the backstop.
- Programs: interpreter runs in the app (`G` for timed moves, `M` for "until" loops, `S/L/B`), highlights the running block, STOP aborts and sends `S`.
- Offline: completions go to a persisted queue with `client_event_id`; they sync on reconnect (idempotent RPC). Server stays authoritative.
