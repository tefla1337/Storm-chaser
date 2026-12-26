from solve import *
from scipy.signal import fftconvolve
from PIL import ImageDraw
def cell(k,x0,y0,w,h,q,s=.5):  # a frame as gray, in full-video pixels times s
    a=IM.setdefault(k,img(k));im=Image.fromarray(a[int(round(y0))+0:int(round(y0+h)),int(round(x0)):int(round(x0+w))].astype(np.uint8))
    W=int((q[1]-q[0])*1280*s);Hh=int((q[3]-q[2])*720*s);g=np.array(im.convert('L').resize((W,Hh),3)).astype(float);return g
IM={}
def ncc(big,pat):
    p=pat-pat.mean();n=p.size;c=fftconvolve(big,p[::-1,::-1],'valid');o=np.ones_like(p);m=fftconvolve(big,o,'valid')/n;v=fftconvolve(big**2,o,'valid')/n-m**2
    return c/(np.sqrt(np.maximum(v,4)*n)*np.sqrt((p**2).sum()))
def pose(c,X,uv,p0):
    def pr(p):
        f,r,u=basis(*p);d=X-c;z=d@f;return np.stack([640+F*(d@r)/z,360-F*(d@u)/z],1)
    q=least_squares(lambda p:np.r_[((pr(p)-uv)/4).ravel(),p[2]/.05],p0,loss='soft_l1');return q.x,pr(q.x)-uv
S=.5
def step(A,B,pA):  # frames (t,k,x0,y0,w,h,q); returns pose of B
    gA=cell(*A[1:],S);gB=cell(*B[1:],S);qa,qb=A[6],B[6];X=[];uv=[];sc=[]
    R=26
    for cy in range(R+14,gA.shape[0]-R-2,16):
        for cx in range(R+2,gA.shape[1]-R-2,22):
            P=gA[cy-R:cy+R,cx-R:cx+R]
            if P.std()<18:continue
            px=qa[0]*1280+cx/S;py=qa[2]*720+cy/S;W=toworld(pA,cam(A[0]),px,py)
            if not np.isfinite(W[0]):continue
            n=ncc(gB,P);iy,ix=np.unravel_index(n.argmax(),n.shape)
            if n[iy,ix]<.72:continue
            X.append(W);uv.append((qb[0]*1280+(ix+R)/S,qb[2]*720+(iy+R)/S));sc.append(n[iy,ix])
    X=np.array(X);uv=np.array(uv);c=cam(B[0])
    if len(X)<4:return None
    # RANSAC-like: start from the median shift
    p,e=pose(c,X,uv,pA)
    for _ in range(4):
        r=np.hypot(*e.T);k=r<max(6,1.5*np.median(r));p,e2=pose(c,X[k],uv[k],p);f,rr,u=basis(*p);d=X-c;z=d@f;e=np.stack([640+F*(d@rr)/z,360-F*(d@u)/z],1)-uv
    r=np.hypot(*e.T);return p,len(X),int((r<6).sum()),np.median(r[r<8]) if (r<8).any() else 99
cr=(0,.72,.12,.5)
f62=(62,'329133',0,355,1193,354,cr);f54=(54.5,'329133',0,0,1193,354,cr)
if __name__=='__main__':
    # anchor: the two frames solved with trees
    import cam as Cm
    p62=np.array([-2.26,0.0,-.01]);
    P3=Cm.P3;u=lambda x,y,oy:(x/1193*.72*1280,(y-oy)/354*.38*720+.12*720)
    a={'T1':(345,556),'T2':(520,582),'T7':(585,403),'T8':(975,443),'T3':(1037,570),'T5':(1078,645)}
    p62,e=pose(cam(62),np.array([P3[k] for k in a]),np.array([u(*a[k],355) for k in a]),p62);print('62',p62.round(3),e.round(1).tolist())
    a={'T1':(262,218),'T2':(424,240),'T7':(495,72),'T8':(868,103),'T3':(913,217),'T5':(945,293)}
    p54,e=pose(cam(54.5),np.array([P3[k] for k in a]),np.array([u(*a[k],0) for k in a]),p62);print('54.5',p54.round(3),e.round(1).tolist())
    print('54.5 from 62:',step(f62,f54,p62))
    fr={}
    for m in M: fr.setdefault(m[1],m[1:8] if 0 else (m[1],m[2],m[3],m[4],m[5],m[6],m[7]))
    pose_={54.5:p54,62:p62};F_={54.5:f54,62:f62}
    ts=sorted(t for t in fr if t<75)
    order=[t for t in ts if t>54.5]+[t for t in ts[::-1] if t<54.5]
    for t in order:
        near=sorted(pose_,key=lambda q:abs(q-t))[:3];best=None
        for q in near:
            s=step(F_[q],fr[t],pose_[q])
            if s and (best is None or s[2]>best[2]):best=s
        if best is None or best[2]<5:print(t,'lost',best);continue
        pose_[t]=best[0];F_[t]=fr[t];print(t,best[0].round(3),best[1:])
    R={}
    for n,t,k,x0,y0,w,h,q,x,y in M:
        if t in pose_:
            W=toworld(pose_[t],cam(t),(q[0]+x/w*(q[1]-q[0]))*1280,(q[2]+y/h*(q[3]-q[2]))*720);R.setdefault(n,[]).append([t,*W.round(1).tolist()])
    for n in R:print(n,R[n])
    json.dump(R,open('marks.json','w'));import pickle;pickle.dump((pose_,F_),open('pose.pkl','wb'))
