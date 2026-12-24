# Wind field for the moving wind (RULE-9.md): <mountain>-flow.png, eight WindNinja runs (wind from N, NE, ... NW, top to bottom) on the page's crop.
# Red = eastward, green = southward part, as a share of the wind on top (mean speed of the highest 5% of the ground, averaged over the runs), 128 = 0, 50 steps per 1.0.
# python3 flow.py <folder of runs, %s = mountain> <mountain...>, e.g. /tmp/w/of/o/%s-100000 (slower solver) or /tmp/w/wn/o/p-%s (fast)
import sys,json,os,numpy as np;sys.path.insert(0,'/tmp/w/wn')
from scipy.ndimage import map_coordinates
from PIL import Image
import tifffile
from snow import field
Q=50;K=.48   # the runs blow too hard below the top: full share at the top's height, falling evenly to K by 150 m below (RULE-9.md, last result)
for n in sys.argv[2:]:
    X0,Y0,nx,ny,_=json.load(open('meta.json'))[n];z=tifffile.imread(n+'-dem.tif').astype('f4');x0,y0,x1,y1,_=json.load(open('box.json'))[n]
    F=[field(sys.argv[1]%n,str(float(a))) for a in range(0,360,45)];H=F[0][3];c=H['cellsize'];N=F[0][0].shape[0]
    at=lambda q,X,Y:map_coordinates(q,[(H['yllcorner']+N*c-Y)/c-.5,(X-H['xllcorner'])/c-.5],order=1,mode='nearest')
    j,i=np.nonzero(z>=np.quantile(z,.95));T=[float(np.hypot(at(f[1],X0+(i+.5)*10,Y0-(j+.5)*10),at(f[2],X0+(i+.5)*10,Y0-(j+.5)*10)).mean()) for f in F];s=np.mean(T)
    w,h=round((x1-x0)/40),round((y1-y0)/40);X,Y=np.meshgrid(x0+(np.arange(w)+.5)*(x1-x0)/w,y1-(np.arange(h)+.5)*(y1-y0)/h);o=np.full((8*h,w,3),128,'u1');e=map_coordinates(z,[(Y0-Y)/10-.5,(X-X0)/10-.5],order=1,mode='nearest');r=np.interp(z[j,i].mean()-e,[0,150],[1,K])
    for k,f in enumerate(F):
        for ch,q in((0,f[1]),(1,-f[2])):o[k*h:(k+1)*h,:,ch]=np.clip(np.round(at(q,X,Y)/s*r*Q+128),0,255)
    Image.fromarray(o).save(f'site/{n}-flow.png');sp=np.hypot(o[...,0]-128.,o[...,1]-128.)/Q
    print(n,(w,h),os.path.getsize(f'site/{n}-flow.png')//1000,'KB, top by run',[round(t/s,2) for t in T],'share 5th/50th/95th/max',[round(float(q),2) for q in(*np.quantile(sp,[.05,.5,.95]),sp.max())],flush=True)
