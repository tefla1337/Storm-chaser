# Page wind score = average of the terrain rule and the WindNinja drift score (RULE-4.md, candidate B), rescaled to the old spread on open ground.
import sys,json,os,shutil,math,pickle,numpy as np;sys.path.insert(0,'/tmp/w/wn')
from scipy.ndimage import map_coordinates
from PIL import Image,ImageDraw
import tifffile
from snow import field,drift
K='N NE E SE S SW W NW'.split()
for n in sys.argv[1:]:
    X0,Y0,nx,ny,Z=json.load(open('meta.json'))[n];z=tifffile.imread(n+'-dem.tif').astype('f4')
    if not os.path.exists(n+'-g-old.npz'):shutil.copy(n+'-g.npz',n+'-g-old.npz');shutil.copy(n+'-runs.json',n+'-runs-old.json')
    g=dict(np.load(n+'-g-old.npz'));gy,gx=np.gradient(z,10.);SL=np.degrees(np.arctan(np.hypot(gx,gy)));ok=(g['can']<20)&(SL>=10)&(SL<=45);ok[:40]=ok[-40:]=0;ok[:,:40]=ok[:,-40:]=0;A={}
    for i,k in enumerate(K):
        v,u,w,H=field(f'/tmp/w/wn/o/p-{n}',str(45.0*i));c=H['cellsize'];X=X0+(np.arange(nx)+.5)*10;Y=Y0-(np.arange(ny)+.5)*10
        jj,ii=np.meshgrid((H['yllcorner']+v.shape[0]*c-Y)/c-.5,(X-H['xllcorner'])/c-.5,indexing='ij');up=lambda q:map_coordinates(q,[jj,ii],order=1,mode='nearest')
        s=v*10/up(v)[z>=np.quantile(z,.95)].mean();D=up(drift(s,u,w,c)[0]);A[k]=np.tanh(D/np.quantile(abs(D[ok]),.9))
    st=lambda q:np.std(np.concatenate([q(k)[ok] for k in K]));sa=st(lambda k:A[k]);sc=st(lambda k:g['w'+k]);B={k:A[k]/sa/2+g['w'+k]/sc/2 for k in K};f=sc/st(lambda k:B[k])
    for k in K:g['w'+k]=np.clip(B[k]*f,-1,1).astype('f4')
    np.savez_compressed(n+'-g.npz',**g);runs=pickle.load(open(n+'-osm.pkl','rb'))[0];O=json.load(open(n+'-runs-old.json'))
    for o in O:
        im=Image.new('L',(nx,ny));d=ImageDraw.Draw(im)
        for q,cl,_ in runs[o['run']]:
            if cl:d.polygon(q,fill=1)
            d.line(q,fill=1,width=4)
        m=np.array(im)>0;o.update({'w'+k:round(float(g['w'+k][m].mean()),2) for k in K})
    json.dump(O,open(n+'-runs.json','w'));print(n,'corr old vs new',{k:round(float(np.corrcoef(g['w'+k][ok],np.load(n+'-g-old.npz')['w'+k][ok])[0,1]),2) for k in('S','W','NW')},flush=True)
