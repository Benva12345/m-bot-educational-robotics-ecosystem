include <../../arm_params.scad>
use <../../arm_frame.scad>
translate([0,0,-nose_y1]) rotate([90,0,0]) arm_frame();
