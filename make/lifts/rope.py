# rope.py : a lift's rope and towers out of laser hits. The strip along the lift is cut every 4 m along it and half a meter in height; the best rope is the chain of
# straight, slightly sagging spans that runs through the most hits, with a price per tower. With no hits it still gives a sensible rope: about 11 m up, towers where the ground asks for them
import numpy as np
from numba import njit
from geo import *
DS=4.;DZ=1.
def strip(P,q,g0):   # P: hits x,y,z,class ; returns s,n,z,h over ground of the ones off the ground
    s,n=along(P[:,:2],q);return s,n
def lanes(s,n,h,z,LEN,wmax=6.5):
    # where the two ropes run beside the mapped line: off = a at the bottom, b at the top, w between ropes
    k=(h>5)&(h<45);S=(s[k]/3).astype(int);N=((n[k]+14)/.25).astype(int);hh=h[k]
    ns=int(LEN/3)+1;O=np.zeros((ns,113));O[np.clip(S,0,ns-1),np.clip(N,0,112)]=1
    # a tree fills its spot sideways and downward; ropes and chairs don't: drop 1 m columns that are full from 1.5 m up
    lowk=(h>1.2)&(h<5);T=np.zeros((ns,113));T[np.clip((s[lowk]/3).astype(int),0,ns-1),np.clip(((n[lowk]+14)/.25).astype(int),0,112)]=1
    from scipy import ndimage as nd
    T=nd.maximum_filter(T,(1,5));O=O*(1-T);mid=np.arange(ns)*3+1.5;ok=(mid>25)&(mid<LEN-25);O=nd.maximum_filter(O,(1,3));best=(-1e9,)
    r=np.arange(ns)[ok];f=mid[ok]/LEN;base=O[ok].mean()
    for w in np.arange(3.,wmax+.1,.5):
        for a in np.arange(-3.5,3.6,.5):
            for b in np.arange(-3.5,3.6,.5):
                c=a+(b-a)*f;L=O[r,np.clip(((c-w/2+14)/.25).astype(int),0,112)];R=O[r,np.clip(((c+w/2+14)/.25).astype(int),0,112)];o1=O[r,np.clip(((c-w/2-2+14)/.25).astype(int),0,112)];o2=O[r,np.clip(((c+w/2+2+14)/.25).astype(int),0,112)]
                v=L.sum()+R.sum()-.8*(o1.sum()+o2.sum())-.4*abs(a)-.4*abs(b)
                if v>best[0]:best=(v,a,b,w,L.mean(),R.mean())
    return best
@njit(cache=True)
def dp(G,C,gz,H0,nh,kmin,kmax,Rr,pt,prior,want,lowend):
    # G[i,j] score of rope at height level j over ground gz[i]; levels are H0+j*DZ over the ground; C[i,j] tower evidence
    ni=G.shape[0];B=np.full((ni,nh),-1e18);F=np.zeros((ni,nh,2),np.int32)
    for j in range(nh):
        h=H0+j*1.
        if h>=2.5 and h<=lowend:B[0,j]=0.
    for i in range(1,ni):
        for k in range(1,min(i,kmax)+1):
            i0=i-k
            if k<kmin and i0!=0 and i!=ni-1:continue
            L=k*4.
            for j in range(nh):
                h1=H0+j*1.
                if i==ni-1 and (h1<2.5 or h1>lowend):continue
                z1=gz[i]+h1;bb=B[i,j];b0=-1;tw=(C[i,j]-pt) if i<ni-1 else 0.
                for j0 in range(nh):
                    p=B[i0,j0]
                    if p<-1e17 or p+tw+k*1.2<bb:continue
                    z0=gz[i0]+H0+j0*1.;s=p+tw;ok=True
                    for q in range(1,k+1):
                        u=q/k;z=z0+(z1-z0)*u-L*L/(2*Rr)*u*(1-u);h=z-gz[i0+q]
                        if h<2. :ok=False;break
                        x=h-H0;a=int(x)
                        if a<0 or a+1>=nh:ok=False;break
                        s+=G[i0+q,a]*(1-x+a)+G[i0+q,a+1]*(x-a);e=abs(h-want)
                        s-=prior*(e*e/(e+4.) if h<want else .7*e*e/(e+4.))
                        if h<6. and i0+q>7 and i0+q<ni-7:s-=.12*(6.-h)
                    if ok and s>bb:bb=s;b0=j0
                if b0>=0:B[i,j]=bb;F[i,j,0]=i0;F[i,j,1]=b0
    return B,F
