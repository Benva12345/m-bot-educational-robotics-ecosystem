include <rover_params.scad>
use <../lib.scad>
// Solar-panel battery door (replaces engine_cover). 2x M3x12, tool needed. Print flat, cells up.
module panel2d(){ union(){ rr2(-pan_hw,pan_y0,pan_hw,pan_y1,4); rr2(-pan_wing_hw,pan_y0,pan_wing_hw,pan_wing_y1,4); } }
module rover_solar(){
  difference(){
    union(){
      translate([0,0,hood_top]) linear_extrude(pan_t) panel2d();
      // embossed cells 0.6 high, clipped 2 mm inside the outline and kept off the screw heads
      translate([0,0,hood_top+pan_t-eps]) linear_extrude(0.6) difference(){
        intersection(){ offset(r=-2) panel2d();
          for(i=[-6:5], j=[0:6]) translate([i*7.6+0.6, pan_y0+2+j*11.2]) square([6.4,10]); }
        for(p=cov_pts) translate(p) circle(d=10);
      }
    }
    for(p=cov_pts) translate([p[0],p[1],hood_top-1]) {
      cylinder(d=m3_clear,h=pan_t+3);
      translate([0,0,1+1.2]) cylinder(d=m3_head_d+0.6,h=4);   // counterbore leaves a 1.2 mm seat
    }
  }
}
rover_solar();
