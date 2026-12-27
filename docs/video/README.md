# CODEBOTS × M-Bot promo video

`codebots_mbot.mp4` is 1920×1080, 30 fps, 111 s, in Lithuanian, with an original background track (synthesised by `src/music.py`, so no licensed samples: 108 BPM, Am–F–C–G, beat drops at the M-Bot reveal, a break during the original scenes, fade-out over the outro, about −15 LUFS). It extends the original 42 s CODEBOTS clip: the intro, the "Mokome koduoti" scene, the 3 steps, both workshop clips and the outro are kept, and 11 new scenes are added in the same style (Poppins, #191916 background, #0071e4 accent).

| # | Scene | Source |
|---|---|---|
| 1–2 | Intro, "Mokome koduoti per robotukus" | original |
| 3 | M-Bot introduction (3D tractor) | new |
| 4 | Specifications | new |
| 5 | Exploded view: taken apart and reassembled, parts labelled | new |
| 6 | PCB with labelled components (from the KiCad layers) | new |
| 7 | "Robotukus surenkame patys" | original |
| 8 | Two bodies: tractor and Mars rover | new |
| 9 | Rover exploded view | new |
| 10 | Arm add-on lifting a ball (real arm rev 2 kinematics) | new |
| 11–12 | 3 steps, "O tada – programa" | original |
| 13 | App: real screenshots in demo mode | new |
| 14 | Learning path: L1–L5 plus the optional arm track | new |
| 15 | From sketch to model: the Mars rover concept sketch next to the finished 3D rover | new |
| 16 | In numbers (costs are Dec 2026 estimates) | new |
| 17 | Outro | original |

## Transitions
The main section changes use a branded diagonal sweep in #0071e4 (a custom `xfade` expression in `src/assemble.py`). The others mix fade, smooth slides, slide-up, circle-open, cover, radial, and a white fade into the outro. The exploded-view labels keep a fixed side and order, ease toward their target every frame, and fade in one after another.

## Rebuild
1. Export the parts: `python3 src/export_parts.py ../../mechanical <work>/parts` (OpenSCAD). This writes the STLs in their assembled positions plus parts.json.
2. Copy into `<work>` the PCB layer SVGs (`kicad-cli pcb export svg --black-and-white`, one per layer) plus pcb.json, the app screenshots (`src/app_shots.mjs`, `src/app_blockly.mjs`), and the concept PNGs. Then run `npm i three@0.170 @fontsource/poppins` and serve `<work>` on port 8765.
3. Render the new scenes with `node src/render.mjs hero:6 specs:9 …` (Playwright with three.js). Cut the original scenes into `seg/orig_*.mp4`, then run `python3 src/assemble.py out.mp4` (ffmpeg xfade). Music: `python3 src/music.py music.wav`, then mux with `ffmpeg -i out.mp4 -i music.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-16:TP=-1.5 -c:a aac -b:a 192k`.
