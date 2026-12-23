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
| chassis | chassis.stl | PETG | plate underside down | none (ball-socket dome and cable slots are short bridges; rev B has no bay roof) | 3 / 4 | 10 % gyroid | 0.24 |
| engine_cover | engine_cover.stl | PLA+ | flat, top (grille) side up | none | 3 / 3 | 10 % gyroid | 0.28 |
| wheel_hub (x2) | wheel_hub.stl | PETG | OUTER (decorated) face down; D-bore opens upward | none (top tyre flange has 1.3 mm overhang) | 4 / 4 | 25 % gyroid | 0.20 |
| tyre (x2) | tyre.stl | TPU 95A | flat | none | 2 / 3 | 10 % gyroid | 0.20, slow, direct drive recommended |
| caster_cap | caster_cap.stl | PETG | flat, ground side down | none | 4 / 5 | 50 % | 0.20 |
| motor_clamp (x2) | motor_clamp.stl | PETG | flat | none | 4 / 5 | 50 % | 0.20 |
| button_plunger | button_plunger.stl | PLA+ | vertical, tip down | none (flange overhang 2 mm; use brim) | 3 / - | 100 % | 0.16 |
| top_shell | top_shell.stl | PLA+ (natural/white recommended: diffuses LED at the roof) | roof DOWN, open side up | none (USB/switch slots 12 mm, shaft holes 14 mm, roof opening 65 x 59 mm is a vertical-edged hole) | 3 / 3, wall 1.2 mm | 8 % gyroid | 0.28 |
| face | face.stl | PLA+ | roof DOWN, open back/bottom up | none (transducer holes 16.6 mm bridge on top arc) | 3 / 3 | 8 % gyroid | 0.28 |
| blade | blade.stl | PLA+ | standing on one X end face (pure vertical extrusion, 75 mm tall) | none | 3 / 3 | 15 % gyroid | 0.28 |

Slicer stability warnings (PrusaSlicer): "long bridging extrusions / floating bridge anchors" on chassis and top_shell (the bridges above); "low bed adhesion" on the blade (use the 4 mm brim). No support needed, but **bridge quality is untested on a real printer**.

Recommended colours: shell/face green or orange PLA+, wheels contrasting, blade yellow. PETG for load-bearing/structural parts; PLA+ for cosmetics (do not leave PLA in a hot car).

## Results (sliced)
| part | qty | material | solid cm3 | solid g (100%) | sliced g each | time each | total g | total h |
|---|---|---|---|---|---|---|---|---|
| chassis | 1 | PETG | 70.9 | 90.1 | 70.1 | 6h 32m 39s | 70.1 | 6.54 |
| engine_cover | 1 | PLA+ | 10.1 | 12.5 | 10.8 | 1h 1m 27s | 10.8 | 1.02 |
| wheel_hub | 2 | PETG | 23.0 | 29.2 | 24.1 | 2h 4m 34s | 48.3 | 4.15 |
| tyre | 2 | TPU 95A | 9.5 | 11.5 | 10.0 | 1h 27m 27s | 20.1 | 2.92 |
| caster_cap | 1 | PETG | 1.5 | 1.9 | 2.1 | 14m 19s | 2.1 | 0.24 |
| motor_clamp | 2 | PETG | 1.1 | 1.4 | 1.4 | 8m 17s | 2.8 | 0.28 |
| button_plunger | 1 | PLA+ | 1.1 | 1.4 | 1.5 | 23m 29s | 1.5 | 0.39 |
| top_shell | 1 | PLA+ | 41.7 | 51.7 | 51.8 | 5h 8m 2s | 51.8 | 5.13 |
| face | 1 | PLA+ | 13.7 | 16.9 | 16.4 | 1h 27m 1s | 16.4 | 1.45 |
| blade | 1 | PLA+ | 4.7 | 5.9 | 6.1 | 42m 24s | 6.1 | 0.71 |

TOTAL 230.0 g, 22.8 h {'PETG': 123.4, 'PLA+': 86.6, 'TPU 95A': 20.1}

Per robot (rev B): about **230 g filament** (PETG 123 g, PLA+ 87 g, TPU 20 g) and **about 22.8 h** print time (rev A1: 257 g, 28.2 h; saving 27 g and 5.4 h). At an assumed EUR 20/kg (ESTIMATE, not sourced) filament is about EUR 4.6 per robot. Batch of 5 = about 1.15 kg and ~114 printer-hours.

## Cost/time reduction ideas (not applied)
- Rev B savings: 18650 bay + lid removed, shell walls 2.0 -> 1.2 mm (3 perimeters), 0.28 mm layers on shell/face/blade/cover, 0.24 mm on chassis, lower infill. Shell + chassis are still 53 % of grams. Further: 0.6 mm nozzle (about -30 % time), shorter hood.
- Split-print the shell into hood and cab if the printer bed is smaller than 100 x 150 mm.

## Tolerances to calibrate (first print run)
- D-bore: `tol_press = 0.10` in `params.scad`; print one hub and test on a real TT shaft (a 0.1 mm change moves the fit from loose to hub-cracking tight).
- Tyre: `tyre_id_stretch = 0.6`, `tyre_w = 19.4` (groove 19.6).
- Ultrasonic holes: `us_tr_d + 0.6` clearance. AA box seat: 62 x 58 x 16 mm [VERIFY], roof opening 65 x 59 mm (`aa_*`, `open_*` in params.scad).
- Screw holes are sized for **M3 thread-forming (self-tapping) screws** in PETG/PLA: 2.6 mm pilot, 3.4 mm clearance. Do not over-tighten.
