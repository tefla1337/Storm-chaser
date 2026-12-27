# 8 m cells we want laser points for: buildings near runs and lifts, and 90 m round every lift end
import sys,re,numpy as np
from near import *
from rasterio.features import rasterize
from shapely.geometry import box
def want(m):
    O=load(m);R=ln(m,'runs').union(ln(m,'lifts'));w,h=D[m]['w'],D[m]['h'];G=[]
    for i,n,t,P in O:
        if P.distance(R)<100 and P.area>5:G.append(P.buffer(12))
    for r in D[m]['lifts']:
        q=[(float(x),float(y)) for x,y in re.findall(r'(-?[\d.]+) (-?[\d.]+)',r[1])]
        for p in(q[0],q[-1]):G.append(Point(p).buffer(90))
    W=rasterize([(g,1) for g in G],out_shape=(h//8+2,w//8+2),transform=(8,0,0,0,8,0),all_touched=True).astype(bool)
    return W
if __name__=='__main__':
    for m in D:W=want(m);print(m,W.sum()*64/1e6,'km2')
