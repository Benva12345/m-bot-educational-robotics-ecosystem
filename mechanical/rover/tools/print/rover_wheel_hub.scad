include <../../rover_params.scad>
use <../../rover_wheel_hub.scad>
translate([0,0,wheel_w]) rotate([180,0,0]) rover_wheel_hub();
