#!/usr/bin/env python3
"""Static tipping margin about the drive (front) axle, Y = 109.5. All masses are estimates (g, Y mm, Z mm)."""
import numpy as np
AXLE, YP, ZP = 109.5, 151, 54
robot = {'chassis':(70,80,14),'shell':(52,70,40),'face':(16,152,30),'wheels+tyres':(68,109.5,32),'TT motors':(60,92,32),
 '4xAA cells':(100,94,54),'AA box':(15,94,54),'PCB':(30,30,19),'sensor boards':(15,155,28),'screws':(25,80,30),
 'caster':(10,14,8),'cover, clamps, plunger':(15,90,55),'wiring':(10,70,30)}
# rev 2 module: printed grams from the slicer, bought parts estimated
fixed = {'plate+cam':(6.3,168,26),'deck':(6.3,152,50),'MG90S servo':(13.4,156,54),'module screws':(6,165,40)}
def lifted(g, y, z, th):
    c,s = np.cos(np.radians(th)), np.sin(np.radians(th))
    return (g, YP+(y-YP)*c-(z-ZP)*s, ZP+(y-YP)*s+(z-ZP)*c)
def moving(th): return [lifted(6.3,171,30,th), lifted(4.8+3.0+4,197,12,th)]     # yoke; jaws+pads+their screws
def total(parts):
    m = sum(p[0] for p in parts); return m, sum(p[0]*p[1] for p in parts)/m, sum(p[0]*p[2] for p in parts)/m
m,y,z = total(list(robot.values())); print(f'robot without arm: {m:.0f} g, CG Y {y:.1f} (caster share {(AXLE-y)/(AXLE-14)*100:.0f} %), Z {z:.0f}')
rest0 = m*(AXLE-y)
def run(label, fixed, moving, objy, objz, angles, load):
    worst = None
    for th in angles:
        parts = list(fixed)+moving(th)
        over = sum(g*(yy-AXLE) for g,yy,_ in parts); l = lifted(load,objy,objz,th); over += l[0]*(l[1]-AXLE)
        M = m+sum(p[0] for p in parts)+load
        h = total(list(robot.values())+parts+[l])[2]
        r = (rest0/over, th, (rest0-over)/(M*h), (rest0-sum(g*(yy-AXLE) for g,yy,_ in parts))/max(l[1]-AXLE,1))
        if worst is None or r[0] < worst[0]: worst = r
    print(f'{label}, load {load} g: worst margin {worst[0]:.2f}x at arm {worst[1]:.0f} deg; caster lifts above {worst[2]:.2f} g braking; max static load {worst[3]:.0f} g')
# rev 1: servo in front of the face, claw further out, lift axis Y 179.5 / Z 13.5
def lifted1(g,y,z,th):
    c,s=np.cos(np.radians(th)),np.sin(np.radians(th)); return (g,179.5+(y-179.5)*c-(z-13.5)*s,13.5+(y-179.5)*s+(z-13.5)*c)
for load in (10,40):
    r1fix=[(11.9,185,14),(13.4,185,13.5),(5,172,22)]
    over = lambda th: sum(g*(yy-AXLE) for g,yy,_ in r1fix+[lifted1(4.4,200,14,th),lifted1(6.4+3,235,18,th),lifted1(load,251.5,20,th)])
    worst=max(range(0,41,5),key=over); print(f'rev 1, load {load} g: worst margin {rest0/over(worst):.2f}x')
    run('rev 2', list(fixed.values()), moving, 216, 20, range(0,76,3), load)
