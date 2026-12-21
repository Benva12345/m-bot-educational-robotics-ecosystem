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
