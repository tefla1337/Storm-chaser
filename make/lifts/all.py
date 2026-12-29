# all.py <map>:<lift index> ... : every scan that has hits, and none at all, for each lift -> fit/<map>-<i>.pkl
import sys,glob,pickle,os,time;from rope import *;from osmt import osm
OLD=os.environ.get('OLD')
def go(m,i):
    l=D[m]['lifts'][i];q=line(l);B=Base(m);L=np.hypot(*np.diff(q,axis=0).T).sum();t=l[2];kind='tram' if 'tram' in t else 'gondola' if 'gondola' in t else 'bar' if re.search('bar|platter',t,re.I) else 'chair';W,P,_=osm(m);ow=None
    if len(P):s,n=along(P,q);k=(np.abs(n)<8)&(s>6)&(s<L-6);ow=np.sort(s[k])
    if ow is not None and len(ow)<2:ow=None
    out={};old=pickle.load(open(f'fit/{m}-{i}.pkl','rb')) if OLD else None
    if kind=='tram':return
    for f in sorted(glob.glob(f'one/{m}-*@{l[0]}.npy'))+[None]:
        if f:
            A=np.load(f).astype(float)
            s,_=along(A[:,:2],q);
            if (np.histogram(s,int(L/20))[0]>20).mean()<.5:continue
        else:A=np.zeros((0,4))
        t0=time.time();r=fit(A,q,B,kind,use=f is not None,hmax=70 if kind=='gondola' else 48,kmax=75 if kind=='gondola' else 42,ow=ow,K0=old and old['r'][f and f.split('-',1)[1].split('@')[0]]['K']);r['cover']=0 if f is None else round(float((np.histogram(s,int(L/20))[0]>20).mean()),2);out[f and f.split('-',1)[1].split('@')[0]]=r;print(m,l[0],f and f.split('-',1)[1][:12],{k:(round(float(v),2) if isinstance(v,(float,np.floating)) else v) for k,v in r['info'].items()},'cover',r['cover'],'osm',0 if ow is None else len(ow),'%d s'%(time.time()-t0),flush=True)
    pickle.dump(dict(name=l[0],kind=kind,q=q,ow=ow,r=out),open(f'{"fit2" if OLD else "fit"}/{m}-{i}.pkl','wb'))
for a in sys.argv[1:]:m,i=a.split(':');go(m,int(i))
