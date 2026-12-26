include <../../arm_params.scad>
use <../../arm_jaw.scad>
translate([0,0,jaw_z1]) mirror([0,0,1]) mirror([1,0,0]) arm_jaw();
