#!/bin/bash
cd "$(dirname "$0")/.."
R="xvfb-run -a openscad --autocenter --viewall --imgsize=1600,1000 --projection=p"
$R --camera=0,0,0,62,0,150,0 -D explode=0 -D ghosts=false -o renders/assembled_front.png assembly.scad
$R --camera=0,0,0,62,0,330,0 -D explode=0 -D ghosts=false -o renders/assembled_rear.png assembly.scad
$R --camera=0,0,0,70,0,140,0 -D explode=1 -o renders/exploded.png assembly.scad
$R --camera=0,0,0,0,0,0,0 -D explode=0 -D ghosts=false -o renders/top.png assembly.scad
$R --camera=0,0,0,55,0,150,0 -D explode=0 -D cut=true -o renders/internals.png assembly.scad
$R --camera=0,0,0,90,0,0,0 -D explode=0 -D ghosts=false -o renders/side_dimensions.png assembly.scad
