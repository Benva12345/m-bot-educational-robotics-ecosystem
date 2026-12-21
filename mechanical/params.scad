// M-Bot parameters. Units mm. Robot frame: X right (0 = centreline), Y forward (0 = rear face), Z up (0 = ground).
// Values marked [VERIFY] are from typical public listings/memory and MUST be checked with calipers on the purchased part
// (see ASSEMBLY.md section "Dimension sources").
$fn = 40;
eps = 0.01;
// --- tolerances ---
tol_fit  = 0.25;   // general clearance per side for sliding parts
tol_press= 0.10;   // press fits (hub on shaft)
// --- M3 hardware (single screw family) ---
m3_clear = 3.4;    // clearance hole
m3_tap   = 2.6;    // self-tapping hole in PLA/PETG boss (for M3 thread-forming screw)
m3_head_d= 6.0;  m3_head_h = 2.4;  // pan head
m3_nut_af= 5.5;  m3_nut_h = 2.4;   // M3 nut across flats / thickness
m3_nut_pocket_af = m3_nut_af + 0.3; m3_nut_pocket_h = m3_nut_h + 0.3;
// --- wheels ---
wheel_d   = 65;  wheel_r = wheel_d/2;
tyre_t    = 3;   tyre_w = 19.4;       // TPU tyre radial thickness / width
wheel_w   = 22;                     // hub total width
rim_d     = wheel_d - 2*tyre_t;     // 59
tyre_groove_d = rim_d - 0.0;        // tyre inner bore sits on rim
tyre_id_stretch = 0.6;              // tyre inner dia = rim - stretch (tight fit)
// --- TT motor [VERIFY] ---
tt_len = 70;     // along motor axis (Y in robot), incl. gearbox
tt_w   = 22.5;   // along shaft axis (X)
tt_h   = 18.5;   // vertical
tt_gear_len = 37;// gearbox length on motor axis (front, toward +Y)
tt_shaft_len = 8.5; // shaft protrusion beyond case, each side [VERIFY]
tt_shaft_d = 5.4; tt_shaft_flat = 3.7;
tt_shaft_from_gear_end = 18.5; // shaft axis distance from gearbox front end (Y) [VERIFY]
// --- Chassis ---
plate_z0 = 7;  plate_t = 3;  plate_z1 = plate_z0 + plate_t;   // ground clearance 5
axle_z   = wheel_r;
bay_in_w = 22.5; bay_in_l = 78; bay_in_h = 19.5;  // 1x18650 case w/ leads (77x21x19 class) [VERIFY]
wall     = 2;
bay_half = bay_in_w/2;                // 11.25
mot_x0   = bay_half + wall;           // 13.25 inner face of motor
mot_x1   = mot_x0 + tt_w;             // 35.75
body_hw_front = mot_x1 + 2.25;        // 38.0
body_hw_rear  = 44.5;
rear_len  = 75;                       // length of wide cab section
mot_y0    = 58;                       // rear end of motors
mot_y1    = mot_y0 + tt_len;          // 128
axle_y    = mot_y1 - tt_shaft_from_gear_end;   // 109.5
wheel_in_x= 38.8;                     // inner face of wheel
bay_y0    = mot_y0 + 1;               // 59
bay_y1    = bay_y0 + bay_in_l;        // 137
nose_y0   = bay_y1 + wall;            // 139
nose_depth= 26;
nose_y1   = nose_y0 + nose_depth;     // 161
nose_hw   = 37.5;
lid_t = 3; lid_z0 = plate_z0 - lid_t;   // lid under plate: z 4..7 (ground clearance 4 under lid)
bay_z0    = plate_z0;                 // cavity floor = lid top
bay_z1    = bay_z0 + bay_in_h;        // 27.5 cavity top
bay_roof  = 2;                        // roof top 29.5; shaft lowest ~29.8 only over gearbox
mot_z0    = axle_z - tt_h/2;          // 23.25
mot_z1    = axle_z + tt_h/2;          // 41.75
clamp_t   = 3.5;
// --- PCB 70x50 ---
pcb_w=70; pcb_l=50; pcb_t=1.6; pcb_x0=-35; pcb_y0=4.5;
pcb_boss_h = 6; pcb_z0 = plate_z1 + pcb_boss_h;   // PCB underside
pcb_holes = [[4,4],[66,4],[4,46],[66,46]];
pcb_comp_h = 12;
// --- shell ---
shell_wall = 2;
cab_top = 56;   hood_top = 50;
// --- ultrasonic HC-SR04P [VERIFY] ---
us_w=45; us_h=20; us_t=1.6; us_tr_d=16.0; us_tr_dx=13; us_tr_len=12; us_cz = 22;
// --- TCRT5000 module [VERIFY] ---
ir_l=32; ir_w=14; ir_t=1.6; ir_sens_w=10; ir_sens_l=7; ir_prot=5.5;
nose_h = 36;     // face box height (z)
front_t = 2.5;   // face front wall
ir_y0 = nose_y1 - front_t - ir_w; // modules' front edge flush to front wall inner
// --- ball caster ---
ball_d = 12.7; ball_r = ball_d/2; caster_y = 14;
// --- LEDs / switches (from PCB, PCB-frame coords) ---
rgb_xy=[35,40]; piezo_xy=[20,25]; btn_xy=[57.6,46.1]; usb_x=35; sw_x=14; led_chg=[43,2.5]; led_pwr=[26,4];
function pcb2g(p) = [pcb_x0+p[0], pcb_y0+p[1]];

// --- fixings (M3 x8 : PCB only ; M3 x12 : everything else) ---
clamp_x_in = bay_half - 3; clamp_x_out = 39.2; clamp_y = mot_y0 + 9;
shell_pts = [[-39.5,30],[39.5,30],[-29,134.5],[29,134.5]];
face_pts  = [[-28,nose_y0+3],[28,nose_y0+3]];
cap_pts   = [[-10,caster_y],[0,caster_y+11]];   // rev A1: no screw near the rear-right antenna (PCB X 45-61, Y 0-5)
lid_pts   = [[-15.5,63],[15.5,63],[-15.5,124],[15.5,124]];
blade_z = 12; blade_x = 31; blade_R = 14; blade_t = 3;
