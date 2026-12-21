# M-Bot printing guide

All STL files in `stl/` are already **in print orientation** (z = 0 on the bed). Millimetres. Printer assumed: 0.4 mm nozzle, 1.75 mm filament, bed >= 220 x 220 mm (blade is 75 mm tall).
Sliced for real with **PrusaSlicer 2.7.2 CLI** (`tools/slice_all.sh`), generic profile, 0.4 nozzle, no supports, 4 mm brim. Numbers include skirt/brim. Real printer/profile will differ by about +/-15 %.

## Method
- Grams and time = PrusaSlicer output (`total filament used [g]`, `estimated printing time (normal mode)`), densities PLA+ 1.24, PETG 1.27, TPU 1.21 g/cm3.
- "solid" columns = STL volume (trimesh) x density, for reference (100 % fill, no slicer).
- Time is slicer estimate at default speeds (TPU limited to 20 mm/s, 3 mm3/s). Not measured on a machine.

## Per-part settings
| part | STL | material | orientation (bed side) | supports | perimeters / top-bottom | infill | layer |
|---|---|---|---|---|---|---|---|
| chassis | chassis.stl | PETG | plate underside down | none (bay roof bridges 22.5 mm; ball-socket dome and cable slots are short bridges) | 3 / 5 | 15 % gyroid | 0.20 |
| battery_lid | battery_lid.stl | PETG | flat, underside (screw-head side) down | none | 3 / 5 | 30 % gyroid | 0.20 |
| wheel_hub (x2) | wheel_hub.stl | PETG | OUTER (decorated) face down; D-bore opens upward | none (top tyre flange has 1.3 mm overhang) | 4 / 4 | 25 % gyroid | 0.20 |
| tyre (x2) | tyre.stl | TPU 95A | flat | none | 2 / 3 | 10 % gyroid | 0.20, slow, direct drive recommended |
| caster_cap | caster_cap.stl | PETG | flat, ground side down | none | 4 / 5 | 50 % | 0.20 |
| motor_clamp (x2) | motor_clamp.stl | PETG | flat | none | 4 / 5 | 50 % | 0.20 |
| button_plunger | button_plunger.stl | PLA+ | vertical, tip down | none (flange overhang 2 mm; use brim) | 3 / - | 100 % | 0.16 |
| top_shell | top_shell.stl | PLA+ (natural/white recommended: diffuses LED at the roof) | roof DOWN, open side up | none (USB/switch slots 12 mm, shaft holes 14 mm bridge) | 3 / 4 | 10 % gyroid | 0.20 |
| face | face.stl | PLA+ | roof DOWN, open back/bottom up | none (transducer holes 16.6 mm bridge on top arc) | 3 / 4 | 10 % gyroid | 0.20 |
| blade | blade.stl | PLA+ | standing on one X end face (pure vertical extrusion, 75 mm tall) | none | 3 / 4 | 20 % gyroid | 0.20 |

Slicer stability warnings (PrusaSlicer): "long bridging extrusions / floating bridge anchors" on chassis and top_shell (the bridges above); "low bed adhesion" on the blade (use the 4 mm brim). No support needed, but **bridge quality is untested on a real printer**.

Recommended colours: shell/face green or orange PLA+, wheels contrasting, blade yellow. PETG for load-bearing/structural parts; PLA+ for cosmetics (do not leave PLA in a hot car).

## Results (sliced)
| part | qty | material | solid cm3 | solid g (100%) | sliced g each | time each | total g | total h |
|---|---|---|---|---|---|---|---|---|
| chassis | 1 | PETG | 68.4 | 86.8 | 75.1 | 8h 17m 24s | 75.1 | 8.29 |
| battery_lid | 1 | PETG | 10.0 | 12.8 | 10.1 | 1h 7m 49s | 10.1 | 1.13 |
| wheel_hub | 2 | PETG | 23.0 | 29.2 | 24.1 | 2h 5m 10s | 48.3 | 4.17 |
| tyre | 2 | TPU 95A | 9.5 | 11.5 | 10.0 | 1h 27m 27s | 20.1 | 2.92 |
| caster_cap | 1 | PETG | 1.4 | 1.8 | 2.0 | 12m 59s | 2.0 | 0.22 |
| motor_clamp | 2 | PETG | 1.0 | 1.3 | 1.2 | 7m 24s | 2.5 | 0.25 |
| button_plunger | 1 | PLA+ | 1.0 | 1.2 | 1.3 | 20m 39s | 1.3 | 0.34 |
| top_shell | 1 | PLA+ | 61.7 | 76.5 | 73.4 | 7h 58m 4s | 73.4 | 7.97 |
| face | 1 | PLA+ | 15.5 | 19.2 | 18.5 | 1h 56m 37s | 18.5 | 1.94 |
| blade | 1 | PLA+ | 4.7 | 5.9 | 6.2 | 58m 29s | 6.2 | 0.97 |
TOTAL 257.4 g, 28.2 h {'PETG': 138.0, 'TPU 95A': 20.1, 'PLA+': 99.3}

Per robot: about **257 g filament** (PETG 138 g, PLA+ 99 g, TPU 20 g) and **about 28 h** print time. At an assumed EUR 20/kg (ESTIMATE, not sourced) filament is about EUR 5 per robot. Batch of 5 = about 1.3 kg and ~141 printer-hours: plan 2-3 printers.

## Cost/time reduction ideas (not applied)
- Shell and chassis dominate (59 % of grams, 58 % of time): 0.28 mm layers or 0.6 mm nozzle would halve time; walls are 2 mm so strength is perimeter-driven, infill is only 10-15 %.
- Split-print the shell into hood and cab if the printer bed is smaller than 100 x 150 mm.

## Tolerances to calibrate (first print run)
- D-bore: `tol_press = 0.10` in `params.scad`; print one hub and test on a real TT shaft (a 0.1 mm change moves the fit from loose to hub-cracking tight).
- Tyre: `tyre_id_stretch = 0.6`, `tyre_w = 19.4` (groove 19.6).
- Ultrasonic holes: `us_tr_d + 0.6` clearance. Battery bay: 22.5 x 78 x 19.5.
- Screw holes are sized for **M3 thread-forming (self-tapping) screws** in PETG/PLA: 2.6 mm pilot, 3.4 mm clearance. Do not over-tighten.
