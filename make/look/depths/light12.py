# a chosen snow depth on the bare ground, then light, photo and heights. light12.py <map> <i,j>... ; OUT=folder (tiles6), KEEP=folder whose photo pictures are reused instead of fetched again
import sys,json,io,os,time,math,urllib.request,concurrent.futures as cf,numpy as np,scipy.ndimage as nd,laspy,glob,rasterio
from pyproj import Transformer
from rasterio.warp import transform_bounds,reproject,Resampling
from rasterio.transform import from_origin
from scipy.interpolate import LinearNDInterpolator
from PIL import Image,ImageDraw
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_MAX_RETRY='6')
R0='/root/w/';OUT=os.environ.get('OUT','tiles6');KEEP=os.environ.get('KEEP');m=sys.argv[1];jobs=[tuple(map(int,q.split(','))) for q in sys.argv[2:]];T=768;M=60
C16='USGS_LPC_CO_Central_Western_2016_LAS_2018';DR='CO_DRCOG_3_2020'
# scans in order of how many ground points they have; a later one only fills holes. 'laz' = files fetched from USGS's own server
SV=dict(copper=[C16],winterpark=[DR],abasin=[DR,C16],altabird=['USGS_LPC_UT_Central_QL1_B1_2018_LAS_2019','NV_USFSR4_2_D23'],highlands=['laz','CO_SanLuisJuanMiguel_2_2020'],snowmass=['laz','CO_SanLuisJuanMiguel_2_2020'],steamboat=['laz','CO_NWCO_2_2020'],jackson=['WY_NConverse_5_2020','WY_GrandTetonNP_1_D22'])[m]
B=json.load(open(R0+'sm/make/box.json'))[m];a0,b0,c0,d0,crs=B;z=np.load(R0+f'all/{m}-z.npy',mmap_mode='r');can=np.load(R0+f'all/{m}-can.npy',mmap_mode='r');H,W=z.shape;P5=cf.ThreadPoolExecutor(12)
def cut(q,x0,y0,x1,y1,k=1):return np.asarray(q[np.ix_(np.clip(np.arange(y0//k,y1//k),0,q.shape[0]-1),np.clip(np.arange(x0//k,x1//k),0,q.shape[1]-1))])

# Any mountain at another snow depth: light12.py <map> i,j ... ; STATE=thin|now|avg|rec, in stations.json (inches at the snow station, and depth by height)
import sys as _s;_s.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import newsnow;from newsnow import snow2
from scipy.special import erfinv
TAB=np.load(os.path.dirname(os.path.abspath(__file__))+'/newrule2.npz')['T'];HRS=[int(q) for q in os.environ.get('HRS','8,9,10,11,12,13,14,15').split(',')]
ST=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/stations.json'))[m];QS=ST[os.environ['STATE']]
# depth (m) by height above the sea for this state; one share of the average, or one by height
HF=(ST['h'],(np.array(ST['m'])*np.array(QS['x'])).tolist());DEEP=float(np.interp(np.median(z[::20,::20]),*HF)) if m!='altabird' else HF[1][2];newsnow.WHOLE=DEEP if m!='altabird' else DEEP*1.08
def deep(g):return nd.gaussian_filter(np.interp(g,*HF).astype('f4'),20)
# buildings, lift ends (OpenStreetMap, getbuilt.py) and village boxes, as in light9d.py and light10.py: steep there is a wall, not rock
NO=json.load(open(R0+f'osmb/{m}.json')) if os.path.exists(R0+f'osmb/{m}.json') else dict(b=[],s=[]);BUILT=dict(copper=[(1200,500,4660,1800)],winterpark=[(3500,0,4550,780)]).get(m,[])
def built(X0,Y0,X1,Y1):
    im=Image.new('1',((X1-X0)*2,(Y1-Y0)*2));d=ImageDraw.Draw(im);t=lambda p:((p[0]-X0)*2,(p[1]-Y0)*2)
    for b in NO['b']:
        if len(b)>2:d.polygon([t(p) for p in b],fill=1,outline=1)
    o=np.asarray(im);o=nd.distance_transform_edt(~o)<=50 if o.any() else np.zeros(o.shape,bool);im=Image.new('1',im.size);d=ImageDraw.Draw(im)
    for p in NO['s']:x,y=t(p);d.ellipse((x-30,y-30,x+30,y+30),fill=1)
    for l,a,r,b in BUILT:d.rectangle((*t((l,a)),*t((r,b))),fill=1)
    return o|np.asarray(im)
# ridges the wind thins (Copper, Winter Park): share of ground showing in an ordinary midwinter by satellite, as in light10.py. In a record snowpack less shows, by eye: the share goes down as the depth goes up
SF=R0+f's2/{m}-snow.npy';SF=np.load(SF) if os.path.exists(SF) else None;BK=min(1,1/float(np.mean(QS['x'])))
def thin(X0,Y0,X1,Y1):
    if SF is None:return None
    b=np.where(SF>=0,np.clip((1-SF/.9-.05)*1.3,0,.7),0);b=nd.gaussian_filter(b,.6)*BK;yy,xx=np.mgrid[Y0*2:Y1*2,X0*2:X1*2].astype('f4');return nd.map_coordinates(b,[(yy+.5)/20-.5,(xx+.5)/20-.5],order=1,mode='nearest').astype('f4')
def snow(g,D,no=None):return snow2(g,D,TAB)
def lay(g,*B):
    S=snow(g,deep(g));b=thin(*B);return S if b is None else S*(1-np.clip(1.6*b,0,.75)),b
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
    g0=np.load(R0+f'gd/{m}-{i}_{j}.npy');info=json.load(open(R0+f'gd/{m}-{i}_{j}.json'));dn=np.load(R0+f'gd/{m}-{i}_{j}-dn.npy')/255;g0,bu=debush(g0,X0,Y0,X1,Y1) if m in('highlands','snowmass','altabird') and not any(q[0]=='bushes' for q in info) else (g0,0);info.append(('bushes',round(bu,4)));SN,BR=lay(g0,X0,Y0,X1,Y1);f=g0+SN;t1=time.time();c=(slice(M*2,-M*2),)*2
    # heights at the corners of a 2 m grid, both edges included, so neighbours share theirs
    k=nd.uniform_filter(f,4,origin=0);h=k[M*2:M*2+(y1-y0)*2+1:4,M*2:M*2+(x1-x0)*2+1:4];lo=math.floor(h.min());v=np.round((h-lo)/.02).astype('u2');Image.fromarray(np.dstack([v>>8,v&255,v*0]).astype('u1')).save(N+'h.png')
    up=lambda q,k,o=1:nd.zoom(q.astype('f4'),k*2,order=o,grid_mode=True,mode='nearest')
    C=np.repeat(np.repeat(cut(can,X0,Y0,X1,Y1).astype('f4'),2,0),2,1);C1=cut(can,X0,Y0,X1,Y1).astype('f4');f1=f.reshape(f.shape[0]//2,2,f.shape[1]//2,2).mean((1,3));fy,fx=np.gradient(f,.5);n=np.sqrt(fx*fx+fy*fy+1)
    o=np.clip(up(cut(AO,X0,Y0,X1,Y1,2),2)-np.clip((nd.gaussian_filter(f,2)-f)*.16,-.08,.2),.45,1.1)
    gg=nd.gaussian_filter(g0,1.4);yy,xx=np.gradient(gg,.5);sl=np.degrees(np.arctan(np.hypot(xx,yy)));q=np.clip((sl-47)/9,0,1);u=np.clip((SN-.35)/.3,0,1);q=q*(1-u*u*(3-2*u));wd=nd.gaussian_filter((C>2.5).astype('f4'),5);q=q*q*(3-2*q)
    if BR is not None and (BR>.02).any():
        # wind strips the humps first, as in light10.py
        e=nd.gaussian_filter(g0,1.2)-nd.gaussian_filter(g0,7);e=e/np.sqrt(nd.gaussian_filter(e*e,20)+1e-4);q=np.maximum(q,np.clip((e-1.41421*erfinv(np.clip(1-2*BR,-.99,.999)))*2.2+.35,0,1)*np.clip(BR*20-.2,0,1)*.8*np.clip((sl-6)/8,.25,1))
    nb=built(X0,Y0,X1,Y1);q=q*(1-np.clip(nd.gaussian_filter(nb.astype('f4'),1.2)*1.3,0,1)) if nb.any() else q
    rk=(q*(1-np.clip(wd*2,0,1)))[c];r=None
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
