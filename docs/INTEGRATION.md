# M-Bot Gen 1: integration report (2026-12-21)

The integrator's cross-check of all sub-team outputs against SPEC v0.2. Per-area detail is in each folder's `STATUS.md`.

## 1. What exists and how it was verified

| Area | Deliverable | Verified by tool | Not yet verified |
|---|---|---|---|
| Mechanical | 10 parametric OpenSCAD parts, STLs, renders, print/assembly guides | All STLs manifold; no part interference; all parts slice without supports (PrusaSlicer 2.7.2: 257 g, ≈28 h per robot) | Real TT motor, sensor and holder dimensions (`[VERIFY]` in params.scad); no part has been printed |
| Electronics | PCB rev A1 (70×50 mm, 2 layers, antenna at rear), KiCad sources, Gerbers, JLC BOM/CPL, design calculations, compatibility audit | 0 DRC errors, 0 unconnected pads; netlist check; live JLC part prices and stock | CPL rotations (check in JLC preview); TT motor stall current; no board has been built |
| Firmware | ESP32-C3 Arduino + NimBLE, full SPEC §4 protocol, factory test | Compiles (627 KB, 47 % of flash); 143 host unit tests pass; re-verified after the integration changes below | Nothing has run on hardware (BLE, PWM, ADC, WS2812 timing) |
| Backend | Supabase schema + RLS, RPCs, 5 Edge Functions, content seed | 52 SQL assertions pass on PostgreSQL 16 (isolation, no XP tampering, idempotency, prerequisites, level-up, erasure); `deno check` passes | Not deployed to a real Supabase project; Edge Functions never executed |
| App | React/TS PWA + Capacitor; all requested screens; Blockly with interpreter; offline queue; demo mode | `tsc` + build pass; 22 unit tests; Playwright demo smoke test (login → drive → lesson +20 XP → Blockly), no console errors | Real BLE, Android/iOS builds, cloud mode |
| Content | 5 levels, 28 activities, 18 achievements | `validate.py` passes (ids, prerequisites without cycles, XP thresholds reachable); app and DB import it | Classroom testing with children |
| Business | Price research, cost model, business plan, safety/compliance research, manufacturing/QC | Cost model runs off the real electronics BOM | Many prices are search snapshots or ESTIMATE; re-quote before ordering |

## 2. Integration fixes applied
1. **Battery connector**: moved to the PCB front edge as a 3-pin connector (BAT+, GND, NTC). The battery bay is in front of the PCB, and the charger needs the NTC.
2. **USB detection**: charger PGOOD is routed to GPIO20 (replacing the expansion IO). The firmware now reads it directly, with the voltage heuristic kept as a fallback.
3. **Line-sensor ADC range**: the board has 10k/33k dividers, because the C3 ADC is linear only to about 2.5 V. The firmware rescales readings, so the protocol still reports 0–4095.
4. **Factory test**: started by holding the button for 2 s within 5 s of boot. Holding it at reset would enter ROM download mode. Test pad TP5 is available for a fixture.
5. **Motor driver**: DRV8833PWPR (the PWP variant is obsolete), with 1 A current regulation per motor.
6. **Cost model**: now reads `electronics/BOM.csv` and the mechanical slicer numbers.
7. **SPEC → v0.2**: updated for all of the above. The manufacturing doc reflects hand-soldering of the THT parts and the real print hours.
8. **App ↔ firmware protocol**: cross-checked. The telemetry, info, OK/E and K formats match.

## 3. Open issues, ranked

| # | Issue | Impact | Recommended action |
|---|---|---|---|
| 1 | ~~Antenna clearance~~ **Resolved in PCB rev A1** (DECISIONS E7): the module is rotated 180° with its antenna on the rear edge (keep-out X 45.4–60.6, Y 0–5.4); only the plastic shell is behind it. The caster screw moved away from it, and the caster ball is now POM or glass instead of steel. **Residual:** the steel M3 screw in PCB hole H2 (66,4) is about 2.6 mm from the keep-out, and the rev A1 routing has narrower power traces (VBAT/VBUS about 0.6 mm, fine for the 2 A peaks, about +20 °C). | Small | On the first prototype, compare BLE RSSI with a steel vs a nylon screw in H2. |
| 2 | **Cost**: €67.92 per robot at batch 5, €48.84 at batch 50 (VAT not reclaimed). The €40 target is not met at batch 5. | Commercial viability | Order PCBs in lots of about 30 (one JLC order covers 6 batches), which brings the PCB share from €16 to ≈€3–4 (ESTIMATE). Reclaim VAT (−17 %), buy motors and ultrasonics in packs, and make line sensors an add-on. Combined, that comes to roughly €40 (ESTIMATE). |
| 3 | **Print time**: ≈28 h per robot, ≈140 printer-hours per batch | Throughput | Rev B: shrink the shell and chassis and thin the walls. Use ≥ 2 printers. |
| 4 | **Off-the-shelf part dimensions** have not been checked against real parts | Fit | Buy one set of parts; measure; update `params.scad`; print a prototype. |
| 5 | **Child PIN brute-force** relies on Supabase rate limits. Resetting a PIN does not revoke existing sessions. | Security | Add a lockout per child account and revoke refresh tokens on reset. |
| 6 | **BLE has no authentication**: anyone nearby can connect | Classroom mix-ups and pranks | v1: identify-by-blink plus one connection at a time. v1.1: require a button press on the robot to pair. |
| 7 | **Compliance**: nothing has been tested. Budget about €8–25 k (ESTIMATE). | Legal requirement for selling | See SAFETY_COMPLIANCE.md. Do pre-scan testing on the prototype. |

