# M-Bot main board rev A1: electronics design

> Rev A1 (decision E7): ESP32-C3-MINI-1 rotated 180° to (53.0, 8.3), antenna at the rear edge. The charger block moved to the front-right. The circuit is unchanged. Coordinates are in INTERFACE.md.

Single source: `kicad/design.py` (parts, nets, LCSC numbers, placement). Everything else is generated from it
(`kicad/run_all.sh`). Calculations: `calc/power_calc.py`, with its output in `calc/power_calc.out`. The numbers below come from that script.

## 1. Block diagram

```
 USB-C (J1, HRO TYPE-C-31-M-12)            CC1/CC2: 5.1k to GND each (USB-C sink, 5 V only)
   │ VBUS ──C1 1µF──┐                       D+/D-: USBLC6-2SC6 (U5, rail pin to 3V3) ─► ESP32-C3 GPIO19/18 (native USB)
   │                ▼
   │         ┌───────────────┐  ISET 1.00k → ICHG 0.89 A     ILIM 1.5k → IIN ≤1.07 A   TMR 51k → 41 min / 6.8 h
   │         │  BQ24075 (U2) │  TS ◄── J2 pin 3: 10k NTC on cell   CE,EN1,SYSOFF=GND  EN2=OUT
   │         │ IN   OUT  BAT │  /CHG ─► red LED D2 (from VBUS)      /PGOOD ─► GPIO20 (10k to 3V3)
   │         └──┬─────┬──────┘
   │            │VOUT │VBAT ◄── Q1 AO3401A (reverse-polarity P-FET, gate 10k→GND) ◄── J2 pin 1 BAT+ (18650, front edge)
   │            ▼
   │   Q2 AO3401A load switch, gate: SW1 slide (ON=GND / OFF=VOUT) + 100k to source
   │            ▼ VSYS (3.0–4.2 V on battery, ≈4.6–5.2 V with USB present)
   │   ├─► DRV8833 VM (U4): BOUT→J3 motor L, AOUT→J4 motor R, xISEN = 2×0.1 Ω → Itrip 1.0 A
   │   ├─► ME6211C33 LDO (U3) → +3V3 → ESP32-C3-MINI-1, sensors, pull-ups
   │   ├─► WS2812B-2020 VDD (D3); DIN through SN74LV1T34 (U6, VCC=VSYS) from GPIO8
   │   ├─► 100k/100k divider → GPIO0 (VBAT_SENSE), green power LED D1
   │   └─► expansion J8 pin 4
```

## 2. Schematic description (by function)

