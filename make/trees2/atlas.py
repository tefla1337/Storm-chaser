"""atlas.py <scale 1|2> <npz dir> <out base>: packs the views into two gray sheets of four planes each (square-root coded), and prints the box table for the page"""
import numpy as np,sys,json
from PIL import Image
k=int(sys.argv[1]);D=sys.argv[2];out=sys.argv[3]
ST=['rime1','rime2','load1','load2','dark1','dark2','young','lodge','aspen1','aspen2','white',None]
W=160*k; HS=[384,384,320,256,192]; HH=1536*k; A=np.zeros((HH,W*12,8),np.float32); T={}
def put(n,x,y0,hs):
    z=np.load(f'{D}/{n}.npz'); y=y0; T[n]=[]
    for i,h in enumerate(hs):
        e=z[f'e{i}']; assert e.shape[:2]==(h*k,W),(n,e.shape); A[y:y+h*k,x:x+W]=e; T[n].append([round(float(v),3) for v in z[f'b{i}']]); y+=h*k
for s,n in enumerate(ST):
    if n: put(n,s*W,0,HS)
    else: put('krumm',s*W,0,[h//2 for h in HS]); put('shrub',s*W,HH//2,[h//2 for h in HS])
# a wall of empty pixels round each view, so that small trees never pick up their neighbor
S=np.array([1/1.3,1/1.15,1/1.0,1,1,1,1,1]); A=np.clip(A*S,0,1)
for f,c in(('a',[0,1,2,3]),('b',[4,5,6,7])):
    P=np.sqrt(A[...,c]) if f=='b' else np.concatenate([np.sqrt(A[...,c[:3]]),A[...,3:4]],-1)
    g=np.vstack([np.hstack([P[...,0],P[...,1]]),np.hstack([P[...,2],P[...,3]])]); Image.fromarray((g*255+.5).astype('uint8')).convert('RGB').save(f'{out}-{f}.webp',quality=72 if f=='a' else 60,method=6)
import os
print([os.path.getsize(f'{out}-{f}.webp') for f in 'ab'],g.shape); json.dump(T,open(out+'.json','w'))
