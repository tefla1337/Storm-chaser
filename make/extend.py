# Extend a saved aerial photo to a bigger crop with USGS cached aerial tiles, color-matched where the two overlap
import json,sys,urllib.request,io,numpy as np,concurrent.futures as cf,scipy.ndimage as nd
from PIL import Image
from pyproj import Transformer
N=json.load(open('box.json'));O=json.load(open('box-v3.json'));R=20037508.342789244;z=16;n2=2**z*256
def go(n):
    a,b,c,d,sr=N[n];a0,b0,c0,d0,_=O[n];old=np.asarray(Image.open(f'ph3/photo-{n}.jpg').convert('RGB')).astype('f4');k=2.5
    W,H=round((c-a)/k),round((d-b)/k);ox,oy=round((a0-a)/k),round((d-d0)/k);h,w=old.shape[:2];T=Transformer.from_crs(sr,3857,always_xy=True)
    X,Y=np.meshgrid(a+(np.arange(W)+.5)*k,d-(np.arange(H)+.5)*k);near=np.zeros((H,W),bool);near[oy+100:oy+h-(100 if oy+h<H-1 else 0),(ox+100 if ox else 0):(ox+w-100 if ox+w<W-1 else W)]=1
    if not oy:near[:101]=near[101]
    need=~near;x,y=T.transform(X[need],Y[need]);px=(x+R)/(2*R)*n2;py=(R-y)/(2*R)*n2
    tl=sorted(set(zip((px//256).astype(int),(py//256).astype(int)))|set(zip(((px-1)//256).astype(int),((py-1)//256).astype(int)))|set(zip(((px+1)//256).astype(int),((py+1)//256).astype(int))));i0=min(t[0] for t in tl);j0=min(t[1] for t in tl);M=np.zeros(((max(t[1] for t in tl)-j0+1)*256,(max(t[0] for t in tl)-i0+1)*256,3),'u1')
    def g(t):
        for q in range(6):
            try:return t,np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/{z}/{t[1]}/{t[0]}',timeout=12).read())).convert('RGB'))
            except Exception as e:er=e
        raise er
    with cf.ThreadPoolExecutor(4) as p:
        for(i,j),v in p.map(g,tl):M[(j-j0)*256:(j-j0+1)*256,(i-i0)*256:(i-i0+1)*256]=v
    S=np.zeros((H,W,3),'f4')
    for q in range(3):S[...,q][need]=nd.map_coordinates(M[...,q],[py-j0*256-.5,px-i0*256-.5],order=1)
    F=np.zeros((H,W,3),'f4');F[oy:oy+h,ox:ox+w]=old[:H-oy,:W-ox];ins=np.zeros((H,W),bool);ins[oy:oy+h,ox:ox+w]=1;ov=ins&need
    cc=np.corrcoef(S[ov].mean(1),F[ov].mean(1))[0,1]
    for q in range(3):S[...,q]=(S[...,q]-S[ov][:,q].mean())*(F[ov][:,q].std()/S[ov][:,q].std())+F[ov][:,q].mean()
    e=np.pad(ins,1,mode='edge');f=np.clip(nd.distance_transform_edt(e)[1:-1,1:-1]/80,0,1)[...,None];f[~need]=1
    Image.fromarray(np.clip(S*(1-f)+F*f,0,255).astype('u1')).save(f'photo-{n}.jpg',quality=92);return f'{n} {len(tl)} tiles, overlap match {cc:.2f}, {W}x{H}'
for n in sys.argv[1:]:print(go(n),flush=True)
