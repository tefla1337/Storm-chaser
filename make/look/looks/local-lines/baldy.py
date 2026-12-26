import numpy as np,json,re,rasterio
from PIL import Image,ImageDraw
B='/mnt/project-files/sharper-terrain/bare-ground/altabird-%d_%d.tif'
import shutil,os
for i in(3,4):
    for j in(2,3):
        if not os.path.exists(f'/root/w/bg/altabird-{i}_{j}.tif'):shutil.copy(B%(i,j),f'/root/w/bg/')
rd=lambda i,j:rasterio.open(f'/root/w/bg/altabird-{i}_{j}.tif').read(1)[:1536,:1536].astype(np.float32)
D=np.load('dem.npy',mmap_mode='r')
x0,x1,y0,y1=2350,3050,2050,2700
z=np.array(D[(y0-768)*2:(y1-768)*2,(x0-768)*2:(x1-768)*2])
gy,gx=np.gradient(z,.5);s=np.degrees(np.arctan(np.hypot(gx,gy)))
L=np.array([-.5,-.6,.62]);n=np.stack([-gx,-gy,np.ones_like(z)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);sh=np.clip(n@(L/np.linalg.norm(L)),0,1)
im=np.stack([sh*255]*3,-1);m=np.clip((s-48)/25,0,1)[...,None];im=im*(1-.6*m)+np.array([255,60,0])*.6*m
I=Image.fromarray(im.astype(np.uint8));g=ImageDraw.Draw(I)
d=json.load(open('/home/user/cp2/data.json'))['altabird']
for r in d['runs']:
    p=[(float(a),float(b)) for a,b in re.findall(r'(-?\d+) (-?\d+)',r[1])];q=[((a-x0)*2,(b-y0)*2) for a,b in p]
    if any(x0<a<x1 and y0<b<y1 for a,b in p):
        g.line(q,fill=(0,120,255),width=2)
        k=[c for c in q if 0<c[0]<1400 and 0<c[1]<1300];g.text(k[len(k)//2],r[0],fill=(200,0,200))
for v in range(x0,x1,50):g.line([((v-x0)*2,0),((v-x0)*2,1300)],fill=(170,170,170));g.text(((v-x0)*2,2),str(v),fill=(0,0,0))
for v in range(y0,y1,50):g.line([(0,(v-y0)*2),(1400,(v-y0)*2)],fill=(170,170,170));g.text((2,(v-y0)*2),str(v),fill=(0,0,0))
I.save('baldy.png')
