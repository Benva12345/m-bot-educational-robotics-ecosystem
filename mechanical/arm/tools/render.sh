#!/bin/bash
# Renders. compare_rev1_rev2.png needs the rev 1 arm folder (git 198f62b) with its parent scad files: REV1=<path>/arm tools/render.sh
cd "$(dirname "$0")/.."
R() { out=$1; cam=$2; shift 2; xvfb-run -a openscad --autocenter --viewall --imgsize=1600,1100 --projection=p --camera=0,0,0,$cam,0 "$@" -o renders/$out assembly_arm.scad 2>&1 | grep -iE "^warning|^error" | head -3; }
R tractor_down.png 62,0,135
R tractor_down_cone.png 90,0,90 -D cones=true
R tractor_down_front.png 70,0,160 -D cones=true
R rover_down.png 62,0,135 -D 'body="rover"'
R rover_hold_20.png 70,0,125 -D 'body="rover"' -D pos=100 -D obj=20
R rover_hold_40.png 70,0,125 -D 'body="rover"' -D pos=100 -D obj=40
R rover_up_ball.png 80,0,90 -D 'body="rover"' -D pos=100 -D obj=40
R tractor_up_rock.png 72,0,120 -D pos=100 -D obj=30
R exploded.png 65,0,130 -D explode=1 -D show_body=false
if [ -n "$REV1" ]; then
  T=$(mktemp -d)
  for v in "$REV1 rev1" ". rev2"; do set -- $v
    for p in 0 100; do xvfb-run -a openscad --imgsize=1000,700 --projection=o --camera=0,170,55,80,0,120,450 -D pos=$p -D obj=40 -o $T/$2_$p.png $1/assembly_arm.scad >/dev/null 2>&1; done
  done
  python3 - "$T" <<'PY'
import sys; from PIL import Image, ImageDraw
T=sys.argv[1]; W,H=1000,700; out=Image.new('RGB',(2*W,2*H),'white'); d=ImageDraw.Draw(out)
for i,r in enumerate(('rev1','rev2')):
    for j,p in enumerate((0,100)):
        out.paste(Image.open(f'{T}/{r}_{p}.png'),(i*W,j*H)); d.text((i*W+20,j*H+20),f'{r}  pos {p}',fill='black',font_size=34)
out.save('renders/compare_rev1_rev2.png')
PY
fi
