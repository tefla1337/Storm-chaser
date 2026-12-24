# Clear-sky direct sun with terrain shade and tree shade (RULE-12.md). treesun.py <map> -> ts/<map>.npz, ts/<map>.json
import sys,json,math,numpy as np,datetime as dt,collections
from zoneinfo import ZoneInfo
from PIL import Image,ImageDraw
from pyproj import Transformer
n=sys.argv[1];A='/root/w/all/'+n;PASS=[0,.6,.8,1.]
DAYS=[(2026,12,21),(2027,2,1),(2027,3,15),(2027,4,15)];TZ=ZoneInfo('America/Denver')
src=open('/root/w/sm/make/sun.py').read();i=src.index('def pos(');exec(src[i:src.index('for n in sys.argv')])
x0,y0,x1,y1,ep=json.load(open('/root/w/sm/make/box.json'))[n];lo,la=Transformer.from_crs(ep,4326,always_xy=True).transform((x0+x1)/2,(y0+y1)/2)
W,H=int(x1-x0)//10,int(y1-y0)//10;wd=np.load(A+'-wide.npy');gy,gx=np.gradient(wd,10.);w=(slice(600,600+H),slice(600,600+W));c=wd[w];S=np.arctan(np.hypot(gx,gy))[w];AS=np.arctan2(-gx,gy)[w];km=float(np.median(c))/1000
def ridge(d):
    a=math.radians(d);q=np.full(c.shape,-1.,'f4')
    for s in(20,40,70,110,160,230,320,440,600,800,1050,1350,1700,2100,2600,3200):
        j=600-round(math.cos(a)*s/10);k=600+round(math.sin(a)*s/10);np.maximum(q,(wd[j:j+H,k:k+W]-c)/s,out=q)
    return q
P=lambda a,f:f(a[:H*10,:W*10].reshape(H*5,2,W*5,2),(1,3)) if f is not None else a
z=P(np.load(A+'-z.npy'),np.mean).astype('f4');can=P(np.load(A+'-can.npy'),np.max);op=can<2.5;top=np.where(can>=3,z+can,-9e3).astype('f4')
D=[*range(2,100,2),*range(100,300,4),*range(300,501,8)]
def crowns(d):
    a=math.radians(d);q=np.full(z.shape,-1.,'f4');h,v=z.shape;seen=set()
    for s in D:
        j,k=-round(math.cos(a)*s/2),round(math.sin(a)*s/2)
        if (j,k) in seen:continue
        seen.add((j,k));m=(slice(max(0,-j),min(h,h-j)),slice(max(0,-k),min(v,v-k)));o=(slice(m[0].start+j,m[0].stop+j),slice(m[1].start+k,m[1].stop+k))
        np.maximum(q[m],(top[o]-z[m])/(2*math.hypot(j,k)),out=q[m])
    return q
no=op.reshape(H,5,W,5).sum((1,3));B=collections.defaultdict(list)
for D_i,Dy in enumerate(DAYS):
    for i in range(18,60):
        t=dt.datetime(*Dy,i//3,(i%3)*20,tzinfo=TZ);el,az=pos(t,la,lo)
        if el>=math.radians(1):B[int(round(math.degrees(az)/5)*5)%360].append((D_i,i,el,az))
V={}
for d,L in B.items():
    r,q=ridge(d),crowns(d)
    for D_i,i,el,az in L:
        am=1/(math.sin(el)+.50572*(math.degrees(el)+6.07995)**-1.6364);I=1.353*((1-.14*km)*.7**(am**.678)+.14*km)*1000
        v=I*np.clip(math.sin(el)*np.cos(S)+math.cos(el)*np.sin(S)*np.cos(az-AS),0,1)*(math.tan(el)>r)
        sh=(op&(q>math.tan(el))).reshape(H,5,W,5).sum((1,3))/np.maximum(no,1);V[D_i,i]=(v.astype('f4'),np.where(no>0,sh,0).astype('f4'),az<math.pi)
M=json.load(open('/root/w/sm/maps/data.json'))[n]
def mask(paths):
    im=Image.new('1',(W,H));dr=ImageDraw.Draw(im)
    for p in paths:
        for u in p.split('M')[1:]:
            Q=[tuple(float(e)/10 for e in t.replace('Z','').split(' ')) for t in u.split('L')]
            if len(Q)>3 and Q[0]==Q[-1]:dr.polygon(Q,fill=1)
            dr.line(Q,fill=1,width=4)
    return np.array(im)
rp={r[0]:r[1] for r in M['runs']};MK={'R'+r[0]:mask([r[1]]) for r in M['runs'] if len(r)>4 and r[4]}|{'A'+a['n']:mask([rp[x] for x in a['r'] if x in rp]) for a in M['areas']}
out={};F={}
for p in PASS:
    o={k:[] for k in MK};fr=[]
    for D_i in range(4):
        tot=np.zeros((H,W),'f4');am=tot.copy();hr={};ser={k:[] for k in MK}
        for i in range(18,60):
            v,sh,mo=V.get((D_i,i),(np.zeros((H,W),'f4'),0,False));v=v*(1-p*sh);tot+=v/3000
            if mo:am+=v/3000
            if i%3==0 and 8<=i//3<=16:hr[i//3]=v
            for k,m in MK.items():ser[k].append((i/3,float(v[m].mean()) if m.any() else 0))
        if p in(0,.8):fr.append(np.digitize(tot,[1,2.5,4,5.5]).astype('u1'));fr+=[np.digitize(hr[h],[40,250,500,750]).astype('u1') for h in range(8,17)]
        for k,m in MK.items():
            s=ser[k];on=[h for h,v in s if v>=150];pk=max(s,key=lambda q:q[1]);mm=m if m.any() else np.ones_like(m);o[k].append([round(float(tot[mm].mean()),1),round(on[0]*2)/2 if on else 0,round((on[-1]+1/3)*2)/2 if on else 0,round(pk[0]),round(float(am[mm].sum()/max(tot[mm].sum(),1e-6)),2)])
    out[p]=o
    if fr:F['f%d'%(p*10)]=np.vstack(fr)
import os;os.makedirs('/root/w/ts',exist_ok=True);np.savez_compressed(f'/root/w/ts/{n}.npz',**F);json.dump(out,open(f'/root/w/ts/{n}.json','w'));print(n,'ok',flush=True)
