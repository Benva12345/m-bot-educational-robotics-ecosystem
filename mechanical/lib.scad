include <params.scad>
module rr2(x0,y0,x1,y1,r){ hull() for(x=[x0+r,x1-r],y=[y0+r,y1-r]) translate([x,y]) circle(r=r,$fn=24); }
// rounded box with filleted top edges (approximated by stacked slabs), vertical corner radius r
module rbox(x0,y0,x1,y1,z0,z1,r=4,rt=4,steps=3){
  hull(){
    translate([0,0,z0]) linear_extrude(0.01) rr2(x0,y0,x1,y1,r);
    for(i=[0:steps]){ a=90*i/steps; ins=rt*(1-cos(a)); zz=z1-rt+rt*sin(a);
      translate([0,0,zz-(i==steps?0.01:0)]) linear_extrude(0.01) rr2(x0+ins,y0+ins,x1-ins,y1-ins,max(0.5,r-ins)); }
  }
}
module tapboss(h,d=7,hole=m3_tap){ difference(){ cylinder(d=d,h=h); translate([0,0,-eps]) cylinder(d=hole,h=h+1);} }
