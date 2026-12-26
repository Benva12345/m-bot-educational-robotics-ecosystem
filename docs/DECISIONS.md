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

## E1 Charger: TI BQ24075RGTR, system load on OUT (power path)
- Alternatives considered: TP4056 (no input OVP, no timer, no power path), MCP73831 (no OVP, no power path, 500 mA max), BQ25171/BQ21040 (no power path), IP2312/CN3058 (sparse datasheets, no OVP).
- Why: 28 V input OVP and 6.6 V cutoff, a hardware safety timer, NTC (TS) input, a 1.5 A input current limit and 4.5 A battery-to-OUT discharge capability (5 A absolute maximum), all in one IC. It is a JLC part (C15464, extended).
- The load hangs on **OUT**, not on the cell. Charge termination and the safety timer then see only the charge current, so a running robot cannot make the timer expire or stop termination. USB powers the robot directly, so the cell is not cycled while plugged in. The battery-to-OUT FET adds 50 mV of drop at 1 A. Above 4.5 A, OUT is protected with a hiccup short-circuit mode.
- Settings: ICHG 0.89 A (≈0.36C for 2500 mAh), IIN limit 1.07 A, safety timer 6.8 h typical, pre-charge 41 min. The NTC window is 0.5–50.8 °C (10 k B3435).
- Power switch SW1 drives a P-FET load switch on VSYS after OUT, so charging works with the robot switched off.

## E2 Battery connector: JST-XH 3-pin (BAT+, GND, NTC) at the front edge (supersedes SPEC §2 2-pin rear)
- The 18650 bay is in front of the PCB. The NTC is required for safe charging. Without it the TS pin reads cold and charging is blocked (fail-safe). A reverse-polarity P-FET (AO3401A) protects against a cell inserted backwards.

## E3 GPIO20 = charger PGOOD_N (supersedes SPEC §3 "GPIO20 = expansion")
- Firmware can see USB presence without guessing from VBAT. The expansion header keeps 3V3/GND/VSYS. Its pin 3 is a no-connect, with a DNP 0 Ω link (R28) to GPIO20 for later use. Details are in electronics/INTERFACE.md D-E1.

## E4 Motor driver: DRV8833PWPR (C50506) with 1.0 A current regulation per bridge
- 2 × 0.1 Ω (1206, basic part) in series per bridge sets I_trip = 0.2 V / 0.2 Ω = 1.0 A. This limits TT-motor stall current, so VSYS sag and battery peaks stay bounded. Internal OCP is above 2 A. 4.7 k pull-downs keep the motors coasting during ESP32 reset.
- Rejected: TB6612 (needs 3 extra pins: PWM and STBY), L9110S (no thermal or current protection), MX1508 (unreliable second-source parts).

## E5 WS2812B-2020 on VSYS with an SN74LV1T34 level shifter
- VSYS ranges from 3.0 V (low battery) to about 5.0 V (USB). At 5 V, the 3.3 V DIN fails the WS2812 VIH of 0.7 × VDD = 3.5 V. The LV1T34 is supplied from VSYS and accepts 3.3 V inputs (VIH 1.35 V at 5 V VCC). It costs one extended part.

## E6 JLC assembly scope: SMT only; all through-hole parts are hand-soldered
- JST-XH ×7, SW1, SW2 and BZ1 are hand-soldered (≈ 5 min per board) rather than JLC THT assembly. THT assembly adds setup cost and a per-joint fee, which is not worth it at 5 boards.
- 8 unique extended SMT parts (BQ24075, DRV8833, ESP32-C3-MINI-1, ME6211, USBLC6-2SC6, HRO USB-C, SN74LV1T34, WS2812B-2020). At $3.07 each that is ≈ $4.91 per board at a 5-board run. Every passive, the MOSFETs and the LEDs are JLC basic parts.

## E7 PCB rev A1: ESP32-C3-MINI-1 antenna moved to the rear edge
- Reason: in the chassis, the 18650 can and the right TT motor sit about 4.5 mm in front of the rev A front-edge antenna, at the same height. Metal that close detunes the PCB antenna and costs BLE range. The rear of the robot has only the plastic shell.
- Change: U1 is rotated 180° to centre (53.0, 8.3). Its antenna occupies X 46.4–59.6, Y 0–5.4, and the copper keep-out (both layers, no tracks, vias or pour) is X 45.4–60.6, Y 0–5.4, extended past the edge. The charger block (U2 and its R/C) moved to the freed front-right area. The charge LED D2 moved to (43.0, 2.5), still rear-visible. The BOOT button SW2 moved to (57.6, 46.1). The ESP decoupling and EN RC moved next to the module.
- Unchanged: outline, holes, USB-C (X 35), SW1 (X 14), all JST positions, the GPIO map, the RGB LED and the piezo.
- Rejected alternatives: keeping the antenna at the front with a plastic spacer (the gap to the cell would still be under 10 mm); moving the battery bay (that is a mechanical redesign).

