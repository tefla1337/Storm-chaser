# Is our reading of WindNinja's angle right? This solver's correction is a gradient, so the change it makes should have little spin; a flipped sideways part would show as spin.
import sys,numpy as np;sys.path.insert(0,'/tmp/w/wn')
from snow import field
for n in('jackson','altabird','copper'):
    for a,(ex,ey) in {0:(0,-1),90:(-1,0)}.items():
        s,u,v,H=field(f'/tmp/w/wn/o/p-{n}',str(float(a)));m=(slice(20,-20),)*2
        U0=np.median(s);du,dv=u-ex*U0,v-ey*U0
        out=[]
        for f in(1,-1):
            p,q=(du*f,dv) if a==0 else (du,dv*f)       # flip the part across the wind
            curl=np.gradient(q,axis=1)+np.gradient(p,axis=0);div=np.gradient(p,axis=1)-np.gradient(q,axis=0);out.append(round(float(curl[m].std()/div[m].std()),2))
        print(n,a,'spin/spread as read, flipped:',out)
