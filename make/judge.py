import json,numpy as np,tifffile,lined
from lined import *
D=json.load(open('site/data.json'));K='copper winterpark abasin steamboat snowmass highlands altabird jackson'.split();out=[]
for m in K:
    M=D[m];X0,Y0=META[m][:2];b=BOX[m];t=tifffile.imread(m+'-tcc.tif').astype('f4');t[t>100]=0;avg=np.load(m+'-g.npz')['can'];pt=np.load(m+'-pt.npy');k=M['w']/pt.shape[1]
    # photo grid resampled to 5 m-style lookups through a tiny wrapper
    class G:  # share() indexes [row,col] on a 10 m grid; give it the photo at that point
        pass
    got={}
    for r in M['runs']:
        if len(r)>4 and r[4]:
            a=share(r[1],avg,b[0]-X0,Y0-b[3]);w=share(r[1],t,b[0]-X0,Y0-b[3])
            s=10/k;p=share('M'.join(['']+['L'.join(' '.join(str(float(v)*s) for v in q.split()) for q in part.split('L')) for part in r[1].split('M')[1:]]),pt,0,0,scale=s) 
            got[r[0]]=(a,w,p)
    for A in M['areas']:
        v=np.sum([got[r] for r in A['r'] if r in got],axis=0);out.append((m,A['n'],*[x[0]/max(x[1],1) for x in v]))
E=np.array([o[2:] for o in out]);print('avg miss: 100 m avg',abs(E[:,0]-E[:,2]).mean().round(3),'30 m raw',abs(E[:,1]-E[:,2]).mean().round(3),'corr',np.corrcoef(E.T).round(2).tolist())
for o in out:print(o[0][:5],o[1][:32].ljust(32),*['%.2f'%v for v in o[2:]])