| Block | Parts | Notes |
|---|---|---|
| USB-C input | J1, R1/R2 5.1 k, U5 USBLC6-2SC6, C1 | Sink only, default USB power. USBLC6 rail pin goes to 3V3, not VBUS, because VBUS can legally reach 6.4 V (BQ OVP range) and the USBLC6 rail is meant for ≤5.5 V. |
| Charger / power path | U2 BQ24075RGTR, R3/R4/R5, C2/C3, D2+R6, R7 | 28 V-tolerant input, OVP 6.6 V, 4.20 V regulation, NTC (TS), pre-charge and fast-charge safety timers, thermal regulation, power path (the robot runs from USB with a flat or missing cell). /PGOOD goes to GPIO20 = USB present. /CHG drives the charge LED. |
| Battery input | J2 (XH-3: BAT+, GND, NTC), Q1 AO3401A + R8 | Reverse-polarity P-FET. A reversed cell leaves Q1 off and its body diode reverse-biased. |
| Power switch | Q2 AO3401A, SW1 C&K OS102011MA1Q, R9 100 k | The slide switch only switches the FET gate (no load current through the switch). **Charging works with the switch OFF**, because the charger sits before the switch. |
| VSYS loads | C4/C5 22 µF, C6, C17 | Bulk capacitance for the motor driver (the DRV8833 datasheet asks for ≥10 µF). |
| 3V3 | U3 ME6211C33M5G-N, C8, C9, C10, C11 | 500 mA, Vin max 6 V (VSYS reaches ≤5.6 V on USB). |
| MCU | U1 ESP32-C3-MINI-1-N4, R13/C12 EN RC, R14/R16/R18 strap pull-ups | Pin map as in SPEC §3, except **GPIO20 = charger PGOOD** (see INTERFACE.md, D-E1). |
| Motor driver | U4 DRV8833PWPR, C15 2.2 µF VINT, C16 10 nF VCP, R23 nSLEEP 10 k to 3V3, RS1–RS4, R19–R22 | Current regulation at 1.0 A per bridge (0.8–1.2 A) using 2×0.1 Ω in series per bridge. The 4.7 k pull-downs on the four inputs keep the motors coasting during reset whatever the ESP32's internal reset pulls are. **Layout note:** U4 sits rotated so that its bridge B faces the left connector, so the left motor (SPEC AIN1/AIN2 = GPIO5/6) is wired to DRV pins BIN1/BIN2 and the right motor (SPEC BIN1/BIN2 = GPIO7/10) to AIN1/AIN2. Nets are named ML_*/MR_* (motor left/right). The GPIO→motor mapping of SPEC §3 is unchanged; firmware sees no difference. |
| RGB LED | D3 WS2812B-2020, U6 SN74LV1T34 level shifter, R17 100 Ω, C13/C14 | The LV1T34 input threshold is TTL-like (VIH 1.35–2.0 V) at any VCC, so 3.3 V logic drives the LED correctly even when VSYS is 5 V on USB. |
| Piezo | BZ1 TDK PS1240P02BT, R15 100 Ω, R14 10 k pull-up (GPIO2 strap) | The piezo is capacitive, so the strap pull-up sees no DC load. |
| Sensors | J5/J6 (XH-3: 3V3, GND, AO), R24–R27 10 k/33 k divider + C18/C19 10 nF, J7 (XH-4: 3V3, TRIG, ECHO, GND) | Line inputs are scaled to ≤2.53 V (ADC linear range). |
| Expansion | J8 (XH-4: 3V3, GND, EXP_IO, VSYS), R28 0 Ω DNP | EXP_IO is not connected by default. Fitting R28 joins it to GPIO20, which is shared with PGOOD. |
| Test pads | TP1 VSYS, TP2 3V3, TP3 GND, TP4 VBAT, TP5 BOOT/GPIO9, TP6 VBUS, TP7 U0TXD/GPIO21 | 1.5 mm pads, top side, for the factory test jig. |

The KiCad schematic (`kicad/mbot.kicad_sch`, PDF in `kicad/mbot_schematic.pdf`) is **generated**. Symbols are placed on a grid and connected with net labels on the pin ends; there are no drawn wires. It is electrically complete (the netlist exported from it is checked against design.py), but it is not a hand-drawn, presentation-quality schematic. The diagram above and the table are the readable form.

## 3. Charger choice (TI BQ24075RGTR, LCSC C15464)

| Candidate | OVP | NTC | Timer | Power path | JLC (2026-12-21) | Verdict |
|---|---|---|---|---|---|---|
| **BQ24075** | 6.6 V, IN rated 28 V | yes (TS, 0–50 °C) | yes (programmable) | yes, OUT regulated 5.5 V, SYSOFF | $0.81 @10, 19.6 k stock | **chosen** |
| BQ24072 | 6.6 V | yes | yes | yes, OUT = VBAT+225 mV | $0.86, 394 stock | low stock. The lower VSYS on USB would make the WS2812 easier, but there is no SYSOFF and the price is the same. |
| BQ24074 | 10.5 V | yes | yes | yes | $1.88 | 2× the price, and the higher OVP is not needed. |
| TP4056 (module) | no | TEMP pin | no | no | ~$0.05 | rejected in D3 (no OVP, no timer, no power path) |
| BQ21040 / BQ25170 | yes | yes | yes | no | not stocked at JLC | no power path, so the robot would not run on USB with a flat cell |

**Where the load connects.** The load hangs on the power-path **OUT** pin, not on the battery node. From the TI datasheet (SLUS810N, checked on ti.com):
* OUT and BAT discharge current: 4.5 A recommended, 5 A absolute maximum. Our worst case is about 2.6 A, so there is margin.
* The BAT→OUT FET drops 50 mV typ / 100 mV max at 1 A, which is roughly 50 mΩ.
* With no input connected, the IC still runs **short-circuit protection on OUT**: if VOUT falls below VBAT−250 mV for 250 µs, OUT switches off and retries every 60 ms. This protects the VSYS and expansion wiring before the cell PCM has to act.
* The charge current is measured on the battery side, so the system load does not upset termination or the timer. Input current is shared between system and charger with DPPM and supplement mode.
* The board runs from USB without a battery fitted, which makes factory flashing and testing possible.

