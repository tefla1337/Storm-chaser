# take bushes and small firs off the finest bare ground. debush.py <map> [i,j ...]: rewrites gd/<map>-*.npy, once each (marks the .json)
# ground5 puts unclassified last returns back on treeless steep ground so cliffs survive. The limit is by mountain: at Winter Park's cirque the raised points from 36 degrees up are no greener than the ground around them, so they are rock; at Copper from 42. Below 46 degrees at Highlands, Snowmass and Steamboat those are bushes (greener than their slope in the photo), so the survey's own ground returns there
import sys,json,os,glob,numpy as np,scipy.ndimage as nd
D=os.environ.get('GD','/root/w/gd');m=sys.argv[1];z=np.load(f'/root/w/all/{m}-z.npy',mmap_mode='r');T,M=768,60;LIM=dict(copper=42,winterpark=36).get(m,46);J=[q.replace(',','_') for q in sys.argv[2:]] or [os.path.basename(f)[len(m)+1:-5] for f in glob.glob(f'{D}/{m}-*.json')]
for q in J:
    f=f'{D}/{m}-{q}';I=json.load(open(f+'.json'))
    if any(v[0]=='bushes' for v in I):continue
    i,j=map(int,q.split('_'));g=np.load(f+'.npy');h,w=g.shape;y=np.clip(np.arange(j*T-M,j*T-M+h//2),0,z.shape[0]-1);x=np.clip(np.arange(i*T-M,i*T-M+w//2),0,z.shape[1]-1);z1=np.asarray(z[np.ix_(y,x)]).astype('f4');up=lambda a:nd.zoom(a,2,order=1,grid_mode=True,mode='nearest')
    zz=up(nd.gaussian_filter(z1,.4));gy,gx=np.gradient(nd.gaussian_filter(z1,3));s=up(np.degrees(np.arctan(np.hypot(gx,gy))));zz=zz+sum(v[1] for v in I if v[0]=='level');b=nd.gaussian_filter(g-zz,1);k=nd.binary_dilation((b>.35)&(s<LIM),iterations=4)&(s<LIM+3);v=nd.gaussian_filter(k.astype('f4'),1.2)
    np.save(f+'.t.npy',(g*(1-v)+zz*v).astype('f4'));os.replace(f+'.t.npy',f+'.npy');I.append(['bushes',round(float(k.mean()),4)]);json.dump(I,open(f+'.json','w'));print(m,q,'%.1f%%'%(100*k.mean()))
