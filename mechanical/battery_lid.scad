include <lib.scad>
// printed upside-down is not needed: flat on bed (underside of lid down). Local z: 0 = ground-side face.
module battery_lid(){
  difference(){
    translate([0,0,0]) linear_extrude(lid_t) rr2(-18.5,bay_y0-2,18.5,bay_y1+2,4);
    for(p=lid_pts) translate([p[0],p[1],-eps]) { cylinder(d=m3_clear,h=lid_t+1);
       cylinder(d=m3_head_d+0.6,h=m3_head_h+0.2); }
    // finger-grip dimple not needed (screwdriver required by design)
  }
  // locating tongue into plate opening, 0.8 mm
  translate([-(bay_half-tol_fit),bay_y0+tol_fit,lid_t-eps]) cube([2*(bay_half-tol_fit),bay_in_l-2*tol_fit,0.8]);
}
battery_lid();
