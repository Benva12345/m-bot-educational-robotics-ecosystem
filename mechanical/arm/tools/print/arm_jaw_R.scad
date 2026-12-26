include <../../arm_params.scad>
use <../../arm_jaw.scad>
translate([0,0,jaw_z1]) mirror([0,0,1]) arm_jaw();
