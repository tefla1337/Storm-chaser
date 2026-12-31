# the Diving Board scene for the "how a map is made" story. export.py OUTDIR (after fetch1.py, tex.py, prep.py)
import sys,os,json,gzip,numpy as np
from prep import *
from scipy import ndimage as N
from scipy.spatial import cKDTree
OUT=sys.argv[1]+'/';os.makedirs(OUT,exist_ok=True);ZB=2980.;rng=np.random.default_rng(5);SX,SY=5900.8,2046.3
b,s=bare(),snow();at=lambda A,x,y:mc(A,[(y-Y0)*2,(x-X0)*2],order=1,mode='nearest')
def pack(ch):   # each channel by itself, as steps from one value to the next, low bytes then high bytes: that is what gzip can squeeze
    out=[]
    for c in ch:
        if c.dtype==np.uint8:out.append(np.diff(c,prepend=np.uint8(0)).astype('u1').tobytes());continue
        dl=np.diff(c.astype('<i4'),prepend=0).astype('<i2').view('<u2');out+=[(dl&255).astype('u1').tobytes(),(dl>>8).astype('u1').tobytes()]
    return b''.join(out)
u16=lambda a:np.clip(np.round(a),0,65535).astype('<u2');u8=lambda a:np.clip(np.round(a),0,255).astype('u1')
# the returns: 2018 in the order the plane measured them, then 2023's hits on the ropes and chairs only
A=np.load('db/UA.npy');A=A[np.argsort(A[:,7],kind='stable')];B=np.load('db/UB.npy')
u=np.array([905,391.])/np.hypot(905,391);n=np.array([-u[1],u[0]])
R_=np.array([[606,3060.5],[617,3066.6],[643,3081.7],[669,3096.5],[696,3112.8],[716,3125.4],[722,3129.6],[746,3146.6],[765,3157.9],[784,3169.4],[801,3173.9],[817,3179.5],[830,3184]])   # meters along the line, height of the highest hits there
def lift(P):   # what hangs from Supreme or holds it up: within 12 ft of the measured line, over 23 ft up, and no more than 18 ft under the rope (a spruce by the jump reaches to 30 ft under it)
    q=(P[:,:2]-[5249,1765])@u;return (np.abs((P[:,:2]-[5249,1765])@n)<3.7)&(P[:,2]-at(b,P[:,0],P[:,1])>7)&(np.abs(P[:,2]-np.interp(q,*R_.T)+2.2)<3.3)
