# The scan has no return from the lake south of Alta (x 4990, y 3800 m on the map), so the ground there sits 85 m too low, on the live map too.
# Filled to its shore, 2871 m. Works on: bare squares (gd), the 1 m ground, and the page's wide height picture
import sys,numpy as np,scipy.ndimage as nd;from PIL import Image
L=2871.
def fill(b,sd):
    assert b[sd]<2800,b[sd];l,_=nd.label(b<L);q=l==l[sd];b[q]=L;return q.sum()
g=np.load('/root/w/gd/altabird-6_4.npy');g[1300:,650:1150]=np.load('/root/w/src/lake64-before.npy');print('square',fill(g,(1700,900))*.25);np.save('/root/w/gd/altabird-6_4.npy',g)
z=np.load('/root/w/all/altabird-z.npy');b=z[3600:4250,4750:5300]
if b[186,246]<2800:print('1 m',fill(b,(186,246)));np.save('/root/w/all/altabird-z.npy',z)
def base(src,dst):
    a=np.asarray(Image.open(src).convert('RGB')).copy();v=a[...,0].astype('i4')*256+a[...,1];h=2351+v*.018;b=h[720:850,950:1060];n=fill(b,(757-720+4,999-950));q=np.round((h-2351)/.018).astype('i4');a[...,0]=q>>8;a[...,1]=q&255;Image.fromarray(a).save(dst);print('wide',n*25)
base('/root/w/sm/maps/altabird-h.png','/root/w/src/altabird-h-lake.png')
# the wide light pictures show the pit's shade there: painted the color of the snow around it
import os
os.makedirs('/root/w/src/lake',exist_ok=True)
m=np.zeros((5070,6660),bool);l,_=nd.label(np.load('/root/w/all/altabird-z.npy',mmap_mode='r')[3600:4250,4750:5300]==L);m[3600:4250,4750:5300]=l==l[186,246];out=nd.binary_dilation(m,iterations=14);ring=nd.binary_dilation(m[3400:4400,4600:5400],iterations=40)&~out[3400:4400,4600:5400]
for k in('8','9','10','11','12','13','14','15','cloud'):
    im=Image.open(f'/root/w/sm/maps/altabird-lit-{k}.webp');a=np.asarray(im.convert('RGB')).astype('f4').copy();h,w=a.shape[:2];f=lambda q:np.asarray(Image.fromarray(q.astype('u1')*255).resize((w,h),Image.BILINEAR))/255.
    r=np.zeros_like(m);r[3400:4400,4600:5400]=ring;c=np.percentile(a[f(r)>.5],70,axis=0);u=f(out)[...,None];Image.fromarray((a*(1-u)+c*u).round().astype('u1')).save(f'/root/w/src/lake/altabird-lit-{k}.webp',quality=82,method=4);print(k,a.shape,c.round(),os.path.getsize(f'/root/w/sm/maps/altabird-lit-{k}.webp')//1000,os.path.getsize(f'/root/w/src/lake/altabird-lit-{k}.webp')//1000)
