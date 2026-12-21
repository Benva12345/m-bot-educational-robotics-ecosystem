include <lib.scad>
// Local: axis = Z, z=0 inner face (toward robot), z=wheel_w outer face. Print inner face DOWN on bed? No: print OUTER face down (bore opens up) -> bore overhang free.
module dd2d(d=tt_shaft_d+tol_press, f=tt_shaft_flat+tol_press){ intersection(){ circle(d=d,$fn=48); square([d+1,f],center=true);} }
module wheel_hub(){
  hub_d=16; bore_depth=8.0; fl_t=1.2; fl_d=rim_d+2.6;   // flanges retain tyre
  difference(){
    union(){
      // rim ring (inner dia 53) with groove between flanges
      translate([0,0,0]) difference(){ cylinder(d=rim_d,h=wheel_w); translate([0,0,-eps]) cylinder(d=rim_d-6,h=wheel_w+1);} 
      for(zz=[0, wheel_w-fl_t]) translate([0,0,zz]) difference(){ cylinder(d=fl_d,h=fl_t); translate([0,0,-eps]) cylinder(d=rim_d-6,h=fl_t+1);}
      // web disc + 6 spokes pockets
      translate([0,0,wheel_w-4]) difference(){ cylinder(d=rim_d-5,h=4); // web on OUTER face
        for(a=[0:60:359]) rotate(a+30) translate([13.5,0,-1]) cylinder(d=9,h=6,$fn=24); }
      // decorative hub cap ring
      translate([0,0,wheel_w-4]) cylinder(d=hub_d+4,h=4);
      cylinder(d=hub_d,h=wheel_w);              // hub boss
    }
    translate([0,0,-eps]) linear_extrude(bore_depth) dd2d();
  }
}
wheel_hub();
