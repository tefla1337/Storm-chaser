# share of 10 m steps along each lift with a tree standing within 3 m of its line (a lift that stood there would have none)
import sys,glob,pickle,json;from rope import *
J=json.load(open(MAPS+'data.json'));R={(r[0],r[1]):r[2] for r in pickle.load(open('rows.pkl','rb'))}
for m in sys.argv[1:]:
    B=Base(m)
    for l in J[m]['lifts']:
        if 'tram' in l[2]:continue
        out=[]
        for fn in sorted(glob.glob(f'one/{m}-*@{l[0]}.npy')):
            A=np.load(fn).astype(float);q=line(l);t,w=along(A[:,:2],q);h=A[:,2]-B(A[:,0],A[:,1]);L=np.hypot(*np.diff(q,axis=0).T).sum()
            k=(np.abs(w)<3)&(t>40)&(t<L-40)&(A[:,3]!=2);b=(t[k]//10).astype(int);h=h[k];n=0
            for i in np.unique(b):
                x=h[b==i];n+=len(x)>12 and len(np.unique((x[(x>1.5)&(x<9)]//1.5).astype(int)))>=5
            out.append(f"{fn.split('@')[0].split('-',1)[1][-12:]} {n/(L/10):.2f}")
        print(m,l[0],R.get((m,l[0])),out)
