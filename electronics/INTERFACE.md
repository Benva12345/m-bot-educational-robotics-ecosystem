# M-Bot main board rev A1: mechanical and electrical interface

This is the as-built reference for the mechanical, firmware and assembly teams. It replaces the provisional
positions in SPEC §2 where they differ (deviations are listed in §4).
Coordinates are generated from `kicad/mbot.kicad_pcb` by `kicad/interface_table.py`.

**Coordinate system (SPEC §2):** origin at the rear-left board corner, X to the right, Y forward, mm, top view.
KiCad stores the board with its origin at (100, 150) and Y pointing down: SPEC (x, y) = KiCad (x − 100, 150 − y).
The KiCad grid/aux origin is set to the SPEC origin, so Gerber, drill and CPL files use SPEC coordinates directly.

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
| Components | Top side only. Tallest parts: JST-XH vertical ≈ 9.8 mm, piezo BZ1 ≈ 9.5 mm, slide switch ≈ 6 mm |
| Antenna keep-out (rev A1) | ESP32-C3-MINI-1 antenna region X 46.4–59.6, Y 0.0–5.4 at the **rear edge**. Copper keep-out on both layers X 45.4–60.6, Y 0.0–5.4 (no tracks, vias or pour). **Mechanical: no metal, screws, battery or motor within 10 mm of this region (behind, above and below the rear-right of the board).** The plastic shell is fine. The nearest metal on the board is the M3 screw in H2 at (66, 4): its head edge is about 2.6 mm from the keep-out, so use a nylon screw there if possible. |
| Module | U1 ESP32-C3-MINI-1-N4, rotated 180°, centre (53.0, 8.3), body X 46.4–59.6, Y 0.0–16.6 (flush with the rear edge, antenna at the rear). Pads at Y 6.05–15.95. |

## 2. Connectors (all JST-XH 2.50 mm, vertical, top entry, through-hole, hand-soldered)

Pin positions are the centres of the holes. "Body" is the courtyard (body plus 0.5 mm). The wire enters from above (+Z).

| Ref | Function | Centre (X, Y) | Pin 1 (X, Y) | Pins (in order) | Body X / Y |
|---|---|---|---|---|---|
| J1 | USB-C receptacle (HRO TYPE-C-31-M-12, SMD + 4 shell tabs) | X 35.0, mating face at Y = 0 (flush, shell overhangs 0.5 mm) | n/a | USB 2.0 only, 5.1 k CC pull-downs | 29.7–40.3 / −0.5–8.9 |
| J2 | **Battery** 18650 holder lead, XH-**3** | (15.00, 47.15) | (12.50, 47.15) | 1 BAT+ · 2 GND · 3 NTC (10 k B3435/B3950 thermistor taped to the cell, other end to GND) | 9.6–20.5 / 43.3–50.0 |
| J3 | Motor **left** | (2.75, 25.00), rotated 90° | (2.75, 23.75) | 1 ML_OUT1 · 2 ML_OUT2 | −0.1–6.7 / 20.8–29.2 |
| J4 | Motor **right** | (67.25, 25.00), rotated 270° | (67.25, 26.25) | 1 MR_OUT1 · 2 MR_OUT2 | 63.4–70.1 / 20.8–29.2 |
| J5 | Line sensor L (TCRT5000 module) | (10.00, 39.00) | (7.50, 39.00) | 1 3V3 · 2 GND · 3 AO | 4.6–15.5 / 35.1–41.9 |
| J6 | Line sensor R | (61.00, 39.00) | (58.50, 39.00) | 1 3V3 · 2 GND · 3 AO | 55.6–66.5 / 35.1–41.9 |
| J7 | Ultrasonic (HC-SR04P / RCWL-1601, **3.3 V type**) | (34.90, 47.15) | (31.15, 47.15) | 1 3V3 · 2 TRIG · 3 ECHO · 4 GND | 28.2–41.6 / 43.3–50.0 |
| J8 | Expansion | (22.50, 36.50) | (18.75, 36.50) | 1 3V3 · 2 GND · 3 EXP_IO (**not connected by default**, see D-E1) · 4 VSYS | 15.8–29.2 / 32.6–39.4 |

**Motor polarity:** with IN1 = high and IN2 = low, pin 1 of J3/J4 is positive. A motor that turns the wrong way is
fixed in firmware (per-motor invert flag) or by flipping its plug. No hardware change is needed.

**Battery cable (J2):** the holder needs a 3-wire lead: red to pin 1, black to pin 2, and the NTC between pin 3 and
pin 2. **A 2-wire lead (no NTC) does not charge:** the open TS input reads "cold", so the charger refuses. That is the
intended fail-safe. The board still runs from the battery without an NTC. The reverse-polarity FET Q1 protects a
cell inserted backwards: the robot simply stays off.

## 3. Other user-facing parts

| Ref | Part | Position (X, Y) | Notes |
|---|---|---|---|
| SW1 | Power slide switch C&K OS102011MA1QN1, right-angle | pins (12, 2.2) (14, 2.2) (16, 2.2); actuator centre X 14 | **The actuator protrudes ≈ 4 mm behind the rear edge (Y ≈ −4).** Slot in the rear shell ≥ 8 × 4 mm at X 10–18. Charging works with SW1 off. |
| SW2 | USER/BOOT tactile 6×6 mm, H = 5 mm (THT) | **(57.6, 46.1)** (rev A1, front-right corner; actuator Ø3.5 mm at the centre, needs a shell hole or a printed plunger) | Active low on GPIO9. Hold it during reset or power-on to enter the ROM bootloader. |
| D3 | WS2812B-2020 RGB status LED | (35.0, 40.0) | Light pipe Ø3 mm above it |
| BZ1 | Piezo PS1240P02BT, Ø12.2 mm | (20.0, 25.0) | Sound holes above it |
| D1 | Power LED, green 0805 | (26.0, 4.0) | Visible through a rear slot. On while SW1 is on. |
| D2 | Charge LED, red 0603 | **(43.0, 2.5)** (rev A1) | Visible through a rear slot. On = charging, off = done or no USB, **2 Hz blink = fault** (safety timer or NTC out of range) |

