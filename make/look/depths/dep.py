import json,urllib.request as u,numpy as np,datetime as D
S={'copper':['415:CO','485:CO'],'winterpark':['335:CO','1186:CO'],'abasin':['505:CO','602:CO'],'steamboat':['457:CO','709:CO','825:CO'],'aspen':['737:CO','1101:CO','542:CO','1326:CO','1141:CO','669:CO'],'jackson':['689:WY','1082:WY'],'altabird':['766:UT']}
def g(t,e):
    q=json.loads(u.urlopen(f'https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets={t}:SNTL&elements={e}&duration=DAILY&beginDate=1995-10-01&endDate=2026-12-26',timeout=100).read())
    return {v['date']:v['value'] for v in q[0]['data'][0]['values'] if v.get('value') is not None} if q and q[0].get('data') else {}
A={}
for m,L in S.items():
    for t in L:
        v=g(t,'SNWD');w=g(t,'WTEQ');A[t]=dict(d=v,w=w)
        if not v:print(m,t,'none');continue
        ks=sorted(v);f=[v[k] for k in ks if k[5:]=='02-01'];x=[v[k] for k in ks if k[5:]=='12-24' and k[:4]!='2026']
        # tops: robust, a 5-day median so one bad reading doesn't count
        top=sorted(((float(np.median([v[k] for k in ks[max(0,i-2):i+3]])),v[k],k,w.get(k)) for i,k in enumerate(ks)),reverse=True)
        yr={};[yr.setdefault(q[2][:4],q) for q in top]
        fw=[w[k] for k in sorted(w) if k[5:]=='02-01'and k>='2002']
        print(m,t,'from',ks[0],'| now',[(k[5:],v.get(k)) for k in('2026-12-22','2026-12-23','2026-12-24','2026-12-25','2026-12-26')],'swe',w.get('2026-12-24'),'| Dec24 med',np.median(x),'| Feb1 med',np.median(f),len(f),'swe',np.median(fw),'| tops',list(yr.values())[:3])
json.dump(A,open('A.json','w'))
