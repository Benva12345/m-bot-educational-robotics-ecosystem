include <../rover_params.scad>
use <../../chassis.scad> use <../../caster_cap.scad> use <../../motor_clamp.scad> use <../../button_plunger.scad>
use <../rover_body.scad> use <../rover_solar.scad> use <../rover_mast.scad> use <../rover_head.scad> use <../rover_face.scad>
use <../rover_bumper.scad> use <../rover_wheel_hub.scad> use <../rover_tyre.scad> use <../rover_side.scad>
a = ""; b = "";
module obj(n){
  if(n=="chassis") chassis();
  else if(n=="body") rover_body();
  else if(n=="solar") rover_solar();
  else if(n=="mast") rover_mast();
  else if(n=="head") rover_head_final();
  else if(n=="face") rover_face();
  else if(n=="bumper") rover_bumper();
  else if(n=="sideR") rover_side(1);
  else if(n=="sideL") rover_side(-1);
  else if(n=="wheelR") translate([wheel_in_x,axle_y,axle_z]) rotate([0,90,0]) { rover_wheel_hub(); translate([0,0,1.2+tol_fit]) rover_tyre(); }
  else if(n=="wheelL") translate([-wheel_in_x,axle_y,axle_z]) rotate([0,-90,0]) { rover_wheel_hub(); translate([0,0,1.2+tol_fit]) rover_tyre(); }
  else if(n=="clampR") translate([clamp_x_in,clamp_y,mot_z1+0.3]) motor_clamp();
  else if(n=="cap") translate([0,caster_y,0]) caster_cap();
  else if(n=="plunger") translate([pcb2g(btn_xy)[0],pcb2g(btn_xy)[1],pcb_z0+pcb_t+1.5]) button_plunger();
  else if(n=="motorR") translate([mot_x0,mot_y0,mot_z0]) cube([tt_w,tt_len,tt_h]);
  else if(n=="pcb") translate([pcb_x0,pcb_y0,pcb_z0]) cube([pcb_w,pcb_l,pcb_t+pcb_comp_h]);
  else if(n=="aa") translate([-aa_w/2,aa_y0,seat_z]) cube([aa_w,aa_l,aa_h]);
  else if(n=="us") translate([-us_w/2,nose_y1-front_t-(us_tr_len-front_t+0.5)-us_t-12,plate_z1+us_cz-us_h/2]) cube([us_w,us_t+12,us_h]);
  else if(n=="ustr") for(sx=[-1,1]) translate([sx*us_tr_dx,nose_y1-us_tr_len+0.5,plate_z1+us_cz]) rotate([-90,0,0]) cylinder(d=us_tr_d,h=us_tr_len);
}
intersection(){ obj(a); obj(b); }
