// Arm rev 2 on the tractor or the rover. Example:
//   openscad -D 'body="rover"' -D pos=100 -D obj=40 assembly_arm.scad
include <arm_params.scad>
use <arm_frame.scad> use <arm_yoke.scad> use <arm_jaw.scad> use <arm_pad.scad>
use <../chassis.scad> use <../caster_cap.scad> use <../top_shell.scad> use <../engine_cover.scad> use <../face.scad>
use <../wheel_hub.scad> use <../tyre.scad> use <../button_plunger.scad>
use <../rover/rover_body.scad> use <../rover/rover_solar.scad> use <../rover/rover_mast.scad> use <../rover/rover_head.scad>
use <../rover/rover_face.scad> use <../rover/rover_wheel_hub.scad> use <../rover/rover_tyre.scad> use <../rover/rover_side.scad>

body = "tractor";   // or "rover"
pos = 0;            // 0..100 as in firmware
obj = 0;            // ball diameter (0 = none)
show_body = true; explode = 0; cones = false;
th = pos*theta_max/100;
// values computed by tools/sim.py (jaw contact angle and arm angle at grab)
function phi_ball(d) = lookup(d,[[20,16.9],[25,21.4],[30,25.4],[40,32.3],[45,35.2]]);
function th_grab(d) = lookup(d,[[20,8.0],[25,6.7],[30,5.5],[40,3.5],[45,2.6]]);
cam_table = [for(i=[0:22]) let(p=phi_open+(phi_closed-phi_open)*i/22) [cam_theta(p), p]];
phic = th >= theta_e ? phi_closed : lookup(th, cam_table);
phi = (obj>0 && th>=th_grab(obj)) ? max(phic, phi_ball(obj)) : phic;
white=[0.93,0.93,0.91]; blue=[0.12,0.27,0.75]; orange=[0.95,0.48,0.08]; dark=[0.22,0.23,0.25]; grey=[0.62,0.65,0.68];
yellow=[0.98,0.75,0.1]; red=[0.85,0.2,0.15]; green=[0.2,0.75,0.3]; teal=[0.1,0.65,0.7];
function e(dz,dy=0,dx=0) = [dx*explode,dy*explode,dz*explode];
module robot(){
  color(grey) chassis(); color(grey) translate([0,caster_y,0]) caster_cap();
  b=pcb2g(btn_xy);
  if(body=="tractor"){
    color(yellow) top_shell(); color(dark) engine_cover(); color(yellow) face();
    color("white") translate([b[0],b[1],pcb_z0+pcb_t+1.5]) button_plunger();
  } else {
    color(white) rover_body(); color(blue) rover_solar(); color(white) rover_face();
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
module lift(a=th){ translate([0,Yp,Zp]) rotate([a,0,0]) translate([0,-Yp,-Zp]) children(); }
module servo(){
  yc=body_y0+sv_l/2;
  color([0.15,0.3,0.8]) { translate([body_x0,body_y0,Zp-sv_w/2]) cube([sv_h,sv_l,sv_w]);
    translate([body_x0+sv_tab_s,yc-sv_tab_span/2,Zp-sv_w/2]) cube([sv_tab_t,sv_tab_span,sv_w]); }
  color("white") translate([body_x0+sv_h-eps,Yp,Zp]) rotate([0,90,0]) cylinder(d=6,h=horn_face_x-body_x0-sv_h);
}
module fingers(){
  for(sx=[-1,1]) translate(e(0,25,sx*25)) mirror([sx<0?1:0,0,0]) translate([piv_x,Y_J,0]) rotate([0,0,-phi]) {
    color(teal) arm_jaw(); color(orange) translate(e(-35)) arm_pad(); }
  if(explode==0) for(sx=[-1,1]) {
    t=rel(tail,phi); a=[sx*(piv_x+t[0]), Y_J+t[1], car_z1+0.8]; b=[sx*anchor[0], Y_J+anchor[1], car_z1+0.8];
    color(sx<0?red:green) for(o=[-2,2]) hull(){ translate(a+[0,o,0]) sphere(d=1.6,$fn=10); translate(b+[0,o,0]) sphere(d=1.6,$fn=10); }
    color("silver") { translate([a[0],a[1],car_z1+1.8]) cylinder(d=5.5,h=2.2,$fn=20);
      translate([b[0],b[1],car_z1+1.8]) cylinder(d=5.5,h=2.2,$fn=20); translate([sx*piv_x,Y_J,car_z1]) cylinder(d=6,h=2.4,$fn=20); } }
}
module arm_module(){
  color(dark) translate(e(0,30)) arm_frame();
  color(grey) translate(e(0,60)) arm_cam();
  color(dark) translate(e(45,30)) arm_deck();
  translate(e(70,30)) servo();
  lift() translate(e(95,45)) { color([0.55,0.58,0.62]) arm_yoke(); fingers(); }
}
if(show_body) robot();
arm_module();
if(obj>0) color(red) {
  if(th>=th_grab(obj)) lift() lift(-th_grab(obj)) translate([0,Y_J+obj_y,obj/2]) sphere(d=obj,$fn=48);
  else translate([0,Y_J+obj_y,obj/2]) sphere(d=obj,$fn=48); }
if(cones) for(sx=[-1,1]) color([0.2,0.7,1,0.28]) translate([sx*us_tr_dx,165.5,plate_z1+us_cz]) rotate([-90,0,0]) cylinder(r1=0.5,r2=110*tan(15),h=110,$fn=48);
