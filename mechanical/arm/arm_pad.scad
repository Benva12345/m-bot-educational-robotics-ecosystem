include <arm_params.scad>
// Compliant TPU 95A grip pad (RIGHT finger; left = mirror). A 1.6 mm bowed skin with an air gap behind it wraps round
// objects; a 3 mm lip at the bottom gets under balls. Pushes onto the two finger posts. Print as modelled.
module cap(a,b,d){ hull(){ translate(a) circle(d=d,$fn=32); translate(b) circle(d=d,$fn=32); } }
module arm_pad(){
  difference(){
    union(){
      translate([0,0,pad_z0]) linear_extrude(pad_z1-pad_z0) difference(){
        union(){ cap([-12,26],[-12,41.5],4); cap([-8.2,26.5],[-8.2,40.5],5.4); cap([-12,26],[-8.2,26.5],4); cap([-12,41.5],[-8.2,40.5],4); }
        cap([-11.65,29.5],[-11.65,38],1.5);      // flex gap
      }
      hull(){ translate([-14.1,28,pad_z0]) cube([0.2,12,lip_h]); translate([-17,30,pad_z0]) cube([0.2,8,0.6]); }  // lip
    }
    for(p=posts) translate([p[0],p[1],pad_z0+2]) cylinder(d=3.35,h=pad_z1,$fn=24);
  }
}
arm_pad();
