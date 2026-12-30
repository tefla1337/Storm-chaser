# where the photo was taken from: two ropes of Sierra, the skyline of the slope and the lip, against our own map (40 s). Writes fit.npy: x, y, height over the snow, heading, pitch, roll, focal length, rope gauge, rope height error
from base import *
from scipy.optimize import differential_evolution as DE,least_squares
W,Hh=1242,1615;P=np.array([1326.6,3794.])
C=np.array([[l[0],l[2],l[1]] for l in L])
R=[1500]*len(L)
s=np.linspace(0,1,60)
rope=[]
for a,b in zip(C[:-1],C[1:]):
    d=np.hypot(*(b-a)[:2]);p=a+(b-a)*s[:,None];p[:,2]-=d*d/3000*s*(1-s);rope.append(p)
rope=np.concatenate(rope);k=(rope[:,0]>1200)&(rope[:,0]<1480);rope=rope[k]
t=np.gradient(rope[:,:2],axis=0);t/=np.hypot(*t.T)[:,None]+1e-9
nrm=np.array([.777,.63])   # to the south-east of the line
def cam(q):
    x,y,h,yaw,pit,rol,f=q[:7];a,p,r=np.radians([yaw,pit,rol])
    F=np.array([np.sin(a)*np.cos(p),-np.cos(a)*np.cos(p),np.sin(p)]);Rr=np.array([np.cos(a),np.sin(a),0]);U=np.cross(Rr*[1,-1,1],F*[1,-1,1])*[1,-1,1]
    Rr,U=Rr*np.cos(r)+U*np.sin(r),U*np.cos(r)-Rr*np.sin(r);return np.array([x,y,float(z(x,y))+h]),Rr,U,F,f
def pj(c,p):
    o,Rr,U,F,f=c;d=np.asarray(p)-o;w=d@F;return W/2+f*(d@Rr)/w,Hh/2-f*(d@U)/w,w
rr=np.r_[np.arange(2,60,.7),np.arange(60,400,5)]
def sky(c,us):   # row of the snow's skyline at image columns
    o,Rr,U,F,f=c;out=[]
    for u in us:
        # rays with pixel (u, v): sweep vertical plane approx via directions at several v
        best=1e9
        vs=np.linspace(500,1615,60)
        D=F[None]+((u-W/2)/f)*Rr[None]-((vs-Hh/2)/f)[:,None]*U[None]
        hd=np.hypot(D[:,0],D[:,1]);D=D/hd[:,None]
        X=o[0]+D[:,0:1]*rr;Y=o[1]+D[:,1:2]*rr;Zr=o[2]+D[:,2:3]*rr
        hit=(Zr<z(X,Y)).any(1);i=np.argmax(hit) if hit.any() else len(vs)-1;out.append(vs[i])
    return np.array(out)
SK=[(600,930),(850,1000),(1000,1050),(1242,1140)]
def rows(c,off,dh):
    p=rope+np.c_[np.tile(nrm*off,(len(rope),1)),np.full(len(rope),dh)];u,v,w=pj(c,p);k=w>1;u,v=u[k],v[k]
    if len(u)<3:return None
    i=np.argsort(u);return np.interp([0,621,1242],u[i],v[i],left=-3000,right=-3000)
def cost(q,full=False):
    c=cam(q);g,dh=q[7],q[8];e=[]
    a=rows(c,g/2,dh);b=rows(c,-g/2,dh)
    if a is None or b is None:return 1e6
    e+=list((a-[60,80,103])/12)+list((b-[263,346,430])/12)
    u,v,w=pj(c,np.array([[P[0],P[1],float(z(*P))+1.6]]))
    # the lip in the picture, its place on the map known to about 3 m
    m=3*q[6]/max(w[0],2);e+=[(u[0]-320)/m,(v[0]-630)/m]
    if w[0]<2:return 1e6
    e+=[(q[5])/4,dh/1.5,(q[2]-1.4)/.4]
    e0=np.array(e);J=(np.minimum(np.abs(e0),30)**2).sum()
    if J>2000 and not full:return J+3000
    s=sky(c,[p[0] for p in SK]);es=(s-[p[1] for p in SK])/30;J+=(np.minimum(np.abs(es),15)**2).sum()
    return (J,a,b,(u,v,w),s) if full else J
if __name__=='__main__':
    B=[(1322,1375),(3785,3850),(.3,2.2),(-110,30),(-5,50),(-10,10),(900,4000),(3,8),(-4,4)]
    from concurrent.futures import ProcessPoolExecutor as PE
    def go(sd):
        r=DE(cost,B,seed=sd,maxiter=140,popsize=14,tol=1e-6);return r.fun,r.x
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as p:R=sorted(p.map(go,range(4)),key=lambda r:r[0])
    for f,x in R:print(round(f,1),np.round(x,2).tolist())
    np.save('fit.npy',R[0][1]);print(cost(R[0][1],True))
