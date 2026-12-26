import json,numpy as np
from solve import H
from scipy.ndimage import gaussian_filter,map_coordinates as mc
D=np.load('dem.npy',mmap_mode='r');ox=1900;oy=2850;Z=np.array(D[(oy-768)*2:(3250-768)*2,(ox-768)*2:(2400-768)*2]);G=gaussian_filter(Z,3);gy,gx=np.gradient(G,.5)
def gr(x,y): return [float(mc(g,[[(y-oy)*2],[(x-ox)*2]],order=1)[0]) for g in(gx,gy)]
R=json.load(open('marks.json'))
def down(p,n,step=2.,mom=.75,d0=None):
    q=[];d=np.array(d0 if d0 is not None else [0,0.]);p=np.array(p,float)
    for _ in range(int(n/step)):
        g=-np.array(gr(*p));l=np.hypot(*g)
        if l<.12:break
        d=mom*d+(1-mom)*g/l;d/=np.hypot(*d);p=p+d*step;q.append(p.copy())
    return q
def up(p,n=40,step=1.5,d0=None):  # back up to the crest
    q=[];d=np.array(d0,float);p=np.array(p,float)
    for _ in range(int(n/step)):
        g=np.array(gr(*p));l=np.hypot(*g)
        if l<.35:break
        d=.7*d+.3*g/l;d/=np.hypot(*d);p=p+d*step;q.append(p.copy())
    return q
out={}
nm={'FZ Shoulder':'Forbidden Zone: The Shoulder','FZ Baby Triple':'Forbidden Zone: Baby Triple','FZ Girlfriend':'Forbidden Zone: Girlfriend Chute','FZ Center':'Forbidden Zone: Center Line','Reef Chute':'Forbidden Zone: Reef Chute','Elevator':'Elevator Shaft','Ivory Tower':'Ivory Tower','Death Chute':'Death Chute'}
for k,n in nm.items():
    m=sorted(R[k]);P=[np.array(q[1:3]) for q in m]
    d=P[0]-P[-1];d/=np.hypot(*d);U=up(P[0],d0=d)[::-1];e=P[-1]-P[0];e/=np.hypot(*e);W=down(P[-1],110,d0=e);L=np.array(U+P+W);h=H(L[:,0],L[:,1]);s=np.r_[0,np.hypot(*np.diff(L,axis=0).T).cumsum()]
    sl=[np.degrees(np.arctan2(h[i]-np.interp(s[i]+8,s,h),8)) for i in range(len(s)) if s[i]+8<=s[-1]]
    out[n]=L.round(1).tolist();print(f'{n:36} top {L[0].round(0)} {h[0]*3.281:.0f} ft -> {L[-1].round(0)} {h[-1]*3.281:.0f} ft, steepest over 25 ft: {max(sl):.0f} deg; up {len(U)} pts')
json.dump(out,open('lines.json','w'))
