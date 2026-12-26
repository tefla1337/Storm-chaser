"""Winter trees built branch by branch, in meters. Each model returns (vertices, triangles, material per triangle, albedo tweak per triangle).
Materials: 0 needles, 1 snow, 2 bark. Shapes follow dated trip-report photos of the mountains themselves (see SOURCES in HOWTO.md)."""
import numpy as np
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes

class Bag:
    def __init__(s): s.v=[];s.m=[];s.t=[]
    def tri(s,a,b,c,mat,tint):            # arrays (n,3)
        n=len(a); s.v.append(np.stack([a,b,c],1).reshape(-1,3)); s.m.append(np.full(n,mat,np.uint8)); s.t.append(np.broadcast_to(np.asarray(tint,np.float32),(n,)).copy())
    def mesh(s,v,f,mat):
        s.v.append(v[f].reshape(-1,3)); s.m.append(np.full(len(f),mat,np.uint8)); s.t.append(np.full(len(f),.5,np.float32))
    def frost(s,rng,p):          # most needles whiten when the tree is rimed over
        for m in s.m:
            if m[0]==0: m[rng.random(len(m))<p]=1
    def out(s):
        v=np.concatenate(s.v).astype(np.float32); return v,np.arange(len(v),dtype=np.int32).reshape(-1,3),np.concatenate(s.m),np.concatenate(s.t)

