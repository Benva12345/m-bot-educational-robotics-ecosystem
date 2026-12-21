include <lib.scad>
// Local z: 0 = bottom (faces ground), cap occupies z 2..7 in robot frame; here we keep robot z and centre on caster axis.
module caster_cap(){
  translate([0,0,2]) difference(){
    hull(){ cylinder(d=22,h=plate_z0-2); for(p=cap_pts) translate([p[0],p[1]-caster_y,0]) cylinder(d=9,h=plate_z0-2); }
    translate([0,0,-2+ball_r]) sphere(r=ball_r+0.3,$fn=48);
    translate([0,0,-1]) cylinder(d=8.2,h=ball_r+1);
    for(p=cap_pts) translate([p[0],p[1]-caster_y,-1]) cylinder(d=m3_clear,h=10);
    for(p=cap_pts) translate([p[0],p[1]-caster_y,-1]) cylinder(d=m3_head_d+0.6,h=1+1.3);
  }
}
translate([0,0,-2]) caster_cap();   // exported with bottom at z=0
