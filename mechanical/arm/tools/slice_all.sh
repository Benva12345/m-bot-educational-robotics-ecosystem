#!/bin/bash
# Slice the arm parts without supports and print grams/time. Usage: tools/slice_all.sh [gcode_dir]
cd "$(dirname "$0")/.."
G=${1:-/tmp/arm_gcode}; mkdir -p $G
common="--export-gcode --nozzle-diameter 0.4 --filament-diameter 1.75 --first-layer-height 0.2 --skirt-height 1 --skirts 1 --brim-width 4 --bed-shape 0x0,220x0,220x220,0x220 --center 110,110 --gcode-comments"
PETG="--filament-density 1.27 --temperature 240"; PLA="--filament-density 1.24 --temperature 215"; TPU="--filament-density 1.21 --temperature 225"
S() { n=$1; shift; prusa-slicer $common "$@" -o $G/$n.gcode stl/$n.stl 2>&1 | grep -iE "stability|bridg|adhesion|loose|overhang anchor" | sed "s/^/  $n: /"
  echo "$n $(grep -o 'total filament used \[g\] = [0-9.]*' $G/$n.gcode | awk '{print $NF}') g, $(grep 'estimated printing time (normal' $G/$n.gcode | cut -d= -f2)"; }
S arm_frame $PETG --layer-height 0.2 --perimeters 3 --fill-density 15%
S arm_yoke $PETG --layer-height 0.2 --perimeters 4 --fill-density 40%
S arm_jaw_R $PETG --layer-height 0.2 --perimeters 4 --fill-density 40%
S arm_jaw_L $PETG --layer-height 0.2 --perimeters 4 --fill-density 40%
S arm_spring $TPU --layer-height 0.2 --perimeters 2 --fill-density 100% --fill-pattern rectilinear --perimeter-speed 20 --infill-speed 20 --external-perimeter-speed 20 --solid-infill-speed 20 --max-volumetric-speed 3
S mars_rock $PLA --layer-height 0.28 --perimeters 2 --fill-density 0% --top-solid-layers 3 --bottom-solid-layers 3
