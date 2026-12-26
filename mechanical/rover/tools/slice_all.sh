#!/bin/bash
# Slice a full rover robot without supports. Usage: tools/slice_all.sh [gcode_dir]
cd "$(dirname "$0")/.."
G=${1:-/tmp/rover_gcode}; mkdir -p $G
common="--export-gcode --nozzle-diameter 0.4 --filament-diameter 1.75 --first-layer-height 0.2 --skirt-height 1 --skirts 1 --brim-width 4 --bed-shape 0x0,220x0,220x220,0x220 --center 110,110 --gcode-comments"
PLA="--filament-density 1.24 --temperature 215"; PETG="--filament-density 1.27 --temperature 240"; TPU="--filament-density 1.21 --temperature 225"
S() { f=$1; o=$2; shift 2; echo "== $o"; prusa-slicer $common "$@" -o $G/$o.gcode $f 2>&1 | grep -iE "warn|error|detected|unstable|bridg|overhang|adhesion"; }
shell="--layer-height 0.28 --perimeters 3 --top-solid-layers 3 --bottom-solid-layers 3"
S ../stl/chassis.stl chassis $PETG --layer-height 0.24 --perimeters 3 --top-solid-layers 4 --bottom-solid-layers 4 --fill-density 10% --fill-pattern gyroid
S ../stl/motor_clamp.stl motor_clamp $PETG --layer-height 0.2 --perimeters 4 --fill-density 50%
S ../stl/caster_cap.stl caster_cap $PETG --layer-height 0.2 --perimeters 4 --fill-density 50%
S ../stl/button_plunger.stl button_plunger $PLA --layer-height 0.16 --fill-density 100% --fill-pattern rectilinear
S stl/rover_body.stl rover_body $PLA $shell --fill-density 8%
S stl/rover_face.stl rover_face $PLA $shell --fill-density 8%
S stl/rover_solar.stl rover_solar $PLA --layer-height 0.2 --perimeters 3 --top-solid-layers 4 --bottom-solid-layers 3 --fill-density 10%
S stl/rover_bumper.stl rover_bumper $PLA --layer-height 0.2 --perimeters 3 --fill-density 15%
S stl/rover_side_R.stl rover_side_R $PLA --layer-height 0.2 --perimeters 3 --fill-density 15%
S stl/rover_side_L.stl rover_side_L $PLA --layer-height 0.2 --perimeters 3 --fill-density 15%
S stl/rover_mast.stl rover_mast $PETG --layer-height 0.2 --perimeters 4 --fill-density 100% --fill-pattern rectilinear
S stl/rover_head.stl rover_head $PETG --layer-height 0.2 --perimeters 3 --fill-density 15%
S stl/rover_wheel_hub.stl rover_wheel_hub $PETG --layer-height 0.2 --perimeters 4 --fill-density 25%
S stl/rover_tyre.stl rover_tyre $TPU --layer-height 0.2 --perimeters 2 --fill-density 10% --perimeter-speed 20 --infill-speed 20 --external-perimeter-speed 20 --solid-infill-speed 20 --max-volumetric-speed 3
