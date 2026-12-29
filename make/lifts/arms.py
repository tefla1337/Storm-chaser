import glob,sys;from rope import *;from osmt import osm
R_={}
for m in (sys.argv[1:] or D):
    W,P,_=osm(m);B=Base(m)
    for l in D[m]['lifts']:
        if low(l) or 'tram' in l[2]:continue
        q=line(l);L=np.hypot(*np.diff(q,axis=0).T).sum();e_={}
        if len(P):s,n=along(P,q);T=np.sort(s[(np.abs(n)<8)&(s>15)&(s<L-15)])
        else:T=[]
        for f in sorted(glob.glob(f'one/{m}-*@{l[0]}.npy')):
            A=np.load(f).astype(float);s,n=along(A[:,:2],q);cum=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];sg=np.linspace(0,L,int(L/4));g=B(np.interp(sg,cum,q[:,0]),np.interp(sg,cum,q[:,1]));h=A[:,2]-np.interp(s,sg,g);k=(h>5)&(h<32)&(np.abs(n)<4.5)&(A[:,3]!=2)
            N=lambda t:(k&(np.abs(s-t)<2.2)).sum();a=[N(t) for t in T];b=[N(t+d) for t in T for d in(-22,-14,14,22)];e_[f.split("-",1)[1].split("@")[0]]=[round(float(np.mean(np.array(a)>=3)),2) if len(a) else 0,round(float(np.mean(np.array(b)>=3)),2) if len(b) else 0]
        R_.setdefault(m,{})[l[0]]=[len(T),e_];print(m,l[0],len(T),e_,flush=True)