Settings: ICHG = 890/1.00 k = 0.89 A (0.80–0.97 A), about 0.36 C for a 2500 mAh cell (≤0.5 C ✓). IIN,max = 1610/1.5 k = 1.07 A. Pre-charge is 88 mA and termination about 89 mA. Pre-charge timer 41 min typ, fast-charge timer 6.8 h typ (5.1 h minimum). A 3500 mAh cell finishes in about 3.9 h, so the timer does not cut a healthy charge short.

## 4. Current budget (calc/power_calc.out §1)

| Case | Current from the cell |
|---|---|
| Idle, BLE connected, ultrasonic + 2 line sensors on | 92 mA |
| Driving, two TT motors running (typ 0.25 A each, ESTIMATE) | 0.61 A |
| BLE TX peak plus motors | 0.70 A |
| **Worst case: both motors stalled.** The DRV8833 regulates them to 1.0 A each (1.2 A max) | **2.6 A** |
| Future Wi-Fi OTA peak (motors locked) | 0.40 A |

ESP32-C3 currents (BLE avg 40 mA, peak 130 mA, Wi-Fi TX 350 mA) are ESTIMATEs from the Espressif datasheet. They could not be re-checked here because espressif.com is blocked. The TT motor figures are ESTIMATEs and need a bench measurement (no-load, running and stall current at 3.7 V). Without the current limit, a stalled TT motor would draw about 1.0 A at 4.2 V if R_wind ≈ 3.5 Ω. Cheap motors vary, and the 0.2 Ω sense resistors keep the worst case bounded.

## 5. Traces and thermal

