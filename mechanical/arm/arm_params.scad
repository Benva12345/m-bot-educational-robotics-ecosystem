// Single-servo grab-and-lift arm add-on. Robot frame as ../params.scad (X right, Y forward, Z up).
include <../params.scad>
// --- servo SG90 / MG90S [VERIFY all against the real part] ---
sv_l = 22.8; sv_w = 12.2; sv_h = 22.7;       // body: length (here along Y), width (Z), height (along shaft = X)
sv_tab_span = 32.3; sv_tab_t = 2.5; sv_hole_dy = 27.5;
sv_tab_s = 15.9;                             // body bottom -> tab plane (rear face of tabs)
sv_spline_above_tab = 15.9;                  // tab plane -> spline tip
sv_shaft_off = 6;                            // shaft axis from the nearer body end
horn_len = 17; horn_t = 1.6;                 // single-arm horn, hub centre to tip
// --- placement ---
back_t = 3.5;                                // back plate on the face front (Y nose_y1 .. +back_t)
body_y0 = nose_y1 + back_t + 5;              // servo body rear face (leaves room for the rear tab)
Yp = body_y0 + sv_shaft_off; Zp = 13.5;      // lift axis (along X)
body_x0 = -12.5;                             // servo body bottom face
horn_face_x = body_x0 + 31;                  // inner face of the right yoke plate (horn sits recessed in it)
floor_z = 4;                                 // lowest point of the module (floor clearance)
yoke_in_l = -18.3; yoke_t_l = 3; yoke_t_r = 3.5;
// --- claw (distances along the arm from the lift axis, at pos 0) ---
R_p = 38;                                    // jaw pivot
piv_x = 14;                                  // jaw pivots at X = +/- piv_x
obj_y = 34;                                  // object centre ahead of the pivots
pin = [-8, 9]; hook = [8, 9];                // cam pin and spring hook, relative to the RIGHT pivot
pin_d = 4;
car_z0 = 13; car_z1 = 16.2;                    // carrier (absolute z at pos 0)
jaw_z0 = 16.4; jaw_z1 = 20; pin_z0 = 6.5; pad_z0 = 4;
phi_open = 26;                               // jaw opening angle forced by the cam at pos 0
theta_max = 40;                              // arm angle at pos 100 (degrees)
// --- cam wedge (half width versus z) ---
cam_w0 = 8.8; cam_z0 = 6.5; cam_w1 = 4; cam_z1 = 14.6; cam_ztop = 15.4;
cam_wtop = cam_w1 - (cam_w0-cam_w1)*(cam_ztop-cam_z1)/(cam_z1-cam_z0);
tongue_y1 = Yp + R_p + 16;
// --- kinematics ---
pin_r = sqrt(pin[0]*pin[0]+pin[1]*pin[1]); pin_a = atan2(pin[0],pin[1]);        // angle from +Y towards +X
function pin_z(th) = Zp + (R_p+pin[1]+1)*sin(th) + (pin_z0-Zp)*cos(th);
function cam_w(z) = z<=cam_z0 ? cam_w0 : z>=cam_ztop ? 0 : cam_w0 - (cam_w0-cam_w1)*(z-cam_z0)/(cam_z1-cam_z0);
function phi_cam(th) = max(0, asin(max(-1,min(1,(cam_w(pin_z(th))+pin_d/2-piv_x)/pin_r))) - pin_a);
// jaw angle: cam-limited, or stopped by the object (phi_obj, 0 = empty claw)
function jaw_phi(th, phi_obj=0) = max(min(phi_open,phi_cam(th)), phi_obj);
function rel(p,phi) = [p[0]*cos(phi)+p[1]*sin(phi), -p[0]*sin(phi)+p[1]*cos(phi)];
