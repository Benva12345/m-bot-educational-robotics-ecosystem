"""Export each M-Bot part, placed as assembled, to STL + a parts.json manifest for the three.js scenes.
Usage: python3 export_parts.py <repo>/mechanical <outdir>"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
MECH, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

TR_HDR = """include <{m}/params.scad>
use <{m}/chassis.scad> use <{m}/engine_cover.scad> use <{m}/wheel_hub.scad> use <{m}/tyre.scad> use <{m}/caster_cap.scad>
use <{m}/top_shell.scad> use <{m}/face.scad> use <{m}/blade.scad> use <{m}/motor_clamp.scad> use <{m}/button_plunger.scad>
"""
RV_HDR = """include <{m}/rover/rover_params.scad>
use <{m}/chassis.scad> use <{m}/caster_cap.scad> use <{m}/motor_clamp.scad> use <{m}/button_plunger.scad>
use <{m}/rover/rover_body.scad> use <{m}/rover/rover_solar.scad> use <{m}/rover/rover_mast.scad> use <{m}/rover/rover_head.scad> use <{m}/rover/rover_face.scad>
use <{m}/rover/rover_bumper.scad> use <{m}/rover/rover_wheel_hub.scad> use <{m}/rover/rover_tyre.scad> use <{m}/rover/rover_side.scad>
"""
# shared bits (valid in both headers: params are included by rover_params)
def common(prefix):
    P = []
    P += [(f"{prefix}chassis", "#9aa1a8", [0, 0, 0], "chassis();", "Važiuoklė")]
    P += [(f"{prefix}caster", "#9aa1a8", [0, 0, -30], "translate([0,caster_y,0]) caster_cap();", "Ratuko laikiklis")]
    P += [(f"{prefix}ball", "#e8e8e8", [0, 0, -18], "translate([0,caster_y,ball_r]) sphere(d=ball_d,$fn=40);", None)]
    for sx, s in [(1, "R"), (-1, "L")]:
        P += [(f"{prefix}motor{s}", "#e6b422", [0, 0, 0], f"translate([{sx}>0?mot_x0:-mot_x1, mot_y0, mot_z0]) cube([tt_w,tt_len,tt_h]);", "TT variklis" if sx > 0 else None)]
        P += [(f"{prefix}clamp{s}", "#9aa1a8", [0, 0, 35], f"translate([{sx}*clamp_x_in,clamp_y,mot_z1+0.3]) mirror([{sx}>0?0:1,0,0]) motor_clamp();", None)]
        P += [(f"{prefix}eye{s}", "#d9d9d9", [0, 45, 15], f"translate([{sx}*us_tr_dx,nose_y1-us_tr_len+0.5,plate_z1+us_cz]) rotate([-90,0,0]) cylinder(d=us_tr_d,h=us_tr_len,$fn=40);", "Ultragarso jutiklis" if sx > 0 else None)]
    P += [(f"{prefix}pcb", "#1f7a4d", [0, 0, 25], "translate([pcb_x0,pcb_y0,pcb_z0]) cube([pcb_w,pcb_l,pcb_t]);", "Plokštė ESP32-C3")]
    P += [(f"{prefix}aa", "#3b3f45", [0, 0, 45], "translate([-aa_w/2,aa_y0,seat_z]) cube([aa_w,aa_l,aa_h]);", "4×AA baterijos")]
    return P

parts = {"tractor": [], "rover": [], "arm": []}
T = common("t_")
for sx, s in [(1, "R"), (-1, "L")]:
    rot = "90" if sx > 0 else "-90"
    T += [(f"t_hub{s}", "#f5b800", [sx * 40, 0, 0], f"translate([{sx}*wheel_in_x,axle_y,axle_z]) rotate([0,{rot},0]) wheel_hub();", "Ratas" if sx > 0 else None)]
    T += [(f"t_tyre{s}", "#2b2d31", [sx * 40, 0, 0], f"translate([{sx}*wheel_in_x,axle_y,axle_z]) rotate([0,{rot},0]) translate([0,0,1.2+tol_fit]) tyre();", None)]
T += [("t_shell", "#f5b800", [0, 0, 60], "top_shell();", "Korpusas"),
      ("t_cover", "#2b2d31", [0, 0, 100], "engine_cover();", "Baterijų dangtis"),
      ("t_face", "#f5b800", [0, 45, 15], "face();", "Priekis"),
      ("t_blade", "#e8590c", [0, 80, 0], "blade();", "Kaušas"),
      ("t_button", "#ffffff", [0, 0, 80], "translate([pcb_x0+btn_xy[0],pcb_y0+btn_xy[1],pcb_z0+pcb_t+1.5]) button_plunger();", None)]
parts["tractor"] = [(n, c, e, TR_HDR + st, l) for n, c, e, st, l in T]

R = common("r_")
for sx, s in [(1, "R"), (-1, "L")]:
    rot = "90" if sx > 0 else "-90"
    R += [(f"r_hub{s}", "#9aa1a8", [sx * 40, 0, 0], f"translate([{sx}*wheel_in_x,axle_y,axle_z]) rotate([0,{rot},0]) rover_wheel_hub();", "Ratas" if sx > 0 else None)]
    R += [(f"r_tyre{s}", "#2b2d31", [sx * 40, 0, 0], f"translate([{sx}*wheel_in_x,axle_y,axle_z]) rotate([0,{rot},0]) translate([0,0,1.2+tol_fit]) rover_tyre();", None)]
    R += [(f"r_side{s}", "#f2790f", [sx * 60, -20, 30], f"rover_side({sx});", "Šoninė plokštė" if sx > 0 else None)]
R += [("r_body", "#eeeeea", [0, 0, 80], "rover_body();", "Kėbulas"),
      ("r_solar", "#1f45bf", [0, 0, 130], "rover_solar();", "Saulės baterijos dangtis"),
      ("r_mast", "#d9eef2", [0, -12, 105], "rover_mast();", "Stiebas"),
      ("r_head", "#d9eef2", [0, -12, 175], "rover_head();", "Kameros galva"),
      ("r_face", "#f2790f", [0, 45, 15], "rover_face();", "Prietaisų blokas"),
      ("r_bumper", "#f2790f", [0, 80, 0], "rover_bumper();", None),
      ("r_button", "#f2790f", [0, 0, 110], "translate(pcb2g(btn_xy)) translate([0,0,pcb_z0+pcb_t+1.5]) button_plunger();", None)]
parts["rover"] = [(n, c, e, RV_HDR + st, l) for n, c, e, st, l in R]

# Arm: static parts + lift group at th=0 + jaws in local frame (pivot at origin, phi=0)
ARM_HDR = """include <{m}/arm/arm_params.scad>
use <{m}/arm/arm_frame.scad> use <{m}/arm/arm_yoke.scad> use <{m}/arm/arm_jaw.scad> use <{m}/arm/arm_pad.scad>
"""
A = [("a_frame", "#2b2d31", [0, 30, 0], "arm_frame();", "Rėmas"),
     ("a_cam", "#9aa1a8", [0, 60, 0], "arm_cam();", "Kumštelis"),
     ("a_deck", "#2b2d31", [0, 30, 45], "arm_deck();", None),
     ("a_servo", "#2647c9", [0, 30, 70], "yc=body_y0+sv_l/2; translate([body_x0,body_y0,Zp-sv_w/2]) cube([sv_h,sv_l,sv_w]); translate([body_x0+sv_tab_s,yc-sv_tab_span/2,Zp-sv_w/2]) cube([sv_tab_t,sv_tab_span,sv_w]);", "Servo MG90S"),
     ("a_yoke", "#8c949c", [0, 45, 95], "arm_yoke();", "Pakėlimo svirtis"),
     ("a_jaw", "#1aa6b3", [0, 0, 0], "arm_jaw();", "Žnyplės"),
     ("a_pad", "#f2790f", [0, 0, 0], "arm_pad();", None)]
parts["arm"] = [(n, c, e, ARM_HDR + st, l) for n, c, e, st, l in A]

def run(job):
    name, scad = job
    p = f"{OUT}/{name}.scad"
    open(p, "w").write(scad.format(m=MECH))
    r = subprocess.run(["openscad", "-o", f"{OUT}/{name}.stl", "--export-format", "binstl", p], capture_output=True, text=True)
    return name, r.returncode, r.stderr[-300:] if r.returncode else ""

jobs = [(n, s) for g in parts.values() for n, c, e, s, l in g]
# echo arm geometry constants + jaw angle table
probe = ARM_HDR + """include <{m}/arm/assembly_arm.scad>
echo(str("ARMK|",Yp,"|",Zp,"|",piv_x,"|",Y_J,"|",theta_max,"|",obj_y));
for(p=[0:5:100]) let(t=p*theta_max/100) echo(str("PHI|",p,"|",t,"|", t>=theta_e?phi_closed:lookup(t,cam_table),"|",max(t>=theta_e?phi_closed:lookup(t,cam_table),phi_ball(40)),"|",th_grab(40)));
"""
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(run, jobs))
bad = [r for r in res if r[1]]
for r in bad: print("FAIL", r)
open(f"{OUT}/probe.scad", "w").write(probe.format(m=MECH).replace("include <%s/arm/arm_params.scad>\n" % MECH, "", 0))
pr = subprocess.run(["openscad", "-o", f"{OUT}/probe.echo", "-D", "show_body=false", f"{OUT}/probe.scad"], capture_output=True, text=True)
lines = [l for l in pr.stderr.splitlines() if "ARMK|" in l or "PHI|" in l]
manifest = {g: [{"name": n, "color": c, "explode": e, "label": l} for n, c, e, s, l in v] for g, v in parts.items()}
manifest["probe"] = [l.split('"')[1] for l in lines]
json.dump(manifest, open(f"{OUT}/parts.json", "w"), indent=1, ensure_ascii=False)
print("exported", len(jobs) - len(bad), "of", len(jobs)); print("\n".join(manifest["probe"][:4]))
