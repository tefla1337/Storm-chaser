import sys; sys.path.insert(0, sys.argv[1])  # research/ of a checkout of main
import chase_quality as q, pathlib, chase_bar as c, storm_ski as s, numpy as np
D=pathlib.Path(sys.argv[2])  # DATA as in chase_quality.py
nm=lambda i:(c.dt.date(2026,12,15)+c.D1*i).strftime("%b %d")
for place in q.CODE:
    a,have,_=q.record(D,place); A=s.Ahead(a)
    look={(w,i):x for w,t in have.items() for i in t if (x:=q.looks(a,A,c.date(w,c.FIRST)+c.D1*i)) is not None}
    have={w:g for w,t in have.items() if (g:={i:x for i,x in t.items() if (w,i) in look})}
    first=q.days_of(q.play(have,2)["First good ones"]); flag=q.days_of(q.by_look(have,2,look)["Holding out by the flag"])
    def wait(cut):
        o={}
        for w,t in have.items():
            got=[];nxt=-1
            for i,(v,g) in sorted(t.items()):
                if v>=20 and i>=cut and i>=nxt and len(got)<2: got.append(g); nxt=i+3
            o[w]=(sum(got),len(got))
        return {w:x[0] for w,x in o.items()},np.mean([x[1] for x in o.values()])
    W={k:wait(k) for k in range(0,100)}
    m={k:np.mean(list(W[k][0].values())) for k in W}
    print(place,"flag",round(np.mean(list(flag.values())),2),"first",round(np.mean(list(first.values())),2))
    print("  ",*(f"{nm(k)} {m[k]:.2f}({W[k][1]:.1f})" for k in list(range(0,96,4))+[62,63]),sep="  ")
    print("   best date",nm(max(m,key=m.get)),round(max(m.values()),2))
    loo={}; pick=[]
    for w in have:
        b=max(W,key=lambda k:(np.mean([W[k][0][x] for x in have if x!=w]),-k)); pick.append(nm(b)); loo[w]=W[b][0][w]
    print("   date picked from the other winters",round(np.mean(list(loo.values())),2),"dates",sorted(set(pick)))
    for n,z in (("loo",loo),("Feb 15",W[62][0]),("Jan 11",W[27][0])):
        print("   ",n,round(np.mean(list(z.values())),2),"over first",q.lead(z,first),"| flag over it",q.lead(flag,z))
