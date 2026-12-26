include <rover_params.scad>
use <../wheel_hub.scad>
// Spoked rover wheel, same TT double-D bore and tyre groove as wheel_hub.scad. Local axis Z, z=0 = inner face.
// Print OUTER face (z = wheel_w) on the bed.
module rover_wheel_hub(){
  hub_d=16; fl_t=1.2; fl_d=rim_d+2.6; ri=rim_d-6;
  difference(){
    union(){
      difference(){ cylinder(d=rim_d,h=wheel_w,$fn=72); translate([0,0,-eps]) cylinder(d=ri,h=wheel_w+1,$fn=72); }
      for(zz=[0,wheel_w-fl_t]) translate([0,0,zz]) difference(){ cylinder(d=fl_d,h=fl_t,$fn=72); translate([0,0,-eps]) cylinder(d=ri,h=fl_t+1); }
      translate([0,0,wheel_w-4]) {
        for(a=[0:45:359]) rotate(a) translate([0,-2.5,0]) cube([ri/2+0.5,5,4]);   // 8 spokes
        cylinder(d=26,h=4);
        difference(){ cylinder(d=ri+0.6,h=4,$fn=72); translate([0,0,-1]) cylinder(d=ri-8,h=6,$fn=72); }
      }
      cylinder(d=hub_d,h=wheel_w);
    }
    translate([0,0,-eps]) linear_extrude(8.0) dd2d();
    translate([0,0,wheel_w-0.8]) difference(){ cylinder(d=14,h=2); translate([0,0,-1]) cylinder(d=10,h=4); }
    for(a=[0:60:359]) rotate(a) translate([9.5,0,wheel_w-1]) cylinder(d=3,h=2,$fn=16);   // hub "bolts"
  }
}
rover_wheel_hub();
