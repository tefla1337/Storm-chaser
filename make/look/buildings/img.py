# picture of a spot from Esri's newest imagery, north up, in map metres. crop(m,x0,y0,x1,y1,res)
import io,math,json,sys,os,urllib.request,urllib.parse,concurrent.futures as cf,numpy as np
from PIL import Image
from pyproj import Transformer
from near import B
C='tilecache';os.makedirs(C,exist_ok=True)
def tile(z,x,y,wb=12718):
    f=f'{C}/{wb}_{z}_{x}_{y}.jpg'
    if not os.path.exists(f):
        try:b=urllib.request.urlopen(urllib.request.Request(f'https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/{wb}/{z}/{y}/{x}',headers={'User-Agent':'map-build'}),timeout=40).read()
        except Exception as e:b=b''
        open(f,'wb').write(b)
    try:return Image.open(f).convert('RGB')
    except Exception:return Image.new('RGB',(256,256),(255,0,255))
def crop(m,x0,y0,x1,y1,res=.25,z=19,wb=12718):
    a,b,c,d,s=B[m];T=Transformer.from_crs(s,3857,always_xy=True);w,h=int((x1-x0)/res),int((y1-y0)/res)
    X,Y=np.meshgrid(x0+(np.arange(w)+.5)*res,y0+(np.arange(h)+.5)*res);U,V=T.transform(a+X,d-Y);R=20037508.342789244;k=2**z*256/(2*R)
    px=(U+R)*k;py=(R-V)*k;i0,j0,i1,j1=int(px.min()//256),int(py.min()//256),int(px.max()//256),int(py.max()//256);A=np.zeros(((j1-j0+1)*256,(i1-i0+1)*256,3),'u1')
    with cf.ThreadPoolExecutor(8) as p:
        for (i,j),t in zip([(i,j) for i in range(i0,i1+1) for j in range(j0,j1+1)],p.map(lambda q:tile(z,q[0],q[1],wb),[(i,j) for i in range(i0,i1+1) for j in range(j0,j1+1)])):A[(j-j0)*256:(j-j0+1)*256,(i-i0)*256:(i-i0+1)*256]=np.asarray(t)
    return A[(py-j0*256).astype(int),(px-i0*256).astype(int)]
def date(m,x,y):
    a,b,c,d,s=B[m];u,v=Transformer.from_crs(s,3857,always_xy=True).transform(a+x,d-y)
    q=urllib.parse.urlencode(dict(f='json',geometry=f'{u},{v}',geometryType='esriGeometryPoint',sr=3857,layers='all',tolerance=1,mapExtent=f'{u-50},{v-50},{u+50},{v+50}',imageDisplay='600,600,96',returnGeometry='false'))
    J=json.load(urllib.request.urlopen('https://services.arcgisonline.com/arcgis/rest/services/World_Imagery/MapServer/identify?'+q,timeout=40));return [(r['attributes'].get('DATE (YYYYMMDD)'),r['attributes'].get('RESOLUTION (M)'),r['attributes'].get('SOURCE_INFO') or r['attributes'].get('DESCRIPTION')) for r in J.get('results',[])][:3]
