# single trees for one map from the tile heights. trees2.py <name>
import json,glob,sys,numpy as np,scipy.ndimage as nd
from PIL import Image,ImageDraw
n=sys.argv[1];a,b,c,d,_=json.load(open('/root/w/sm/make/box.json'))[n];W,H=int(c-a),int(d-b)
def lay(i):
    A=np.zeros((H,W),'u2')
    for f in glob.glob(f'/root/w/pc/{n}_{i}_*.npz'):
        q=np.load(f);v=q['a'];x,y=q['p'];s=A[y:y+v.shape[0],x:x+v.shape[1]];np.maximum(s,v,out=s)
    return A.astype('f4')/10
new=np.load(f'/root/w/all/{n}-new.npy');m=np.asarray(Image.fromarray(new).resize((new.shape[1]*20,new.shape[0]*20),0));M=np.zeros((H,W),bool);M[:m.shape[0],:m.shape[1]]=m[:H,:W];A=np.where(M,lay(0),lay(1))
D=json.load(open('/root/w/sm/maps/data.json'))[n]
def mask(paths,w,fill=False):
    im=Image.new('1',(W,H));dr=ImageDraw.Draw(im)
    for p in paths:
        for q in p.split('M')[1:]:
            P=[tuple(map(float,v.replace('Z','').split(' '))) for v in q.split('L')];dr.line(P,fill=1,width=w)
            if fill and len(P)>2:dr.polygon(P,fill=1)
    return np.array(im)
lift=mask([l[1] for l in D['lifts']],18);road=mask([r[1] for r in D['roads']],12)|mask([r[1] for r in D['lots']],4,True)
P=np.load(f'/root/w/all/{n}-photo.npy').astype('f4');N=np.asarray(Image.fromarray((P[3]-P[0])/(P[3]+P[0]+1)).resize((W,H),1));gr=nd.uniform_filter(N,5)
z=np.load(f'/root/w/all/{n}-z.npy');low=z<np.nanmin(z)+.45*(z.max()-z.min())
s=nd.gaussian_filter(A,.7);j,i=np.nonzero((s==nd.maximum_filter(s,5))&(A>2.5));h=A[j,i];t=lift[j,i];o=road[j,i];G=gr[j,i];cut=float(np.percentile(G,1.5));cu2=float(np.percentile(G,5))
# not green: a roof or pole near the base, or bare rock misread as a tree up high (cliff edges)
z5=nd.gaussian_filter(z,1.5);gy,gx=np.gradient(z5);st=np.degrees(np.arctan(np.hypot(gx,gy)))
bad=(G<cut)&low[j,i];rock=(G<cu2)&(st[j,i]>42);k=~(t|o|bad|rock)&(h<45)
T=np.c_[i[k]+.5,j[k]+.5,h[k]];print(n,'peaks',len(h),'lift',int(t.sum()),'road',int(o.sum()),'roofs',int(bad.sum()),'rock',int(rock.sum()),'trees',len(T),'median ft %.0f'%(np.median(T[:,2])*3.28),'NDVI',np.round(np.percentile(G,[2,10,50]),2),'empty share',round(float((lay(0)[M]>0).mean()),2),flush=True)
np.random.default_rng(1).shuffle(T);np.round(T*10).astype('<u2').tofile(f'/root/w/out/{n}-trees.bin')
B=np.zeros((H,W),bool);r=bad|rock;B[j[r],i[r]]=1;A[lift|road]=0;A[nd.binary_dilation(B,iterations=5)]=0;A=np.minimum(A,45);np.save(f'/root/w/all/{n}-can.npy',A)
q=A[:H//10*10,:W//10*10].reshape(H//10,10,W//10,10);np.savez_compressed(f'/mnt/project-files/sharper-terrain/{n}-trees-for-wind.npz',height_m=np.where(q>2.5,q,0).max((1,3)),cover=(q>2.5).mean((1,3)).astype('f4'),corner=[a,d,_])
im=Image.fromarray(P[:3].astype('u1').transpose(1,2,0));im.save(f'/root/w/out/{n}-photo.jpg',quality=80);Image.fromarray(np.full(P.shape[1:]+(3,),(244,248,253),'u1')).save(f'/root/w/out/{n}-snow.jpg',quality=80)
