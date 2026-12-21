# Electronics status: M-Bot main board rev A1 (2026-12-21)

## Rev A1 (decision E7): antenna moved to the rear edge
- U1 is rotated 180° at (53.0, 8.3). The antenna keep-out is X 45.4–60.6, Y 0–5.4, both layers, no copper; DRC checks it as a rule area.
- The charger block moved to the front-right. D2 is now at (43.0, 2.5) and SW2 at (57.6, 46.1). D1 and TP5 are unchanged. Details are in INTERFACE.md.
- I re-routed the whole board and regenerated the Gerbers, drill, CPL and PDFs. The netlist check passes and the BOM is unchanged (same parts).
- Routing: Freerouting completed the board only with pass-1 rails at 0.5 mm and 3V3 at 0.25 mm; I tried four settings. As a result, VBAT and VBUS now average 0.57 and 0.61 mm (rev A: 0.72/0.75). That is enough for 2 A peaks for a short time (about +20 °C at 0.5 mm). VOUT averages 0.81 mm and VSYS 0.67 mm.


## Deliverables
| Item | File(s) | State |
|---|---|---|
| Part selection and calculations | DESIGN.md, calc/power_calc.py (+ .out) | done |
| Schematic (generated) | kicad/gen_sch.py → kicad/mbot.kicad_sch, kicad/mbot_schematic.pdf | done |
| PCB 70×50 mm, 2 layers (generated, autorouted) | kicad/gen_pcb.py, kicad/patch_route.py → kicad/mbot.kicad_pcb, kicad/mbot_pcb_top.pdf / mbot_pcb_bottom.pdf | done |
| Gerbers and drill | kicad/fab/mbot_gerbers.zip (Gerber X2, Excellon PTH/NPTH, origin = SPEC rear-left corner) | done |
| JLC assembly files | kicad/fab/mbot_bom_jlc.csv (33 lines), kicad/fab/mbot_cpl_jlc.csv (62 SMT placements) | done, but rotations not yet checked (see below) |
| Priced BOM | BOM.csv (tools/make_bom.py, live JLC API prices, 2026-12-21) | done |
| Electrical audit | AUDIT.md | done |
| Mechanical/firmware interface | INTERFACE.md | done |
| Decisions | docs/DECISIONS.md E1–E6 | done |
| Full regeneration | kicad/run_all.sh (KiCad 7, Java, xvfb, freerouting-1.9.0.jar) | done |

## Verification
- **Netlist check** (kicad/check_netlist.py, stands in for ERC because KiCad 7's kicad-cli has none): PASS. 271 pins, 51 nets. The schematic netlist matches design.py. There are no single-pin nets, every power input has a driver, and no net has two outputs.
- **DRC** (KiCad 7.0.11 via pcbnew.WriteDRCReport, kicad/drc.rpt): **0 errors, 0 unconnected pads**. There are 68 warnings, all silkscreen (reference designators clipped by pads or the edge, or overlapping). They are cosmetic, and JLC clips silk on pads.
- **Completeness:** checked a second, independent way in patch_route.split_nets(): every non-GND net is one connected group. The reason: when zones were re-filled first, KiCad 7's Python DRC reported the wrong item pairs for unconnected items, so the board is now checked exactly as saved.
- Custom rule kicad/mbot.kicad_dru: a single-spoke thermal relief is accepted (hand-soldered GND THT pins).
- Courtyards: no overlaps (kicad/layout_report.py).
- Antenna keep-out (no copper, both layers) is enforced as a rule area.

## Cost (BOM.csv, USD excl. VAT, 5-board quantity tier)
- On-board parts: $8.22 per board.
- JLC extended-part fees: **8 unique extended SMT parts** × $3.07 = $24.56 per order = $4.91 per board at 5 boards. The 8 parts are BQ24075, DRV8833PWPR, ESP32-C3-MINI-1-N4, ME6211, USBLC6-2SC6, HRO TYPE-C-31-M-12, SN74LV1T34 and WS2812B-2020. Everything else is a basic part.
- Off-board kit items (cell, holder, NTC, 2 TT motors, sensors, JST housings, wire): $15.19, partly ESTIMATE.
- Not included: PCB fabrication and assembly setup (JLC economic: setup $8.18 + stencil $1.53 per order, plus about $2 of bare PCB per board at qty 5; ESTIMATE), and THT hand soldering (≈ 5 min per board).

## Open issues / to verify on the first boards
1. **CPL rotations**: KiCad rotations are exported unchanged. Check them in JLC's placement preview, especially U2 (VQFN), U4 (HTSSOP, rotated 270°), Q1/Q2 (SOT-23), U3/U6 (SOT-23-5), U5 (SOT-23-6), D3 (WS2812B-2020) and J1.
2. **TT motor stall current** has not been measured. The design assumes ≤ 1.5 A, limited to 1.0 A by the DRV8833 current regulation. Measure it, and check that the 1 A chopping does not cause audible noise or stutter.
3. The ESP32-C3-MINI-1 footprint and symbol come from espressif/kicad-libraries. The pin numbers were checked against the netlist, but the module datasheet values (strapping-pin reset pulls) were not re-verified (Espressif site not reachable from here).
4. USB-C power from 500 mA ports: the input limit is 1.07 A. The BQ24075 DPPM/VIN-DPM scales charging down on weak ports, so charging just takes longer.
5. The WS2812B-2020 runs from VSYS (3.0–5.0 V). Below about 3.5 V, blue/white may dim. That is acceptable for a status LED.
6. VBUS has no TVS beyond the BQ24075's 28 V OVP and the USBLC6. That is fine for USB-C cables. Add an SMAJ5.0A in rev B if field ESD failures appear.
7. Silkscreen cleanup (reference positions) can be done by hand in KiCad before ordering. It is not required for function.
8. Motor traces are 0.4–1.0 mm. 0.4 mm is enough for the 1.0 A regulated current (≈ +10 °C).

## Rev B ideas
Slide switch with a shorter actuator (≤ 2 mm), see INTERFACE D-E5. Move J5/J6 closer to the front edge if the mounting holes move. Add a pogo-pin footprint for the factory fixture.
