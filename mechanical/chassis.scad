include <params.scad>
module rrect(x0,y0,x1,y1,r){ translate([0,0]) hull(){ for(x=[x0+r,x1-r],y=[y0+r,y1-r]) translate([x,y]) circle(r=r,$fn=24);} }
module plate2d(){ union(){
  rrect(-body_hw_rear,0,body_hw_rear,rear_len,6);
  rrect(-body_hw_front,rear_len-8,body_hw_front,nose_y0+6,3);
  rrect(-nose_hw,nose_y0-2,nose_hw,nose_y1,4); } }
module boss(h,d=7,hole=m3_tap){ difference(){ cylinder(d=d,h=h); translate([0,0,-eps]) cylinder(d=hole,h=h+1);} }
module motor_side(sx){ // sx = +1 / -1 ; build for +X then mirror
  // ribs under motor
  for(y=[mot_y0+2, mot_y1-10]) translate([mot_x0,y,plate_z1-eps]) cube([tt_w,6,mot_z0-plate_z1+eps]);
  // inner wall (bay wall) full height
  translate([bay_half,mot_y0-1.6,plate_z1-eps]) cube([wall,tt_len+wall+1.6,mot_z1-plate_z1+eps]);
  // outer wall at can zone
  translate([mot_x1,mot_y0-1.6,plate_z1-eps]) cube([1.6,rear_len-2-mot_y0+1.6,mot_z1-plate_z1+eps]);
  // rear stop wall with terminal window (8x8)
  difference(){ translate([mot_x0,mot_y0-1.6,plate_z1-eps]) cube([tt_w,1.6,mot_z1+3-plate_z1+eps]);
    translate([mot_x0+4,mot_y0-2,mot_z0+4]) cube([tt_w-8,3,8]); }
  // front stop wall with overhang lip (hooks over motor top)
  translate([mot_x0,mot_y1,plate_z1-eps]) cube([tt_w,wall,mot_z1+3-plate_z1+eps]);
  translate([mot_x0,mot_y1-6,mot_z1+0.3]) cube([tt_w,6+wall,3-0.3]);
  // clamp posts (screw down): inner post over bay roof, outer post
}
module clamp_posts(){ for(sx=[-1,1]) {
    translate([sx*clamp_x_in,clamp_y,bay_z1+bay_roof-eps]) boss(mot_z1+0.3-(bay_z1+bay_roof)+eps, 7, m3_tap);   // on bay roof
    translate([sx*clamp_x_out,clamp_y,plate_z1-eps]) boss(mot_z1+0.3-plate_z1+eps, 6.5, m3_tap); } }
module chassis(){
 difference(){
  union(){
   // base plate
   translate([0,0,plate_z0]) linear_extrude(plate_t) plate2d();
   // bay tunnel (walls + roof) with cavity
   difference(){
     translate([-bay_half-wall,bay_y0-wall,plate_z0]) cube([bay_in_w+2*wall,bay_in_l+2*wall,bay_in_h+bay_roof+eps]);
     translate([-bay_half,bay_y0,plate_z0-eps]) cube([bay_in_w,bay_in_l,bay_in_h+eps]);
     // cable slot in roof near rear (wires to PCB): X -4..4
     translate([-5,bay_y0-1,bay_z1-1]) cube([10,10,bay_roof+2]);
   }
   // motor cradles
   motor_side(1); mirror([1,0,0]) motor_side(1);
   clamp_posts();
   // PCB bosses
   for(h=pcb_holes){ p=pcb2g(h); translate([p[0],p[1],plate_z1-eps]) boss(pcb_boss_h+eps,7,m3_tap); }
   // lid screw bosses on plate top are cradle ribs -> holes only (see below)
   // caster bosses + socket block
   for(p=cap_pts) translate([p[0],p[1],plate_z1-eps]) boss(5,7,m3_tap);
   translate([0,caster_y,plate_z1-eps]) cylinder(d=18,h=15-plate_z1+eps);
   // face screw bosses on plate
   // IR module pockets (on plate top): ribs L and R
   for(sx=[-1,1]) irpocket(sx);
   // cable guide rails: PCB left/right edge to motors, and front connectors to bay roof
  }
  // ball socket + clearance (sphere), opens downward
  translate([0,caster_y,ball_r]) sphere(r=ball_r+0.3,$fn=48);
  translate([0,caster_y,-1]) cylinder(d=8.2,h=ball_r+1); // ball bottom passage
  // lid opening in plate (cavity floor open to lid)
  translate([-bay_half,bay_y0,plate_z0-eps]) cube([bay_in_w,bay_in_l,plate_t+2*eps]);
  // lid screw holes from below up through plate and into ribs/plate (M3 tap)
  for(p=lid_pts) translate([p[0],p[1],plate_z0-1]) cylinder(d=m3_tap,h=14);
  for(p=shell_pts) translate([p[0],p[1],plate_z0-1]) cylinder(d=m3_clear,h=plate_t+2);
  for(p=cap_pts) translate([p[0],p[1],plate_z0-1]) cylinder(d=m3_tap,h=plate_t+7);
  for(p=face_pts) translate([p[0],p[1],plate_z0-1]) cylinder(d=m3_clear,h=plate_t+2);
  // IR sensor windows through plate
  for(sx=[-1,1]) translate([sx>0?35.5-ir_sens_l:-35.5, ir_y0+ir_w/2-ir_sens_w/2,plate_z0-1]) cube([ir_sens_l,ir_sens_w,6]);
  // battery wire pass slot through bay rear wall low (X -4..4, z plate_z1..+6)
  translate([-4,bay_y0-wall-1,plate_z1]) cube([8,wall+2,6]);
  // PCB wire pass: motor cable slots in plate? (motors wires go on top)
 }
}


module irpocket(sx){ // ribs defining 32x14 module, long axis X, from |x|=3.5 to 35.5
  x0 = 3.5; for(yy=[ir_y0-1.2]) translate([sx>0?x0:-35.5, yy, plate_z1-eps]) cube([32,1.2,4]);
}
chassis();
