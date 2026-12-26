import json,time,urllib.parse,urllib.request,datetime as dt
import numpy as np
A="https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?"
S=[x for x in json.load(open('stations.json')) if x['stateCode']!='AK']; days=[dt.date(2021,10,31)+dt.timedelta(k) for k in range((dt.date(2026,12,22)-dt.date(2021,10,31)).days+1)]
ix={d.isoformat():i for i,d in enumerate(days)}; out=np.full((len(S),len(days)),np.nan,'f4')
for b in range(0,len(S),40):
    for k in range(6):
        try:
            r=json.load(urllib.request.urlopen(A+urllib.parse.urlencode({"stationTriplets":",".join(x['stationTriplet'] for x in S[b:b+40]),"elements":"PREC","duration":"DAILY","beginDate":str(days[0]),"endDate":str(days[-1]),"periodRef":"START"}),timeout=180)); break
        except Exception as e: print('retry',b,e,flush=True); time.sleep(60)
    pos={x['stationTriplet']:b+i for i,x in enumerate(S[b:b+40])}
    for x in r:
        for v in x['data'][0]['values']:
            if v.get('value') is not None and v['date'][:10] in ix: out[pos[x['stationTriplet']],ix[v['date'][:10]]]=v['value']
    print(b,int(np.isfinite(out[b:b+40]).any(1).sum()),flush=True); time.sleep(4)
np.savez_compressed('sntl.npz',prec=out,start=str(days[0])); json.dump(S,open('sntl.json','w')); print('done')
