include <rover_params.scad>
use <../lib.scad>
// Decorative "rocker" side panel with a dummy rear wheel, screwed from outside (2x M3x8).
// Drawn for the RIGHT side in the Y-Z plane; mirror for the left. Print flat, relief up.
module beam(a,b,d=7){ hull(){ translate(a) circle(d=d); translate(b) circle(d=d); } }
module side2d(){
  union(){
    beam([14,30],[50,30],10);
    beam([14,30],[22,22],9);                        // to dummy wheel
    beam([50,30],[68,22],8); beam([50,30],[36,42],7); beam([36,42],[14,30],7);
    translate([22,22]) circle(r=13);                // dummy wheel
    translate([68,22]) circle(r=4.5);
  }
}
// local: x = robot Y, y = robot z, z = thickness
module side_flat(){
  difference(){
    union(){
      linear_extrude(side_t) side2d();
      translate([22,22,side_t-eps]) difference(){ cylinder(r=13,h=1.2); translate([0,0,-1]) cylinder(r=9.5,h=4); }
      for(a=[0:45:359]) translate([22,22,side_t-eps]) rotate(a) translate([0,-1,0]) cube([10,2,0.8]);
      translate([22,22,side_t-eps]) cylinder(r=3.5,h=1.6);
      for(p=[[68,22],[36,42]]) translate([p[0],p[1],side_t-eps]) cylinder(d1=6,d2=4,h=1.2);
    }
    for(p=side_pts) translate([p[0],p[1],-1]) { cylinder(d=m3_clear,h=10); translate([0,0,1+1.3]) cylinder(d=m3_head_d+0.6,h=8); }
  }
}
module rover_side(sx=1){
  if(sx>0) translate([body_hw_rear+0.7,0,0]) multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0]]) side_flat();
  else mirror([1,0,0]) rover_side(1);
}
rover_side(1);
