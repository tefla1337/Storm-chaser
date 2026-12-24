# Trees beside each run from the laser scans (RULE-12.md, reading as RULE-8.md). -> ts/<map>-f.json
import sys,json,numpy as np,scipy.ndimage as nd
sys.argv=[sys.argv[0]]+sys.argv[1:];src=open('/root/w/sm/make/lined.py').read()
from matplotlib.path import Path
STEP=20;COVER=.25;DISK=[(dx,dy) for dx in range(-60,61,10) for dy in range(-60,61,10) if dx*dx+dy*dy<=3600]
exec(src[src.index('def share('):src.index("if __name__")].replace('/ 10)','/ 5)'))
D=json.load(open('/root/w/sm/maps/data.json'))
yy,xx=np.mgrid[-15:16,-15:16];K=(xx**2+yy**2<=225).astype('f4');K/=K.sum()
from scipy.signal import fftconvolve
for n in sys.argv[1:]:
    t=(np.load(f'/root/w/all/{n}-can.npy')>=3).astype('f4');cv=np.clip(fftconvolve(t,K,mode='same'),0,1)[2::5,2::5];g={}
    for r in D[n]['runs']:
        if len(r)>4 and r[4]:g[r[0]]=share(r[1],cv,0,0)
    A={}
    for a in D[n]['areas']:
        h,c=np.sum([g[r] for r in a['r'] if r in g],axis=0);A[a['n']]=[round(float(h/max(c,1)),2),a['f']]
    json.dump({'r':{k:round(h/max(c,1),2) for k,(h,c) in g.items()},'a':A},open(f'/root/w/ts/{n}-f.json','w'));print(n,A)
