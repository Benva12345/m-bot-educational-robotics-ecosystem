# Electrical compatibility audit: M-Bot main board rev B1

> Rev B (decision E8): 4×AA supply, no charger, diode-OR into an HT7833 LDO, plain LEDs instead of the WS2812B, no USBLC6, SMD tactile switch. The rev A/A1 audit (BQ24075, WS2812B) is in git history. The netlist check passes (226 pins, 45 nets).

Status legend: ✅ OK by datasheet and analysis · ⚠️ OK with a condition or note · 🔬 must be verified on the bench.
TI values (DRV8833) were checked on ti.com earlier. Rev B1: the HT7833 (Holtek HT78xx and UMW HT78xx-A datasheets) and SK12D07VG3 (SHOU HAN drawing, via LCSC) were checked against their datasheets. B5819W, TS-1187A and ESP32-C3 values are from the JLC listing or memory and are marked 🔬 where it matters.

## 1. Supply rails

| Rail | Range | Consumers (absolute max / operating) | Result |
|---|---|---|---|
| BAT_RAW / VBAT | 3.6–6.6 V (4×AA: fresh alkaline 6.4–6.6 V, charged NiMH 5.8 V) | AO3401A Q1/Q2 VDS −30 V, VGS ±12 V (gate swings to −6.6 V) | ✅ |
| VSYS = switched VBAT | 3.6–6.6 V | DRV8833 VM 2.7–10.8 V, C4/C5 22 µF **25 V**, C16 10 nF 50 V, D1 + 1 k (0.8–3.8 mA), divider, J8 pin 4 | ✅ |
| VBUS | 4.75–5.25 V (USB-C sink, 5.1 k CC) | D5 (40 V), C1 1 µF 25 V | ✅ |
| VIN_LDO | max(VSYS, VBUS) − Vf = 3.2–6.4 V | HT7833 Vin 8 V operating / 8.5 V abs max (Holtek DS, verified rev B1; UMW alternate 12 V), C8 10 µF 25 V | ✅ |
| +3V3 | 3.3 V ±2 % while VIN_LDO ≥ 3.3 V + dropout | ESP32-C3 3.0–3.6 V, HC-SR04P 3.0–5.5 V, TCRT5000 modules, pull-ups | ⚠️ see §4 for an empty pack |

**USB must never back-feed the battery:** D4 (anode VSYS, cathode VIN_LDO) is reverse-biased whenever VBUS − 0.3 V > VSYS − 0.3 V. Its reverse leakage (B5819W ≤ 1 mA max at 40 V/25 °C per the family datasheet, a few µA at 5 V typ 🔬) flows into VSYS. With SW1 OFF, the 139 k divider, the power LED and the DRV8833 VM load (1.7 mA typ when powered) absorb it, so VSYS stays far below VBAT and the Q2 body diode (VSYS → VBAT) never conducts. With SW1 ON, VSYS = VBAT and D4 leakage is only reverse current inside a closed loop of a few µA. ✅ Alkaline cells see no charge current.

## 2. Logic interfaces

| Interface | Driver → receiver | Levels | Result |
|---|---|---|---|
| GPIO5/6/7/10 → DRV8833 inputs | ESP 3.3 V CMOS → DRV VIH 2.0 V / VIL 0.7 V (VM-independent) | ✅ | ✅ |
| nSLEEP | 10 k to 3V3 (VIH 2.5 V) | nSLEEP rises with 3V3 | ✅ |
| GPIO20 → 470 Ω → red LED → GND | VOH 3.3 V, Vf ≈ 2.0 V → 2.8 mA | GPIO20 is U0RXD in the ROM; the LED only loads an external UART (≈ 2.8 mA) | ✅ |
| 3V3 → 100 Ω → green LED → GPIO8 | GPIO8 low → 2–7 mA (Vf 2.6–3.1 V); GPIO8 high → 0 V across the LED | sink well below the ESP 40 mA max | ✅ |
| GPIO21 (U0TXD) → ultrasonic TRIG | 3.3 V | boot log fires harmless pings | ✅ |
| Ultrasonic ECHO → GPIO4 | 3.3 V module only | **The classic 5 V HC-SR04 must not be used** | ⚠️ kit item |
| TCRT5000 AO → 10 k / 33 k → GPIO1/3 | 0–2.53 V | unchanged | ✅ |
| GPIO2 → 100 Ω → piezo | capacitive | unchanged | ✅ |
| GPIO9 button (TS-1187A, 50 mA / 12 V rated) | 10 k pull-up, 0.33 mA | ✅ |
| SW1 SK12D07VG3 (rev B1, 50 V / 300 mA, ≤ 30 mΩ, 5000 cycles) → Q2 gate | switches 66 µA (R9 100 k at 6.6 V) and the AO3401A gate charge (≈ 7 nC, µs-long pulse); no load current | ✅ |
| USB D+/D− | native USB-Serial-JTAG, direct | With the robot unpowered **and** no USB, nothing is applied. On USB, 3V3 is always present (D5 path), so D± never drive an unpowered chip. | ✅ |

## 3. Strapping pins and boot behaviour (ESP32-C3)

| Pin | Board state at reset | Required | Result |
|---|---|---|---|
| GPIO9 | 10 k pull-up, button to GND | 1 = SPI flash boot, 0 = download | ✅ |
| GPIO8 | 10 k pull-up to 3V3; green LED from 3V3 (anode) to GPIO8 (cathode) | must be 1 for download mode | ✅ The LED is reverse/zero-biased with GPIO8 high; the pull-up holds 3.3 V (LED reverse leakage < 1 µA vs 330 µA pull-up). |
| GPIO2 | 10 k pull-up, piezo (capacitive) | 1 | ✅ |
| EN | 10 k / 1 µF RC | | ✅ |

