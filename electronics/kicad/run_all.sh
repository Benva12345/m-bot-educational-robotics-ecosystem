#!/bin/bash
# Full regeneration: schematic -> netlist -> check -> PCB placement -> 2-pass Freerouting -> DRC -> fab files -> BOM
# Needs: KiCad 7 (kicad-cli + pcbnew python), Java 17+, xvfb-run, freerouting-1.9.0.jar (FREEROUTING env var)
set -euo pipefail
cd "$(dirname "$0")"
export KICAD7_FOOTPRINT_DIR=${KICAD7_FOOTPRINT_DIR:-/usr/share/kicad/footprints}
export KICAD7_SYMBOL_DIR=${KICAD7_SYMBOL_DIR:-/usr/share/kicad/symbols}
FR=${FREEROUTING:-freerouting-1.9.0.jar}
PY=/usr/bin/python3
$PY gen_sch.py
kicad-cli sch export netlist -o mbot.net mbot.kicad_sch
$PY check_netlist.py
kicad-cli sch export pdf -o mbot_schematic.pdf mbot.kicad_sch
kicad-cli sch export svg -o . mbot.kicad_sch >/dev/null
$PY gen_pcb.py place
$PY layout_report.py | grep -v OUTSIDE || true
xvfb-run -a java -jar "$FR" -de mbot.dsn -do mbot_p1.ses -mp 40 -mt 0 > route_p1.log 2>&1
$PY gen_pcb.py mid
xvfb-run -a java -jar "$FR" -de mbot_p2.dsn -do mbot.ses -mp 100 -mt 0 > route_p2.log 2>&1
$PY gen_pcb.py finish | tee widen.log      # widen + patch_route.py (maze router for leftovers) + DRC
$PY gen_fab.py
kicad-cli pcb export pdf --layers F.Cu,F.Silkscreen,Edge.Cuts -o mbot_pcb_top.pdf mbot.kicad_pcb
kicad-cli pcb export pdf --layers B.Cu,Edge.Cuts --mirror -o mbot_pcb_bottom.pdf mbot.kicad_pcb
python3 ../tools/make_bom.py
