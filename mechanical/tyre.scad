include <lib.scad>
// TPU tyre: print flat (axis Z), 20 mm wide. Inner dia slightly smaller than rim for tension.
module tyre(){
  id = rim_d - tyre_id_stretch;
  rotate_extrude($fn=96) polygon([[id/2,0],[wheel_r-1,0.6],[wheel_r-1,tyre_w-0.6],[id/2,tyre_w]]);
  // chevron lugs
  for(a=[0:360/24:359]) rotate(a) {
    for(s=[0,1]) translate([wheel_r-1.2,0,s==0?1:tyre_w/2+0.3]) rotate([0,0,0]) 
      hull(){ translate([0,-0.8,0]) cube([1.0+0.2,1.6,tyre_w/2-1.3]); translate([0,-0.8+ (s==0?1.5:-1.5),0.0]) cube([1.0+0.2,1.6,tyre_w/2-1.3]); }
  }
}
tyre();
