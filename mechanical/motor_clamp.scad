include <lib.scad>
// Clamp bar over a TT motor; mirrored for the other side (print 2, one pre-mirrored not needed: symmetric part).
module motor_clamp(){
  L = clamp_x_out-clamp_x_in;
  difference(){
    hull(){ for(x=[0,L]) translate([x,0,0]) cylinder(d=6.5,h=clamp_t); translate([3.25,-5,0]) cube([L-6.5,10,clamp_t]); }
    for(x=[0,L]) translate([x,0,-eps]) { cylinder(d=m3_clear,h=clamp_t+1); }
    for(x=[0,L]) translate([x,0,clamp_t-m3_head_h]) cylinder(d=m3_head_d+0.6,h=m3_head_h+1);
  }
}
motor_clamp();
