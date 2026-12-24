import sys,numpy as np;sys.path[:0]=['/tmp/w/wn','/tmp/w','/mnt/project-files/wind-loading/terrain-v-mix']
import scipy.ndimage as nd,score4,prep2,os,datetime as dt;from scipy.stats import rankdata
os.chdir('/tmp/w')
n='breck';d=dict(np.load(f'ext-{n}.npz'));prep2.g=float(d['cell']);z=d['elev'];at,shift=prep2.terrain(z);w=score4.weights(n);T=sum(w[i]*at(i*10) for i in range(36) if w[i]>0);print('cell',prep2.g,'terrain rule max diff',abs(T-d['rot0']).max())
gy,gx=np.gradient(z,prep2.g,prep2.g);s=prep2.sunmap(z,np.degrees(np.arctan(np.hypot(gx,gy))),np.degrees(np.arctan2(-gx,gy))%360,shift,dt.date(2019,4,18),39.5);print('sun max diff',abs(s-d['sun']).max(),d['sun'].max())
# 2019, seen data: H and N
import score;G=score.grid('aso2019.tif');out=[]
for n in('copper','breck','abasin'):
    d=dict(np.load(f'ext-{n}.npz'));g=float(d['cell']);z=d['elev'];H=nd.gaussian_filter(z.astype('f4'),100/g);H=H-z;ok=d['ok'];N=H/H[ok].std()/2+d['rot0']/d['rot0'][ok].std()/2;c=np.load(f'cells-{n}.npz');r=[]
    for Q in(H,N):
        m={**d,**{f'rot{a}':Q for a in range(0,360,45)}};pm={f'rot{a}':Q[440:715,120:620] for a in range(0,360,45)};score.Z=lambda f,m=m,pm=pm:m if f.startswith('ext') else pm if f.startswith('pred') else np.load(f)
        o=score.cells(n,main=n=='copper',G=G);k=(o['ok']>=.5)&o['full']&np.isfinite(o['y']);r.append(score.pr(o[0][k],o['y'][k],[o[v][k] for v in('elev','slope','sun')]))
    print(n,'H N after sun',np.round(r,3));out.append(r)
print('mean',np.mean(out,0).round(3))
