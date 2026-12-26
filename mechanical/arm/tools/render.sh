#!/bin/bash
cd "$(dirname "$0")/.."
R() { out=$1; cam=$2; shift 2; xvfb-run -a openscad --autocenter --viewall --imgsize=1600,1100 --projection=p --camera=0,0,0,$cam,0 "$@" -o renders/$out assembly_arm.scad 2>&1 | grep -iE "^warning|^error"; }
R tractor_down.png 62,0,135
R rover_up_ball.png 70,0,125 -D 'body="rover"' -D pos=100 -D obj=40
R tractor_up_rock.png 72,0,120 -D pos=100 -D obj=30 -D rock=true
R rover_down.png 62,0,135 -D 'body="rover"'
R exploded.png 65,0,125 -D explode=1 -D show_body=false
