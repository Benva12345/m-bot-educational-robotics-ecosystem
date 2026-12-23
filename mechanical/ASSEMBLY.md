# M-Bot assembly (mechanical)

Diagrams: `renders/assembled_front.png`, `renders/assembled_rear.png`, `renders/top.png`, `renders/exploded.png` (all parts + purchased parts), `renders/internals.png` (shell/face removed). Source: `assembly.scad` (`-D explode=1` for the exploded view, `-D cut=true` hides shell).
Frame: X right, Y forward, Z up, ground = 0.

## Parts list (per robot)
### Printed (see PRINTING.md)
| # | part | qty | file |
|---|---|---|---|
| 1 | chassis (base plate, motor cradles with box-seat rails, cable channel, PCB bosses, caster boss, IR pockets) | 1 | chassis.scad |
| 2 | engine cover (battery door, on the hood roof) | 1 | engine_cover.scad |
| 3 | wheel hub (TT double-D bore) | 2 | wheel_hub.scad |
| 4 | TPU tyre | 2 | tyre.scad |
| 5 | caster cap | 1 | caster_cap.scad |
| 6 | motor clamp | 2 | motor_clamp.scad |
| 7 | top shell (cab + hood with roof opening, light pipe, plunger guide, cover bosses) | 1 | top_shell.scad |
| 8 | face / nose box (ultrasonic "eyes" + line-sensor bay) | 1 | face.scad |
| 9 | blade (decorative) | 1 | blade.scad |
| 10 | button plunger | 1 | button_plunger.scad |

### Purchased / hardware
| item | qty | note |
|---|---|---|
| TT gear motor 1:48, 3-6 V, double-D shaft, with wires | 2 | verify dims, see STATUS.md |
| PCB 70 x 50 mm (electronics/) | 1 | |
| 4 x AA battery box, flat 2 x 2, with cover and screw, no switch, with leads and JST-XH 2-pin (about 62 x 58 x 16) + 4 AA cells | 1 + 4 | seat 62 x 58 x 16, see `aa_*` in params.scad [VERIFY] |
| HC-SR04P ultrasonic module | 1 | |
| TCRT5000 line module (32 x 14) | 2 | |
| POM (Delrin) or glass ball 12.7 mm (1/2"), **not steel**: it sits ~6 mm from the PCB antenna (rev A1) | 1 | |
| M3 x 8 pan-head self-tapping/thread-forming screw | 4 | PCB only |
| M3 x 12 pan-head self-tapping/thread-forming screw | 16 | engine cover 2, shell 4, face 2, blade 2, caster cap 2, motor clamps 4 |
| nuts | 0 | none needed (self-tapping into printed bosses) |
Only two screw types, one drive (PH1 or 2.5 mm hex). Total screws: 20 (+ the screw that comes with the AA box). Optional: M3 heat-set inserts in the 2.6 mm holes for repeated classroom use.

## Assembly order (child with adult; adult does steps marked A)
1. (A) Flip the chassis upside down. Place the **POM/glass ball** in the caster socket, fit the **caster cap** from below, fix with 2 x M3x12 (one ear at the left, one at the front of the cap; rev A1 keeps screws away from the antenna). The ball must roll freely.
2. Right-side up. Press each **wheel hub** later (step 8); first set the **TT motors** into the two cradles: gearbox/shaft end towards the front (+Y), shafts pointing outward (+/-X), wires out the rear window of the cradle. Lip at the front holds the motor top.
3. Lay a **motor clamp** over each motor on the two posts (inner post stands in the cable channel between the motors, outer post beside the motor; bar tops are the rear seat of the AA box) and fix with 2 x M3x12 each. Motor must not rock.
4. Push the **ultrasonic module** into the face box from the rear (transducers into the two round holes, board between the side keepers), then press the **IR modules** into the two pockets on the plate (sensor end outward, sensors drop through the plate slots). Fit the **face** over the nose of the chassis and fix from below with 2 x M3x12.
5. Place the **PCB** on its 4 bosses (components up, USB at the rear) with 4 x M3x8. Connect motor, sensor and battery cables (JST-XH). Route front cables as one bundle forward along the plate in the channel between the motors (under the AA box); motor cables rise above the PCB and enter the cradle rear windows (z about 27-35).
6. Plug the 2-pin lead of the **AA box** (box still outside, no cells) into the PCB JST-XH (front-left of the PCB) and lay the lead forward along the cable channel between the motors.
7. (A) Drop the **button plunger** (tip down) into the plunger tube of the shell from below; lower the **top shell** over the robot (light-pipe tube above the RGB LED, USB-C and switch slots at the rear). Fix with 4 x M3x12 from below (two at the rear cab sides, two in front of the motors). Then put the **AA box** in through the roof opening (65 x 59 mm), lead end towards the rear, until it rests flat on the clamp bars, inner rails and front lips.
8. Push the two **wheel hubs** onto the motor shafts (D-flat aligned) until they stop; stretch a **tyre** over each hub into the groove.
9. (A) Open the AA box cover (its own screw), insert 4 AA cells (check polarity), close it, then lay the **engine cover** on the hood roof and fix it with 2 x M3x12 from the top (screwdriver needed: this is the battery door). Clip/screw the **blade** to the face with 2 x M3x12 from the front.
10. Slide the power switch, charge once, drive. Wheel pinch point: keep fingers away from the gap between wheel and body (0.8 mm gap plus 6.5 mm outer gap).

## Fixing map
| location (X,Y) | screw | passes through | threads into |
|---|---|---|---|
| engine cover (0, 62.4) and (0, 127.2) | M3x12 | cover 2 + roof 1.2 | roof bosses (12 mm, hang from the roof) |
| caster cap (+/-10, 14) | M3x12 | cap 5 + plate 3 | 5 mm boss |
| shell (+/-39.5, 30), (+/-29, 134.5) | M3x12 | plate 3 | shell cheek blocks |
| face (+/-28, 142) | M3x12 | plate 3 | face cheek blocks |
| blade (+/-31, z 22) | M3x12 | blade tab 3 + face wall 2.5 | face boss |
| motor clamps (+/-8.25 and +/-39.2, 67) | M3x12 | clamp 3.5 | posts |
| PCB (4 holes) | M3x8 | PCB 1.6 | 6 mm bosses (z 10-16) |

## Dimension sources (read before trusting numbers)
WebSearch did not return a usable manufacturer drawing for the TT motor or the HC-SR04 (only distributor summaries). Values below come from those summaries and general knowledge and are flagged **[VERIFY]** in `params.scad`; measure with calipers before printing.
- HC-SR04 board 45 x 20 x ~15 mm (distributor/datasheet summaries, e.g. Yahboom/OpenELab listing, Jaycar XC4442 quotes 13 mm height); transducers about 16 mm dia (bracket vendors list a 16 mm hole), spacing about 26 mm (bracket listing); board holes about 2 mm are not used (board is held by keepers).
- TT motor: 70 x 22.5 x 18.5 mm body used (brief said 70 x 22.5 x 37; 37 mm treated as gearbox length). Double-D shaft 5.4 mm / 3.7 mm flats, 8.5 mm protrusion each side, shaft 18.5 mm from gearbox front: **unverified**. Mounting holes are NOT used (clamp design).
- TCRT5000 module 32 x 14 x 1.6 with sensor pair protruding about 5.5 mm: typical, unverified.
- 4xAA box: 62 x 58 x 16 mm flat 2 x 2 layout is a typical size for a "4xAA holder with cover and screw" (assumed, **unverified**); seat and roof opening are parametric (`aa_w`, `aa_l`, `aa_h`). Measure the real box.
