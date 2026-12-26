// Rover assembly in the colour plan. openscad -D explode=1 for the exploded view.
include <rover_params.scad>
use <../chassis.scad> use <../caster_cap.scad> use <../motor_clamp.scad> use <../button_plunger.scad>
use <rover_body.scad> use <rover_solar.scad> use <rover_mast.scad> use <rover_head.scad> use <rover_face.scad>
use <rover_bumper.scad> use <rover_wheel_hub.scad> use <rover_tyre.scad> use <rover_side.scad>
explode = 0; ghosts = true;
function e(dz,dy=0,dx=0) = [dx*explode, dy*explode, dz*explode];
white=[0.93,0.93,0.91]; blue=[0.12,0.27,0.75]; orange=[0.95,0.48,0.08]; dark=[0.22,0.23,0.25]; grey=[0.62,0.65,0.68]; nat=[0.85,0.93,0.95];
color(grey) chassis();
color(grey) translate([0,caster_y,0]) translate(e(-30)) caster_cap();
if(ghosts){
  color("silver") translate([0,caster_y,ball_r]) translate(e(-18)) sphere(d=ball_d);
  for(sx=[-1,1]) { color("gold") translate([sx>0?mot_x0:-mot_x1,mot_y0,mot_z0]) cube([tt_w,tt_len,tt_h]);
    color("silver") translate([sx>0?mot_x0-tt_shaft_len:-mot_x1-tt_shaft_len,axle_y,axle_z]) rotate([0,90,0]) cylinder(d=tt_shaft_d,h=tt_w+2*tt_shaft_len); }
  color("seagreen") translate([pcb_x0,pcb_y0,pcb_z0]) translate(e(25)) cube([pcb_w,pcb_l,pcb_t]);
  color("dimgray") translate([-aa_w/2,aa_y0,seat_z]) translate(e(45)) cube([aa_w,aa_l,aa_h]);
}
// HC-SR04P transducers (always shown: they are the robot's eyes)
for(sx=[-1,1]) translate([sx*us_tr_dx,nose_y1-us_tr_len+0.5,plate_z1+us_cz]) translate(e(15,45)) rotate([-90,0,0]) { color("silver") cylinder(d=us_tr_d,h=us_tr_len); color("black") translate([0,0,us_tr_len]) cylinder(d=11,h=0.2); }
for(sx=[-1,1]) {
  color(grey) translate([sx*clamp_x_in,clamp_y,mot_z1+0.3]) translate(e(35)) mirror([sx>0?0:1,0,0]) motor_clamp();
  translate([sx*wheel_in_x,axle_y,axle_z]) translate(e(0,0,sx*40)) rotate([0,sx>0?90:-90,0]) {
    color(grey) rover_wheel_hub();
    color(dark) translate([0,0,1.2+tol_fit]) translate(e(sx*0+18)) rover_tyre(); }
  color(orange) translate(e(30,-20,sx*60)) rover_side(sx);
}
color(white) translate(e(80)) rover_body();
color(blue) translate(e(130)) rover_solar();
color(nat) translate(e(105,-12)) rover_mast();
color(nat) translate(e(175,-12)) rover_head();
color(orange) translate(e(15,45)) rover_face();
color(orange) translate(e(0,80)) rover_bumper();
b=pcb2g(btn_xy);
color(orange) translate([b[0],b[1],pcb_z0+pcb_t+1.5]) translate(e(110)) button_plunger();
