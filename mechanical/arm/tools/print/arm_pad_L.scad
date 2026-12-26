include <../../arm_params.scad>
use <../../arm_pad.scad>
translate([0,0,-pad_z0]) mirror([1,0,0]) arm_pad();
