# Prompt: Blender script for a 2-minute M-Bot montage

Copy everything inside the box below into an AI model. Run the script it writes from the repository root:

```bash
blender -b -P montage.py
```

The finished video is saved as `docs/video/mbot_montage.mp4`.

---

```text
Write ONE self-contained Python script for Blender 4.x (bpy only, no add-ons beyond the built-in STL importer) that builds and renders a 2-minute advertising montage of an educational robot called M-Bot. It must run headless with `blender -b -P montage.py` from the repository root, build the whole scene from nothing (delete the default cube, camera and light), and save the result as an H.264 MP4.

== OUTPUT ==
- 1920x1080, 30 fps, exactly 120 s = frames 1..3600.
- Render engine EEVEE (Next). Use Filmic/AgX view transform, soft shadows, ambient occlusion and bloom (subtle).
- Output: docs/video/mbot_montage.mp4 (FFMPEG, MPEG-4 container, H.264, quality HIGH). No audio.
- Put every tunable value (paths, resolution, samples, scene timings, price text, colours) in a CONFIG block at the top. Add `--preview` support: if "--preview" is in sys.argv after "--", render at 50% resolution with 16 samples.

== BRAND STYLE ==
- Background colour #191916 (near black). Text white #fafaf7, muted grey #8f8f8a, accent blue #0071e4.
- Font: use a bold sans-serif. Try to load "Poppins-Bold.ttf" from the script folder; fall back to Blender's default font if missing.
- Clean, calm, product-ad look: slow camera moves, eased (Bezier) keyframes, no shaky camera, soft studio lighting (key light + rim light in light blue #9fc7ff + world fill).

== THE ROBOT (load real parts, do NOT model the robot yourself) ==
STL files are in docs/viewer/parts/. Units are millimetres; scale the import by 0.001 so 1 Blender unit = 1 m. The STLs are already exported in their assembled positions in a Z-up frame with the robot's FRONT pointing +Y. Parent all robot parts to one empty called "MBot" so the whole robot can be moved and rotated.

Each part: file name, colour (Principled BSDF, roughness 0.55), and an "explode" offset in mm (used for the assembly animation; null = per-mesh offsets given):
body       r_body.stl                     #eeeeea  [0,0,80]
solar lid  r_solar.stl                    #1f45bf  [0,0,130]
face       r_face.stl                     #f2790f  [0,45,15]
sides      r_sideL.stl / r_sideR.stl      #f2790f  [-60,-20,30] / [60,-20,30]
button     r_button.stl                   #f2790f  [0,0,110]
mast       r_mast.stl                     #d9eef2  [0,-12,105]
head       r_head.stl                     #d9eef2  [0,-12,175]
main board r_pcb.stl                      #1f7a4d  [0,0,25]   (put docs/viewer/pcb.jpg as an image texture on a plane laid on the board's top face, sized to the board's bounding box)
sonar eyes r_eyeL.stl / r_eyeR.stl        #d9d9d9  [0,45,15]
batteries  r_aa.stl                       #3b3f45  [0,0,45]
chassis    r_chassis.stl                  #9aa1a8  [0,0,0]
motors     r_motorL.stl / r_motorR.stl    #e6b422  [0,0,0]
clamps     r_clampL.stl / r_clampR.stl    #9aa1a8  [0,0,35]
hubs       r_hubL.stl / r_hubR.stl        #9aa1a8  [-40,0,0] / [40,0,0]
tyres      r_tyreL.stl / r_tyreR.stl      #2b2d31  [-40,0,0] / [40,0,0]
caster     r_caster.stl / r_ball.stl      #9aa1a8 / #e8e8e8  [0,0,-30] / [0,0,-18]
bumper     r_bumper.stl                   #f2790f  [0,80,0]   (hidden when the claw is fitted)
Claw add-on (fitted only in scene 4 onwards, replaces the bumper):
arm frame  a_frame.stl  #2b2d31  [0,30,0]
servo shelf a_deck.stl  #2b2d31  [0,30,45]
servo      a_servo.stl  #2647c9  [0,30,70]
cam        a_cam.stl    #9aa1a8  [0,60,0]
lift arm   a_yoke.stl   #8c949c  [0,45,95]
finger     a_jaw.stl    #1aa6b3  (one file; use it twice, the second mirrored in X)
pad        a_pad.stl    #f2790f  (same, twice, mirrored)
Claw rig (model coordinates, mm): the lift arm, fingers and pads rotate together about the X axis through the pivot (0,151,54), from 0 deg (down) to 75 deg (up). Each finger + pad pair also rotates about the Z axis through (+/-14, 180, *) (mirrored for the left side): finger angle 44 deg at lift 0, 31.5 deg at lift 3.75, 18.6 deg at 7.5, 5 deg (closed) from lift 11.25 deg upward. Build this with empties as pivots.
Wheels: the hubs + tyres must visibly spin when the robot drives (rotate them about the X axis, speed matched to distance travelled; wheel radius about 34 mm).

== SCENES (frame numbers at 30 fps; cross-fade or wipe between scenes over 15-20 frames) ==
1. 0-12 s  "The parts". Top-down camera over a dark workbench (a large plane, slightly lighter #24241f, with a subtle grid). All parts lie spread out flat in a neat grid, each settling in with a small drop-and-bounce, one after another. Title text fades in: "Viskas prasideda nuo detalių." (Everything starts with the parts.)
2. 12-40 s "Assembly". Camera moves to a 3/4 view. Parts fly from the grid to their exploded positions, then the robot assembles in this order: chassis, motors + clamps, caster, batteries, main board, face + sonar, body, wheels + tyres, sides, mast + head, solar lid (snap into place with a small overshoot). Short label text appears near each group as it lands (Lithuanian): Važiuoklė, Varikliai, Baterijos, Elektronika, Jutikliai, Korpusas, Ratai. End with a slow orbit of the assembled robot.
3. 40-60 s "Testing". The robot sits on a light test mat with a curved black line (a thin extruded curve). It drives along the line (follow-path constraint, wheels spinning), a translucent blue cone (sonar beam) pulses from the face, and it stops 10 cm before an orange box obstacle; the cone turns red at the stop. On-screen panel (text objects parented to the camera): "Linija ✓", a distance readout counting down, then "STOP". Title: "Išbandoma: seka liniją ir sustoja prieš kliūtį."
4. 60-90 s "Children playing". A bright, friendly playroom: floor, low table, a few coloured blocks and balls. Two or three STYLISED child characters built from primitives (rounded capsule body, sphere head, simple cylinder arms, no facial detail, pastel clothes, about 1.3 m tall), sitting on the floor around the robot. Keep their motion simple and believable: leaning in, one points, one holds a tablet (a thin rounded box showing a blue screen with coloured "code blocks" as small rectangles), arms raise in a cheer when the robot succeeds. Action: the claw is now fitted; the robot drives to an orange 40 mm ball, the claw lowers, closes, lifts the ball and carries it back to the children. Title: "Vaikai kuria, programuoja ir žaidžia."
5. 90-110 s "Hero". Return to the dark brand background. The robot (with claw) on a slowly turning glossy turntable disc, one full 360 deg turn over 20 s, camera slowly dollying in, rim light sweeping. Feature lines appear one by one on the left: "ESP32-C3 + Bluetooth", "Atstumo ir linijos jutikliai", "4 × AA baterijos", "Griebtuvo priedas", "Programuok blokais telefone".
6. 110-120 s "Ad end card". Robot keeps spinning, smaller, on the right. Left side: "M-Bot Marsaeigis" (large), the price "70 €" in accent blue (large, with a small scale-up pop), then "@codebotswork" in muted grey. Fade to #191916 over the last second.

== TECHNICAL REQUIREMENTS ==
- Build everything with functions (load_parts, build_claw_rig, make_text, animate_assembly, scene_testing, scene_playroom, scene_hero, scene_end_card). One camera that is keyframed through all scenes is fine; or several cameras switched with timeline markers bound to cameras.
- Keyframe interpolation: Bezier with auto-clamped handles for moves; constant for visibility switches. Use hide_render keyframes to show/hide scene-specific objects.
- Text: Blender text objects with the brand font, emission material (strength ~1.5) so they read on dark backgrounds, and a fade via the material alpha (blend mode alpha blend) or a scale/position slide.
- Check that each STL file exists before importing and print a clear error naming the missing file.
- Set render samples to 64 (EEVEE) by default.
- At the end, print the total frame count and the output path.
- Comment each scene block with its time range.
```

---

## Notes

- **The price:** the script shows **70 €** on the end card, as requested. The business plan (`business/BUSINESS_PLAN.md`) currently plans **€119** including VAT for the kit. At €70 including VAT (€57.85 without VAT) the robot still costs €29.75 to make, so the gross margin falls to about 49%. Change `PRICE_TEXT` in the CONFIG block if the price changes.
- **Children are stylised figures.** Realistic people are very hard to make by script in Blender. The prompt asks for simple, friendly characters built from basic shapes, which suits a toy ad. Real filmed footage of children (with parents' permission) would look stronger.
- **Render time:** 3600 frames in EEVEE take roughly 1–3 hours on a typical PC with a graphics card. Run with `-- --preview` first to check timing quickly at half resolution.
- The **Lithuanian text** should be checked by a native speaker.
