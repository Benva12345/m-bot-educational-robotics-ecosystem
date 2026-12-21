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
