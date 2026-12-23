# Writes each run's rating and each area's middle rating into site/data.json. Run last, after draw3.py and fine.py.
# Snowmass and Highlands: OpenStreetMap, checked against the resorts' own 2021 trail maps; MAP21 holds what the map says differently.
# A-Basin's list never uses EX, so where OpenStreetMap says EX there (East Wall, Steep Gullies) the stricter rating stays.
# areas[i].m = hardest rating in the area, counting an EX way in (WAY).
# runs[i] = [name, path, [levels] or null, 1 if from OpenStreetMap]; areas[i].g = median level of the area's runs.
import re,json,pickle,collections,statistics,sys
from rate import OFF,norm,osm
AL={'winterpark':{"Baldy's":'Baldys Chute',"Jeff's":'Jeffs Chute',**{c+' Chute':'Alphabet Chutes' for c in 'ABCDEFG'}},'copper':{'The Taco / Curecanti':'The Taco'},'altabird':{'Cirque Trail':'Cirque Traverse'}}
tight=lambda s:re.sub(r'[^a-z0-9]','',re.sub(r'\band\b','n',s.lower().replace('&','and')))
MAP21={'snowmass':{'Baby Ruth':5,'Possible':5},'highlands':{'Grand Traverse':3}};WAY={'The Cirque':5,'Hanging Valley headwall':5}
NEW={'The Crags':'Crags Run','Alta: Ballroom, Baldy face':'Alta: Ballroom'};RUN={'Grand Pr':'Grand Prix'}
S='site/data.json';D=json.load(open(S));O=json.dumps(D);diff=[]
for n,m in D.items():
    runs=pickle.load(open(f'{n}-osm.pkl','rb'))[0];ex=collections.defaultdict(set);ba=collections.defaultdict(set)
    li=collections.defaultdict(set);sq=collections.defaultdict(set)   # the literal name first ("Crags Run" is not "The Crags"), then looser
    for nm,l,_ in OFF.get(n,[]):li[nm.strip().lower()].add(l);ex[norm(nm)].add(l);sq[tight(nm)].add(l);ba[norm(nm,1)].add(l)
    lv={}
    for r in m['runs']:
        old=r[2:];r[2:]=[None,0]
        if r[0] in('','-'):
            if old and old!=r[2:]:diff.append((n,r[0],old,r[2:]))
            continue
        r[0]=RUN.get(r[0],r[0]);q=next((k for k,x in RUN.items() if x==r[0]),r[0])
        a=AL.get(n,{}).get(r[0],r[0]);v=li.get(a.strip().lower()) or ex.get(norm(a)) or sq.get(tight(a)) or ba.get(norm(a,1));o=osm(runs.get(q,[]))
        if o==[5] and n in('jackson','altabird'):o=[4]   # EX is a Colorado rating
        r[2:]=[sorted(v),0] if v else [o,1 if o else 0]
        if r[0] in MAP21.get(n,{}):r[2:]=[[MAP21[n][r[0]]],0]
        if n=='abasin' and o==[5] and r[0]!='Gauthier':r[2:]=[o,1]
        if r[2]:lv[r[0]]=statistics.median(r[2])
        if old!=r[2:]:diff.append((n,r[0],old,r[2:]))
    for a in m['areas']:
        a['r']=[RUN.get(x,x) for x in a['r']];a['n']=NEW.get(a['n'],a['n'])   # the trail below; the hike-to Crags are not in this area
        a['m']=max([max(q[2]) for q in m['runs'] if q[0] in a['r'] and q[2]]+[a['g'],WAY.get(a['n'],0)])
        g=[lv[x] for x in a['r'] if x in lv];g=int(statistics.median_high(g)) if g else a.get('g')
        if g!=a.get('g'):diff.append((n,'AREA '+a['n'],a.get('g'),g))
        a['g']=g;a['m']=max(a['m'],g)
print(len(diff),'changes');[print(' ',d) for d in diff[:40]]
if '--write' in sys.argv:json.dump(D,open(S,'w'),separators=(',',':'))
