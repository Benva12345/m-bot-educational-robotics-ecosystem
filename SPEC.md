# M-Bot — Central Project Specification (single source of truth)

Version: 0.4 (2026-12-23). **v0.4 = rev B cost-down** (4×AA, no charger, DECISIONS E8). v0.3 = PCB rev A1 (antenna at rear, DECISIONS E7). v0.2 adopted PCB rev A changes (electronics/INTERFACE.md §4, DECISIONS E1–E6). Every sub-team reads this first. **Do not change an interface defined here without recording it in `docs/DECISIONS.md` and flagging it to the integrator.**

## 0. Product summary
- Educational differential-drive robot, "tractor / bulldozer" look, ages **8–14** (adult supervision for assembly and charging). Not for children under 3 (small parts).
- Batch size 5. Recurring hardware cost target ≤ **€40 / robot** (incl. VAT where purchased as a small business; state VAT handling).
- One codebase app (web + Android + iOS), cloud progress sync, child accounts managed by an adult.

## 1. Architecture decisions (made by integrator; rationale in docs/DECISIONS.md)
| Area | Decision |
|---|---|
| MCU | **ESP32-C3-MINI-1-N4** module (pre-certified RF module → simplifies RED; Wi-Fi + BLE 5; native USB; RISC-V; ~€2) on custom PCB, SMD assembled by JLCPCB (PCBA) |
| Link | **BLE only in v1** (Nordic UART Service style). Phone keeps its internet for cloud sync; no Wi-Fi setup for kids/schools. Wi-Fi reserved for future OTA. |
| Battery | **4×AA (NiMH recommended, alkaline allowed)** in a bought 4×AA box (2-pin JST-XH lead), under a screwed engine-cover hood. VBAT 3.6–6.6 V. NiMH charged in any external charger: **no on-board charging**. (Rev A used a protected 18650 with an on-board charger.) |
| Charging | None on board (rev B). USB-C is kept for flashing/programming only; VBUS and switched VBAT are diode-ORed (B5819W) into the LDO, so USB can never back-feed the cells. |
| Power path | Battery → reverse-polarity P-MOSFET → load switch (P-MOSFET + slide switch) → VBAT_SW (3.6–6.6 V) → DRV8833 VM. VBAT_SW and VBUS → Schottky diode-OR → HT7833 3.3 V LDO (8 V max, 500 mA). |
| Motor driver | **TI DRV8833** (2.7–10.8 V, 1.5 A RMS/bridge). nSLEEP pulled up (10 k) to 3V3. Current-sense pins to GND (or sense resistors if team justifies). |
| Motors | 2× **TT yellow gear motor 1:48, 3–6 V**, double-D shaft (ubiquitous, cheap, replaceable). |
| Wheels | 3D-printed 65 mm hub for TT double-D shaft + TPU tyre (or O-ring fallback). Rear/front caster: printed ball caster with 12.7 mm (½") **POM or glass ball (non-metal, near the antenna)**. |
| Distance | **HC-SR04P / RCWL-1601** ultrasonic (3.0–5.5 V variant), powered at 3.3 V → echo is 3.3 V. Doubles as the robot's "eyes". |
| Line sensors | 2× TCRT5000 module (analog AO output used), powered 3.3 V, mounted under front. Optional in kit but PCB supports them. |
| Feedback | Two discrete LEDs under the light pipe (green GPIO8 active-low, red GPIO20 active-high; `L r g b` uses r and g), passive **piezo** buzzer, power LED. |
| Firmware | Arduino-ESP32 core 3.x + **NimBLE-Arduino**; PlatformIO and arduino-cli builds. |
| App | **React + TypeScript + Vite PWA**, wrapped with **Capacitor** for Android/iOS; BLE via `@capacitor-community/bluetooth-le` (uses Web Bluetooth in Chrome/Edge/Chromebooks); programming via **Blockly**. |
| Backend | **Supabase** (Postgres + Row Level Security + Auth + Edge Functions), EU region (Frankfurt). Open source → self-hostable, no lock-in. |
| Content | Levels/lessons/challenges/achievements as versioned JSON in `content/`, seeded into DB for server-side XP validation. |

## 2. PCB mechanical interface (fixed — mechanical team designs around this)
- Board **70 mm (X, left→right) × 50 mm (Y, rear→front)**, 1.6 mm FR4, 2 layers. Origin = rear-left corner seen from top. Robot forward = +Y.
- 4× mounting holes Ø3.2 mm (M3) at (4,4), (66,4), (4,46), (66,46). Mounted on 6 mm standoffs/printed bosses. **No components on bottom side.** Max component height on top 12 mm (JST-XH vertical ≈ 9.8 mm) → keep 15 mm clearance above PCB.
- Rear edge (Y=0): USB-C receptacle centred at X=35 (flush to edge, opening needs ≥ 10×5 mm cut-out in body); slide power switch at X=14 (**actuator protrudes ≈ 4 mm** beyond edge; shell slot ≥ 8×4 mm).
- Left edge (X=0): motor-L JST-XH 2-pin at Y≈25. Right edge (X=70): motor-R JST-XH 2-pin at Y≈25.
- Front area: **battery JST-XH 3-pin (BAT+, GND, NTC) at (15, 47.15)**; ultrasonic JST-XH 4-pin X≈35 at front edge; line-L 3-pin at (10, 39), line-R 3-pin at (61, 39); expansion 4-pin (3V3, GND, n.c., VSYS) at (22.5, 36.5).
- **ESP32-C3 antenna on the REAR edge (PCB rev A1): keep-out X 45.4–60.6, Y 0–5.4; keep metal ≥ 10 mm away.** Only the plastic shell is behind it.
- Top side: RGB LED at (35,40) (light-pipe hole in shell), USER/BOOT tactile switch (6×6, actuator ~5 mm) at (57.6,46.1) (rev A1), piezo at (20,25) (sound holes in shell), charge LED at (43,2.5) and power LED at (26,4) (visible through rear slots).
- ±1 mm placement tolerance for connectors; electronics team publishes final coordinates in `electronics/INTERFACE.md`.

## 3. Pin assignment (fixed)
| GPIO | Function | Notes |
|---|---|---|
| 0 | VBAT_SENSE (ADC1_CH0) | divider 100 k / 39 k from switched VBAT, 100 nF; Vbat = Vadc × 139/39 |
| 1 | LINE_L (ADC1_CH1) | TCRT5000 AO via 10 k/33 k divider (ADC linear range ≈ 2.5 V); firmware rescales to 0–4095 |
| 3 | LINE_R (ADC1_CH3) | as LINE_L |
| 4 | US_ECHO | input |
| 21 | US_TRIG | U0TXD at boot → boot log just fires harmless pings |
| 5 | AIN1 (motor L) | DRV8833 has internal pull-downs → coast at boot |
| 6 | AIN2 (motor L) | |
| 7 | BIN1 (motor R) | |
| 10 | BIN2 (motor R) | |
| 2 | PIEZO | strapping pin: 10 k pull-up; piezo via 100 Ω series (high-impedance load) |
| 8 | GREEN LED, active LOW | strapping pin: 10 k pull-up keeps it high at boot |
| 9 | USER/BOOT button | 10 k pull-up, button to GND, active low |
| 20 | RED LED, active HIGH (U0RXD) | rev B (was PGOOD_N in rev A) |
| 18/19 | USB D−/D+ | native USB-Serial-JTAG for flashing |
USB presence = USB-Serial-JTAG host connected (firmware). Switch OFF + USB: logic runs from VBUS, VBAT_SENSE ≈ 0 V, so firmware must not treat that as a flat battery. Factory test: hold USER button 2 s within 5 s after boot (holding at reset = ROM download mode).

## 4. BLE protocol (fixed — firmware and app both implement exactly this)
- Advertised name: `M-Bot-XXXX` (XXXX = last 2 bytes of MAC, hex upper). Robot hardware ID = full 6-byte MAC as 12 hex upper chars.
- Service: Nordic UART Service UUID `6E400001-B5A3-F393-E0A9-E50E24DCCA9E`; RX (app→robot, write/write-without-response) `6E400002-…`; TX (robot→app, notify) `6E400003-…`. One central at a time.
- Messages: ASCII, one per line, `\n` terminated, ≤ 100 bytes, space-separated. Unknown command → `E 1 <cmd>`.

App → robot:
| Cmd | Meaning |
|---|---|
| `P` | ping → `OK P` |
| `I` | info → `I <hwid> <fw_version> <hw_rev> <name>` |
| `M <l> <r>` | motor power −100..100 each. **Deadman: if no `M` for 600 ms, motors stop.** |
| `G <l> <r> <ms>` | run motors for ms (≤ 10000) then stop, then `OK G` (used by programs; no deadman during G) |
| `S` | stop immediately → `OK S` |
| `B <hz> <ms>` | beep (100–5000 Hz, ≤ 2000 ms) |
| `L <r> <g> <b>` | RGB 0–255 (firmware caps brightness at 40 %) |
| `T <ms>` | telemetry period 50–2000 ms, 0 = off (default 200) |
| `C <key> <value>` | config, persisted in NVS: `trimL`/`trimR` (−20..20 %), `maxspd` (20..100), `safestop` (0/1, stop forward motion if distance < 80 mm), `name` (≤ 12 chars) → `OK C` |
| `W` | identify: blink LED white 3× + chirp → `OK W` |

Robot → app:
| Msg | Meaning |
|---|---|
| `T <dist_mm> <lineL> <lineR> <batt_mV> <batt_pct> <flags>` | telemetry. dist_mm = 0 if no echo/out of range (>2000). line 0–4095. flags bitmask: 1=usb/charging power present, 2=low battery (<3.45 V), 4=motors locked (usb or low batt), 8=safestop active, 16=button pressed |
| `K <0/1>` | button event (1 = pressed) |
| `OK <cmd>` / `E <code> <info>` | ack / error. Codes: 1 unknown cmd, 2 bad args, 3 motors locked, 4 low battery |
- Battery (4×AA): < 4.20 V under load → motors locked (unlock > 4.40 V), red LED pulse; < 4.00 V for 2 s → deep sleep (not while USB is connected or VBAT < 1 V). Motor duty × min(1, 6.0 V / VBAT) so TT motors never see more than 6 V. batt_pct from NiMH or alkaline table (`C chem nimh|alk`).

## 5. Identity & data model (summary — backend team owns full schema)
- **Adult** account (parent or teacher): email + password, verified email, password reset by email, records GDPR consent version + timestamp.
- **Child** profile: created by adult; logs in with **family code + username + 6-digit PIN or picture password** (no child email, no birth date, no real name required). Implemented as a Supabase auth user with a synthetic, non-deliverable login id; adult resets the PIN.
- **Robot** identity = hardware_id (MAC) — independent of users. A robot may be registered to an adult/class; any child of that adult/class can use it; a child can use any robot. `robot_sessions` links child↔robot per session.
- Progress is per child (never per robot). Robot stores only its own config (trim, name) in NVS.
- XP and level are computed **server-side** from content tables via RPC (client cannot set XP). Offline completions are queued with client-generated UUIDs (idempotent).

## 6. Content schema (app loader + content team + DB seed all use this)
`content/curriculum.json`:
```json
{ "version": 1,
  "levels": [ { "id": "L1", "order": 1, "title": "...", "description": "...", "xpToUnlock": 0, "color": "#hex", "icon": "emoji" } ],
  "activities": [ { "id": "L1-A1", "level": "L1", "order": 1, "type": "lesson|challenge|quiz|program",
     "title": "...", "summary": "...", "xp": 20, "requires": ["activity ids"],
     "steps": [ { "kind": "text|image|quiz|drive|program|sensor", "...": "kind-specific fields" } ],
     "completion": { "kind": "manual|quiz|drive|program|sensor", "...": "criteria" } } ],
  "achievements": [ { "id": "first-drive", "title": "...", "description": "...", "icon": "emoji", "rule": { "kind": "activity|xp|count|level", "...": "params" } } ] }
```
Step kinds: `text {md}`, `image {src, alt}`, `quiz {question, options[], answer}`, `drive {goal, check}` (live control with a check like `{"distanceBelowMm":150}`), `program {toolbox, starter?, goal}`, `sensor {show:"distance|line|battery", goal}`.
Level formula: level = highest level whose `xpToUnlock` ≤ total XP **and** whose previous level's required activities are complete.

## 7. Folder ownership
| Folder | Owner |
|---|---|
| `mechanical/` | Mechanical (OpenSCAD sources, STL, print & assembly data) |
| `electronics/` | Electronics (KiCad, BOM, schematic, Gerbers, INTERFACE.md, audit) |
| `firmware/` | Embedded |
| `app/`, `backend/` | Software (app + Supabase) |
| `content/` | Education |
| `business/`, `docs/` (manufacturing, safety, compliance) | Business/manufacturing |
| `SPEC.md`, `docs/DECISIONS.md`, `README.md` | Integrator |

## 8. Rules for all teams
- Real part numbers; real prices only with source URL + date + VAT status; mark anything unverified as **ESTIMATE**.
- Never claim certification/compliance; say "designed with X in mind, requires testing".
- Verify with tools (compile, render, DRC, scripts) rather than by assertion; report what was and was not verified.
- Write a short `STATUS.md` in your folder: what's done, what's verified, open issues.
