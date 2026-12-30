# the snow the bushes hold, as a shape (pillow), and its outline from a camera (silh). OBS: the outline read off the photo, 1242 by 1615
from fit import *
# ground near the pin: 0.25 m copy, x 1312..1346, y 3776..3812
gx=np.arange(1310,1348,.25);gy=np.arange(3772,3814,.25);GX,GY=np.meshgrid(gx,gy)
def ground(H_):return nd.gaussian_filter(z(GX,GY,H_),2)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
dgy,dgx=None,None
def pillow(G,p,wob=True):
    # p: lip centre x,y; height at the lip over the slope (m); heading of the jump; top's tilt down (deg); face (deg); half width near/far; roundness
    x0,y0,h,hd,top,face,wn,wf,kr=p;a=np.radians(hd);dx,dy=np.sin(a),-np.cos(a)
    s=(GX-x0)*dx+(GY-y0)*dy;c=(GX-x0)*(-dy)+(GY-y0)*dx   # c>0: skier's right
    g0=nd.map_coordinates(G,[[ (y0-gy[0])*4],[(x0-gx[0])*4]],order=1)[0]
    # the lip bows: it falls back toward the sides
    sb=s+.16*c*c/ (np.where(c>0,wn,wf)/2)
    if wob:sb=sb+.22*np.sin(c*2.1+.6)+.12*np.sin(c*4.3+2)
    T=g0+h-np.tan(np.radians(top))*s-.05*c*c*0
    if wob:T=T+.10*np.sin(c*2.6+1)*np.cos(s*1.7)+.07*np.sin(s*2.9+c*1.3)
    F=g0+h-np.tan(np.radians(face))*sb
    d=np.where(c>0,wn-c,wf+c);D=nd.gaussian_filter(G,1)+h*1.25*0+np.tan(np.radians(60))*d   # the sides
    R=smin(smin(T,F,kr),D,.75)
    return smax(R,G,.35)
def silh(c,S,us):   # rows where snow first shows (from the top), and depth, with the pillow's ground close by and the map farther out
    o,Rr,U,F,f=c;vs=np.arange(560,1000,9.);r=np.arange(5,26,.2);out=[]
    for u in us:
        D=F[None]+((u-W/2)/f)*Rr[None]-((vs-Hh/2)/f)[:,None]*U[None];hd=np.hypot(D[:,0],D[:,1]);D=D/hd[:,None]
        X=o[0]+D[:,0:1]*r;Y=o[1]+D[:,1:2]*r;Zr=o[2]+D[:,2:3]*r
        j=(Y-gy[0])*4;i=(X-gx[0])*4;inn=(i>0)&(j>0)&(i<len(gx)-1)&(j<len(gy)-1)
        g=np.where(inn,nd.map_coordinates(S,[j.ravel(),i.ravel()],order=1,mode='nearest').reshape(X.shape),z(X,Y))
        hit=(Zr<g).any(1);k=np.argmax(hit) if hit.any() else len(vs)-1;m=(Zr-g).min(1);out.append(vs[k] if k==0 or not hit.any() else vs[k-1]+9*m[k-1]/(m[k-1]-m[k]+1e-9))
    return np.array(out)
OBS=[(10,605),(80,606),(160,620),(240,632),(300,632),(345,680),(385,740),(420,800),(450,860),(480,898),(540,922),(620,938),(750,975)]
