import sys,trimesh
for f in sys.argv[1:]:
    m=trimesh.load(f)
    print(f, "watertight",m.is_watertight,"winding",m.is_winding_consistent,"vol %.2f cm3"%(m.volume/1000), "bbox",[round(x,1) for x in m.bounds[0]],[round(x,1) for x in m.bounds[1]])
