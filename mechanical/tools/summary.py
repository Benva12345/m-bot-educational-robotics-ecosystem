import re,sys,trimesh,os
G=sys.argv[1]
qty={'chassis':1,'engine_cover':1,'wheel_hub':2,'tyre':2,'caster_cap':1,'motor_clamp':2,'button_plunger':1,'top_shell':1,'face':1,'blade':1}
mat={'chassis':'PETG','engine_cover':'PLA+','wheel_hub':'PETG','tyre':'TPU 95A','caster_cap':'PETG','motor_clamp':'PETG','button_plunger':'PLA+','top_shell':'PLA+','face':'PLA+','blade':'PLA+'}
dens={'PETG':1.27,'PLA+':1.24,'TPU 95A':1.21}
tg=0;tt=0;byM={}
print("| part | qty | material | solid cm3 | solid g (100%) | sliced g each | time each | total g | total h |")
print("|---|---|---|---|---|---|---|---|---|")
for p,q in qty.items():
    m=trimesh.load(f'stl/{p}.stl'); v=m.volume/1000
    t=open(f'{G}/{p}.gcode').read()
    g=float(re.search(r'total filament used \[g\] = ([\d.]+)',t).group(1))
    tm=re.search(r'estimated printing time \(normal mode\) = (.*)',t).group(1)
    h=0
    for n,u in re.findall(r'(\d+)([dhms])',tm): h+={'d':24,'h':1,'m':1/60,'s':1/3600}[u]*int(n)
    print(f"| {p} | {q} | {mat[p]} | {v:.1f} | {v*dens[mat[p]]:.1f} | {g:.1f} | {tm} | {g*q:.1f} | {h*q:.2f} |")
    tg+=g*q; tt+=h*q; byM[mat[p]]=byM.get(mat[p],0)+g*q
print(f"TOTAL {tg:.1f} g, {tt:.1f} h", {k:round(v,1) for k,v in byM.items()})
