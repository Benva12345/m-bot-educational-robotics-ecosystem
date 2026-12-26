include <../../rover_params.scad>
use <../../rover_body.scad>
translate([0,0,cab_top]) rotate([180,0,0]) rover_body();
