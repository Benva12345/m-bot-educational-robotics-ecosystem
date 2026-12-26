// Arm on the tractor or the rover. Examples:
//   openscad -D 'body="rover"' -D pos=100 -D obj=40 assembly_arm.scad
include <arm_params.scad>
use <arm_frame.scad> use <arm_yoke.scad> use <arm_jaw.scad> use <arm_spring.scad> use <mars_rock.scad>
use <../chassis.scad> use <../caster_cap.scad> use <../top_shell.scad> use <../engine_cover.scad> use <../face.scad>
use <../wheel_hub.scad> use <../tyre.scad> use <../button_plunger.scad>
use <../rover/rover_body.scad> use <../rover/rover_solar.scad> use <../rover/rover_mast.scad> use <../rover/rover_head.scad>
use <../rover/rover_face.scad> use <../rover/rover_wheel_hub.scad> use <../rover/rover_tyre.scad> use <../rover/rover_side.scad>

body = "tractor";  // or "rover"
pos = 0;           // 0..100 as in firmware
obj = 0;           // ball diameter held in the claw (0 = none)
rock = false;      // hold the Mars rock instead of a ball (use obj=30)
show_body = true; explode = 0;
th = pos*theta_max/100;
// jaw stop angle for a ball of diameter d (from the pad geometry, numeric table)
function phi_ball(d) = d<=0 ? 0 : lookup(d,[[25,3.4],[30,7.6],[40,16.4],[45,20.8]]);
phi = jaw_phi(th, th>0 ? phi_ball(obj) : 0);
white=[0.93,0.93,0.91]; blue=[0.12,0.27,0.75]; orange=[0.95,0.48,0.08]; dark=[0.22,0.23,0.25]; grey=[0.62,0.65,0.68];
yellow=[0.98,0.75,0.1]; red=[0.8,0.3,0.15];
function e(dz,dy=0,dx=0) = [dx*explode,dy*explode,dz*explode];

module robot(){
  color(grey) chassis(); color(grey) translate([0,caster_y,0]) caster_cap();
  b=pcb2g(btn_xy);
  if(body=="tractor"){
    color(yellow) top_shell(); color(dark) engine_cover(); color(yellow) face();
    color("white") translate([b[0],b[1],pcb_z0+pcb_t+1.5]) button_plunger();
  } else {
    color(white) rover_body(); color(blue) rover_solar(); color(orange) rover_face();
    color([0.85,0.93,0.95]) { rover_mast(); rover_head_final(); }
    for(sx=[-1,1]) color(orange) rover_side(sx);
    color(orange) translate([b[0],b[1],pcb_z0+pcb_t+1.5]) button_plunger();
  }
  for(sx=[-1,1]) translate([sx*wheel_in_x,axle_y,axle_z]) rotate([0,sx*90,0]) {
    color(body=="rover"?grey:yellow) { if(body=="rover") rover_wheel_hub(); else wheel_hub(); }
    color(dark) translate([0,0,1.2+tol_fit]) { if(body=="rover") rover_tyre(); else tyre(); } }
  for(sx=[-1,1]) translate([sx*us_tr_dx,nose_y1-us_tr_len+0.5,plate_z1+us_cz]) rotate([-90,0,0]) {
    color("silver") cylinder(d=us_tr_d,h=us_tr_len); color("black") translate([0,0,us_tr_len]) cylinder(d=11,h=0.2); }
}
module lift(){ translate([0,Yp,Zp]) rotate([th,0,0]) translate([0,-Yp,-Zp]) children(); }
module servo(){
  yc=body_y0+sv_l/2;
  color([0.15,0.3,0.8]) { translate([body_x0,body_y0,Zp-sv_w/2]) cube([sv_h,sv_l,sv_w]);
    translate([body_x0+sv_tab_s,yc-sv_tab_span/2,Zp-sv_w/2]) cube([sv_tab_t,sv_tab_span,sv_w]);
    translate([body_x0+sv_h-eps,Yp,Zp]) rotate([0,90,0]) cylinder(d=11,h=4); }
  color("white") translate([body_x0+sv_h+4-eps,Yp,Zp]) rotate([0,90,0]) cylinder(d=4.8,h=sv_tab_s+sv_spline_above_tab-sv_h-4);
}
module claw(){
  color(orange) translate(e(25,20)) arm_jaw_pair();
  hx = piv_x + rel(hook,phi)[0]; hy = rel(hook,phi)[1];
  color("limegreen") translate([0,Yp+R_p+hy,jaw_z1+0.1]) translate(e(55,20)) arm_spring(2*hx);
}
module arm_jaw_pair(){
  for(sx=[-1,1]) mirror([sx<0?1:0,0,0]) translate([piv_x,Yp+R_p,0]) rotate([0,0,-phi]) arm_jaw();
}
module arm_module(){
  color(dark) translate(e(0,45)) arm_frame();
  translate(e(40,45)) servo();
  lift() { color(grey) translate(e(70,45)) arm_yoke(); translate(e(70,45)) claw(); }
}
if(show_body) robot();
arm_module();
if(obj>0) lift() color(red) translate([0,Yp+R_p+obj_y,rock?0:obj/2]) { if(rock) mars_rock(); else sphere(d=obj,$fn=48); }
