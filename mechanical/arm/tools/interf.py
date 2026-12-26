import subprocess,os,tempfile,trimesh
os.chdir(os.path.dirname(os.path.abspath(__file__)))
out=tempfile.mktemp(suffix='.stl')
def run(a,b,th=0,phio=0,obj=0):
    if os.path.exists(out): os.remove(out)
    r=subprocess.run(['openscad','-D',f'a="{a}"','-D',f'b="{b}"','-D',f'th={th}','-D',f'phio={phio}','-D',f'obj={obj}','-o',out,'interf.scad'],capture_output=True,text=True)
    if not os.path.exists(out): return 0 if 'empty' in r.stderr else r.stderr[-300:]
    return abs(trimesh.load(out).volume)
def show(label,pairs,**kw):
    bad=[]
    for a,b in pairs:
        v=run(a,b,**kw)
        if isinstance(v,str): bad.append(f"{a}+{b} ERROR {v}")
        elif v>1: bad.append(f"{a}+{b} {v:.0f}mm3")
    print(f"{label}: {', '.join(bad) if bad else 'no overlap > 1 mm3'}",flush=True)
static=[('frame',x) for x in ('chassis','face','rface','wheels','irwin','floor','eyes','servo')]
show('static',static)
moving=[(m,x) for m in ('yoke','jawR','jawL','spring') for x in ('frame','chassis','face','rface','wheels','floor','servo')]+[('jawR','yoke'),('jawL','yoke'),('jawR','jawL'),('spring','yoke')]
# empty claw (closes fully) and each ball size, at 0..100 %
for pos in (0,10,25,50,75,100):
    show(f'pos {pos:3d} empty',moving+([('yoke','eyes'),('jawR','eyes'),('jawL','eyes'),('spring','eyes')] if pos==0 else []),th=0.4*pos)
for d,p in ((30,7.6),(40,16.4),(45,20.8)):
    for pos in (25,100):
        show(f'pos {pos:3d} ball {d}',[('jawR','ball'),('jawL','ball'),('spring','ball'),('yoke','ball'),('frame','ball'),('face','ball'),('rface','ball')],th=0.4*pos,phio=p,obj=d)
