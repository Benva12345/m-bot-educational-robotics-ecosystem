#!/usr/bin/env python3
"""Arm rev 2 checks: kinematics, interference, sonar cones, blocked fraction, grip force, tipping.
Needs openscad, numpy, trimesh, manifold3d.  Usage: python3 tools/sim.py [meshdir]"""
import subprocess, sys, os, re, json, tempfile, numpy as np, trimesh, manifold3d as mf
ARM = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MECH = os.path.dirname(ARM)
D = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()
def scad(name, text):
    p = f'{D}/{name}.scad'; open(p, 'w').write(text)
    r = subprocess.run(['openscad', '-o', f'{D}/{name}.stl', p], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr)
    return r.stderr
def use(f, call): return f'use <{MECH}/{f}>\n{call}'
PARTS = {'arm_frame': ('arm/arm_frame.scad','arm_frame();'), 'arm_cam': ('arm/arm_frame.scad','arm_cam();'),
 'arm_deck': ('arm/arm_frame.scad','arm_deck();'), 'arm_yoke': ('arm/arm_yoke.scad','arm_yoke();'),
 'arm_jaw': ('arm/arm_jaw.scad','arm_jaw();'), 'arm_pad': ('arm/arm_pad.scad','arm_pad();'),
 'chassis': ('chassis.scad','chassis();'), 'face': ('face.scad','face();'), 'rface': ('rover/rover_face.scad','rover_face();'),
 'shell': ('top_shell.scad','top_shell();'), 'cover': ('engine_cover.scad','engine_cover();'),
 'rbody': ('rover/rover_body.scad','rover_body();'), 'solar': ('rover/rover_solar.scad','rover_solar();'),
 'sideR': ('rover/rover_side.scad','rover_side(1);'), 'sideL': ('rover/rover_side.scad','rover_side(-1);'),
 'mast': ('rover/rover_mast.scad','rover_mast();'), 'head': ('rover/rover_head.scad','rover_head_final();')}
for n,(f,c) in PARTS.items(): scad(n, use(f,c))
out = scad('p', f'include <{ARM}/arm_params.scad>\necho(P=[Yp,Zp,Y_J,piv_x,obj_y,theta_e,theta_max,phi_open,phi_closed,sp_k,sp_free,tail,anchor]);\n'
    'echo(T=[for(i=[0:40]) [phi_open+(phi_closed-phi_open)*i/40, cam_theta(phi_open+(phi_closed-phi_open)*i/40)]]);\ncube(1);\n'
    'union(){}\n')
P = json.loads(re.search(r'ECHO: P = (.*)', out).group(1)); T = np.array(json.loads(re.search(r'ECHO: T = (.*)', out).group(1)))
Yp,Zp,Y_J,PX,OY,TE,TMAX,PHO,PHC,K,L0,TAIL,ANCH = P
tm = {n: trimesh.load(f'{D}/{n}.stl') for n in PARTS}
# servo envelope + wheels + floor
def man(m): return mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32), np.asarray(m.faces,np.uint32)))
def box(a,b): m = trimesh.creation.box(extents=np.subtract(b,a)); m.apply_translation(np.add(a,b)/2); return m
tm['servo'] = trimesh.util.concatenate([box((9,Yp-6,Zp-6.1),(31.7,Yp+16.8,Zp+6.1))])
tm['servo_tab'] = box((24.9,Yp-6+11.4-16.15,Zp-6.1),(27.4,Yp-6+11.4+16.15,Zp+6.1))
for s in (1,-1):
    w = trimesh.creation.cylinder(radius=32.5, height=22, sections=96); w.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0]))
    w.apply_translation((s*(38.8+11),109.5,32.5)); tm['wheel'+('R' if s>0 else 'L')] = w
tm['floor'] = box((-80,100,-20),(80,260,0.5))
def T4(rz=0, t=(0,0,0)):
    M = trimesh.transformations.rotation_matrix(np.radians(rz),[0,0,1]); M[:3,3] = t; return M
def lift(th): return trimesh.transformations.rotation_matrix(np.radians(th),[1,0,0],[0,Yp,Zp])
MIR = np.diag([-1.0,1,1,1])
def posed(name, th=0, phi=PHO):
    """moving part in robot coordinates"""
    if name=='yoke': m = tm['arm_yoke'].copy(); m.apply_transform(lift(th)); return m
    base, side = name[:-1], name[-1]
    m = tm['arm_'+base].copy(); M = lift(th) @ (MIR if side=='L' else np.eye(4)) @ T4(-phi,(PX,Y_J,0))
    m.apply_transform(M); 
    if side=='L' and m.volume < 0: m.invert()
    return m
