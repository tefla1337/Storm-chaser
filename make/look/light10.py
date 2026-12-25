# an average February 1 on the bare ground, then light, photo and heights. light10.py <map> <i,j>... ; OUT=folder (tiles6), KEEP=folder whose photo pictures are reused instead of fetched again
import sys,json,io,os,time,math,urllib.request,concurrent.futures as cf,numpy as np,scipy.ndimage as nd,laspy,glob,rasterio
from pyproj import Transformer
from rasterio.warp import transform_bounds,reproject,Resampling
from rasterio.transform import from_origin
from scipy.interpolate import LinearNDInterpolator
from scipy.special import erfinv
from PIL import Image
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_MAX_RETRY='6')
R0='/root/w/';OUT=os.environ.get('OUT','tiles6');KEEP=os.environ.get('KEEP');m=sys.argv[1];jobs=[tuple(map(int,q.split(','))) for q in sys.argv[2:]];T=768;M=60
C16='USGS_LPC_CO_Central_Western_2016_LAS_2018';DR='CO_DRCOG_3_2020'
# scans in order of how many ground points they have; a later one only fills holes. 'laz' = files fetched from USGS's own server
SV=dict(copper=[C16],winterpark=[DR],abasin=[DR,C16],altabird=['USGS_LPC_UT_Central_QL1_B1_2018_LAS_2019','NV_USFSR4_2_D23'],highlands=['laz','CO_SanLuisJuanMiguel_2_2020'],snowmass=['laz','CO_SanLuisJuanMiguel_2_2020'],steamboat=['laz','CO_NWCO_2_2020'],jackson=['WY_NConverse_5_2020','WY_GrandTetonNP_1_D22'])[m]
B=json.load(open(R0+'sm/make/box.json'))[m];a0,b0,c0,d0,crs=B;z=np.load(R0+f'all/{m}-z.npy',mmap_mode='r');can=np.load(R0+f'all/{m}-can.npy',mmap_mode='r');H,W=z.shape;P5=cf.ThreadPoolExecutor(12)
def cut(q,x0,y0,x1,y1,k=1):return np.asarray(q[np.ix_(np.clip(np.arange(y0//k,y1//k),0,q.shape[0]-1),np.clip(np.arange(x0//k,x1//k),0,q.shape[1]-1))])

# middle snow depth on February 1 (m), from the nearest SNOTEL stations' records since 2000, one number a mountain
DEEP=dict(copper=1.0,winterpark=1.1,abasin=1.1,steamboat=1.7,snowmass=1.1,highlands=1.1,altabird=1.9,jackson=1.8)[m]
# village boxes (map meters: left, top, right, bottom) where steep ground is a building left in the scan or a road wall, seen in the photo: no short cliffs there
BUILT=dict(copper=[(1200,500,4660,1800)],winterpark=[(3500,0,4550,780)]).get(m,[])
def built(X0,Y0,X1,Y1):
    no=np.zeros(((Y1-Y0)*2,(X1-X0)*2),bool)
    for l,t,r,b in BUILT:no[max(0,(t-Y0)*2):max(0,(b-Y0)*2),max(0,(l-X0)*2):max(0,(r-X0)*2)]=True
    return no
def cliff(g,no=None):
    # short cliffs: over 48 degrees across 2 m and dropping 3 m or more. The rule below reads steepness over 6 m and more, so it can't see them and laid snow on them, which hid most cliffs under 10 m. By eye: NASA's file can't judge cliffs
    # The 3 m is measured straight down the fall line, so a low trail or road cut that climbs a slope doesn't count. It must also drop 1.5 m more than the wide slope (15 m) would over the same distance, or be a face over 50 degrees across 6 m: open steep slopes and trails cut into them hold snow in winter photos
    q=nd.gaussian_filter(g,1.6);gy,gx=np.gradient(q,.5);t=np.hypot(gx,gy)+1e-6;c=t>math.tan(math.radians(48));c=c if no is None else c&~no;o=np.zeros(g.shape,'f4');yy,xx=np.nonzero(c)
    if not len(yy):return o,o
    z0=q[yy,xx];d=e=0;H,W=g.shape;sl=lambda u:(lambda p:np.hypot(p[0],p[1]))(np.gradient(nd.gaussian_filter(g,u),.5));w=sl(30)[yy,xx]
    for sg in(1,-1):
        y,x=yy.astype('f4'),xx.astype('f4');on=np.ones(len(yy),bool);z=z0.copy();r=0
        for _ in range(16):
            a=np.clip(np.rint(y).astype(int),0,H-1);b=np.clip(np.rint(x).astype(int),0,W-1);on&=c[a,b];r=r+on*.5;z=np.where(on,q[a,b],z);y+=sg*gy[a,b]/t[a,b];x+=sg*gx[a,b]/t[a,b]
        d=d+np.abs(z-z0);e=e+np.abs(z-z0)-w*r
    k=np.zeros(g.shape,bool);k[yy,xx]=(d>=3)&((e>=1.5)|(sl(6)[yy,xx]>math.tan(math.radians(50))));c&=nd.binary_dilation(k,iterations=2);return np.clip(nd.gaussian_filter(c.astype('f4'),1.2)*1.3,0,1),np.clip(nd.gaussian_filter(nd.binary_dilation(c,iterations=4).astype('f4'),2.5),0,1)
def snow(g,D,no=None):
    # how thick the snow lies on ground g (0.5 m cells). It evens out hollows and humps narrower than about 15 m, easing toward 1.3 times its depth, and rounds corners over about 2.5 m; how much of that is done grows with the depth D (m):
    # hollows 0.5 x D, humps 0.5 x (D - 0.55), measured on NASA's 3 m snow depth of April 2019 at Highlands and Copper and checked on A-Basin (nasa-check/RULE.md). Gullies under about 6 m wide are too small for that file, so bumps and ruts narrower than about 3 m (n, a 1 m smoothing) are simply evened out in full. Aybars saw a softer one (2 m) and picked this.
    # It thins from 41 degrees and is nearly gone at 55; inside a hollow it goes by the slope of the wider ground (15 m), so a narrow gully's own steep sides don't keep it empty. That part is set by eye: the file can't judge cliffs
    e=nd.gaussian_filter(g,6);gy,gx=np.gradient(e,.5);s=np.degrees(np.arctan(np.hypot(gx,gy)));f=np.clip((55-s)/14,.06,1)
    r=nd.gaussian_filter(g,10)-g;gy,gx=np.gradient(nd.gaussian_filter(g,30),.5);sb=np.degrees(np.arctan(np.hypot(gx,gy)));k=np.clip((r-.15)/.5,0,1);k=nd.gaussian_filter(k*k*(3-2*k),1.5);f=f+(np.maximum(f,np.clip((55-sb)/14,.06,1))-f)*k
    S=np.where(r>0,1.3*D,.8*D);a=S*np.tanh(r/S);h=g+a;a=a+nd.gaussian_filter(h,5)-h
    n=S*np.tanh((nd.gaussian_filter(g,2)-g)/S);hu=np.clip(.5*(D-.55),0,1);a=n+(a-n)*(hu+(np.clip(.5*D,.2,1.2)-hu)*np.clip(nd.uniform_filter(r,6)/.1+.5,0,1));on,by=cliff(g,no);return nd.gaussian_filter((f*(1-on)+np.minimum(f,.08)*on)*(D+a*(1-by)),.6)
# depth by height above the sea (m: m), where stations at several heights show the base far shallower than the top. Same source: SNOTEL February 1 middles; Highlands and Snowmass' shape also from NASA's April 7 2019 flight
BYH=dict(copper=([2850,3200,3450],[.8,.97,1.1]),winterpark=([2730,3180,3420],[.75,.95,1.13]),steamboat=([2100,2510,2860,3235],[.75,1.15,1.35,2.0]),snowmass=([2450,2800,3050,3400],[.55,.9,1.0,1.2]),highlands=([2450,2800,3050,3400],[.55,.9,1.0,1.2])).get(m)
def deep(g):return DEEP if not BYH else nd.gaussian_filter(np.interp(g,*BYH).astype('f4'),4)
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
SF=R0+f's2/{m}-snow.npy';SF=np.load(SF) if os.path.exists(SF) else None
def thin(X0,Y0,X1,Y1):
    # share of the ground that shows through in an ordinary midwinter, from cover2.py (10 m); 0.9 there means fully covered. Trees, water and roads count as covered
    if SF is None:return None
    b=np.where(SF>=0,np.clip((1-SF/.9-.05)*1.3,0,.7),0);b=nd.gaussian_filter(b,.6);yy,xx=np.mgrid[Y0*2:Y1*2,X0*2:X1*2].astype('f4');return nd.map_coordinates(b,[(yy+.5)/20-.5,(xx+.5)/20-.5],order=1,mode='nearest').astype('f4')
def one(i,j):
    t0=time.time();x0,y0=i*T,j*T;x1,y1=min(W//2*2,x0+T),min(H//2*2,y0+T);X0,Y0,X1,Y1=x0-M,y0-M,x1+M,y1+M;N=R0+f'{OUT}/{m}-t{i}_{j}-';kp=KEEP and f'{KEEP}/{m}-t{i}_{j}-photo.webp';kp=kp if kp and os.path.exists(kp) else None;ph=None if kp else cf.ThreadPoolExecutor(1).submit(photo,x0,y0,x1,y1)
    g0=np.load(R0+f'gd/{m}-{i}_{j}.npy');info=json.load(open(R0+f'gd/{m}-{i}_{j}.json'));dn=np.load(R0+f'gd/{m}-{i}_{j}-dn.npy')/255;g0,bu=debush(g0,X0,Y0,X1,Y1) if m in('highlands','snowmass','altabird') and not any(q[0]=='bushes' for q in info) else (g0,0);info.append(('bushes',round(bu,4)));BR=thin(X0,Y0,X1,Y1);SN=snow(g0,deep(g0),built(X0,Y0,X1,Y1));SN=SN if BR is None else SN*(1-np.clip(1.6*BR,0,.75));f=g0+SN;t1=time.time();c=(slice(M*2,-M*2),)*2
    # heights at the corners of a 2 m grid, both edges included, so neighbours share theirs
    k=nd.uniform_filter(f,4,origin=0);h=k[M*2:M*2+(y1-y0)*2+1:4,M*2:M*2+(x1-x0)*2+1:4];lo=math.floor(h.min());v=np.round((h-lo)/.02).astype('u2');Image.fromarray(np.dstack([v>>8,v&255,v*0]).astype('u1')).save(N+'h.png')
    up=lambda q,k,o=1:nd.zoom(q.astype('f4'),k*2,order=o,grid_mode=True,mode='nearest')
    C=np.repeat(np.repeat(cut(can,X0,Y0,X1,Y1).astype('f4'),2,0),2,1);C1=cut(can,X0,Y0,X1,Y1).astype('f4');f1=f.reshape(f.shape[0]//2,2,f.shape[1]//2,2).mean((1,3));fy,fx=np.gradient(f,.5);n=np.sqrt(fx*fx+fy*fy+1)
    o=np.clip(up(cut(AO,X0,Y0,X1,Y1,2),2)-np.clip((nd.gaussian_filter(f,2)-f)*.16,-.08,.2),.45,1.1)
    gg=nd.gaussian_filter(g0,1.4);yy,xx=np.gradient(gg,.5);sl=np.degrees(np.arctan(np.hypot(xx,yy)));q=np.clip((sl-47)/9,0,1);u=np.clip((SN-.5)/.45,0,1);q=q*(1-u*u*(3-2*u));wd=nd.gaussian_filter((C>2.5).astype('f4'),5);q=q*q*(3-2*q)
    if BR is not None and (BR>.02).any():
        # wind strips the humps first: on wind-thinned ground the highest and steepest bits of each 10 m patch show, as many as the satellite saw
        e=nd.gaussian_filter(g0,1.2)-nd.gaussian_filter(g0,7);e=e/np.sqrt(nd.gaussian_filter(e*e,20)+1e-4);q=np.maximum(q,np.clip((e-1.41421*erfinv(np.clip(1-2*BR,-.99,.999)))*2.2+.35,0,1)*np.clip(BR*20-.2,0,1)*.8*np.clip((sl-6)/8,.25,1))
    rk=(q*(1-np.clip(wd*2,0,1)))[c];r=None
    if (rk>.5).mean()>.0004:r=1;Image.fromarray((rk*255).astype('u1')).save(N+'rock.webp',quality=70,method=4)
    def relief(az,al,g=.95):
        q=(-fx*math.sin(az)*math.cos(al)+math.sin(al)+fy*math.cos(az)*math.cos(al))/n;return np.clip(1+g*(q-up(nd.gaussian_filter(q[::4,::4],7.5),2)),.55,1.4)
    def out(col,nm):col=1-np.exp(-1.55*col[c]);Image.fromarray((np.clip(col/.93,0,1)*255).astype('u1')).save(N+f'lit-{nm}.webp',quality=74,method=4)
    out(np.array([.93,.96,1.],'f4')*(np.clip(.93+.4*(o-1),.5,1.03)*relief(math.radians(315),.9,.5))[...,None]*.98,'cloud')
    # trees throw shade up to 110 m, so look past the square's own margin, on the 1 m ground there
    G=60;C2=cut(can,X0-G,Y0-G,X1+G,Y1+G).astype('f4');f2=cut(z,X0-G,Y0-G,X1+G,Y1+G).astype('f4')+DEEP;f2+=np.median(f1-f2[G:-G,G:-G]);f2[G:-G,G:-G]=f1
    for hr in range(8,16):
        az,al=sun(hr+.5);V=(math.sin(az)*math.cos(al),math.sin(al),-math.cos(az)*math.cos(al));lam=np.clip((-fx*V[0]+V[1]-fy*V[2])/n,0,1);far=up(cut(FA[hr],X0,Y0,X1,Y1,2),2)/255
        near=nd.gaussian_filter(sh(f,f,.5,1,48,az,al,.8),.6);tr=up(nd.gaussian_filter(sh(f2+C2,f2,1,1.5,min(110,32/math.tan(al)),az,al,1.5),.6)[G:-G,G:-G],1) if (C2>1).any() else 1
        warm=np.array([1.02,.93,.80],'f4')*(np.array([1,.93,.82],'f4') if al<.2 else 1);out(sky*(o*relief(az,.75))[...,None]+warm*(lam*far*np.minimum(near,1)*tr)[...,None],hr)
    open(N+'photo.webp','wb').write(open(kp,'rb').read()) if kp else Image.fromarray(ph.result()).save(N+'photo.webp',quality=72,method=4)
    S=sum(os.path.getsize(q) for q in glob.glob(N+'*'));json.dump(dict(i=i,j=j,w=x1-x0,h=y1-y0,lo=lo,r=r,dn=round(float(dn.mean()),2),sn=DEEP,info=info,kb=S//1000),open(N+'x.json','w'));print(m,i,j,'ground %d s all %d s %d kB'%(t1-t0,time.time()-t0,S//1000),info,flush=True)
for i,j in jobs:
    if os.environ.get('AGAIN') or not os.path.exists(R0+f'{OUT}/{m}-t{i}_{j}-x.json'):one(i,j)
