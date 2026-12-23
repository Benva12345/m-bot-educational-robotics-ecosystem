include <lib.scad>
// Local z=0 at bottom tip. PCB rev B: SW2 = TS-1187A SMD tact switch, 1.5 mm tall, so the tip rests at
// z = PCB top (pcb_z0 + pcb_t) + 1.5. The flange stays at the same height as before (z ~34.9-36.1 inside
// the shell chamber z 29.5-37), so only the lower stem gets longer.
module button_plunger(){
  tip_z   = pcb_z0 + pcb_t + 1.5;
  flange  = 34.9 - tip_z;            // flange height above the tip
  L = cab_top + 2 - tip_z;
  cylinder(d=5,h=flange);
  translate([0,0,flange]) cylinder(d=9,h=1.2);
  translate([0,0,flange+1.2]) cylinder(d=6,h=L-flange-2.2);
  translate([0,0,L-1]) cylinder(d1=6,d2=4.5,h=1.0);
}
button_plunger();
