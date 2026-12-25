import sys,json,os,math,numpy as np,scipy.ndimage as nd,rasterio
from PIL import Image
SM=os.environ.get('SM','/root/w/sm/');BG=os.environ.get('BG','/root/w/bg/');V=SM+'maps/';T=1536;M=120
SCR=dict(copper='light10',winterpark='light10',highlands='light9d',snowmass='light9d',steamboat='light9d')
TL=lambda m:{(q[0],q[1]):q for q in json.load(open(f'{V}{m}-tiles.json'))['t']}
R0=os.environ.get('R0','/root/w/')   # holds s2/, osmb/, all/ (project files, winter-ground/work and scripts/osmb) and sm/maps
def cut(q,x0,y0,x1,y1,k=1):return np.asarray(q[np.ix_(np.clip(np.arange(y0//k,y1//k),0,q.shape[0]-1),np.clip(np.arange(x0//k,x1//k),0,q.shape[1]-1))])
def ns(m):
    # the live snow rule of this mountain, taken from the script that drew it (make/look on storm-maps)
    from PIL import ImageDraw
    s=open(SM+f'make/look/{SCR.get(m,"light9")}.py').read();d=dict(np=np,nd=nd,math=math,m=m,json=json,os=os,Image=Image,ImageDraw=ImageDraw,R0=R0,cut=cut);p=R0+f'all/{m}-z.npy';d['z']=np.load(p,mmap_mode='r') if os.path.exists(p) else None
    exec(s[s.index('DEEP=dict'):s.index('def debush')],d);exec(s[s.index('def debush'):s.index("L=open(R0+'src/lit2.py')")],d)
    if 'SF=R0' in s:
        assert os.path.exists(R0+f's2/{m}-snow.npy'),'no winter cover for '+m
        exec(s[s.index('SF=R0'):s.index('def one(')],d)
    return d
def bare(m,i,j):
    f=f'{BG}{m}-{i}_{j}.tif'
    if not os.path.exists(f):return None
    with rasterio.open(f) as r:return (r.read(1)*r.scales[0]+r.offsets[0]).astype('f4')
def ground(m,i,j):
    c=bare(m,i,j);h,w=c.shape;o=np.full((h+2*M,w+2*M),np.nan,'f4');o[M:-M,M:-M]=c
    for a in(-1,0,1):
        for b in(-1,0,1):
            if (a,b)==(0,0):continue
            q=bare(m,i+a,j+b)
            if q is None or (a>0 and w<T) or (b>0 and h<T):continue
            X=M+a*T;Y=M+b*T;x0,x1=max(0,X),min(o.shape[1],X+q.shape[1]);y0,y1=max(0,Y),min(o.shape[0],Y+q.shape[0])
            if x1>x0 and y1>y0:o[y0:y1,x0:x1]=q[y0-Y:y1-Y,x0-X:x1-X]
    n=np.isnan(o)
    if n.any():ix=nd.distance_transform_edt(n,return_distances=False,return_indices=True);o=o[tuple(ix)]
    return o
def live(m,q):
    a=np.asarray(Image.open(f'{V}{m}-t{q[0]}_{q[1]}-h.png')).astype('f8');return ((a[...,0]*256+a[...,1])*.02+q[4]).astype('f4')
def surf(m,i,j,q,d=None):
    # snow surface at 0.5 m, corners of cells: returns fine (h*2+1,w*2+1) and live 2 m heights
    d=d or ns(m);g=ground(m,i,j);X0,Y0=i*768-60,j*768-60;w,h=q[2],q[3]
    B=(X0,Y0,X0+w+120,Y0+h+120)
    if m in('highlands','snowmass') and d['z'] is not None:g=d['debush'](g,*B)[0]
    SN=d['snow'](g,d['deep'](g),d['built'](g,*B) if d['built'].__code__.co_argcount==5 else d['built'](*B))
    if 'thin' in d:
        BR=d['thin'](*B)
        if BR is not None:SN=SN*(1-np.clip(1.6*BR,0,.75))
    f=g+SN;L=live(m,q)
    k4=nd.uniform_filter(f,4,origin=0);mine=k4[M:M+h*2+1:4,M:M+w*2+1:4]
    k2=nd.uniform_filter(f,2,origin=0)[M:M+h*2+1,M:M+w*2+1]   # corner heights every 0.5 m, mean of the 4 cells around
    return g,k2,mine,L
def up(a,k):
    h,w=a.shape;y=np.arange((h-1)*k+1)/k;x=np.arange((w-1)*k+1)/k;return nd.map_coordinates(a,np.meshgrid(y,x,indexing='ij'),order=1,mode='nearest').astype('f4')
