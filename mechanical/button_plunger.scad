include <lib.scad>
// Local z=0 at bottom tip. Flange sits 11.8 above tip; upper stem passes through roof tube.
module button_plunger(){
  cylinder(d=5,h=11.8);
  translate([0,0,11.8]) cylinder(d=9,h=1.2);
  translate([0,0,13]) cylinder(d=6,h=22.4);
  translate([0,0,35.4]) cylinder(d=6,h=1.0); // rounded cap approx
  translate([0,0,35.4]) cylinder(d1=6,d2=4.5,h=1.0);
}
button_plunger();
