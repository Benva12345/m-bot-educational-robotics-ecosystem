// Assembly + exploded view. Render:  openscad -D 'explode=0' assembly.scad   (explode>0 => exploded; 1 = full)
include <params.scad>
use <chassis.scad> use <engine_cover.scad> use <wheel_hub.scad> use <tyre.scad> use <caster_cap.scad>
use <top_shell.scad> use <face.scad> use <blade.scad> use <motor_clamp.scad> use <button_plunger.scad>
explode = 0;       // 0..1
ghosts  = true;    // show purchased parts (motors, PCB, battery, sensors, ball)
cut     = false;   // cutaway: hide shell+face to show internals
function e(dz,dy=0,dx=0) = [dx*explode, dy*explode, dz*explode];
module motor_ghost(sx){ color("gold") translate([sx>0?mot_x0:-mot_x1, mot_y0, mot_z0]) cube([tt_w,tt_len,tt_h]);
  color("silver") translate([sx>0?mot_x0-tt_shaft_len:-mot_x1-tt_shaft_len,axle_y,axle_z]) rotate([0,90,0]) cylinder(d=tt_shaft_d,h=tt_w+2*tt_shaft_len);}
module wheel_asm(sx){
  translate([sx*wheel_in_x,axle_y,axle_z]) translate(e(0,0,sx*40)) rotate([0,sx>0?90:-90,0]) { color("orangered") wheel_hub();
    translate([0,0,1.2+tol_fit]) translate([0,0,0]) color("dimgray") tyre(); }
}
// chassis
color("khaki") chassis();
color("tan") translate([0,caster_y,0]) translate(e(-30)) caster_cap();
if(ghosts){ color("silver") translate([0,caster_y,ball_r]) translate(e(-18)) sphere(d=ball_d);
  for(sx=[-1,1]) motor_ghost(sx);
  color("seagreen") translate([pcb_x0,pcb_y0,pcb_z0]) translate(e(25)) cube([pcb_w,pcb_l,pcb_t]);
  color("dimgray") translate([-aa_w/2,aa_y0,seat_z]) translate(e(25)) cube([aa_w,aa_l,aa_h]);   // 4xAA box (ghost)
  color("blue",0.8) translate([-us_w/2,nose_y1-front_t-(us_tr_len-front_t+0.5)-us_t,plate_z1+us_cz-us_h/2]) translate(e(0,-20)) cube([us_w,us_t,us_h]);
  for(sx=[-1,1]) color("darkred") translate([sx>0?3.5:-35.5,ir_y0,plate_z1]) cube([ir_l,ir_w,ir_t+0.1]);
}
for(sx=[-1,1]) color("orange") translate([sx*clamp_x_in,clamp_y,mot_z1+0.3]) translate(e(35)) mirror([sx>0?0:1,0,0]) motor_clamp();
wheel_asm(1); wheel_asm(-1);
if(!cut){
  color("limegreen") translate(e(60)) top_shell();
  color("lightgreen") translate(e(100)) engine_cover();
  color("limegreen") translate(e(15,45)) face();
  color("yellow") translate(e(0,80)) blade();
  b=[pcb_x0+btn_xy[0], pcb_y0+btn_xy[1]];
  color("white") translate([b[0],b[1],pcb_z0+pcb_t+1.5]) translate(e(80)) button_plunger();
}
