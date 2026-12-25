"""An independent recount of N1 and N2 in pandas-free Python: no import from the scorer."""
import csv, math, sys, collections as C
stake={r['date']:(float(r['new_water'] or 0),float(r['new_snow'] or 0)) for r in csv.DictReader(open(sys.argv[2]))}
W=[.5,1,1,1,.5]; H=[12,18,24,30,36]; d=[]
for r in csv.DictReader(open(sys.argv[1])):
    n=sum(float(r[f'p{h}']) for h in H[:4])/25.4
    if n<.1: continue
    m=[sum(w*float(r[f'{k}{h}']) for w,h in zip(W,H))/4 for k in 'uvt']
    wd=(270-math.degrees(math.atan2(m[1],m[0])))%360; nw=280<=wd<340; y=int(r['day'][:4])-(int(r['day'][5:7])<7)
    b=0 if n<.25 else 1 if n<.5 else 2 if n<1 else 3
    d.append((nw,m[2]<=-10,b,n,stake.get(r['day'],(0,0))[0],y,r['day'],wd,m[2]))
k=[sum(x[4] for x in d if not x[0] and x[2]==b)/sum(x[3] for x in d if not x[0] and x[2]==b) for b in range(4)]
for cold in (0,1):
    c=[x for x in d if x[0] and x[1]==cold]; print('N2' if cold else 'N1',len(c),round(sum(x[4] for x in c)/sum(x[3]*k[x[2]] for x in c),4), dict(C.Counter(x[5] for x in c)))
for q in ('2005-03-20','2019-04-09','2014-12-22'): print([x for x in d if x[6]==q], stake[q])
