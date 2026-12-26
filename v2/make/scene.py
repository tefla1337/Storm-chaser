"""Draws the mountain pictures (assets/scene-*.webp) from the storm maps' own heights and trees, painted like a trail map: sun from the upper left of
the view on every mountain, blue shade, green trees, bare rock where it is too steep to hold snow, haze with distance, and a sky.
Run in a folder that has maps/ (see README.md):  python3 scene.py highlands jackson ...  -> scene-<name>.webp, 1600 wide"""
import sys,json,numpy as np
from PIL import Image, ImageFilter
from numba import njit
D=json.load(open('maps/data.json'))
# where we look (S: standing north of it, looking south), the height angle, how much of the width to keep, and the part of the height, from the top of the ridge
VIEW={'altabird':('S',17,(.30,1),.83),'jackson':('W',17,(0,1),.9),'steamboat':('E',17,(.05,1),.86),'winterpark':('S',17,(0,1),.88),
      'copper':('S',17,(.02,1),.9),'abasin':('S',17,(.04,.9),.8),'snowmass':('S',17,(0,1),.9),'highlands':('W',17,(0,.72),.93)}
SKY=((46,116,190),(196,224,244))
SUN,SHADE,ROCK=(255,250,240),(112,146,196),(122,112,108)
def heights(m,nx,ny):
    q=np.fromfile(f'maps/{m}-h.bin',np.uint8);n=nx*ny
    c=q[:n].astype(np.int32)|(q[n:2*n].astype(np.int32)<<8); s=(c>>1)^-(c&1)
    return np.cumsum(np.cumsum(s.reshape(ny,nx),0),1)&0xffff
def trees(m):
    Q=np.fromfile(f'maps/{m}-tr.bin',np.uint8);n=len(Q)//6
    z=lambda k:(Q[k*n:(k+1)*n].astype(np.int32)|(Q[(k+1)*n:(k+2)*n].astype(np.int32)<<8))
    u=lambda a:np.cumsum((a>>1)^-(a&1))&0xffff
    return u(z(0))/10,u(z(2))/10,z(4)/10
def paint(H):
    """The ground's own color at each 5 m cell, light from the upper left and a little toward us."""
    gy,gx=np.gradient(H,5.0)            # row 0 is far, so +y comes toward us
    n=np.stack([-gx,-gy,np.ones_like(H)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    L=np.array([-.62,.30,.72]); L/=np.linalg.norm(L)
    lit=np.clip((n@L-.18)/.72,0,1)[...,None]
    lit=lit*lit*(3-2*lit)
    c=np.array(SHADE)*(1-lit)+np.array(SUN)*lit
    steep=np.degrees(np.arccos(np.clip(n[...,2],0,1)))
    rock=np.clip((steep-47)/9,0,1)[...,None]*.75
    c=c*(1-rock)+np.array(ROCK)*(.55+.75*lit)*rock
    return np.clip(c,0,255).astype(np.uint8)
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
                a=.82
                for c in range(3):
                    v=((104,148,104) if px<x-ww*.15 else (30,74,72))[c]*shade
                    img[y,px,c]=int(img[y,px,c]*(1-a)+min(255,v)*a) if img[y,px,3]>0 else int(min(255,v))
                img[y,px,3]=255
                dep[y,px]=min(dep[y,px],k)
def make(m,ex=1.25,W=3200):
    R=D[m];nx,ny=R['nx'],R['ny'];v,el,(x0,x1),keep=VIEW[m]
    H=heights(m,nx,ny).astype(np.float64)*R['q']*1.0
    tx,tz,th=trees(m); w,h=R['w'],R['h']
    # rotate so row 0 is far, last row near, col 0 left
    if v=='S': H=H[::-1,::-1];tx,tz=w-tx,h-tz
    elif v=='W': H=np.rot90(H,-1);tx,tz=h-tz,tx   # looking west: right is north
    elif v=='E': H=np.rot90(H,1);tx,tz=tz,w-tx
    a,b=int(x0*H.shape[1]),int(x1*H.shape[1]); H=np.ascontiguousarray(H[:,a:b]); on=(tx>a*5)&(tx<b*5); tx,tz,th=tx[on]-a*5,tz[on],th[on]
    C=np.ascontiguousarray(paint(H)); ny,nx=H.shape
    st,ct=np.sin(np.radians(el)),np.cos(np.radians(el))*ex
    s=W/(nx*5)
    kk=(ny-1-np.arange(ny))[:,None]
    top=((kk*5*st+H*ct)*s).max(); Hh=int(top+40); base=Hh
    img=np.zeros((Hh,W,4),np.uint8);dep=np.full((Hh,W),1e9)
    ground(H,C,W,Hh,st,ct,0,base,s,img,dep)
    o=np.argsort(tz)       # far first
    plant(tx[o],tz[o],th[o],H,W,Hh,st,ct,base,s,img,dep,0)
    # haze with distance, then the sky behind
    far=np.clip(dep/ny,0,1)[...,None]; on=img[...,3:]/255.
    rgb=img[...,:3]*(1-.30*far**1.4)+np.array(SKY[1])*.30*far**1.4
    H2=int(Hh*keep); air=int(W*.05)
    out=np.zeros((H2+air,W,3)); f=np.linspace(0,1,H2+air)[:,None,None]
    sky=np.array(SKY[0])*(1-np.clip(f*2.2,0,1))+np.array(SKY[1])*np.clip(f*2.2,0,1)
    out[:]=sky; out[air:]=out[air:]*(1-on[:H2])+rgb[:H2]*on[:H2]
    im=Image.fromarray(np.clip(out,0,255).astype(np.uint8)).resize((W//2,(H2+air)//2),Image.LANCZOS)
    im.save(f'scene-{m}.webp',quality=82,method=6); print(m,im.size)
for m in sys.argv[1:]: make(m)