la,lb=lift(A),lift(B);print('hits on chairs, ropes, towers',la.sum(),lb.sum())
h=A[:,2]-at(b,A[:,0],A[:,1]);r=np.hypot(A[:,0]-SX,A[:,1]-SY);k=(h>-2)&(h<45)&(la|(rng.random(len(A))<np.where(r<22,1,np.clip(.9-.42*(r-22)/90,.48,.9))));P=np.r_[A[k],B[lb]];f=np.r_[(A[k,3]==2)*1+(A[k,5]>1)*2+la[k]*4,np.full(lb.sum(),4+8)].astype('u1')
t0=A[:,7].min();T=np.ptp(A[:,7]);t=np.r_[(A[k,7]-t0)/T,np.zeros(lb.sum())];h=P[:,2]-at(b,P[:,0],P[:,1]);print('drawn',k.sum(),'of',len(A),'secs',T)
Pb=pack([u16((P[:,0]-X0)*200),u16((P[:,1]-Y0)*200),u16((P[:,2]-ZB)*200),u16(t*65535),u8(h*6),f])
# grounds, half a meter
G=lambda a,k=200:pack([u16((a-ZB)*k).ravel()])
# rock with a back side: the live map's own faces in this square
C=np.load('db/cliff.npz');Q=C['Q']+0;lo=C['lo'];I=C['I'];V=np.c_[Q[:,0]+lo[0],Q[:,1]+lo[2],Q[:,2]+lo[1]];print('faces x',V.min(0),V.max(0))
k=np.all((V[I][:,:,0]>X0+.5)&(V[I][:,:,0]<X1-.5)&(V[I][:,:,1]>Y0+.5)&(V[I][:,:,1]<Y1-.5),1);J=I[k];used,J=np.unique(J,return_inverse=True);J=J.reshape(-1,3);V=V[used];o=np.argsort((V[:,1]//2)*1e4+V[:,0]);inv=np.empty(len(o),int);inv[o]=np.arange(len(o));V=V[o];J=inv[J];J=J[np.argsort(J.min(1),kind='stable')];q,first=np.unique(J.ravel(),return_index=True);o2=q[np.argsort(first)];inv=np.empty(len(o2),int);inv[o2]=np.arange(len(o2));V=V[o2];J=inv[J];tone=(C['col'][3][used][o]>>4)[o2]
print('rock: corners',len(V),'faces',len(J));Rb=pack([u16((V[:,0]-X0)*200),u16((V[:,1]-Y0)*200),u16((V[:,2]-ZB)*200),u8(tone*17)])
ix=J.ravel();hi=np.maximum.accumulate(np.r_[0,ix[:-1]+1]);e=(hi-ix).astype('<i4');assert e.min()>=0 and e.max()<16777216,(e.min(),e.max());Rb+=b''.join(((e>>s)&255).astype('u1').tobytes() for s in(0,8,16))
# trees: the list of December 24, the one on the map now, and now's beyond the square
W=np.load('db/wide.npy');O=np.load('db/t-a4031150.npy');E=np.load('db/t-f2172add.npy');cable=(np.abs((O[:,:2]-[5249,1765])@n)<4)&(np.abs(at(b,O[:,0],O[:,1])+O[:,2]-np.interp((O[:,:2]-[5249,1765])@u,*R_.T))<3.5);print('old trees',len(O),'of them on the ropes',cable.sum(),'now',len(E))
al=np.fromfile('db/f2172add/trees.bin','<u2').reshape(-1,3)/10.;inb=(al[:,0]>X0)&(al[:,0]<X1)&(al[:,1]>Y0)&(al[:,1]<Y1);cx,cy=5846,1985;d=np.hypot(al[:,0]-cx,al[:,1]-cy);far=al[~inb&(d<1000)];d=d[~inb&(d<1000)];far=far[rng.random(len(far))<np.clip(1.3-d/800,.25,1)];print('beyond',len(far))
st=lambda t:t[np.argsort((t[:,0]//8)*1e5+t[:,1],kind='stable')];O=np.c_[O,cable*1.];O=st(O);E,far=st(E),st(far);TT=np.r_[O[:,:3],E,far];Tb=pack([u16(TT[:,0]*10),u16((TT[:,1])*10),u8(TT[:,2]*5),u8(np.r_[O[:,3],np.zeros(len(E)+len(far))])])
# the mountain round it, 10 m
wx0,wx1,wy0,wy1=4900,6660,1100,3000;w=W[wy0//5:wy1//5+1:2,wx0//5:wx1//5+1:2];print('wide',w.shape,w.min(),w.max());Wb=pack([u16(w*10).ravel()])
# where the sheet steps aside for the rock: on bare ground, where faces are; in winter, where the live map's own picture shows rock
t=cKDTree(V[J].mean(1)[:,:2]);yy,xx=np.mgrid[0:401,0:401]*.5;q=np.c_[(xx+X0).ravel(),(yy+Y0).ravel()];dd,_=t.query(q);sgy,sgx=np.gradient(b,.5);mb=((dd<.55).reshape(401,401)&(np.hypot(sgx,sgy)>.75))*255.
rk=np.array(Image.open('db/live/altabird-t7_2-rock.webp').convert('RGBA'));print('rock picture',rk.shape,[int(rk[...,c].max()) for c in range(4)]);kk=rk.shape[1]/768;ms=mc(rk[...,3 if rk[...,3].min()<250 else 0].astype('f4'),[(yy+Y0-TY)*kk,(xx+X0-TX)*kk],order=1);Mb=pack([u8(N.gaussian_filter(mb,.7)).ravel(),u8(ms).ravel()])
# Supreme's two ropes, from the hits on them: the highest hits every few meters, towers where the crossarms are
rope=[[[round(float(5249+u[0]*a+n[0]*e),2),round(float(1765+u[1]*a+n[1]*e),2),round(z+.3,2)] for a,z in R_] for e in(-2.3,2.3)]
head=dict(n=len(P),T=round(float(T),3),all=len(A),box=[X0,X1,Y0,Y1],zb=ZB,g=401,rv=len(V),rf=len(J),old=len(O),now=len(E),far=len(far),wide=[w.shape[1],w.shape[0],10,wx0,wy0],rope=rope)
head=json.dumps(head,separators=(',',':')).encode();raw=len(head).to_bytes(4,'little')+head+Pb+G(b)+G(s)+Mb+Rb+Tb+Wb;z=gzip.compress(raw,9);open(OUT+'diving.bin','wb').write(z);print(head,'raw',len(raw),'packed',len(z),[len(gzip.compress(q,9)) for q in(Pb,G(b),G(s),Rb,Tb,Wb)])
# pictures of the square: hill shade, where it falls 20 ft within 20, summer photo, the map's own winter light; and the mountain round it
g=np.arange(1000)*.2+.1;xx,yy=np.meshgrid(X0+g,Y0+g);gy,gx=np.gradient(b,.5);sh=np.clip((-.62*gx-.42*gy+.86)/np.sqrt(1+gx**2+gy**2)/1.15,0,1.2);cv=b-N.gaussian_filter(b,6);sh=np.clip(sh*.95+np.clip(cv*.12,-.16,.16),0,1.15);base=np.array([198,170,146.]);S=at(sh,xx,yy);bar=np.clip(base*(.26+.84*S[...,None]),0,255)
Image.fromarray(bar.astype('u1')).save(OUT+'diving-bare.webp',quality=80,method=6)
qy,qx=np.mgrid[-12:13,-12:13];dr=(b-N.minimum_filter(b,footprint=np.hypot(qx,qy)<=12.2))*3.281;m=np.clip((at(dr,xx,yy)-19)/2,0,1)[...,None]*.72;print('ground that falls 20 ft within 20 ft: acres',(dr>=20).sum()*.25/4046.9,'patches over 10 m2',(np.bincount(N.label(dr>=20)[0].ravel())[1:]>=40).sum())
Image.fromarray((bar*(1-m)+np.array([255,140,84])*(.35+.75*S[...,None])*m).clip(0,255).astype('u1')).save(OUT+'diving-drop.webp',quality=80,method=6)
Image.fromarray(np.clip(np.load('db/naip.npy')[:3].transpose(1,2,0)*1.12+4.,0,255).astype('u1')).save(OUT+'diving-photo.webp',quality=74,method=6)
L=Image.open('db/live/altabird-t7_2-lit-10.webp').convert('RGB');k=L.width/768;L.crop([round(q) for q in((X0-TX)*k,(Y0-TY)*k,(X1-TX)*k,(Y1-TY)*k)]).resize((1000,1000),3).save(OUT+'diving-snow.webp',quality=80,method=6)
F=N.zoom(w,4,order=3);gy,gx=np.gradient(F,2.5);nn=np.sqrt(1+gx**2+gy**2);dt=np.clip((-.369*gx-.841*gy+.396)/nn,0,1)[...,None];sky=(.62+.38/nn)[...,None];Image.fromarray(np.clip(np.array([128,152,190.])*sky+np.array([128,112,82.])*dt,0,250).astype('u1')).save(OUT+'diving-wide.webp',quality=78,method=6)
[print(f,os.path.getsize(OUT+f)) for f in sorted(os.listdir(OUT))]
