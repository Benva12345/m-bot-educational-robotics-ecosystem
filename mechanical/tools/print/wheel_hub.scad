include <../../params.scad>
use <../../wheel_hub.scad>
translate([0,0,wheel_w]) rotate([180,0,0]) wheel_hub();   // outer face down
