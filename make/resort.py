"""Run ratings, open runs and grooming from each resort's own public list. No keys or sign-ins.

python resort.py status.json   writes {mountain: {"d": date of the list, "r": {run on our map: code}}}
Codes: g open and groomed, p partly groomed, o open and not groomed, h partly open, c closed. A run the list lacks is left out.
A list that fails, has changed its wording, or shows nothing open is not used: that mountain keeps what status.json already
held (with its older date), and the others go on. The date is the list's own newest update where it gives one; grooming before
6 am MT still counts as the day before.
"""
import collections,datetime as dt,html,json,os,re,sys,unicodedata,urllib.request
from zoneinfo import ZoneInfo
MT=ZoneInfo('America/Denver')
HERE=os.path.dirname(os.path.abspath(__file__));SAVE=os.environ.get('RESORT_LISTS')  # a folder of saved copies, for tests
URL={'winterpark':'https://mtnpowder.com/feed?resortId=5','steamboat':'https://mtnpowder.com/feed?resortId=6','abasin':'https://mtnpowder.com/feed?resortId=93',
 'copper':'https://api.coppercolorado.com/api/v1/dor/drupal/trails','snowbird':'https://api.snowbird.com/api/v1/dor/drupal/trails','alta':'https://www.alta.com/lift-terrain-status',
 'jackson':'https://jacksonhole-prod.zaneray.com/api/all.json','snowmass':'https://www.aspensnowmass.com/AspenSnowmass/GroomingReport/Feed?mountain=Snowmass','highlands':'https://www.aspensnowmass.com/AspenSnowmass/GroomingReport/Feed?mountain=AspenHighlands'}
def get(k):
    if SAVE:return open(os.path.join(SAVE,k),encoding='utf8').read()
    q=urllib.request.Request(URL[k],headers={'User-Agent':'ski-run-status-script/1.0 (automated; a few requests a day)'})
    return urllib.request.urlopen(q,timeout=30).read().decode('utf8','replace')
# Levels: 0 green, 1 blue, 2 blue/black, 3 black, 4 double black, 5 extreme (EX). Each parser gives (name, level, open, groomed),
# open being True, False or 'part'. A word these tables don't know raises, so a renamed field can't pass as "all closed".
OPEN={'open':True,'OPEN':True,'closed':False,'CLOSED':False,'lower_open':'part','upper_open':'part','partially_open':'part','closed_race_in_progress':False,'open_ski_school_only':False,'hold':False,'on_hold':False}
GROOM={'groomed_pm':True,'groomed_am':True,'Yes':True,'No':False,'groomed':True,'not_groomed':False,'':False,'Groomed AM':True,'Groomed PM':True}
def powder(s):
    m=dict(GreenCircle=0,BlueSquare=1,BlueBlackSquare=2,BlackDiamond=3,DoubleBlackDiamond=4,ExtremeTerrain=5)
    return [(t['Name'],m[t['TrailIcon']],OPEN[t['StatusEnglish']],GROOM[t['Grooming']]) for a in json.loads(s)['MountainAreas'] for t in a['Trails'] if t['TrailIcon'] in m]
def powdr(s):
    m=dict(easiest=0,more_difficult=1,most_difficult=3,extreme=4,extreme_terrain=5)
    return [(t['name'],m[t['difficulty']],OPEN[t['status']],GROOM[t['groom_status']]) for t in json.loads(s) if t['type']=='alpine_trail' and t['difficulty'] in m]
def alta(s):
    m=dict(green=0,blue=1,black=3)
    return [(json.loads('"'+n+'"'),m[d],o=='true',g=='true') for n,o,g,d in re.findall(r'"name":"((?:[^"\\]|\\.)*)","slug":"[^"]*","open":(\w+),"groomed":(\w+),"difficulty":"(green|blue|black)"',s)]
def jackson(s):
    m=dict(GREEN_CIRCLE=0,BLUE_SQUARE=1,DOUBLE_BLUE_SQUARE=2,BLACK_DIAMOND=3,DOUBLE_BLACK_DIAMOND=4)
    return [(t['name'],m[t['trailLevel']],OPEN[t['openingStatus']],GROOM[t['groomingStatus']]) for t in json.loads(s)['trails'].values() if t.get('trailLevel') in m and 'openingStatus' in t]
def aspen(s):
    m=dict(beginner=0,intermediate=1,advanced=3,expert=4,extreme=5)
    return [(t['name'],m[t['difficulty']],bool(t['isOpen'] or t['isDayOpen']),bool(t['isGroomed'])) for a in json.loads(s)['areas'] or [] for t in a['trails'] or [] if t['difficulty'] in m]
PARSE=dict(winterpark=powder,steamboat=powder,abasin=powder,copper=powdr,snowbird=powdr,alta=alta,jackson=jackson,snowmass=aspen,highlands=aspen)
PART={'altabird':('alta','snowbird')}
STAMP=re.compile(r'"(?:UpdateDate|updated_at|updated)":"?(\d{4}-\d\d-\d\d|\d{10}\b)')
def one(k):
    """One resort's runs and the newest date its list gives itself (None if it gives none)."""
    s=get(k);r=PARSE[k](s)
    if len(r)<80:raise ValueError(f'{k}: only {len(r)} runs in the list')
    d=[x if '-' in x else dt.datetime.fromtimestamp(int(x),MT).date().isoformat() for x in STAMP.findall(s)]
    return r,max(d,default=None)
