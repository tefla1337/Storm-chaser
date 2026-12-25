# slide hand-drawn run lines off cliffs and into the chute beside them. runs5.py <map>: writes runs/<map>.json {run index: new path} and prints what moved
# Only stretches on open ground steeper than about 30 degrees move, at most 15 m sideways, never into the next run's chute, and only if the line crosses rock now and mostly stops doing so
import json,sys,os,numpy as np,scipy.ndimage as nd
m=sys.argv[1];R=json.load(open('/root/w/sm/maps/data.json'))[m];T=768;W,H=int(R['w']),int(R['h']);g=np.load(f'/root/w/all/{m}-z.npy').astype('f4')[:H,:W]
for i,j in json.load(open('/root/w/tilelist.json'))[m]:
    f=f'/root/w/gd/{m}-{i}_{j}.npy'
    if os.path.exists(f):q=np.load(f)[120:-120,120:-120];q=q.reshape(q.shape[0]//2,2,q.shape[1]//2,2).mean((1,3));g[j*T:j*T+q.shape[0],i*T:i*T+q.shape[1]]=q[:H-j*T,:W-i*T]
gy,gx=np.gradient(nd.gaussian_filter(g,.8));s1=np.degrees(np.arctan(np.hypot(gx,gy)));rock=nd.gaussian_filter((s1>50).astype('f4'),1.2);gy,gx=np.gradient(nd.gaussian_filter(g,6));s6=np.degrees(np.arctan(np.hypot(gx,gy)))
hol=np.clip((nd.gaussian_filter(g,9)-nd.gaussian_filter(g,2))/1.5,-1,1);wood=nd.uniform_filter((np.load(f'/root/w/all/{m}-can.npy',mmap_mode='r')[:H,:W]>2.5).astype('f4'),31)
at=lambda a,P:nd.map_coordinates(a,[P[:,1]-.5,P[:,0]-.5],order=1,mode='nearest')
def dens(L,d):
    L=np.array(L);k=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))];n=max(2,int(k[-1]/d)+1);t=np.linspace(0,k[-1],n);return np.c_[np.interp(t,k,L[:,0]),np.interp(t,k,L[:,1])]
from scipy.spatial import cKDTree
ALL=[(n,dens([tuple(map(float,v.split())) for v in s.replace('Z','').split('L')],4)) for n,r in enumerate(R['runs']) for s in r[1].split('M') if s.strip() and s.count('L')]
ALL0=list(ALL);out={};log=[]
for n,r in enumerate(R['runs']):
    parts=[]
    ch=False
    for s in r[1].split('M'):
        if not s.strip():continue
        z='Z' in s;L=[tuple(map(float,v.split())) for v in s.replace('Z','').split('L')];parts.append(s)
        if z or len(L)<2:continue
        P=dens(L,4)
        if len(P)<12:continue
        st=at(s6,P);ro=at(rock,P);wo=at(wood,P);e=(st>30)&(wo<.25);share=float((ro*e>.35).mean())
        if e.mean()<.4 or (ro*e>.35).sum()<3:continue
        ok=False;OT=np.concatenate([D_ for q_,D_ in ALL if q_!=n] or [np.zeros((0,2))]);cd=cKDTree(OT)
        for cap in(15,8):
            Q=nd.gaussian_filter1d(P,3,axis=0,mode='nearest');t=np.gradient(Q,axis=0);t/=np.maximum(np.hypot(*t.T),1e-6)[:,None];N=np.c_[-t[:,1],t[:,0]];of=np.arange(-cap,cap+1,1.);X=P[:,None,:]+of[None,:,None]*N[:,None,:];q=X.reshape(-1,2);sh=(len(P),len(of))
            C=(6*at(rock,q)-1.6*at(hol,q)).reshape(sh)+.0016*of**2;C[~e]+=.05*of**2;C[0]+=9.*of**2;C[-1]+=9.*of**2
            D=C.copy();B=np.zeros(sh,int);dd=np.arange(-3,4)
            for k in range(1,len(P)):
                c=np.stack([np.r_[np.full(max(0,d),1e9),D[k-1][max(0,-d):len(of)-max(0,d)],np.full(max(0,-d),1e9)]+.12*d*d for d in dd]);b=c.argmin(0);D[k]=C[k]+c.min(0);B[k]=np.arange(len(of))-dd[b]
            p=int(D[-1].argmin());I=[p]
            for k in range(len(P)-1,0,-1):p=int(np.clip(B[k][p],0,len(of)-1));I.append(p)
            o=nd.gaussian_filter1d(of[np.array(I[::-1])],1.5,mode='nearest');new=P+o[:,None]*N;new=nd.gaussian_filter1d(new,.8,axis=0,mode='nearest');r1=float((at(rock,new)*e>.35).mean())
            ok=share-r1>=.03 and r1<=.6*share
            if ok and OT is not None and len(OT):
                a=slice(len(P)//5,len(P)*4//5);d0=cd.query(P[a])[0];d1=cd.query(new[a])[0];ok=not ((d1<9)&(d0>d1+3)).any()
            if ok:break
        if not ok:log.append((r[0],'kept',round(share,2),round(r1,2)));continue
        keep=[0]
        for k in range(1,len(new)-1):
            a,b=new[keep[-1]],new[k+1]
            if k-keep[-1]>=6 or np.abs(((b-a)[0]*(new[keep[-1]:k+1]-a)[:,1]-(b-a)[1]*(new[keep[-1]:k+1]-a)[:,0])/max(1e-6,np.hypot(*(b-a)))).max()>.8:keep.append(k)
        keep.append(len(new)-1);parts[-1]='L'.join('%.1f %.1f'%tuple(v) for v in new[keep]);ch=True;ALL.append((n,new));log.append((r[0],'moved','on rock %.0f%% -> %.0f%%'%(share*100,r1*100),'most %.0f m'%abs(o).max(),'middle %.0f m'%np.median(abs(o))))
    if ch:out[n]='M'+'M'.join(parts)
# a run that ended on a line that has moved now ends on the new line
old={n:np.concatenate([D_ for q,D_ in ALL0 if q==n]) for n in out};new={n:np.concatenate([dens([tuple(map(float,v.split())) for v in s.replace('Z','').split('L')],1) for s in out[n].split('M') if s.strip()]) for n in out}
for n,r in enumerate(R['runs']):
    P=[s for s in out.get(n,r[1]).split('M') if s.strip()];ch=0
    for k,s in enumerate(P):
        if 'Z' in s or 'L' not in s:continue
        L=[tuple(map(float,v.split())) for v in s.split('L')]
        for e in(0,-1):
            for q in new:
                if q==n:continue
                d=np.hypot(*(old[q]-L[e]).T).min();w=np.hypot(*(new[q]-L[e]).T)
                if d<3 and 1<w.min()<16:L[e]=tuple(new[q][w.argmin()]);ch=1;log.append((r[0],'end follows',R['runs'][q][0]));break
        P[k]='L'.join('%.1f %.1f'%tuple(v) for v in L)
    if ch:out[n]='M'+'M'.join(P)
os.makedirs('/root/w/runs',exist_ok=True);json.dump(out,open(f'/root/w/runs/{m}.json','w'));print(m,len(out),'moved');[print('  ',*l) for l in log]
np.savez('/tmp/r5.npz',g=g[600:2560,1900:3200],x=1900,y=600)
