include <../../rover_params.scad>
use <../../rover_bumper.scad>
translate([0,0,-nose_y1]) rotate([90,0,0]) rover_bumper();
