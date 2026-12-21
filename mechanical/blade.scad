include <lib.scad>
// Decorative bulldozer blade (moldboard), concave quarter-round, bolted to the face front with 2x M3x12 (self-tapping into face bosses).
// Print on its back edge (flat X-Z face down) or on its side; no supports needed when printed lying on the vertical back edge.
module blade(){
  R=blade_R; zb=plate_z1;
  Yc=nose_y1+R; zc=zb+blade_z;
  difference(){
   union(){
    for(sx=[-1,1]) translate([sx*blade_x-6,nose_y1,zb+blade_z-8]) cube([12,blade_t,16]);   // screw tabs against face wall
    translate([-nose_hw,0,0]) rotate([90,0,90]) linear_extrude(2*nose_hw)
      intersection(){
        difference(){ translate([Yc,zc]) circle(r=R,$fn=72); translate([Yc,zc]) circle(r=R-blade_t,$fn=72); }
        translate([Yc-R-1,zc-R-1]) square([R+1,R+1]);
      }
   }
    // central relief so the ultrasonic beam is not clipped (abs z>19.5 for |x|<24)
    translate([-24,nose_y1-1,zb+9.5]) cube([48,R+2,30]);
    for(sx=[-1,1]) translate([sx*blade_x,nose_y1-1,zb+blade_z]) rotate([-90,0,0]) cylinder(d=m3_clear,h=blade_t+3);
  }
}
blade();
