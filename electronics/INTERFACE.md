# M-Bot main board rev B2: mechanical and electrical interface

This is the as-built reference for the mechanical, firmware and assembly teams. It replaces the provisional
positions in SPEC §2 where they differ (deviations are listed in §4).
Coordinates are generated from `kicad/mbot.kicad_pcb` by `kicad/interface_table.py`.

**Coordinate system (SPEC §2):** origin at the rear-left board corner, X to the right, Y forward, mm, top view.
KiCad stores the board with its origin at (100, 150) and Y pointing down: SPEC (x, y) = KiCad (x − 100, 150 − y).
The KiCad grid/aux origin is set to the SPEC origin, so Gerber, drill and CPL files use SPEC coordinates directly.

## Rev B2 change (2026-12-26): servo-arm add-on on J8
- **R28 (0 Ω, 0402, JLC basic C17168) is now FITTED**, so **J8 pin 3 = GPIO20**, shared with the red status LED (470 Ω to GND). Board layout and routing are unchanged.
- J8 pin 4 (VSYS, switched VBAT 3.6–6.6 V) powers the servo through the adapter cable below (inline 3 A diode). Default servo: MG90S. Firmware rules are in AUDIT §8.

## Rev B change list (2026-12-23, decision E8: cost reduction, 4xAA)
Board outline, holes, antenna-at-rear placement (rev A1), all JST centres, the piezo, the light-pipe position and the GPIO map are unchanged, except for the items below.
1. **Battery: 4×AA (NiMH or alkaline) in an off-board holder on J2 = JST-XH 2-pin** at the same centre (15.0, 47.15). The pins move: **pin 1 BAT+ at (13.75, 47.15), pin 2 GND at (16.25, 47.15)**. VBAT range is 3.6–6.6 V. There is no NTC and no 3rd pin.
2. **No on-board charging.** BQ24075, NTC, charger passives, the red charge LED (old D2 at (43, 2.5)) and PGOOD are removed. USB-C is now **for programming/power only**. USB can never feed the battery: D4/D5 Schottky diode-OR.
3. Logic supply: VSYS (switched VBAT) → D4 B5819W and VBUS → D5 B5819W both feed VIN_LDO → **HT7833** (SOT-89, 8 V max, 500 mA) → 3V3. The ME6211 (6 V max) is gone.
4. Motors: DRV8833 VM = VSYS = switched VBAT (up to 6.6 V). Current limit unchanged at 1.0 A per bridge.
5. **VBAT_SENSE (GPIO0) = 100 k / 39 k from VSYS: Vbat = Vadc × 139/39** (was ×2). It reads 0 V when SW1 is OFF.
6. **Status LEDs replace the WS2812B + level shifter**, both under the light pipe at (35, 40): **RED D2 (34.0, 40.0) on GPIO20, active HIGH** (470 Ω, ≈2.8 mA); **GREEN D3 (36.0, 40.0) on GPIO8, active LOW** (anode to 3V3 via 100 Ω, cathode to GPIO8, 10 k pull-up keeps the strap HIGH at boot). GPIO20 is no longer PGOOD.
7. USB-present detection: none in hardware (firmware uses the USB-Serial-JTAG host-connected state).
8. USBLC6 ESD array removed (no JLC basic equivalent exists); risk noted in AUDIT.md.
9. **SW2 is now an SMD tactile switch XKB TS-1187A (5.1 × 5.1 mm, actuator height 1.5 mm)**, JLC-placed, same centre (57.6, 46.1). **The printed plunger must be about 3.5 mm longer** than for the old 5 mm THT switch.
10. **J8 pin 4 (VSYS) now carries switched VBAT, 3.6–6.6 V** (was 3.0–5.2 V). Add-ons must tolerate 6.6 V.
11. **Rev B1 (2026-12-24): SW1 = SHOU HAN SK12D07VG3** (LCSC C431547, right-angle SPDT, 50 V / 300 mA, hand-soldered), replacing the C&K OS102011MA1QN1. Same pin positions (12, 2.2) (14, 2.2) (16, 2.2); new footprint `mbot:SW_Slide_SPDT_Angled_SHOUHAN_SK12D07VG3` with frame-leg slots at X 9.85 and 18.15. **Body face flush with the rear edge (Y = 0); actuator 2 mm wide, protrudes 3.0 mm behind the rear edge (Y 0 to −3.0)**, centre 3.55 mm above the board, slide positions X 13 / X 15 (travel 2 mm).

