# M-Bot main board rev B2: electronics design

> Rev B (decision E8, 2026-12-23): cost reduction. The 18650 + BQ24075 charger is replaced by a **4×AA pack (NiMH or alkaline) with no on-board charging**. The WS2812B + level shifter become two plain LEDs. The USBLC6 is removed, the LDO is replaced and SW2 is now an SMD part. Board outline, holes, antenna-at-rear placement (rev A1), connector centres and the GPIO map (except GPIO8/GPIO20) are unchanged. The change list is in INTERFACE.md. The rev A/A1 charger design is in git history.

Single source: `kicad/design.py` (parts, nets, LCSC numbers, placement). Everything else is generated from it
(`kicad/run_all.sh`). Calculations: `calc/power_calc.py`, with its output in `calc/power_calc.out`. The numbers below come from that script.

## 1. Block diagram

```
 4×AA pack (off-board holder, 3.6–6.6 V) ── J2 (XH-2, front edge) ── BAT_RAW
                                                                       │
                     Q1 AO3401A reverse-polarity P-FET (gate 10k → GND) ▼
                                                                     VBAT ── TP4
                     Q2 AO3401A load switch, gate: SW1 slide (ON = GND / OFF = VBAT) + 100k to source
                                                                       ▼
                                                                     VSYS = switched VBAT ── TP1
   ├─► DRV8833 VM (U4): BOUT→J3 motor L, AOUT→J4 motor R, xISEN = 2×0.1 Ω → Itrip 1.0 A
   ├─► 100k/39k divider → GPIO0 (VBAT_SENSE, Vbat = Vadc × 139/39), green power LED D1 (1k)
   ├─► expansion J8 pin 4 (up to 6.6 V)
   └─► D4 B5819W ──┐
                    ├── VIN_LDO ── C8 10µF ── HT7833 (U3, SOT-89, 8 V max, 500 mA) ── +3V3 ── ESP32-C3-MINI-1, sensors
 USB-C (J1) VBUS ─► D5 B5819W ──┘          (USB = programming / bench power only; never reaches the battery)
   CC1/CC2: 5.1k to GND (5 V sink).  D+/D−: direct to GPIO19/18 (native USB-Serial-JTAG).

 Status LEDs under the light pipe (35, 40):  GPIO20 → 470 Ω → RED D2 → GND (active high)
                                             3V3 → 100 Ω → GREEN D3 → GPIO8 (active low, 10k pull-up keeps the strap high)
```

## 2. Schematic description (by function)

