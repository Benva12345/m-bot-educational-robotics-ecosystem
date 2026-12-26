# app/ STATUS
## Done
Screens: welcome, adult register/login/forgot/reset, child login (family code + name + PIN keypad), adult dashboard (create child, reset PIN, progress, delete child, GDPR export, delete account), child home (level, XP bar, continue), levels map, lesson player (text/image/quiz/drive/sensor/program steps) + challenge screen, robot connect (scan/list/connect/identify `W`/battery), drive (arrows + two-stick tank, speed, STOP, live telemetry), Blockly workspace (14 M-Bot blocks + standard controls/logic/math, async interpreter, block highlight, STOP, save/load programs), trophies, settings (trim, safe-stop, robot name, remember device, logout, logout everywhere).
Architecture as requested: `ble/` (transport abstraction, protocol, BLE + mock robot), `api/` (Supabase + demo backends, offline queue), `content/` (loader, validation, criteria), `blocks/`, `screens/`, `state/`.
Content: loads real `content/curriculum.json` (copied at build); implements all criteria keys from content/STATUS.md; level/achievement rules mirror the SQL (`api/levels.ts`).
Arm add-on: settings toggle, Grab/Drop + slider, 4 arm blocks, `armGrabbed`/`armDelivered`, mock arm; optional levels (ARM track) outside the level chain. Mock robot follows rev B (R+G LEDs, 4xAA). Arm/optional-level changes not tested against real firmware or hardware; the arm has no grip sensor, so criteria check commands only.

## Verified
- `npm run build` (tsc + vite) passes; `npm test`: 27 vitest tests pass (protocol encode/parse/line buffer, offline queue, level/XP/achievements on the real curriculum, recorder/criteria, interpreter against the mock robot incl. STOP).
- Playwright smoke test in demo mode (`scripts/smoke.mjs`): demo login, practice-robot connect, held drive, quiz lesson +20 XP, Blockly renders. Screenshots in `screenshots/`.
## NOT verified / open
- **No real BLE test**: BleDriver (Capacitor + Web Bluetooth) is untested against hardware or firmware; 20-byte write chunking and notification line re-assembly are assumptions to confirm with firmware.
- **Cloud mode not run end-to-end** (no Supabase project available): CloudBackend + edge functions are type-checked / SQL-tested only.
- No Android/iOS project generated or built (`cap add` steps documented); no UI test on a real phone (touch drive uses pointer events).
- Criteria approximations: `startsOnButton` = program contains a button block and a button press was seen during the run; `followLineMs` = motors ran that long (line tracking itself not verified); `lineLengthCm`/`maxCollisions` are hints, not checked.
- Teacher/classroom UI not built (v1.1; DB tables exist). English only. Consent text is a placeholder needing legal review. Child PIN is 6 digits: brute-force protection relies on Supabase auth rate limits (no per-account lockout yet).
- Bundle is ~1.1 MB (Blockly); acceptable for PWA, could be code-split. `image` steps untested (no assets yet).
