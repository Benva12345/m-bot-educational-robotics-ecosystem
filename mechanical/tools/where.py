import sys,trimesh,numpy as np
m=trimesh.load(sys.argv[1]); v=m.vertices
from collections import Counter
c=Counter(tuple((np.floor(p/ 8)*8).astype(int)) for p in v)
for k,n in c.most_common(12): print(k,n)
