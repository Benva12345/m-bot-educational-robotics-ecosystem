# M-Bot manufacturing - batch of 5

Assumes: one operator, 1-2 FDM printers (>= 220x220 mm bed), JLCPCB assembles all SMD parts; **the 10 through-hole parts (7 JST-XH headers, power switch, button, piezo) are hand-soldered by our technician, ≈5 min per board** (electronics DECISIONS E6). The end user does no soldering. All cables are pre-crimped JST-XH. Print times are from PrusaSlicer (mechanical/PRINTING.md): ≈28 h and ≈257 g per robot.

## 1. Tools
| Tool | Purpose |
|---|---|
| FDM printer(s), PLA nozzle 0.4 mm, TPU-capable direct-drive | shell, chassis, wheels; TPU tyres |
| Filament dryer | TPU/PLA dry |
| Digital calipers, deburring tool, fine file | fit checks |
| Hex keys 2.5 mm, Phillips PH1 screwdriver | assembly |
| Wire cutters, small pliers | |
| Laptop with USB-C cable, PlatformIO/esptool, Python 3 + `bleak` for `firmware/tools/bletest.py` | flashing & test |
| Bench supply / USB power meter | charge test |
| Fixture: 3 cm block + line card + 20 cm wall target | sensor tests |
| Label printer or sticker sheets | serial labels |
| ESD mat/strap | handling PCBs |
| Optional crimping tool + XH housings | repairs only |

## 2. Procurement lead times (ESTIMATE; verify)
| Item | Source | Lead time |
|---|---|---|
| PCB + PCBA (Economic) | JLCPCB, express DHL/FedEx | production 5-8 working days + 3-6 days shipping; import VAT/customs handling extra |
| 18650 cells, XH cables, holders, sensors | EU shops (nkon, funduino, gleanntronics) | 2-7 days |
| TT motors/TCRT5000 modules | AliExpress | 10-25 days (use EU stock for batch 5) |
| Filament | EU shops | 2-5 days |
| Packaging | EU shop | 3-7 days |
Plan: order PCBA first; everything else arrives within the same window. Total ~3 weeks door to door.

## 3. Print plan (per robot, ESTIMATE 250 g PLA + 15 g TPU)
| Item | Per robot | Batch of 5 |
|---|---:|---:|
| PLA parts print time | ~12 h | 60 h |
| TPU tyres (2) | ~1.5 h | 7.5 h |
| Scrap allowance 10% | | ~7 h |
| **Printer-hours** | | **≈140 h per batch of 5 (+≈28 h spare set)**, about 7 days on 1 printer, 3.5 days on 2 and 1.8 days on 4. Recommendation: at least 2 printers. Shrinking the shell and chassis is a rev B goal. |
Notes: print plates of 2 robots (shell halves) overnight; print one spare set. Inspect for stringing, warp; reject parts failing the fit gauge (3 mm test pegs).

## 4. Assembly order and time (per robot)
| # | Step | Min | Skill |
|---|---|---:|---|
| 0 | (Per board, technician) hand-solder 7 JST-XH, SW1, SW2, BZ1; visual check | 5 | soldering |
| 0b | Prepare battery lead: 3-wire JST-XH (BAT+, GND, NTC); fix the 10 k NTC against the cell holder | 4 | technician |
| 1 | Clean/deburr parts (self-tapping M3 screws, no nuts) | 10 | basic |
| 2 | Fit tyres on wheels, wheels on TT motors | 5 | basic |
| 3 | Motors into chassis mounts, screws | 5 | basic |
| 4 | Caster ball + cap | 3 | basic |
| 5 | Mount PCB on standoffs (4 x M3) | 4 | basic |
| 6 | Plug motor L/R, ultrasonic, line sensors, battery holder wires (XH keyed) | 5 | basic |
| 7 | Flash + factory test (section 6) before closing | 8 | technician |
| 8 | Insert protected 18650 (observe polarity), close compartment (captive screw) | 3 | basic |
| 9 | Fit shell, light pipe, ultrasonic bezel, screws | 8 | basic |
| 10 | Label, QC checklist, pack | 10 | |
| | **Total** | **~70 min** (of which ≈9 min technician soldering/prep) | |

