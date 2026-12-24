# Sun pictures with tree shade (RULE-12.md): same layout, colors and uncolored forest as the live ones. sunpng.py <live maps> <out>
import sys,os,json,numpy as np
from PIL import Image
for m in json.load(open('/root/w/sm/make/box.json')):
    a=np.array(Image.open(f'{sys.argv[1]}/{m}-sun.png'));F=np.load(f'/root/w/ts/{m}.npz');b=F['f8'];assert a.shape==b.shape;g=a!=5;h=a.shape[0]//40
    P=Image.fromarray(np.where(g,b,5).astype('u1'),'P');P.putpalette([70,88,150, 150,165,205, 255,226,120, 255,160,40, 226,62,30, 0,0,0]);P.save(f'{sys.argv[2]}/{m}-sun.png',transparency=bytes([150,115,140,165,175,0]),bits=3)
    f=lambda k:round(float((b[k*h:(k+1)*h]!=a[k*h:(k+1)*h])[g[k*h:(k+1)*h]].mean()),2);print(m,'colored squares that change: Dec day',f(0),'10 am',f(3),'2 pm',f(7),'| Feb day',f(10),'Mar day',f(20),'| KB',os.path.getsize(f'{sys.argv[1]}/{m}-sun.png')//1000,os.path.getsize(f'{sys.argv[2]}/{m}-sun.png')//1000)