## 4. Deviations from SPEC (rev 3 of this file, board rev A1)

| ID | SPEC says | As built | Why |
|---|---|---|---|
| **D-E1** | GPIO20 = EXPANSION (U0RXD) to the expansion header | **GPIO20 = PGOOD_N from the charger** (open drain, 10 k pull-up to 3V3, **low = USB power good**). J8 pin 3 (EXP_IO) is not connected. A 0 Ω link R28 (0402, DNP, at (27, 42)) can join EXP_IO to GPIO20 if a future add-on needs it, but then PGOOD_N and the add-on share the pin. | The integrator asked for it: firmware can detect USB/charging reliably (block driving while charging, show the charge state in the app). VBAT_SENSE alone cannot tell "USB present" from "full battery", see AUDIT §5. GPIO20 is still U0RXD for the ROM bootloader; PGOOD_N idles high without USB and that is harmless. |
| D-E2 | Battery JST-XH **2-pin**, rear edge X≈56 | **JST-XH 3-pin at the front edge, (15.0, 47.15)** | Integrator request: the 18650 bay is in front of the PCB, between the motors. The third pin carries the battery NTC that the charger requires for safe charging. |
| D-E3 | Line L / line R connectors at the front edge, X≈10 / X≈60 | J5 at (10, 39), J6 at (61, 39), **11 mm behind the front edge** | Mounting holes H3/H4 (4,46)/(66,46) and their copper keep-outs, and J2 (front left) leave no room at Y≈47 (rev A: also the antenna keep-out). Cables run forward from there to the sensors under the nose. |
| D-E4 | Expansion header at X≈22, Y≈44 | J8 at (22.5, 36.5) | At Y≈44 it would overlap J2 (front left) and J7. |
| D-E5 | Slide switch actuator protrudes ≤ 2 mm | ≈ 4 mm | The C&K OS102011MA1QN1 (JLC/LCSC stock part) has a 4 mm actuator. Option: mount it 2 mm in from the edge in rev B. |
| D-E6 | (SPEC §3 names AIN1/2 = motor L, BIN1/2 = motor R) | Unchanged GPIO mapping. Internally the DRV8833 is rotated: **bridge B drives motor L and bridge A drives motor R**. | Shorter motor traces. Not visible to firmware. |
| D-E7 | VBAT_SENSE: divider from VSYS (after switch), Vbat = 2×Vadc | As SPEC, but with USB present it reads the charger OUT rail (≈ 4.6–5.0 V from a 5 V USB source, i.e. near the top of the ADC range), **not the cell**. | BQ24075 power path. Firmware: when PGOOD_N = 0, ignore VBAT_SENSE or show "charging". |
| D-E8 | (none) | Line sensor inputs have 10 k series / 33 k to GND / 10 nF dividers (ADC sees 0.767 × AO, max 2.53 V) | Integrator request: keeps the ADC in its linear range at 12 dB attenuation. Firmware thresholds scale by 0.767. |

## 5. Pin map as built (ESP32-C3)

| GPIO | Net | Function |
|---|---|---|
| 0 | VBAT_SENSE | 100 k/100 k from VSYS + 100 nF (Vbat ≈ 2 × Vadc, battery only) |
| 1 | LINE_L | J5 AO through 10 k/33 k divider |
| 3 | LINE_R | J6 AO through 10 k/33 k divider |
| 4 | US_ECHO | J7 pin 3 |
| 21 | US_TRIG | J7 pin 2 (U0TXD; the boot log sends harmless pings) |
| 5 / 6 | ML_IN1 / ML_IN2 | Motor left (DRV8833 BIN1/BIN2), 4.7 k pull-downs |
| 7 / 10 | MR_IN1 / MR_IN2 | Motor right (DRV8833 AIN1/AIN2), 4.7 k pull-downs |
| 2 | PIEZO | 10 k pull-up (strap), 100 Ω series to BZ1 |
| 8 | RGB_DIN | 10 k pull-up (strap), SN74LV1T34 buffer to WS2812 (VDD = VSYS) |
| 9 | BOOT | SW2 to GND, 10 k pull-up, test pad TP5 |
| 20 | PGOOD_N | **Charger power-good, active low** (D-E1) |
| 18 / 19 | USB D− / D+ | USB-C via USBLC6-2SC6 ESD |
| EN | EN | 10 k / 1 µF RC reset |

## 6. Test pads (Ø1.5 mm bare copper on top, for pogo pins or probes)

| Pad | Net | X, Y |
|---|---|---|
| TP1 | VSYS | 8.0, 15.0 |
| TP2 | 3V3 | 8.0, 18.5 |
| TP3 | GND | 8.0, 11.5 |
| TP4 | VBAT (charger BAT pin) | 62.3, 15.0 |
| TP5 | BOOT (GPIO9) | 62.3, 18.5 |
| TP6 | VBUS | 62.3, 11.5 |
| TP7 | US_TRIG / U0TXD (boot log) | 59.0, 22.0 |

Factory test (firmware): hold SW2 for 2 s within 5 s of boot. A fixture can do the same by pulling TP5 to GND.
Flashing is done over USB-C (native USB-Serial-JTAG). No UART adapter is needed.
