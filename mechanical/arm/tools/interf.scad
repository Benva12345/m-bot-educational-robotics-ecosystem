include <../arm_params.scad>
use <../arm_frame.scad> use <../arm_yoke.scad> use <../arm_jaw.scad> use <../arm_spring.scad>
use <../../chassis.scad> use <../../face.scad> use <../../wheel_hub.scad> use <../../tyre.scad> use <../../rover/rover_face.scad> use <../../rover/rover_wheel_hub.scad>
a=""; b=""; th=0; phio=0; obj=0;
phi = jaw_phi(th, th>0 ? phio : 0);
module lift(){ translate([0,Yp,Zp]) rotate([th,0,0]) translate([0,-Yp,-Zp]) children(); }
module jaw(sx){ mirror([sx<0?1:0,0,0]) translate([piv_x,Yp+R_p,0]) rotate([0,0,-phi]) arm_jaw(); }
module o(n){
  if(n=="frame") arm_frame();
  else if(n=="yoke") lift() arm_yoke();
  else if(n=="jawR") lift() jaw(1);
  else if(n=="jawL") lift() jaw(-1);
  else if(n=="spring") lift() translate([0,Yp+R_p+rel(hook,phi)[1],jaw_z1+0.1]) arm_spring(2*(piv_x+rel(hook,phi)[0]));
  else if(n=="ball") lift() translate([0,Yp+R_p+obj_y,obj/2]) sphere(d=obj-0.3,$fn=48);
  else if(n=="chassis") chassis();
  else if(n=="face") face();
  else if(n=="rface") rover_face();
  else if(n=="floor") translate([-80,100,-20]) cube([160,220,20+floor_z-0.3]);
  else if(n=="wheels") for(sx=[-1,1]) translate([sx*wheel_in_x,axle_y,axle_z]) rotate([0,sx*90,0]) cylinder(d=wheel_d,h=wheel_w);
  else if(n=="eyes") for(sx=[-1,1]) translate([sx*us_tr_dx,nose_y1-1,plate_z1+us_cz]) rotate([-90,0,0]) cylinder(d=us_tr_d,h=130);   // straight line of sight
  else if(n=="irwin") for(sx=[-1,1]) translate([sx>0?35.5-ir_sens_l:-35.5, ir_y0+ir_w/2-ir_sens_w/2,0]) cube([ir_sens_l,ir_sens_w,plate_z0]);
  else if(n=="servo") { translate([body_x0,body_y0,Zp-sv_w/2]) cube([sv_h,sv_l,sv_w]); translate([body_x0+sv_tab_s,body_y0+sv_l/2-sv_tab_span/2,Zp-sv_w/2]) cube([sv_tab_t,sv_tab_span,sv_w]); }
}
intersection(){ o(a); o(b); }