Motors coast during reset (R19–R22 4.7 k pull-downs), as in rev A.

## 4. LDO dropout at low battery (calc §3)

| VBAT (loaded) | VIN_LDO at 40 / 350 mA | 3V3 at BLE load | 3V3 during a Wi-Fi TX burst |
|---|---|---|---|
| 4.8 V (NiMH nominal) | 4.6 / 4.4 V | 3.30 ✅ | 3.30 ✅ |
| 4.07 V | 3.87 / 3.65 V | 3.30 ✅ | 3.30 ✅ (regulation limit at 350 mA) |
| 3.80 V | 3.60 / 3.38 V | 3.30 ✅ | ≈3.03 ⚠️ |
| 3.60 V (empty) | 3.40 / 3.18 V | 3.30 ✅ | ≈2.83 ❌ brown-out possible |

**Firmware requirement:** "battery low" at ≤ 4.0 V loaded (lock the motors, red LED); deep sleep at ≤ 3.6 V. Use BLE rather than Wi-Fi TX when the battery is low. 🔬 Measure the HT7833 dropout and the B5819W Vf on the first boards.

## 5. ADC ranges (ESP32-C3, 12 dB attenuation, linear ≈ 0–2.5 V)

| Signal | Range at the pin | Result |
|---|---|---|
| VBAT_SENSE (GPIO0) = VSYS × 39/139 | 3.6–6.6 V → 1.01–1.85 V; 0 V when SW1 is OFF | ✅ The divider sits after SW1, so the reading is valid only with the switch ON. ⚠️ **Firmware: USB host connected and VBAT_SENSE ≈ 0 V means "switch OFF / no pack, USB-only mode, motors unavailable", not "battery empty".** Do not go to deep sleep in that case. |
| LINE_L/R (GPIO1/3) | 0–2.53 V | ✅ |
| Divider source impedance | VBAT: 28 k + 100 nF (τ 2.8 ms) | ✅ |

## 6. Power-path corner cases

| Situation | Behaviour |
|---|---|
| Switch OFF, USB plugged | ESP runs from VBUS through D5 (flashing and the app's USB mode work). VSYS = 0, so the motors and D1 are off. The battery is untouched. ✅ |
| Switch ON, USB plugged | VIN_LDO comes from whichever is higher: fresh alkaline/NiMH (5.8–6.4 V − Vf) or VBUS. Motors run from the battery. No current flows between USB and the battery. ✅ |
| No battery, USB plugged, switch ON | Same as switch OFF. The factory flash/test works without cells. ✅ |
| Pack reversed | Q1 stays off. ✅ |
| Mixed fresh and empty cells | Pack voltage is low and the firmware reports battery low. Cell reversal in a 4-series pack is possible at deep discharge; the 3.6 V sleep threshold limits it. ⚠️ user instructions |
| Expansion VSYS shorted | **No current limit** except the pack's internal resistance (NiMH can deliver > 5 A). Q2 (AO3401A, 4 A continuous) and the 0.5 mm traces would heat up. ⚠️ J8 is not user-facing; a PTC in the battery lead is an option (DESIGN §7). |
| Hot-plugging motors | DRV8833 OCP plus 44 µF on VSYS ✅ |

## 7. Open issues found by the audit

1. **ESD on USB D+/D− (contract item 8).** The USBLC6-2SC6 was removed because JLC has no basic-library ESD/TVS array (searched 2026-12-23: the only basic TVS is SMBJ6.5CA, a 600 W VBUS-class diode, unsuitable for data lines). The ESP32-C3 has about ±2 kV HBM on its USB pins. **Risk:** a child touching the USB-C shell or plugging in a cable after a static build-up (IEC 61000-4-2 8 kV contact) can damage GPIO18/19 or the USB PHY, and then the board can no longer be flashed over USB (the UART on GPIO20/21 via TP7 is the fallback). Mitigations, in order of cost: the shell of J1 is GND, so most discharges go to ground; recess the USB-C port ≥ 2 mm in the plastic shell; for rev C, add a footprint for an extended-part ESD array (e.g. USBLC6-2SC6, +$0.61/board fee at batch 5) if field returns show USB failures.
2. **TT motor current** is still unmeasured. At 6.4–6.6 V the 1.0 A regulation will chop on hard starts; check for stutter or audible noise. 🔬
3. **Alkaline brown-out on motor start** with part-used cells (DESIGN §4). Firmware soft start is needed. 🔬
4. ~~HT7833 SOT-89 pinout~~ **Closed in rev B1:** the Holtek HT78xx datasheet (SOT-89: 1 GND, 2 VIN, 3 VOUT; VIN 8 V operating, 8.5 V abs max; C_IN ≥ 1 µF, C_OUT ≥ 2.2 µF) matches the netlist and footprint. UMW HT7833-A (C347195) has the same pinout. HXY HT7833 (C19626986) does not (2 = VOUT, 3 = VIN): never substitute it. ✅
5. No current limit or fuse on VSYS/J8 (see §6).
6. The ultrasonic signals have no series protection (unchanged).
7. ESP32-C3 values were not re-verified against the Espressif datasheet (site blocked).
