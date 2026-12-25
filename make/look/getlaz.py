import json,os,time,threading,urllib.request,concurrent.futures as cf
T=[t for t in json.load(open('/root/w/plan-full.json')) if 'CONMGaps' in t['u']];C=8<<20;t0=time.time();got=[0];net=cf.ThreadPoolExecutor(44)
o={m:k for k,m in enumerate(['highlands','snowmass','steamboat'])};T.sort(key=lambda t:o[t['m'][0][0]]);print(len(T),sum(t['s'] for t in T)/1e9,flush=True)
def rng(u,o,e):
    for i in range(9):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':f'bytes={o}-{e}'}),timeout=60).read()
            if len(b)==e-o+1:got[0]+=len(b);return o,b
        except Exception as x:time.sleep(20*(i+1) if '429' in str(x) else 1+i)
    raise Exception('range')
def one(t):
    f='/root/w/laz2/'+t['u'].split('/')[-1]
    if os.path.exists(f) or os.path.exists('/root/w/sp/'+os.path.basename(f)+'.ok'):return
    s=int(urllib.request.urlopen(urllib.request.Request(t['u'],method='HEAD'),timeout=60).headers['Content-Length'])
    with open(f+'.p','wb') as h:
        h.truncate(s)
        for x in cf.as_completed([net.submit(rng,t['u'],q,min(q+C,s)-1) for q in range(0,s,C)]):q,b=x.result();h.seek(q);h.write(b)
    os.rename(f+'.p',f);print(os.path.basename(f),'%.1f GB %d s'%(got[0]/1e9,time.time()-t0),flush=True)
with cf.ThreadPoolExecutor(5) as p:
    for r in [p.submit(one,t) for t in T]:
        try:r.result()
        except Exception as e:print('FAIL',e,flush=True)
print('DONE',flush=True)