| Block | Parts | Notes |
|---|---|---|
| USB-C input | J1, R1/R2 5.1 k, C1 | Sink only, 5 V. Used for flashing, the serial console and bench power. **No ESD array** (no JLC basic part exists, see AUDIT §7). |
| Battery input | J2 (XH-2: BAT+, GND), Q1 AO3401A + R8 10 k | Reverse-polarity P-FET. A reversed pack leaves Q1 off and its body diode reverse-biased. |
| Power switch | Q2 AO3401A, SW1 SHOU HAN SK12D07VG3 (rev B1), R9 100 k | The slide switch only switches the FET gate (no load current through the switch: 66 µA through R9 when ON, plus the nC gate charge at the moment of switching; rating 50 V / 300 mA, contact resistance ≤ 30 mΩ, 5000 cycles). Off-state drain < 1 µA. |
| VSYS loads | C4/C5 22 µF 25 V, C6, C17 | Bulk capacitance for the motor driver (DRV8833 asks for ≥ 10 µF). |
| Logic supply | D4/D5 B5819W, U3 HT7833, C8 10 µF 25 V, C9/C10 10 µF, C11 | Diode-OR of VSYS and VBUS. D4 stops USB from back-feeding the battery (alkalines must never be charged). D5 stops the battery from driving VBUS. |
| MCU | U1 ESP32-C3-MINI-1-N4, R13/C12 EN RC, R14/R16/R18 strap pull-ups | Pin map as in SPEC §3, except GPIO8 = green LED (active low) and GPIO20 = red LED (active high). |
| Motor driver | U4 DRV8833PWPR, C15 2.2 µF VINT, C16 10 nF VCP, R23 nSLEEP 10 k to 3V3, RS1–RS4, R19–R22 | VM = VSYS, up to 6.6 V (VM max 10.8 V). Current regulation at 1.0 A per bridge (0.8–1.2 A): 2 × 0.1 Ω in series per bridge. The 4.7 k pull-downs keep the motors coasting during reset. Bridge B drives the left motor and bridge A the right motor (layout); firmware sees the SPEC mapping. |
| Status LEDs | D2 red NCD0805R1 + R6 470 Ω (GPIO20), D3 green KT-0805G + R17 100 Ω (GPIO8), R16 10 k | Red ≈ 2.8 mA. Green 2–7 mA depending on Vf (2.6–3.1 V). With GPIO8 high (or floating at boot through R16) the green LED has 0 V across it. |
| Piezo | BZ1 TDK PS1240P02BT, R15 100 Ω, R14 10 k pull-up (GPIO2 strap) | unchanged |
| Sensors | J5/J6 (XH-3: 3V3, GND, AO) with 10 k/33 k dividers + 10 nF, J7 (XH-4: 3V3, TRIG, ECHO, GND) | unchanged |
| Expansion | J8 (XH-4: 3V3, GND, EXP_IO, VSYS), R28 0 Ω (fitted, rev B2) | EXP_IO = GPIO20 (shared with the red LED): servo-arm signal. Adapter cable and limits: INTERFACE.md, AUDIT §8. |
| Test pads | TP1 VSYS, TP2 3V3, TP3 GND, TP4 VBAT, TP5 BOOT/GPIO9, TP6 VBUS, TP7 U0TXD/GPIO21 | unchanged positions |

The KiCad schematic (`kicad/mbot.kicad_sch`, PDF `kicad/mbot_schematic.pdf`) is generated: symbols on a grid, connected by net labels on the pin ends. It is electrically complete (the netlist exported from it is checked against design.py), but it is not a presentation-quality drawing.

## 3. Battery and regulator choice

**Battery (integrator/user decision E8).** 4×AA in series covers both chemistries: NiMH 4.8 V nominal (5.8 V off the charger, 3.8 V empty) and alkaline 5.0 V nominal under load (6.4–6.6 V fresh, 3.6 V empty). 3×AA was rejected: NiMH would sit at 3.6 V nominal, below what the LDO needs. AAA has a third of the capacity at a similar price. Without on-board charging there is no charger IC, NTC, OVP or safety timer, and no lithium cell to ship (no UN38.3 paperwork).

**3.3 V regulator.** Requirements: Vin max ≥ 7 V (fresh alkaline 6.6 V), ≥ 300 mA (Wi-Fi TX bursts of 350 mA), low dropout (the pack ends at 3.6 V minus a Schottky drop). JLC parts search on 2026-12-23, basic library only:

| Basic part | Vin max | Iout | Dropout | Verdict |
|---|---|---|---|---|
| AMS1117-3.3 (C6186) | 15 V | 1 A | 1.1 V | needs VBAT ≥ 4.8 V (1.2 V/cell): the robot would stop at half capacity. Rejected. |
| XC6206P332MR (C5446) | 6 V | 200 mA | 0.25 V | Vin and current too low. Rejected. |
| HT7533-1 (C14289) | 30 V | 100 mA | low | current too low. Rejected. |

No basic LDO meets all three requirements, so U3 is the **extended part Holtek HT7833 (C50936, SOT-89, 8 V operating / 8.5 V abs max, 500 mA, dropout 360 mV typ / 500 mV max at 500 mA, Iq 5 µA)**. Rev B1: pinout and capacitors verified against the Holtek HT78xx datasheet: SOT-89 pin 1 GND, pin 2 VIN (tab), pin 3 VOUT, matching the board; the datasheet asks for C1 ≥ 1 µF in and C2 ≥ 2.2 µF out (typical circuit 10 µF / 10 µF); the board has 10 µF in (C8) and 2 × 10 µF + 100 nF out (C9, C10, C11). Second source with the same pinout (verified, UMW datasheet): UMW HT7833-A (C347195, 12 V, 450 mA, 90 mV at 40 mA, $0.06). **Do not substitute other "HT7833" clones blindly:** HXY HT7833 (C19626986) has pin 2 = VOUT and pin 3 = VIN. The extended fee is $0.61 per board at a batch of 5. An AMS1117 would be cheaper by that amount but loses about half the battery life.

