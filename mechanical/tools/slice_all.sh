#!/bin/bash
# Slices every STL with PrusaSlicer 2.7 CLI using generic 0.4 mm / 1.75 mm settings; prints grams, time and slicer warnings.
cd "$(dirname "$0")/.."
G=${1:-/tmp/gcode}; mkdir -p $G
common="--export-gcode --nozzle-diameter 0.4 --filament-diameter 1.75 --first-layer-height 0.2 --skirt-height 1 --skirts 1 --brim-width 4 --bed-shape 0x0,220x0,220x220,0x220 --center 110,110 --gcode-comments"
s(){ name=$1; shift; out=$(prusa-slicer $common "$@" -o $G/$name.gcode stl/$name.stl 2>&1); 
  g=$(grep -m1 "total filament used \[g\]" $G/$name.gcode | sed 's/.*= //'); t=$(grep -m1 "estimated printing time (normal mode)" $G/$name.gcode | sed 's/.*= //');
  w=$(echo "$out" | grep -iE "warning|stability|floating|adhesion|empty layer|error" | tr '\n' ';'); echo "$name | $g g | $t | $w"; }
PLA="--filament-density 1.24 --temperature 215"; PETG="--filament-density 1.27 --temperature 240"; TPU="--filament-density 1.21 --temperature 225"
s chassis $PETG --layer-height 0.24 --perimeters 3 --top-solid-layers 4 --bottom-solid-layers 4 --fill-density 10% --fill-pattern gyroid
s engine_cover $PLA --layer-height 0.28 --perimeters 3 --top-solid-layers 3 --bottom-solid-layers 3 --fill-density 10% --fill-pattern gyroid
s wheel_hub $PETG --layer-height 0.2 --perimeters 4 --top-solid-layers 4 --bottom-solid-layers 4 --fill-density 25% --fill-pattern gyroid
s tyre $TPU --layer-height 0.2 --perimeters 2 --top-solid-layers 3 --bottom-solid-layers 3 --fill-density 10% --fill-pattern gyroid --perimeter-speed 20 --infill-speed 20 --external-perimeter-speed 20 --max-volumetric-speed 3
s caster_cap $PETG --layer-height 0.2 --perimeters 4 --top-solid-layers 5 --bottom-solid-layers 5 --fill-density 50%
s motor_clamp $PETG --layer-height 0.2 --perimeters 4 --top-solid-layers 5 --bottom-solid-layers 5 --fill-density 50%
s button_plunger $PLA --layer-height 0.16 --perimeters 3 --fill-density 100% --fill-pattern rectilinear
s top_shell $PLA --layer-height 0.28 --perimeters 3 --top-solid-layers 3 --bottom-solid-layers 3 --fill-density 8% --fill-pattern gyroid
s face $PLA --layer-height 0.28 --perimeters 3 --top-solid-layers 3 --bottom-solid-layers 3 --fill-density 8% --fill-pattern gyroid
s blade $PLA --layer-height 0.28 --perimeters 3 --top-solid-layers 3 --bottom-solid-layers 3 --fill-density 15% --fill-pattern gyroid
