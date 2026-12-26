# Electrical compatibility audit: M-Bot main board rev B2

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

## 8. Rev B2: servo arm on J8 (MG90S default, worst-case stall 1.2 A, calc §9)

**Signal (GPIO20, shared with the red LED).**
| Check | Analysis | Result |
|---|---|---|
| Logic high with the LED load | The LED draws (3.3 − 2.0 V)/470 Ω ≈ 2.8 mA (≤ 3.5 mA at Vf 1.6 V). The ESP32-C3 output stays at ≥ 3.1 V at that current (VOH ≥ 0.8 × VDD = 2.64 V guaranteed). Servo inputs switch at about 1.5–2.0 V (5 V-powered servo electronics, 3.3 V-compatible in practice). The 1 kΩ cable resistor drops < 0.1 V into a ≥ 20 kΩ servo input. | ✅ ≥ 0.6 V margin 🔬 measure with the chosen MG90S |
| Red LED in servo mode | The LED follows the pulses: 1–2.4 ms per 20 ms is a 5–12 % duty, so it glows dimly. It cannot stay dark while pulsing. | ⚠️ cosmetic; document it as "arm active" |
| Boot state of GPIO20 | From reset until the firmware runs (≈ 100–300 ms), GPIO20 is the U0RXD input. Floating, the LED/470 Ω holds it near 0 V and the servo sees no pulses, so it stays put. With the ROM's weak pull-up (~45 kΩ, if enabled 🔬), the LED clamps the pin at ≈ 1.6–1.7 V DC: a level without edges, not a valid 50 Hz pulse train. Analog servo ICs may see one over-long "pulse" at power-up and jerk briefly. That is the same magnitude as the usual power-on twitch an SG90/MG90S makes when V+ appears (V+ and 3V3 rise together with SW1). | ⚠️ acceptable. Firmware: first thing in app start, drive GPIO20 LOW; start 50 Hz only at the stored park angle. Mechanically, park the arm where a twitch cannot pinch fingers. |
| Servo unpowered, GPIO pulsing | With SW1 OFF on USB, VSYS = 0 but the ESP runs. Pulses into an unpowered servo would back-power it through its input clamp. The 1 kΩ cable resistor limits this to < 3 mA. | ✅ with the 1 kΩ. Firmware: no pulses when VBAT_SENSE ≈ 0 V |
| ESD / mis-plug at J8 pin 3 | XH-4 is keyed, so only the adapter's servo end can be reversed. Reversing it puts GND on signal and signal on GND, with V+ unchanged in the middle: harmless, and the 1 kΩ limits current. | ✅ |

**Power (J8 pin 4 = VSYS).**
| Check | Analysis | Result |
|---|---|---|
| Inline diode rating | A gripper holding an object sits near stall continuously. 1N5819 (1 A) would dissipate 0.65 V × 1.2 A = 0.78 W at 1.2 A, above its rating, so **a ≥ 2 A part is required**. | ✅ 1N5401 (3 A) |
| Silicon vs Schottky | To keep **≤ 6 V at the servo** with fresh alkalines (6.6 V open circuit, idle servo 10 mA): Schottky SS24 / 1N5819 drops only ≈ 0.22 V, giving 6.38 V ❌ (MG90S rated 4.8–6.0 V). Silicon 1N5401 drops ≈ 0.75 V, giving **5.85 V** ✅, with 1.14 W at a 1.2 A stall (DO-201AD in free air: OK). Cost: on NiMH nominal (4.8 V) the servo gets ≈ 3.3 V at stall and ≈ 4.3 V while moving, so grip force is reduced. A NiMH-only kit could use SS24 (3.8 V at stall). | ✅ 1N5401 recommended |
| Bulk capacitor | The servo's driver chops its motor current (≈ 1.2 A pulses of ~0.5 ms). ΔV = I·t/C is 1.3 V with 470 µF and 0.6 V with 1000 µF. The diode stops the capacitor feeding back into VSYS and stops servo noise reaching the board. | ✅ **1000 µF 10 V** (8 × 12 mm, C494548) |
| J8 copper | J8 pin 4 joins VSYS with 0.5 mm tracks (VSYS minimum 0.5 mm). At 1.2 A, 1 oz external copper rises ≈ +8 °C (IPC-2221). JST-XH contacts are rated 3 A and the 24 AWG wire is fine. **No reroute needed.** The shared VBAT/VSYS spine (0.5–0.69 mm) sees 3.35 A only in the forbidden "motors at limit + servo stall" case (transient, +40 °C). | ✅ |

**Brownout (VSYS → D4 → HT7833; ESP32-C3 needs ≥ 3.0 V; path resistance: pack Ri + 0.27 Ω for Q1/Q2 and copper).**
| Pack | Servo stall, motors stopped (1.35 A) | Driving 2 × 0.25 A + servo moving (0.9 A) | Both motors at 1 A limit + servo stall (3.35 A) |
|---|---|---|---|
| NiMH full (5.6 V) | 3V3 OK (VIN_LDO 4.75 V) | OK | OK (VIN_LDO 3.97 V) |
| NiMH nominal (4.8 V) | OK (3.95 V) | OK (4.13 V) | ❌ 3V3 ≈ 2.99 V |
| NiMH low (4.4 V) | OK (3.50 V) | OK (3.69 V) | ❌ |
| Alkaline fresh (6.4 V, Ri 0.8 Ω) | OK (4.64 V) | OK (5.12 V) | ❌ |
| Alkaline part-used (5.0 V, Ri 1.8 Ω) | ❌ VSYS 2.2 V | ❌ VSYS 3.1 V | ❌ |

**Firmware rules for the arm (to implement):**
1. **No arm movement while the motors run above 30 % PWM or are ramping.** Pick-and-place is sequenced: stop, move the arm, then drive.
2. **Slew-rate limit the servo to ≤ 120 °/s** (pulse width changes ≤ 13 µs per 20 ms frame), which keeps the start current near the 0.25 A "moving" level instead of 1.2 A.
3. **Gripper stall management:** after closing, back off 3–5° once motion stops (soft TPU fingers help). Stop pulsing (servo detach) after 3 s of hold unless the object must be carried. Never command beyond the mechanical end stops.
4. **Battery gating:** measure VBAT during each arm move. If it drops below 4.3 V (loaded), stop the move and detach. Arm disabled below 4.4 V at rest. A sag of more than 0.6 V at the start of a move indicates a high-resistance (part-used alkaline) pack: allow arm moves only with the motors stopped and warn "use fresh or NiMH batteries".
5. **Boot:** drive GPIO20 LOW first thing at start-up, then start 50 Hz at the stored park angle. No pulses while VBAT_SENSE ≈ 0 V (SW1 OFF).
6. **User rule:** plug and unplug the arm only with SW1 OFF.
