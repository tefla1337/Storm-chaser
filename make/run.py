import sys,json,glob,math,numpy as np,tifffile,scipy.ndimage as nd,xml.etree.ElementTree as E,datetime as dt,csv,pickle
from PIL import Image,ImageDraw
from get import utm,R
n=sys.argv[1];X0,Y0,nx,ny,Z=json.load(open('meta.json'))[n]
z=tifffile.imread(n+'-dem.tif').astype('f4');t=tifffile.imread(n+'-tcc.tif');t=np.where(t>100,0,t).astype('f4');assert z.shape==(ny,nx)==t.shape,(z.shape,ny,nx)
g=10.
def px(lo,la):
    a,b=utm(lo,la,Z);return (a-X0)/g,(Y0-b)/g
def sh(dr,dc,q=z):
    r=np.clip(np.arange(ny)+dr,0,ny-1);c=np.clip(np.arange(nx)+dc,0,nx-1);return q[r][:,c]
def lee(d): # same rule as the Copper trial (m.py)
    a=math.radians(d);best=np.full(z.shape,-1e9,'f4');zf=z.copy()
    for s in list(range(10,301,10))+list(range(320,801,40)):
        u=sh(round(-math.cos(a)*s/g),round(math.sin(a)*s/g))
        if s<=300:best=np.maximum(best,(u-z)/s);
        else:zf=np.maximum(zf,u)
    return np.degrees(np.arctan(best)),zf<=z_near(a)+15
def z_near(a):
    m=z.copy()
    for s in range(10,301,10):m=np.maximum(m,sh(round(-math.cos(a)*s/g),round(math.sin(a)*s/g)))
    return m
def at(d):
    q=[lee(d+o) for o in(-20,-7,7,20)];sx=np.mean([a for a,_ in q],0);cr=np.mean([b for _,b in q],0)
    return np.where(sx>=8,np.clip(sx/30,0,1)*cr,np.where(sx<0,-np.clip(-sx/10+.2,0,1),0)).astype('f4')
D={k:at(d) for k,d in zip('N NE E SE S SW W NW'.split(),range(0,360,45))}
gy,gx=np.gradient(z,g,g);S=np.arctan(np.hypot(gx,gy));A=np.arctan2(-gx,gy)
la=math.radians((R[n][1]+R[n][3])/2);sun=np.zeros_like(z);flat=0;hz={}
def hor(d):
    if d not in hz:
        a=math.radians(d);b=np.full(z.shape,-1.,'f4')
        for s in(30,60,100,160,240,350,500,700,900):b=np.maximum(b,(sh(round(-math.cos(a)*s/g),round(math.sin(a)*s/g))-z)/s)
        hz[d]=np.degrees(np.arctan(b))
    return hz[d]
for i in range(0,71,14):
    N=(dt.date(2026,12,21)+dt.timedelta(i)).timetuple().tm_yday;de=math.radians(23.45*math.sin(2*math.pi*(284+N)/365))
    for h in np.arange(-5.5,6,1):
        H=math.radians(15*h);se=math.sin(la)*math.sin(de)+math.cos(la)*math.cos(de)*math.cos(H)
        if se<.05:continue
        el=math.asin(se);az=math.atan2(-math.cos(de)*math.sin(H),math.sin(de)*math.cos(la)-math.cos(de)*math.sin(la)*math.cos(H));I=.75**(1/se)
        flat+=se*I;sun+=np.clip(se*np.cos(S)+math.cos(el)*np.sin(S)*np.cos(az-A),0,1)*I*(math.degrees(el)>hor(int(round(math.degrees(az)/10)*10)%360))
sun/=flat
yy,xx=np.mgrid[-10:11,-10:11];k=(yy**2+xx**2<=100).astype('f4');can=nd.convolve(t,k/k.sum(),mode='nearest')
runs={};lifts={};peaks={}
seen=set()
for f in glob.glob(n+'-?.osm'):
    r=E.parse(f).getroot();P={q.get('id'):(float(q.get('lon')),float(q.get('lat'))) for q in r.iter('node')}
    for q in r.iter('node'):
        T={x.get('k'):x.get('v') for x in q.findall('tag')}
        if T.get('natural')=='peak' and T.get('name'):peaks[T['name']]=px(*P[q.get('id')])
    for w in r.iter('way'):
        if w.get('id') in seen:continue
        T={x.get('k'):x.get('v') for x in w.findall('tag')};q=[px(*P[x.get('ref')]) for x in w.findall('nd') if x.get('ref') in P]
        if len(q)<2:continue
        nm=T.get('name') or T.get('piste:name')
        if T.get('aerialway') in('chair_lift','gondola','cable_car','mixed_lift','t-bar','drag_lift') and nm:lifts.setdefault(nm,[]).append(q);seen.add(w.get('id'))
        elif T.get('piste:type')=='downhill':runs.setdefault(nm or '-',[]).append((q,len(q)>3 and q[0]==q[-1],T.get('piste:difficulty')));seen.add(w.get('id'))
def mask(ps):
    im=Image.new('L',(nx,ny));d=ImageDraw.Draw(im)
    for q,c,_ in ps:
        if c:d.polygon(q,fill=1)
        d.line(q,fill=1,width=4)
    return np.array(im)>0
O=[]
for nm,ps in runs.items():
    if nm=='-':continue
    m=mask(ps);c=m.sum()
    if c<20:continue
    s=S[m]>.17;a=A[m][s] if s.any() else A[m];az=math.degrees(math.atan2(np.sin(a).mean(),np.cos(a).mean()))%360
    y,x=np.nonzero(m);best=min(((min(math.hypot(x.mean()-(p[0]+(q[0]-p[0])*u),y.mean()-(p[1]+(q[1]-p[1])*u)) for L in ls for p,q in zip(L,L[1:]) for u in np.linspace(0,1,8)),l) for l,ls in lifts.items()))
    O.append(dict(run=nm,lift=best[1],x=round(float(x.mean())),y=round(float(y.mean())),n=int(c),top=int(z[m].max()*3.281),mid=int(np.median(z[m])*3.281),face='N NE E SE S SW W NW'.split()[int((az+22.5)//45)%8],steep=int(np.degrees(np.median(S[m]))),canopy=int(can[m].mean()),sun=round(float(sun[m].mean()),2),**{'w'+k:round(float(v[m].mean()),2) for k,v in D.items()}))
json.dump(O,open(n+'-runs.json','w'));np.savez_compressed(n+'-g.npz',sun=sun,can=can,**{'w'+k:v for k,v in D.items()});pickle.dump((runs,lifts,peaks),open(n+'-osm.pkl','wb'));print(n,len(O))