def fit(P,q,B,kind,use=True,hmax=48,kmax=50,Rs=(1500.,),pt=2.5,ow=None,K0=None):
    seg=np.hypot(*np.diff(q,axis=0).T);LEN=seg.sum();ni=int(round(LEN/DS))+1;ds=LEN/(ni-1);cum=np.r_[0,np.cumsum(seg)];sg=np.linspace(0,LEN,ni);cx=np.interp(sg,cum,q[:,0]);cy=np.interp(sg,cum,q[:,1]);gz=B(cx,cy);nh=int(hmax/DZ)+1
    G=np.zeros((ni,nh));C=np.zeros((ni,nh));info={}
    if use and len(P):
        s,n=strip(P,q,None);h=P[:,2]-np.interp(s,sg,gz);hc=h.copy()
        ln=lanes(s,n,h,P[:,2],LEN,8. if kind=='gondola' else 6.5);_,a,b,w,l1,l2=ln;c=n-(a+(b-a)*s/LEN);info.update(a=a,b=b,w=w,left=round(l1,2),right=round(l2,2))
        k=(h>2.5)&(h<hmax-1)&(P[:,3]!=2)&(np.abs(c)<w/2+1.);ii=np.clip(np.round(s[k]/ds).astype(int),0,ni-1);jj=np.clip(np.round(h[k]/DZ).astype(int),0,nh-1);cc=c[k];rope=np.abs(np.abs(cc)-w/2)<.75
        # a hit counts in full when the 2.5 m of air starting 5 m under it are empty (a rope or a chair), hardly at all when they are not (a tree), and less with other clean hits over it (a chair under its rope)
        side=(cc>0).astype(int);O=np.zeros((2,ni+2,nh+12),bool);f=(P[:,3]!=2)&(h>1.)&(h<hmax-1)&(np.abs(c)<w/2+1.5);O[(c[f]>0).astype(int),np.clip(np.round(s[f]/ds).astype(int),0,ni-1)+1,np.floor(h[f]).astype(int)+10]=1
        hk=h[k];fl=np.floor(hk).astype(int)+10;und=np.zeros(len(hk),int)
        for t in(5,6,7):und+=O[side,ii+1,np.clip(fl-t,0,nh+11)]
        cl=(und==0)&(hk>np.where((s[k]<30)|(s[k]>LEN-30),3.,6.));Q=np.zeros((ni,nh));g_=rope&cl;np.add.at(Q,(ii[g_],jj[g_]),1);Q=np.minimum(Q,1.);T_=np.zeros((ni,nh));g_=rope&~cl;np.add.at(T_,(ii[g_],jj[g_]),1);T_=np.minimum(T_,1.)
        above=np.cumsum(Q[:,::-1],1)[:,::-1]-Q;G=np.maximum(Q*np.where(above<=0,1.,np.where(above<=1,.5,.15)),.12*T_);G=np.maximum(G,.4*np.maximum(np.pad(G,((0,0),(1,0)))[:,:-1],np.pad(G,((0,0),(0,1)))[:,1:]))
        X=np.zeros((ni,nh));mid=(np.abs(cc)<w/2-.9)&cl;np.add.at(X,(ii[mid],jj[mid]),1);X=np.minimum(X,4)/4;up=np.cumsum(X[:,::-1],1)[:,::-1];X=np.where(up-X<1.6,X,.2*X);C=np.maximum.reduce([X,np.pad(X,((0,0),(1,0)))[:,:-1],np.pad(X,((0,0),(0,1)))[:,1:]])*pt*.9
    if ow is not None:   # tower places from OpenStreetMap
        for t in ow:
            i=int(round(t/ds))
            for e,v in((0,1.),(-1,.8),(1,.8)):
                if 0<i+e<ni-1:C[i+e]=C[i+e]*.7+pt*(v+.1 if use else v+.6)
    cov=float((G.max(1)>.5).mean()) if use else 0.;pr=.03 if not use else min(.012,max(.003,.06*cov));info['pr']=round(pr,4);best=None
    for R in Rs if K0 is None else ():
        S,F=dp(G,C,gz,0.,nh,4,kmax,R,pt,pr,13. if kind!='bar' else 7.,9.)
        j=int(S[-1].argmax());v=S[-1,j]
        if best is None or v>best[0]:best=(v,R,F,j)
    if K0 is None:
        v,R,F,j=best;K=[(ni-1,j)];i=ni-1
        while i>0:i,j=F[i,j];K.append((int(i),int(j)))
        K=K[::-1]
    else:K=K0;R=Rs[0];v=0.
    zz=np.zeros(ni)
    for (i0,j0),(i1,j1) in zip(K,K[1:]):
        u=np.arange(i1-i0+1)/(i1-i0);L=(i1-i0)*ds;zz[i0:i1+1]=(gz[i0]+j0*DZ)*(1-u)+(gz[i1]+j1*DZ)*u-L*L/(2*R)*u*(1-u)
    hh=zz-gz;hit=np.array([G[i,max(0,int(hh[i]/DZ)):int(hh[i]/DZ)+2].max() for i in range(ni)]) if use else np.zeros(ni);info.update(R=R,score=round(float(v),1),hit=round(float((hit>.5).mean()),2),towers=len(K)-2,arms=int(sum(C[i,max(0,j-1):j+2].max()>pt*.4 for i,j in K[1:-1])),med=round(float(np.median(hh)),1),max=round(float(hh.max()),1))
    kn=[[i*ds,gz[i]+j] for i,j in K]
    if use and len(P):   # then each support to the hits' own height, a tenth of a meter at a time, and the sag
        f=rope&cl;hs=s[k][f];hz=P[k,2][f];b_=np.round(hs/2.).astype(int);o=np.lexsort((-hz,b_));hs,hz,b_=hs[o],hz[o],b_[o];u=np.r_[[True]*(len(b_)>0),b_[1:]!=b_[:-1]].astype(bool);hs,hz=hs[u],hz[u]   # the highest clean hit in every 2 m
        kn,R,info['tuned']=tune(kn,R,hs,hz,sg,gz,[X[max(0,i-1):i+2,max(0,j-1):j+2].max()>=.5 for i,j in K])
    elif len(kn)>2:kn,R,_=tune(kn,R,np.zeros(0),np.zeros(0),sg,gz)
    kn=np.array(kn);zz=rope_at(kn,R,sg);info.update(R=R,med=round(float(np.median(zz-gz)),1),max=round(float((zz-gz).max()),1),min=round(float((zz-gz)[8:-8].min()),1) if ni>20 else 0)
    return dict(s=sg,x=cx,y=cy,g=gz,z=zz,K=K,kn=kn,ds=ds,LEN=LEN,info=info,why=[(round(float(i*ds)),round(float(C[i,max(0,j-1):j+2].max()/pt),2)) for i,j in K[1:-1]])
