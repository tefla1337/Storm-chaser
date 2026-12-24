# RULE-10.md part 2, step 1: terrain, trees, wind weights for the three boxes. Opens no depth file. Usage: prep2.py get|maps <box>
import sys,os,json,io,csv,math,datetime as dt,urllib.request,urllib.parse,numpy as np,tifffile,scipy.ndimage as nd
sys.path[:0]=['/tmp/w/wn'];os.chdir('/tmp/w/p2')
BOX=dict(maroon=(-106.96,39.03,-106.80,39.17,737),east=(-107.05,38.87,-106.90,39.03,380),taylor=(-106.75,38.92,-106.60,39.05,1141))
FL=dict(maroon=['2019-04-07'],east=['2018-03-31','2019-04-07'],taylor=['2018-03-30','2019-04-08'])
CODE=dict(maroon='CM',east='GE',taylor='GT');g=10.
def utm(lon,lat):
    a=6378137;f=1/298.257223563;k=.9996;e2=f*(2-f);ep=e2/(1-e2);p=math.radians(lat);l=math.radians(lon+105);n=a/math.sqrt(1-e2*math.sin(p)**2);T=math.tan(p)**2;C=ep*math.cos(p)**2;A=l*math.cos(p)
    M=a*((1-e2/4-3*e2**2/64)*p-(3*e2/8+3*e2**2/32)*math.sin(2*p)+15*e2**2/256*math.sin(4*p));return 500000+k*n*(A+(1-T+C)*A**3/6),k*(M+n*math.tan(p)*(A*A/2+(5-T+9*C)*A**4/24))
def url(u,n=5):
    for i in range(n):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'terrain-script/1.0'}),timeout=110).read()
            if len(b)>300:return b
        except Exception as e:print(u[:70],e)
    raise SystemExit('failed')
def edge(n):   # box plus 900 m margin, on a 50 m grid
    w,s,e,nn,_=BOX[n];P=[utm(x,y) for x in(w,e) for y in(s,nn)];x0=min(p[0] for p in P)//50*50-900;x1=max(p[0] for p in P)//50*50+950;y0=min(p[1] for p in P)//50*50-900;y1=max(p[1] for p in P)//50*50+950
    return x0,y0,x1,y1
def get(n):
    x0,y0,x1,y1=edge(n);nx,ny=int((x1-x0)/10),int((y1-y0)/10);z=np.zeros((ny,nx),'f4');t=np.zeros((ny,nx),'u1');h=ny//2
    for a,b in((0,h),(h,ny)):
        q=dict(bbox=f'{x0},{y1-b*10},{x1},{y1-a*10}',bboxSR=26913,imageSR=26913,size=f'{nx},{b-a}',format='tiff',f='image')
        z[a:b]=tifffile.imread(io.BytesIO(url('https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage?'+urllib.parse.urlencode({**q,'pixelType':'F32','interpolation':'RSP_BilinearInterpolation'}))))
        c=tifffile.imread(io.BytesIO(url('https://imagery.geoplatform.gov/iipp/rest/services/Vegetation/USFS_EDW_NLCD_TCC_CONUS/ImageServer/exportImage?'+urllib.parse.urlencode({**q,'interpolation':'RSP_NearestNeighbor'}))));t[a:b]=np.where(c>100,0,c)
    for d in FL[n]:
        y=int(d[:4]);b=url(f'https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets={BOX[n][4]}:CO:SNTL&elements=WTEQ&duration=HOURLY&beginDate={y-1}-11-01&endDate={d}');open(f'swe-{n}-{y}.json','wb').write(b)
    np.savez_compressed(f'base-{n}.npz',z=z,t=t,x0=x0,y1=y1);print(n,z.shape,'m',z.min(),z.max(),'canopy',t.mean())
def weights(n,d):
    P=lambda s:dt.datetime.strptime(s[:13],'%Y-%m-%d %H');y=int(d[:4]);V={P(v['date']):v['value'] for v in json.load(open(f'swe-{n}-{y}.json'))[0]['data'][0]['values'] if v.get('value') is not None};wet=set();end=P(d+' 00');o=[]
    day={}
    for t,v in V.items():day.setdefault(t.date(),[]).append(v)
    for a,v in day.items():   # the snow pillow flickers by 0.1 in or more hour to hour, so use each day's middle value
        p=day.get(a-dt.timedelta(1))
        if p and np.median(v)-np.median(p)>=.0999:wet|={dt.datetime(a.year,a.month,a.day)+dt.timedelta(hours=h) for h in range(-12,36)}
    for s in (['MYP'] if y==2018 else ['CCU','MYP']):
        w=np.zeros(36);k=0
        for r in csv.DictReader(open(f'/tmp/web/w-{s}-{y}.csv')):
            # station times are UTC, SNOTEL hours are standard mountain time
            if r['drct'] and r['sknt']:
                t=P(r['valid'])-dt.timedelta(hours=7)
                if t in wet and t<end:u=float(r['sknt'])*.5144;w[int(round(float(r['drct'])/10))%36]+=u*u*max(0,u-5);k+=1
        o.append(w/w.sum());print(n,d,s,'wind readings used',k,'snowy hours',len(wet&set(V)),'of',len(V))
    return np.mean(o,0)
