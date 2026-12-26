include <arm_params.scad>
// TPU 95A serpentine spring between the two hook screws. Free centre distance 36 mm (installed 44..50 mm).
// A small rubber band looped over the two screw heads is the fallback.
sp_free = 36; sp_w = 1.35; sp_t = 2; sp_a = 3.5;
module seg(a,b){ hull(){ translate(a) circle(d=sp_w,$fn=16); translate(b) circle(d=sp_w,$fn=16); } }
module arm_spring(L=sp_free){
  k = L/sp_free; e = L/2;
  pts = [[-e+3,0],[-9*k,0],[-9*k,sp_a],[-3*k,sp_a],[-3*k,-sp_a],[3*k,-sp_a],[3*k,sp_a],[9*k,sp_a],[9*k,0],[e-3,0]];
  linear_extrude(sp_t) difference(){
    union(){ for(i=[0:len(pts)-2]) seg(pts[i],pts[i+1]); for(x=[-e,e]) translate([x,0]) circle(d=6.6,$fn=32); }
    for(x=[-e,e]) translate([x,0]) circle(d=3.4,$fn=24);
  }
}
arm_spring();
