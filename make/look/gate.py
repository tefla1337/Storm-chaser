import json,numpy as np
from PIL import Image
D=json.load(open('sm/maps/data.json'));CUT=[[2,1],[2.7,1.5],[4.7,3.3],[6.4,5.3]];L=lambda v,m:0 if v>=CUT[m][0] else 1 if v>=CUT[m][1] else 2
T=[0,0,0]
for m in D:
    o=json.load(open(f'ts/{m}.json'));d=[];same=0;N=0;chg=[];low=[[0,0] for _ in range(4)];alt=set()
    for a in D[m]['areas']:
        k='A'+a['n']
        for q in range(4):
            s=a['t'][q][0];z=o['0'][k][q][0];w=o['0.8'][k][q][0];d.append(abs(s-z));N+=1;same+=L(s,q)==L(z,q);low[q][0]+=L(s,q)==2;low[q][1]+=L(w,q)==2
            if L(w,q)!=L(z,q):chg.append((a['n'],q,z,w))
            if len({L(o[p][k][q][0],q) for p in('0.6','0.8','1.0')})>1:alt.add((a['n'],q))
    P=np.array(Image.open(f'sm/maps/{m}-sun.png'));F=np.load(f'ts/{m}.npz')['f0'];g=(P!=5) if P.shape==F.shape else None
    T[0]+=same;T[1]+=N;T[2]+=len(chg)
    print(m,'max miss',round(max(d),1),'over .3:',sum(x>.3+1e-6 for x in d),'class same',same,'/',N,'png same',None if g is None else round(float((P==F)[g].mean()),3),'areas',len(D[m]['areas']),'least-sun before/after by month',low,'classes changed',len(chg),'depends on .6/1.0',len(alt))
print(T)
