# Electronics status: M-Bot main board rev B (2026-12-23)

## Rev B (decision E8): cost reduction, 4×AA, no charger
- Removed: BQ24075 and its passives, charge LED, NTC and the 3rd battery pin, PGOOD, WS2812B-2020, SN74LV1T34, USBLC6-2SC6, ME6211.
- Added: B5819W diode-OR (D4 VSYS, D5 VBUS) → HT7833 3.3 V LDO; red LED on GPIO20 (active high) and green LED on GPIO8 (active low) under the light pipe; VBAT_SENSE divider 100 k/39 k.
- Changed: J2 is now XH-2 at the same centre; SW2 is an SMD TS-1187A (JLC basic, JLC-placed).
- Unchanged: outline, holes, rev A1 antenna-at-rear placement, connector centres, piezo, light-pipe position, GPIO map apart from GPIO8/20.
- Full change list: INTERFACE.md. Design numbers: DESIGN.md and calc/power_calc.out.

## Deliverables
| Item | File(s) | State |
|---|---|---|
| Part selection and calculations | DESIGN.md, calc/power_calc.py (+ .out) | rev B |
| Schematic (generated) | kicad/mbot.kicad_sch, kicad/mbot_schematic.pdf | rev B |
| PCB 70×50 mm, 2 layers (autorouted) | kicad/mbot.kicad_pcb, kicad/mbot_pcb_top.pdf / mbot_pcb_bottom.pdf | rev B |
| Gerbers and drill | kicad/fab/mbot_gerbers.zip (origin = SPEC rear-left corner) | rev B |
| JLC assembly files | kicad/fab/mbot_bom_jlc.csv (31 lines), kicad/fab/mbot_cpl_jlc.csv (54 SMT placements) | rev B. Check rotations in JLC's preview. |
| Priced BOM | BOM.csv (tools/make_bom.py, live JLC prices 2026-12-23) | rev B |
| Electrical audit | AUDIT.md | rev B |
| Mechanical/firmware interface | INTERFACE.md | rev B |
| Decisions | docs/DECISIONS.md E1–E8 | done |

## Verification
- **Netlist check** (kicad/check_netlist.py): PASS. 226 pins, 45 nets.
- **DRC** (KiCad 7.0.11, kicad/drc.rpt): **0 errors, 0 unconnected pads**. There are 69 warnings, all silkscreen (cosmetic).
- **Completeness** (patch_route.split_nets, independent of KiCad's DRC): every non-GND net is one connected group.
- Courtyards: no overlaps (kicad/layout_report.py). The antenna keep-out is enforced as a rule area.
- Routing: pass-1 rails at 0.5 mm and 3V3 at 0.3 mm (three settings tried in parallel; this one completed with no leftovers).

## Cost (BOM.csv, USD excl. VAT, 5-board quantity tier)
- **On-board parts: $7.04 per board** (rev A1: $8.22).
- **JLC extended SMT parts: 4** (ESP32-C3-MINI-1-N4, DRV8833PWPR, HRO TYPE-C-31-M-12, HT7833) × $3.07 = $12.28 per order = **$2.46 per board** at 5 boards (rev A1: 8 parts, $4.91 per board).
  - JLC has no basic USB-C receptacle and no basic LDO that meets Vin ≥ 7 V, ≥ 300 mA and low dropout (DESIGN §3).
  - The JST-XH headers, SW1 and BZ1 are extended parts too, but they are THT and hand-soldered, so they carry no fee.
- Off-board kit items: $8.11 (4×AA holder, 4 alkaline cells, 2 TT motors, sensors, JST housings, wire), partly ESTIMATE. NiMH cells instead of alkaline: about +$4.80.
- Not included: PCB fabrication and assembly setup (JLC economic: setup $8.18 + stencil $1.53 per order, plus about $2 bare PCB per board at qty 5; ESTIMATE), and THT hand soldering (about 4 min per board: J2–J8, SW1, BZ1).

## Open issues / to verify on the first boards
1. **SW1 is still the C&K OS102011MA1QN1 ($0.83, 12 % of the on-board cost).** The cheapest right-angle candidate is the SHOU HAN SK12D07VG3 (C431547, $0.033, 72 k stock, 300 mA, hand-soldered). Its datasheet could not be opened here (lcsc.com blocked), so its pin pitch and fixing-leg positions are unverified and its footprint was not drawn. Allowing lcsc.com, or measuring a sample, makes this a footprint-only change that saves $0.80 per board.
2. **HT7833 SOT-89 pinout**: check it against the datasheet before ordering (AUDIT §7.4).
3. CPL rotations: check them in JLC's preview, especially U3 (SOT-89), D4/D5 (SOD-123, cathode = pad 1), SW2, U4 and J1.
4. TT motor current at 6.4 V, and motor start on part-used alkaline cells (brown-out).
5. No USB ESD protection (AUDIT §7.1).
6. SW2 is only 1.5 mm tall: the printed plunger must reach it (INTERFACE.md).
