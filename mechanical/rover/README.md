# M-Bot Mars rover body (rev B)

Second body style on the same chassis, motors, PCB, sensors and 4xAA box as the tractor. Dimensions that are shared come from `../params.scad`, rover-only ones from `rover_params.scad`. Renders are in `renders/`, print files in `stl/`.

## Parts and weights
PrusaSlicer 2.7.2 estimates, no supports, 0.4 mm nozzle.

| part | qty | material | group | g each | time each | total g | total h |
|---|---|---|---|---|---|---|---|
| chassis | 1 | PETG (grey) | shared | 70.1 | 6h 32m 39s | 70.1 | 6.54 |
| motor_clamp | 2 | PETG (grey) | shared | 1.4 | 7m 13s | 2.7 | 0.24 |
| caster_cap | 1 | PETG (grey) | shared | 2.1 | 14m 2s | 2.1 | 0.23 |
| button_plunger | 1 | PLA (orange) | shared | 1.6 | 25m 56s | 1.6 | 0.43 |
| rover_body | 1 | PLA (white/light grey) | rover | 53.9 | 5h 16m 23s | 53.9 | 5.27 |
| rover_solar | 1 | PLA (blue) | rover | 14.4 | 1h 50m 38s | 14.4 | 1.84 |
| rover_face | 1 | PLA (orange) | rover | 18.0 | 1h 39m 20s | 18.0 | 1.66 |
| rover_bumper | 1 | PLA (orange) | rover | 3.4 | 21m 20s | 3.4 | 0.36 |
| rover_side_R | 1 | PLA (orange) | rover, optional | 3.1 | 21m 29s | 3.1 | 0.36 |
| rover_side_L | 1 | PLA (orange) | rover, optional | 3.1 | 21m 20s | 3.1 | 0.36 |
| rover_mast | 1 | PETG (natural) | rover | 6.7 | 1h 15m 27s | 6.7 | 1.26 |
| rover_head | 1 | PETG (natural) | rover | 8.1 | 54m 12s | 8.1 | 0.90 |
| rover_wheel_hub | 2 | PETG (grey) | rover | 23.7 | 1h 46m 9s | 47.4 | 3.54 |
| rover_tyre | 2 | TPU 95A (dark grey) | rover | 10.3 | 1h 30m 13s | 20.6 | 3.01 |

Full rover robot: **255.1 g, 26.0 h**

Shared STL files are in `../stl/`. Not used from the tractor: `top_shell`, `engine_cover`, `face`, `blade`, `wheel_hub`, `tyre`.

## Print settings
Orientation is already set in each STL. Full slicer flags are in `tools/slice_all.sh`.

| part | layer | walls / infill | notes |
|---|---|---|---|
| rover_body | 0.28 | 3 / 8 % | roof down |
| rover_face | 0.28 | 3 / 8 % | roof down |
| rover_solar | 0.2 | 3 / 10 % | cells up |
| rover_mast | 0.2 | 4 / 100 % | standing, natural PETG, use a 6 mm brim (slicer warns of low adhesion, 79.5 mm tall) |
| rover_head | 0.2 | 3 / 15 % | on its back; the front wall is a short bridge |
| rover_bumper, rover_side_L/R | 0.2 | 3 / 15 % | flat |
| rover_wheel_hub | 0.2 | 4 / 25 % | spoked face down |
| rover_tyre | 0.2 | 2 / 10 % | TPU 95A, 20 mm/s; if TPU is not possible, print it in PETG (less grip) |

## Assembly differences from the tractor
Follow `../ASSEMBLY.md` for the chassis, motors, PCB, sensors and wheels.

Hardware: 16x M3x12 (as the tractor) and 10x M3x8 (tractor 4, plus 1 mast, 1 head, 4 side panels).

1. Before the body goes on the chassis, push the mast up through the roof hole **from inside**, ear toward the front, and fix it with 1x M3x8.
2. Fit the head on the keyed spigot (eyes forward) and fix it from the back with 1x M3x8.
3. Put the button plunger in its tube and screw the body down as for the tractor.
4. Put the AA box in and close the solar panel with 2x M3x12. A tool is needed, as before. The screw heads stand about 1 mm proud of the panel.
5. Fit the face (instrument pod), then the bumper with 2x M3x12 on the same bosses as the blade.
6. Optional: screw on the side panels, 2x M3x8 each.

## Size
121.6 W x about 172 L x 108 H mm. Mast and head stand 45 mm above the roof. The panel wings reach X = +/-44, behind the wheels (4 mm gap). The main panel stays 3.3 mm inside the wheels.

## Checks
- All rover STLs export without OpenSCAD warnings and are watertight.
- `tools/interf.py`: no clashes with chassis, AA box, motors or wheels beyond contact faces (body against chassis 0.004 cm3, contact slivers). Intended overlaps with the simplified PCB envelope: mast light pipe over the RGB LED (0.40 cm3, like the tractor's tube) and the plunger on the tact switch.
- Re-run with `tools/export_all.sh`, `tools/interf.py`, `tools/slice_all.sh <dir>`, `python3 tools/summary.py <dir>`, `tools/render.sh`.

## Open issues
- Nothing has been test-printed. TT motor, AA box and sensor sizes are still unverified (see `../STATUS.md`).
- The mast is a lever: a hard knock can break it or the collar. Drop-test it; it is a cheap part to reprint.
- How brightly the eyes glow through natural PETG is untested. If weak, thin the lens skin (0.8 mm) or add white film.
- The child safety review must cover the mast (eye-poke, 12 mm diameter, blunt head) and the small M3 screws.
