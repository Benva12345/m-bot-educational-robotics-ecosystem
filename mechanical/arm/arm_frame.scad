include <arm_params.scad>
use <../lib.scad>
// Fixed parts. arm_frame = front plate on the two face screws (M3x12); print back face down.
// arm_cam = wedge that holds the claw open; print as modelled (flat bottom down). arm_deck = servo shelf on the face top;
// print as modelled. None needs supports.
n = 14;
function phi_i(i) = phi_open + (phi_closed-phi_open)*i/n;
function fp(i) = rot_yz(Y_J+rel(nose,phi_i(i))[1], jaw_z0, cam_theta(phi_i(i)));   // bottom inner corner of the follower
function fw(i) = piv_x + rel(nose,phi_i(i))[0] - nose_d/2;                       // cam half width there
module slab(i){ translate([-fw(i), fp(i)[0]-2, fp(i)[1]-0.1]) cube([2*fw(i), 4, 0.1]); }
module arm_frame(){
  y0 = nose_y1;
  difference(){
    union(){
      // two uprights beside the eyes + low crossbar under them + top flange that carries the deck
      for(sx=[-1,1]) translate([sx>0?25.2:-37,y0,8]) cube([11.8,plate_t_f,shelf_z-8]);
      translate([-25.5,y0,8]) cube([51,plate_t_f,11]);
      for(sx=[-1,1]) translate([sx>0?25.2:-37,y0,shelf_z-7]) cube([11.8,6,7]);
    }
    for(sx=[-1,1]) translate([sx*blade_x,y0-1,plate_z1+blade_z]) rotate([-90,0,0]) cylinder(d=m3_clear,h=plate_t_f+2);
    for(sx=[-1,1]) translate([sx*30.5,y0+3,shelf_z-6]) cylinder(d=m3_tap,h=8);               // deck screws (M3x8)
    // cam: 1 mm locating pocket in the front face + one countersunk M3x8 from the back (head flush)
    translate([-4.65,y0+plate_t_f-1,7]) cube([9.3,2,8.15]);
    translate([0,y0,12]) rotate([-90,0,0]) { translate([0,0,-1]) cylinder(d=m3_clear,h=plate_t_f+2); translate([0,0,-eps]) cylinder(d1=6.4,d2=m3_clear,h=1.6); }
    // servo cable: groove in the back face, down the left upright and across to the knockout in the face
    translate([-29.2,y0-1,11.5]) cube([4,2.8,shelf_z]);
    translate([-29.2,y0-1,11.5]) cube([25.7,2.8,4]);
  }
}
module arm_cam(){
  y0 = nose_y1 + plate_t_f;
  difference(){
    union(){
      translate([-4.5,y0-1,8]) cube([9,7,7]);
      translate([-4.5,y0,8]) cube([9,fp(0)[0]+2-y0,2]);
      hull(){ translate([-fw(0),fp(0)[0]-2,9.9]) cube([2*fw(0),4,0.1]); slab(0); }
      for(i=[0:n-1]) hull(){ slab(i); slab(i+1); }
    }
    translate([0,y0-2.5,12]) rotate([-90,0,0]) cylinder(d=m3_tap,h=8.5);
  }
}
module arm_deck(){
  y0 = nose_y1; yc = body_y0 + sv_l/2; z_top = Zp + sv_w/2;
  difference(){
    union(){
      translate([-arm_in+0.3,nose_y0+1,shelf_z]) cube([arm_in-0.3+body_x0+sv_tab_s,y0+6-nose_y0-1,1.7]);
      translate([17,y0+6-eps,shelf_z]) cube([body_x0+sv_tab_s-17,body_y0+sv_l+5.2-y0-6,1.7]);
      translate([17,y0,shelf_z]) cube([20,6,1.7]);
      // servo tab walls (servo screws along X, from the arm side)
      translate([17,nose_y0+1,shelf_z]) cube([body_x0+sv_tab_s-17,body_y0-0.2-nose_y0-1,z_top-shelf_z]);
      translate([17,body_y0+sv_l+0.2,shelf_z]) cube([body_x0+sv_tab_s-17,5,z_top-shelf_z]);
      // idle pivot wall
      translate([-arm_in+0.3,Yp-8,shelf_z]) cube([4,16,Zp+7-shelf_z]);
    }
    for(dy=[-1,1]) translate([body_x0+sv_tab_s+1,yc+dy*sv_hole_dy/2,Zp]) rotate([0,-90,0]) cylinder(d=1.8,h=8);
    translate([-arm_in-1,Yp,Zp]) rotate([0,90,0]) cylinder(d=m3_tap,h=7);                      // idle pivot M3x8
    for(sx=[-1,1]) translate([sx*30.5,y0+3,shelf_z-1]) cylinder(d=m3_clear,h=5);
    translate([-29.2,y0-2,shelf_z-1]) cube([4,4.8,5]);                                         // cable drop
    // alignment pin holes: a paper clip through the hole in the left arm hub goes into one of these at pos 0 / pos 100
    for(a=[-51,24]) translate([-arm_in+0.2,Yp,Zp]) rotate([a,0,0]) translate([0,5,0]) rotate([0,90,0]) cylinder(d=2.2,h=2.6,$fn=20);
  }
}
arm_frame(); arm_cam(); arm_deck();
