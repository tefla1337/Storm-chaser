# light pictures, heights, bare rock for the East Wall patch, from ew/f.npy (0.5 m). litfine.py <base|cloud|hour>...
import sys,math,json,numpy as np,scipy.ndimage as nd
from PIL import Image
src=open('/root/w/src/lit2.py').read();sys.argv,A=['x','abasin'],sys.argv[1:];exec(src[:src.index("for a in sys.argv[2:]")])
X0,Y0,X1,Y1=2000,960,3120,2560;M=120;PX=(1867,2667)
f=np.load('/root/w/ew/f.npy')[(Y0-M-700)*2:(Y1+M-700)*2,:(X1+M-2000)*2].copy();Hh,Ww=f.shape;c=(slice(M*2,Hh-M*2),slice(0,(X1-X0)*2))
g=nd.gaussian_filter(f,1.0);fy,fx=np.gradient(g,.5);n=np.sqrt(fx*fx+fy*fy+1)
o=np.ones_like(f)
for s,w in((2,.16),(6,.10),(20,.035)):o-=np.clip((nd.gaussian_filter(f,s)-f)*w,-.09,.24)
o=np.clip(o,.5,1.1);C=np.repeat(np.repeat(can[Y0-M:Y1+M,X0:X1+M],2,0),2,1)
up=lambda q:nd.zoom(q[Y0-M:Y1+M,X0:X1+M],2,order=1,grid_mode=True,mode='nearest')
def out(col,name):
    col=1-np.exp(-1.55*col[c]);Image.fromarray((np.clip(col/.93,0,1)*255).astype('u1')).resize(PX,Image.LANCZOS).save(f'/root/w/fp/abasin-ew-lit-{name}.webp',quality=78,method=4)
for a in A:
    if a=='base':
        q=f[c].reshape((Y1-Y0),2,(X1-X0),2).mean((1,3));v=np.round((q-3000)/.02).astype('u2');Image.fromarray(np.dstack([v>>8,v&255,v*0]).astype('u1')).save('/root/w/fp/abasin-ew-h.png')
        gg=nd.gaussian_filter(f,1.6);yy,xx=np.gradient(gg,.5);sl=np.degrees(np.arctan(np.hypot(xx,yy)))[c];t=np.clip((sl-51)/8,0,1);Image.fromarray((t*t*(3-2*t)*255).astype('u1')).resize(PX,Image.LANCZOS).save('/root/w/fp/abasin-ew-rock.webp',quality=80);print('rock share %.3f'%(sl>55).mean());continue
    if a=='cloud':out(np.array([.93,.96,1.],'f4')*np.clip(.92+.55*(o-1),.5,1.03)[...,None]*.98,a);continue
    az,al=sun(float(a)+.5);v=(math.sin(az)*math.cos(al),math.sin(al),-math.cos(az)*math.cos(al));lam=np.clip((-fx*v[0]+v[1]-fy*v[2])/n,0,1)
    wd=np.load(D+'-wide.npy');q=z[:H//10*10,:W//10*10].reshape(H//10,10,W//10,10).mean((1,3));wd[600:600+q.shape[0],600:600+q.shape[1]]=q
    far=sh(wd,wd,10,40,6500,az,al,8)[600:600+q.shape[0],600:600+q.shape[1]];far=np.minimum(nd.zoom(far,10,order=1,grid_mode=True,mode='nearest'),1)
    z2=z[:H//2*2,:W//2*2].reshape(H//2,2,W//2,2).mean((1,3));mid=nd.zoom(sh(z2,z2,2,40,500,az,al,3),2,order=1,grid_mode=True,mode='nearest');far=np.minimum(far,mid[:H,:W])
    near=nd.gaussian_filter(sh(f,f,.5,1,55,az,al,.8),.6);tr=nd.gaussian_filter(sh(f+C,f,.5,1,min(110,32/math.tan(al)),az,al,1.5),1.2)
    warm=np.array([1.02,.93,.80],'f4')*(np.array([1,.93,.82],'f4') if al<.2 else 1);s=lam*up(far)*np.minimum(near,1)*tr;out(sky*o[...,None]+warm*s[...,None],a);print(a,flush=True)
