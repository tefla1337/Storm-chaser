# close cracks where two neighbouring squares disagree by over 0.3 m at their shared edge: both take the average. stitch.py <map> <maps folder>
import json,sys,os,numpy as np
from PIL import Image
m,V=sys.argv[1:];J=json.load(open(f'{V}/{m}-tiles.json'))['t'];H={};lo={};ch=set()
for q in J:a=np.asarray(Image.open(f'{V}/{m}-t{q[0]}_{q[1]}-h.png')).astype('f8');H[q[0],q[1]]=np.round((a[...,0]*256+a[...,1])*.02+q[4],2);lo[q[0],q[1]]=q[4]
for(i,j) in list(H):
    for o,s,t in(((i+1,j),np.s_[:,-1],np.s_[:,0]),((i,j+1),np.s_[-1],np.s_[0])):
        if o not in H:continue
        x,y=H[i,j][s],H[o][t];k=min(len(x),len(y));u=np.nonzero(abs(x[:k]-y[:k])>.3)[0]
        if len(u):z=np.maximum((x[u]+y[u])/2,max(lo[i,j],lo[o]));x[u]=z;y[u]=z;ch|={(i,j),o};print(m,(i,j),o,len(u),'points joined')
for k in ch:
    v=np.round((H[k]-lo[k])/.02).astype('u2');f=f'{V}/{m}-t{k[0]}_{k[1]}-h.png';os.remove(f);Image.fromarray(np.dstack([v>>8,v&255,v*0]).astype('u1')).save(f)
