include <rover_params.scad>
// Front bumper (accent colour), same 2x M3x12 points as the tractor blade. Print on its back face.
module rover_bumper(){
  zb=plate_z1; y=nose_y1;
  difference(){
    union(){
      // bar with chamfered front edges
      translate([0,y,zb-1]) hull(){
        translate([-nose_hw,0,0]) cube([2*nose_hw,3,9]);
        translate([-nose_hw+3,0,2]) cube([2*nose_hw-6,6,5]);
      }
      for(sx=[-1,1]) translate([sx*blade_x-6,y,zb+5]) cube([12,3,blade_z-5+4.5]);
      for(sx=[-1,1], dx=[-6,6]) translate([sx*blade_x-6+(dx>0?11:0),y,zb+5]) cube([1,4.5,blade_z-5+4.5]);
    }
    for(sx=[-1,1]) translate([sx*blade_x,y-1,zb+blade_z]) rotate([-90,0,0]) cylinder(d=m3_clear,h=10);
    for(x=[-16,-8,0,8,16]) translate([x-1.5,y+5,zb+1]) cube([3,2,5]);   // grille notches
  }
}
rover_bumper();