def rope_at(kn,R,s):
    kn=np.asarray(kn);c=np.clip(np.searchsorted(kn[:,0],s,'right')-1,0,len(kn)-2);a,b=kn[c],kn[c+1];L=b[:,0]-a[:,0];u=np.clip((s-a[:,0])/L,0,1);return a[:,1]+(b[:,1]-a[:,1])*u-L*L/(2*R)*u*(1-u)
def kink(k):   # a rope bends only so much over one tower, and less when a tower holds it down
    m=np.diff(k[:,1])/np.maximum(np.diff(k[:,0]),8.);d=np.diff(m);return (np.maximum(0,-d-.2)+np.maximum(0,d-.1)).sum()
def tune(kn,R,hs,hz,sg,gz,arm=None):
    arm=np.array(arm if arm is not None else [0]*len(kn),bool)   # a tower the scan shows stays
    sm,gm=sg[8:-8],gz[8:-8]
    kn=np.array(kn,float);z0=kn.copy();val=lambda k,r:(1/(1+((hz-rope_at(k,r,hs))/.7)**2)).sum()-.15*np.minimum(np.abs(k[:,1]-np.interp(k[:,0],z0[:,0],z0[:,1])),4).sum()-25*kink(k)-np.maximum(0,6-(rope_at(k,r,sm)-gm)).sum()
    def climb(kn,R,steps):
        b=val(kn,R)
        for st in steps:
            for r in(R/1.3,R*1.3,R/1.1,R*1.1):
                r=min(4000,max(900,r))
                if len(hs) and val(kn,r)>b:b,R=val(kn,r),r
            for i in range(len(kn)):
                for d in(-st,st):
                    k=kn.copy();k[i,1]+=d;v=val(k,R)
                    if v>b:b,kn=v,k
        return kn,R,b
    kn,R,b=climb(kn,R,(1.6,.8,.8,.4,.2))
    while len(hs) and len(kn)>4:      # a support the hits don't ask for goes
        o=[]
        for i in range(1,len(kn)-1):
            if arm[i] or kn[i+1,0]-kn[i-1,0]>170:continue
            k=np.delete(kn,i,0);o.append((val(k,R),i))
        if not o:break
        done=True
        for v,i in sorted(o,reverse=True)[:4]:
            k,r,v=climb(np.delete(kn,i,0),R,(.4,.2))
            if v>b-.7:kn,R,b=k,r,v;arm=np.delete(arm,i);done=False;break
        if done:break
    kn,R,b=climb(kn,R,(.4,.2,.1,.1));e=hz-rope_at(kn,R,hs);return kn,round(float(R)),[int((np.abs(e)<.6).sum()),len(e)]
