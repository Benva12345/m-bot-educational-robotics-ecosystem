include <rover_params.scad>
use <../face.scad>
// Instrument pod: the tractor face box (same pocket, screws and bumper bosses) plus eye rings, visor and side sensor discs.
module rover_face(){
  zc=plate_z1+us_cz; y1=nose_y1;
  face();
  difference(){
    union(){
      for(sx=[-1,1]) translate([sx*us_tr_dx,y1-eps,zc]) rotate([-90,0,0]) cylinder(d1=22.4,d2=20,h=2.2);
      // visor: underside flat, top at 45 degrees (prints roof-down without support)
      hull(){ translate([-25,y1-0.2,zc+9.9]) cube([50,0.2,3.6]); translate([-25,y1+2.8,zc+9.9]) cube([50,0.2,0.6]); }
      // side "sensor" discs
      for(sx=[-1,1]) translate([sx*(nose_hw-0.2),152,plate_z1+18]) rotate([0,sx*90,0]) difference(){
        cylinder(d1=14,d2=12,h=1.6); translate([0,0,0.8]) difference(){ cylinder(d=8,h=2); translate([0,0,-1]) cylinder(d=5,h=4);} }
    }
    for(sx=[-1,1]) translate([sx*us_tr_dx,y1-3,zc]) rotate([-90,0,0]) cylinder(d=us_tr_d+0.6,h=8);
  }
}
rover_face();
