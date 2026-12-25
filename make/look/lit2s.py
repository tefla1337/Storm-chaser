# one light picture per hour, 8 am to 3 pm, Dec 24, plus a cloudy one. usage: lit.py 8 9 | cloud
# lit2.py <name> <hour|cloud>...
import json,sys,math,numpy as np,scipy.ndimage as nd
from PIL import Image
NM=sys.argv[1];D='/root/w/all/'+NM;OUT='/root/w/out3/'+NM+'-lit-%s.webp';z=nd.gaussian_filter(np.load(D+'-z.npy'),.6);can=np.load(D+'-can.npy');H,W=z.shape;S=Image.open('/root/w/sm/maps/'+NM+'-photo.jpg').size
from pyproj import Transformer
bx=json.load(open('/root/w/sm/make/box.json'))[NM];LON,LAT=Transformer.from_crs(bx[4],4326,always_xy=True).transform((bx[0]+bx[2])/2,(bx[1]+bx[3])/2)
gy,gx=np.gradient(z);l=np.sqrt(gx*gx+gy*gy+1)
ao=np.ones_like(z)
for g,w in((3,.10),(10,.035)):ao-=np.clip((nd.gaussian_filter(z,g)-z)*w,-.08,.22)
zs=nd.zoom(z[::5,::5],1);b=nd.gaussian_filter(zs,7)-zs;ao-=np.clip(np.repeat(np.repeat(b,5,0),5,1)[:H,:W]*.012,-.08,.22);ao=np.clip(ao,.55,1.08)
wood=nd.gaussian_filter((can>2.5).astype('f4'),4);ao*=1-.25*wood
def sun(h):
    d=math.radians(-23.41);la=math.radians(LAT);ha=math.radians((h-(12+ (-LON-105)/15 +.005))*15)
    s=math.sin(la)*math.sin(d)+math.cos(la)*math.cos(d)*math.cos(ha);al=math.asin(s);az=math.atan2(-math.cos(d)*math.sin(ha),math.cos(la)*math.sin(d)-math.sin(la)*math.cos(d)*math.cos(ha));return az%(2*math.pi),al
def sh(top,base,k,d0,d1,az,al,w):
    # integer shifts on a k-metre grid
    H,W=base.shape;m=np.full(base.shape,-99.,'f4');d=d0;t=math.tan(al)
    while d<d1:
        i=round(math.sin(az)*d/k);j=round(-math.cos(az)*d/k);dd=math.hypot(i,j)*k
        a=slice(max(0,-j),min(H,H-j));b=slice(max(0,-i),min(W,W-i));A=slice(a.start+j,a.stop+j);B=slice(b.start+i,b.stop+i)
        np.maximum(m[a,b],top[A,B]-base[a,b]-t*dd,out=m[a,b]);d+=max(k,d*.025)
    return 1-np.clip(m/w+.5,0,1)
def save(c,n):
    c=1-np.exp(-1.55*c);c=np.clip(c/.93,0,1);Image.fromarray((c*255).astype('u1')).resize(S,Image.LANCZOS).save(OUT%n,quality=76,method=4)
sky=np.array([.50,.60,.76],'f4')
for a in sys.argv[2:]:
    if a=='cloud':
        soft=np.clip(.93+.35*(ao-1),.6,1.02);save(np.array([.93,.96,1.0],'f4')*soft[...,None]*.98,a);continue
    h=float(a)+.5;az,al=sun(h);v=(math.sin(az)*math.cos(al),math.sin(al),-math.cos(az)*math.cos(al));lam=np.clip((-gx*v[0]+v[1]-gy*v[2])/l,0,1)
    wd=np.load(D+'-wide.npy');q=z[:H//10*10,:W//10*10].reshape(H//10,10,W//10,10).mean((1,3));wd[600:600+q.shape[0],600:600+q.shape[1]]=q
    far=sh(wd,wd,10,40,6500,az,al,8)[600:600+q.shape[0],600:600+q.shape[1]];far=np.minimum(nd.zoom(far,10,order=1,grid_mode=True,mode='nearest'),1)
    z4=z[:H//4*4,:W//4*4].reshape(H//4,4,W//4,4).mean((1,3));f4=sh(z4,z4,4,24,900,az,al,5);far=np.minimum(far,nd.zoom(f4,(H/f4.shape[0],W/f4.shape[1]),order=1))
    near=sh(z,z,1,2,26,az,al,1);tr=nd.gaussian_filter(sh(z+can,z,1,2,min(110,32/math.tan(al)),az,al,1.5),.7)
    warm=np.array([1.02,.93,.80],'f4')*(np.array([1,.93,.82],'f4') if al<.2 else 1);s=lam*far*np.minimum(near,1)*tr;save(sky*ao[...,None]+warm*s[...,None],a);print(NM,a,'az %.0f alt %.0f'%(math.degrees(az),math.degrees(al)),'in sun %.2f'%(s>.05).mean(),flush=True)
