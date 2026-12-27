import sys,json,urllib.request,urllib.parse,numpy as np,rasterio
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
from PIL import Image,ImageDraw
from pyproj import Transformer
from near import B,load
def items(m,x,y):
    a,b,c,d,s=B[m];u,v=Transformer.from_crs(s,4326,always_xy=True).transform(a+x,d-y);r=json.load(urllib.request.urlopen(f'https://planetarycomputer.microsoft.com/api/stac/v1/search?collections=naip&bbox={u-1e-4},{v-1e-4},{u+1e-4},{v+1e-4}&limit=8',timeout=60));return [(f['id'],f['assets']['image']['href']) for f in r['features']]
def ncrop(m,x,y,S,px,k=0):
    I=items(m,x,y);id,u=I[k];u=json.load(urllib.request.urlopen('https://planetarycomputer.microsoft.com/api/sas/v1/sign?href='+urllib.parse.quote(u),timeout=60))['href'];a,b,c,d,s=B[m];O=np.zeros((3,px,px),'u1')
    with rasterio.open(u) as f:
        for q in range(3):reproject(rasterio.band(f,q+1),O[q],dst_transform=from_origin(a+x-S/2,d-y+S/2,S/px,S/px),dst_crs=f'EPSG:{s}',resampling=Resampling.cubic)
    return id,Image.fromarray(O.transpose(1,2,0))
if __name__=='__main__':
    T=[a.split(',') for a in sys.argv[2:]];px=640;I=Image.new('RGB',(px*3,px*-(-len(T)//3)))
    for k,t in enumerate(T):
        m,x,y,S=t[0],*map(float,t[1:4]);id,A=ncrop(m,x,y,S,px,int(t[4]) if len(t)>4 else 0);d=ImageDraw.Draw(A);g=10 if S>45 else 5
        for v in np.arange((x-S/2)//g*g+g,x+S/2,g):X=(v-x+S/2)*px/S;d.line([(X,0),(X,px)],fill=(170,170,60));d.text((X+1,1),str(int(v)),fill='yellow')
        for v in np.arange((y-S/2)//g*g+g,y+S/2,g):Y=(v-y+S/2)*px/S;d.line([(0,Y),(px,Y)],fill=(170,170,60));d.text((1,Y),str(int(v)),fill='yellow')
        for _,_,_,P in load(m):
            if P.distance(__import__('shapely').Point(x,y))<S:
                for G in getattr(P,'geoms',[P]):d.line([((u-x+S/2)*px/S,(v-y+S/2)*px/S) for u,v in G.exterior.coords],fill=(255,40,40))
        d.text((5,px-14),id,fill='red');I.paste(A,(k%3*px,k//3*px))
    I.save(sys.argv[1],quality=90)
