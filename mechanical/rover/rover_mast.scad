include <rover_params.scad>
// Camera mast = light pipe: natural PETG. Inserted from INSIDE the body, held by 1x M3x8 through the ear.
// Local = robot frame. Print upright on its lower end (brim); the ear has a 45-degree gusset underneath.
module rover_mast(){
  difference(){
    union(){
      translate([mast_xy[0],mast_xy[1],mast_z0]) cylinder(d=mast_pipe_od,h=collar_z0-mast_z0+eps);
      translate([mast_xy[0],mast_xy[1],collar_z0-eps]) cylinder(d=mast_od,h=mast_top-collar_z0+eps);
      // retaining ear with 45-degree underside
      hull(){
        translate([mast_xy[0],mast_xy[1]+ear_y,collar_z0-3]) cylinder(d=7,h=3);
        translate([mast_xy[0]-3.5,mast_xy[1],collar_z0-13]) cube([7,0.1,13]);
      }
      // keyed spigot for the head
      translate([mast_xy[0],mast_xy[1],mast_top-eps]) intersection(){
        cylinder(d=spig_d,h=spig_h); translate([-spig_d/2,-spig_d/2,0]) cube([spig_d,spig_d-1,spig_h]); }
    }
    translate([mast_xy[0],mast_xy[1],mast_z0-1]) cylinder(d=mast_bore,h=mast_top+spig_h-mast_z0+2);
    translate([mast_xy[0],mast_xy[1]+ear_y,collar_z0-20]) cylinder(d=m3_clear,h=25);
    translate([mast_xy[0],mast_xy[1]+ear_y,collar_z0-23]) cylinder(d=m3_head_d+0.6,h=20);   // head seat 3 mm below ear top
    // head-screw pilot, from the back (-Y) into the spigot
    translate([mast_xy[0],mast_xy[1],mast_top+spig_h/2]) rotate([90,0,0]) cylinder(d=m3_tap,h=8);
  }
}
rover_mast();
