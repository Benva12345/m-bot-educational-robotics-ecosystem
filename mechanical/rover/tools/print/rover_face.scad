include <../../rover_params.scad>
use <../../rover_face.scad>
translate([0,0,plate_z1+nose_h]) rotate([180,0,0]) rover_face();
