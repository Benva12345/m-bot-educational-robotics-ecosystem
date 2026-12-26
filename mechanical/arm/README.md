# M-Bot grab-and-lift arm, rev 2 (add-on, one servo)

Fits the tractor and the rover on the same two face screws (X = +/-31, Z = 22). It replaces the tractor blade or the rover bumper. Renders are in `renders/` (`compare_rev1_rev2.png` shows the change).

## How it works
- The servo sits **on top of the face**. Two side arms run outside the face down to a two-finger "hand" in front of the robot.
- **pos 0 (arm down):** the two finger noses sit on a fixed cam that holds the hand open (55 mm between the pads).
- **Lifting:** the noses slide up off the cam and two elastic bands close the fingers. The servo can only open the hand, so it cannot add squeeze.
- **pos 100 (75 degrees):** the object is carried above the sensor cones, about level with the roof or higher. Lowering to pos 0 releases it.

## Rev 1 to rev 2
| | rev 1 | rev 2 |
|---|---|---|
| Arm volume inside the sonar cones, arm down (cone from the 16 mm aperture) | 8014 mm3 | none |
| Cone blocked, arm down / arm up (arm only) | 13 % / 49 % | 0 % / 0 % |
| Static tipping margin with a 40 g load (estimate) | 1.09x | 1.32x (2.35x with 10 g) |
| Object width | 25 to 45 mm | 20 to 45 mm |
| Pad force, nominal (spring model) | about 0.1 to 0.2 N | 0.28 / 0.30 / 0.31 N at 20 / 30 / 45 mm |
| Lowest point, arm down | 4 mm (cam plate and pads) | 2 mm under the pads only, 8 mm elsewhere |
| Filament | 22.7 g | 26.8 g |
| Servo travel | 40 degrees | 75 degrees |

**Mid-lift the view is blocked**: between about pos 10 and pos 60 the hand passes in front of the eyes (up to 54 % of each cone for the arm, 95 % with a 40 mm ball at pos 25). Do not trust distance readings while the arm moves.

## Grip and pinch safety
- Force model: one band per side, 0.15 N/mm, 16 mm free length, **not measured**. With +/-50 % spring error the pad force is 0.14 to 0.46 N.
- Holding 40 g by friction alone needs about 0.25 N per pad (TPU, friction 0.8 assumed). The bottom lips also get under balls. At the soft end of the band range, double the bands.
- Closing force stays far below 5 N: at most 0.55 N at the lip tips, 1.7 N on a finger trapped 10 mm from a pivot (band 50 % stiffer than modelled).
- Closed and empty, the soft lips touch, leaving a 6 mm slot above them: too narrow for a child's finger, with no hard edge-to-edge gap of 8 to 25 mm. Pad ends have a 2 mm radius.
- Other pinch points (yoke against face and deck, noses against cam) are driven by the servo and need a safety review with the real part.

## Parts (`stl/`, no supports)
| part | qty | material | sliced g | time | print |
|---|---|---|---|---|---|
| arm_frame (front plate) | 1 | PETG | 4.9 | 31m | back face down |
| arm_cam | 1 | PETG | 1.4 | 13m | as exported |
| arm_deck (servo shelf) | 1 | PETG | 6.3 | 52m | as exported |
| arm_yoke | 1 | PETG | 6.3 | 1h 01m | on its front face, use a brim |
| arm_jaw_R, arm_jaw_L | 1 each | PETG, bright colour | 2.4 each | 16m each | flat top down |
| arm_pad_R, arm_pad_L | 1 each | TPU 95A | 1.5 each | 16m each | as exported |
| **module total** | | | **26.8** | **3h 36m** | |
| mars_rock (accessory) | 1 | PLA, 0 % infill | 3.0 | 14m | |

## Bought parts
- 1x MG90S servo (preferred) with its single-arm horn and screws. The estimated peak is 1.35 kg.cm, close to what an SG90 gives.
- 2x small elastic (loom) bands in two colours, about 16 mm flat. Keep spares.
- 2x M3x12 (to the face), 9x M3x8 (idle pivot, 2 deck, 2 finger pivots, 2 band posts, 2 band anchors), 1x countersunk M3x8 (cam).
- A servo lead to J8 (4-pin JST XH spliced to the servo wires).

Servo sizes are parameters in `arm_params.scad` and are not verified against a real part.

## Assembly
1. Cut out the thin 9 x 6 mm skin low on the left of the face front (seen from behind).
2. Screw the cam to the front plate with the countersunk screw from the back.
3. Screw the front plate to the face with 2x M3x12, leading the servo plug through the groove and the face slot. Run it to J8.
4. Rest the deck on the face top and screw it to the plate flange with 2x M3x8.
5. Fix the servo to the deck with its 2 screws, output shaft toward the right side.
6. Press the pads onto the finger posts. Screw each finger to the yoke **from below** with M3x8: free to swing, no wobble.
7. Screw the horn inside the right yoke plate (2 small screws).
8. Power the servo at the pos 0 pulse. Put the arm on the servo with the **alignment holes** matched: push a paper clip through the left hub into the lower hole of the idle wall. Fit the horn screw and the left idle M3x8, then remove the clip.
9. Fit the band posts and anchors and stretch one band on each side.

## Wiring and firmware
| servo wire | J8 pin |
|---|---|
| brown (GND) | 2 |
| red (power) | 4 (VSYS, 3.6 to 6.6 V; NiMH preferred) |
| orange (signal) | 3 (needs R28 fitted) |

**New servo range: 75 degrees.** pos 0 = **1100 us**, pos 100 = **1890 us** (assumes 500-2400 us for 0-180 degrees). Send `C armmin 1100` and `C armmax 1890`; the firmware defaults are still the rev 1 values 1290 / 1710.

**Direction is not fixed by the mechanics** (the horn is symmetric and servos differ). Check it: from pos 0, command pos 10. The hand must rise and the clip hole in the hub must move toward the upper wall hole. If it pushes down instead, swap the two values (armmin 1890, armmax 1100) and refit the arm at pos 0.

**Safestop:** the arm no longer sits in the sonar cone when down, so the claw does not need the lowered 40/60 mm thresholds. The **target object** still does: a ball of 30 mm or more is about 30 to 35 mm from the sensor when it is in the hand, so firmware must still let the robot make that last approach.

**Driving with a load:** the rear caster starts to lift at about 0.12 g braking with 40 g. Ramp the motors down over at least 0.6 s from full speed while carrying, and test.

## Checks
`python3 tools/sim.py` (openscad, numpy, trimesh, manifold3d): interference at pos 0 to 100 on tractor and rover, with 20 / 30 / 45 mm balls (no overlap above 1 mm3); sonar cones; blocked fraction; grip model; cam energy. `tools/tipping.py`: masses and margin. Also `tools/export_all.sh`, `tools/slice_all.sh`, `tools/render.sh`. All STLs are watertight.

## Not verified
Nothing is printed or bench-tested: band force, TPU friction and pad bending (modelled as rigid), cam friction and wear, servo torque and sizes, deck and plate stiffness, all masses, and child safety.
