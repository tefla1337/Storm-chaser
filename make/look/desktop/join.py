# join.py <maps folder> <map>...: neighbouring squares meet at one height. Where their edges differ by over 10 cm both go to the middle (or to the live ground beside a square without finer heights), easing off over 4 m
import sys;from lib import *
F=sys.argv[1]
for m in sys.argv[2:]:
    T_=TL(m);S=json.load(open(f'{F}/{m}-fine.json'));U={};R={};ch=0;fn=lambda k:f'{F}/{m}-t{k[0]}_{k[1]}-fine.webp'
    for k,q in T_.items():
        U[k]=up(live(m,q),4)
        if f'{k[0]}_{k[1]}' in S:R[k]=(np.asarray(Image.open(fn(k)).convert('RGB'))[...,0].astype('f4')-128)*.05
    A={k:np.zeros_like(r) for k,r in R.items()};W=1-np.arange(9)/8
    E=lambda k,s:(U[k]+(R[k] if k in R else 0))[s]
    for(i,j)in T_:
        for o,s,t,ax in(((i+1,j),np.s_[:,-1],np.s_[:,0],1),((i,j+1),np.s_[-1],np.s_[0],0)):
            if o not in T_ or((i,j) not in R and o not in R):continue
            x,y=E((i,j),s),E(o,t);n=min(len(x),len(y));d=y[:n]-x[:n]
            # widen the mend a little along the edge, so it eases in there too
            w=nd.gaussian_filter1d(nd.binary_dilation(abs(d)>.1,iterations=8).astype('f4'),3);d=d*w
            if not w.any():continue
            ch+=1;both=(i,j) in R and o in R
            for k,sg,end in(((i,j),1,1),(o,-1,0)):
                if k not in R:continue
                v=sg*d*(.5 if both else 1)
                for c in range(9):
                    p=-1-c if end else c
                    if ax:A[k][:n,p]+=v*W[c]
                    else:A[k][p,:n]+=v*W[c]
    for k,a in A.items():
        if not a.any():continue
        v=np.clip(np.rint((R[k]+a)/.05)+128,0,255).astype('u1');Image.fromarray(v).convert('RGB').save(fn(k),lossless=True,quality=90,method=6)
    print(m,ch,'edges mended',flush=True)
