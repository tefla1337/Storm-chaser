# Writes run ratings, area ratings and the day's open and groomed runs into site/data.json. Run last, after blues.py merge.
# runs[i] = [name, path, [levels] or null, 1 if from OpenStreetMap, per-run scores]; areas[i].g = median level, .m = hardest (counting an EX way in).
# Lists come from the resorts (resort.py; RESORT_LISTS=<folder> reads saved copies). A-Basin's and Highlands' lists have no EX level,
# so a double black there that OpenStreetMap calls EX keeps the stricter rating (East Wall, Steep Gullies, Filip's Leap).
import collections,json,pickle,statistics,sys
from resort import finder,lists,status
OS=dict(novice=0,easy=0,intermediate=1,advanced=3,expert=4,extreme=5)
def osm(ps):
    c=collections.Counter(OS[q[2]] for q in ps if q[2] in OS);return [c.most_common(1)[0][0]] if c else None
FIX={'highlands':{'Grand Traverse':3}}   # from the 2021 trail map; the list lacks it
WAY={'The Cirque':5,'Hanging Valley headwall':5}
NEW={'The Crags':'Crags Run','Alta: Ballroom, Baldy face':'Alta: Ballroom'};RUN={'Grand Pr':'Grand Prix'}
S='site/data.json';D=json.load(open(S));diff=[]
for n,m in D.items():
    runs=pickle.load(open(f'{n}-osm.pkl','rb'))[0];f=finder(n,lists(n),[r[0] for r in m['runs']]);lv={}
    for r in m['runs']:
        old=r[2:4];r[0]=RUN.get(r[0],r[0]);q=next((k for k,x in RUN.items() if x==r[0]),r[0]);r[2:4]=[None,0]
        if r[0] in('','-'):continue
        v=sorted({t[1] for t in f(r[0])});o=osm(runs.get(q,[]))
        if o==[5] and n in('jackson','altabird'):o=[4]   # EX is a Colorado rating
        r[2:4]=[v,0] if v else [o,1 if o else 0]
        if r[0] in FIX.get(n,{}):r[2:4]=[[FIX[n][r[0]]],0]
        if n in('abasin','highlands') and v==[4] and o==[5] and r[0]!='Gauthier':r[2:4]=[o,1]
        if r[2]:lv[r[0]]=r[2]
        if old!=r[2:4]:diff.append((n,r[0],old,r[2:4]))
    for a in m['areas']:
        a['r']=[RUN.get(x,x) for x in a['r']];a['n']=NEW.get(a['n'],a['n']);g=int(statistics.median_high([statistics.median(lv[x]) for x in a['r'] if x in lv]))
        if g!=a.get('g'):diff.append((n,'AREA '+a['n'],a.get('g'),g))
        a['g']=g;a['m']=max([max(lv[x]) for x in a['r'] if x in lv]+[WAY.get(a['n'],0)])
for n,s in status(D).items():D[n]['st']=s
# m.b = runs left as bumps: the resort's own mogul mark (Winter Park, Steamboat) or OpenStreetMap's
GO=json.load(open('groom-osm.json'));import resort
for n,m in D.items():
    b={x[0] for x in GO[n] if x[1]=='mogul'};f=resort.finder(n,[(t['Name'],0,0,t['Moguls']=='Yes') for a in json.loads(resort.get(n))['MountainAreas'] for t in a['Trails']] if n in('winterpark','steamboat') else [])
    m['b']=[r[0] for r in m['runs'] if r[0] in b or any(t[3] for t in f(r[0]))]
print(len(diff),'changes');[print(' ',d) for d in diff[:70]]
if '--write' in sys.argv:json.dump(D,open(S,'w'),separators=(',',':'))
