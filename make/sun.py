# Clear-sky direct sun with terrain shade, by clock time, for four dates. 10 m grid, trees ignored.
import sys,json,math,numpy as np,tifffile,datetime as dt,pickle
from zoneinfo import ZoneInfo
from PIL import Image,ImageDraw
from get import R as BB
DAYS=[(2026,12,21),(2027,2,1),(2027,3,15),(2027,4,15)];TZ=ZoneInfo('America/Denver')
def pos(t,la,lo): # sun elevation and compass direction, NOAA short formulas
    u=t.astimezone(dt.timezone.utc);h=u.hour+u.minute/60;g=2*math.pi/365*(u.timetuple().tm_yday-1+(h-12)/24)
    eq=229.18*(.000075+.001868*math.cos(g)-.032077*math.sin(g)-.014615*math.cos(2*g)-.040849*math.sin(2*g));de=.006918-.399912*math.cos(g)+.070257*math.sin(g)-.006758*math.cos(2*g)+.000907*math.sin(2*g)-.002697*math.cos(3*g)+.00148*math.sin(3*g)
    H=math.radians((h*60+eq+4*lo)/4-180);p=math.radians(la);se=math.sin(p)*math.sin(de)+math.cos(p)*math.cos(de)*math.cos(H);el=math.asin(se)
    return el,math.atan2(-math.cos(de)*math.sin(H),math.sin(de)*math.cos(p)-math.cos(de)*math.sin(p)*math.cos(H))%(2*math.pi)
for n in sys.argv[1:]:
    X0,Y0,nx,ny,Z=json.load(open('meta.json'))[n];z=tifffile.imread(n+'-dem.tif').astype('f4');b=json.load(open('box.json'))[n];x0,x1,y0,y1=round((b[0]-X0)/10),round((b[2]-X0)/10),round((Y0-b[3])/10),round((Y0-b[1])/10)
    gy,gx=np.gradient(z,10.);S=np.arctan(np.hypot(gx,gy))[y0:y1,x0:x1];A=np.arctan2(-gx,gy)[y0:y1,x0:x1];c=z[y0:y1,x0:x1];rr=np.arange(y0,y1);cc=np.arange(x0,x1);hz={}
    def hor(d):
        if d not in hz:
            a=math.radians(d);q=np.full(c.shape,-1.,'f4')
            for s in(20,40,70,110,160,230,320,440,600,800,1050,1350,1700,2100,2600,3200):
                r=np.clip(rr-round(math.cos(a)*s/10),0,ny-1);k=np.clip(cc+round(math.sin(a)*s/10),0,nx-1);q=np.maximum(q,(z[r][:,k]-c)/s)
            hz[d]=np.arctan(q)
        return hz[d]
    la=(BB[n][1]+BB[n][3])/2;lo=(BB[n][0]+BB[n][2])/2;km=float(np.median(c))/1000
    def irr(t):
        el,az=pos(t,la,lo)
        if el<math.radians(1):return None
        am=1/(math.sin(el)+.50572*(math.degrees(el)+6.07995)**-1.6364);I=1.353*((1-.14*km)*.7**(am**.678)+.14*km)*1000
        return I*np.clip(math.sin(el)*np.cos(S)+math.cos(el)*np.sin(S)*np.cos(az-A),0,1)*(el>hor(int(round(math.degrees(az)/5)*5)%360))
    runs,_,_=pickle.load(open(n+'-osm.pkl','rb'));AR=json.load(open('areas.json'))[n];MK={}
    for k,a in AR.items():
        im=Image.new('L',(nx,ny));d=ImageDraw.Draw(im)
        for r in a['runs']:
            for q,cl,_ in runs[r]:
                if cl:d.polygon(q,fill=1)
                d.line(q,fill=1,width=4)
        MK[k]=np.array(im)[y0:y1,x0:x1]>0
    # dense trees shade the snow themselves: leave them uncolored unless a mapped run crosses them
    from scipy.ndimage import binary_dilation
    im=Image.new('L',(nx,ny));d=ImageDraw.Draw(im)
    # same runs as the wind map (draw.py): drop neighbors such as Buttermilk
    import re;ns={};exec('\n'.join(l for l in open('draw.py') if re.match('(OOB|EX)=',l)),ns);OOB,EX=ns['OOB'],ns['EX']
    J={o['run']:o['lift'] for o in json.load(open(n+'-runs.json'))};show={k:v for k,v in runs.items() if k not in OOB.get(n,'').split('|')}
    if n=='highlands':
        for k in('Thunder Bowl','Thunderbowl','Powder Bowl'):J[k]='Thunderbowl'
        show['-']=[q for q in show.get('-',[]) if not all(p[0]<300 and p[1]<230 for p in q[0])]
    show={k:v for k,v in show.items() if k=='-' or (k in J and not(n in EX and re.search(EX[n],J[k])))}
    for r in show:
        for q,cl,_ in show[r]:
            if cl:d.polygon(q,fill=1)
            d.line(q,fill=1,width=5)
    can=np.load(n+'-g.npz')['can'];rm=np.array(im)>0;from scipy.ndimage import distance_transform_edt;TREE=(((can>=45)&~rm)|(distance_transform_edt(~rm)>12))[y0:y1,x0:x1]
    F=[];out={k:[] for k in AR}
    for D in DAYS:
        tot=np.zeros(c.shape,'f4');am=tot.copy();hr={};ser={k:[] for k in AR}
        for i in range(6*3,20*3): # every 20 minutes, 6 am to 8 pm
            t=dt.datetime(*D,i//3,(i%3)*20,tzinfo=TZ);v=irr(t)
            if v is None:v=np.zeros(c.shape,'f4')
            tot+=v/3000
            if pos(t,la,lo)[1]<math.pi:am+=v/3000
            if i%3==0 and 8<=i//3<=16:hr[i//3]=v
            for k in AR:ser[k].append((i/3,float(v[MK[k]].mean())))
        F.append(np.digitize(tot,[1,2.5,4,5.5]).astype('u1'));F+=[np.digitize(hr[h],[40,250,500,750]).astype('u1') for h in range(8,17)]
        for k in AR:
            s=ser[k];on=[h for h,v in s if v>=150];pk=max(s,key=lambda q:q[1]);out[k].append([round(float(tot[MK[k]].mean()),1),round(on[0]*2)/2 if on else 0,round((on[-1]+1/3)*2)/2 if on else 0,round(pk[0]),round(float(am[MK[k]].sum()/max(tot[MK[k]].sum(),1e-6)),2)])
    F=[np.where(TREE,5,f).astype('u1') for f in F]
    P=Image.fromarray(np.vstack(F),'P');P.putpalette([70,88,150, 150,165,205, 255,226,120, 255,160,40, 226,62,30, 0,0,0]);P.save(f'site/{n}-sun.png',transparency=bytes([150,115,140,165,175,0]),bits=3)
    json.dump(out,open(f'{n}-sun.json','w'));import os;print('##',n,c.shape,round(os.path.getsize(f'site/{n}-sun.png')/1e6,2),'MB')
    if 0:pass
    for k,v in [] and sorted(out.items(),key=lambda q:-q[1][1][0]):print('  ',k[:42].ljust(42),v)
