# RULE-10.md part 2, step 2: score and decide. Usage: score2.py <folder with the NASA files> | synth-terrain | synth-mix | synth-hollow | synth-noise
import sys,glob,numpy as np,tifffile,scipy.ndimage as nd
from scipy.stats import rankdata
FL=dict(maroon=['2019-04-07'],east=['2018-03-31','2019-04-07'],taylor=['2018-03-30','2019-04-08']);CODE=dict(maroon='CM',east='GE',taylor='GT');P2='/mnt/project-files/wind-loading/terrain-v-mix/maps/';R=range(0,360,45)
def depth(src,n,d):
    f=glob.glob(f'{src}/*ASO_50M_SD_USCO{CODE[n]}_{d.replace("-","")}*.tif')
    if len(f)!=1:print('MISSING' if not f else 'TWO FILES',n,d);return None
    p=tifffile.TiffFile(f[0]).pages[0];t=p.tags[33922].value;s=p.tags[33550].value;a=p.asarray().astype(float);a[(a<0)|(a>30)]=np.nan
    geo=p.tags.get(34735);v=geo.value if geo else ();epsg=[v[i+3] for i in range(4,len(v),4) if v[i]==3072]
    if epsg and epsg[0] not in(32613,26913):raise SystemExit(f'{f[0]}: not UTM zone 13 but {epsg}')
    return a,t[3]-t[0]*s[0],t[4]+t[1]*s[1],s[0]
def cells(n,d,G):
    m=dict(np.load(f'{P2}score-{n}-{d}.npz'));m.update({f'H{r}':m['H0'] for r in R});ny,nx=m['ok'].shape;a,X0,Y0,c=G if G else (None,float(m['x0']),float(m['y1']),50.)
    ci=np.floor((float(m['x0'])+(np.arange(nx)+.5)*10-X0)/c).astype(int);ri=np.floor((Y0-(float(m['y1'])-(np.arange(ny)+.5)*10))/c).astype(int);A,C=np.meshgrid(ri+100000,ci+100000,indexing='ij')
    use=np.zeros((ny,nx),bool);use[60:-60,60:-60]=1;u,inv,k=np.unique((A.astype(np.int64)*1000000+C)[use],return_inverse=True,return_counts=True)
    o={v:np.bincount(inv,m[v].astype(float)[use])/k for v in['ok','elev','slope','sun']+[s+str(r) for s in 'TSMHN' for r in R]};o['r']=u//1000000-100000;o['c']=u%1000000-100000
    if G:o['y']=np.array([a[i,j] if 0<=i<a.shape[0] and 0<=j<a.shape[1] else np.nan for i,j in zip(o['r'],o['c'])])
    else:
        z=nd.gaussian_filter(np.random.default_rng(len(n)+int(d[:4])).normal(size=(o['r'].max()+1,o['c'].max()+1)),2)[o['r'],o['c']];s={'synth-terrain':'T0','synth-mix':'M0','synth-hollow':'H0'}.get(SRC);o['y']=1.8+.5*z/z.std()+(.5*o[s]/o[s][o['ok']>=.5].std() if s else 0)
    q=(o['ok']>=.5)&(k>.8*(c/10)**2)&np.isfinite(o['y']);return {v:x[q] for v,x in o.items()},c
def cor(q,ix,sun=True,rot=(0,)):
    r=lambda k:rankdata(q[k][ix]);X=np.column_stack([np.ones(len(ix)),r('elev'),r('slope')]+([r('sun')] if sun else []));Y=np.column_stack([r('y')]+[r(s+str(t)) for s in 'TSMHN' for t in rot]);Y=Y-X@np.linalg.lstsq(X,Y,rcond=None)[0]
    return np.corrcoef(Y.T)[0,1:].reshape(5,-1)
if __name__=='__main__':
    SRC=sys.argv[1];C={};BT={}
    if not SRC.startswith('synth'):   # one read: all five files or nothing
        F=[(n,d,len(glob.glob(f'{SRC}/*ASO_50M_SD_USCO{CODE[n]}_{d.replace("-","")}*.tif'))) for n in FL for d in FL[n]]
        if any(x[2]!=1 for x in F):raise SystemExit(f'need exactly one file each, nothing read: {F}')
    for n in FL:
        for d in FL[n]:
            G=None if SRC.startswith('synth') else depth(SRC,n,d)
            if G is None and not SRC.startswith('synth'):continue
            q,c=cells(n,d,G);N=len(q['y'])
            if N<500:print(n,d,'too few cells',N);continue
            i=np.arange(N);v=cor(q,i,rot=R);C.setdefault(n,[]).append(v);w=cor(q,i,False)[:,0];lo,hi=np.quantile(q['M0'],[1/3,2/3])
            b=(q['r']//round(1000/c))*100000+q['c']//round(1000/c);u,inv=np.unique(b,return_inverse=True);g=[np.flatnonzero(inv==k) for k in range(len(u))];z=np.random.default_rng(1)
            BT.setdefault(n,[]).append(np.array([cor(q,np.concatenate([g[k] for k in z.integers(0,len(u),len(u))]))[:,0] for _ in range(300)]))
            print(n,d,f'{N} cells, {len(u)} squares; T S M H N after sun',v[:,0].round(3),'before sun',w.round(3),'| turned maps beaten',[int((x[0]>x[1:]).sum()) for x in v],'| mix: deepest third over thinnest %.2f'%(np.median(q['y'][q['M0']>=hi])/np.median(q['y'][q['M0']<=lo])))
    P={n:np.mean(v,0) for n,v in C.items()}
    if len(P)<2:raise SystemExit('UNDECIDED: fewer than two places. The mix stays.')
    f=lambda a,b:np.array([P[n][a,0]-P[n][b,0] for n in P]);B={n:np.mean(v,0) for n,v in BT.items()};need=2
    for nm,a,b in(('M-T',2,0),('S-T',1,0),('S-M',1,2),('N-M',4,2),('H-N',3,4)):
        x=f(a,b);y=np.mean([B[n][:,a]-B[n][:,b] for n in P],0);print(nm,dict(zip(P,x.round(3))),'mean %+.4f'%x.mean(),'90%% range %+.3f to %+.3f'%tuple(np.quantile(y,[.05,.95])))
    tm,mt,sm=f(0,2),f(2,0),f(1,2);use='M'
    if tm.mean()>=.03 and (tm>0).sum()>=need:use='T';print('DECISION 1: the page goes to the terrain rule alone')
    elif mt.mean()>=.03 and (mt>0).sum()>=need:print('DECISION 2: the mix stays, item closes')
    else:print('DECISION 3: no difference shown, the mix stays')
    if sm.mean()>=.05 and (sm>0).sum()>=need:print('ALSO: more weight on the simulation is a proposal; needs another fresh flight')
    nm,hn=f(4,2),f(3,4)
    if nm.mean()>=.03 and (nm>0).sum()>=need:
        print('ALSO: hollows in place of the simulation is a proposal')
        if hn.mean()>=.03 and (hn>0).sum()>=need:print('ALSO: say that the shape of the ground matters more than the side of the wind')
    k='TSMHN'.index(use);ps={n:bool(P[n][k,0]>=.2 and (P[n][k,0]>P[n][k,1:]).sum()>=6) for n in P};print('Score',use,'at new places:',{n:(round(float(P[n][k,0]),2),int((P[n][k,0]>P[n][k,1:]).sum())) for n in P},ps,'CONFIRMED' if sum(ps.values())>=2 else 'NOT CONFIRMED away from Summit County')
