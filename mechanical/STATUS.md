# mechanical/ STATUS

## Done
- Parametric OpenSCAD for 10 part types (`params.scad` + one file per part), `assembly.scad` (assembled / exploded / cut-away).
- STL export of all 10 parts in print orientation (`stl/`), renders in `renders/` (assembled front+rear, top, side, exploded, internals).
- Sliced with PrusaSlicer 2.7.2 for real grams/time (PRINTING.md). ASSEMBLY.md with parts list, order, fixing map.
- Tools: `tools/export_all.sh`, `tools/slice_all.sh`, `tools/render.sh`, `tools/summary.py`, `tools/interf.scad` (pairwise interference), `tools/check.py` (manifold).

## Overall dimensions (from model)
- **121.6 W x 179 L x 65 H mm** (wheels dia 65 at X = +/-(38.8 to 60.8); blade tip Y = 179; plunger top z = 59.5, shell roof z = 56). Body 89 wide at the cab, 76 at the hood. Ground clearance: lid 4 mm, plate 7 mm, IR sensor tips about 4.5 mm, blade 8 mm.
- Estimated mass about 405 g (printed 257 g + motors, cell, PCB, hardware; estimate), CoG about Y 88 (axle Y 109.5, caster Y 14, about 23 % of weight on the caster).

## Verified (by tool)
- All 10 STL exports: no CGAL error/warning, watertight and winding-consistent (trimesh).
- Pairwise interference (CGAL intersection) chassis/shell/face/blade/lid/cap/clamps/wheels/tyres vs each other and vs ghost motor, shaft, PCB envelope, battery cylinder, ultrasonic board: no volume overlap (only coplanar contact). Hub-shaft overlap is the intended press fit.
- Slicer: all parts slice without supports. Warnings: long bridges (chassis, shell), low adhesion (blade).
- Renders inspected visually (front, internals, exploded).

## Not verified / open issues
1. **TT motor and HC-SR04/TCRT5000/18650-holder dimensions are unverified** (no datasheet drawing found via search). Critical: whether "37 mm" is gearbox length (assumed) or body height; shaft protrusion and position. Measure the real parts, edit `params.scad` `[VERIFY]` lines, re-export.
2. Inner shaft stub of the TT gearbox (if present) passes the bay roof with only about 1.3 mm margin; check on the real motor.
3. No physical print yet: D-bore press fit (friction only, no retainer), tyre fit, bridging quality, ultrasonic board friction retention (add dab of hot glue/Kapton if loose), snap-fits are deliberately not used.
4. **Interface request to electronics/integrator:** battery JST is on the PCB rear edge (X about 56) but the cell sits in the front bay: the cable runs under the PCB (6 mm channel) and up the 2.5 mm gap behind the PCB. A battery connector on the front or side edge would be better. USB-C receptacle is recessed 4.5 mm behind the outer rear face (2 mm wall + 2.5 mm gap): confirm a normal USB-C plug (moulding) can seat; widen `top_shell` slot or reduce `pcb_y0` if not.
5. Overall size/weight is larger than a minimal robot (179 mm long, about 405 g). Driven by TT motors, a 78 mm cell holder and 65 mm wheels; shortening needs a different cell mounting.
6. Print time about 28 h/robot (shell and chassis 8 h each); at batch 5 plan multiple printers or larger layers.
7. Light pipe is an open tube (no separate light-guide part); LED brightness at the roof untested. Piezo sound holes (7 x 2.4 mm in the roof) untested acoustically.
8. Wheel `wheel_in_x = 38.8` leaves only about 5.5 mm shaft engagement if shaft protrusion is 8.5 mm; if the real shaft is shorter, move the motors outward or narrow the shell.
9. Plunger guide, cab windows (0.9 mm recess, cosmetic) and exhaust/other decorations are simple; styling can be improved.
10. No strength/drop testing; no claim of EN 71 / toy-safety compliance. The design is made with child-safety rules in mind and requires testing.

## Child-safety design notes
- Battery compartment: closed by a 4-screw lid under the chassis; needs a screwdriver. Cell is in a holder, wires short-circuit-protected by the PCB/cell PCM (electronics team).
- Edges: shell and face have rounded vertical corners (r 4-6) and filleted roof edges (r 4-8); chassis plate corners r 3-6; lid corners r 4. Blade edge is 3 mm thick with rounded profile; the cutting edge is not sharp (3 mm), but print with 3 perimeters and sand/deburr.
- Small parts: assembled robot has no part that detaches without a tool, except the two tyres (stretched over the hub; not tool-free to remove but removable by force: tyre is larger than the small-parts cylinder), the button plunger (captured by the shell). Screws, ball, plunger and clamps are small parts before assembly: not for children under 3, adult-assisted assembly (ages 8-14).
- Pinch points: wheel-to-body gap 0.8 mm (too small for a finger) and wheel-to-shell outer gap; wheel/ground nip is inherent; there is no gear exposure (TT gearbox is inside the cradle and wheel hub covers the shaft). Motors are limited by firmware; blade has no moving parts.
- Electronics are enclosed by the shell; only USB-C, slide switch, LED holes (3.2 mm), light-pipe (5 mm) and 2.4 mm sound holes are open. Roof button plunger is 6 mm dia.
- Magnets: none. Sharp internal screw tips: M3x12 are fully buried in blocks/bosses (hole depth >= 12).

