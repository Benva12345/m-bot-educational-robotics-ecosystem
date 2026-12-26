import subprocess,itertools,trimesh,os,tempfile
os.chdir(os.path.dirname(os.path.abspath(__file__)))
pairs = """body chassis, body face, body solar, body mast, body head, body plunger, body sideR, body sideL, body wheelR, body wheelL, body pcb, body aa, body motorR, body clampR,
solar wheelR, solar wheelL, solar aa, solar mast, solar plunger, solar head,
mast head, mast pcb, mast chassis, mast plunger, mast aa, head plunger,
face chassis, face bumper, face wheelR, face ustr, face us, bumper chassis, bumper wheelR, bumper ustr,
sideR wheelR, sideL wheelL, sideR chassis, sideR pcb, wheelR chassis, wheelR motorR, wheelR cap, chassis aa, chassis pcb, plunger pcb"""
out=tempfile.mktemp(suffix='.stl')
for p in pairs.replace('\n',' ').split(','):
    a,b=p.split()
    if os.path.exists(out): os.remove(out)
    r=subprocess.run(['openscad','-D',f'a="{a}"','-D',f'b="{b}"','-o',out,'interf.scad'],capture_output=True,text=True)
    if not os.path.exists(out):
        print(f"{a}+{b}: {'none' if 'empty' in r.stderr else 'ERROR '+r.stderr[-200:]}"); continue
    m=trimesh.load(out); v=abs(m.volume)/1000
    print(f"{a}+{b}: {v:.3f} cm3 bbox {m.bounds.round(1).tolist()}" if v>0.0005 else f"{a}+{b}: contact only")
