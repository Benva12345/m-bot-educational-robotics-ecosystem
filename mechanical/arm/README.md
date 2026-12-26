# M-Bot grab-and-lift arm (add-on, one servo)

Fits the tractor and the rover on the same two face screws (X = +/-31, Z = 22). It replaces the tractor blade or the rover bumper.

## How it works
- **pos 0 (arm down):** two pins under the jaws sit on a fixed wedge on the module's tongue, which holds the claw open (51 mm between the pads).
- **Lifting:** the pins rise off the wedge and the spring closes the jaws. The servo never squeezes: the grip force comes from the spring only.
- **pos 100 (arm at 40 degrees):** the object is carried. Lowering back to pos 0 opens the claw and releases it.

| object width | jaws touch it at about | height off the floor at pos 100 (calculated) |
|---|---|---|
| 25 mm | pos 22 | 36 mm |
| 30 mm (Mars rock) | pos 18 | 37 mm |
| 40 mm (ping-pong ball) | pos 10 | 40 mm |
| 45 mm | pos 6 | 41 mm |

A round object narrower than 30 mm is marginal, because the pads meet it above its middle.

## Parts (`stl/`, no supports)
| part | qty | material | sliced g | time |
|---|---|---|---|---|
| arm_frame | 1 | PETG | 11.9 | 1h 20m |
| arm_yoke | 1 | PETG (brim) | 4.4 | 40m |
| arm_jaw_R, arm_jaw_L | 1 each | PETG | 3.0 each | 24m each |
| arm_spring | 1 (print spares) | TPU 95A, 100 % | 0.4 | 5m |
| **module total** | | | **22.7** | **about 2h 52m** |
| mars_rock (accessory) | 1 | PLA, 0 % infill | 3.0 | 14m |

## Bought parts
- 1x SG90 (or MG90S, sturdier) servo, with its single-arm horn and screws.
- 2x M3x12 (module to face), 5x M3x8 (1 idle pivot, 2 jaw pivots, 2 spring hooks).
- A servo lead to J8: a 4-pin JST XH plug spliced to the servo wires.

Check the servo sizes first. All of them are parameters in `arm_params.scad` (body 22.8 x 12.2 x 22.7, tabs 32.3 with 27.5 hole spacing, tab plane 15.9 from the bottom, spline tip 15.9 above the tab plane, shaft 6 mm from one end, horn 17 mm). The horn recess is the most sensitive one.

## Spring
Print `arm_spring` and slip its eyes over the two outer screws on the jaws (screw down until the head just holds the eye). Its stiffness is only an estimate (about 0.07 N/mm) and TPU creeps. Fallback: loop a small, soft rubber band (about 30 mm flat) around the two screw heads. If the grip is weak, double the band or print the spring with `sp_w` 1.5.

## Assembly
1. Open the cable slot in the face: cut out the thin 9 x 6 mm skin low on the left of the front wall (seen from behind the robot). It is visible from inside as a recess.
2. Screw the horn to the inner face of the right yoke plate (2 small horn screws).
3. Set the servo to the pos 0 pulse (see below). Push the horn onto the spline with the arm level and fit the horn screw through the 5.5 mm hole.
4. Lower servo and yoke into the frame together. The left plate goes outside the idle wall.
5. Fix the servo tabs with its 2 screws from the right side. The front one is reached through the small hole in the yoke plate (arm down).
6. Fit the idle M3x8 from the left.
7. Screw the jaws to the carrier with M3x8: free to swing, no wobble. Fit the 2 hook screws and the spring.
8. Pass the servo plug through the module back plate and the face slot, then run it along the middle of the chassis to J8.
9. Remove blade or bumper and screw the module to the face with 2x M3x12.

## Wiring and firmware
| servo wire | J8 pin |
|---|---|
| brown (GND) | 2 |
| red (power) | 4 (VSYS) |
| orange (signal) | 3 (EXP_IO, needs R28 fitted: PCB rev B2) |

Pin 4 is the switched battery voltage (3.6 to 6.6 V). Fresh alkaline cells exceed the usual 6.0 V servo rating, so NiMH is preferred.

**Servo angle: 40 degrees of travel.** With the usual 500-2400 us = 0-180 degrees:

| | angle | pulse |
|---|---|---|
| pos 0 | 70 degrees | 1290 us |
| pos 100 | 110 degrees | 1710 us |

Set `C arm 1`, `C armmin 1290`, `C armmax 1710`, `C safestop 0`.
- Set armmin and armmax **before the first `A` command**. The firmware defaults (1000 / 2000 us, about 90 degrees) are too wide for this linkage.
- [VERIFY] the direction. If the arm tries to go down from pos 0, swap the two values (armmin 1710, armmax 1290) and refit the horn.
- Trim the level position with armmin and armmax together (the horn splines step about 17 degrees). The arm should just rest on the wedge at pos 0 without buzzing.

## Sensors and balance
- Arm down: nothing is in the straight line of sight of the ultrasonic eyes, and the line-sensor windows are clear.
- The claw and the target are still inside the sensor's wide cone, about 6 to 10 cm ahead. Expect short readings and calibrate. Safestop (80 mm) would block the final approach, so switch it off.
- Arm up and carrying: the eyes are partly or fully blocked.
- The arm adds weight ahead of the drive axle. Estimated tipping margin with a 10 g object is about 2x (from estimated masses). Keep loads under 20 g and test hard braking.
- Ground clearance under the module is 4 mm.

## Checks and tools
- All STLs export without OpenSCAD warnings and are watertight.
- `tools/interf.py` (arm at 0, 10, 25, 50, 75, 100 %, against frame, chassis, both faces, wheels, floor, servo, eyes, IR windows, and balls of 30/40/45 mm): no clashes. The only overlaps are the pads touching the balls (the grip).
- Re-run: `tools/export_all.sh`, `tools/slice_all.sh <dir>`, `tools/interf.py` (about 15 min), `tools/render.sh`.

## Not verified
Nothing is printed or bench-tested: spring force, cam friction, servo sizes and direction, grip on real objects, and the child safety review (finger pinch between jaws and between yoke and frame).
