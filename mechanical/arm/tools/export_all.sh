#!/bin/bash
# Export arm STLs in print orientation.
cd "$(dirname "$0")/.."
for w in tools/print/*.scad; do
  p=$(basename $w .scad)
  log=$(openscad -o stl/$p.stl $w 2>&1)
  if echo "$log" | grep -qiE "warning|error"; then echo "FAIL $p"; echo "$log"; else echo -n "OK $p: "; python3 ../tools/check.py stl/$p.stl 2>/dev/null | sed 's/np.float64//g'; fi
done