Trace widths follow IPC-2221 (external layer, 1 oz): 1 A needs 0.30 mm for a 10 °C rise, and 2 A needs 0.78 mm. Routing (`kicad/run_all.sh`) works like this:
1. Fixed pre-routes from `design.py` (PREROUTE_*): the USB-C VBUS pad pairs are joined by vias and a 0.8 mm bar on B.Cu, and the DRV8833 VCP, VM and VINT pins escape straight down to their capacitors.
2. Freerouting pass 1 routes the rails at a minimum width that leaves routing room: VBUS/VBAT/BAT_RAW/VOUT/VSYS 0.6 mm, motor nets 0.4 mm (motor current is regulated to 1.0 A), 3V3 0.3 mm.
3. Pass 2 completes the remaining connections. Rail wiring may be ripped up and rerouted at 0.5/0.3/0.3 mm.
4. `widen()` grows every rail segment toward 0.8–1.0 mm as far as 0.2 mm clearance allows.
5. `patch_route.py` then checks every net for completeness on its own (KiCad's anchor connectivity) and routes any leftover with a grid A* router. In the final run nothing was left over.

Achieved widths are in `kicad/widen.log`. Rev A1 width-weighted averages: VBUS 0.61, VBAT 0.57, VOUT 0.81, VSYS 0.67 mm (minimum 0.5 mm), 3V3 0.51 mm, motor nets 0.40–0.74 mm (minimum 0.4 mm, which is enough for 1.0 A). In rev A1, pass 1 uses 0.5 mm rails and 0.25 mm 3V3. The 0.3 mm minimums on VBUS, VBAT and VOUT are pad necks under 1 mm long. Both layers carry a GND pour.

| Part | Condition | Dissipation | ΔT / Tj |
|---|---|---|---|
| DRV8833 (RθJA 40.5 °C/W) | 2×0.25 A running | 0.06–0.08 W | +3 °C |
| DRV8833 | both bridges in current limit, 1.2 A, Rds hot | 1.87 W | Tj ≈ 116 °C at 40 °C ambient (TSD 150 °C) |
| ME6211 (≈250 °C/W, ESTIMATE) | battery 4.2 V, BLE peak 178 mA | 0.16 W | +40 °C |
| ME6211 | USB, VSYS 5.0 V, BLE peak | 0.30 W | +76 °C. Acceptable because it is not continuous; LDO thermal shutdown is the backstop |
| BQ24075 (44.5 °C/W) | charging 0.89 A at VBAT 3.0 / 3.6 / 4.0 V | 1.78 / 1.25 / 0.89 W | +79 / +55 / +40 °C. The IC's own thermal loop reduces ICHG at TJ 125 °C, so a hot board only charges more slowly |
| AO3401A Q1/Q2 (85 mΩ max @ −2.5 V) | 0.6 A / 2.6 A | 31 / 573 mW | +4 / +72 °C (stall is transient) |

The EP vias are 0.3 mm drill (JLC standard). They are placed under U2 (4 vias) and U4 (8 vias) into the bottom GND pour.

## 6. Battery runtime and charging (calc §6)

| Cell | Continuous driving | Classroom (30 % driving) | Idle connected | Charge 0→100 % |
|---|---|---|---|---|
| 2500 mAh | 3.5 h | 8.6 h | 23 h | ≈3.0 h |
| 3000 mAh | 4.2 h | 10.3 h | 28 h | ≈3.4 h |
| 3500 mAh | 4.9 h | 12.1 h | 32 h | ≈3.9 h |

Runtime assumes 85 % usable capacity above the 3.45 V motor lock-out (ESTIMATE).

## 7. Protection summary

| Hazard | Protection |
|---|---|
| Cell inserted or wired backwards | Q1 P-FET stays off and its body diode is reversed. If USB is plugged in at the same time, the charger's BAT short-circuit detection (VBAT < 1.8 V, 7.5 mA source) limits current to a few mA. This is by analysis only; it must be tested. |
| Over-voltage charger / bad cable | BQ24075 IN is rated 28 V and blocks above 6.6 V (OVP) |
| Over-charge | BQ24075 regulates to 4.20 V ±1 %. The safety timers and the cell's PCM are back-ups. |
| Over-temperature while charging | 10 k NTC on the cell, so charging only runs between 0.5 °C and 51 °C (B3435). The IC's thermal regulation works independently. |
| NTC lead missing or a 2-pin cable fitted | TS floats high, the IC sees a "cold" fault and **does not charge** (fail-safe) |
| Over-discharge | Firmware locks the motors below 3.45 V and sleeps below 3.30 V. The cell PCM (~2.5–3.0 V) is the last resort. |
| Short on VSYS / expansion / motor wires | BQ24075 OUT short-circuit detection (hiccup) and the DRV8833 OCP (≥2 A, retry). The cell PCM is the last resort. |
| Motor stall | DRV8833 current regulation at 1.0 A per motor, plus its thermal shutdown |
| ESD on USB | USBLC6-2SC6 on D+/D−. VBUS relies on the BQ24075 (2 kV HBM) plus C1. **No dedicated VBUS TVS.** Pre-compliance ESD testing (IEC 61000-4-2) is needed. |
| ESD on external sensor connectors | Series 10 k on the line inputs. The ultrasonic lines go directly to the GPIOs (ESP32-C3 has ±2 kV HBM on-chip). Open issue: consider series resistors or a TVS array. |

## 8. Charging procedure (user / teacher instructions)

1. Charge the robot with an adult present, indoors, on a hard non-flammable surface, at 5–40 °C room temperature.
2. Use a USB-C phone charger or computer port that supplies **5 V, at least 1 A**. The board draws up to 1.07 A. A 500 mA computer port may cut out or charge very slowly.
3. The power switch can be ON or OFF. With it OFF the robot stays off and simply charges. With it ON the robot works, but the motors are locked while the cable is connected.
4. The **red** charge LED is on while charging and goes off when the battery is full, after about 3–4 h. **Fast blinking (2 Hz) means a safety-timer fault.** Unplug the robot, wait, and try once more. If it blinks again, the cell or the robot needs checking (contact support).
5. If the red LED never comes on with a cable connected and the battery not full, check the battery cable. It must be the 3-wire cable with the temperature sensor.
6. Do not charge a damaged, swollen or wet battery. Only use the protected 18650 cell type that was supplied.
7. Unplug the robot once charging is finished. Store it switched OFF.
