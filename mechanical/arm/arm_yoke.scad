include <arm_params.scad>
use <../lib.scad>
// Lift arm: two side plates + jaw carrier, one print. Modelled at pos 0. Right plate takes the servo horn (recessed, 2 small
// horn screws from inside), left plate turns on an M3x8. Print standing on the carrier front face, no supports.
module side2d(){ hull(){ translate([0,0]) circle(r=6.5); translate([R_p-6,car_z0-Zp]) square([10,car_z1-car_z0]); } }   // Y-Z, axis at origin
module side(x0,t){ translate([x0,Yp,Zp]) multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0]]) linear_extrude(t) side2d(); }
module arm_yoke(){
  xl = yoke_in_l - yoke_t_l; xr = horn_face_x + yoke_t_r;
  difference(){
    union(){
      side(xl,yoke_t_l); side(horn_face_x,yoke_t_r);
      translate([xl,Yp+R_p-6,car_z0]) cube([xr-xl,10,car_z1-car_z0]);
    }
    translate([xl-1,Yp+R_p-10,car_z1]) cube([xr-xl+2,20,20]);          // flat top under the jaws
    // jaw pivot screws (M3x8, tapped)
    for(sx=[-1,1]) translate([sx*piv_x,Yp+R_p,car_z0-1]) cylinder(d=m3_tap,h=8);
    // idle pivot clearance
    translate([xl-1,Yp,Zp]) rotate([0,90,0]) cylinder(d=m3_clear,h=yoke_t_l+2);
    // horn recess (inner face), hub screw access, 2 horn screws
    translate([horn_face_x-eps,Yp,Zp]) multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0]]) linear_extrude(horn_t)
      hull(){ circle(d=7.6); translate([horn_len,0]) circle(d=4.6); }
    translate([horn_face_x-1,Yp,Zp]) rotate([0,90,0]) cylinder(d=5.5,h=yoke_t_r+2);
    for(r=[9,15]) translate([horn_face_x-1,Yp+r,Zp]) rotate([0,90,0]) cylinder(d=1.6,h=yoke_t_r+0.5);
    // screwdriver access to the front servo screw at pos 0
    translate([horn_face_x-1,body_y0+sv_l/2+sv_hole_dy/2,Zp]) rotate([0,90,0]) cylinder(d=4.5,h=yoke_t_r+2);
  }
}
arm_yoke();