def phi_cam(th): return float(np.interp(th, T[:,1], T[:,0])) if th < TE else 0.0
def phi_at(th, phi_obj=None):
    c = phi_cam(th)
    return max(c, PHC if phi_obj is None else phi_obj)
def vol(a,b): return (a ^ b).volume()
MOV = ['yoke','jawR','jawL','padR','padL']
STATIC = ['arm_frame','arm_cam','arm_deck','servo','servo_tab']
ROBOT = {'tractor':['chassis','face','shell','cover','wheelR','wheelL'],
         'rover':['chassis','rface','rbody','solar','mast','head','sideR','sideL','wheelR','wheelL']}
mans = {n: man(tm[n]) for n in tm}
ALL_ROBOT = sorted(set(ROBOT['tractor']+ROBOT['rover']))
def ball(d, th=0, th_c=0):
    b = trimesh.creation.icosphere(subdivisions=4, radius=d/2); b.apply_translation((0,Y_J+OY,d/2))
    if th > th_c: b.apply_transform(lift(th) @ np.linalg.inv(lift(th_c)))
    return b
def contact_phi(d):
    lo,hi = PHC, PHO    # hi = free, lo = overlapping
    B = man(ball(d))
    def touching(ph): return any(vol(man(posed('pad'+s,0,ph)),B) > 0.5 for s in 'RL')
    for _ in range(12):
        mid=(lo+hi)/2
        if touching(mid): lo=mid
        else: hi=mid
    return hi
res = {}
print('== static arm parts vs robot and floor')
bad = [f'{a}+{b} {vol(mans[a],mans[b]):.1f}' for a in STATIC for b in ALL_ROBOT+['floor'] if vol(mans[a],mans[b])>1]
print(' ', bad or 'no overlap > 1 mm3')
PHI = {d: contact_phi(d) for d in (20,25,30,40,45)}
GRAB = {d: float(np.interp(-PHI[d], -T[:,0], T[:,1])) for d in PHI}
print('== object contact angle / arm angle at grab:', {d:(round(PHI[d],1), round(GRAB[d],1)) for d in PHI})
def moving_check(th, phi):
    m = {n: man(posed(n,th,phi)) for n in MOV}; bad=[]
    for a in MOV:
        for b in STATIC+ALL_ROBOT+['floor']:
            v = vol(m[a],mans[b])
            if v > 1: bad.append(f'{a}+{b} {v:.1f}')
    for a,b in [('jawR','yoke'),('jawL','yoke'),('padR','yoke'),('padL','yoke'),('jawR','jawL'),('padR','padL'),('padR','jawL')]:
        v = vol(m[a],m[b])
        if v > (60 if (a,b)==('padR','padL') else 1): bad.append(f'{a}+{b} {v:.1f}')
    return m, bad
print('== moving parts, empty claw (pos 0..100)')
for pos in (0,3,6,9,12,15,25,50,75,100):
    th = TMAX*pos/100
    m,bad = moving_check(th, phi_at(th))
    print(f'  pos {pos:3d} th {th:5.1f} phi {phi_at(th):4.1f}:', ', '.join(bad) or 'no overlap > 1 mm3')
print('== moving parts holding balls')
for d in (20,30,45):
    for pos in (0,10,25,50,75,100):
        th = TMAX*pos/100; held = th >= GRAB[d]; ph = max(phi_cam(th), PHI[d])
        m,bad = moving_check(th, ph)
        B = man(ball(d, th, GRAB[d]) if held else ball(d))
        for n in ['yoke']+STATIC+ALL_ROBOT+(['jawR','jawL'] if True else []):
            v = vol(B, m[n] if n in m else mans[n])
            if v > 3: bad.append(f'ball+{n} {v:.0f}')
        print(f'  d {d} pos {pos:3d}:', ', '.join(bad) or 'no overlap > 1 mm3')
# ---- sonar cones ----
def cone(x, r0=0.0, length=600):
    c = mf.Manifold.cylinder(length, max(r0,0.01), r0+length*np.tan(np.radians(15)), 96)
    return c.rotate((-90,0,0)).translate((x,165.5,32))
def arm_meshes(th, phi):
    return [tm[n] for n in STATIC] + [posed(n,th,phi) for n in MOV]
