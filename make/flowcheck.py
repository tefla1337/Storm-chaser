# The moving wind against stations lower on the mountain, given the wind measured on top (RULE-9.md, last section). python3 flowcheck.py <summit-wind checkout> [folder of slower-solver runs, e.g. /tmp/w/of/o/%s-100000]
import sys,csv,math,datetime as dt,pathlib,statistics as st,re,numpy as np;sys.path.insert(0,'/tmp/w/wn')
from scipy.ndimage import map_coordinates
from rasterio.warp import transform
from snow import field
src=open('/home/user/storm-chaser/pipeline/summit_wind.py').read();LL={k:(float(a),float(b)) for k,a,b in re.findall(r'"(\w+)": \("[^"]*", "[^"]*", \d+, ([\d.]+), (-[\d.]+)',src)}
G=dict(jackson=('JHS',['JHR','JHBRG','JHTTP'],26912),altabird=('AMB',['ALT','CLN','HDP'],26912))
NEW='--new' in sys.argv;SH='--shelter' in sys.argv;sys.argv=[a for a in sys.argv if a[:2]!='--']
if NEW:G=dict(snowmass=('CAALP',['CABRN','CAELK'],26913),highlands=('CAHPK',['CALOG'],26913))
if SH:import rasterio;from shelter import shelter
ob={}
for f in sorted(pathlib.Path(sys.argv[1],'wind').glob('20*.csv')):
    for r in csv.DictReader(f.open()):
        if r['mph'] and r['dir'] and r['flags'][0]!='X' and float(r['mph'])>0:
            t=dt.datetime.fromisoformat(r['time_utc'].replace('Z','+00:00'));h=(t+dt.timedelta(minutes=30)).replace(minute=0,second=0);ob.setdefault((r['station'],h),[]).append((float(r['mph']),math.radians(float(r['dir']))))
W={k:(st.mean(a for a,_ in v),math.degrees(math.atan2(sum(a*math.sin(b) for a,b in v),sum(a*math.cos(b) for a,b in v)))%360) for k,v in ob.items()}
off=lambda a,b:abs((a-b+180)%360-180);rows={}
for m,(top,low,ep) in G.items():
    alt=len(sys.argv)>2;D=range(0,360,45) if alt else(0,90);F={a:field((sys.argv[2]%m) if alt else f'/tmp/w/wn/o/p-{m}',str(float(a))) for a in D};H=F[0][3];c=H['cellsize'];N=F[0][0].shape[0];A=np.arange(360);T={}
    for s in[top,*low]:
        (x,),(y,)=transform('EPSG:4326',f'EPSG:{ep}',[LL[s][1]],[LL[s][0]]);at=lambda q:map_coordinates(q,[[(H['yllcorner']+N*c-y)/c-.5],[(x-H['xllcorner'])/c-.5]],order=1)[0]
        U,V=[{a:at(F[a][k]) for a in D} for k in(1,2)]
        if alt:i=A//45*45;f=A%45/45;u,v=[np.array([q[j]*(1-g)+q[(j+45)%360]*g for j,g in zip(i,f)]) for q in(U,V)]
        else:u,v=[q[0]*np.cos(np.radians(A))+q[90]*np.sin(np.radians(A)) for q in(U,V)]
        k=1
        if SH:
            R=rasterio.open(f'/tmp/w/wn/o/p-{m}/dem.tif');Z=R.read(1).astype(float);y0=int((R.transform.f-y)/R.res[1]);x0=int((x-R.transform.c)/R.res[0]);w=30;W0=Z[max(0,y0-w):y0+w,max(0,x0-w):x0+w];p=[[(R.transform.f-y)/R.res[1]-.5-max(0,y0-w)],[(x-R.transform.c)/R.res[0]-.5-max(0,x0-w)]];k=np.interp(A,range(0,361,15),[map_coordinates(shelter(W0,R.res[0],a),p,order=1)[0] for a in range(0,361,15)])
        T[s]=(np.hypot(u,v)*k,np.degrees(np.arctan2(-u,-v))%360)
    for s in low:
        for (q,h),(mph,d) in W.items():
            if q!=top or mph<10 or (s,h) not in W or W[s,h][0]<5:continue
            i=int(np.argmin([off(z,d) for z in T[top][1]]));rows.setdefault(s,[]).append((mph,d,*W[s,h],T[s][1][i],T[s][0][i]/T[top][0][i]))
one=st.median(r[2]/r[0] for v in rows.values() for r in v);S=[]
for s,v in rows.items():
    z=lambda f:st.mean(f(r) for r in v);a=(z(lambda r:off(r[1],r[3])),z(lambda r:off(r[4],r[3])),z(lambda r:abs(r[0]*one-r[2])),z(lambda r:abs(r[0]*r[5]-r[2])));S.append(a)
    lean=math.degrees(math.atan2(z(lambda r:math.sin(math.radians(r[3]-r[1]))),z(lambda r:math.cos(math.radians(r[3]-r[1])))));w=math.degrees(math.atan2(z(lambda r:math.sin(math.radians(r[4]-r[1]))),z(lambda r:math.cos(math.radians(r[4]-r[1])))))
    print(f'{s:6}{len(v):4} h  side missed: straight {a[0]:4.0f}, bent {a[1]:4.0f} (turned from top: measured {lean:+.0f}, ours {w:+.0f})   strength missed: one share {a[2]:4.1f}, ours {a[3]:4.1f} mph (share measured {z(lambda r:r[2]/r[0]):.2f}, ours {z(lambda r:r[5]):.2f})')
for n,i in(('side',0),('strength',2)):
    x,y=st.mean(q[i] for q in S),st.mean(q[i+1] for q in S);k=sum(q[i+1]<q[i] for q in S);print(f'{n}: {y:.1f} against {x:.1f} ({y/x-1:+.0%}), better at {k} of {len(S)} ->','PASSES' if y<=.9*x and k>=(2*len(S)+2)//3 else 'fails')
