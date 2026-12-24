# Made-up storm files for testing the storm view. python3 mkstorm.py <out folder>
import json,sys,datetime as dt
KEY='copper winterpark abasin steamboat snowmass highlands altabird jackson'.split()
def mk(run,f,tested=('copper','winterpark')):
    r=dt.datetime.fromisoformat(run.replace('Z','+00:00'));h=[]
    for i in range(1,49):
        t=r+dt.timedelta(hours=i);loc=(t-dt.timedelta(hours=8))   # hour start, MST
        d,mph,snow,sun,temp=f(i,loc);h.append(dict(t=t.strftime('%Y-%m-%dT%H:%MZ'),dir=d%360,mph=mph,snow=snow,sun=sun if 8<=loc.hour<16 else 0,temp=temp))
    return {'run':run,'gaps':0,'maps':{k:{'tested':k in tested,'hours':h} for k in KEY}}
RUN='2026-12-23T18:00Z'
C={
 'west':mk(RUN,lambda i,l:(270,28,.5 if 8<i<20 else 0,800,15)),
 'front':mk(RUN,lambda i,l:(225 if i<14 else 310,20,.4 if 6<i<22 else 0,100,15)),
 'swirl':mk(RUN,lambda i,l:([0,120,240][i%3],20,.4 if 6<i<26 else 0,0,15)),
 'dry':mk(RUN,lambda i,l:(90,30,0,900,40)),
 'cloudydry':mk(RUN,lambda i,l:(90,30,.01,0,20)),
 'allday':mk(RUN,lambda i,l:(355,15,.3,0,8)),
 'calm':mk(RUN,lambda i,l:(10,5,.5 if i<20 else 0,850,8)),
 'night':mk('2026-12-24T06:00Z',lambda i,l:(270,28,.5 if i<9 else 0,800,15)),
 'spring':mk('2027-03-20T18:00Z',lambda i,l:(270,10,0,900,45)),
}
C['after']=mk(RUN,lambda i,l:(225,22,.5 if i<18 else 0,800,15) if i<20 else (315,45,0,800,15))
C['turnday']=mk(RUN,lambda i,l:(225,22,.4 if i<18 else 0,100,15) if i<20 else (315,18,0,100,15))
C['halves']=mk(RUN,lambda i,l:(270,15,.06 if i<20 else .08,0,15))
C['lightthenblow']=mk(RUN,lambda i,l:(225,8,.4 if i<18 else 0,800,15) if i<20 else (315,45,0,800,15))
C['lightturn']=mk(RUN,lambda i,l:(225,8,.4 if i<18 else 0,100,15) if i<20 else (45,22,0,100,15))
C['warmnight']=mk(RUN,lambda i,l:(270,15,.4 if i<14 else 0,800,39 if i<14 else 30))
C['text']=mk(RUN,lambda i,l:(270,15,'x',800,20))
C['corrected']=json.loads(json.dumps(C['after']))
for k,v in C['corrected']['maps'].items():
    v['dirTested']=k not in('steamboat','highlands')
    for x in v['hours']:x['mph']=13
C['uncorrected']=json.loads(json.dumps(C['corrected']));[v.pop('dirTested') for v in C['uncorrected']['maps'].values()]
C['utah']=json.loads(json.dumps(C['west']));U=C['utah']['maps'];U['alta']=json.loads(json.dumps(mk(RUN,lambda i,l:(180,30,.5 if 8<i<20 else 0,800,15))['maps']['altabird']));U['alta'].update(side='good',speed='fair',source='University of Utah')
for v in U['copper']['hours']:v['gust']=55
C['oneturn']=mk(RUN,lambda i,l:(200 if i<14 else 330,20,.4 if 6<i<22 else 0,100,15))
C['burst']=mk(RUN,lambda i,l:(270,45 if 9<i<13 else 10,.37 if 9<i<13 else .2 if i<20 else 0,0,15))
C['opposed']=mk(RUN,lambda i,l:(90 if i<12 else 270,35,.4 if i<19 else 0,0,15))
C['rotate']=mk(RUN,lambda i,l:(135*i,25,.4 if i<19 else 0,0,15))
C['circle']=mk(RUN,lambda i,l:((180+360*(i-7)/12)%360,25,.4 if 7<=i<19 else 0,0,15))
C['four']=mk(RUN,lambda i,l:((225+45*(i-9),35,.29) if 9<=i<13 else (270,6,.2 if 13<=i<18 else 0))+(0,15))
C['small']=mk(RUN,lambda i,l:(292.5,45,.18 if 8<=i<13 else 0,0,15))
C['sw']=mk(RUN,lambda i,l:(225,25,.4 if i<19 else 0,0,15))
C['swwest']=mk(RUN,lambda i,l:(225 if i<9 else 270,25,.3 if i<19 else 0,0,15))
C['northwest']=mk(RUN,lambda i,l:(315,25,.4 if i<19 else 0,0,15))
C['swdry']=mk(RUN,lambda i,l:(225,35,0,800,15))
C['swrough']=json.loads(json.dumps(C['sw']));C['swrough']['maps']['steamboat'].update(side='rough',speed='good')
def lit(f,q):return mk(RUN,lambda i,l:f(i)[:3]+(q[l.hour-8] if 8<=l.hour<=14 else 0,f(i)[3]))
NEW=lambda i:(270,20,.4 if i<19 else 0,15);DRY=lambda i:(270,8,0,15);CALM=lambda i:(270,6,.4 if i<19 else 0,15);BLOW=lambda i:(225,32,.4 if i<19 else 0,15)
for n,q in dict(flat=[0]*7,most=[0,0,500,0,0,0,500],am=[0,0,0,700,700,700,700],pm=[700,700,700,700,0,0,0]).items():
    for k,f in dict(new=NEW,dry=DRY,calm=CALM,blow=BLOW).items():C[f'l{n}{k}']=lit(f,q)
for n,q in dict(am=[0,0,0,700,700,700,700],pm=[700,700,700,0,0,0,700],flat=[0]*7).items():
    C[f's{n}']=mk('2027-03-20T18:00Z',lambda i,l:(270,10,0,q[l.hour-7] if 7<=l.hour<=13 else 0,45))
C['lnosun']=json.loads(json.dumps(C['lflatnew']))
for v in C['lnosun']['maps'].values():
    for x in v['hours']:x.pop('sun')
C['odd']=json.loads(json.dumps(C['west']));O=C['odd']['maps'];O['highlands'].update(side='unknown',speed=3);O['alta']={'hours':[]};O['snowbird']={'tested':False}
C['rain']=mk(RUN,lambda i,l:(180,35,.01,0,37))
C['dst']=mk('2027-03-13T18:00Z',lambda i,l:(270,20,.2,100,25))
C['nojack']=json.loads(json.dumps(C['west']));del C['nojack']['maps']['jackson'];C['nojack']['maps']['abasin']={'tested':False};C['nojack']['maps']['steamboat']['hours'][30]['temp']=None
C['gaps']=json.loads(json.dumps(C['west']))
for m in C['gaps']['maps'].values():m['hours']=[x for i,x in enumerate(m['hours']) if i not in(10,11,12)];m['hours'][10]['snow']=None
for k,v in C.items():json.dump(v,open(f'{sys.argv[1]}/{k}.json','w'))
