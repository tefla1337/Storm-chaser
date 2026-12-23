# Steamboat west strip from USGS cached aerial tiles, matched in color to the saved photo along the shared edge
import json,urllib.request,io,math,numpy as np,concurrent.futures as cf,scipy.ndimage as nd
from PIL import Image
from pyproj import Transformer
a,b,c,d,sr=json.load(open('box.json'))['steamboat'];old=Image.open('photo-steamboat.jpg').convert('RGB');W,H=int((c-a)/2.5),int((d-b)/2.5);w=W-old.width;ov=200;z=16
T=Transformer.from_crs(sr,3857,always_xy=True);X,Y=np.meshgrid(a+(np.arange(w+ov)+.5)*2.5,d-(np.arange(H)+.5)*2.5);x,y=T.transform(X,Y)
R=20037508.342789244;n=2**z*256;px=(x+R)/(2*R)*n;py=(R-y)/(2*R)*n
i0,i1,j0,j1=int(px.min()//256),int(px.max()//256),int(py.min()//256),int(py.max()//256);M=np.zeros(((j1-j0+1)*256,(i1-i0+1)*256,3),'u1')
def g(t):
    for k in range(5):
        try:return t,np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/{z}/{t[1]}/{t[0]}',timeout=15).read())).convert('RGB'))
        except Exception as e:er=e
    raise er
L=[(i,j) for i in range(i0,i1+1) for j in range(j0,j1+1)];print(len(L),'tiles',flush=True)
with cf.ThreadPoolExecutor(4) as p:
    for (i,j),v in p.map(g,L):M[(j-j0)*256:(j-j0+1)*256,(i-i0)*256:(i-i0+1)*256]=v
S=np.dstack([nd.map_coordinates(M[...,k],[py-j0*256-.5,px-i0*256-.5],order=1) for k in range(3)]).astype('f4')
O=np.asarray(old).astype('f4');A=S[:,w:];B=O[:,:ov]
for k in range(3):S[...,k]=(S[...,k]-A[...,k].mean())*B[...,k].std()/A[...,k].std()+B[...,k].mean()
print('overlap corr',np.corrcoef(nd.gaussian_filter(A.mean(2),2).ravel(),nd.gaussian_filter(B.mean(2),2).ravel())[0,1])
o=np.concatenate([S[:,:w],O],1);f=np.linspace(0,1,ov)[None,:,None];o[:,w:w+ov]=S[:,w:]*(1-f)+B*f
Image.fromarray(np.clip(o,0,255).astype('u1')).save('photo-steamboat-wide.jpg',quality=92);print('done',o.shape)