def unit(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def frame(d):
    h=np.where(np.abs(d[:,1:2])<.9,[[0,1,0]],[[1,0,0]]); a=unit(np.cross(d,h)); return a,np.cross(d,a)

def tubes(B,p,q,ra,rb,mat,tint,k=5):
    d=unit(q-p); a,b=frame(d); n=len(p); ra=np.broadcast_to(ra,(n,))[:,None]; rb=np.broadcast_to(rb,(n,))[:,None]
    for i in range(k):
        t0,t1=2*np.pi*i/k,2*np.pi*(i+1)/k; u0=a*np.cos(t0)+b*np.sin(t0); u1=a*np.cos(t1)+b*np.sin(t1)
        B.tri(p+u0*ra,p+u1*ra,q+u0*rb,mat,tint); B.tri(p+u1*ra,q+u1*rb,q+u0*rb,mat,tint)

def brush(B,rng,p,q,per,ln,wd,tint,spread=.9):
    """needles as many thin blades round a twig from p to q"""
    n=len(p); i=np.repeat(np.arange(n),per); d=unit(q-p); a,b=frame(d); u=rng.random(len(i))[:,None]; r=rng.random(len(i))*2*np.pi
    o=p[i]+(q-p)[i]*u; side=a[i]*np.cos(r)[:,None]+b[i]*np.sin(r)[:,None]; e=unit(d[i]*(.75+.5*rng.random((len(i),1)))+side*spread)
    L=ln*(.7+.6*rng.random((len(i),1))); w=unit(np.cross(e,rng.normal(size=e.shape)))*wd*.5
    B.tri(o-w,o+w,o+e*L,0,np.repeat(np.broadcast_to(tint,(n,)),per)*(.8+.4*rng.random(len(i))))

class Snow:
    """soft blobs merged into one lumpy surface"""
    def __init__(s): s.c=[];s.r=[]
    def add(s,c,r): s.c.append(np.atleast_2d(c)); s.r.append(np.atleast_2d(r)*np.ones((len(np.atleast_2d(c)),3)))
    def mesh(s,B,rng,vox=.03,lump=.35,fine=.18):
        if not s.c: return
        c=np.concatenate(s.c); r=np.concatenate(s.r); lo=(c-r*2.2).min(0)-.1; hi=(c+r*2.2).max(0)+.1; n=np.ceil((hi-lo)/vox).astype(int)+1; F=np.zeros(n,np.float32)
        for ci,ri in zip(c,r):
            a=np.maximum(0,((ci-ri*2-lo)/vox).astype(int)); b=np.minimum(n,((ci+ri*2-lo)/vox).astype(int)+2)
            g=[(((np.arange(a[k],b[k])*vox+lo[k])-ci[k])/ri[k])**2 for k in range(3)]
            d=g[0][:,None,None]+g[1][None,:,None]+g[2][None,None,:]
            F[a[0]:b[0],a[1]:b[1],a[2]:b[2]]+=np.exp(-1.4*d)
        w=rng.normal(size=n).astype(np.float32); n1=gaussian_filter(w,3.2*.035/vox); n1/=n1.std(); n2=gaussian_filter(w[::-1],1.35*.035/vox); n2/=n2.std()
        F*=1+lump*.5*n1+fine*.5*n2
        v,f,_,_=marching_cubes(F,.27); B.mesh(v*vox+lo,f,1)

def conifer(seed,H=18.,W=2.3,prof=.85,base=.03,boughs=230,droop=.35,up=.22,load=.6,thick=.13,fill=.6,rime=0.,trunk=.2,gap=.15,dens=1.,lean=0.,tint=1.,flag=0.,topn=.55,needle=1.,dust=0.):
    rng=np.random.default_rng(seed); B=Bag(); S=Snow()
    # trunk, very slightly bent
    ys=np.linspace(-.6,H*.985,24); bx=np.cumsum(rng.normal(size=24))*.012+lean*(ys/H)**2; bz=np.cumsum(rng.normal(size=24))*.012; bx-=bx[0]; bz-=bz[0]
    P=np.stack([bx,ys,bz],1); tr=trunk*(1-np.clip(ys/H,0,1))**.8+.012; tubes(B,P[:-1],P[1:],tr[:-1],tr[1:],2,.35+.3*rng.random(23),8)
    C=lambda y:np.stack([np.interp(y,ys,bx),y,np.interp(y,ys,bz)],-1)
    f=np.sort((np.arange(boughs)+rng.random(boughs))/boughs)**.92; f=base+(.985-base)*f; az=np.arange(boughs)*2.399+rng.normal(size=boughs)*.5
    # the outline bulges and thins at random down the tree, as real ones do
    k=np.linspace(0,1,9); bul=np.interp(f,k,1+.16*rng.normal(size=9)); sec=1+.15*np.cos(az*1+rng.random()*6)+.12*np.cos(2*az+6*f)
    R=W*((1-f)**prof)*np.clip((f-base)/.06+.62,0,1)*bul*sec*np.clip((1-f)/.16,.45,1)+.07; L=R*(.62+.5*rng.random(boughs)**.8)
    if flag: L*=np.clip(1+flag*np.cos(az),.12,2)
    keep=rng.random(boughs)>gap*(1-f*.8); f,az,L=f[keep],az[keep],L[keep]; n=len(f); y=f*H; O=C(y)
    a1=np.interp(f,[0,.35,.8,1],[-.55*droop-.25,-droop,-.10*droop,topn])+rng.normal(size=n)*.08-rime*.18; a2=up*(1-.6*f)
    da=np.stack([np.cos(az),np.zeros(n),np.sin(az)],1); sd=np.stack([-np.sin(az),np.zeros(n),np.cos(az)],1); bend=rng.normal(size=n)*.12
    def at(i,u): u=u[:,None]; Li=L[i][:,None]; return O[i]+da[i]*Li*u+sd[i]*Li*(bend[i][:,None]*u*u)+np.array([[0,1,0]])*Li*(a1[i][:,None]*u+a2[i][:,None]*u*u)
    I=np.arange(n); T=.45+.55*rng.random(n)
    for j in range(6): tubes(B,at(I,np.full(n,j/6)),at(I,np.full(n,(j+1)/6)),.028*(1-j/6.5)*np.sqrt(L/2),.028*(1-(j+1)/6.5)*np.sqrt(L/2),2,.25,3)
    # side twigs along both sides, each a brush of needles; short ones hang
    nt=np.maximum(6,(L/.05*dens)).astype(int); i=np.repeat(I,nt); u=.12+.88*rng.random(len(i))**.85; s=np.where(rng.random(len(i))<.5,-1,1)[:,None]
    l=(np.minimum(.70,.42*L[i])*(1.12-u)**.6*(.6+.7*rng.random(len(i)))+.09)[:,None]; p=at(i,u)
    d=unit(da[i]*(.75+.3*rng.random((len(i),1)))+sd[i]*s*(.8+.3*rng.random((len(i),1)))+np.array([[0,1,0]])*(-.42-.35*rng.random((len(i),1))+.55*f[i][:,None])); q=p+d*l
    brush(B,rng,p,q,int(17*needle),.085,.026,T[i]*tint)
    e=at(I,np.full(n,.75)); brush(B,rng,e,at(I,np.full(n,1.04)),int(46*needle),.085,.022,T*tint)
    # tertiary sprigs
    j=np.nonzero(l[:,0]>.2)[0]; j=np.repeat(j,3); v=.3+.65*rng.random((len(j),1)); p3=p[j]+(q-p)[j]*v; d3=unit(d[j]+rng.normal(size=(len(j),3))*.65-np.array([[0,.25,0]])); brush(B,rng,p3,p3+d3*l[j]*.42,int(12*needle),.08,.025,T[i][j]*tint)
    top=C(np.array([H*.93])); brush(B,rng,top,C(np.array([H])),160,.08,.02,np.array([.7*tint]))
    # snow: pads along each bough, thick in the middle, broken by gaps
    if load>0:
        for b in range(n):
            if rng.random()>load: continue
            m=max(3,int(L[b]/(.16 if rime else .10))); uu=np.linspace(.18 if rime<.3 else .04,1.02,m); on=np.interp(uu,np.linspace(0,1,6 if rime else 4),rng.random(6 if rime else 4))<fill+.12*(rime>0); 
            if not on.any(): continue
            uu=uu[on]; c=at(np.full(len(uu),b),uu); w=(np.minimum(.62,.36*L[b])*(1.12-uu)**.6*(.62 if rime else .5)+.04)*((.75+.5*rng.random(len(uu))) if rime else (.55+.8*rng.random())*(.9+.2*rng.random(len(uu))))*(1+.25*rime); t=thick*((.65+.7*rng.random(len(uu))) if rime else (.45+.9*rng.random())*(.9+.2*rng.random(len(uu))))*(.5+.5*min(1,L[b]))*(1-.35*f[b])
            c[:,1]+=t*.55-.02; w=np.maximum(w,t*.8); S.add(c,np.stack([w,t,w],1))
            if rime>0:   # rime wraps the tips and hangs below them
                m2=int(2+4*L[b]); uu=.35+.72*rng.random(m2); c=at(np.full(m2,b),uu)+sd[b]*(rng.random((m2,1))-.5)*.75*np.minimum(.62,.36*L[b])*2; c[:,1]-=.05+.10*rng.random(m2)*rime; rr=(.06+.085*rng.random(m2)**1.5)*rime*(1.15-.5*f[b]); S.add(c,np.stack([rr*1.15,rr,rr*1.15],1))
        tt=np.linspace(H*.86,H*.99,9); S.add(C(tt),np.linspace(.11,.05,9)[:,None]*(1+.9*rime)*(1 if load>.5 else .55))
        if rime>0: tt=np.arange(H*.25,H*.9,.22); S.add(C(tt)+rng.normal(size=(len(tt),3))*.08,(.09*rime)*(1.15-tt/H)[:,None]+.04)
    B.frost(rng,.34 if rime else dust)
    S.mesh(B,rng,lump=.55+.15*rime,fine=.2+.25*rime); return B.out()

def grow(B,rng,p,d,L,r,lev,tint,out,up=.25,kids=(9,7,5),ang=.75,first=.25,crook=.12):
    """bare branching: every branch as four short segments, then its children"""
    n=len(p); pts=[p]; dd=d
    for j in range(4):
        dd=unit(dd+rng.normal(size=(n,3))*crook+np.array([[0,up*.25,0]])); q=pts[-1]+dd*(L/4)[:,None]; tubes(B,pts[-1],q,r*(1-.21*j),r*(1-.21*(j+1)),2,tint,4 if lev==0 else 3); pts.append(q)
    out.append((pts,L,r))
    if lev>=len(kids): return
    k=kids[lev]; i=np.repeat(np.arange(n),k); u=first+(1-first)*rng.random(len(i)); s=np.minimum(3,(u*4).astype(int)); w=(u*4-s)[:,None]; A=np.stack(pts); b=A[s,i]*(1-w)+A[s+1,i]*w; e=unit(A[s+1,i]-A[s,i]); a1,b1=frame(e); t=rng.random(len(i))*2*np.pi
    nd=unit(e*np.cos(ang)+(a1*np.cos(t)[:,None]+b1*np.sin(t)[:,None])*np.sin(ang)+np.array([[0,up,0]])); grow(B,rng,b,nd,L[i]*(.32+.4*rng.random(len(i)))*(1.15-.6*u),np.maximum(.0035,r[i]*.42),lev+1,tint,out,up,kids,ang,first,crook)

def aspen(seed,H=17.,cb=.5,W=2.0,n1=26,snow=.35,r0=.13):
    rng=np.random.default_rng(seed); B=Bag(); S=Snow(); ys=np.linspace(-.6,H*.96,30); bx=np.cumsum(np.cumsum(rng.normal(size=30))*.006); bz=np.cumsum(np.cumsum(rng.normal(size=30))*.006); bx-=bx[0]; bz-=bz[0]
    P=np.stack([bx,ys,bz],1); tr=r0*(1-np.clip(ys/H,0,1)*.9); seg=np.linspace(0,29,420); Q=np.stack([np.interp(seg,np.arange(30),P[:,k]) for k in range(3)],1); rr=np.interp(seg,np.arange(30),tr)
    # pale bark with dark scars; darker and rougher low down
    tn=np.where(rng.random(419)<.07,.5,1.55+.25*rng.random(419)); tn*=np.where(Q[:-1,1]<1.0,.7,1); tubes(B,Q[:-1],Q[1:],rr[:-1],rr[1:],2,tn,8)
    y=H*(cb+(.95-cb)*np.sort(rng.random(n1))); f=(y/H-cb)/(1-cb); az=np.arange(n1)*2.4+rng.random(n1); p=np.stack([np.interp(y,ys,bx),y,np.interp(y,ys,bz)],1); el=.45+.55*f+.2*rng.normal(size=n1); d=np.stack([np.cos(az)*np.cos(el),np.sin(el),np.sin(az)*np.cos(el)],1)
    L=W*(.55+.6*rng.random(n1))*(1.05-.75*f)*np.clip(.6+2*f,0,1); out=[]; grow(B,rng,p,d,L,.028*(1.1-.6*f),0,.95,out,.35,(8,7,4),.72,.25)
    m=max(3,n1//5); az=rng.random(m)*6.28; y=H*(.25+(cb-.25)*rng.random(m)); p=np.stack([np.interp(y,ys,bx),y,np.interp(y,ys,bz)],1); d=np.stack([np.cos(az),.1+0*az,np.sin(az)],1); grow(B,rng,p,d,.5+.6*rng.random(m),np.full(m,.015),0,.5,out,.1,(3,),.7,.4)
    if snow:
        pts,L,r=out[0]
        for q0,q1 in zip(pts[:-1],pts[1:]):
            k=rng.random(len(q0))<snow*.6
            for w in np.linspace(0,1,7): S.add(q0[k]*(1-w)+q1[k]*w+[0,.025,0],np.array([[.045,.03,.045]]))
        for (pp,LL,_) in out[1:2]:
            q0,q1=pp[0],pp[1]; k=rng.random(len(q0))<snow*.3
            for w in np.linspace(0,1,5): S.add(q0[k]*(1-w)+q1[k]*w+[0,.02,0],np.array([[.035,.025,.035]]))
        S.mesh(B,rng,vox=.02,lump=.2,fine=.1)
    return B.out()

def tufted(seed,H=17.,cb=.5,W=1.7,n1=60,stems=1,upsw=.35,tuft=.23,snow=.45,rime=0.,trunk=.15,barkt=1.0,spread=.0,tint=1.05,dead=7,pad=1.):
    """pines: needles only in tufts at branch ends (lodgepole on a tall bare trunk, or many-stemmed whitebark)"""
    rng=np.random.default_rng(seed); B=Bag(); S=Snow()
    for st in range(stems):
        h=H*(1 if st==0 else .6+.35*rng.random()); a0=rng.random()*6.28; sp=spread*(0 if stems==1 else .5+.6*rng.random())*h; ys=np.linspace(-.6,h*.97,24); t=np.clip(ys/h,0,1); bx=np.cos(a0)*sp*t**.8+np.cumsum(rng.normal(size=24))*.02; bz=np.sin(a0)*sp*t**.8+np.cumsum(rng.normal(size=24))*.02; bx-=bx[0];bz-=bz[0]
        P=np.stack([bx,ys,bz],1); tr=trunk*(1-t*.88)*(1 if stems==1 else .8); tubes(B,P[:-1],P[1:],tr[:-1],tr[1:],2,barkt*(.8+.4*rng.random(23)),8)
        n=int(n1*(h/H)/(stems**.55)); f=np.sort(rng.random(n)); y=h*(cb+(.97-cb)*f); az=np.arange(n)*2.4+rng.random(n); O=np.stack([np.interp(y,ys,bx),y,np.interp(y,ys,bz)],1)
        L=W*(.4+.7*rng.random(n))*np.clip(.45+2.4*f,0,1)*(1.08-f)**.55; el=upsw*(.2+f)+.25*rng.normal(size=n); d=np.stack([np.cos(az)*np.cos(el),np.sin(el),np.sin(az)*np.cos(el)],1); out=[]; grow(B,rng,O,d,L,np.full(n,.022),0,.45,out,.22,(5,3),.65,.4)
        E=np.concatenate([np.concatenate([p[4],p[3]]) if k<2 else p[4] for k,(p,_,_) in enumerate(out)]); D=np.concatenate([np.concatenate([p[4]-p[3],p[3]-p[2]]) if k<2 else p[4]-p[3] for k,(p,_,_) in enumerate(out)]); E=np.concatenate([E,P[-2:]]); D=np.concatenate([D,P[-2:]-P[-3:-1]]); D=unit(D+[0,.25,0])*tuft
        brush(B,rng,E-D*.4,E+D*.6,40,tuft*.42,.02,(.6+.5*rng.random(len(E)))*tint,1.25)
        k=rng.random(len(E))<snow; m=k.sum(); sz=tuft*((.42+.3*rng.random((m,1)) if pad==1 else .22+.75*rng.random((m,1))**1.6)*pad if rime==0 else (.22+.24*rng.random((m,1)))); c=E[k]+D[k]*.3+[0,tuft*(.30 if rime==0 else .1),0]; S.add(c,sz*(np.array([[1,.55,1]]) if rime==0 else np.array([[1.25,.7,1.25]])*(.75+.35*rime)))
        if rime:
            for (p,_,_) in out[:2]: w=np.concatenate(p[1:]); w=w[rng.random(len(w))<.35]; S.add(w+[0,.04,0],np.array([[.07,.05,.07]]))
        if dead and stems==1:
            y=h*(.18+(cb-.18)*rng.random(dead)); a=rng.random(dead)*6.28; p=np.stack([np.interp(y,ys,bx),y,np.interp(y,ys,bz)],1); grow(B,rng,p,np.stack([np.cos(a),-.1+0*a,np.sin(a)],1),.5+.6*rng.random(dead),np.full(dead,.013),0,.35,[],0,(2,),.6,.4)
    if rime: B.frost(rng,.30)
    S.mesh(B,rng,vox=.03,lump=.3+.3*rime,fine=.2+.2*rime); return B.out()

def clump(seed,parts,snowline=0):
    vs,ms,ts=[],[],[]
    for (x,z,fn,a) in parts:
        v,_,m,t=fn(**a); vs.append(v+np.array([x,0,z],np.float32)); ms.append(m); ts.append(t)
    v=np.concatenate(vs); return v,np.arange(len(v),dtype=np.int32).reshape(-1,3),np.concatenate(ms),np.concatenate(ts)

def krumm(seed):
    rng=np.random.default_rng(seed); P=[]
    for k in range(9):
        x=(k-4)*.62+rng.normal()*.2; h=(2.7-.32*abs(k-3))*(.7+.45*rng.random()); P.append((x,rng.normal()*.5,conifer,dict(seed=seed*50+k,H=h,W=.85,prof=.55,boughs=60,droop=.12,load=.6,thick=.09,fill=.5,trunk=.05,gap=.1,lean=.35,flag=.45,dens=1.1)))
    return clump(seed,P)

def shrub(seed,H=3.2):
    rng=np.random.default_rng(seed); B=Bag(); S=Snow(); n=16; a=rng.random(n)*6.28; el=.85+.5*rng.random(n); d=np.stack([np.cos(a)*np.cos(el),np.sin(el),np.sin(a)*np.cos(el)],1); p=np.stack([rng.normal(size=n)*.5,np.full(n,-.3),rng.normal(size=n)*.5],1); out=[]; grow(B,rng,p,d,H*(.7+.4*rng.random(n)),np.full(n,.03),0,.55,out,.12,(7,5,4),.65,.3,.2)
    for (pp,_,_) in out[:2]:
        for q0,q1 in zip(pp[:-1],pp[1:]):
            k=rng.random(len(q0))<.3
            for w in np.linspace(0,1,6): S.add(q0[k]*(1-w)+q1[k]*w+[0,.025,0],np.array([[.05,.035,.05]]))
    S.mesh(B,rng,vox=.025,lump=.2,fine=.1); return B.out()

# name: (maker, height it is modeled at)
KINDS=[
 ('rime1',lambda:conifer(11,H=16,W=1.8,prof=.68,boughs=205,droop=.62,up=.16,load=.84,thick=.13,fill=.40,rime=.8,gap=.16,dens=1.0,topn=.25),16),
 ('rime2',lambda:conifer(12,H=16,W=2.3,prof=.80,boughs=190,droop=.72,up=.14,load=.80,thick=.14,fill=.34,rime=.75,gap=.22,dens=1.0,topn=.25),16),
 ('load1',lambda:conifer(21,H=20,W=2.35,prof=.80,boughs=360,droop=.62,up=.26,load=.80,thick=.095,fill=.50,gap=.12,dust=.07),20),
 ('load2',lambda:conifer(22,H=17,W=2.75,prof=.92,boughs=300,droop=.58,up=.28,load=.72,thick=.10,fill=.44,gap=.14,dust=.07),17),
 ('dark1',lambda:conifer(31,H=20,W=2.2,prof=.76,boughs=420,droop=.50,up=.26,load=.34,thick=.07,fill=.34,gap=.10,dens=1.15),20),
 ('dark2',lambda:conifer(32,H=16,W=2.6,prof=.88,boughs=340,droop=.42,up=.30,load=.30,thick=.065,fill=.34,gap=.14,dens=1.15),16),
 ('young',lambda:conifer(41,H=5,W=1.15,prof=.95,boughs=105,droop=.2,up=.25,load=.7,thick=.085,fill=.55,trunk=.06,gap=.1,dens=1.1,dust=.05),5),
 ('lodge',lambda:tufted(51,H=18,cb=.50,W=2.3,n1=105,tuft=.27,snow=.17),18),
 ('aspen1',lambda:aspen(61,H=17,cb=.44,W=2.6,n1=58),17),
 ('aspen2',lambda:aspen(64,H=15,cb=.36,W=3.0,n1=60,r0=.12),15),
 ('white',lambda:tufted(71,H=8,cb=.10,W=1.75,n1=190,stems=3,upsw=.62,spread=.20,tuft=.24,snow=.05,rime=0.,trunk=.12,dead=0,pad=1.05),8),
 ('krumm',lambda:krumm(81),2.8),
 ('shrub',lambda:shrub(91),3.4),
]
