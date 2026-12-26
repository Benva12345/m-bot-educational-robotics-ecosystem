include <arm_params.scad>
// Claw finger (rigid). Local: pivot at origin, +Y forward, z absolute at pos 0. RIGHT; left = mirror([1,0,0]).
// Drawn in the CLOSED-CENTRE position. Print upside down (flat top on the bed), no supports.
module cap(a,b,d){ hull(){ translate(a) circle(d=d,$fn=32); translate(b) circle(d=d,$fn=32); } }
module jaw2d(){
  circle(d=10,$fn=32);
  cap([0,0],nose,nose_d);                       // cam follower
  cap([0,0],tail,6);                            // spring hook tail
  cap([0,0],[5,18],6.5); cap([5,18],[-7,28],6.5); cap([-7,28],posts[1],6);
}
module arm_jaw(){
  difference(){
    union(){
      translate([0,0,jaw_z0]) linear_extrude(jaw_z1-jaw_z0) jaw2d();
      for(p=posts) translate([p[0],p[1],pad_z0+2.5]) cylinder(d=3.5,h=jaw_z0-pad_z0-2.5+eps,$fn=24);
    }
    translate([0,0,jaw_z0-1]) cylinder(d=m3_clear,h=8,$fn=24);
    translate([tail[0],tail[1],jaw_z0-1]) cylinder(d=m3_tap,h=8,$fn=24);
  }
}
arm_jaw();
