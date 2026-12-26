# mkfine.py <map> i,j ... : finer heights for one square, as what they add to the live 2 m heights (5 cm steps), and how fine each 16 m block needs drawing
import sys;sys.path.insert(0,'/root/w/sm/make/look/desktop')
from lib import *
from collections import Counter
O=os.environ.get('OUT','/root/w/live/');os.makedirs(O,exist_ok=True);m=sys.argv[1];d=ns(m)
if sys.argv[2]=='part':k,n=map(int,sys.argv[3:5]);JOB=[f'{a},{b}' for a,b in sorted(TL(m))[k::n]]
else:JOB=sys.argv[2:]
def block(a,B,fn):h,w=a.shape;return fn(a.reshape(h//B,B,w//B,B),(1,3))
for a in JOB:
    i,j=map(int,a.split(','));q=TL(m)[i,j];g,k2,mine,L=surf(m,i,j,q,d);U=up(L,4);r=k2-up(mine-L,4)-U;h,w=r.shape
    # where this run can't repeat the live 2 m heights (a fixed-up gap, bushes taken out), the live ones stay
    bad=np.abs(mine-L)>float(os.environ.get('BAD','.3'));bs=float(bad.mean());ok=1-np.clip(up(nd.gaussian_filter(nd.binary_dilation(bad,iterations=3).astype('f4'),1),4)*1.5,0,1) if bad.any() else 1;r=np.nan_to_num(r)*ok
    if os.environ.get('ZONE'):   # only this box (map metres), eased out over 5 m
        x0,y0,x1,y1=map(float,os.environ['ZONE'].split(','));z=np.zeros(r.shape,bool);z[int((y0-j*768)*2):int((y1-j*768)*2),int((x0-i*768)*2):int((x1-i*768)*2)]=1;r=r*np.clip(nd.distance_transform_edt(z)/10,0,1)
    # keep it where a 32 m block misses by over a foot somewhere worth seeing, eased out over a few meters
    B=64;on=np.pad(np.abs(r[:-1,:-1])>.25,((0,-(h-1)%B),(0,-(w-1)%B)));on=block(on.astype('f4'),B,np.mean)>.003;on=np.repeat(np.repeat(on,B,0),B,1);on=np.pad(on,((0,1),(0,1)),'edge')[:h,:w]
    W=nd.gaussian_filter(nd.binary_erosion(on,iterations=6,border_value=1).astype('f4'),3);W[W<.01]=0
    if not on.any():print(m,i,j,'nothing steep',flush=True);continue
    v=np.clip(np.rint(r*W/.05)+128,0,255).astype('u1');Image.fromarray(v).convert('RGB').save(f'{O}{m}-t{i}_{j}-fine.webp',lossless=True,quality=90,method=6)
    f=U+(v.astype('f4')-128)*.05;e4=np.abs(f-up(f[::4,::4],4));e2=np.abs(f-up(f[::2,::2],2));p=lambda e:np.pad(e[:-1,:-1],((0,-(h-1)%32),(0,-(w-1)%32)))
    b4=block(p(e4),32,lambda x,a:np.percentile(x,99,axis=a));b2=block(p(e2),32,lambda x,a:np.percentile(x,99,axis=a));s=np.where(b4<.12,4,np.where(b2<.12,2,1));n=((32//s)**2*2).sum()
    json.dump(dict(k=[i,j],s=''.join(map(str,s.ravel()))),open(f'{O}{m}-t{i}_{j}.json','w'))
    print(m,i,j,os.path.getsize(f'{O}{m}-t{i}_{j}-fine.webp')//1000,'kB triangles',int(n)//1000,'k (now',2*(h-1)*(w-1)//16//1000,'k) blocks 2m/1m/.5m',[(s==c).sum() for c in(4,2,1)],'clipped',int(((v==0)|(v==255)).sum()),'left as live %.4f'%bs,flush=True)
