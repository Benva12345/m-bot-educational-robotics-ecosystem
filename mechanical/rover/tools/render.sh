#!/bin/bash
cd "$(dirname "$0")/.."
R() { xvfb-run -a openscad --autocenter --viewall --imgsize=1600,1100 "$@" assembly_rover.scad 2>&1 | grep -iE "warning|error"; }
R --projection=p --camera=0,0,0,68,0,140,0 -D ghosts=false -o renders/assembled_front34.png
R --projection=p --camera=0,0,0,68,0,320,0 -D ghosts=false -o renders/assembled_rear34.png
R --projection=o --camera=0,0,0,90,0,90,0 -D ghosts=false -o renders/side.png
R --projection=p --camera=0,0,0,72,0,122,0 -D explode=1 -o renders/exploded.png