**Diodes.** B5819W (C8598, basic, 40 V, 1 A). D4 drop: about 0.2 V at 40 mA and 0.42 V at 350 mA.

## 4. Current budget (calc/power_calc.out §1)

| Case | Current from the battery |
|---|---|
| Idle, BLE connected, ultrasonic + 2 line sensors on, green LED | 97 mA |
| Idle, Wi-Fi connected instead of BLE | 152 mA |
| Driving, two TT motors running (typ 0.25 A each, ESTIMATE) | 0.60 A |
| Wi-Fi TX peak + both motors running | 0.91 A |
| **Worst case: both motors stalled**, DRV8833 regulation at 1.0 A each (1.2 A max) | **2.8 A** (transient) |
| 3V3 rail | 94 mA typ, 403 mA peak (HT7833 rated 500 mA) |

**Motor current limit at 4×AA voltages.** A TT motor (R_wind ≈ 4 Ω, ESTIMATE) would stall at 1.42 A from 6.6 V and 1.38 A from fresh alkaline at 6.4 V. The DRV8833 still regulates each bridge to 1.0 A, so the 1.0 A setting is kept. Its OCP (≥ 2 A) is not reached.

**3.3 V headroom (calc §3).** Full regulation needs VBAT ≥ 3.59 V at 40 mA, ≥ 3.80 V at 150 mA and ≥ 4.07 V at a 350 mA Wi-Fi burst. At the empty-pack voltage of 3.6 V the module still gets 3.3 V at BLE load. During a Wi-Fi burst it gets about 2.83 V, below the ESP32-C3 3.0 V minimum. Firmware should therefore treat **VBAT < 4.0 V (loaded) as "battery low": lock the motors and warn**, and go to deep sleep below 3.6 V. On USB alone, VIN_LDO ≈ 4.6 V, which leaves 0.9 V of margin.

**Battery sag (calc §4).** NiMH (pack Ri ≈ 0.12 Ω) drops only 0.07 V when driving. Alkaline (pack Ri ≈ 0.8 Ω fresh, 2–3× that when used) drops 0.48 V when driving and up to about 2 V at a double stall. With nearly empty alkalines, a hard motor start can brown out the ESP32. The firmware ramps the PWM (soft start), and the 44 µF on VSYS plus the D4 diode (which isolates C8 from VSYS dips) ride through short dips. 🔬 Test the motor start on a part-used alkaline pack. **NiMH is the recommended classroom battery.**

## 5. Traces and thermal

Trace widths follow IPC-2221 (external layer, 1 oz): 1 A needs 0.30 mm for a 10 °C rise, and 2 A needs 0.78 mm. The routing flow is unchanged from rev A1 (fixed pre-routes, 2-pass Freerouting, `widen()`, `patch_route.py` completeness check). Rev B1 pass 1 uses rails 0.5 mm, motor nets 0.35 mm and 3V3 0.3 mm.

Achieved widths, rev B1 (`kicad/widen.log`), as width-weighted average / minimum in mm: VSYS 0.71 / 0.5, VBAT 0.69 / 0.5 (116 mm long, from Q1 at the front to Q2 at the rear), BAT_RAW 0.73 / 0.5, VIN_LDO 0.70 / 0.5, VBUS 0.64 / 0.5, 3V3 0.59 / 0.3, motor nets 0.37–0.70 / 0.35 (1.0 A regulated: 0.30 mm needed for +10 °C). A 0.5 mm trace carries the 0.6 A driving current with < 5 °C rise. The 2.8 A double stall is a transient (the DRV8833 chops at 1 A per bridge, and firmware stops a stalled motor). Both layers have a GND pour.

