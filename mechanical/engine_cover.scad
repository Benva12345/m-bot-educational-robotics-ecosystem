include <lib.scad>
// Engine cover = battery door. Sits on the hood roof (z hood_top .. hood_top+cov_t), 2x M3x12 from the top into roof bosses.
// Print flat (top side down). Local = robot frame (z = hood_top at underside).
module engine_cover(){
  difference(){
    translate([0,0,hood_top]) linear_extrude(cov_t) rr2(-cov_hw,cov_y0,cov_hw,cov_y1,5);
    for(p=cov_pts) translate([p[0],p[1],hood_top-1]) { cylinder(d=m3_clear,h=cov_t+2);
        translate([0,0,cov_t+1-m3_head_h-0.3+0.0]) cylinder(d=m3_head_d+0.6,h=m3_head_h+1); }
  }
  // decorative grille ribs on top (0.8 high), keep clear of the screw holes
  for(i=[0:4]) translate([-20,76+i*9,hood_top+cov_t-eps]) cube([40,3,0.8]);
}
engine_cover();
