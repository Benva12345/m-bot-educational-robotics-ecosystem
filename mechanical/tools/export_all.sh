#!/bin/bash
# Exports all printable parts in PRINT orientation to ../stl and reports manifold status.
cd "$(dirname "$0")/.."
mkdir -p stl
for f in chassis engine_cover wheel_hub tyre caster_cap top_shell face blade motor_clamp button_plunger; do
  out=$(openscad -o stl/$f.stl tools/print/$f.scad 2>&1)
  if echo "$out" | grep -qiE "error|warning|not a valid 2-manifold"; then echo "FAIL $f"; echo "$out" | grep -iE "error|warning"; else echo "OK   $f"; fi
done
python3 tools/check.py stl/*.stl 2>&1 | sed 's/np.float64//g;s/[()]//g'
