// "Mars rock" sample: 30 mm wide, faceted, flat bottom. Print as is, 2 walls, 0 % infill (about 7 g).
module mars_rock(){
  intersection(){
    cube([30,30,60],center=true);
    translate([0,0,13]) hull(){
      for(p=[[15,3,0],[11,13,3],[-2,15,-2],[-13,10,1],[-15,-4,-1],[-9,-13,4],[5,-15,0],[14,-8,-3],
             [8,6,14],[-7,8,12],[-9,-6,15],[6,-7,12],[0,0,17],[10,8,-13],[-10,9,-13],[-10,-10,-13],[10,-9,-13]]) translate(p) cube(0.1,center=true);
    }
  }
}
mars_rock();