## Rev A1 change note (2026-12-21)
The ESP32-C3-MINI-1 antenna now sits at the **rear edge** (decision E7), because the 18650 and the right motor sat about 4.5 mm in front of the rev A front-edge antenna.
- U1: from (48.5, 41.7) to (53.0, 8.3), rotated 180°. Keep-out: X 45.4–60.6, Y 0–5.4.
- D2 charge LED: from (44, 4) to (43.0, 2.5).
- SW2 BOOT button: from (56, 10) to (57.6, 46.1).
- Charger U2 and its R/C: from the rear-right to the front-right area (X 44.5–54.3, Y 34.4–43.0).
- D1 (26, 4), TP5 (62.3, 18.5) and every connector, hole, the RGB LED and the piezo are unchanged.
- The front-right board area (X 42–55, Y 33–50) no longer needs an RF keep-out. It now holds the charger and SW2.

## 1. Board

| Item | Value |
|---|---|
| Outline | 70.0 × 50.0 mm rectangle, 1.6 mm FR-4, 2 layers, 1 oz, HASL lead-free |
| Mounting holes | 4 × Ø3.2 mm NPTH at (4,4) (66,4) (4,46) (66,46); 7 mm copper-free ring for M3 heads |
| Components | Top side only. Tallest parts: JST-XH vertical ≈ 9.8 mm, piezo BZ1 ≈ 9.5 mm, slide switch 4.7 mm (rev B1). SW2 is only 1.5 mm tall (rev B). |
| Antenna keep-out (rev A1) | ESP32-C3-MINI-1 antenna region X 46.4–59.6, Y 0.0–5.4 at the **rear edge**. Copper keep-out on both layers X 45.4–60.6, Y 0.0–5.4 (no tracks, vias or pour). **Mechanical: no metal, screws, battery or motor within 10 mm of this region (behind, above and below the rear-right of the board).** The plastic shell is fine. The nearest metal on the board is the M3 screw in H2 at (66, 4): its head edge is about 2.6 mm from the keep-out, so use a nylon screw there if possible. |
| Module | U1 ESP32-C3-MINI-1-N4, rotated 180°, centre (53.0, 8.3), body X 46.4–59.6, Y 0.0–16.6 (flush with the rear edge, antenna at the rear). Pads at Y 6.05–15.95. |

## 2. Connectors (all JST-XH 2.50 mm, vertical, top entry, through-hole, hand-soldered)

Pin positions are the centres of the holes. "Body" is the courtyard (body plus 0.5 mm). The wire enters from above (+Z).

| Ref | Function | Centre (X, Y) | Pin 1 (X, Y) | Pins (in order) | Body X / Y |
|---|---|---|---|---|---|
| J1 | USB-C receptacle (HRO TYPE-C-31-M-12, SMD + 4 shell tabs) | X 35.0, mating face at Y = 0 (flush, shell overhangs 0.5 mm) | n/a | USB 2.0 only, 5.1 k CC pull-downs | 29.7–40.3 / −0.5–8.9 |
| J2 | **Battery** 4×AA holder lead, XH-**2** (rev B) | (15.00, 47.15) | (13.75, 47.15) | 1 BAT+ (3.6–6.6 V) · 2 GND | 10.8–19.2 / 43.3–50.0 |
| J3 | Motor **left** | (2.75, 25.00), rotated 90° | (2.75, 23.75) | 1 ML_OUT1 · 2 ML_OUT2 | −0.1–6.7 / 20.8–29.2 |
| J4 | Motor **right** | (67.25, 25.00), rotated 270° | (67.25, 26.25) | 1 MR_OUT1 · 2 MR_OUT2 | 63.4–70.1 / 20.8–29.2 |
| J5 | Line sensor L (TCRT5000 module) | (10.00, 39.00) | (7.50, 39.00) | 1 3V3 · 2 GND · 3 AO | 4.6–15.5 / 35.1–41.9 |
| J6 | Line sensor R | (61.00, 39.00) | (58.50, 39.00) | 1 3V3 · 2 GND · 3 AO | 55.6–66.5 / 35.1–41.9 |
| J7 | Ultrasonic (HC-SR04P / RCWL-1601, **3.3 V type**) | (34.90, 47.15) | (31.15, 47.15) | 1 3V3 · 2 TRIG · 3 ECHO · 4 GND | 28.2–41.6 / 43.3–50.0 |
| J8 | Expansion | (22.50, 36.50) | (18.75, 36.50) | 1 3V3 · 2 GND · 3 EXP_IO = **GPIO20** (rev B2, via R28 0 Ω; servo signal) · 4 VSYS (**switched VBAT, up to 6.6 V**, ≤ 1.2 A for the servo) | 15.8–29.2 / 32.6–39.4 |

