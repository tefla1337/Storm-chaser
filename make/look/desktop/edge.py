# finished pictures against the live 2 m heights: size, and how well neighbouring squares meet. edge.py <map>...
import sys;from lib import *
F=sys.argv[1]
for m in sys.argv[2:]:
    T_=TL(m);S=json.load(open(f'{F}/{m}-fine.json'));H={};mx=0
    for (i,j),q in T_.items():
        U=up(live(m,q),4);k=f'{i}_{j}'
        if k in S:
            a=np.asarray(Image.open(f'{F}/{m}-t{k}-fine.webp').convert('RGB'));assert a.shape[:2]==U.shape,(m,k,a.shape,U.shape);assert (a[...,0]==a[...,2]).all();assert len(S[k])==-(-(U.shape[0]-1)//32)*-(-(U.shape[1]-1)//32),(m,k);r=(a[...,0].astype('f4')-128)*.05;mx=max(mx,abs(r).max());U=U+r
        H[i,j]=(U[0],U[-1],U[:,0],U[:,-1])
    d=[]
    for (i,j),h in H.items():
        for o,x,y in(((i+1,j),3,2),((i,j+1),1,0)):
            if o in H:a,b=h[x],H[o][y];n=min(len(a),len(b));e=np.abs(a[:n]-b[:n]);d.append((float(e.max()),float((e>.5).mean()),(i,j),o))
    d.sort(reverse=True);print(m,len(S),'of',len(T_),'squares, biggest change %.2f m; edges: worst step %.2f m, share over half a meter %.4f'%(mx,d[0][0],np.mean([q[1] for q in d])),d[:2],flush=True)
