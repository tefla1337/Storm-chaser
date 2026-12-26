import numpy as np,sys
from PIL import Image,ImageDraw
from cls import keep
k,x0,x1,y0,y1,s=sys.argv[1],*map(float,sys.argv[2:7]);O=np.load(f'/tmp/tr-{k}.npz')['O'];K=keep(O,k)
im=Image.new('RGB',(int((x1-x0)*s),int((y1-y0)*s)))
for I in range(9):
    for J in range(7):
        X,Y=I*768,J*768
        if X+768<x0 or X>x1 or Y+768<y0 or Y>y1:continue
        try:a=Image.open(f'/root/w/site8/altabird-t{I}_{J}-photo.webp').convert('RGB')
        except Exception as e:continue
        im.paste(a.resize((int(768*s),int(768*s)),3),(int((X-x0)*s),int((Y-y0)*s)))
b=Image.new('RGB',(im.width*2,im.height));b.paste(im,(0,0));d=ImageDraw.Draw(im);T=np.fromfile('/root/w/site8/altabird-trees.bin','<u2').reshape(-1,3)/10
for a,c,e in T:
    if x0<a<x1 and y0<c<y1:r=max(1.1,e*.17)*s;u,v=(a-x0)*s,(c-y0)*s;d.ellipse([u-r,v-r,u+r,v+r],outline=(255,0,255))
for q,o in zip(O,K):
    u,v=(q[0]-x0)*s,(q[1]-y0)*s;r=3 if o else 1.5;d.ellipse([u-r,v-r,u+r,v+r],fill=(0,255,0) if o else (255,60,0))
b.paste(im,(im.width,0));b.save(sys.argv[7])
