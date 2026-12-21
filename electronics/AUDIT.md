# Electrical compatibility audit: M-Bot main board rev A (valid for rev A1)

> Rev A1 (decision E7) changes only placement and routing: the module antenna moved to the rear edge and the charger block moved to the front-right. The schematic, the netlist and every value below are unchanged; the netlist check still passes.

Status legend: ✅ OK by datasheet and analysis · ⚠️ OK with a condition or note · 🔬 must be verified on the bench.
TI values were checked in the current datasheets on ti.com (BQ24075 SLUS810N, DRV8833, SN74LV1T34) on 2026-12-21.
Espressif values are from the ESP32-C3 / ESP32-C3-MINI-1 datasheets as remembered: espressif.com is blocked in this environment, so they were not re-read, and they are marked 🔬 where it matters.

## 1. Supply rails

| Rail | Range | Consumers (absolute max / operating) | Result |
|---|---|---|---|
| VBUS | 0–6.4 V operating, BQ rated 28 V | BQ24075 IN (28 V), R6 + red LED, USBLC6: **not** on VBUS | ✅ |
| VBAT (after Q1) | 2.5–4.23 V | BQ24075 BAT (5 V abs) | ✅ |
| VSYS on battery | 3.0–4.2 V (minus about 0.1 V path drop) | DRV8833 VM 2.7–10.8 V, ME6211 2–6 V, WS2812B-2020 3.7–5.3 V, LV1T34 1.6–5.5 V | ⚠️ the WS2812 is below its 3.7 V minimum when the cell is under about 3.8 V. It still lights, but blue/green get dimmer. This is a SPEC choice (VDD from VSYS) 🔬 |
| VSYS on USB | VOUT = VIN − 0.3 V (typ, 1 A) → **4.6–5.2 V**, regulated ≤5.6 V for VIN up to OVP | DRV8833 ✅, ME6211 Vin max 6.0 V ✅, WS2812 max 5.3 V ⚠️ (only reached with a VIN > 5.4 V source; USB VBUS is ≤5.25 V nominal), LV1T34 5.5 V ✅ |
| +3V3 | 3.3 V ±2 % | ESP32-C3 3.0–3.6 V, HC-SR04P 3.0–5.5 V, TCRT5000 module, pull-ups | ✅ |

**Answer to the integrator's question (USB detection):** with this topology, VSYS on USB is VOUT, which follows VIN minus the IN→OUT FET drop (300 mV typ, 475 mV max at 1 A). VSYS is therefore above 4.3 V whenever the source delivers ≥4.75 V, and typically 4.6–5.0 V. A weak source can fall below that, and then the BQ24075 DPPM threshold of 4.3 V limits charging. The VSYS > 4.30 V heuristic works but is marginal, so **PGOOD has been routed to GPIO20** (see INTERFACE.md D-E1). GPIO20 low means a valid USB input (VBAT+80 mV < VIN < 6.6 V).

## 2. Logic interfaces

