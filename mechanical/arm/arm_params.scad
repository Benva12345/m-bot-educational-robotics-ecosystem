// Arm rev 2: single-servo grab-and-lift claw, servo mounted on TOP of the face. Robot frame as ../params.scad.
include <../params.scad>
// --- servo SG90 / MG90S [VERIFY all against the real part] ---
sv_l = 22.8; sv_w = 12.2; sv_h = 22.7;       // body: length (here along Y), width (Z), height (along shaft = X)
sv_tab_span = 32.3; sv_tab_t = 2.5; sv_hole_dy = 27.5;
sv_tab_s = 15.9; sv_spline_above_tab = 15.9; sv_shaft_off = 6;
horn_len = 17; horn_t = 1.6;
// --- lift axis (along X) ---
Yp = 151; Zp = 54;
body_x0 = 9; body_y0 = Yp - sv_shaft_off;
arm_in = 40; arm_t = 3.5;                    // side arms at |X| = 40..43.5 (outside face, sonar cones and jaws)
horn_face_x = body_x0 + 31;                  // = arm_in
shelf_z = 46.1;                              // servo shelf, rests on top of the face
plate_t_f = 3.5;                             // front plate thickness (Y nose_y1 .. +3.5)
// --- claw (at pos 0) ---
Y_J = 180; piv_x = 14;                       // jaw pivots
obj_y = 36;                                  // object centre ahead of the pivots
nose = [-10, 4]; tail = [0, -8.5]; anchor = [36, -6];   // cam follower, spring hook (rel. RIGHT pivot); anchor (abs X, rel. Y)
nose_d = 4;
jaw_z0 = 11; jaw_z1 = 15.6;                  // jaw plate
car_z0 = 16; car_z1 = 19.5;                  // carrier above the jaws
pad_z0 = 2; pad_z1 = 11; lip_h = 2; lip = 3; // TPU pads: only their lower part comes near the floor
posts = [[-8.2, 28], [-8.2, 39]];            // pad posts (rel. pivot)
phi_open = 44; phi_closed = 5;               // jaw angle at pos 0 / empty and closed (lips touch)
// --- cam and spring ---
theta_e = 11;                                // arm angle where the jaws are free of the cam
theta_max = 75;                              // arm angle at pos 100
sp_k = 0.15; sp_free = 16;                   // spring model per side: N/mm and free length (loom band, +/-50 %)
function rel(p,phi) = [p[0]*cos(phi)+p[1]*sin(phi), -p[0]*sin(phi)+p[1]*cos(phi)];
function sp_len(phi) = norm([anchor[0]-piv_x, anchor[1]] - rel(tail,phi));
function sp_E(phi) = pow(sp_len(phi)-sp_free,2);
// cam law: equal spring energy released per degree of arm travel
function cam_theta(phi) = theta_e*(sp_E(phi_open)-sp_E(phi))/(sp_E(phi_open)-sp_E(phi_closed));
function rot_yz(y,z,th) = [Yp+(y-Yp)*cos(th)-(z-Zp)*sin(th), Zp+(y-Yp)*sin(th)+(z-Zp)*cos(th)];
