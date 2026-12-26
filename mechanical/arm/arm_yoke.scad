include <arm_params.scad>
use <../lib.scad>
// Lift arm: two side plates + jaw carrier, one print, modelled at pos 0. Right plate takes the horn (recess inside),
// left plate turns on an M3x8. Print standing on the carrier front face, no supports.
c0 = Y_J - 3; c1 = Y_J + 3;
module side2d(){ difference(){
  hull(){ circle(r=7); translate([c0-Yp,car_z0-Zp]) square([c1-c0,car_z1-car_z0]); }
  // lightening slot along the arm
  hull(){ for(f=[0.3,0.72]) translate(f*[c0+4-Yp,(car_z0+car_z1)/2-Zp]) circle(r=f<0.5?3.6:2.2); }
} }
module side(x0){ translate([x0,Yp,Zp]) multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0]]) linear_extrude(arm_t) side2d(); }
module arm_yoke(){
  xo = arm_in + arm_t;
  difference(){
    union(){
      side(arm_in); side(-xo);
      translate([-xo,c0,car_z0]) cube([2*xo,c1-c0,car_z1-car_z0]);
      for(sx=[-1,1]) hull(){ for(p=[[anchor[0],Y_J+anchor[1]],[arm_in+1,Y_J+anchor[1]],[anchor[0],c0+1],[arm_in+1,c0+1]])
        translate([sx*p[0],p[1],car_z0]) cylinder(r=3.2,h=car_z1-car_z0); }
    }
    for(sx=[-1,1]) { translate([sx*piv_x,Y_J,car_z0-1]) cylinder(d=m3_tap,h=8);
                     translate([sx*anchor[0],Y_J+anchor[1],car_z0-1]) cylinder(d=m3_tap,h=8); }
    for(x=[-6,6]) translate([x,(c0+c1)/2,car_z0-1]) cylinder(d=5,h=8);                       // lightening
    translate([-xo-1,Yp,Zp]) rotate([0,90,0]) cylinder(d=m3_clear,h=arm_t+2);                 // idle pivot
    translate([horn_face_x-eps,Yp,Zp]) multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0]]) rotate(-51) linear_extrude(horn_t)
      hull(){ circle(d=7.6); translate([horn_len,0]) circle(d=4.6); }                        // horn recess, along the arm
    translate([horn_face_x-1,Yp,Zp]) rotate([0,90,0]) cylinder(d=5.5,h=arm_t+2);
    for(r=[9,14]) translate([horn_face_x-1,Yp,Zp]) rotate([-51,0,0]) translate([0,r,0]) rotate([0,90,0]) cylinder(d=1.6,h=arm_t+0.5);
    // alignment pin hole in the left hub (lines up with the pos 0 hole in the idle wall)
    translate([-xo-1,Yp,Zp]) rotate([-51,0,0]) translate([0,5,0]) rotate([0,90,0]) cylinder(d=2.2,h=arm_t+2,$fn=20);
  }
}
arm_yoke();
