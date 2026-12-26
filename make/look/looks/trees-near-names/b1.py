# b1.py <map> <i,j> [holdout] : bare rock surface of one square's cliffs from the raw laser points. No snow in it, so it serves every snow depth
import sys;sys.path.insert(0,'/root/w/sm/make/look/desktop')
from lib import *
import time,io,urllib.request,concurrent.futures as cf,numba as nb
from scipy.spatial import cKDTree
from skimage.morphology import remove_small_objects
os.environ.setdefault('NUMBA_NUM_THREADS','4')
m,(I_,J_)=sys.argv[1],map(int,sys.argv[2].split(','));HOLD='holdout' in sys.argv;DEP_=int(os.environ.get('DEPTH','12'));tag=f'{m}-{I_}_{J_}'+('-h' if HOLD else '')+os.environ.get('TAG','')
t0=time.time();say=lambda *a:print('%4.0fs'%(time.time()-t0),*a,flush=True)
X0,Y0=I_*768,J_*768;ox,oy=X0-60,Y0-60;g=ground(m,I_,J_);h_,w_=[(q-2*M) for q in g.shape]
# where faces are needed: any rock the pictures show, at any snow depth we have, and steep treeless ground
R=np.zeros(g.shape,'f4')
for i in(-1,0,1):
    for j in(-1,0,1):
        for d in(V,)+((V+'altabird-d16/',V+'altabird-d35/') if m=='altabird' else ()):
            f=f'{d}{m}-t{I_+i}_{J_+j}-rock.webp'
            if not os.path.exists(f):continue
            a=np.asarray(Image.open(f).convert('L')).astype('f4')/255;y=M+j*T;x=M+i*T;y0,y1=max(0,y),min(R.shape[0],y+a.shape[0]);x0,x1=max(0,x),min(R.shape[1],x+a.shape[1])
            if y1>y0 and x1>x0:R[y0:y1,x0:x1]=np.maximum(R[y0:y1,x0:x1],a[y0-y:y1-y,x0-x:x1-x])
gy,gx=np.gradient(nd.gaussian_filter(g,1.2),.5);sl=np.degrees(np.arctan(np.hypot(gx,gy)))
tr=np.fromfile(V+m+'-trees.bin','u2').reshape(-1,3)/10.;tr=tr[(tr[:,0]>ox)&(tr[:,0]<ox+g.shape[1]/2)&(tr[:,1]>oy)&(tr[:,1]<oy+g.shape[0]/2)];wood=np.zeros(g.shape,bool);wood[((tr[:,1]-oy)*2).astype(int),((tr[:,0]-ox)*2).astype(int)]=1;wood=nd.distance_transform_edt(~wood)*.5<3 if wood.any() else wood
core=R>.2
if m=='jackson':core|=remove_small_objects((sl>50)&~wood,max_size=60)
if os.environ.get('ZONE'):   # ZONE=x0,y0,x1,y1[;...] map metres: rock the pictures miss, taken from the bare ground's own steepness
    for zz in os.environ['ZONE'].split(';'):
        u0,v0,u1,v1=map(float,zz.split(','));zb=np.zeros(g.shape,bool);zb[int((v0-oy)*2):int((v1-oy)*2),int((u0-ox)*2):int((u1-ox)*2)]=1;core|=remove_small_objects(zb&(sl>55),max_size=40)
inside=nd.distance_transform_edt(~core)*.5<1.5;sq=(slice(M,M+h_),slice(M,M+w_));print(tag,'rock now %.0f m2, zone %.0f m2'%((R[sq]>.5).sum()*.25,inside[sq].sum()*.25),flush=True)
if (R[sq]>.5).sum()*.25<40:json.dump(None,open(f'q/{tag}.none','w'));sys.exit()
FB=np.zeros(g.shape,bool);mg=24;FB[M-mg:M+h_+mg,M-mg:M+w_+mg]=1;inside&=FB     # 12 m past the square, so neighbors work from the same points at the seam
SV=dict(jackson=['WY_NConverse_5_2020','WY_NConverse_3_2020'],altabird=['USGS_LPC_UT_Central_QL1_B1_2018_LAS_2019','NV_USFSR4_2_D23'])[m]
a_,b_,c_,d_,crs=json.load(open('/root/w/sm/make/box.json'))[m]
def get(u):
    for k in range(6):
        try:return urllib.request.urlopen('https://s3-us-west-2.amazonaws.com/usgs-lidar-public/'+u,timeout=60).read()
        except Exception as e:x=e;time.sleep(1+2*k)
    raise x