## E8 PCB rev B: cost reduction, 4×AA without on-board charging, fewer JLC extended parts
- Reason: the whole robot must cost ≤ €40 at a batch of 5 (user request). The integrator contract set 4×AA (NiMH or alkaline, VBAT 3.6–6.6 V) in an off-board holder on JST-XH 2-pin J2 at (15, 47.15).
- Removed: BQ24075 + NTC + charger passives + charge LED + PGOOD, WS2812B-2020 + SN74LV1T34, USBLC6-2SC6 (no JLC basic ESD array exists; risk in electronics/AUDIT.md §7.1), ME6211 (Vin max 6 V is below the 6.6 V of fresh alkalines).
- Logic supply: VSYS (switched VBAT) and VBUS are diode-ORed by two B5819W (basic) into an HT7833 (SOT-89, 8 V, 500 mA). USB can never feed the battery. No basic LDO qualifies: AMS1117 has 1.1 V dropout (it would stop at about 1.2 V/cell), XC6206 is 6 V/200 mA and HT7533 is 100 mA. The HT7833 is therefore the 4th extended part (+$0.61/board). Second source: UMW HT7833-A, C347195.
- GPIO20 = red LED (active high); GPIO8 = green LED (active low, 10 k pull-up keeps the boot strap high). VBAT_SENSE = 100 k/39 k (Vbat = Vadc × 139/39). The DRV8833 VM rises to 6.6 V, and the 1.0 A current regulation is kept.
- SW2 → XKB TS-1187A (SMD, basic, JLC-placed). SW1 stays the C&K OS102011MA1QN1: the cheap SK12D07VG3 could not be footprint-verified (datasheet host blocked).
- Result: on-board parts $8.22 → $7.04 per board. Extended SMT parts 8 → 4 (ESP32-C3-MINI-1, DRV8833, HRO USB-C, HT7833); the fee drops from $4.91 to $2.46 per board. DRC: 0 errors, 0 unconnected.
- **Rev B1 note (2026-12-24):** SW1 → SHOU HAN SK12D07VG3 (C431547, $0.033 vs $0.83). New footprint drawn from the LCSC datasheet; pins unchanged at X 12/14/16; the actuator protrudes 3.0 mm behind the rear edge. It switches only the Q2 gate (66 µA; rated 300 mA). The HT7833 SOT-89 pinout (1 GND, 2 VIN, 3 VOUT) and capacitors (≥ 1 µF in, ≥ 2.2 µF out) were verified against the Holtek datasheet, so no netlist change was needed. Second source UMW HT7833-A has the same pinout. Do not substitute the HXY clone (pins 2/3 swapped). On-board cost $6.24/board; DRC 0 errors, 0 unconnected.
- **Rev B2 note (2026-12-26):** servo-arm add-on. R28 0 Ω (basic) is fitted, so J8 pin 3 = GPIO20, shared with the red LED (the LED glows dimly while pulsing; logic high stays ≥ 3.1 V). The layout is unchanged. The adapter cable is XH-4 → servo plug with an inline **1N5401** (3 A silicon), a 1 kΩ signal resistor and 1000 µF 10 V at the servo. A Schottky (1N5819/SS24) was rejected: it lets fresh alkalines put 6.4 V on a 6.0 V MG90S, and the 1 A 1N5819 is overloaded by a held 1.2 A gripper stall. MG90S is the default (1.2 A worst case). The 0.5 mm J8 copper is adequate. Firmware must sequence the arm and driving (no arm moves above 30 % motor PWM), slew-limit the servo and gate on VBAT. Both motors at their limit plus a servo stall browns out on all packs except full NiMH (electronics/AUDIT.md §8).

## D8 — Servo arm add-on module (2026-12-26)
- **What:** an optional front module with one MG90S servo and a grab-and-lift claw. At pos 0 the arm is down and a fixed wedge holds the jaws open. Lifting lets a TPU spring (or a rubber band) close the jaws, so the servo only lifts and never squeezes. Grips 25–45 mm objects and lifts them 36–41 mm. 22.7 g of filament. It fits both the tractor and the rover with the same 2 face screws.
- **Electronics (rev B2):** R28 is fitted, so J8 pin 3 = GPIO20, shared with the red LED, which glows dimly in servo mode. No layout change. The adapter cable XH-4 → servo has a 1N5401 diode (keeps fresh alkalines ≤ 6 V), 1 kΩ in the signal line and 1000 µF at the servo end.
- **Firmware v0.3.0:** `C arm 1` enables it, and `A <0–100>` sets the position. The pulse range is 1290–1710 µs (40°). Brownout rules: arm moves pause while either motor is above 30 %; detach below 4.3 V (`E 4`); `E 3 usb` under a USB host; safestop shrinks to 4 cm when the arm is down.
- **App/content:** Grab/Drop controls, 4 Blockly blocks, an optional ARM track (5 activities and 2 achievements) unlocked at 440 XP after L4-A6. A backend migration lets optional levels sit outside the linear level chain.
- **Cost:** €6.13 per module at batch 5 (MG90S); suggested retail €16.90.
- **Open:** nothing is printed or tested on hardware. Still to check: servo direction, spring force, the claw reaching into the sonar cone, tipping (keep loads < 20 g), pinch safety, and brownout on part-used alkalines.
- **Rev 2 (2026-12-26, claw refined):**
  - The MG90S now sits on top of the face, with side arms lifting the claw *over* the face. Sonar cone blocked: 0 % with the arm down and 0 % fully up (it was 13 % / 49 %). It still blocks up to 54 % mid-lift (pos 10–60).
  - Grip range 20–45 mm, with TPU pads and 2 coloured loom bands as the spring. Pad force about 0.3 N; tip pinch force ≤ 0.55 N.
  - Tipping margin with a 40 g load: 1.32× (it was 1.09×). Ground clearance 8 mm; only the pads go lower.
  - 26.8 g of filament, 3 h 36 min to print.
  - Servo 75°: firmware defaults are 1100–1890 µs, with slew ≤ 120°/s. While carrying (arm_pos > 10), drive starts and stops ramp over ≥ 0.6 s, so stopping distances are longer (`S`, lockouts and deep sleep stay immediate). The 4 cm safestop with the arm down is kept for approaching the object.
  - Servo direction is not fixed mechanically: paper-clip alignment holes set pos 0, and pos 10 must rise (otherwise swap armmin/armmax). The cost difference against the €6.13 estimate is negligible (+4 g of filament).
