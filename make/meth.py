# Pictures for the "How it works" section: one slope (Highland Bowl, west wind) through each step.
import json,sys,base64,numpy as np;sys.path.insert(0,'/tmp/w/wn')
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates,gaussian_filter
from snow import field,drift
n='highlands';m=json.load(open('site/data.json'))[n];AR=m['areas'];b=json.load(open('box.json'))[n];print(b,m['w'],m['h'],[(a['n'],a['x'],a['y']) for a in AR])
X0,Y0,nx,ny,Z=json.load(open('meta.json'))[n]
cx0,cy0,cw,ch=[int(v) for v in sys.argv[1:5]] # crop, meters from the map's top left corner
z=np.load(n+'-z2.npy');S=1200/cw;W,H=1200,round(ch*S);jj,ii=np.mgrid[0:H,0:W].astype('f4');E=cx0+(ii+.5)/S;N=cy0+(jj+.5)/S # meters
h=map_coordinates(gaussian_filter(z,.6),[N/2-.5,E/2-.5],order=1,mode='nearest');gy,gx=np.gradient(h,1/S)
l=np.sqrt(gx*gx+gy*gy+1);sun=np.array([-.55,.62,-.56]);sun/=np.linalg.norm(sun);L=np.clip((-gx*sun[0]+sun[1]-gy*sun[2])/l,0,1);L=np.clip(.2+.68*L+.9*(L-gaussian_filter(L,16)),.05,1)
base=(np.array([38,58,82])*(1-L[...,None])+np.array([250,252,255])*L[...,None])
sv=lambda a,f:Image.fromarray(np.clip(a,0,255).astype('u1')).save('site/'+f,quality=80)
g=base.copy();lev=np.floor(h*3.2808/100);e=(lev!=np.roll(lev,1,0))|(lev!=np.roll(lev,1,1));e[0]=e[:,0]=0;g[e]=g[e]*.55+np.array([20,70,60])*.45;sv(g,'m1.jpg');sv(base*.62,'m2.jpg')
v,u,w,A=field(f'/tmp/w/wn/o/p-{n}','270.0');c=A['cellsize'];top=map_coordinates(v,[np.zeros(1),np.zeros(1)]);
X=b[0]+E;Y=b[3]-N;R=(A['yllcorner']+v.shape[0]*c-Y)/c-.5;C=(X-A['xllcorner'])/c-.5;up=lambda q:map_coordinates(q,[R,C],order=1,mode='nearest')
zz=__import__('tifffile').imread(n+'-dem.tif').astype('f4');J,I=np.meshgrid((A['yllcorner']+v.shape[0]*c-(Y0-(np.arange(ny)+.5)*10))/c-.5,(X0+(np.arange(nx)+.5)*10-A['xllcorner'])/c-.5,indexing='ij')
f=10/map_coordinates(v,[J,I],order=1,mode='nearest')[zz>=np.quantile(zz,.95)].mean();print('speed m/s in crop',np.percentile(up(v*f),[2,50,98]))
D=up(drift(v*f,u,w,c)[0]);D=np.tanh(D/np.quantile(abs(D),.9));t=np.abs(D)[...,None]*.8;col=np.where(D[...,None]>0,np.array([38,98,226]),np.array([232,120,40]));sv(base*(1-t)+col*t*(.45+.55*L[...,None]),'m3.jpg')
def over(img,sx,sy,sw,sh): # sprite tile covering the whole map box
    q=img.crop((sx,sy,sx+sw,sy+sh)).convert('RGBA');k=sw/m['w'];return np.array(q.resize((W,H),Image.BILINEAR,box=(cx0*k,cy0*k,(cx0+cw)*k,(cy0+ch)*k))).astype('f4')
w4=Image.open(f'site/{n}-wind.png').convert('RGBA');o=over(w4,0,6*(w4.height//8),w4.width,w4.height//8);t=o[...,3:]/255;g=base*(1-t)+o[...,:3]*t*(.45+.55*L[...,None])
im=Image.fromarray(np.clip(g,0,255).astype('u1'));d=ImageDraw.Draw(im)
for r in m['runs']:
    for p in r[1].split('M')[1:]:
        P=[tuple(float(q) for q in x.replace('Z','').split(' ')) for x in p.split('L')];d.line([((x-cx0)*S,(y-cy0)*S) for x,y in P],fill=(20,40,60),width=2)
im.save('site/m4.jpg',quality=80)
s5=Image.open(f'site/{n}-sun.png').convert('RGBA');hh=s5.height//40;F=[]
for k in range(1,10):
    o=over(s5,0,(10+k)*hh,s5.width,hh);t=o[...,3:]/255;F.append(np.clip(base*(1-t)+o[...,:3]*t*(.5+.5*L[...,None]),0,255).astype('u1')[::2,::2])
Image.fromarray(np.vstack(F)).save('site/m5.jpg',quality=74)
gw=64;gh=round(gw*ch/cw);yy,xx=np.mgrid[0:gh,0:gw];R2=(yy+.5)*H/gh-.5;C2=(xx+.5)*W/gw-.5;q=lambda a:np.round(np.clip(map_coordinates(up(a*f),[R2,C2],order=1)*5,-127,127)).astype('i1')
json.dump(dict(w=gw,h=gh,u=base64.b64encode(q(u).tobytes()).decode(),v=base64.b64encode(q(-w).tobytes()).decode()),open('wind-grid.json','w'))
import os;print({k:os.path.getsize('site/'+k)//1000 for k in('m1.jpg','m2.jpg','m3.jpg','m4.jpg','m5.jpg')},os.path.getsize('wind-grid.json'))
a=[Image.open(f'site/m{i}.jpg').resize((600,round(H/2))) for i in(1,2,3,4)];s=Image.new('RGB',(1200,a[0].height*3));[s.paste(x,(600*(i%2),a[0].height*(i//2))) for i,x in enumerate(a)];x=Image.open('site/m5.jpg');s.paste(x.crop((0,0,600,H//2)),(0,2*(H//2)));s.paste(x.crop((0,6*(H//2),600,7*(H//2))),(600,2*(H//2)));s.save('ms.png')
