# an average February 1 on the bare ground, then light, photo and heights. light9.py <map> <i,j>... ; OUT=folder (tiles6), KEEP=folder whose photo pictures are reused instead of fetched again
import sys,json,io,os,time,math,urllib.request,concurrent.futures as cf,numpy as np,scipy.ndimage as nd,laspy,glob,rasterio
from pyproj import Transformer
from rasterio.warp import transform_bounds,reproject,Resampling
from rasterio.transform import from_origin
from scipy.interpolate import LinearNDInterpolator
from PIL import Image
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_MAX_RETRY='6')
R0='/root/w/';OUT=os.environ.get('OUT','tiles6');KEEP=os.environ.get('KEEP');m=sys.argv[1];jobs=[tuple(map(int,q.split(','))) for q in sys.argv[2:]];T=768;M=60
C16='USGS_LPC_CO_Central_Western_2016_LAS_2018';DR='CO_DRCOG_3_2020'
# scans in order of how many ground points they have; a later one only fills holes. 'laz' = files fetched from USGS's own server
SV=dict(copper=[C16],winterpark=[DR],abasin=[DR,C16],altabird=['USGS_LPC_UT_Central_QL1_B1_2018_LAS_2019','NV_USFSR4_2_D23'],highlands=['laz','CO_SanLuisJuanMiguel_2_2020'],snowmass=['laz','CO_SanLuisJuanMiguel_2_2020'],steamboat=['laz','CO_NWCO_2_2020'],jackson=['WY_NConverse_5_2020','WY_GrandTetonNP_1_D22'])[m]
B=json.load(open(R0+'sm/make/box.json'))[m];a0,b0,c0,d0,crs=B;z=np.load(R0+f'all/{m}-z.npy',mmap_mode='r');can=np.load(R0+f'all/{m}-can.npy',mmap_mode='r');H,W=z.shape;P5=cf.ThreadPoolExecutor(12)
def cut(q,x0,y0,x1,y1,k=1):return np.asarray(q[np.ix_(np.clip(np.arange(y0//k,y1//k),0,q.shape[0]-1),np.clip(np.arange(x0//k,x1//k),0,q.shape[1]-1))])

# Alta/Snowbird at another snow depth: light11.py altabird i,j ... ; IN=inches at the Snowbird snow station (9,170 ft)
import sys as _s;_s.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import newsnow;from newsnow import snow2
TAB=np.load(os.path.dirname(os.path.abspath(__file__))+'/newrule2.npz')['T'];DEEP=float(os.environ['IN'])*.0254;newsnow.WHOLE=DEEP*1.08;HRS=[int(q) for q in os.environ.get('HRS','8,9,10,11,12,13,14,15').split(',')]
# depth by height against that station's, from NASA's scan of March 18 2021 (it read 71 inches that day, the scan 1.79 m at its height)
HF=([2450,2600,2800,2950,3150,3400],[.85,.92,1.,1.1,1.15,1.15])
def deep(g):return DEEP*nd.gaussian_filter(np.interp(g,*HF).astype('f4'),20)
def built(*a):return None
def snow(g,D,no=None):return snow2(g,D,TAB)
def debush(g,X0,Y0,X1,Y1):
    # ground5 puts unclassified last returns back on treeless steep ground, for cliffs. Below 46 degrees at Highlands and Snowmass they are bushes and small firs (greener than their slope in the photo), so go back to the survey's own ground there. NOT at Steamboat: by Fish Creek they are granite boulders
    z1=cut(z,X0,Y0,X1,Y1).astype('f4');zz=nd.zoom(nd.gaussian_filter(z1,.4),2,order=1,grid_mode=True,mode='nearest');gy,gx=np.gradient(nd.gaussian_filter(z1,3));s=nd.zoom(np.degrees(np.arctan(np.hypot(gx,gy))),2,order=1,grid_mode=True,mode='nearest')
    b=nd.gaussian_filter(g-zz,1);q=nd.binary_dilation((b>.35)&(s<46),iterations=4)&(s<49);w=nd.gaussian_filter(q.astype('f4'),1.2);return (g*(1-w)+zz*w).astype('f4'),float(q.mean())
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
def one(i,j):
    t0=time.time();x0,y0=i*T,j*T;x1,y1=min(W//2*2,x0+T),min(H//2*2,y0+T);X0,Y0,X1,Y1=x0-M,y0-M,x1+M,y1+M;N=R0+f'{OUT}/{m}-t{i}_{j}-';kp=KEEP and f'{KEEP}/{m}-t{i}_{j}-photo.webp';kp=kp if kp and os.path.exists(kp) else None;ph=None if kp else cf.ThreadPoolExecutor(1).submit(photo,x0,y0,x1,y1)
    g0=np.load(R0+f'gd/{m}-{i}_{j}.npy');info=json.load(open(R0+f'gd/{m}-{i}_{j}.json'));dn=np.load(R0+f'gd/{m}-{i}_{j}-dn.npy')/255;g0,bu=debush(g0,X0,Y0,X1,Y1) if m in('highlands','snowmass','altabird') and not any(q[0]=='bushes' for q in info) else (g0,0);info.append(('bushes',round(bu,4)));SN=snow(g0,deep(g0),built(g0,X0,Y0,X1,Y1));f=g0+SN;t1=time.time();c=(slice(M*2,-M*2),)*2
    # heights at the corners of a 2 m grid, both edges included, so neighbours share theirs
    k=nd.uniform_filter(f,4,origin=0);h=k[M*2:M*2+(y1-y0)*2+1:4,M*2:M*2+(x1-x0)*2+1:4];lo=math.floor(h.min());v=np.round((h-lo)/.02).astype('u2');Image.fromarray(np.dstack([v>>8,v&255,v*0]).astype('u1')).save(N+'h.png')
    up=lambda q,k,o=1:nd.zoom(q.astype('f4'),k*2,order=o,grid_mode=True,mode='nearest')
    C=np.repeat(np.repeat(cut(can,X0,Y0,X1,Y1).astype('f4'),2,0),2,1);C1=cut(can,X0,Y0,X1,Y1).astype('f4');f1=f.reshape(f.shape[0]//2,2,f.shape[1]//2,2).mean((1,3));fy,fx=np.gradient(f,.5);n=np.sqrt(fx*fx+fy*fy+1)
    o=np.clip(up(cut(AO,X0,Y0,X1,Y1,2),2)-np.clip((nd.gaussian_filter(f,2)-f)*.16,-.08,.2),.45,1.1)
    gg=nd.gaussian_filter(g0,1.4);yy,xx=np.gradient(gg,.5);sl=np.degrees(np.arctan(np.hypot(xx,yy)));q=np.clip((sl-47)/9,0,1);u=np.clip((SN-.35)/.3,0,1);q=q*(1-u*u*(3-2*u));wd=nd.gaussian_filter((C>2.5).astype('f4'),5);rk=(q*q*(3-2*q)*(1-np.clip(wd*2,0,1)))[c];r=None
    if (rk>.5).mean()>.0004:r=1;Image.fromarray((rk*255).astype('u1')).save(N+'rock.webp',quality=70,method=4)
    def relief(az,al,g=.95):
        q=(-fx*math.sin(az)*math.cos(al)+math.sin(al)+fy*math.cos(az)*math.cos(al))/n;return np.clip(1+g*(q-up(nd.gaussian_filter(q[::4,::4],7.5),2)),.55,1.4)
    def out(col,nm):col=1-np.exp(-1.55*col[c]);Image.fromarray((np.clip(col/.93,0,1)*255).astype('u1')).save(N+f'lit-{nm}.webp',quality=74,method=4)
    out(np.array([.93,.96,1.],'f4')*(np.clip(.93+.4*(o-1),.5,1.03)*relief(math.radians(315),.9,.5))[...,None]*.98,'cloud')
    # trees throw shade up to 110 m, so look past the square's own margin, on the 1 m ground there
    G=60;C2=cut(can,X0-G,Y0-G,X1+G,Y1+G).astype('f4');f2=cut(z,X0-G,Y0-G,X1+G,Y1+G).astype('f4')+DEEP;f2+=np.median(f1-f2[G:-G,G:-G]);f2[G:-G,G:-G]=f1
    for hr in HRS:
        az,al=sun(hr+.5);V=(math.sin(az)*math.cos(al),math.sin(al),-math.cos(az)*math.cos(al));lam=np.clip((-fx*V[0]+V[1]-fy*V[2])/n,0,1);far=up(cut(FA[hr],X0,Y0,X1,Y1,2),2)/255
        near=nd.gaussian_filter(sh(f,f,.5,1,48,az,al,.8),.6);tr=up(nd.gaussian_filter(sh(f2+C2,f2,1,1.5,min(110,32/math.tan(al)),az,al,1.5),.6)[G:-G,G:-G],1) if (C2>1).any() else 1
        warm=np.array([1.02,.93,.80],'f4')*(np.array([1,.93,.82],'f4') if al<.2 else 1);out(sky*(o*relief(az,.75))[...,None]+warm*(lam*far*np.minimum(near,1)*tr)[...,None],hr)
    None if kp else Image.fromarray(ph.result()).save(N+'photo.webp',quality=72,method=4)
    S=sum(os.path.getsize(q) for q in glob.glob(N+'*'));json.dump(dict(i=i,j=j,w=x1-x0,h=y1-y0,lo=lo,r=r,dn=round(float(dn.mean()),2),sn=DEEP,info=info,kb=S//1000),open(N+'x.json','w'));print(m,i,j,'ground %d s all %d s %d kB'%(t1-t0,time.time()-t0,S//1000),info,flush=True)
for i,j in jobs:
    if os.environ.get('AGAIN') or not os.path.exists(R0+f'{OUT}/{m}-t{i}_{j}-x.json'):one(i,j)
