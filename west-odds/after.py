import sys,pathlib,datetime as dt
sys.path[:0]=['research','pipeline']
import numpy as np, west_odds as x
D=pathlib.Path('DATA'); c=x.calls(D,True); hs,hf=x.hs,x.hf
store=hs.same_load(D,set(x.POINT.values())); tot=hs.load_totals(D,"hrrr",[hs.season_name(y) for y in x.WINTERS],{})
num={'nbm':[],'hrrr':[]}
for p,day in zip(c.place,c.day):
  m=dt.date.fromordinal(int(day)); P=x.PLACES[p]; end=dt.datetime(m.year,m.month,m.day,x.END[P],tzinfo=hf.UTC); run,a,b=hf.forecast_window(end,'first24')
  n=hs.same_value(store,x.POINT[P],end,'W1')[0]; h=hf.window_total(tot,f'{run:%Y%m%d%H}',hs.pkey(x.POINT[P],(0,0)),'asnow',a,b)
  num['nbm'].append(np.nan if n is None else n); num['hrrr'].append(np.nan if h is None else h/hs.MM)
for i,P in enumerate(x.PLACES):
  for nm,q in {'all':c.ml>0,'2-5':c.ml<6,'6+':c.ml>=6}.items():
    m=(c.place==i)&q
    s=f"{P} {nm} n={m.sum()} report/number {c.y[m].sum()/c.f[m].sum():.2f}, median report-number {np.median(c.y[m]-c.f[m]):.1f}, beat {np.mean(c.y[m]>c.f[m]):.0%}"
    if P=='Alta': s+=''.join(f"; {k} {c.y[m].sum()/np.array(v)[m].sum():.2f}" for k,v in num.items())
    s+="; by winter "+" ".join(f"{c.y[m&(c.winter==w)].sum()/c.f[m&(c.winter==w)].sum():.2f}" for w in x.WINTERS); print(s)
print('--- Alta, every morning with a report where either says 2"+')
have=x.o.reports(D)['CLN']; R=[]
for y in x.WINTERS:
  m=dt.date(y,11,15)
  while m<=dt.date(y+1,4,15):
    end=dt.datetime(m.year,m.month,m.day,11,tzinfo=hf.UTC); run,a,b=hf.forecast_window(end,'first24')
    n=hs.same_value(store,'CLN-STAKE',end,'W1')[0]; h=hf.window_total(tot,f'{run:%Y%m%d%H}',hs.pkey('CLN-STAKE',(0,0)),'asnow',a,b)
    if m in have and n is not None and h is not None and max(n,h/hs.MM)>=2: R.append((y,m.toordinal()//10,n,h/hs.MM,have[m]))
    m+=x.cm.D1
R=np.array(R); n,h,yy=R[:,2],R[:,3],R[:,4]
for k,v in {'NBM':n,'HRRR':h,'average':(n+h)/2,'average x1.2':(n+h)*.6,'NBM x1.1':n*1.1}.items():
  print(k,len(R),f"said {v.mean():.1f}, came {yy.mean():.1f}, miss {np.abs(v-yy).mean():.2f}",' by winter',[round(float(np.abs(v-yy)[R[:,0]==w].mean()),2) for w in x.WINTERS], f"6+ said {np.mean(np.round(v)>=6):.0%} came {np.mean(yy>=6):.0%}, right {np.mean(yy[np.round(v)>=6]>=6):.0%}, caught {np.mean((np.round(v)>=6)[yy>=6]):.0%}")
rng=np.random.default_rng(0); bl=R[:,1]; u=np.unique(bl); d=np.abs(n-yy)-np.abs((n+h)/2-yy); base=np.abs(n-yy)
B=[(lambda ix:(d[ix].sum()/base[ix].sum()))(np.concatenate([np.flatnonzero(bl==q) for q in rng.choice(u,len(u))])) for _ in range(1000)]
print('average better than NBM by',round(d.sum()/base.sum(),3),np.quantile(B,[.025,.975]).round(3))
