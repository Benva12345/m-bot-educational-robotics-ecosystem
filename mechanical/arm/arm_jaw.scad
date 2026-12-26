include <arm_params.scad>
// Claw jaw. Local: pivot at origin, +Y forward, z absolute (pos 0). RIGHT jaw; left = mirror([1,0,0]).
// Print upside-down (flat top on the bed), no supports: cam pin and grip pad point up.
module cap(a,b,d){ hull(){ translate(a) circle(d=d,$fn=32); translate(b) circle(d=d,$fn=32); } }
module jaw2d(){
  circle(d=10,$fn=32);
  cap([0,0],hook,7);
  cap([0,0],pin,5.5);
  cap(pin,[-11.9,pin[1]],4);                       // nose: the two jaws meet here (closed stop)
  cap([0,0],[5,20],7); cap([5,20],[-1.5,33],6);
  cap([-1.5,28],[-1.5,40],4);                      // pad top
}
module arm_jaw(){
  difference(){
    union(){
      translate([0,0,jaw_z0]) linear_extrude(jaw_z1-jaw_z0) jaw2d();
      translate([0,0,pad_z0]) linear_extrude(jaw_z1-pad_z0) cap([-1.5,28],[-1.5,40],4);      // grip pad, rounded ends
      for(y=[30,34,38]) translate([-3.5,y,pad_z0+1]) cylinder(d=1.2,h=jaw_z0-pad_z0-1,$fn=12);  // grip ribs (0.6 proud)
      translate([pin[0],pin[1],pin_z0]) cylinder(d=pin_d,h=jaw_z0-pin_z0+eps,$fn=32);        // cam follower
    }
    translate([0,0,jaw_z0-1]) cylinder(d=m3_clear,h=8,$fn=24);                               // pivot
    translate([hook[0],hook[1],jaw_z0-1]) cylinder(d=m3_tap,h=8,$fn=24);                     // spring hook screw
  }
}
arm_jaw();
