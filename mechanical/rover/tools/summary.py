import re,sys,os
G=sys.argv[1]
rows=[('chassis',1,'PETG (grey)','shared'),('motor_clamp',2,'PETG (grey)','shared'),('caster_cap',1,'PETG (grey)','shared'),('button_plunger',1,'PLA (orange)','shared'),
('rover_body',1,'PLA (white/light grey)','rover'),('rover_solar',1,'PLA (blue)','rover'),('rover_face',1,'PLA (orange)','rover'),('rover_bumper',1,'PLA (orange)','rover'),
('rover_side_R',1,'PLA (orange)','rover, optional'),('rover_side_L',1,'PLA (orange)','rover, optional'),('rover_mast',1,'PETG (natural)','rover'),('rover_head',1,'PETG (natural)','rover'),
('rover_wheel_hub',2,'PETG (grey)','rover'),('rover_tyre',2,'TPU 95A (dark grey)','rover')]
tg=tt=0
print("| part | qty | material | group | g each | time each | total g | total h |\n|---|---|---|---|---|---|---|---|")
for p,q,m,grp in rows:
    t=open(f'{G}/{p}.gcode').read()
    g=float(re.search(r'total filament used \[g\] = ([\d.]+)',t).group(1))
    tm=re.search(r'estimated printing time \(normal mode\) = (.*)',t).group(1)
    h=sum({'d':24,'h':1,'m':1/60,'s':1/3600}[u]*int(n) for n,u in re.findall(r'(\d+)([dhms])',tm))
    print(f"| {p} | {q} | {m} | {grp} | {g:.1f} | {tm} | {g*q:.1f} | {h*q:.2f} |")
    tg+=g*q; tt+=h*q
print(f"\nFull rover robot: **{tg:.1f} g, {tt:.1f} h**")
