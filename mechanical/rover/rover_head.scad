include <rover_params.scad>
use <../lib.scad>
// Camera head (natural PETG so the LED makes the "eyes" glow). 1x M3x8 from the back into the mast spigot.
// Print on its back face. Local = robot frame.
module rover_head(){
  mx=mast_xy[0]; my=mast_xy[1]; z0=mast_top; wt=2;
  y0=my-head_d/2; y1=my+head_d/2;
  difference(){
    union(){
      // body: rounded in the front view (X-Z), flat back and front
      translate([mx,y1,z0]) rotate([90,0,0]) linear_extrude(head_d) rr2(-head_w/2,0,head_w/2,head_h,4);
      // lens rings
      for(sx=[-1,1]) translate([mx+sx*9,y1-eps,z0+head_h/2]) rotate([-90,0,0]) cylinder(d1=13,d2=11.4,h=1.8);
    }
    // glow cavity
    translate([mx,y1-wt,z0+wt]) rotate([90,0,0]) linear_extrude(head_d-2*wt) rr2(-head_w/2+wt,0,head_w/2-wt,head_h-2*wt,3);
    // thin lens windows: 0.8 mm skin left
    for(sx=[-1,1]) translate([mx+sx*9,y1-wt-eps,z0+head_h/2]) rotate([-90,0,0]) cylinder(d=8,h=wt+1.8-0.8);
    for(sx=[-1,1]) translate([mx+sx*9,y1+1.2,z0+head_h/2]) rotate([-90,0,0]) difference(){ cylinder(d=8,h=1); translate([0,0,-1]) cylinder(d=5,h=3); }
  }
  // spigot socket: block grown from the back wall (no overhang when printed on the back)
  difference(){
    translate([mx-6.5,y0+wt-eps,z0+wt-eps]) cube([13,my+6-(y0+wt),spig_h-wt+1.5]);
    translate([mx,my,z0]) cylinder(d=mast_bore,h=spig_h+5);
  }
}
// bottom wall opening and back-wall screw hole
module rover_head_final(){
  mx=mast_xy[0]; my=mast_xy[1];
  difference(){
    rover_head();
    translate([mx,my,mast_top-1]) intersection(){
      cylinder(d=spig_d+0.3,h=spig_h+1.4); translate([-spig_d,-spig_d/2-0.15,0]) cube([2*spig_d,spig_d-1+0.3,spig_h+1.4]); }
    translate([mx,my,mast_top+spig_h/2]) rotate([90,0,0]) cylinder(d=m3_tap,h=head_d/2+1);       // pilot: socket block + spigot
    translate([mx,my-head_d/2+2.1,mast_top+spig_h/2]) rotate([90,0,0]) cylinder(d=m3_clear,h=4);  // clearance through the 2 mm back wall
  }
}
rover_head_final();