## 5. Firmware flashing station
1. Connect board by USB-C (native USB-Serial-JTAG). Hold USER/BOOT while plugging in if download mode is needed.
2. `pio run -t upload` (or `arduino-cli upload`) from `firmware/`; record firmware version.
3. Read hardware ID: BLE MAC (12 hex) - this is the **serial number** (BLE `I` command returns it). Print label `M-BOT <MAC>` + QR with the same string.
4. Do not flash with a cell inserted while USB is attached for the first power-up test of a new board; check no component heats in the first 10 s.

## 6. Test procedure (factory-test mode: switch on, then hold USER button for 2 s within 5 s of boot)
Holding the button *at* power-on selects the ESP32-C3 ROM download mode (GPIO9 strap), so the firmware uses a delayed hold. A test fixture can drive test pad TP5 (GPIO9, PCB (62.3, 18.5)) instead.
| Step | Check | Pass criteria |
|---|---|---|
| T1 | Power-on: slide switch, power LED | LED on; current < spec in idle (measure with USB meter / bench supply) |
| T2 | Factory test starts | LED sequence R/G/B, buzzer chirp, both motors forward/back 1 s each (wheels off ground), distance printed |
| T3 | Ultrasonic | reading within +/-10 mm at 100 mm and 200 mm block |
| T4 | Line sensors | black card vs white card: ADC difference > 1000 counts |
| T5 | Battery sense | `T` telemetry batt_mV within 50 mV of multimeter |
| T6 | USB charge | connect USB: charge LED on, flags=1, motors locked (flag 4), battery temp rise < 15 K over 30 min |
| T7 | BLE | run `python3 firmware/tools/bletest.py` (ping `P`, info `I`, motor `G`, telemetry `T`, deadman 600 ms stop, `W` identify) - all OK |
| T8 | Thermal (sample, 1 robot per batch) | 30 min drive + charge, thermocouples on cell/driver; record |
(Exact CLI flags of bletest.py: as defined by the firmware team; the script did not exist yet when this was written.)

## 7. QC checklist (print one per serial)
Serial (MAC): ____________  Date: ____  Operator: ____  FW: ____  PCB rev: ____  Cell lot: ____

| Check | Done | Note |
|---|---|---|
| Parts: printed parts visual OK, no cracks | ☐ | |
| Wheels spin freely, tyres seated | ☐ | |
| All XH connectors seated and keyed | ☐ | |
| Battery compartment screw captive, polarity mark correct | ☐ | |
| Factory test T1-T7 pass | ☐ | |
| Temperatures T8 (sample) | ☐ | |
| No sharp edges / small loose parts | ☐ | |
| Labels: age warning, CE, serial, battery warning, WEEE bin, manufacturer address | ☐ | |
| Manual + USB-C cable (if included) + spare kit | ☐ | |
| Final: PASS / FAIL, signature | | |

## 8. Packaging, spare parts, labelling
- Box (kraft mailer + paper/foam insert), robot, spare kit bag (2 tyres, 1 ball, 6 screws+nuts, 1 XH cable of each type), quick-start card with QR to app, safety leaflet (age, battery, charging, WEEE).
- Cell shipped **installed or separate?** Li-ion in equipment must follow carrier rules (UN3481); start by shipping cell installed-but-isolated/with documentation after checking carrier terms.
- Labels (on robot underside + box): manufacturer, address, EU contact, email, model "M-Bot Gen1", serial/MAC, batch, age warning 8+ / "not suitable under 3", CE (once DoC exists), battery data (cell capacity/chemistry), crossed-bin symbol, charging warning.

## 9. Traceability
Serial = BLE hardware ID (MAC). Keep a CSV: serial, date, PCB rev/order number, JLC order id, cell lot + supplier report ref, print batch/filament lot, firmware version, tester, QC result. Retain technical file and records 10 years (BK). Spare/return handling by serial.
