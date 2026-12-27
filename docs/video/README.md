# CODEBOTS × M-Bot video (v3)

`codebots_mbot.mp4`: 2:12, 1920×1080, 30 fps, Lithuanian, with an original synthesised soundtrack.

v3 changes: rover only (no tractor); simple group labels in the exploded view; six chapter markers
(Misija · Robotas · Veikimas · Mokymasis · Sauga ir kokybė · Verslas); the original text scenes rebuilt with more
content (the workshop and coding footage is kept, cropped into the new layouts); new scenes covering the problem, autonomy demo, safety and testing, and roadmap;
a "3D vizualizacija" tag on every render.

| # | Scene | Section |
|---|---|---|
| 1 | CODEBOTS intro (original) | – |
| 2 | Mokome koduoti per robotukus | Misija |
| 3 | Iššūkis → sprendimas | Misija |
| 4 | M-Bot Marsaeigis (hero) | Robotas |
| 5 | Nuo eskizo iki modelio | Robotas |
| 6 | Kas viduje? (specs) | Robotas |
| 7 | Išardom ir vėl surenkam (group labels) | Robotas |
| 8 | PCB | Robotas |
| 9 | Robotukus surenkame patys (footage) | Robotas |
| 10 | 3 žingsniai | Veikimas |
| 11 | Programa (footage + live code) | Veikimas |
| 12 | Autonomija: line follow + stop | Veikimas |
| 13 | Griebtuvas | Veikimas |
| 14 | Programėlė | Mokymasis |
| 15 | Mokymosi kelias | Mokymasis |
| 16 | Sauga ir kokybė | Sauga ir kokybė |
| 17 | Kaina | Verslas |
| 18 | Kas toliau + CTA | Verslas |
| 19 | CODEBOTS outro (original) | – |

Transitions: a blue sweep marks each new section; smooth slides are used inside a section.

## Transitions
The main section changes use a branded diagonal sweep in #0071e4 (a custom `xfade` expression in `src/assemble.py`). The others mix fade, smooth slides, slide-up, circle-open, cover, radial, and a white fade into the outro. The exploded-view labels keep a fixed side and order, ease toward their target every frame, and fade in one after another.

## Rebuild
1. Export the parts: `python3 src/export_parts.py ../../mechanical <work>/parts` (OpenSCAD). This writes the STLs in their assembled positions plus parts.json.
2. Copy into `<work>` the PCB layer SVGs (`kicad-cli pcb export svg --black-and-white`, one per layer) plus pcb.json, the app screenshots (`src/app_shots.mjs`, `src/app_blockly.mjs`), and the concept PNGs. Then run `npm i three@0.170 @fontsource/poppins` and serve `<work>` on port 8765.
3. Render the new scenes with `node src/render.mjs hero:6 specs:9 …` (Playwright with three.js). Cut the original scenes into `seg/orig_*.mp4`, then run `python3 src/assemble.py out.mp4` (ffmpeg xfade). Music: `python3 src/music.py music.wav`, then mux with `ffmpeg -i out.mp4 -i music.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-16:TP=-1.5 -c:a aac -b:a 192k`.
