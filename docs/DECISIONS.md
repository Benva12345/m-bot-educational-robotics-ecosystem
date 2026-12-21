# Engineering decision log

Format: decision, alternatives considered, why. Append-only; later entries supersede earlier ones.

## D1 MCU: ESP32-C3-MINI-1 module
- Alternatives: ESP32-WROOM-32 (pricier, more power, needs USB-UART chip), ESP32-S3-MINI (+~€1.5, more GPIO than needed), RP2040 + separate radio (two parts, extra RF certification), nRF52840 (great BLE, no Wi-Fi, more expensive modules), ATmega/Arduino Nano + HC-05 (outdated, Classic BT doesn't work with iOS).
- Why: cheapest MCU with BLE 5 **and** Wi-Fi (future OTA); native USB means no USB-UART chip; pre-certified module (CE/RED test reports exist from Espressif) which cuts radio-compliance risk; huge community; MicroPython-capable for a future "type real code" level.
- Cost of choice: only 13 free GPIO → pin map in SPEC §3 is tight; no dedicated USB-present GPIO.

## D2 Connectivity: BLE only in v1
- Wi-Fi AP mode: the phone joins the robot's network and **loses internet**, so progress cannot sync while driving; captive-portal problems on Android; school networks block device-to-device traffic. Wi-Fi station mode needs per-network setup by children: bad UX.
- Classic Bluetooth SPP: not supported on iOS or in browsers.
- BLE: works from Android, iOS (native wrapper), Chrome/Edge on Windows/macOS/ChromeOS through Web Bluetooth, low power, no setup. Latency of ~30–50 ms is fine for driving. NUS-style text protocol is debuggable with free tools (nRF Connect).

## D3 Battery: single protected 18650 Li-ion
- 3×AA NiMH: safest chemistry and fully standard, but in-circuit USB charging of NiMH is awkward (−ΔV detection) and users would need a separate charger. Rejected for the "charge by USB" requirement; it stays the fallback if testing shows Li-ion compliance cost is too high.
- LiPo pouch with PCM: lighter and slim, but a soft pouch can be punctured or swell in a toy a child drops; replacements come in many sizes and polarities (JST polarity varies between sellers: real reverse-connection hazard).
- Protected 18650: steel can, built-in PCM (over-charge, over-discharge, short-circuit), standard size buyable anywhere in the EU, 2500–3500 mAh gives about 2–4 h driving. Board adds reverse-polarity protection because a cylindrical cell **can** be inserted backwards. The compartment is screw-secured, as toy rules expect for batteries.
- Charging is on the board rather than through an external charger: one USB-C cable, a charger IC with NTC, timer and input OVP, and charge current ≤ 0.5C. An off-the-shelf TP4056 module was rejected: no input OVP, no timer on many clones, and inconsistent quality.

## D4 Motors: TT 1:48 gear motors
- N20 micro gear motors: smaller and better, but cost about 2–3× as much and their tiny shafts make printed wheels harder.
- TT: €1–2, double-D shaft, sold everywhere, robust plastic gears, the right size for a toy that has to be large enough not to be a choking hazard. At 3.0–4.2 V they turn about 100–170 rpm, which is about 0.35–0.55 m/s with 65 mm wheels: a good speed for a classroom.

## D5 App: React/TS PWA + Capacitor, Blockly
- Flutter: excellent native performance, but Blockly is a JavaScript library and would need a WebView anyway, and Flutter Web BLE support is weak.
- React Native: BLE is good, Blockly again needs a WebView, and there is no web or Chromebook build without extra work.
- MIT App Inventor: fine for prototyping, unsuitable for a product with accounts, sync and a teacher dashboard.
- PWA + Capacitor: one TypeScript codebase for Chromebooks in schools, Android and iOS (the iOS browser lacks Web Bluetooth, so the native wrapper is required there). Blockly is native to it, and so is the teacher dashboard.

## D6 Backend: Supabase (EU region)
- Firebase: generous free tier, but NoSQL makes progress and reporting queries harder, data residency and children's-data DPAs need care, and lock-in.
- Appwrite: good and self-hostable; its cloud free tier is smaller and its ecosystem less mature for SQL reporting.
- Supabase: Postgres with Row Level Security (exactly the "a child only sees own data, an adult sees their children" model), built-in auth, Edge Functions, a Frankfurt region, DPA available, and it can be self-hosted if costs or GDPR demand it. Watch out: free projects pause after 1 week of inactivity, so production needs the Pro plan (about $25/month).

## D7 Child authentication
- Children never give an email. An adult (parent or teacher) owns the account, gives consent under GDPR Art. 8, and creates child profiles. A child logs in with family code + username + PIN or picture password. Persistent refresh-token sessions on trusted devices mean children rarely type anything. A forgotten PIN is reset by the adult.