need=nd.binary_dilation(inside,iterations=4)
def points(sv):
    import laspy
    from pyproj import Transformer
    from rasterio.warp import transform_bounds
    E=json.loads(get(sv+'/ept.json'));yy,xx=np.nonzero(need);x0,x1,y0,y1=ox+xx.min()/2,ox+xx.max()/2+.5,oy+yy.min()/2,oy+yy.max()/2+.5;P0,Q0,_,P1,_,_=E['bounds'];S=P1-P0
    # nodes that touch the zone, tested in 24 m boxes
    n8=need[:need.shape[0]//48*48,:need.shape[1]//48*48].reshape(-1,48,need.shape[1]//48,48).any((1,3));B=[transform_bounds(crs,3857,a_+ox+c*24,d_-oy-r*24-24,a_+ox+c*24+24,d_-oy-r*24) for r,c in zip(*np.nonzero(np.pad(n8,((0,1),(0,1)),'edge') if n8.shape[0]*48<need.shape[0] else n8))];B=np.array(B)
    def hit(D,X,Y):
        s=S/2**D;return ((P0+X*s<B[:,2])&(P0+(X+1)*s>B[:,0])&(Q0+Y*s<B[:,3])&(Q0+(Y+1)*s>B[:,1])).any()
    todo=['0-0-0-0'];K=[]
    while todo:
        k0=todo.pop()
        for k,v in json.loads(get(sv+'/ept-hierarchy/'+k0+'.json')).items():
            D,X,Y,_=map(int,k.split('-'))
            if v and hit(D,X,Y):(todo if v==-1 else K).append(k)
    t=Transformer.from_crs(3857,crs,always_xy=True);O=[]
    def rd(k):
        l=laspy.read(io.BytesIO(get(sv+'/ept-data/'+k+'.laz')));r=np.asarray(l.return_number)==np.asarray(l.number_of_returns);c=np.asarray(l.classification).copy();r&=(c!=7)&(c!=18)
        if not r.any():return None
        X,Y=t.transform(np.asarray(l.x)[r],np.asarray(l.y)[r]);u=(X-a_)-ox;v=(d_-Y)-oy;i=(u*2).astype(int);j=(v*2).astype(int);ok=(u>=0)&(v>=0)&(i<need.shape[1])&(j<need.shape[0]);ok[ok]=need[j[ok],i[ok]];q=lambda a:np.asarray(a)[r][ok];c=c[r][ok];c[c==21]=2
        return np.rec.fromarrays([u[ok],v[ok],q(l.z).astype('f8'),c,q(l.intensity).astype('f4'),q(l.point_source_id),q(l.scan_angle_rank if hasattr(l,'scan_angle_rank') else l.scan_angle*.006).astype('f4')],names='x,y,z,c,i,s,a')
    with cf.ThreadPoolExecutor(12) as p:
        for o in p.map(rd,K):
            if o is not None and len(o):O.append(o)
    return np.concatenate(O) if O else None
cell=lambda a,x,y:nd.map_coordinates(a,[y*2-.5,x*2-.5],order=1,mode='nearest')
G2=nd.gaussian_filter(g,2);gy2,gx2=np.gradient(G2,.5);P=None;hv=np.zeros(g.shape,bool)
for sv in SV:
    if P is not None:
        hv[(P['y']*2).astype(int),(P['x']*2).astype(int)]=1;hole=need&nd.binary_opening(nd.distance_transform_edt(~hv)*.5>1.5,iterations=2)
        if m=='altabird':hole|=need&nd.binary_dilation(sl>58,iterations=2)   # the 2023 survey (August and September, no snow, within 5 cm) triples the points on walls
        if hole.sum()*.25<60:break
    q=points(sv)
    if q is None:continue
    if P is not None:q=q[hole[(q['y']*2).astype(int),(q['x']*2).astype(int)]]
    if not len(q):continue
    fl=(q['c']==2)&(np.hypot(cell(gx2,q['x'],q['y']),cell(gy2,q['x'],q['y']))<.9);dz=q['z']-cell(g,q['x'],q['y']);o=float(np.median(dz[fl])) if fl.sum()>200 else 0.;q['z']-=o;q['s']=q['s']%1000+(0 if P is None else 1000);print(sv[:14],len(q),'offset %.3f'%o,flush=True);P=q if P is None else np.concatenate([P,q])
say('points',len(P))
nx,ny=cell(gx2,P['x'],P['y']),cell(gy2,P['x'],P['y']);nl=np.sqrt(nx*nx+ny*ny+1);dn=(P['z']-cell(g,P['x'],P['y']))/nl
# plants out: near a mapped tree only the survey's own ground counts; elsewhere an unclassified point over gentler ground has to sit on it
# a point belongs to the ground if it is within 1.5 m of it, or, on tall walls where height says little, between the lowest and highest ground within 1.5 m of it
hi_,lo_=nd.maximum_filter(g,7),nd.minimum_filter(g,7);jj,ii=(P['y']*2).astype(int),(P['x']*2).astype(int);wall=(np.hypot(nx,ny)>1.6)&(P['z']>lo_[jj,ii]-.5)&(P['z']<hi_[jj,ii]+.5);print('kept on walls',int((wall&(np.abs(dn)>=1.5)).sum()),flush=True)
k=((np.abs(dn)<1.5)|wall)&~((P['c']!=2)&(dn>.35)&(np.hypot(nx,ny)<1.19))&~((P['c']!=2)&wood[(P['y']*2).astype(int),(P['x']*2).astype(int)]);P=P[k];X=np.c_[P['x'],P['y'],P['z']].astype('f8');ref=np.c_[-nx,-ny,np.ones(len(nx))][k]/nl[k][:,None]
if HOLD:
    r=np.random.default_rng(1).random(len(X))<.1;np.savez(f'q/{tag}-hold.npz',X=X[r],s=cell(sl,X[r][:,0],X[r][:,1]),on=nd.map_coordinates((R>.5).astype('u1'),[X[r][:,1]*2-.5,X[r][:,0]*2-.5],order=0));X=X[~r];ref=ref[~r];P=P[~r]
@nb.njit(parallel=True,fastmath=True)
def pca(X,I,ref):
    n=len(I);N=np.zeros((n,3));K=I.shape[1]
    for q in nb.prange(n):
        c=np.zeros(3)
        for a in range(K):
            for b in range(3):c[b]+=X[I[q,a],b]/K
        C=np.zeros((3,3))
        for a in range(K):
            v=X[I[q,a]]-c
            for b in range(3):
                for e in range(3):C[b,e]+=v[b]*v[e]
        w,U=np.linalg.eigh(C);v=U[:,0]
        N[q]=v if v[0]*ref[q,0]+v[1]*ref[q,1]+v[2]*ref[q,2]>0 else -v
    return N
D,I=cKDTree(X).query(X,16,workers=4);N=pca(X,I,ref);r=np.abs(((X[I[:,1:]].mean(1)-X)*N).sum(1));k=(r<.45)&(D[:,8]<np.where(cell(sl,X[:,0],X[:,1])>62,2.6,1.6));X,N,P=X[k],N[k],P[k];say('normals')
# bare ground every half meter round the zone and where no laser point is near
hv=np.zeros(g.shape,bool);hv[(X[:,1]*2).astype(int),(X[:,0]*2).astype(int)]=1;far=nd.distance_transform_edt(~hv)*.5;ring=(nd.distance_transform_edt(~inside)*.5<7)&~inside;fill=inside&(far>1.6)&(sl<62);j,i=np.nonzero(ring|fill);k=inside[(X[:,1]*2).astype(int),(X[:,0]*2).astype(int)]
c=np.c_[i*.5+.25,j*.5+.25,g[j,i]].astype('f8');n=np.c_[-gx[j,i],-gy[j,i],np.ones(len(i))];n/=np.linalg.norm(n,axis=1)[:,None]
# tall walls with no laser point near: the bare ground's own surface, sampled about every half meter, so the new surface can't break through a thin ridge there
j_,i_=np.nonzero(nd.binary_dilation(sl>62,iterations=1)&nd.binary_dilation(inside,iterations=2));q=(j_<g.shape[0]-1)&(i_<g.shape[1]-1);j_,i_=j_[q],i_[q];pt=lambda a,b:np.c_[(i_+a)*.5+.25,(j_+b)*.5+.25,g[j_+b,i_+a]].astype('f8');TT=np.r_[np.stack([pt(0,0),pt(0,1),pt(1,0)],1),np.stack([pt(1,0),pt(0,1),pt(1,1)],1)];w=np.cross(TT[:,2]-TT[:,0],TT[:,1]-TT[:,0]);ar=np.linalg.norm(w,axis=1)/2;w/=2*ar[:,None];w*=np.sign(w[:,2:])
rg=np.random.default_rng(2);nn=np.floor(ar*4+rg.random(len(ar))).astype(int);t_=np.repeat(np.arange(len(ar)),nn);ab=np.sort(rg.random((len(t_),2)),1);W_=np.einsum('na,nad->nd',np.c_[ab[:,0],ab[:,1]-ab[:,0],1-ab[:,1]],TT[t_]);d_far=cKDTree(X).query(W_,distance_upper_bound=1.7,workers=4)[0];q=~np.isfinite(d_far);print('wall face without laser: %.0f of %.0f m2'%(q.sum()/4,len(q)/4),flush=True);c=np.r_[c,W_[q]];n=np.r_[n,w[t_[q]]]
A=np.r_[X[k],c];B=np.r_[N[k],n];np.savez(f'raw/{tag}-in.npz',A=A,B=B,X=X.astype('f4'),N=N.astype('f4'),i=P['i'],s=P['s'],a=P['a'],inside=inside,g=g,R=R,sl=sl.astype('f4'));say('laser',int(k.sum()),'ground',len(c))
