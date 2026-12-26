# four numbers for hollows and humps on 3 m averages, Snowbird half; table refitted around them. fit2.py
import sys;sys.path.insert(0,'/root/w/src');import numpy as np,scipy.ndimage as nd,multiprocessing as mp,itertools;from newsnow import *;from nasa3 import nmean
g,sn,D,op=[np.load(f'/tmp/w-{k}.npy',mmap_mode='r') for k in('g','sn','D','op')];H,W=g.shape;W0=6000;Df=np.load('/tmp/r-Df.npy',mmap_mode='r');T0=np.load('/root/w/newrule.npz')['T'];CS=(.4,.6,.8,1.,1.3,1.7,2.3)
def go(a):
    # 3 m averages, for each c, of the evened-out amount already times the table; hollow and hump parts apart by the 3 m sign, eased like the live rule
    y0,y1,x0,x1=a;p=150;Y,Z,U,V=max(0,y0-p),min(H,y1+p),max(0,x0-p),min(W,x1+p);q=np.array(g[Y:Z,U:V]);d=np.array(Df[Y:Z,U:V]);d=np.where(d>0,d,1.9).astype('f4');B,f,w=bands(q);t=table(T0,f,w);r5=G(q,10)-q;h=np.clip(nd.uniform_filter(r5,6)/.1+.5,0,1)
    k=(slice(y0-Y,y1-Y),slice(x0-U,x1-U));c3=lambda v:v[k].reshape((y1-y0)//6,6,(x1-x0)//6,6).mean((1,3));o=[c3(t*d),c3(sl(G(q,6))),c3(r5)]
    for c in CS:r=fill(B,d,c)*t;o+=[c3(r*h),c3(r*(1-h))]
    return a,np.array(o,'f4')
if __name__=='__main__':
    J=[(y,min(y+1200,H//6*6),x,min(x+1200,W0)) for y in range(0,H//6*6,1200) for x in range(0,W0,1200)];J=[j for j in J if op[j[0]:j[1],j[2]:j[3]].any()];h,w=H//6,W0//6;Z=np.full((3+2*len(CS),h,w),np.nan,'f4')
    with mp.Pool(4) as p:
        for a,o in p.imap_unordered(go,J):Z[:,a[0]//6:a[1]//6,a[2]//6:a[3]//6]=o
    c3=lambda v:np.concatenate([np.asarray(v[y*6:min(y+200,h)*6,:W0]).reshape(-1,6,w,6).mean((1,3)) for y in range(0,h,200)]).astype('f4');ok=(c3(op)>.99)&(c3(D)>.5)&np.isfinite(Z[0]);s=c3(sn);d3=c3(Df)
    an=lambda v:v-nmean(np.where(ok,v,0),ok,31);y=an(np.where(ok,s-d3,0));b=an(np.where(ok,Z[0]-d3,0));rr,s3=Z[2],Z[1];np.savez('/tmp/fit2.npz',Z=Z,ok=ok,s=s,d3=d3)
    k=ok&(s3<41)&(abs(rr)>.15);F=[an(np.where(ok,z,0))[k] for z in Z[3:]];yy=(y-b)[k];hol=rr[k]>.3;hum=rr[k]<-.3;res=[]
    for i,ch in enumerate(CS):
        for j,cu in enumerate(CS):
            A=np.c_[F[2*i],F[2*j+1]];e=np.linalg.lstsq(A,yy,rcond=None)[0];m=(yy-A@e)**2;res.append((float(m.mean()),ch,cu,e.round(3),float(m[hol].mean()),float(m[hum].mean())))
    res.sort(key=lambda q:q[0])
    for r in res[:6]:print('miss %.4f hollows c %.1f humps c %.1f a %s | hollows %.4f humps %.4f'%r)
