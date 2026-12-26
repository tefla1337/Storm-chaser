# per map: rock acres and heights by state against live. cmpdepth.py <map>:<state>...
import sys,json,numpy as np,os
from PIL import Image
S='/root/w/sm/maps/'
def H(p,lo):a=np.asarray(Image.open(p)).astype('f8');return (a[...,0]*256+a[...,1])*.02+lo
def ac(p):return (np.asarray(Image.open(p).convert('L'))>127).sum()*.25/4046.9 if os.path.exists(p) else 0
for a in sys.argv[1:]:
    m,v=a.split(':');F=f'/root/w/dd/{m}-{v}/';d=[];r=[0,0];mx=[]
    for q in json.load(open(S+m+'-tiles.json'))['t']:
        k=f'{m}-t{q[0]}_{q[1]}-';x=json.load(open(F+k+'x.json'));e=H(F+k+'h.png',x['lo'])-H(S+k+'h.png',q[4]);d.append(e[::4,::4].ravel());mx.append((float(abs(e-np.median(e)).max()),q[:2]));r[0]+=ac(S+k+'rock.webp');r[1]+=ac(F+k+'rock.webp')
    d=np.concatenate(d);print(m,v,'minus live m: p1 %.2f p50 %.2f p99 %.2f'%tuple(np.percentile(d,[1,50,99])),'worst',sorted(mx,reverse=True)[:2],'rock acres live %.0f here %.0f'%tuple(r))
