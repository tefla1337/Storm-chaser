# mktint.py <map> <folder with the site's files> <data.json> <out.webp> [stats.json]
# Color of bare sunlit rock in the aerial photo, 48 dots per 768 m square (16 m a dot), from the live page's own files:
#   <map>-t<i>_<j>-photo.webp half-meter photo, <map>-t<i>_<j>-rock.webp where the page draws rock (red = how much),
#   <map>-tr.bin trees from the laser scan, data.json roads, parking lots, mountain size.
# Left out: shade, snow, trees (3.5 m round each), green ground, roads (12 m wide), parking lots.
# A dot without enough rock takes its neighbors' color, near ones first, then wider, then the whole mountain's.
import sys,json,re,os
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
m,src,dj,out=sys.argv[1:5];src=src.rstrip('/')+'/'
T=768;C=48;R=json.load(open(dj))[m];TL=json.load(open(src+m+'-tiles.json'))['t']
nx,ny=-(-R['w']//T),-(-R['h']//T)
# trees: six byte planes, steps between neighbors, tenths of a meter
Q=np.frombuffer(open(src+m+'-tr.bin','rb').read(),np.uint8).astype(np.int64);n=len(Q)//6;Q=Q[:n*6].reshape(6,n)
z=lambda a:np.cumsum((a>>1)^-(a&1))/10.
tx,ty=z(Q[0]|Q[1]<<8)%6553.6,z(Q[2]|Q[3]<<8)%6553.6
def paths(d):
    P=[];
    for s in re.findall(r'M[^M]*',d):
        v=[float(a) for a in re.findall(r'-?[\d.]+',s)];P.append(list(zip(v[::2],v[1::2])))
    return P
sz=(nx*C,ny*C)
def run(wide):
  # wide: for a mountain with almost no rock faces (Copper), the pale stony ground anywhere in the squares that have some
  global S,W,px,cand,drop
  S=np.zeros((ny*C,nx*C,3));W=np.zeros((ny*C,nx*C));px=0;cand=0;drop=dict(shade=0,snow=0,green=0,tree=0,road=0)
  for i,j,w,h,lo,rk in TL:
      if not rk:continue
      b=f'{src}{m}-t{i}_{j}-'
      if not os.path.exists(b+'rock.webp'):continue
      ph=Image.open(b+'photo.webp').convert('RGB');W2,H2=w*2,h*2
      if ph.size!=(W2,H2):ph=ph.resize((W2,H2),Image.LANCZOS)
      ro=Image.open(b+'rock.webp').convert('RGB')
      if ro.size!=(W2,H2):ro=ro.resize((W2,H2),Image.BILINEAR)
      P=np.asarray(ph).astype(np.float32);K=np.asarray(ro)[...,0]>120
      if not K.any():continue
      if wide:K=np.ones_like(K)
      x0,y0=i*T,j*T;a=(tx>x0-5)&(tx<x0+w+5)&(ty>y0-5)&(ty<y0+h+5)
      tm=np.ones((H2,W2),bool);ix=np.clip(((tx[a]-x0)*2).astype(int),0,W2-1);iy=np.clip(((ty[a]-y0)*2).astype(int),0,H2-1);tm[iy,ix]=0
      tree=nd.distance_transform_edt(tm)<7 if a.any() else ~tm
      rd=Image.new('L',(W2,H2));d=ImageDraw.Draw(rd);f=lambda p:[((x-x0)*2,(y-y0)*2) for x,y in p]
      for r in R['roads']:
          for p in paths(r[1]):
              if len(p)>1:d.line(f(p),fill=1,width=24)
      for l in R['lots']:
          for p in paths(l[1]):
              if len(p)>2:d.polygon(f(p),fill=1)
      road=np.asarray(rd)>0
      # color of a 2.5 m patch, so one odd dot in the photo does not decide
      P=nd.uniform_filter(P,(5,5,1));r,g,u=P[...,0],P[...,1],P[...,2];L=.3*r+.59*g+.11*u
      shade=L<82;snow=(L>205)|((L>175)&(u>r-6));green=(2*g-r-u>.12*L)|((g>r+1)&(g>u+3))  # neutral gray rock stays
      for k,v in(('shade',shade),('snow',snow),('green',green),('tree',tree),('road',road)):drop[k]+=int((v&K).sum())
      if wide:green|=((r-u)>.34*L)|(L<130)
      ok=K&~shade&~snow&~green&~tree&~road;cand+=int(K.sum());px+=int(ok.sum());c=32
      for v,q in zip(*np.nonzero(np.add.reduceat(np.add.reduceat(ok,np.arange(0,H2,c),0),np.arange(0,W2,c),1)>=8)):
          o=ok[v*c:v*c+c,q*c:q*c+c];X=P[v*c:v*c+c,q*c:q*c+c][o]
          if j*C+v<sz[1] and i*C+q<sz[0]:S[j*C+v,i*C+q]=np.median(X,0);W[j*C+v,i*C+q]=min(1.,len(X)/64.)
run(0);WD=W.sum()<15
if WD:run(1)
if W.sum()<3:sys.exit(m+': too little rock '+str((cand,px,drop)))
v=S[W>0];wt=W[W>0];o=[np.argsort(v[:,k]) for k in range(3)];G=np.array([v[o[k],k][np.searchsorted(np.cumsum(wt[o[k]]),wt.sum()/2)] for k in range(3)])
# even out: from the whole mountain's color down to the nearest dots, each step as sure as the rock it saw
F=np.tile(G,(ny*C,nx*C,1))
for s,k in((12,.012),(4,.03),(1.1,.10)):
    w=nd.gaussian_filter(W,s,mode='constant');a=np.stack([nd.gaussian_filter(S[...,q]*W,s,mode='constant') for q in range(3)],-1);F=(a+F*k)/(w+k)[...,None]
F[...,1]=np.minimum(F[...,1],F[...,0]*.6+F[...,2]*.4+3)
Image.fromarray(np.clip(F+.5,0,255).astype(np.uint8)).save(out,quality=95,method=6)
st=dict(map=m,wide=bool(WD),size=sz,kb=round(os.path.getsize(out)/1024,1),rock_px=cand,used_px=px,dots_with_rock=int((W>0).sum()),mountain=[round(float(a)) for a in G],mean=[round(float(a)) for a in F.reshape(-1,3).mean(0)],left_out=drop)
if len(sys.argv)>5:json.dump(st,open(sys.argv[5],'w'));np.save(sys.argv[5]+'.npy',W)
print(json.dumps(st))
