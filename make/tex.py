import json,sys,numpy as np,scipy.ndimage as nd
from PIL import Image
# "Snow" ground: real trees from the summer photo, everything else painted as snow. Canopy data stops dark rock reading as trees.
M=json.load(open('meta.json'));BX=json.load(open('box.json'))
for n in sys.argv[1:]:
    p=Image.open(f'photo-{n}.jpg').convert('RGB');a=np.asarray(p).astype('f4');X0,Y0,nx,ny,Z=M[n];b=BX[n]
    x0=round((b[0]-X0)/10);x1=round((b[2]-X0)/10);y0=round((Y0-b[3])/10);y1=round((Y0-b[1])/10)
    c=np.load(n+'-g.npz')['can'][y0:y1,x0:x1];c=np.asarray(Image.fromarray(c.astype('f4')).resize(p.size,1))
    L=a@np.array([.3,.59,.11],'f4');L=nd.gaussian_filter(L,.6);T=np.percentile(nd.gaussian_filter(L,2)[c>45],85)+10;T=float(np.clip(T,70,150)) if n!="altabird" else 115.0;t=np.clip((T-L)/30,0,1)*np.clip((c-(12 if n=="altabird" else 4))/8,0,1)
    t=t[...,None];g=np.array([72,98,88])+(a-a.mean((0,1)))*.5
    o=np.array([244,248,253])*(1-t)+np.clip(g,34,150)*t
    Image.fromarray(np.clip(o,0,255).astype('u1')).save(f'site/{n}-snow.jpg',quality=78)
    p.point(lambda v:min(255,int((v/255)**.82*255))).save(f'site/{n}-photo.jpg',quality=80)
    print(n,round(T))
