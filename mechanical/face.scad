include <lib.scad>
// Face/nose box holding the HC-SR04P ("eyes") and 2 TCRT5000 modules. Open at bottom (sits on plate) and back (abuts shell front).
// Print upside-down (roof on bed), no supports. Local = robot frame.
module face(){
  y0=nose_y0; y1=nose_y1; zb=plate_z1;
  holes_x=[-us_tr_dx, us_tr_dx];
  win_in = us_t; // board thickness
  fy = y1-front_t;                      // inner face of front wall
  d_board = us_tr_len - front_t + 0.5;  // board front face sits this far behind the wall inner face (transducer tip flush-ish)
  difference(){
    union(){
      difference(){
        rbox(-nose_hw,y0,nose_hw,y1,zb,zb+nose_h,5,6);
        // hollow
        translate([0,0,-eps]) rbox(-nose_hw+shell_wall,y0-1,nose_hw-shell_wall,y1-front_t,zb-1,zb+nose_h-shell_wall,3,3);
      }
      // board keepers: side blocks + top bar (no bottom bar: nothing to print in mid-air; transducers in holes carry the board), depth 12 from front inner face
      for(sx=[-1,1]) translate([sx>0?us_w/2+0.1:-us_w/2-0.1-3, fy-12, zb+us_cz-us_h/2-2]) cube([3,12+eps,us_h+4]);
      translate([-20,fy-12,zb+us_cz+us_h/2+0.1]) cube([40,12+eps,zb+nose_h-shell_wall-(zb+us_cz+us_h/2+0.1)+eps]);
      // face screw cheek blocks (back corners)
      for(p=face_pts) hull(){ translate([p[0],p[1],zb]) cylinder(d=6,h=12); translate([sign(p[0])*(nose_hw-shell_wall-0.5)-0.5,p[1]-3,zb]) cube([1,6,12+(nose_hw-shell_wall-abs(p[0]))+1]); }  // 45-degree gusset: printable roof-down
      // blade screw bosses behind front wall
      for(sx=[-1,1]) translate([sx*blade_x,fy+eps,zb+blade_z]) rotate([90,0,0]) cylinder(d=7,h=8);
    }
    // transducer holes through front wall
    for(x=holes_x) translate([x,y1-front_t-1,zb+us_cz]) rotate([-90,0,0]) cylinder(d=us_tr_d+0.6,h=front_t+2);
    for(p=face_pts) translate([p[0],p[1],zb-1]) cylinder(d=m3_tap,h=12);
    // arm add-on: servo cable knockout (0.6 mm skin left on the outside; cut it open when the arm is fitted)
    translate([-12.5,fy-eps,11]) cube([9,front_t-0.6,6]);
    for(sx=[-1,1]) translate([sx*blade_x,fy-9,zb+blade_z]) rotate([-90,0,0]) cylinder(d=m3_tap,h=14);
  }
  // IR module guide ribs are on the chassis plate (see chassis.scad)
}
face();
