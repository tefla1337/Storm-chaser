# all buildings of one map from the scan. build.py <map> -> bld/<map>.pkl
import sys,pickle,json,time
from near import *
from model import *
import multiprocessing as mp
from shapely.geometry import Polygon
m=sys.argv[1];thin=m in('copper','abasin')
SRC={'copper':['copper'],'abasin':['abasin'],'winterpark':['winterpark'],'steamboat':['steamboat24','steamboat'],'highlands':['highlands'],'altabird':['altabird','altabird2'],'jackson':['jackson','jackson3']}
from scipy import ndimage as nd
from rasterio.features import rasterize,shapes
from shapely import affinity
def roofmap(p,c,g):
    # 1 m cells that hold a smooth surface 2 m or more above the ground
    w,h=int(D[m]['w'])+2,int(D[m]['h'])+2;res=1.5 if thin else 1.;W,H=int(w/res)+1,int(h/res)+1
    s=p[(c[:,2]<=(1 if not thin else 1))&~np.isin(c[:,0],[2,21])];k=(s[:,1]/res).astype(int)*W+(s[:,0]/res).astype(int);o=(k>=0)&(k<W*H);s,k=s[o],k[o];zz=s[:,2]-2500
    n=np.bincount(k,minlength=W*H);m1=np.bincount(k,zz,W*H)/np.maximum(n,1);sd=np.sqrt(np.maximum(np.bincount(k,zz*zz,W*H)/np.maximum(n,1)-m1**2,0));ok=(n>=(1 if thin else 2))&(sd<.55)
    q=np.nonzero(ok)[0];xy=np.c_[(q%W+.5)*res,(q//W+.5)*res];t=cKDTree(g[:,:2]);_,i=t.query(xy,k=3,workers=4);hh=m1[q]+2500-g[i,2].mean(1);good=(hh>1.9)&(hh<30);M=np.zeros(W*H,bool);M[q[good]]=1;Z=np.zeros(W*H,'f4');Z[q[good]]=m1[q[good]];M=M.reshape(H,W);Z=Z.reshape(H,W)
    # smooth between neighbors too, so tree tops drop out
    gx=abs(np.diff(Z,axis=1,append=0));gy=abs(np.diff(Z,axis=0,append=0));r=(gx<.9)&np.roll(M,-1,1);d=(gy<.9)&np.roll(M,-1,0);nb=r.astype(int)+np.roll(r,1,1)+d+np.roll(d,1,0);M&=nb>=(2 if thin else 3)
    M=nd.binary_closing(M,iterations=1);M=nd.binary_opening(M,np.ones((2,2)))
    return M,res
def snap(S,P):
    # slide a drawn outline onto the roof the laser saw
    M,res=S[5];x0,y0,x1,y1=P.bounds;R=int(min(12,2.5+np.sqrt(P.area)/4)/res);a0,b0=int(x0/res)-R-4,int(y0/res)-R-4;w,h=int((x1-x0)/res)+2*R+9,int((y1-y0)/res)+2*R+9
    if a0<0 or b0<0 or a0+w>M.shape[1] or b0+h>M.shape[0]:return P,0
    C=M[b0:b0+h,a0:a0+w].astype('f4');T=rasterize([(affinity.scale(P,1/res,1/res,origin=(0,0)),1)],out_shape=(h,w),transform=(1,0,a0,0,1,b0)).astype(bool)
    if T.sum()<4:return P,0
    ring=nd.binary_dilation(T,iterations=3)&~nd.binary_dilation(T,iterations=1);yy,xx=np.nonzero(T);ry,rx=np.nonzero(ring);best=None;CP=np.pad(C,R+4);n=len(yy)
    for dy in range(-R,R+1):
        for dx in range(-R,R+1):
            v=CP[yy+dy+R+4,xx+dx+R+4].sum()/n-.45*CP[ry+dy+R+4,rx+dx+R+4].mean()-.012*np.hypot(dx,dy)*res
            if best is None or v>best[0]:best=(v,dx,dy)
    v0=CP[yy+R+4,xx+R+4].sum()/n-.45*CP[ry+R+4,rx+R+4].mean()
    if best[0]>v0+.06 and best[0]>.25:return affinity.translate(P,best[1]*res,best[2]*res),float(np.hypot(best[1],best[2])*res)
    return P,0
def mark(U,P,res):
    x0,y0,x1,y1=P.bounds;a,b=max(0,int(x0/res)-1),max(0,int(y0/res)-1);w,h=int((x1-x0)/res)+4,int((y1-y0)/res)+4;V=U[b:b+h,a:a+w]
    if V.size:V|=rasterize([(affinity.scale(P,1/res,1/res,origin=(0,0)),1)],out_shape=V.shape,transform=(1,0,a,0,1,b)).astype(bool)
def pts(f):
    q=np.load(f'pts/{f}.npz');p,c=q['p'],q['c'];ok=~np.isin(c[:,0],[7,18]);p,c=p[ok].astype('f8'),c[ok];g=p[np.isin(c[:,0],[2,21])]
    if f=='jackson3':   # flown over spring snow, with roofs marked as snow too: the map's own ground instead
        from shadow import hmap
        z=hmap('jackson');g=np.array([(x,y,z(x,y)) for y in range(1580,2050,4) for x in range(540,1326,4)],float);c=c.copy();c[:,0]=1
    return p,c,g,cKDTree(g[:,:2]),cKDTree(p[:,:2]),roofmap(p,c,g)
def take(S,P):
    p,c,g,tg,t,_=S;cx,cy=P.centroid.x,P.centroid.y;rad=np.hypot(P.bounds[2]-P.bounds[0],P.bounds[3]-P.bounds[1])/2+4;k=np.array(t.query_ball_point([cx,cy],rad))
    if not len(k):return None
    Q=p[k];cc=c[k];ins=shapely.contains_xy(P.buffer(2.2 if P.area>40 else 3),Q[:,0],Q[:,1]);Q=Q[ins];cc=cc[ins]
    if len(Q)<8 or len(g)<9:return None
    dd,ii=tg.query(Q[:,:2],k=5);w=1/(dd+.3)**2;gz=(g[ii,2]*w).sum(1)/w.sum(1);h=Q[:,2]-gz;s=(h>1.7)&(h<45)&(cc[:,1]==1)&(cc[:,2]<=2)
    return Q[s],float(np.percentile(gz,5)),float(np.percentile(gz,50)),len(Q)/P.buffer(2.2).area
def main():
    import os
    os.makedirs('bld',exist_ok=True);O=load(m);R=ln(m,'runs').union(ln(m,'lifts'));Y=json.load(open('yes.json')).get(m,{});extra=Y.get('scan',[]);skip=set(Y.get('skip',[]));J=[]
    jobs=[(i,n,P) for i,n,_,P in O if P.distance(R)<100 and P.area>=5 and i not in skip]
    SS=[pts(f) for f in SRC[m]]
    used=[np.zeros(S[5][0].shape,bool) for S in SS];moved=[]
    def pick(i,n,P):
        T=[]
        for S in SS:
            P2,d=snap(S,P) if i[0] in 'wr' else (P,0);T.append((take(S,P2),P2,d))
        k=next((a for a,t in enumerate(T) if t[0] and len(t[0][0])>=12),None)
        if m=='altabird' and T[1][0]:   # the later scan wins where the building changed between 2018 and 2023
            A,B=T[0][0],T[1][0]
            if k is None or k==0 and len(B[0])>=30 and (abs(np.median(A[0][:,2])-np.median(B[0][:,2]))>1 or len(B[0])/B[3]>1.35*len(A[0])/A[3]):k=1;print('  2023 scan for',i,n,[int(P.centroid.x),int(P.centroid.y)])
        if k is None:
            t=next((t[0] for t in T if t[0]),None);J.append((i,n,P,None,t and t[1],t and t[2],None));return
        t,P2,d=T[k]
        if d>5:moved.append((i,n,int(P.centroid.x),int(P.centroid.y),round(d)))
        J.append((i,n,P2,t[0],t[1],t[2],SRC[m][k]));M,res=SS[k][5]
        for u in range(len(SS)):mark(used[u],P2.buffer(2.5),SS[u][5][1])
    for q in jobs:pick(*q)
    print(m,'outlines moved over 5 m:',moved)
    # roof the outlines miss: joined on when it touches one, listed when it stands alone
    lone=[]
    for u,S in enumerate(SS):
        M,res=S[5];L,n=nd.label(nd.binary_opening(M&~used[u],np.ones((3,3)) if not thin else np.ones((2,2))));U2=nd.binary_dilation(used[u],iterations=2)
        for a,sl in enumerate(nd.find_objects(L),1):
            K=L[sl]==a;A=K.sum()*res*res
            if A<22:continue
            y,x=np.nonzero(K);cx,cy=(x.mean()+sl[1].start+.5)*res,(y.mean()+sl[0].start+.5)*res
            if Point(cx,cy).distance(R)>100:continue
            g=[Polygon(q['coordinates'][0]) for q,v in shapes(K.astype('u1'),mask=K)];G=affinity.translate(affinity.scale(max(g,key=lambda q:q.area),res,res,origin=(0,0)),sl[1].start*res,sl[0].start*res)
            fill=A/max(1,G.minimum_rotated_rectangle.area)
            if (U2[sl]&K).sum()>=3 and fill>.55 and A<900 and not any(G.distance(Point(e[0],e[1]))<5 for e in extra):
                t=take(S,G)
                if t and len(t[0])>=12:J.append((f'a{int(cx)}_{int(cy)}',None,G,t[0],t[1],t[2],SRC[m][u]));mark(used[u],G.buffer(2),res)
            else:lone.append((round(A),int(cx),int(cy),round(float(fill),2),SRC[m][u],G))
    got=set()
    for x,y,*r in extra:   # the lone roofs a person looked at and accepted
        c=[l for l in lone if l[5].distance(Point(x,y))<5 and l[0]<2600];G=max(c,key=lambda l:(l[4]==SRC[m][0],l[0]))[5].buffer(.8) if c else Point(x,y).buffer(r[0] if r else 6);key=(round(G.centroid.x/6),round(G.centroid.y/6))
        if key in got:continue
        got.add(key)
        if c:G=max(getattr(G,'geoms',[G]),key=lambda q:q.area)
        pick(f's{int(x)}_{int(y)}',None,G)
    lone=[l[:5] for l in lone if not any(l[5].distance(Point(e[0],e[1]))<5 for e in extra)]
    print(m,'joined on:',[(j[0],int(j[2].area)) for j in J if j[0][0]=='a']);print(m,'alone:',sorted(lone,reverse=True)[:60])
    return J
def one(a):
    i,n,P,Q,g0,gm,src=a
    if Q is None or len(Q)<12:return i,n,P,None,g0,gm,0,src
    if len(Q)>30000:Q=Q[np.random.default_rng(1).choice(len(Q),30000,False)]
    try:r=solve(Q,None if i[0] in 'sa' else P,thin)
    except Exception as e:print(i,'ERR',repr(e)[:90]);r=None
    return i,n,P,r,g0,gm,len(Q),src
if __name__=='__main__':
    t0=time.time();J=main();print(m,'jobs',len(J),'%ds'%(time.time()-t0),flush=True)
    with mp.Pool(4) as p:X=p.map(one,J,chunksize=2)
    pickle.dump(X,open(f'bld/{m}.pkl','wb'));print(m,'solved',sum(x[3] is not None for x in X),'faces',sum(len(x[3]) for x in X if x[3]),'corners',sum(len(r) for x in X if x[3] for q in x[3] for r in q['rings']),'%ds'%(time.time()-t0));print('none:',[(x[0],x[1],int(x[2].centroid.x),int(x[2].centroid.y),int(x[2].area)) for x in X if not x[3]])
