# where a named chute's straight line crosses a cliff, find the gentlest way through close beside it. route.py <map> <widest move m> <run name>... : prints, and writes runs/<map>-routed.json {run index: new path}
import sys,json,numpy as np,scipy.ndimage as nd
from skimage.graph import MCP_Geometric
m,cap=sys.argv[1],float(sys.argv[2]);R=json.load(open('/root/w/sm/maps/data.json'))[m]['runs'];g=np.load(f'/tmp/r5-{m}.npz')['g']
gy,gx=np.gradient(nd.gaussian_filter(g,.8));s=np.degrees(np.arctan(np.hypot(gx,gy)));O={}
for n,r in enumerate(R):
    if r[0] not in sys.argv[3:]:continue
    P=np.array([[float(v) for v in t.split()] for t in r[1][1:].split('L')]);k=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];t=np.arange(0,k[-1],1.);D=np.c_[np.interp(t,k,P[:,0]),np.interp(t,k,P[:,1])];D=np.r_[D,P[-1:]]
    x0,y0=(D.min(0)-60).astype(int);x1,y1=(D.max(0)+60).astype(int);S=s[y0:y1,x0:x1];M=np.ones(S.shape,bool);q=np.round(D-[x0,y0]).astype(int);M[q[:,1],q[:,0]]=0;d=nd.distance_transform_edt(M)
    c=1+(np.clip(S-40,0,None)/5)**2+(d/cap)**4*2+np.clip(nd.gaussian_filter(g,2)-nd.gaussian_filter(g,8),-1.5,3)[y0:y1,x0:x1].clip(0)*1.5
    f=MCP_Geometric(c);f.find_costs([tuple(q[0][::-1])]);w=np.array(f.traceback(tuple(q[-1][::-1])));W=nd.gaussian_filter1d(w[:,::-1].astype(float),3,axis=0,mode='nearest')+[x0,y0];W[0],W[-1]=P[0],P[-1]
    a=lambda L:nd.map_coordinates(s,[L[:,1]-.5,L[:,0]-.5],order=1);off=nd.map_coordinates(d,(W-[x0,y0]).T[::-1],order=1)
    print(r[0],'steepest before %.0f after %.0f'%(a(D).max(),a(W).max()),'share over 50: %.0f%% -> %.0f%%'%((a(D)>50).mean()*100,(a(W)>50).mean()*100),'most moved %.0f m'%off.max())
    idx=sorted({0,len(W)-1,*range(0,len(W),7)});O[n]='M'+'L'.join('%.1f %.1f'%tuple(W[i]) for i in idx)
json.dump(O,open(f'runs/{m}-routed.json','w'))