print('== sonar cone (apex at transducer face, +/-15 deg, 60 cm): arm volume inside, mm3; [r8 = cone starting at the 16 mm aperture]')
for pos in (0,100):
    th = TMAX*pos/100
    for r0 in (0,8):
        v = {}
        for n,m in zip(STATIC+MOV, arm_meshes(th, phi_at(th))):
            a = man(m); vv = sum(vol(a,cone(x,r0)) for x in (-13,13))
            if vv > 0.5: v[n]=round(vv,1)
        print(f'  pos {pos} r0={r0}:', v or 'clear')
rng = np.random.default_rng(1)
def rays(n=1500):
    c = 1-rng.random(n)*(1-np.cos(np.radians(15))); a = rng.random(n)*2*np.pi; s = np.sqrt(1-c*c)
    return np.c_[s*np.cos(a), c, s*np.sin(a)]
def blocked(meshes):
    tris = np.concatenate([m.triangles for m in meshes]); R = rays(); fr=[]
    for x in (-13,13):
        O = np.array((x,165.5,32.0)); hit = np.zeros(len(R),bool)
        for i in range(0,len(tris),2000):
            t = tris[i:i+2000]; e1 = t[:,1]-t[:,0]; e2 = t[:,2]-t[:,0]; tv = O-t[:,0]; q = np.cross(tv,e1)
            pv = np.cross(R[:,None,:], e2[None,:,:]); det = (pv*e1).sum(-1); ok = np.abs(det)>1e-9; inv = np.where(ok,1/np.where(ok,det,1),0)
            u = (pv*tv).sum(-1)*inv; v = (R@q.T)*inv; dist = (q*e2).sum(-1)*inv
            hit |= (ok & (u>=0) & (v>=0) & (u+v<=1) & (dist>1) & (dist<600)).any(1)
        fr.append(hit.mean())
    return fr
print('== blocked fraction of the cone (left, right): arm only | with a 40 mm ball')
for pos in (0,10,25,50,60,75,90,100):
    th = TMAX*pos/100; ph = phi_at(th, PHI[40]) if th>=GRAB[40] else phi_at(th)
    ms = arm_meshes(th, ph)
    a = blocked(ms); b = blocked(ms+[ball(40,th,GRAB[40])]) if th>=GRAB[40] else None
    print(f'  pos {pos:3d}: {a[0]*100:4.0f}% {a[1]*100:4.0f}%' + (f' | {b[0]*100:4.0f}% {b[1]*100:4.0f}%' if b else ''))
# ---- grip force ----
def rel(p,ph): c,s = np.cos(np.radians(ph)), np.sin(np.radians(ph)); return np.array((p[0]*c+p[1]*s, -p[0]*s+p[1]*c))
def spring(ph):
    a = rel(TAIL,ph); b = np.array((ANCH[0]-PX, ANCH[1])); v = b-a; L = np.linalg.norm(v); F = K*(L-L0)
    h = abs(a[0]*v[1]-a[1]*v[0])/L
    return F, F*h     # spring force N, closing moment Nmm
print('== grip force per pad (N), nominal and +/-50 % spring')
for d in (20,30,45):
    F,M = spring(PHI[d]); c = rel((-14,34),PHI[d]); lever = c[1]     # contact ahead of the pivot
    lever = OY
    print(f'  {d} mm: spring {F:.2f} N, pad force {M/lever:.2f} N ({0.5*M/lever:.2f}-{1.5*M/lever:.2f})')
Mmax = max(spring(p)[1] for p in np.linspace(PHC,PHO,80))
print(f'  max closing moment {Mmax:.1f} Nmm: at the lip tip (30 mm) {Mmax/30*1.5:.2f} N, finger trapped 10 mm from the pivot {Mmax/10*1.5:.2f} N (+50 % spring)')
# cam / servo torque (energy method)
E = lambda ph: 0.5*K*(np.linalg.norm(np.array((ANCH[0]-PX,ANCH[1]))-rel(TAIL,ph))-L0)**2*2
tq = (E(PHO)-E(PHC))/1000/np.radians(TE)
print(f'  cam energy {E(PHO)-E(PHC):.1f} mJ -> {tq*10.197:.2f} kg.cm frictionless, about {1.8*tq*10.197:.2f} with friction')
json.dump({'PHI':PHI,'GRAB':GRAB}, open(f'{D}/grip.json','w'))