## 4. Next physical steps
1. Order 5–30 rev A1 PCBs from JLC. Check the CPL rotations in JLC's preview first.
2. Buy one parts set; measure the motor and sensors; print one robot; adjust fits.
3. Flash firmware; run the factory test and `firmware/tools/bletest.py`; measure motor stall current, runtime and RSSI.
4. Create the Supabase EU project (`backend/README.md`); deploy; run the app against it; build the Android APK.
5. Pilot with 5 children; then pre-compliance testing.

## 5. Rev B cost-down (2026-12-23)
User request: ≤ €40 per robot at batch 5, with cheaper batteries and basic JLC parts. Decision E8.

| Change | Effect |
|---|---|
| 18650 + BQ24075 charger + NTC → **4×AA box** (NiMH or alkaline), no on-board charging | Battery + charging from ≈ €13.4 to ≈ €1.9 (box; cells sold separately). Safer chemistry; external NiMH charger. AA (≈2000 mAh) chosen over AAA (≈800 mAh) for similar price: ≈ 3.2 h driving on NiMH. |
| WS2812B + level shifter → 2 basic LEDs (red/green); USBLC6 ESD removed; ME6211 → HT7833 (8 V input) | JLC extended part types from 8 to **4** (ESP32-C3, DRV8833, USB-C, HT7833; JLC has no basic USB-C or suitable basic LDO). On-board parts from $8.22 to $7.04 per board. |
| Kit parts from AliExpress-class suppliers | Motors, sensors and cables about 60 % cheaper (prices are ESTIMATES, ±€3). |
| Battery box under a screwed engine-cover hood; 18650 bay and bottom lid removed; thinner shell walls, coarser layers | Filament from 257 g to **230 g**, print time from 28.2 h to **22.8 h**. |
| Firmware v0.2.0: 4×AA thresholds, NiMH/alkaline tables, 2-LED patterns, motor duty capped at 6 V equivalent | Compiles; 218 host tests pass. Integrator fix: no deep sleep when powered only from USB (switch off). |

**Result (batch 5, VAT not reclaimed, no cells; rev B1):**
- **€28.81 per robot** when PCBs are ordered 30 at a time.
- **€39.61 per robot** with a 5-board order.
- *Update 2026-12-27:* with the rover body (255 g, 26 h of printing) the current figures are **€29.75** and **€40.56**. A model bug that added the optional claw parts to every robot (shown as €32.11 for a while) is fixed. See `business/COSTS.md`.
- +€1.89 with 4 alkaline cells, or +€5.25 with cheap NiMH cells.
- On-board parts cost $6.24 per board; 4 extended JLC part types. Details are in `business/COSTS.md`.

**Rev B open items:**
1. ~~LDO pinout~~ **Verified (rev B1)** against the Holtek datasheet: SOT-89 pins are 1 GND, 2 VIN, 3 VOUT. The capacitors are fine. The UMW HT7833-A (C347195) is a valid substitute; the HXY "HT7833" (C19626986) has pins swapped and **must not be substituted**. The regulator runs hot on fresh alkalines: about +77 °C at 130 mA (200 °C/W). BLE-only use keeps the average current lower, but measure it on the prototype.
2. ~~Power switch~~ **Done (rev B1):** SW1 is now the SK12D07VG3 (C431547, $0.033). Its actuator sticks out 3 mm and sits inside the shell slot. Check which slider position is ON on the first board.
3. **USB ESD:** there is no ESD protection on USB D+/D−. Low risk, because USB is only used at the factory and by teachers.
4. **Motor PWM:** one LEDC channel per motor, with PWM switching between IN1 and IN2 on direction change. Untested on hardware.
5. **Shell walls:** 1.2 mm shell walls; do a drop test on the first print. The real 4×AA box size and lead exit still need checking.
6. **Ordering:** check the CPL rotations in JLC's preview, as before.
