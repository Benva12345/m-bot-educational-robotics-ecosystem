include <rover_params.scad>
use <../lib.scad>
// Rover body: replaces top_shell.scad on the same chassis screws and rear cut-outs. Print roof-down, no supports.
zb = plate_z1;
// prism with rounded vertical corners and 45-degree top chamfer
module cbox(x0,y0,x1,y1,z0,z1,r=corner_r,c=top_c){
  hull(){
    translate([0,0,z0]) linear_extrude(z1-c-z0) rr2(x0,y0,x1,y1,r);
    translate([0,0,z1-0.01]) linear_extrude(0.01) rr2(x0+c,y0+c,x1-c,y1-c,max(1,r-c/2));
  }
}
module outer(s=0){
  cbox(-body_hw_rear+s, s, body_hw_rear-s, rear_len-s, zb-(s>0?1:0), cab_top-s);
  cbox(-body_hw_front+s, hood_y0+s, body_hw_front-s, nose_y0-s, zb-(s>0?1:0), hood_top-s);
}
module rivet(){ scale([1,1,0.5]) sphere(d=2.6,$fn=16); }   // placed with +Z = outward
module side_boss(sx){ // screw bosses for the side panels, inside the wall, 45-degree gusset toward the roof
  for(p=side_pts) difference(){
    hull(){
      translate([sx*(body_hw_rear-shell_wall+0.2),p[0],p[1]]) rotate([0,sx>0?-90:90,0]) cylinder(d=7,h=5.2);
      translate([sx*(body_hw_rear-shell_wall)-0.2,p[0]-3.5,p[1]]) cube([0.4,7,8.5]);
    }
    translate([sx*(body_hw_rear+1),p[0],p[1]]) rotate([0,sx>0?-90:90,0]) cylinder(d=m3_tap,h=9);
  }
}
module rover_body(){
  pz=pcb2g(piezo_xy); bt=pcb2g(btn_xy);
  W=body_hw_rear;
  difference(){
    union(){
      difference(){ outer(0); outer(shell_wall); }
      // chassis screw blocks: same points as the tractor shell
      for(p=shell_pts) {
        if(abs(p[0])>30) hull(){ translate([p[0],p[1],zb]) cylinder(d=7,h=14); translate([sign(p[0])*(W-shell_wall-0.5)-0.5,p[1]-3.5,zb]) cube([1,7,14+(W-shell_wall-abs(p[0]))+1]); }
        else hull(){ translate([p[0],p[1],zb]) cylinder(d=7,h=14); translate([p[0]-3.5,nose_y0-shell_wall-0.5,zb]) cube([7,1,14+(nose_y0-shell_wall-p[1])+1]); }
      }
      // mast socket collar + retaining-screw boss (hang from roof)
      translate([mast_xy[0],mast_xy[1],collar_z0]) cylinder(d=collar_od,h=collar_h+0.4);
      hull(){ translate([mast_xy[0],mast_xy[1]+ear_y,collar_z0]) cylinder(d=7,h=collar_h+0.4);
              translate([mast_xy[0]-3.5,mast_xy[1]+6,collar_z0]) cube([7,1,collar_h+0.4]); }
      // button plunger guide tube (as tractor)
      translate([bt[0],bt[1],30]) cylinder(d=12,h=cab_top-30-0.5);
      // solar-panel screw bosses
      for(p=cov_pts) translate([p[0]-4,p[1]-2.25,hood_top-shell_wall-12]) cube([8,4.5,12+0.5]);
      for(sx=[-1,1]) side_boss(sx);
      // --- decoration: raised panel frames and rivets (rear part only, clear of the wheels) ---
      for(sx=[-1,1]) translate([sx*(W-0.1),0,0]) {
        for(z=[18,48]) translate([sx>0?0:-0.7,7,z]) cube([0.7,62,1.2]);   // horizontal seams
        for(y=[24,40]) translate([sx>0?0:-0.7,y,18]) cube([0.7,1.2,31]);  // vertical seams
        for(y=[9,32,66], z=[53]) translate([sx*0.1,y,z]) rotate([0,sx*90,0]) rivet();
      }
      for(sx=[-1,1], p=side_pts) translate([sx*(W-0.1),p[0],p[1]]) rotate([0,sx*90,0]) cylinder(d=8,h=0.8);   // side-panel pads
      for(x=[-36,36], z=[34,46]) translate([x,0.1,z]) rotate([90,0,0]) rivet();
      translate([-22,-0.6,44]) cube([44,0.8,1.2]);
    }
    translate([mast_xy[0],mast_xy[1],zb]) cylinder(d=mast_od+0.35,h=cab_top+5);        // mast passage
    translate([mast_xy[0],mast_xy[1]+ear_y,collar_z0-1]) cylinder(d=m3_tap,h=collar_h+0.8);
    translate([bt[0],bt[1],29.5]) cylinder(d=9.8,h=7.5);
    translate([bt[0],bt[1],25]) cylinder(d=6.6,h=cab_top);
    for(p=shell_pts) translate([p[0],p[1],zb-1]) cylinder(d=m3_tap,h=14);
    for(a=[0:60:359]) translate([pz[0]+5*cos(a),pz[1]+5*sin(a),cab_top-4]) cylinder(d=2.4,h=6);
    translate([pz[0],pz[1],cab_top-4]) cylinder(d=2.4,h=6);
    // speaker ring engraved around the piezo holes
    translate([pz[0],pz[1],cab_top-0.4]) difference(){ cylinder(d=19,h=1); translate([0,0,-1]) cylinder(d=17,h=3); }
    // rear cut-outs: USB-C, switch, LEDs (identical to the tractor shell)
    translate([-6,-1,16]) cube([12,shell_wall+2,6.5]);
    translate([pcb2g([sw_x,0])[0]-6,-1,15.8]) cube([12,shell_wall+2,7]);
    for(l=[led_chg,led_pwr]) translate([pcb2g(l)[0],-1,pcb_z0+pcb_t+0.9]) rotate([-90,0,0]) cylinder(d=3.2,h=shell_wall+2);
    // AA-box opening + panel tap holes
    translate([-open_hw,open_y0,hood_top-shell_wall-1]) cube([2*open_hw,open_y1-open_y0,shell_wall+2]);
    for(p=cov_pts) translate([p[0],p[1],hood_top-11]) cylinder(d=m3_tap,h=12);
    for(sx=[-1,1]) translate([sx*(mot_x1+1),axle_y,axle_z]) rotate([0,90,0]) cylinder(d=14,h=8,center=true);
    translate([-22,nose_y0-shell_wall-1,plate_z1-0.5]) cube([44,shell_wall+2,31]);
    // side-panel screw holes through the wall
    for(sx=[-1,1], p=side_pts) translate([sx*(W+1),p[0],p[1]]) rotate([0,sx>0?-90:90,0]) cylinder(d=m3_tap,h=9);
  }
}
rover_body();
