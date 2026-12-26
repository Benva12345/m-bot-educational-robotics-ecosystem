// Mars-rover body variant: extra dimensions. Shared dimensions come from ../params.scad (rev B chassis, PCB, AA box).
include <../params.scad>
top_c   = 4;      // 45-degree chamfer on roof edges ("faceted" panels)
corner_r= 5;      // vertical corner radius
// --- solar-panel battery door (same 2x M3 points as the tractor engine cover) ---
pan_t = 2.4; pan_hw = 35.5;        // main width: >= 3 mm from the wheels (wheel inner face 38.8)
pan_wing_hw = 44; pan_y0 = 56; pan_wing_y1 = 73; pan_y1 = 133;   // wings only behind the wheels (wheels start Y 77)
// --- camera mast (light pipe over the RGB LED, PCB (35,40)) ---
mast_xy   = pcb2g(rgb_xy);
mast_od   = 12; mast_pipe_od = 9; mast_bore = 5.5;
mast_z0   = pcb_z0 + pcb_t + 1.9;                   // just above the LED package
mast_above= 28;                                     // exposed shaft above the roof
mast_top  = cab_top + mast_above;                   // head sits here
collar_od = 18; collar_h = 8;                       // socket collar hanging under the roof
collar_z0 = cab_top - shell_wall - collar_h;
ear_y     = 11;                                     // retaining screw offset (+Y) from mast axis
spig_d    = 9; spig_h = 8;                          // keyed spigot for the camera head
head_w = 36; head_d = 22; head_h = 17;   // depth 22: the M3x8 head screw stops just short of the light bore              // above-roof total = 28 + 17 = 45
// --- side "rocker" panels (screwed from outside, behind the front wheels) ---
side_t = 2.5; side_pts = [[14,30],[50,30]];         // [Y, z]; 2x M3x8 per side
