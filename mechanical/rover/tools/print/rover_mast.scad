include <../../rover_params.scad>
use <../../rover_mast.scad>
translate([-mast_xy[0],-mast_xy[1],-mast_z0]) rover_mast();
