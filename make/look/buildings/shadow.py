import numpy as np,math
from scipy.optimize import brentq
import json
from PIL import Image
from near import *
def hmap(m):
    # base heights: tiles
    import os
    T=json.load(open(f'/home/user/maps/maps/{m}-tiles.json'))['t'];C={}
    def z(x,y):
        i,j=int(x//768),int(y//768)
        if (i,j) not in C:
            q=[t for t in T if t[0]==i and t[1]==j][0];p=np.array(Image.open(f'/home/user/maps/maps/{m}-t{i}_{j}-h.png').convert('RGB')).astype('f4');C[i,j]=q[4]+(p[...,0]*256+p[...,1])*.02
        h=C[i,j];a=min((x-i*768)/2,h.shape[1]-1);b=min((y-j*768)/2,h.shape[0]-1);return float(h[int(round(b)),int(round(a))])
    return z
def el(az,dec,lat):
    A,d,l=map(math.radians,(az,dec,lat));f=lambda e:math.sin(l)*math.sin(e)+math.cos(l)*math.cos(e)*math.cos(A)-math.sin(d);return math.degrees(brentq(f,.03,1.5))
def h(m,roof,tip,base,dec,lat,az=None):
    z=hmap(m);dx,dy=roof[0]-tip[0],roof[1]-tip[1];L=math.hypot(dx,dy);a=az or (math.degrees(math.atan2(dx,-dy))%360);e=el(a,dec,lat);print(m,'sun az %.0f el %.1f L %.1f drop %.1f roof above base %.1f'%(a,e,L,z(*tip)-z(*base),z(*tip)+L*math.tan(math.radians(e))-z(*base)))
if __name__=='__main__':
    h('altabird',(1394.5,2559),(1391,2537.5),(1407,2585),-11.5,40.57);h('altabird',(1445,2562),(1443.7,2548.5),(1433,2589),-11.5,40.57)
    h('abasin',(1916,2067),(1906.5,2062.5),(1921,2081),-.3,39.63)
    h('copper',(1104.5,934),(1101,930.3),(1110,962),8.4,39.49);h('copper',(1097,950.5),(1094,947.7),(1110,962),8.4,39.49)
    h('copper',(1286,5452.5),(1275,5447),(1293,5464),8.4,39.46)
    # Aerie, Oct 30 2025: shadows of the roof's NW corner and Aug 31 2023
    h('copper',(2661,2392),(2650,2371),(2690,2425),-14,39.48)
    z=hmap('altabird');print('nest ground',[(x,y,round(z(x,y),1)) for x,y in((1394,2558),(1420,2558),(1445,2562),(1394,2585),(1420,2585),(1445,2588),(1407,2600))])
    z=hmap('copper');print('aerie ground',[(x,y,round(z(x,y),1)) for x,y in((2660,2393),(2690,2412),(2665,2446),(2640,2440),(2650,2405),(2672,2425))],'barn',[(x,y,round(z(x,y),1)) for x,y in((1425,3358),(1446,3366),(1436,3393),(1414,3385))],'tucker',[(x,y,round(z(x,y),1)) for x,y in((1286,5452),(1301,5452),(1301,5464),(1286,5464))])
