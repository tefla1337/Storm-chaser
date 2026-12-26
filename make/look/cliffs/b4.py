# b4.py <map> <i,j> <out folder> : light, rock and laser brightness for each corner, then the packed file the page reads
import sys;sys.path.insert(0,'/root/w/sm/make/look/desktop')
from lib import *
import time,gzip,multiprocessing as mp,meshoptimizer as mo
from scipy.spatial import cKDTree
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
from pyproj import Transformer
m,(I_,J_),OUT=sys.argv[1],map(int,sys.argv[2].split(',')),sys.argv[3];tag=f'{m}-{I_}_{J_}'+os.environ.get('TAG','');t0=time.time();say=lambda *a:print('%4.0fs'%(time.time()-t0),*a,flush=True)
A=np.load(f'raw/{tag}-in.npz');M1=np.load(f'raw/{tag}-mesh.npz');Q=np.load(f'raw/{tag}-full.npz');V,F=M1['V'],M1['F'];fv,ff=Q['V'].astype('f8'),Q['F'];ins,R,g=A['inside'],A['R'],A['g'];X0,Y0=I_*768,J_*768;ox,oy=X0-60,Y0-60;TLm=TL(m)
unit=lambda a:a/np.maximum(np.linalg.norm(a,axis=1),1e-9)[:,None]
def vn(V,F):
    c=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,1]]-V[F[:,0]]);N=np.zeros_like(V)
    for a in range(3):
        for b in range(3):N[:,b]+=np.bincount(F[:,a],c[:,b],len(V))
    return unit(N)
fn=vn(fv,ff);d,i=cKDTree(fv).query(V,9,workers=4);N=unit(fn[i[:,:4]].sum(1));N2=unit(fn[i].sum(1));n=len(V)
corner=lambda a,P:nd.map_coordinates(a,[P[:,1]*2,P[:,0]*2],order=1,mode='nearest')
deg=np.degrees(np.arccos(np.clip(N2[:,2],-1,1)));q=np.clip((deg-47)/9,0,1);rock=q*q*(3-2*q)
# laser brightness without the flight line, the height and the angle the beam struck at
X=A['X'].astype('f8');Np=A['N'];y=np.log(np.maximum(A['i'],1.));s=A['s'];an=A['a'];C=[];beam=np.zeros_like(X);beam[:,2]=1
for l in np.unique(s):
    k=s==l
    if k.sum()<500:C.append(k*1.);continue
    G=np.linalg.lstsq(np.c_[X[k,:2],np.ones(k.sum())],an[k],rcond=None)[0];g_=G[:2]/max(np.linalg.norm(G[:2]),1e-9);t=np.tan(np.radians(an[k]));beam[k]=unit(np.c_[-g_[0]*t,-g_[1]*t,np.ones(k.sum())]);C+=[k*1.,k*(X[:,2]-X[:,2].mean())/100]
ci=np.clip((beam*Np).sum(1),.05,1);C+=[np.log(ci),np.log(ci)**2];C=np.stack(C,1);w=np.ones(len(y),bool)
for _ in range(3):co=np.linalg.lstsq(C[w][::3],y[w][::3],rcond=None)[0];r=y-C@co;w=np.abs(r)<2.5*r[w].std()
steep=Np[:,2]<.65;steep=steep if steep.sum()>50 else w;r-=np.median(r[steep]);d,i=cKDTree(X).query(V,5,workers=4,distance_upper_bound=1.2);b=np.where(np.isfinite(d[:,4]),np.median(np.r_[r,0][np.minimum(i,len(r))],1),0);alb=np.clip(b/max(r[steep&w].std(),1e-3)/2.5,-1,1);say('brightness')
# the snow sheet: the live surface, with the drawn rock left out. Where the map has several snow depths, the thinnest
L_=sys.modules['lib'];VB=L_.V
if m=='altabird':L_.V=VB+'altabird-d16/'
TLm=TL(m)
H=nd.uniform_filter(g,2,origin=0)+1.
for a in(-1,0,1):
    for b_ in(-1,0,1):
        q=TLm.get((I_+a,J_+b_))
        if not q:continue
        U=up(live(m,q),4);f=sys.modules['lib'].V+f'{m}-t{q[0]}_{q[1]}-fine.webp'
        if os.path.exists(f):U=U+(np.asarray(Image.open(f).convert('RGB'))[...,0].astype('f4')-128)*.05
        y=M+b_*T;x=M+a*T;y0,y1=max(0,y),min(H.shape[0],y+U.shape[0]);x0,x1=max(0,x),min(H.shape[1],x+U.shape[1])
        if y1>y0 and x1>x0:H[y0:y1,x0:x1]=U[y0-y:y1-y,x0-x:x1-x]
