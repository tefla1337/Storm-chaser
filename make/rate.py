# Official run ratings, matched by name to the map's runs. Levels: 0 green 1 blue 2 blue/black 3 black 4 double black 5 EX
import json,re,pickle,collections,unicodedata
A='/tmp/w/app/';J=lambda f:json.load(open(A+f))
def powder(f):
    m=dict(GreenCircle=0,BlueSquare=1,BlueBlackSquare=2,BlackDiamond=3,DoubleBlackDiamond=4,ExtremeTerrain=5);return [(t['Name'],m[t['TrailIcon']],a['Name']) for a in J(f)['MountainAreas'] for t in a['Trails'] if t['TrailIcon'] in m]
def powdr(f):
    m=dict(easiest=0,more_difficult=1,most_difficult=3,extreme=4,extreme_terrain=5);return [(t['name'],m[t['difficulty']],'') for t in J(f) if t['type']=='alpine_trail' and t['difficulty'] in m]
def alta():
    s=open(A+'r-alta.html').read();m=dict(green=0,blue=1,black=3);return [(json.loads('"'+n+'"'),m[d],'') for n,d in re.findall(r'"name":"((?:[^"\\]|\\.)*)","slug":"[^"]*","open":\w+,"groomed":\w+,"difficulty":"(green|blue|black)"',s)]
def jh():
    m=dict(GREEN_CIRCLE=0,BLUE_SQUARE=1,DOUBLE_BLUE_SQUARE=2,BLACK_DIAMOND=3,DOUBLE_BLACK_DIAMOND=4);return [(t['name'],m[t['trailLevel']],'') for t in J('pw-jh-2.json')['trails'].values() if t.get('trailLevel') in m]
OFF=dict(copper=powdr('cu.json'),winterpark=powder('mp-5.json'),abasin=powder('mp-93.json'),steamboat=powder('mp-6.json'),jackson=jh(),altabird=alta()+powdr('sb.json'))
def norm(s,base=False):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and').replace("'",'').replace('’','');s=re.sub(r'\bst\b\.?','saint',s)
    if base:s=re.sub(r'\((u|l|m|upper|lower|middle)\)|\b(upper|lower|middle|mid)\b','',s)
    else:s=re.sub(r'\((u|upper)\)',' upper',re.sub(r'\((l|lower)\)',' lower',s))
    s=re.sub(r'\b(the|run|trail)\b','',s);s=re.sub(r'[^a-z0-9 ]',' ',s);w=s.split()
    return ' '.join(sorted(w)) if not base else ' '.join(w)
OS=dict(novice=0,easy=0,intermediate=1,advanced=3,expert=4,extreme=5)
def osm(ps):
    c=collections.Counter(OS[q[2]] for q in ps if q[2] in OS);return [c.most_common(1)[0][0]] if c else None
if __name__=='__main__':
    D=json.load(open('/tmp/w/g/site/data.json'));tot=collections.Counter()
    for n,m in D.items():
        runs=pickle.load(open(f'/tmp/w/g/{n}-osm.pkl','rb'))[0];ex=collections.defaultdict(set);ba=collections.defaultdict(set)
        for nm,l,_ in OFF.get(n,[]):ex[norm(nm)].add(l);ba[norm(nm,1)].add(l)
        cf=collections.Counter();miss=[];h=0
        for r in m['runs']:
            if r[0] in('','-'):continue
            v=ex.get(norm(r[0])) or ba.get(norm(r[0],1));o=osm(runs.get(r[0],[]))
            if v:
                h+=1
                if len(v)==1 and o:cf[(min(v),o[0])]+=1
            else:miss.append(r[0])
        print(n,'named',len([r for r in m['runs'] if r[0] not in('','-')]),'matched',h,'| official,osm:',dict(sorted(cf.items())));print('   miss',miss[:200] if n!='snowmass' and n!='highlands' else '')
