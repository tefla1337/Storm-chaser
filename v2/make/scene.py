import sys,json,numpy as np
from PIL import Image, ImageFilter
from numba import njit
D=json.load(open('maps/data.json'))
VIEW={'altabird':('S','14'),'jackson':('W','10'),'steamboat':('E','14'),'winterpark':('S','14'),'copper':('S','14'),'abasin':('S','12'),'snowmass':('S','14'),'highlands':('S','10')}
def heights(m,nx,ny):
    q=np.fromfile(f'maps/{m}-h.bin',np.uint8);n=nx*ny
    c=q[:n].astype(np.int32)|(q[n:2*n].astype(np.int32)<<8); s=(c>>1)^-(c&1)
    return np.cumsum(np.cumsum(s.reshape(ny,nx),0),1)&0xffff
def trees(m):
    Q=np.fromfile(f'maps/{m}-tr.bin',np.uint8);n=len(Q)//6
    z=lambda k:(Q[k*n:(k+1)*n].astype(np.int32)|(Q[(k+1)*n:(k+2)*n].astype(np.int32)<<8))
    u=lambda a:np.cumsum((a>>1)^-(a&1))&0xffff
    return u(z(0))/10,u(z(2))/10,z(4)/10
@njit
def ground(H,C,W,Hh,st,ct,x0,base,s,img,dep):
    ny,nx=H.shape
    for px in range(W):
        gx=(px+.5)/W*(nx-1); i=int(gx); fx=gx-i
        if i>nx-2:i=nx-2
        top=Hh
        k=0.0
        while k<ny-1:       # near to far
            r=ny-1-k; j=int(r); 
            if j>ny-2:j=ny-2
            fy=r-j
            h=(H[j,i]*(1-fx)+H[j,i+1]*fx)*(1-fy)+(H[j+1,i]*(1-fx)+H[j+1,i+1]*fx)*fy
            y=base-(k*5*st+h*ct)*s
            yi=int(y)
            if yi<top:
                if yi<0: yi=0
                if k==0.0:
                    top=yi; k+=.25; continue
                cj=int(r/ny*C.shape[0]); ci=int(gx/nx*C.shape[1])
                for y2 in range(yi,top):
                    for c in range(3): img[y2,px,c]=C[cj,ci,c]
                    img[y2,px,3]=255
                    dep[y2,px]=k
                top=yi
            k+=.25
@njit
def plant(tx,tz,th,H,W,Hh,st,ct,base,s,img,dep,xs):
    ny,nx=H.shape
    for t in range(len(tx)):
        gx=tx[t]/5; gy=tz[t]/5
        i=int(gx);j=int(gy)
        if i<0 or j<0 or i>=nx or j>=ny: continue
        k=ny-1-gy
        y0=base-(k*5*st+H[j,i]*ct)*s; x=gx/(nx-1)*W
        hh=max(1.2,th[t]*ct*s*1.15); w=max(.6,hh*.24)
        shade=.75+.4*((t*7919)%100)/100
        for y in range(int(y0-hh),int(y0)+1):
            if y<0 or y>=Hh: continue
            f=(y-(y0-hh))/hh; ww=w*f
            for px in range(int(x-ww),int(x+ww)+1):
                if px<0 or px>=W: continue
                if img[y,px,3]>0 and dep[y,px]<k-3: continue
                lit=1.35 if px<x else .8
                a=.82
                for c in range(3):
                    v=(38,62,66)[c]*shade*lit
                    img[y,px,c]=int(img[y,px,c]*(1-a)+min(255,v)*a) if img[y,px,3]>0 else int(min(255,v))
                img[y,px,3]=255
                dep[y,px]=min(dep[y,px],k)
def make(m,el=17,ex=1.25,W=3200):
    R=D[m];nx,ny=R['nx'],R['ny'];v,t=VIEW[m]
    H=heights(m,nx,ny).astype(np.float64)*R['q']*1.0
    C=np.asarray(Image.open(f'maps/{m}-lit-{t}.webp').convert('RGB'))
    tx,tz,th=trees(m); w,h=R['w'],R['h']
    # rotate so row 0 is far, last row near, col 0 left
    if v=='S': H=H[::-1,::-1];C=C[::-1,::-1];tx,tz=w-tx,h-tz
    elif v=='W': H=np.rot90(H,-1);C=np.rot90(C,-1);tx,tz=h-tz,tx   # looking west: right is north
    elif v=='E': H=np.rot90(H,1);C=np.rot90(C,1);tx,tz=tz,w-tx
    H=np.ascontiguousarray(H);C=np.ascontiguousarray(C)
    ny,nx=H.shape
    print('tr',tx.min(),tx.max(),tz.min(),tz.max(),np.percentile(th,[5,50,95]));print(m,'elev range',H.min(),H.max(),R['lo'],'width km',nx*5/1000, 'trees',len(tx))
    st,ct=np.sin(np.radians(el)),np.cos(np.radians(el))*ex
    s=W/(nx*5)
    kk=(ny-1-np.arange(ny))[:,None]
    top=((kk*5*st+H*ct)*s).max(); Hh=int(top+40); base=Hh
    img=np.zeros((Hh,W,4),np.uint8);dep=np.full((Hh,W),1e9)
    ground(H,C,W,Hh,st,ct,0,base,s,img,dep)
    o=np.argsort(tz)       # far first
    plant(tx[o],tz[o],th[o],H,W,Hh,st,ct,base,s,img,dep,0)
    im=Image.fromarray(img,'RGBA').resize((W//2,Hh//2),Image.LANCZOS)
    im.save(f'scene-{m}.png'); print(im.size)
for m in sys.argv[1:]: make(m)
