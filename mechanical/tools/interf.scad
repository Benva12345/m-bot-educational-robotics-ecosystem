include <../params.scad>
use <../chassis.scad> use <../battery_lid.scad> use <../wheel_hub.scad> use <../tyre.scad> use <../caster_cap.scad>
use <../top_shell.scad> use <../face.scad> use <../blade.scad> use <../motor_clamp.scad>
pair = "";
module obj(n){
  if(n=="chassis") chassis();
  else if(n=="shell") top_shell();
  else if(n=="face") face();
  else if(n=="blade") blade();
  else if(n=="lid") translate([0,0,lid_z0]) battery_lid();
  else if(n=="cap") translate([0,caster_y,0]) caster_cap();
  else if(n=="wheelR") translate([wheel_in_x,axle_y,axle_z]) rotate([0,90,0]) union(){ wheel_hub(); translate([0,0,1.2+tol_fit]) tyre(); }
  else if(n=="clampR") translate([clamp_x_in,clamp_y,mot_z1+0.3]) motor_clamp();
  else if(n=="motorR") translate([mot_x0,mot_y0,mot_z0]) cube([tt_w,tt_len,tt_h]);
  else if(n=="shaftR") translate([mot_x0-tt_shaft_len,axle_y,axle_z]) rotate([0,90,0]) cylinder(d=tt_shaft_d,h=tt_w+2*tt_shaft_len);
  else if(n=="pcb") translate([pcb_x0,pcb_y0,pcb_z0]) cube([pcb_w,pcb_l,pcb_t+pcb_comp_h]);
  else if(n=="batt") translate([-9.3,bay_y0+1,bay_z0]) cube([18.6,77,18.6]);
  else if(n=="usb") translate([-us_w/2,nose_y1-front_t-(us_tr_len-front_t+0.5)-us_t-12,plate_z1+us_cz-us_h/2]) cube([us_w,us_t+12,us_h]);
  else if(n=="ir") for(sx=[-1,1]) translate([sx>0?3.5:-35.5,ir_y0,plate_z1]) cube([ir_l,ir_w,ir_t+5.5+0.1]);
}
intersection(){ obj(split(pair,0)); obj(split(pair,1)); }
function split(s,i)= i==0 ? substr(s,0,search("+",s)[0]) : substr(s,search("+",s)[0]+1);
function substr(s,a,b) = b==undef ? chr([for(i=[a:len(s)-1]) ord(s[i])]) : chr([for(i=[a:b-1]) ord(s[i])]);