## Rev A1 update (integrator, 2026-12-21)
- Follows PCB rev A1 (antenna at rear-right): `btn_xy` → (57.6, 46.1), `led_chg` → (43, 2.5); caster cap screws now at (-10, 14) and (0, 25), so none is near the antenna; caster ball is POM/glass, not steel.
- Button guide tube now starts at z 30 (flange chamber z 29.5–37), clearing the J6 line-sensor plug (top ≈ z 28) by 2 mm; plunger unchanged.
- Re-verified: all 10 STLs export clean and watertight. Interference volumes against the PCB are unchanged apart from the intended light-pipe and button tubes. Chassis, top_shell and caster_cap re-sliced with the same figures (±0.2 g) and the same known bridge warnings. Renders regenerated.

## Rev B (mechanical cost reduction: 4xAA, 2026-12-23)
- **Battery**: 18650 bay, bay tunnel and bottom lid removed. A bought **4xAA box** (flat 2x2, cover + screw, no switch, about 62 x 58 x 16 [VERIFY], parametric `aa_w/aa_l/aa_h`) sits **on top of the motors under the hood**: seat z 46 on the two motor-clamp bars, the raised inner cradle rails and the front lips; Y 65..123. The hood roof has a 65 x 59 mm opening closed by a new printed **engine cover** (`engine_cover.scad`, 2 x M3x12 from the top into roof bosses) = battery door (tool needed; tractor-style). The empty 22.5 mm channel between the motors is now the cable channel (box lead, front sensors, line sensors).
- **Antenna**: nearest AA cell/box metal to the PCB antenna zone (PCB X 45.4-60.6, Y 0-5.4 = global X 10.4-25.6, Y 4.5-9.9) is >= 55 mm away (box starts at Y 65), plus 30 mm higher. Screws near the antenna: none (rev A1 caster screws unchanged).
- **CoG** (sliced masses, 110 g box + cells, 30 g per motor: estimates): total about 440 g, CoG Y 88.3, Z 35.7, **caster carries about 22 %** (box centre Y 94; moving the box 15 mm forward would give 18 %).
- **Roof** is now one flat plane at z 63 (cab and hood the same height) so the shell still prints roof-down without supports; engine cover adds 2 mm: overall height 65.8 mm (grille ribs), width 121.6, length 179 (unchanged). Plunger lengthened to 41.9 mm, light-pipe tube now 44 mm long (LED brightness at the roof untested, was 36 mm).
- **Cost**: filament 257 -> **230 g**, print time 28.2 -> **22.8 h** per robot (see PRINTING.md): no bay/lid, shell wall 2.0 -> 1.2 mm, 0.28 mm layers on shell/face/blade/cover, 0.24 mm chassis, lower infill. Hardware: 16 x M3x12 + 4 x M3x8 (-2 screws).
- **Checks re-run**: 10 STL exports without CGAL warnings, all watertight; pairwise interference (chassis, shell, face, blade, cover, clamps, wheels/tyres, motors, PCB envelope, AA box, ultrasonic board): no volume overlap (only the intended light-pipe/button tubes vs the PCB envelope); slicing OK without supports (warnings: long bridges on chassis, low adhesion on blade); renders regenerated.
- **New open issues**: (1) AA box real size/lead position [VERIFY]: roof opening and seat are parametric, rails assume the lead can exit the rear end; (2) shell wall 1.2 mm is thin for rough use (PLA+): check drop test, raise `shell_wall` to 1.6 if it cracks; (3) tall flat roof (65 mm) is boxy, see style ideas below; (4) 100 g of cells at z 54 raises the CoG (Z 36 vs wheel axle 32.5): tested only by calculation; (5) AA cell metal/box not tested for antenna detuning; (6) engine cover is retained by 2 screws only, lid grille is cosmetic.

## Rev B: style ideas (not modelled)
Because the AA box forces a tall hood, other silhouettes were considered: (1) raised cab at the rear and a lower sloped hood, with the AA box moved into a "trailer"/wagon behind (needs a hitch part and longer wheelbase); (2) a dump-truck style bed that holds the box and tips open as the battery door; (3) a wheel loader with the box under a rear engine hatch and a front bucket instead of the blade; (4) a forklift/tractor with a tall exhaust stack and a cab frame (open sides) on the flat roof; (5) a roller/compactor with the cover as a large rolling-drum fender. Not drawn.

## Mars rover body variant (2026-12-26)
- In `rover/` (parts, STL, renders, tools, README). Same chassis, PCB, sensors and AA box; tractor parts unchanged.
- Full rover robot: 255.1 g, 26.0 h sliced, no supports. 121.6 W x ~172 L x 108 H mm.
- Fixed a rev B bug: `assembly.scad` placed the button plunger 4 mm too high (z 23.1, now PCB top + 1.5 = 19.1). Only the assembly view was affected; tractor renders were not regenerated.
- Open: no test print; mast knock strength, eye glow and child-safety review untested.

## Grab-and-lift arm add-on, rev 2 (`arm/`, one MG90S)
- Servo on top of the face, side arms outside the sonar cones, two fingers with TPU pads, two loom bands, fixed cam. 26.8 g, 3 h 36 min.
- Arm down and arm up: nothing in the sonar cones. Mid-lift (pos 10 to 60) blocks them. Grips 20 to 45 mm at about 0.3 N per pad (model).
- Tipping margin with 40 g: 1.32x static (estimated masses). Lift the load gently and ramp the motors.
- Servo travel 75 deg: 1100 us (pos 0) to 1890 us (pos 100). Firmware defaults (1290/1710) still need updating.
- Open: no test print; band force, servo torque, pinch safety unverified.
