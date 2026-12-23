include <lib.scad>
// Top shell (cab + hood). Local = robot frame. Print upside-down (roof on bed); no supports.
zb = plate_z1;          // shell bottom edge sits on plate top
module outer(s=0){
  // cab (wide) and hood
  rbox(-body_hw_rear+s, s, body_hw_rear-s, rear_len-s, zb-(s>0?1:0), cab_top-s, 6, 6);
  // rev B: raised hood (rear wall at hood_y0) over the AA box; roof opening + engine cover on top
  rbox(-body_hw_front+s, hood_y0+s, body_hw_front-s, nose_y0-s, zb-(s>0?1:0), hood_top-s, 4, hood_rt);
}
module px(p) { translate([p[0],p[1],0]) children(); }
usb=[0,0]; 
module top_shell(){
  rgb=pcb2g(rgb_xy); pz=pcb2g(piezo_xy); bt=pcb2g(btn_xy);
  difference(){
    union(){
      difference(){ outer(0); outer(shell_wall); }
      // screw blocks (cheek blocks attached to wall / front wall)
      for(p=shell_pts) {
        if(abs(p[0])>30) hull(){ translate([p[0],p[1],zb]) cylinder(d=7,h=14); translate([sign(p[0])*(body_hw_rear-shell_wall-0.5)-0.5,p[1]-3.5,zb]) cube([1,7,14+(body_hw_rear-shell_wall-abs(p[0]))+1]); }   // 45-degree gusset
        else hull(){ translate([p[0],p[1],zb]) cylinder(d=7,h=14); translate([p[0]-3.5,nose_y0-shell_wall-0.5,zb]) cube([7,1,14+(nose_y0-shell_wall-p[1])+1]); }
      }
      // light-pipe tube for RGB LED
      translate([rgb[0],rgb[1],pcb_z0+pcb_t+0.8]) cylinder(d=9,h=cab_top-(pcb_z0+pcb_t+0.8)-0.5);
      // button plunger guide tube (chamber below, bore above)
      translate([bt[0],bt[1],30]) cylinder(d=12,h=cab_top-30-0.5);   // rev A1: starts at z30, clear of J6 plug (top ~z28)
      // engine-cover screw bosses hanging from the hood roof (print roof-down: no overhang)
      for(p=cov_pts) translate([p[0]-4,p[1]-2.25,hood_top-shell_wall-12]) cube([8,4.5,12+0.5]);
    }
    // inner cavity reopen for tube holes
    translate([rgb[0],rgb[1],pcb_z0]) cylinder(d=5,h=cab_top+2);
    translate([bt[0],bt[1],29.5]) cylinder(d=9.8,h=7.5);         // flange chamber z29.5-37 (flange sits ~z34.4-35.6)
    translate([bt[0],bt[1],25]) cylinder(d=6.6,h=cab_top);
    // screw tap holes
    for(p=shell_pts) translate([p[0],p[1],zb-1]) cylinder(d=m3_tap,h=14);
    // piezo sound holes (roof)
    for(a=[0:60:359]) translate([pz[0]+5*cos(a),pz[1]+5*sin(a),cab_top-4]) cylinder(d=2.4,h=6);
    translate([pz[0],pz[1],cab_top-4]) cylinder(d=2.4,h=6);
    // rear cut-outs (rear wall y 0..2): USB-C, switch, LEDs
    translate([-6,-1,16]) cube([12,shell_wall+2,6.5]);                                  // USB-C 12x6.5
    translate([pcb2g([sw_x,0])[0]-6,-1,15.8]) cube([12,shell_wall+2,7]);               // slide switch
    for(l=[led_chg,led_pwr]) translate([pcb2g(l)[0],-1,pcb_z0+pcb_t+0.9]) rotate([-90,0,0]) cylinder(d=3.2,h=shell_wall+2);
    // roof opening for the AA box + cover tap holes
    translate([-open_hw,open_y0,hood_top-shell_wall-1]) cube([2*open_hw,open_y1-open_y0,shell_wall+2]);
    for(p=cov_pts) translate([p[0],p[1],hood_top-11]) cylinder(d=m3_tap,h=12);
    // shaft passages in hood sides
    for(sx=[-1,1]) translate([sx*(mot_x1+1),axle_y,axle_z]) rotate([0,90,0]) cylinder(d=14,h=8,center=true);
    // front doorway for cables to face
    translate([-22,nose_y0-shell_wall-1,plate_z1-0.5]) cube([44,shell_wall+2,31]);
    // recessed side windows (cosmetic, 0.8 deep)
    for(sx=[-1,1]) translate([sx>0?body_hw_rear-0.8:-body_hw_rear-0.1,14,34]) cube([0.9,34,14]);
    // roof vents slots (cosmetic) none
  }
}
top_shell();