| Part | Condition | Dissipation | ΔT / Tj |
|---|---|---|---|
| HT7833 (SOT-89, RθJA 200 °C/W and PD 0.5 W at 25 °C per the Holtek datasheet, no extra copper) | fresh alkaline 6.6 V, 130 mA | 0.39 W | +77 °C. Inside the 0.5 W rating but warm: the VIN_LDO tab copper helps; prefer BLE (≈95 mA) over continuous Wi-Fi on fresh alkalines 🔬 |
| HT7833 | 6.6 V, 350 mA Wi-Fi burst | 1.04 W | burst only (ms). Thermal shutdown is the backstop |
| HT7833 | NiMH 5.8 V / 4.8 V, 130 mA | 0.28 / 0.15 W | +57 / +31 °C |
| DRV8833 (RθJA 40.5 °C/W) | both bridges at 1.2 A, Rds hot | 1.45 W | Tj ≈ 99 °C at 40 °C ambient (TSD 150 °C) |
| D4 B5819W | 0.35 A | 0.15 W | fine |
| AO3401A Q1/Q2 | 2.6 A stall (Vgs ≥ −3.6 V) | ≤ 0.58 W each | transient only |

The DRV8833 EP has 8 × 0.3 mm vias to the bottom GND pour.

## 6. Battery runtime (calc §6, ESTIMATE)

| Pack | Continuous driving (0.60 A) | Classroom: 30 % driving (0.25 A avg) | Idle, connected (97 mA) |
|---|---|---|---|
| 4 × NiMH 2000 mAh | 3.2 h | 7.7 h | 19.5 h |
| 4 × alkaline AA | 2.2 h (≈1300 mAh usable at 0.6 A) | 6.9 h | 23.6 h |

Alkaline capacity collapses at high current, so NiMH lasts longer when driving and costs less over a school year (≈500 cycles). The motor and ESP32 currents are ESTIMATEs, so measure them on the first boards.

## 7. Protection summary

| Hazard | Protection |
|---|---|
| Pack inserted or wired backwards | Q1 P-FET stays off and its body diode is reversed: no current flows. |
| USB charging the battery (alkaline leakage/rupture risk) | **Impossible by topology**: D4 blocks VIN_LDO → VSYS. The tiny D4 reverse leakage (µA) is absorbed by the 139 k divider and the power LED on VSYS, so VSYS stays below VBAT and Q2's body diode never conducts. |
| Battery driving the USB host | D5 blocks VIN_LDO → VBUS. |
| Over-voltage on USB (bad charger) | HT7833 Vin max 8 V. No OVP; a USB source above 8 V would damage U3 (USB-C without PD only supplies 5 V; this 5.1 k sink never asks for more). |
| Over-discharge | Firmware locks the motors below about 4.0 V (loaded) and sleeps below 3.6 V (0.9 V/cell). |
| Short on VSYS / expansion / motor wires | DRV8833 OCP (≥ 2 A, retry) for the motors. **No electronic fuse on VSYS or J8**: an AA pack can deliver > 5 A into a short. Mitigation: J8 is not user-facing; add a PTC in the battery lead (kit item, ESTIMATE $0.05) if wanted. |
| Motor stall | DRV8833 current regulation at 1.0 A per motor, plus thermal shutdown |
| ESD on USB | **None on the board (USBLC6 removed).** ESP32-C3 pins have about ±2 kV HBM on-chip. See AUDIT §7. |
| ESD on sensor connectors | Series 10 k on the line inputs. The ultrasonic lines go directly to the GPIOs. |

## 8. Battery instructions (user / teacher)

1. Use 4 × AA: rechargeable NiMH (recommended, charge them in an external charger) or alkaline. Do not mix old and new cells or different types.
2. The robot never charges batteries. USB-C is for programming and can power the robot's brain from a computer while the switch is OFF (the motors do not run on USB alone).
3. Switch OFF and remove the batteries for long storage (alkaline leakage).
4. Red LED blinking (firmware) = battery low: replace or recharge the cells.
