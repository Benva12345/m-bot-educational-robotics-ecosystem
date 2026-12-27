# business/ status (updated 2026-12-27, rev B, rover body)

## Rev B cost result (batch of 5, rover body, EUR per robot, VAT 21% not reclaimed)
| Scenario | cells excluded | + 4 alkaline AA | + cheap NiMH |
|---|---:|---:|---:|
| (1) JLC order of 30 boards | 29.75 | 31.64 | 35.00 |
| (2) JLC order of 5 boards | 40.56 | 42.45 | 45.81 |
| (1) VAT reclaimed | 25.27 | 26.84 | 29.61 |
Target EUR 40 met in scenario (1); scenario (2) is just above it (40.56 without cells). Batch 50: 26.83; batch 500: 23.23. Tractor body instead: 28.88 (scenario 1).

## Fixes on 2026-12-27
- `cost_model.py` counted the optional claw add-on parts (servo, adapter cable, diode, capacitor) from `electronics/BOM.csv` in every robot (+EUR 3.23). Rows with ref `ADD-ON` are now skipped; the claw is costed only in the ARM_MODULE section.
- The model now uses the rover body (255.1 g, 26.0 h) as the default instead of the tractor (230 g, 22.8 h); `BODY` switches it.
- Rev B parts reusing the old charger refs (R3-R5, D2) are now counted under "Other" instead of "Charging system".
- `BUSINESS_PLAN.md` headline, pricing, break-even, cost-down and risk sections updated to these numbers (kit margin ~73% at batch 50, contribution ~EUR 57 per kit, lean break-even ~175 kits).

## Arm add-on (2026-12-26)
MG90S recommended: EUR 6.13/module incl. 5 min labour (SG90 5.03); retail EUR 16.90, margin ~56%. Cable: 1N5401 + 1000 uF 10 V + 1 k; print 22.7 g + 3 g rock. Servo prices are eBay.de search snippets (pages 403, URL match low confidence); AliExpress returns a bot check. See electronics/AUDIT.md for servo voltage and brown-out limits.

## Caveats
- electronics/BOM.csv still holds rev A; cost_model.py applies a rev B transform (drops BQ24075 + RGB/level shifter/USB ESD, basic AMS1117 LDO, SS12D07 switch, 2 basic LEDs; 3 JLC extended SMT parts: ESP32, DRV8833, USB-C). Re-run when electronics publishes the rev B BOM (transform becomes a no-op).
- AliExpress-class kit prices (motors, ultrasonic, TCRT5000, XH cables, POM ball, M3 screws, cheap NiMH) are ESTIMATES: AliExpress listings are not reachable by search; reference EU/US prices are in prices.csv. Uncertainty about +/-EUR 3 per robot.
- 4xAA fresh alkaline = 6.4 V at the motors/DRV8833 (TT motors rated 3-6 V): cap max duty in firmware (maxspd ~80%).
- Rev B removes battery safety cost items (no Li-ion): compliance docs in BUSINESS_PLAN.md/docs/SAFETY_COMPLIANCE.md still describe rev A (18650) and are out of date for battery sections; compliance cost ignored per user for now.
- 3D-design idea images were requested by the user but not part of this task (out of scope for business/).

## Earlier status (2026-12-21, rev A)

## Done
- `prices.csv` (43 rows): verified rows from search snapshots (LCSC ESP32-C3-MINI, DRV8833, BQ24075, AP2112K, USB-C; EU shops for motors, ultrasonic, XH cables, cells, holder, filament) and JLCPCB Economic PCBA fee table fetched directly from jlcpcb.com.
- `cost_model.py` -> `COSTS.md` (run OK): per-robot table, batch 5/50/500, sensitivity, levers.
- `BUSINESS_PLAN.md`, `docs/SAFETY_COMPLIANCE.md`, `docs/MANUFACTURING.md`.

## Key result
Batch of 5 = EUR 68.20/robot gross (target EUR 40 NOT met); optimised batch 5 = 48.61; batch 50 = 46.62; batch 500 = 39.69.

## Not verified / ESTIMATE
- Bare PCB, express shipping, customs/disbursement fees, USD/EUR 0.92, WS2812B, MOSFETs, switches, piezo, passives, XH header price, TCRT5000 modules, AliExpress motors, M3 screws, steel ball (EU), packaging, USB cable, printer/test-gear costs, all lab test costs.
- Search snapshots are undated; LCSC prices and stock change - re-quote in JLC cart before ordering. nkon Keeppower EUR 8.25 low confidence; aio.lv holder listing was valid to 2026-07-19 (recheck).
- Apple $99/yr and Google $25 not verified; GDPR ages for LT/FR from memory; GPSR/WEEE/RoHS dates from memory.
- RCWL-1601 price not found (RCWL-1604 EUR 1.70 listed instead); 3.3 V operation to verify.
- BOM in cost_model.py is the business team's estimate; electronics team's final BOM (INTERFACE.md) must replace it, and mechanical must supply filament grams/print hours.
- firmware/tools/bletest.py and the factory-test mode did not exist yet; MANUFACTURING.md references their intended behaviour.

## Open issues for integrator
1. EUR 40 target needs batch >= ~500, or VAT reclaim + cheaper parts + dropping line sensors; decide target or price accordingly.
2. DRV8833PWP (tube) is obsolete at TI; BOM must use DRV8833PWPR (LCSC C50506).
3. Count of JLC extended parts drives cost ($3.07 each per order): electronics team to use basic parts where possible.
4. Toy Safety Regulation 2025/2509 applies from 1 Aug 2030; Battery Reg removability 18 Feb 2027.
