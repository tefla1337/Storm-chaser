import os,time,json,urllib.request,concurrent.futures as cf
os.makedirs('laz',exist_ok=True);C=8<<20;net=cf.ThreadPoolExecutor(36);t0=time.time()
K=['13TCE'+k for k in'4679 4680 4779 4780 4879 4880 4979 4980 4981'.split()]+['13SCD'+k for k in'3834 3835 3836 3934 3936 3937 3938 4038'.split()]
T=[t for t in json.load(open('/home/user/maps/make/look/plan.json')) if any(t['u'].endswith(k+'.laz') for k in K)]
def rng(u,o,e):
    for i in range(9):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':f'bytes={o}-{e}'}),timeout=60).read()
            if len(b)==e-o+1:return o,b
        except Exception as x:time.sleep(20*(i+1) if '429' in str(x) else 1+i)
    raise Exception('range')
def one(t):
    f='laz/'+t['u'].split('_')[-1]
    if os.path.exists(f):return
    s=t['s']
    with open(f+'.p','wb') as h:
        h.truncate(s)
        for x in cf.as_completed([net.submit(rng,t['u'],q,min(q+C,s)-1) for q in range(0,s,C)]):q,b=x.result();h.seek(q);h.write(b)
    os.rename(f+'.p',f);print(f,'%d s'%(time.time()-t0),flush=True)
with cf.ThreadPoolExecutor(3) as p:list(p.map(one,T))
print('DONE')
