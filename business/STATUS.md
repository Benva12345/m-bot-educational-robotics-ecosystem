# business/ status (2026-12-21)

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
