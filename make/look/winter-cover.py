# how much of each 10 m cell is under snow in an ordinary midwinter: middle of the clear passes from winter-passes.py. winter-cover.py <map> -> s2/<map>-snow.npy (0 to 1; -1 where trees, water or too few passes hide it) and a picture
import numpy as np,scipy.ndimage as nd,sys
from PIL import Image
m=sys.argv[1];q=np.load(f's2/{m}.npz');v,s,d=q['v'],q['s'],q['d'];b3,b11=v[:,1],v[:,3]
cl=np.stack([nd.binary_dilation(np.isin(x,[3,8,9,10]),iterations=2) for x in s]);keep=cl.mean((1,2))<.3;k=(~cl&(s>0)&(b3>.04))[keep];n=((b3-b11)/np.maximum(b3+b11,.01))[keep]
f=np.clip((.2+.4*n)/(.92-.48*n),0,1);f[~k]=np.nan
with np.errstate(all='ignore'):
    import warnings;warnings.simplefilter('ignore');F=np.nanmedian(f,0);lo,hi=np.nanquantile(f,[.25,.75],axis=0)
H,W=F.shape;c=np.asarray(np.load(f'all/{m}-can.npy',mmap_mode='r')[:H*10,:W*10]);cc=(c>1.5).reshape(H,10,W,10).mean((1,3));op=(nd.maximum_filter(cc,3)<.12)&(k.sum(0)>=4);z=np.asarray(np.load(f'all/{m}-z.npy',mmap_mode='r')[:H*10,:W*10]).astype('f4');zz=z.reshape(H,10,W,10).mean((1,3));gy,gx=np.gradient(zz,10.);sl=np.degrees(np.arctan(np.hypot(gx,gy)))
import json,re
from PIL import ImageDraw
# plowed roads and lots are bare for another reason: leave them out, and everything well below treeline
low=dict(copper=3350,winterpark=3350).get(m,0);R=json.load(open('/root/w/sm/maps/data.json'))[m];I=Image.new('L',(W,H));dr=ImageDraw.Draw(I)
for k in('roads','lots'):
    for r in R[k]:
        for p in next(v for v in ([r] if isinstance(r,str) else r) if isinstance(v,str) and re.match(r'M[\d.-]+ [\d.-]+',v)).split('M'):
            L=[tuple(float(v)/10 for v in t.split()) for t in p.replace('Z','').split('L') if t.strip()]
            if len(L)>1:dr.line(L,fill=1,width=5);(dr.polygon(L,fill=1) if k=='lots' and len(L)>2 else None)
op&=(np.asarray(I)==0)&(zz>low)
F=np.where(op,F,-1).astype('f4');np.save(f's2/{m}-snow.npy',F);hi_=op&(zz>3450)
print(m,keep.sum(),'passes; high open cells',hi_.sum(),'snow cover quantiles',np.quantile(F[hi_],[.02,.05,.1,.25,.5]).round(2),'year to year spread',round(float(np.nanmedian((hi-lo)[hi_])),2))
for a,b in((0,20),(20,30),(30,35),(35,40),(40,45),(45,60)):
    t=hi_&(sl>=a)&(sl<b);print('  slope',a,b,t.sum(),'mean cover %.2f'%F[t].mean() if t.any() else '')
g=np.clip(.62+(gx*-.7+gy*.7)*-.5,0,1);im=np.dstack([g]*3);im[~op]*=[.55,.75,.55];x=1-F[op][:,None];im[op]=im[op]*(1-x)+np.array([.9,.1,0])*x;Image.fromarray((im*255).astype('u1')).resize((W*3,H*3),0).save(f's2/{m}-snow.png')
