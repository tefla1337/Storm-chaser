# the jump's own light and shade, worked into the square's light pictures (same sums as light12.py); only a 24 m window changes
import sys,math
from base import *
from pyproj import Transformer
MK=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../');OUT=M
L_=open(MK+'lit2.py').read();ns=dict(math=math,np=np);LL=Transformer.from_crs(26913,4326,always_xy=True).transform((397910+402570)/2,(4367680+4373530)/2);ns.update(LON=LL[0],LAT=LL[1]);exec(L_[L_.index('def sun(h)'):L_.index('def save(')],ns);sun,sh=ns['sun'],ns['sh']
sky=np.array([.50,.60,.76]);wx,wy=1326-768,3794-3072;R=100   # window half size, m, for the sums
def surf(d):
    q=sq(1,4,d);x=np.arange((wx-R)*2,(wx+R)*2)+.5;y=np.arange((wy-R)*2,q.shape[0]*4-4)+.5;Y,X=np.meshgrid(y,x,indexing='ij')
    U=nd.map_coordinates(q,[Y/4,X/4],order=1,mode='nearest');a=(np.asarray(Image.open(M+d+'copper-t1_4-fine.webp').convert('RGB'))[...,0].astype(float)-128)*.05
    return U,U+nd.map_coordinates(a,[Y,X],order=1,mode='nearest')
def parts(f):
    fy,fx=np.gradient(f,.5);n=np.sqrt(fx*fx+fy*fy+1);oc=-np.clip((nd.gaussian_filter(f,2)-f)*.16,-.08,.2)
    def rel(az,al,g):q=(-fx*math.sin(az)*math.cos(al)+math.sin(al)+fy*math.cos(az)*math.cos(al))/n;return np.clip(1+g*(q-nd.gaussian_filter(q,30)),.55,1.4)
    return fx,fy,n,oc,rel
for d in ('','copper-d17/'):
    f0,f1=surf(d);A,B=parts(f0),parts(f1);r0,c0=(wy-R)*2,(wx-R)*2
    yy,xx=np.mgrid[0:f0.shape[0],0:f0.shape[1]];W=np.clip((12-np.hypot((yy+.5)/2-R,(xx+.5)/2-R))/2,0,1)[...,None]
    for nm in (['8','9','10','11','12','13','14','15'] if not d else ['10','12','15'])+['cloud']:
        p=M+d+f'copper-t1_4-lit-{nm}.webp';I=np.asarray(Image.open(p).convert('RGB'));w=I[r0:r0+f0.shape[0],c0:c0+f0.shape[1]].astype(float)
        col=-np.log(1-np.clip(w/255*.93,0,.925))/1.55
        if nm=='cloud':
            g=lambda P:np.clip(.93+.4*(P[3]),.5,1.03)*P[4](math.radians(315),.9,.5);new=col*np.clip((g(B)/g(A))**2.4,.45,1.12)[...,None]   # flat light hides it, so its shade is drawn stronger than the sums say
        else:
            az,al=sun(int(nm)+.5);warm=np.array([1.02,.93,.80])*(np.array([1,.93,.82]) if al<.2 else 1);V=(math.sin(az)*math.cos(al),math.sin(al),-math.cos(az)*math.cos(al))
            k=lambda P,f:(( 1+P[3])*P[4](az,al,.75),np.clip((-P[0]*V[0]+V[1]-P[1]*V[2])/P[2],0,1),np.minimum(nd.gaussian_filter(sh(f,f,.5,1,48,az,al,.8).astype(float),.6),1))
            a,b=k(A,f0),k(B,f1);S0=sky*a[0][...,None];D0=warm*(a[1]*a[2])[...,None];s=np.clip(((col-S0)*D0).sum(-1)/np.maximum((D0*D0).sum(-1),.02),0,1.3);res=col-S0-D0*s[...,None]
            new=np.maximum(sky*b[0][...,None]+warm*(b[1]*b[2]*s)[...,None]+res,.02)
        o=np.clip((1-np.exp(-1.55*new))/.93,0,1)*255;J=I.copy();J[r0:r0+f0.shape[0],c0:c0+f0.shape[1]]=np.rint(w*(1-W)+o*W);Image.fromarray(J).save(OUT+d+f'copper-t1_4-lit-{nm}.webp',quality=82,method=6)
        K=np.asarray(Image.open(p).convert('RGB')).astype(int);e=np.abs(K-I);e[wy*2-26:wy*2+26,wx*2-26:wx*2+26]=0
        print(d,nm,'biggest change in the window %d; elsewhere mean %.2f, 99.9%% under %d; %d kB'%(np.abs(o-w)[W[...,0]>.99].max(),e.mean(),np.percentile(e,99.9),os.path.getsize(p)//1000),flush=True)