**J8 servo adapter cable (rev B2, optional add-on kit).** JST-XH 4-pin housing on J8, 150 mm 3-wire 24 AWG, standard 3-pin 2.54 mm servo connector (male header, mates the servo's female plug).

| J8 pin | Net | Wire | In-line part | Servo plug pin | Servo wire colour |
|---|---|---|---|---|---|
| 1 | 3V3 | (empty, no contact crimped) | – | – | – |
| 2 | GND | black | – | 1 (−) | brown |
| 3 | GPIO20 (EXP_IO) | yellow | **1 kΩ ¼ W in series**, heat-shrunk near the J8 end | 3 (signal) | orange |
| 4 | VSYS 3.6–6.6 V | red | **1N5401 (3 A silicon) in series, anode to J8, cathode to the servo**, heat-shrunk | 2 (+) | red |
| – | – | – | **1000 µF 10 V electrolytic across servo + / −** at the servo end (after the diode), heat-shrunk | 2 / 1 | – |

Servo voltage after the diode: ≤ 5.85 V with fresh alkalines (idle); about 4.3–4.8 V on NiMH while moving. **Plug and unplug the arm only with SW1 OFF** (the 1000 µF capacitor's inrush dips VSYS).

**Motor polarity:** with IN1 = high and IN2 = low, pin 1 of J3/J4 is positive. A motor that turns the wrong way is
fixed in firmware (per-motor invert flag) or by flipping its plug. No hardware change is needed.

**Battery cable (J2, rev B):** 2-wire lead from the 4×AA holder, red to pin 1, black to pin 2. A reversed lead (or
a reversed holder) is blocked by the reverse-polarity FET Q1: the robot simply stays off. NiMH cells are charged in an
external charger; **the board never charges anything**, so alkaline cells are safe in it.

## 3. Other user-facing parts

| Ref | Part | Position (X, Y) | Notes |
|---|---|---|---|
| SW1 | Power slide switch **SHOU HAN SK12D07VG3** (rev B1), right-angle, body 8.7 × 4.4 × 4.7 mm | pins (12, 2.2) (14, 2.2) (16, 2.2), frame legs (9.85, 2.2) (18.15, 2.2); body X 9.65–18.35, Y 0–4.4 | **Actuator 2 × 2 mm, protrudes 3.0 mm behind the rear edge (Y 0 to −3.0), centre Z ≈ 3.55 mm above the PCB top, X 13 or X 15 depending on position (travel 2 mm).** It fits the 12 × 7 mm shell slot at X 8–20 with ≥ 4 mm to spare on each side. ON = actuator towards X 13 (pin 1 / GND side, shorting contact under the knob): **check on the first article and mark ON/OFF on the shell.** |
| SW2 | USER/BOOT tactile **XKB TS-1187A, SMD 5.1 × 5.1 mm, H = 1.5 mm** (rev B) | (57.6, 46.1) | Active low on GPIO9. Hold it during reset or power-on to enter the ROM bootloader. Needs a printed plunger reaching down to Z = 1.5 mm. |
| D2 / D3 | Status LEDs 0805: RED (GPIO20, active high) / GREEN (GPIO8, active low) | (34.0, 40.0) / (36.0, 40.0) | One light pipe Ø3–4 mm centred at (35, 40) covers both (rev B) |
| BZ1 | Piezo PS1240P02BT, Ø12.2 mm | (20.0, 25.0) | Sound holes above it |
| D1 | Power LED, green 0805 | (26.0, 4.0) | Visible through a rear slot. On while SW1 is on. |

## 4. Deviations from SPEC (rev 4 of this file, board rev B)

| ID | SPEC says | As built | Why |
|---|---|---|---|
| **D-E1** | GPIO20 = EXPANSION (U0RXD) to the expansion header | **Rev B2: GPIO20 = red status LED (active high, 470 Ω to GND) AND J8 pin 3 (R28 0 Ω fitted)**: the servo-arm signal. In servo mode the firmware sends 50 Hz pulses and the red LED glows dimly (5–12 % duty), which is an "arm active" indicator. | Rev A/A1 used GPIO20 for the charger PGOOD; rev B freed it. The SPEC expansion function is restored in rev B2. GPIO20 is still U0RXD: an external UART driving it lights the LED (≈2.8 mA load). Flashing uses native USB. |
| D-E2 | Battery JST-XH 2-pin, rear edge X≈56 | **JST-XH 2-pin at the front edge, (15.0, 47.15)**, 4×AA pack (rev B) | The battery bay is in front of the PCB, between the motors. |
| D-E3 | Line L / line R connectors at the front edge, X≈10 / X≈60 | J5 at (10, 39), J6 at (61, 39), **11 mm behind the front edge** | Mounting holes H3/H4 (4,46)/(66,46) and their copper keep-outs, and J2 (front left) leave no room at Y≈47 (rev A: also the antenna keep-out). Cables run forward from there to the sensors under the nose. |
| D-E4 | Expansion header at X≈22, Y≈44 | J8 at (22.5, 36.5) | At Y≈44 it would overlap J2 (front left) and J7. |
| D-E5 | Slide switch actuator protrudes ≤ 2 mm | 3.0 mm (rev B1, SK12D07VG3; was ≈ 4 mm) | The SK12D07VG3 actuator is 3 mm long ("VG3"). The shell wall (≈ 2 mm) leaves about 1 mm to grip; set the board 1 mm in from the shell wall or use the 12 × 7 mm slot as a recess. |
| D-E6 | (SPEC §3 names AIN1/2 = motor L, BIN1/2 = motor R) | Unchanged GPIO mapping. Internally the DRV8833 is rotated: **bridge B drives motor L and bridge A drives motor R**. | Shorter motor traces. Not visible to firmware. |
| D-E7 | VBAT_SENSE: divider from VSYS (after switch), Vbat = 2×Vadc | **Rev B: 100 k / 39 k, Vbat = Vadc × 139/39** (3.6–6.6 V → 1.01–1.85 V). Still taken after SW1, so it reads 0 V when the switch is off (robot on USB only). | 4×AA pack reaches 6.6 V. |
| D-E8 | (none) | Line sensor inputs have 10 k series / 33 k to GND / 10 nF dividers (ADC sees 0.767 × AO, max 2.53 V) | Integrator request: keeps the ADC in its linear range at 12 dB attenuation. Firmware thresholds scale by 0.767. |

## 5. Pin map as built (ESP32-C3)

| GPIO | Net | Function |
|---|---|---|
| 0 | VBAT_SENSE | 100 k/39 k from VSYS + 100 nF (**Vbat = Vadc × 139/39**, rev B) |
| 1 | LINE_L | J5 AO through 10 k/33 k divider |
| 3 | LINE_R | J6 AO through 10 k/33 k divider |
| 4 | US_ECHO | J7 pin 3 |
| 21 | US_TRIG | J7 pin 2 (U0TXD; the boot log sends harmless pings) |
| 5 / 6 | ML_IN1 / ML_IN2 | Motor left (DRV8833 BIN1/BIN2), 4.7 k pull-downs |
| 7 / 10 | MR_IN1 / MR_IN2 | Motor right (DRV8833 AIN1/AIN2), 4.7 k pull-downs |
| 2 | PIEZO | 10 k pull-up (strap), 100 Ω series to BZ1 |
| 8 | LED_G_K | **GREEN LED, active LOW** (rev B): 3V3 → 100 Ω → LED → GPIO8; 10 k pull-up (strap stays HIGH at boot) |
| 9 | BOOT | SW2 to GND, 10 k pull-up, test pad TP5 |
| 20 | LED_RED / EXP_IO | **RED LED, active HIGH** (GPIO20 → 470 Ω → LED → GND) **and J8 pin 3 / servo signal** (R28 0 Ω fitted, rev B2) |
| 18 / 19 | USB D− / D+ | USB-C direct (rev B: no ESD array, see AUDIT §7) |
| EN | EN | 10 k / 1 µF RC reset |

## 6. Test pads (Ø1.5 mm bare copper on top, for pogo pins or probes)

| Pad | Net | X, Y |
|---|---|---|
| TP1 | VSYS | 8.0, 15.0 |
| TP2 | 3V3 | 8.0, 18.5 |
| TP3 | GND | 8.0, 11.5 |
| TP4 | VBAT (after Q1, before SW1) | 62.3, 15.0 |
| TP5 | BOOT (GPIO9) | 62.3, 18.5 |
| TP6 | VBUS | 62.3, 11.5 |
| TP7 | US_TRIG / U0TXD (boot log) | 59.0, 22.0 |

Factory test (firmware): hold SW2 for 2 s within 5 s of boot. A fixture can do the same by pulling TP5 to GND.
Flashing is done over USB-C (native USB-Serial-JTAG). No UART adapter is needed.
