# Electronics status: M-Bot main board rev B2 (2026-12-26)

## Rev B2 (decision E8 note): servo-arm add-on on J8
- R28 (0 Ω, JLC basic C17168) is now fitted and JLC-placed, so J8 pin 3 = GPIO20 (shared with the red LED). Board layout and routing are unchanged; R28's footprint was already routed. DRC: 0 errors, 0 unconnected. Netlist check passes. CPL now has 55 placements, JLC BOM 32 lines.
- Adapter cable (INTERFACE.md): XH-4 → 3-pin servo plug, with an inline 1N5401 3 A silicon diode (≤ 5.85 V at the servo on fresh alkalines), a 1 kΩ signal resistor and 1000 µF 10 V at the servo end. Optional add-on cost $2.63 including the MG90S (ESTIMATE). Listed in BOM.csv, not in the kit total.
- J8 copper (0.5 mm) is fine for the 1.2 A worst case; no reroute was needed. Brownout analysis and firmware rules are in AUDIT §8: no arm moves while driving above 30 % PWM, slew limit ≤ 120 °/s, stall back-off, VBAT gating. Both motors at their limit plus a servo stall browns out on any pack except full NiMH.


## Rev B1 (decision E8 note): cheap power switch, HT7833 verified
- SW1 is now the SHOU HAN SK12D07VG3 (C431547, $0.033, 50 V / 300 mA). Its footprint `kicad/lib/mbot.pretty/SW_Slide_SPDT_Angled_SHOUHAN_SK12D07VG3` is drawn from the LCSC datasheet drawing: pins at 2.0 mm pitch, frame-leg slots 0.8 × 1.6 mm at 8.3 mm. The pins stay at X 12/14/16, Y 2.2, and the body face is flush with the rear edge. **The actuator protrudes 3.0 mm** (2 × 2 mm, centre Z ≈ 3.55 mm, X 13/15), which fits the 12 × 7 mm slot at X 8–20.
- HT7833 pinout verified against the Holtek HT78xx datasheet: 1 GND, 2 VIN, 3 VOUT, which matches the board. Capacitors meet the ≥ 1 µF in / ≥ 2.2 µF out requirement. The UMW HT7833-A second source has the same pinout. The HXY clone C19626986 does not and must not be used.
- I re-routed the board: rails are 0.5 mm minimum, motor nets 0.35 mm minimum (1.0 A regulated; 0.30 mm needed). DRC shows 0 errors and 0 unconnected pads, the netlist check passes, and the fab files, PDFs and BOM are regenerated.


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
| JLC assembly files | kicad/fab/mbot_bom_jlc.csv (32 lines), kicad/fab/mbot_cpl_jlc.csv (55 SMT placements, rev B2) | rev B. Check rotations in JLC's preview. |
| Priced BOM | BOM.csv (tools/make_bom.py, live JLC prices 2026-12-23) | rev B |
| Electrical audit | AUDIT.md | rev B |
| Mechanical/firmware interface | INTERFACE.md | rev B |
| Decisions | docs/DECISIONS.md E1–E8 | done |

## Verification
- **Netlist check** (kicad/check_netlist.py): PASS. 226 pins, 45 nets.
- **DRC** (KiCad 7.0.11, kicad/drc.rpt): **0 errors, 0 unconnected pads**. There are 72 warnings, all silkscreen (cosmetic).
- **Completeness** (patch_route.split_nets, independent of KiCad's DRC): every non-GND net is one connected group.
- Courtyards: no overlaps (kicad/layout_report.py). The antenna keep-out is enforced as a rule area.
- Routing (rev B1): pass-1 rails 0.5 mm, motor nets 0.35 mm, 3V3 0.3 mm (5 settings tried; 2 completed, and this one keeps the 0.5 mm rail minimum).

## Cost (BOM.csv, USD excl. VAT, 5-board quantity tier)
- **On-board parts: $6.30 per board** (live prices 2026-12-26; rev B1 $6.24, rev B $7.04, rev A1 $8.22). Rev B1 saved $0.80 by replacing SW1. R28 adds $0.001.
- **JLC extended SMT parts: 4** (ESP32-C3-MINI-1-N4, DRV8833PWPR, HRO TYPE-C-31-M-12, HT7833) × $3.07 = $12.28 per order = **$2.46 per board** at 5 boards (rev A1: 8 parts, $4.91 per board).
  - JLC has no basic USB-C receptacle and no basic LDO that meets Vin ≥ 7 V, ≥ 300 mA and low dropout (DESIGN §3).
  - The JST-XH headers, SW1 and BZ1 are extended parts too, but they are THT and hand-soldered, so they carry no fee.
- Off-board kit items: $8.11 (4×AA holder, 4 alkaline cells, 2 TT motors, sensors, JST housings, wire), partly ESTIMATE. NiMH cells instead of alkaline: about +$4.80.
- Not included: PCB fabrication and assembly setup (JLC economic: setup $8.18 + stencil $1.53 per order, plus about $2 bare PCB per board at qty 5; ESTIMATE), and THT hand soldering (about 4 min per board: J2–J8, SW1, BZ1).

## Open issues / to verify on the first boards
1. SW1 (rev B1): check the ON direction on the first article and mark it on the shell. The datasheet shows a shorting contact under the knob. The 3 mm actuator leaves about 1 mm to grip through a 2 mm shell wall.
2. HT7833 pinout: verified (rev B1). Thermal: RθJA is 200 °C/W, so it runs at about +77 °C on fresh alkaline at 130 mA. Prefer BLE.
3. CPL rotations: check them in JLC's preview, especially U3 (SOT-89, tab = pin 2 VIN), D4/D5 (SOD-123, cathode = pad 1), SW2, U4 and J1.
4. TT motor current at 6.4 V, and motor start on part-used alkaline cells (brown-out).
5. No USB ESD protection (AUDIT §7.1).
6. SW2 is only 1.5 mm tall: the printed plunger must reach it (INTERFACE.md).
