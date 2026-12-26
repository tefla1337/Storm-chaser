import json,sys,statistics as st
def rd(f):
    r={}
    for l in open(f):
        if l[0]!='{':print(f,l.strip());continue
        d=json.loads(l);r.setdefault(d['map'],[]).append(d);[print('ERR',e) for e in d['err'][:1]]
    return r
A,B=map(rd,sys.argv[1:3]);K='view trees cpuL block cpu gap95 gap99 gapmax show50 show95 load mb0 mb'.split()
print(sys.argv[1].split('/')[-1],'->',sys.argv[2].split('/')[-1]);T={k:[] for k in K}
for m in sorted(A):
    o=[]
    for k in K:
        a=st.median(x[k] for x in A[m]);b=st.median(x[k] for x in B[m]);T[k].append(b/a if a else 1);o.append(f'{k} {a:.4g}>{b:.4g}')
    print(f'{m:10s}',len(A[m]),len(B[m]),' '.join(o))
g=lambda v:st.geometric_mean(v)
print('CHANGE  ',' '.join(f'{k} {100*(g(v)-1):+.0f}%' for k,v in T.items()))
