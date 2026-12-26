include <rover_params.scad>
// TPU 95A tyre with V grousers; outer diameter = wheel_d (65). Print flat.
module rover_tyre(){
  id = rim_d - tyre_id_stretch; rb = wheel_r - 1.4;
  rotate_extrude($fn=96) polygon([[id/2,0],[rb-0.5,0],[rb,0.6],[rb,tyre_w-0.6],[rb-0.5,tyre_w],[id/2,tyre_w]]);
  intersection(){ cylinder(r=wheel_r,h=tyre_w,$fn=96); union(){
  for(a=[0:360/22:359]) rotate(a) for(m=[0,1])
    translate([0,0,m?tyre_w:0]) mirror([0,0,m]) hull(){
      translate([rb-0.3,-1.1,0.5]) cube([1.7,2.2,0.1]);
      translate([rb-0.3,-1.1+4.5,tyre_w/2]) cube([1.7,2.2,0.1]);
    }
  }}
}
rover_tyre();
