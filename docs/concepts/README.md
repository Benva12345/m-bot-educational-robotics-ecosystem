# Body concept sketches (not modelled)

**See [BRAINSTORM.md](BRAINSTORM.md)** for the full idea list (23 ideas), design rules for kids, and a recommendation. Sheet 2 (ideas 7–12: Mars rover, snail, fire truck, robo-pup, drawing turtle, brick-top) is in [sheet2/](sheet2/all-concepts.png).

Six alternative body ideas for M-Bot. All of them reuse the same drive train (2× TT motors, rear caster), the same PCB and the 4×AA box. Only the printed body changes.

![All concepts](all-concepts.png)

| # | Concept | Why consider it | Trade-off |
|---|---|---|---|
| 1 | Hood-door tractor | Closest to the current model; battery under a screwed "engine hood" | Big body → long prints |
| 2 | Dump truck | Tipping bed gives battery access and cargo play for challenges | Hinge must survive kids |
| 3 | Ladybug / beetle | Very friendly; one dome part; wheels tucked under the shell | Dome needs good cooling on overhangs |
| 4 | Crawler / bulldozer | Track look without real tracks; skirt guards fingers | Skirt adds filament |
| 5 | One chassis + swappable skins | Cheapest base print; kids can design their own skin (CAD lesson) | Clip design must be robust |
| 6 | Open-frame "see-inside" | Least filament; every component visible and labelled | PCB needs a protective cover |

Print times are rough ESTIMATES, not sliced. Regenerate the sketches with `python3 src/concepts.py <out-dir>` (writes the SVGs), then `node src/render.js <out-dir>` (renders the PNGs with Playwright).
