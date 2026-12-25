# finest ground, light, photo and heights for one map's squares. tile5.py <map> <i,j> <i,j>...   writes tiles/<map>-t<i>_<j>-*.{webp,png}
import sys,json,io,os,time,math,urllib.request,concurrent.futures as cf,numpy as np,scipy.ndimage as nd,laspy,glob,rasterio
from pyproj import Transformer
from rasterio.warp import transform_bounds,reproject,Resampling
from rasterio.transform import from_origin
from scipy.interpolate import LinearNDInterpolator
from PIL import Image
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_MAX_RETRY='6')
R0='/root/w/';m=sys.argv[1];jobs=[tuple(map(int,q.split(','))) for q in sys.argv[2:]];T=768;M=60
C16='USGS_LPC_CO_Central_Western_2016_LAS_2018';DR='CO_DRCOG_3_2020'
# scans in order of how many ground points they have; a later one only fills holes. 'laz' = files fetched from USGS's own server
SV=dict(copper=[C16],winterpark=[DR],abasin=[DR,C16],altabird=['USGS_LPC_UT_Central_QL1_B1_2018_LAS_2019','NV_USFSR4_2_D23'],highlands=['laz','CO_SanLuisJuanMiguel_2_2020'],snowmass=['laz','CO_SanLuisJuanMiguel_2_2020'],steamboat=['laz','CO_NWCO_2_2020'],jackson=['WY_NConverse_5_2020','WY_GrandTetonNP_1_D22'])[m]
B=json.load(open(R0+'sm/make/box.json'))[m];a0,b0,c0,d0,crs=B;z=np.load(R0+f'all/{m}-z.npy',mmap_mode='r');can=np.load(R0+f'all/{m}-can.npy',mmap_mode='r');H,W=z.shape;P5=cf.ThreadPoolExecutor(12)
def cut(q,x0,y0,x1,y1,k=1):return np.asarray(q[np.ix_(np.clip(np.arange(y0//k,y1//k),0,q.shape[0]-1),np.clip(np.arange(x0//k,x1//k),0,q.shape[1]-1))])
def get(u):
    for k in range(8):
        try:return urllib.request.urlopen(u,timeout=60).read()
        except Exception as e:x=e;time.sleep(1+2*k)
    raise x
EP={}
def ept(sv,X0,Y0,X1,Y1):
    R='https://s3-us-west-2.amazonaws.com/usgs-lidar-public/'+sv+'/'
    if sv not in EP:
        E=json.loads(get(R+'ept.json'));x0,y0,_,x1,_,_=E['bounds'];S=x1-x0;bx=transform_bounds(crs,3857,a0-99,b0-99,c0+99,d0+99);N={};todo=['0-0-0-0']
        hit=lambda D,X,Y,b:x0+X*S/2**D<b[2] and x0+(X+1)*S/2**D>b[0] and y0+Y*S/2**D<b[3] and y0+(Y+1)*S/2**D>b[1]
        while todo:
            nx=[]
            for h in P5.map(lambda k:json.loads(get(R+'ept-hierarchy/'+k+'.json')),todo):
                for k,v in h.items():
                    D,X,Y,_=map(int,k.split('-'))
                    if hit(D,X,Y,bx):
                        if v==-1:nx.append(k)
                        elif v>0:N[k]=(D,X,Y)
            todo=nx
        EP[sv]=(N,hit)
    N,hit=EP[sv];b=transform_bounds(crs,3857,a0+X0,d0-Y1,a0+X1,d0-Y0);t=Transformer.from_crs(3857,crs,always_xy=True)
    return list(P5.map(lambda k:pick(laspy.read(io.BytesIO(get(R+'ept-data/'+k+'.laz'))),t,1.,X0,Y0,X1,Y1),[k for k,v in N.items() if hit(*v,b)]))
def pick(l,t,fz,X0,Y0,X1,Y1):
    c=np.asarray(l.classification);k=(c==2)|((c==1)&(np.asarray(l.return_number)==np.asarray(l.number_of_returns)));X,Y=t.transform(np.asarray(l.x)[k],np.asarray(l.y)[k]);X=X-a0;Y=d0-Y;Z=np.asarray(l.z)[k]*fz;c=c[k];q=(X>=max(0,X0))&(X<min(W,X1))&(Y>=max(0,Y0))&(Y<min(H,Y1));X,Y,Z,c=X[q],Y[q],Z[q],c[q]
    # open ground also takes unclassified last returns within a hand's width of the ground: Winter Park's 2020 survey left 3 to 5 a square meter unsorted. Rock with no trees keeps its unclassified last returns: the survey's own ground filter throws cliffs away
    i,j=np.clip((X-X0).astype(int),0,X1-X0-1),np.clip((Y-Y0).astype(int),0,Y1-Y0-1);dz=Z-nd.map_coordinates(Z1,[Y-Y0-.5,X-X0-.5],order=1,mode='nearest');g=(c==2)|(ROCK[j,i]&(abs(dz)<6))|(OPEN[j,i]&(dz>-.2)&(dz<.12));return np.c_[np.clip(X[g]-X0,0,X1-X0-.01),np.clip(Y[g]-Y0,0,Y1-Y0-.01),Z[g]].astype("f4")
def lazs(X0,Y0,X1,Y1):
    o=[]
    for f in glob.glob(R0+f'sp/{m}-*.npz'):
        q=np.load(f);b=q['b']
        if b[0]<X1 and b[2]>X0 and b[1]<Y1 and b[3]>Y0:
            A=q['a'];c=A[:,3]==2;k=(A[:,0]>=max(0,X0))&(A[:,0]<min(W,X1))&(A[:,1]>=max(0,Y0))&(A[:,1]<min(H,Y1));A=A[k];c=c[k];i,j=(A[:,0]-X0).astype(int),(A[:,1]-Y0).astype(int);g=c|(ROCK[j,i]&(abs(A[:,2]-Z1[j,i])<6));A=A[g];o.append(np.c_[np.clip(A[:,0]-X0,0,X1-X0-.01),np.clip(A[:,1]-Y0,0,Y1-Y0-.01),A[:,2]].astype("f4"))
    return o
def grid(P,w,h):
    ci=(P[:,0]*2).astype(int);cj=(P[:,1]*2).astype(int);id=cj*w+ci;n=np.bincount(id,minlength=w*h);f=lambda v:(np.bincount(id,v.astype('f8'),w*h)/np.maximum(n,1));return n.reshape(h,w),f(P[:,0]),f(P[:,1]),f(P[:,2])
def ground(X0,Y0,X1,Y1):
    global Z1,ROCK,OPEN
    Z1=cut(z,X0,Y0,X1,Y1).astype('f4');Z1=nd.gaussian_filter(Z1,1) if m=='abasin' else Z1;c=cut(can,X0,Y0,X1,Y1);wood=nd.binary_dilation(c>=2.5,iterations=4);s=nd.gaussian_filter(Z1,1);gy,gx=np.gradient(s);ROCK=(np.hypot(gx,gy)>.625)&~wood;OPEN=~wood;w,h=(X1-X0)*2,(Y1-Y0)*2;G=None;info=[]
    for sv in SV:
        o=[q for q in (lazs if sv=='laz' else lambda *b:ept(sv,*b))(X0,Y0,X1,Y1) if len(q)]
        if not o:info.append((sv[:12],0));continue
        P=np.concatenate(o);tq=time.time();off=np.median(P[:,2]-Z1[P[:,1].astype(int),P[:,0].astype(int)]);n,x,y,v=grid(P,w,h);info.append((sv[:12],round(len(P)/((X1-X0)*(Y1-Y0)),1),round(float(off),2)));x,y,v=(q.reshape(h,w) for q in(x,y,v));v=v-off
        if G is None:G=[n>0,x,y,v]
        else:
            u=(n>0)&~nd.binary_dilation(G[0],iterations=2)
            for A,b in zip(G[1:],(x,y,v)):A[u]=b[u]
            G[0]=G[0]|u
    zz=np.repeat(np.repeat(Z1,2,0),2,1);zz=nd.gaussian_filter(zz,1)
    if G is None:return zz,info,zz*0
    # each half-meter cell: how far its points sit off the 1 m ground, carried to the cell's middle; holes take the points around them, near ones first
    q,x,y,v=G;Zg=nd.gaussian_filter(Z1,.5);r=np.where(q,v-nd.map_coordinates(Zg,[y-.5,x-.5],order=1,mode='nearest'),0).astype('f4');w0=q.astype('f4');yy,xx=np.mgrid[0:h,0:w].astype('f4');base=nd.map_coordinates(Zg,[yy/2-.25,xx/2-.25],order=1,mode='nearest');out=np.zeros((h,w),'f4');left=np.ones((h,w),'f4')
    md=nd.gaussian_filter(r,2)/np.maximum(nd.gaussian_filter(w0,2),1e-3);bad=q&(abs(r-md)>1.5);w0[bad]=0;r[bad]=0
    out+=r*w0;left-=w0
    for sg in(.8,2,5,14):
        a=nd.gaussian_filter(w0,sg);b=nd.gaussian_filter(r*w0,sg)/np.maximum(a,1e-4);k=left*np.clip(a*8,0,1);out+=k*b;left-=k
    out+=base;g=left>.5;b=bad
    # where points are thin (deep woods), smooth more: no flat triangles between them
    dn=nd.gaussian_filter(q.astype('f4'),3);k=np.clip((dn-.08)/.3,0,1);out=out*0+nd.gaussian_filter(out,2.6)*(1-k)+nd.gaussian_filter(out,.7)*k;info.append(('fill s',round(time.time()-tq)));info.append(('gap',round(float(g.mean()),4),'spike',round(float(b.mean()),4),'cells',round(float(q.mean()),2)));return out.astype('f4'),info,dn
L=open(R0+'src/lit2.py').read();ns=dict(math=math,np=np);LL=Transformer.from_crs(crs,4326,always_xy=True).transform((a0+c0)/2,(b0+d0)/2);ns.update(LON=LL[0],LAT=LL[1]);exec(L[L.index('def sun(h)'):L.index('def save(')],ns);sun,sh=ns['sun'],ns['sh'];sky=np.array([.50,.60,.76],'f4')
FA={h:np.load(R0+f'farr/{m}-{h}.npy',mmap_mode='r') for h in range(8,16)};AO=np.load(R0+f'farr/{m}-ao.npy',mmap_mode='r')
def photo(X0,Y0,X1,Y1):
    J=lambda u,q=None:json.loads(urllib.request.urlopen(urllib.request.Request(u,q,{'Content-Type':'application/json'}),timeout=60).read());ll=transform_bounds(crs,4326,a0+X0,d0-Y1,a0+X1,d0-Y0);S='https://planetarycomputer.microsoft.com/api/'
    for k in range(6):
        try:
            F=J(S+'stac/v1/search',json.dumps(dict(collections=['naip'],bbox=ll,datetime='2022-01-01/2024-12-31',limit=30)).encode())['features'];F.sort(key=lambda f:f['properties']['datetime'],reverse=True);yr=F[0]['properties']['datetime'][:4];tok=J(S+'sas/v1/token/naip')['token'];w,h=(X1-X0)*2,(Y1-Y0)*2;P=np.zeros((3,h,w),'u1')
            for f in F:
                if f['properties']['datetime'][:4]!=yr or (P.sum(0)>0).all():continue
                with rasterio.open('/vsicurl/'+f['assets']['image']['href']+'?'+tok) as r:o=np.zeros_like(P);reproject(rasterio.band(r,[1,2,3]),o,dst_transform=from_origin(a0+X0,d0-Y0,.5,.5),dst_crs=crs,resampling=Resampling.average);q=P.sum(0)==0;P[:,q]=o[:,q]
            return P.transpose(1,2,0)
        except Exception as e:x=e;time.sleep(3+4*k)
    raise x
def edge(f,X0,Y0):
    # past the map's edge: carry the edge outward
    h,w=f.shape;return f[np.ix_(np.clip(np.arange(h),max(0,-Y0*2),min(h,(H-Y0)*2)-1),np.clip(np.arange(w),max(0,-X0*2),min(w,(W-X0)*2)-1))]
for i,j in jobs:
    if os.path.exists(R0+f'gd/{m}-{i}_{j}.json'):continue
    try:
        t0=time.time();x0,y0=i*T,j*T;x1,y1=min(W//2*2,x0+T),min(H//2*2,y0+T);X0,Y0,X1,Y1=x0-M,y0-M,x1+M,y1+M;f,info,dn=ground(X0,Y0,X1,Y1);np.save(R0+f'gd/{m}-{i}_{j}.npy',edge(f,X0,Y0));np.save(R0+f'gd/{m}-{i}_{j}-dn.npy',(np.clip(dn,0,1)*255).astype('u1')[::4,::4]);json.dump(info,open(R0+f'gd/{m}-{i}_{j}.json','w'));print(m,i,j,'%d s'%(time.time()-t0),info,flush=True)
    except Exception as e:print('FAIL',m,i,j,repr(e)[:300],flush=True)
