"""How many more nights would the 4 am alarm have rung with the snow still to come counted? (backtest.md, "Would a 4 am alarm", added Dec 29 2026)
Run beside a clone of main and the private reports; set the paths below. /tmp/sadir: this branch's hrrr/, blend/, stakes/ and pulled.jsonl unzipped. Needs pygrib. Prints private report values: never publish what it prints."""
import sys,csv,gzip,pathlib,datetime as dt,concurrent.futures as cf,os
sys.path.insert(0,'/home/user/storm-chaser/research'); sys.path.insert(0,'/home/user/storm-chaser/pipeline')
import surprise_alarm as sa, surprise_check as sc
R=pathlib.Path('/tmp/sadir')
code={v:k for k,v in sc.SITES.items()}; code|={'Copper Mountain':'CO070','Arapahoe Basin':'SCEC2','Aspen Snowmass':'SMASS'}
rep={(r['resort'],r['date']):float(r['snow_in']) for r in csv.DictReader(open('/mnt/user-data/uploads/Storm-chaser-main/private/resort_daily_snow.csv')) if r['snow_in'] and r['estimated']!='yes'}
D=sa.load(R); nb={}
for w in sa.WINTERS:
    for r in csv.DictReader(open(R/f'blend/asnow1h/00z/{w}.csv')):
        if r['period_h']=='1' and r['asnow']: nb[r['run_date'],int(r['lead_end_h']),r['site']]=float(r['asnow'])/0.0254
def pull(a): 
    t,f=a
    return a,sa.one_hrrr(t,f)
if __name__=='__main__':
    ends={(w,d):e for w,d,e in sa.mornings()}
    U=[k for k,v in D.items() if sa.uncalled(v)]
    c=[];old=set();hn=set()
    for k in U:
        for s,x in D[k].items():
            B=sa.BAR[s]
            if (x['runs'] is not None and x['runs']>=2/3*B-1e-9) or (x['gauge'] is not None and x['gauge']>=.35*B/6-1e-9):
                hn.add(k); y=rep.get((s,str(k[1])))
                if y is None: continue
                if y>=B-1: old.add(k)
                elif y>=2/3*B: c.append((k,s,y))
    print('uncalled',len(U),'hint nights',len(hn),'ring today (report as stake)',len(old),'candidates',len(c))
    want={(ends[k]-4*sa.H,f) for k,_,_ in c for f in (3,11)}
    with cf.ProcessPoolExecutor(6) as ex: got=dict(ex.map(pull,want))
    new={}
    for k,s,y in c:
        e=ends[k]; n=int((e-e.replace(hour=0))/sa.H); a,b=[(got[e-4*sa.H,f] or {}).get(s) for f in (3,11)]
        N=[nb.get((str(k[1]),h,sa.SITES[s])) for h in range(n,n+8)]
        rest=None if None in (a,b) or None in N else (max(b-a,0)+sum(N))/2
        need=sc.line_at(code[s],rest); print(k[0],k[1],s,'line %.1f'%need,'rest',rest and round(rest,1),'RING' if y>=need else '', 'also old' if k in old else '', 'next report', rep.get((s,str(k[1]+dt.timedelta(1)))) if y>=need else '')
        if y>=need and k not in old:new.setdefault(k[0],set()).add(k)
    print({w:len(v) for w,v in new.items()}); from collections import Counter; print('old',Counter(k[0] for k in old))