def hmesh(Z,x0,y0,st,skip=None):
    h,w=Z.shape;yy,xx=np.mgrid[:h,:w];P=np.c_[x0+xx.ravel()*st,y0+yy.ravel()*st,Z.ravel()];k=(np.arange(h-1)[:,None]*w+np.arange(w-1));k=k[~skip] if skip is not None else k.ravel();return P,np.r_[np.c_[k,k+w,k+1],np.c_[k+1,k+w,k+w+1]]
Rl=np.zeros(g.shape,'f4');f=sys.modules['lib'].V+f'{m}-t{I_}_{J_}-rock.webp';a=np.asarray(Image.open(f).convert('L')).astype('f4')/255 if os.path.exists(f) else np.zeros((2,2));Rl[M:M+a.shape[0],M:M+a.shape[1]]=a;hy,hx=np.gradient(H,.5);hole=((Rl>.3)|((np.hypot(hx,hy)>1.7)&(A['sl']>62)))&ins
P1,F1=hmesh(H,0,0,.5,hole[:-1,:-1]);T3=np.fromfile(VB+m+'-trees.bin','u2').reshape(-1,3)/10.;k=(T3[:,0]>ox)&(T3[:,0]<ox+g.shape[1]/2)&(T3[:,1]>oy)&(T3[:,1]<oy+g.shape[0]/2);T3=T3[k]
near_cl=nd.distance_transform_edt(~ins)*.5<100;T3=T3[near_cl[((T3[:,1]-oy)*2).astype(int),((T3[:,0]-ox)*2).astype(int)]];tz=corner(H,np.c_[T3[:,0]-ox,T3[:,1]-oy]) if len(T3) else [];th=np.arange(7)/7*2*np.pi;ring=np.c_[np.cos(th),np.sin(th)];TP=[];TF=[];e=np.arange(7)
for a,(x,y_,h) in enumerate(T3):r_=max(.55,h*.1);TP.append(np.r_[np.c_[x-ox+ring[:,0]*r_,y_-oy+ring[:,1]*r_,np.full(7,tz[a]+h*.12)],[[x-ox,y_-oy,tz[a]+h]]]);TF.append(np.c_[e,(e+1)%7,np.full(7,7)]+a*8)
def scene(*L):
    s=rs.EmbreeScene();return s,[TriangleMesh(s,p.astype('f4'),f.astype('i4')) for p,f in L]
near=scene((V,F),(P1,F1),*([(np.concatenate(TP),np.concatenate(TF))] if TP else []));bare_=scene((V,F),(P1,F1));z=np.load(f'pts/dem-{m}.npz');far=scene(hmesh(z['z']+1.2,float(z['x0'])-ox+5,float(z['y0'])-oy+5,10.));O=(V+N*.12).astype('f4')
hit=lambda sc,o,dr,dist:sc[0].run(o.astype('f4'),np.broadcast_to(dr,o.shape).astype('f4').copy(),dists=np.full(len(o),dist,'f4'),query='OCCLUDED')!=-1
L=open(SM+'make/look/lit2.py').read();e=dict(math=math,np=np);a,b,c,d_,crs=json.load(open(SM+'make/box.json'))[m];LL=Transformer.from_crs(crs,4326,always_xy=True).transform((a+c)/2,(b+d_)/2);e.update(LON=LL[0],LAT=LL[1]);exec(L[L.index('def sun(h)'):L.index('def save(')],e);SV=[]
for hr in range(8,16):az,al=e['sun'](hr+.5);SV.append((math.sin(az)*math.cos(al),-math.cos(az)*math.cos(al),math.sin(al)))
def job(j):
    kind,k=j;rng=np.random.default_rng(k+100*(kind=='sun'))
    if kind=='sun':
        s_=np.array(SV[k]);o=np.zeros(n,'f4');lit=N@s_>-.02;f=np.ones(n,bool);f[lit]=hit(far,O[lit]+s_*140,s_,9000);lit&=~f
        for a in range(4):
            j_=s_+rng.normal(0,.008,3);j_/=np.linalg.norm(j_);v=np.zeros(n,bool);v[lit]=~hit(near,O[lit],j_,150);o+=v/4
        return o
    o=np.zeros(n,'f4');t1=unit(np.cross(N,[.3,.5,.81]));t2=np.cross(N,t1)
    for a in range(10):
        r1,r2=rng.random(n),rng.random(n);ph=2*np.pi*r1;rr=np.sqrt(r2);dr=t1*(np.cos(ph)*rr)[:,None]+t2*(np.sin(ph)*rr)[:,None]+N*np.sqrt(1-r2)[:,None];o+=np.where(hit(bare_,O,dr,15),.38,np.where(dr[:,2]<0,.8,1.))/10
    return o