def terrain(z):   # m.py's rule on any grid
    ny,nx=z.shape;C={}
    def shift(dr,dc):return z[np.clip(np.arange(ny)+dr,0,ny-1)][:,np.clip(np.arange(nx)+dc,0,nx-1)]
    def lee(d):
        a=np.radians(d);best=np.full(z.shape,-1e9,np.float32);zn=z.copy();zf=z.copy()
        for s in list(range(10,301,10))+list(range(320,801,40)):
            u=shift(int(round(-np.cos(a)*s/g)),int(round(np.sin(a)*s/g)))
            if s<=300:best=np.maximum(best,(u-z)/s);zn=np.maximum(zn,u)
            else:zf=np.maximum(zf,u)
        return np.degrees(np.arctan(best)),zf<=zn+15
    L={}
    def at(d):
        d=int(round(d/10)*10)%360
        if d not in C:
            q=[]
            for o in(-15,-5,5,15):
                e=(d+o)%360
                if e not in L:L[e]=lee(e)
                q.append(L[e])
            sx=np.mean([a for a,_ in q],0);cr=np.mean([b for _,b in q],0);C[d]=np.where(sx>=8,np.clip(sx/30,0,1)*cr,np.where(sx<0,-np.clip(-sx/10+.2,0,1),0)).astype('f4')
        return C[d]
    return at,shift
def sunmap(z,slope,asp,shift,last,lat=39.05):   # ext.py's potential sun
    hz={}
    def horizon(d):
        if d not in hz:
            a=math.radians(d);b=np.full(z.shape,-1.,np.float32)
            for s in(30,60,100,160,240,350,500,700,1000,1400,2000):b=np.maximum(b,(shift(int(round(-math.cos(a)*s/g)),int(round(math.sin(a)*s/g)))-z)/s)
            hz[d]=np.degrees(np.arctan(b))
        return hz[d]
    S=np.radians(slope);A=np.radians(asp);sun=np.zeros_like(z);la=math.radians(lat);d0=dt.date(last.year-1,11,1)
    for day in range(0,(last-d0).days+1,14):
        n=(d0+dt.timedelta(day)).timetuple().tm_yday;de=math.radians(23.45*math.sin(2*math.pi*(284+n)/365))
        for h in np.arange(-6.5,7,1.):
            H=math.radians(15*h);se=math.sin(la)*math.sin(de)+math.cos(la)*math.cos(de)*math.cos(H)
            if se<.05:continue
            el=math.asin(se);az=math.atan2(-math.cos(de)*math.sin(H),math.sin(de)*math.cos(la)-math.cos(de)*math.sin(la)*math.cos(H));ci=np.clip(se*np.cos(S)+math.cos(el)*np.sin(S)*np.cos(az-A),0,1);sun+=ci*.75**(1/se)*(math.degrees(el)>horizon(int(round(math.degrees(az)/10)*10)%360))
    return sun
def maps(n):
    import snow
    b=np.load(f'base-{n}.npz');z=b['z'];ny,nx=z.shape;gy,gx=np.gradient(z,g,g);slope=np.degrees(np.arctan(np.hypot(gx,gy)));asp=np.degrees(np.arctan2(-gx,gy))%360
    ok=(z*3.281>11500)&(slope>=10)&(slope<=45)&(b['t']<10)&(nd.distance_transform_edt(b['t']<30)*g>100);ok[:60]=ok[-60:]=0;ok[:,:60]=ok[:,-60:]=0;at,shift=terrain(z);S={};H=(nd.gaussian_filter(z,100/g)-z).astype('f4');x0,y1=float(b['x0']),float(b['y1'])
    X=x0+(np.arange(nx)+.5)*g;Y=y1-(np.arange(ny)+.5)*g
    def sim(k):   # score4.one on this grid
        if k not in S:
            v,u,w,H=snow.field('/tmp/w/wn/o/'+n,str(k*22.5));c=H['cellsize'];jj,ii=np.meshgrid((H['yllcorner']+v.shape[0]*c-Y)/c-.5,(X-H['xllcorner'])/c-.5,indexing='ij');up=lambda q:nd.map_coordinates(q,[jj,ii],order=1,mode='nearest')
            s=v*10/up(v)[z>=np.quantile(z,.95)].mean();D=up(snow.drift(s,u,w,c)[0]);S[k]=np.tanh(D/np.quantile(abs(D[ok]),.9)).astype('f4')
        return S[k]
    for d in FL[n]:
        w=weights(n,d);W=np.zeros(16);o={}
        for i,x in enumerate(w):t=i*10/22.5;a=int(t);f=t-a;W[a%16]+=x*(1-f);W[(a+1)%16]+=x*f
        print('  weights',{k*22.5:round(float(v),2) for k,v in enumerate(W) if v>.05})
        T={r:sum(w[i]*at((i*10+r)%360) for i in range(36) if w[i]>0) for r in range(0,360,45)};A={r:sum(W[k]*sim((k+r//45*2)%16) for k in range(16) if W[k]>0) for r in T};st,sa=T[0][ok].std(),A[0][ok].std()
        for r in T:o[f'T{r}']=T[r].astype('f4');o[f'S{r}']=A[r].astype('f4');o[f'M{r}']=(A[r]/sa/2+T[r]/st/2).astype('f4');o[f'H{r}']=H;o[f'N{r}']=(H/H[ok].std()/2+T[r]/st/2).astype('f4')
        np.savez_compressed(f'score-{n}-{d}.npz',ok=ok,elev=z,slope=slope.astype('f4'),sun=sunmap(z,slope,asp,shift,dt.date.fromisoformat(d)).astype('f4'),x0=x0,y1=y1,w=w,**{k:np.round(v*200).clip(-32000,32000).astype('i2') for k,v in o.items() if k[0]!='H' or k=='H0'});print(n,d,'open 50 m cells ~',int(ok.sum()/25),flush=True)
if __name__=='__main__':{'get':get,'maps':maps}[sys.argv[1]](sys.argv[2])