def lists(n):return [t for k in PART.get(n,(n,)) for t in one(k)[0]]
# Names differ a little between the map and the lists. Literal name first ("Crags Run" is not "The Crags"), then looser.
ALIAS={'winterpark':{"Willett's Way":'Willets Way','Johnstone Junction':'Johnstones Junction',"Baldy's":'Baldys Chute',"Jeff's":'Jeffs Chute',**{c+' Chute':'Alphabet Chutes' for c in 'ABCDEFG'}},
 'copper':{'The Taco / Curecanti':'The Taco','Sail Away Glade':'Sail Away Glades'},'altabird':{**{f'Get Serious Chute #{i}':'Get Serious Chutes' for i in(1,2,3)},'Spiney Chutes Area':'Spiney Chutes','Cirque Trail':'Cirque Traverse','Three Bears':'3 Bears','East Baldy Traverse':'East Baldy Traverse (EBT)','West 2nd South On-Ramp':'W. 2nd S. On-Ramp'},
 'abasin':{**{f'Steep Gully {i}':f'SG {i}' for i in range(1,6)},**{f'{x} Tree Chute':'Tree Chutes 1-8' for x in('1st','2nd','3rd','4th','5th','6th','7th','8th')},"David's Run":"1st Alley - David's Run",'4th Alley':'4th Alley (West Alley)','Noth Fork':'North Fork','West Gullly':'West Gully','TB Glade':'TB Glades','Bailey Brothers':'Bailey Bros.','Cabin Glades':'Cabins Glades'},
 'highlands':{'G-0':'G-Zero','Aces & Eights':'Ace\'s & 8"s',"Bob's Glade":"Bob's Glades",'Separator':'Sepperator','Sherwood Forest':'Sherwood Forrest','Why Knot':'Why Not','Exibition':'Exhibition','Riverside Dr.':'Riverside Drive','T-Lazy Catwalk':'T-Lazy-7 Catwalk',"Troyer's Trail":"Troyer's",'Heather-Bedlam':'Heatherbedlam','Jerome':'Jerome Park'},
 'snowmass':{'West I':'West 1 & 2','West II':'West 1 & 2'}}
def norm(s,base=False):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and').replace("'",'');s=re.sub(r'\bst\b\.?','saint',s)
    if base:s=re.sub(r'\([^)]*\)|\b(upper|lower|middle|mid)\b','',s)
    else:s=re.sub(r'\((u|upper)\)',' upper',re.sub(r'\((l|lower)\)',' lower',s))
    w=re.sub(r'[^a-z0-9 ]',' ',re.sub(r'\b(the|run|trail)\b','',s)).split()
    return ' '.join(w if base else sorted(w))
tight=lambda s:re.sub(r'[^a-z0-9]','',re.sub(r'\band\b','n',s.lower().replace('&','and')))
def part(s):
    """Which part of a run a name means: upper, lower, middle or none."""
    w=set(re.findall(r'[a-z]+',s.lower()));return {p for p,q in(('upper',{'upper','u'}),('lower',{'lower','l'}),('middle',{'middle','mid'})) if w&q}
def finder(n,L,names=()):
    """names = all runs on our map, so a run whose lower part has its own line is matched to the rest of it only."""
    own={norm(x) for x in names}
    K=[lambda s:html.unescape(s).strip().lower(),norm,tight,lambda s:norm(s,True)];T=[collections.defaultdict(list) for _ in K]
    for t in L:
        for k,d in zip(K,T):d[k(t[0])].append(t)
    def find(name):
        a=ALIAS.get(n,{}).get(name,name)
        for k,d in zip(K,T):
            if not k(a) or not d.get(k(a)):continue
            t=d[k(a)]
            if d is T[-1]:t=[x for x in t if not part(x[0])] if part(a) else [x for x in t if norm(x[0]) not in own]
            return t
        return []
    return find
def code(ts):
    if not any(t[2] for t in ts):return'c'
    if any(t[2] is not True for t in ts):return'h'
    g=sum(t[3] for t in ts);return'g' if g==len(ts) else'p' if g else'o'
def status(D):
    out={};day=(dt.datetime.now(MT)-dt.timedelta(hours=6)).date().isoformat()
    for n,m in D.items():
        try:
            P=[one(k) for k in PART.get(n,(n,))];L=[t for r,_ in P for t in r]
            if not all(any(t[2] for t in r) for r,_ in P):raise ValueError('nothing open')
            f=finder(n,L,[x[0] for x in m['runs']]);d=min([day]+[x for _,x in P if x])
        except Exception as e:print(f'{n}: list not read ({type(e).__name__}: {e})',file=sys.stderr);continue
        r={}
        for x in m['runs']:
            if x[0] not in('','-') and (t:=f(x[0])):r[x[0]]=code(t)
        out[n]={'d':d,'r':r}
    return out
if __name__=='__main__':
    D=json.load(open(os.environ.get('MAPS_DATA') or os.path.join(HERE,'..','maps','data.json')));s=status(D)
    if not s:sys.exit('no list could be read')
    if os.path.exists(sys.argv[1]):
        try:s={**json.load(open(sys.argv[1])),**s}
        except ValueError:pass
    json.dump(s,open(sys.argv[1],'w'),separators=(',',':'));print({n:dict(collections.Counter(v['r'].values())) for n,v in s.items()})