with mp.get_context('fork').Pool(4) as p:r=p.map(job,[('sun',k) for k in range(8)]+[('sky',k) for k in range(4)],chunksize=1)
vis=np.stack(r[:8],1);ao=np.mean(r[8:],0);i=cKDTree(V).query(V,5,workers=4)[1];vis=vis*.5+vis[i].mean(1)*.5;ao=ao*.4+ao[i].mean(1)*.6;say('light')
# faces in an order that keeps corners close together, corners in the order they are first used
I=np.ascontiguousarray(F.ravel().astype('u4'));o=np.zeros_like(I);mo.optimize_vertex_cache(o,I,vertex_count=n);u,fi=np.unique(o,return_index=True);od=o[np.sort(fi)];mm=np.zeros(n,'i8');mm[od]=np.arange(len(od));o=mm[o];lo=V.min(0);P=np.round((V-lo)/.02).astype('i8')[od];n=len(od);assert P.max()<65536,P.max()
p=N/np.abs(N).sum(1)[:,None];ne=p[:,2]<0;sg=lambda a:np.where(a>=0,1.,-1.);ox_,oy_=np.where(ne,(1-np.abs(p[:,1]))*sg(p[:,0]),p[:,0]),np.where(ne,(1-np.abs(p[:,0]))*sg(p[:,1]),p[:,1]);b=lambda a,lv:np.clip(np.round(a*lv),0,lv).astype('u1')[od]
v4=np.round(np.clip(vis,0,1)*15).astype('u1');v8=v4[:,::2]*16+v4[:,1::2];S=[b(ox_*.5+.5,62),b(oy_*.5+.5,62),b(ao,31),b(rock,15)*16+b(alb*.5+.5,14)]+[v8[od,a] for a in range(4)]
buf=b'';zz=lambda a:((a<<1)^(a>>63)).astype('u4')
for a in range(3):q=zz(np.diff(P[:,a],prepend=0));buf+=b''.join((q>>s&255).astype('u1').tobytes() for s in(0,8,16))
for a in S:buf+=np.diff(a.astype('i4'),prepend=0).astype('u1').tobytes()
hi=np.maximum.accumulate(np.r_[-1,o[:-1]]);ic=(hi+1-o).astype('u4');buf+=b''.join((ic>>s&255).astype('u1').tobytes() for s in(0,8,16))
# where faces stand, 1 m cells: a cell counts when the zone reaches half a meter past it
W,Hh=(g.shape[1]-2*M)//2,(g.shape[0]-2*M)//2;zn=nd.binary_erosion(ins,iterations=1,border_value=1)[M:M+Hh*2,M:M+W*2].reshape(Hh,2,W,2).all((1,3));hd=json.dumps(dict(v=2,n=n,f=len(F),lo=[round(float(x),3) for x in(lo[0]+ox,lo[2],lo[1]+oy)],st=.02,w=W,h=Hh)).encode();hd+=b' '*(-len(hd)%4)
# the ground is left out only where the faces really cover it: four rays straight down in each cell
sc=scene((V,F));yy,xx=np.mgrid[:Hh*2,:W*2];k=np.repeat(np.repeat(zn,2,0),2,1).ravel();O_=np.c_[60+xx.ravel()[k]*.5+.25,60+yy.ravel()[k]*.5+.25,np.full(k.sum(),V[:,2].max()+5)].astype('f4');c_=np.zeros(k.size,bool);c_[k]=hit(sc,O_,np.array([0,0,-1.]),3000);z0=zn.sum();zn=zn&nd.binary_dilation(~nd.binary_opening(~c_.reshape(Hh*2,W*2),iterations=1)).reshape(Hh,2,W,2).all((1,3));print('zone cells',z0,'covered',zn.sum())
stp=(nd.binary_closing(A['sl']>62)&ins)[M:M+Hh*2,M:M+W*2].reshape(Hh,2,W,2).any((1,3))&zn   # and where the bare ground is a wall, on which steep snow doesn't stay
raw=np.uint32(len(hd)).tobytes()+hd+np.packbits(zn).tobytes()+np.packbits(stp).tobytes()+buf;fo=f'{OUT}/{m}-t{I_}_{J_}-cliff.bin';open(fo,'wb').write(gzip.compress(raw,9));print(tag,'corners',n,'faces',len(F),'MB %.2f'%(os.path.getsize(fo)/1e6),'%.0fs'%(time.time()-t0),flush=True)
