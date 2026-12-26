include <../../arm_params.scad>
use <../../arm_yoke.scad>
translate([0,0,Yp+R_p+4]) rotate([-90,0,0]) arm_yoke();
