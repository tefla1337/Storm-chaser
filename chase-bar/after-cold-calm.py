import sys; sys.path.insert(0, sys.argv[1])  # research/ of a checkout of main
import chase_quality as q, pathlib, chase_bar as c, storm_ski as s, numpy as np
D=pathlib.Path(sys.argv[2])  # DATA as in chase_quality.py
nm=lambda i:(c.dt.date(2026,12,15)+c.D1*i).strftime("%b %d")
for place in q.CODE:
    a,have,_=q.record(D,place); A=s.Ahead(a)
    look={(w,i):x for w,t in have.items() for i in t if (x:=q.looks(a,A,c.date(w,c.FIRST)+c.D1*i)) is not None}
    have={w:g for w,t in have.items() if (g:={i:x for i,x in t.items() if (w,i) in look})}
    T=[(w,i,v,g,look[w,i]) for w,t in have.items() for i,(v,g) in t.items() if v>=20]
    print(place)
    for lo,hi in ((0,26),(26,50),(50,82),(82,117)):
        x=[t for t in T if lo<=t[1]<hi]
        f=lambda z:f"{np.mean([t[3]>=2 for t in z]):.0%} of {len(z)}, {np.mean([t[3] for t in z]):.2f}" if z else "-"
        print("  ",nm(lo),"to",nm(hi-1),": all",f(x),"| cold calm",f([t for t in x if t[4]]),"| rest",f([t for t in x if not t[4]]))
    first=q.days_of(q.play(have,2)["First good ones"]); flag=q.days_of(q.by_look(have,2,look)["Holding out by the flag"])
    for cut in (0,10,17,21,26,30,36,43,50,60):
        d={w:sum(g for i,(v,g) in [x for x in sorted(t.items()) if x[1][0]>=20 and x[0]>=cut][:2]) for w,t in have.items()}
        r=q.lead(d,first); z=q.lead(flag,d)
        print("   wait until",nm(cut),round(np.mean(list(d.values())),2),"over first",[round(x,2) for x in r[:3]],r[3:],"| flag over this",[round(x,2) for x in z[:3]],z[3:])
