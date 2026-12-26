include <arm_params.scad>
use <../lib.scad>
// Fixed part: back plate (tractor blade / rover bumper screws, 2x M3x12), servo cradle, idle pivot wall, cam tongue.
// Print as modelled (bottom face on the bed), no supports.
module arm_frame(){
  y0 = nose_y1; yc = body_y0 + sv_l/2; h_top = Zp + sv_w/2;
  difference(){
    union(){
      // back plate: low in the middle (below the eyes), ears up to the two screws
      translate([-37,y0,floor_z]) cube([74,back_t,19.5-floor_z]);
      for(sx=[-1,1]) translate([sx*blade_x,y0,19]) rotate([-90,0,0]) cylinder(d=10,h=back_t);
      for(sx=[-1,1]) translate([sx*blade_x-5,y0,19]) cube([10,back_t,plate_z1+blade_z-19]);
      for(sx=[-1,1]) translate([sx*blade_x,y0,plate_z1+blade_z]) rotate([-90,0,0]) cylinder(d=10,h=back_t);
      // floor under the servo
      translate([body_x0,y0+back_t-eps,floor_z]) cube([sv_tab_s,body_y0+sv_l+5-y0-back_t,Zp-sv_w/2-0.2-floor_z]);
      // rear and front tab walls (screws along X, from the horn side)
      translate([body_x0,y0+back_t-eps,floor_z]) cube([sv_tab_s,body_y0-0.2-y0-back_t,h_top-floor_z]);
      translate([body_x0,body_y0+sv_l+0.2,floor_z]) cube([sv_tab_s,5.3,h_top-floor_z]);
      // idle pivot wall
      translate([yoke_in_l+0.3,Yp-7.5,floor_z]) cube([body_x0-yoke_in_l-0.3,18,h_top-floor_z]);
      // cam tongue + wedge
      translate([-9,body_y0+sv_l,floor_z]) cube([18,tongue_y1-body_y0-sv_l,cam_z0-0.5-floor_z]);
      translate([0,tongue_y1,0]) rotate([90,0,0]) linear_extrude(tongue_y1-(Yp+R_p+6))
        polygon([[-cam_w0,cam_z0-0.51],[cam_w0,cam_z0-0.51],[cam_w0,cam_z0],[cam_wtop,cam_ztop],[-cam_wtop,cam_ztop],[-cam_w0,cam_z0]]);
    }
    for(sx=[-1,1]) translate([sx*blade_x,y0-1,plate_z1+blade_z]) rotate([-90,0,0]) cylinder(d=m3_clear,h=back_t+2);
    for(dy=[-1,1]) translate([body_x0+sv_tab_s+1,yc+dy*sv_hole_dy/2,Zp]) rotate([0,-90,0]) cylinder(d=1.8,h=9);   // servo screws
    translate([yoke_in_l,Yp,Zp]) rotate([0,90,0]) cylinder(d=m3_tap,h=body_x0-yoke_in_l+1);                        // idle pivot M3x8
    // servo cable: notch in both tab walls + slot through the back plate (matches the knockout in the face)
    translate([body_x0-eps,y0-1,11]) cube([9,body_y0-y0+1,6]);
    translate([body_x0-eps,body_y0+sv_l,11]) cube([9,7,6]);
  }
}
arm_frame();