| Interface | Driver → receiver | Levels | Result |
|---|---|---|---|
| GPIO5/6 → DRV8833 BIN1/BIN2 (motor L), GPIO7/10 → AIN1/AIN2 (motor R) | ESP 3.3 V CMOS → DRV VIH 2.0 V / VIL 0.7 V, 150 k internal pull-down | VOH ≈3.3 V > 2.0 ✅ | ✅ |
| nSLEEP | 10 k to 3V3 (VIH nSLEEP 2.5 V) | 3.3 V ✅. nSLEEP rises with 3V3, so the driver stays asleep while the LDO starts up | ✅ |
| GPIO8 → SN74LV1T34 → WS2812 DIN | LV1T34 VIH 1.35 V (VCC 3.3 V) to 2.0 V (VCC 5 V). Output swings to VCC = VSYS = LED VDD | VIH(WS2812) = 0.7·VDD is met at every VSYS | ✅ (without U6 it would fail: 0.7 × 4.9 V = 3.43 V > 3.3 V) |
| WS2812 power-up | GPIO8 strap pull-up → U6 output high → DIN high and idle | The WS2812 latches nothing without a ≥280 µs low reset followed by data | ✅ |
| GPIO21 (U0TXD) → ultrasonic TRIG | 3.3 V → HC-SR04P TRIG (3.3 V variant) | The ROM boot log on U0TXD fires a few harmless pings | ✅ |
| Ultrasonic ECHO → GPIO4 | HC-SR04P/RCWL-1601 powered at 3.3 V, so ECHO is ≤3.3 V | **The classic 5 V HC-SR04 must not be used** (5 V ECHO, and it does not work at 3.3 V) | ⚠️ kit must contain the "P" or RCWL-1601 version |
| TCRT5000 AO → 10 k / 33 k → GPIO1/3 | module at 3.3 V; AO 0–3.3 V | ADC sees 0–2.53 V (2.05 V if the module's AO has a 10 k source). C18/C19 10 nF, τ = 77 µs | ✅ firmware calibrates the white/black thresholds 🔬 |
| PGOOD (open drain, 15 mA max) → GPIO20 | 10 k pull-up to 3V3 (0.33 mA) | When 3V3 is off, PGOOD only pulls toward an unpowered rail through 10 k, so there is no back-feed | ✅ |
| /CHG → red LED | 1.5 k from VBUS: (5 − 2.0)/1.5 k = 2 mA (CHG max 15 mA) | LED only lights when VBUS is present | ✅ |
| GPIO2 → 100 Ω → piezo | piezo is capacitive (~10–20 nF, no DC path) | The strap pull-up keeps GPIO2 high at reset. Peak current at the edges is limited to 33 mA by the 100 Ω (ESP max 40 mA) | ✅ |
| GPIO9 button | 10 k pull-up, button to GND, TP5 test pad | Button held at reset puts the chip into ROM download mode (see §3) | ✅ |
| USB D+/D− | native USB-Serial-JTAG; USBLC6 clamps to the 3V3 rail | When the robot is OFF, 3V3 = 0 and the USBLC6 diodes clamp D± near 0.6 V. The host sees no device, which is harmless | ✅ |

## 3. Strapping pins and boot behaviour (ESP32-C3)

| Pin | Board state at reset | Required | Result |
|---|---|---|---|
| GPIO9 | 10 k pull-up, button to GND | 1 = SPI flash boot, 0 = download | ✅ normal boot. Holding USER/BOOT while switching on gives download mode (useful for recovering a bricked board). The firmware factory-test entry (hold 2 s within 5 s *after* boot) does not conflict. |
| GPIO8 | 10 k pull-up, drives only the high-Z LV1T34 input | must be 1 for download mode; also sets ROM log printing | ✅ |
| GPIO2 | 10 k pull-up, piezo (capacitive) | Espressif recommends 1 | ✅ |
| EN | 10 k / 1 µF RC (τ 10 ms) | EN must rise after 3V3 is stable | ✅ |

**Motor behaviour during boot.** The ESP32-C3 may enable weak internal pull-ups (~45 k) on some GPIOs during reset; the exact list was not re-verified 🔬. With R19–R22 (4.7 k pull-downs) each AIN/BIN input is held at ≤ 3.3 V × 4.7 k ∥ 150 k / (4.7 k ∥ 150 k + 45 k) = 0.31 V, which is below VIL = 0.7 V. **Both bridges therefore coast** (xIN1 = xIN2 = 0) from power-up until the firmware drives the pins. The penalty is 0.7 mA per pin while driven high. GPIO10 has no reset pull, but gets the same resistor for symmetry.

## 4. LDO dropout at low battery

The ME6211 dropout is about 0.1 V at 100 mA (ESTIMATE from the datasheet). The path to VSYS adds roughly 0.1 V at 0.5 A.

| Cell | VSYS (driving) | 3V3 |
|---|---|---|
| 3.70 V | 3.59 V | 3.30 V ✅ |
| 3.45 V (motor lock) | 3.34 V | ≈3.24 V ✅ |
| 3.30 V (firmware deep sleep) | ≈3.28 V | ≈3.18 V ✅ (ESP32-C3 min 3.0 V) |
| 3.0 V (cell PCM region) | 3.0 V | ≈2.9 V. Brown-out reset possible, but the robot should already be asleep |

## 5. ADC ranges (ESP32-C3, 12 dB attenuation, linear ≈0–2.5 V)

| Signal | Range at the pin | Result |
|---|---|---|
| VBAT_SENSE (GPIO0) = VSYS/2 | battery: 1.50–2.10 V. **USB present: 2.3–2.8 V** (VSYS = VOUT) | ✅ on battery. ⚠️ On USB the reading is VOUT, not VBAT, and may saturate. Firmware must not use it as the cell voltage while GPIO20 = 0. It should show "charging" and hold the last on-battery estimate. |
| LINE_L/R (GPIO1/3) | 0–2.53 V | ✅ (was 0–3.3 V; divider added at the integrator's request) |
| Divider source impedance | VBAT: 50 k + 100 nF. Line: 7.7 k + 10 nF | ✅ the sampling capacitor is charged from the external capacitor |

## 6. Power-path corner cases

| Situation | Behaviour |
|---|---|
| Switch OFF, USB plugged | Charger runs. VSYS = 0, so ESP, motors and LEDs are off (only the red LED shows). ✅ |
| Switch ON, USB plugged | Robot runs from USB (IIN ≤ 1.07 A) with battery supplement for peaks. Firmware sees GPIO20 = 0 and locks the motors (SPEC §1). ✅ |
| No battery, USB plugged, switch ON | Robot runs from USB, which is what the factory flash/test uses. TS floats, so it reports a "cold" fault and does not charge. The CHG LED may stay off or blink. ✅ |
| Battery reversed | Q1 stays off. With USB present, the BQ BAT short-circuit mode sources only 7.5 mA (analysis). 🔬 test with a current-limited supply first |
| 2-pin battery cable (no NTC) | Robot runs on battery but never charges (fail-safe). ✅ intentional |
| Expansion VSYS shorted | BQ24075 OUT short-circuit hiccup (VOUT < VBAT − 250 mV → off for 60 ms → retry). Applies to battery-only operation too. ✅ |
| Hot-plugging motors while driving | DRV8833 OCP plus inductive kick into the 44 µF on VSYS ✅ |

## 7. Open issues found by the audit

1. WS2812B-2020 runs below its specified VDD when the cell is < 3.8 V (SPEC topology). Measure colour and brightness at 3.4 V. Alternative: a 3.3 V-rated addressable LED.
2. TT motor current is unmeasured. Confirm that the 1.0 A current regulation does not limit normal starts (stall estimate ~1 A at 4.2 V).
3. No VBUS TVS. ESD/surge pre-compliance must decide whether one is needed (e.g. SMF6.5A; with OVP at 6.6 V the clamp must sit above 6.8 V).
4. The ultrasonic signals have no series protection. Optionally add 100 Ω–1 k series resistors in rev B.
5. ESP32-C3 GPIO reset pulls and BLE currents were not re-verified against the Espressif datasheet (site blocked).
