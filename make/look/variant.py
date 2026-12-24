# make page copies with tree-shaded sun: variant.py -> v/{old,p6,p8,p10}
import json,os,shutil,re,numpy as np
from PIL import Image
D0=json.load(open('sm/maps/data.json'));TS={m:json.load(open(f'ts/{m}.json')) for m in D0};CUT=[[2,1],[2.7,1.5],[4.7,3.3],[6.4,5.3]];s0=open('sm/maps/index.html').read()
for tag,p in(('old',None),('p6','0.6'),('p8','0.8'),('p10','1.0')):
    o=f'v/{tag}/maps';os.makedirs(o,exist_ok=True);os.makedirs(f'v/{tag}/data',exist_ok=True)
    for f in os.listdir('sm/maps'):
        if f not in('index.html','data.json') and not os.path.lexists(o+'/'+f):os.symlink('/root/w/sm/maps/'+f,o+'/'+f)
    if not os.path.lexists(f'v/{tag}/data/storm.json'):os.symlink('/root/w/storm-live.json',f'v/{tag}/data/storm.json')
    D=json.loads(json.dumps(D0));s=s0;C=CUT
    if p:
        C=[]
        for q in range(4):
            a=sorted((x['t'][q][0] for m in D0 for x in D0[m]['areas']),reverse=True);b=sorted((TS[m][p]['A'+x['n']][q][0] for m in D0 for x in D0[m]['areas']),reverse=True);c=[]
            for k in(0,1):
                n=sum(v>=CUT[q][k] for v in a);c.append(round((b[n-1]+b[n])/2+1e-9,2) if b[n-1]>b[n] else b[n-1])
            C.append(c)
        for m in D:
            for x in D[m]['areas']:x['t']=TS[m][p]['A'+x['n']]
            for r in D[m]['runs']:
                if len(r)>4 and r[4] and 'R'+r[0] in TS[m][p]:r[4][3]=TS[m][p]['R'+r[0]]
        assert s.count('CUT=[[2,1],[2.7,1.5],[4.7,3.3],[6.4,5.3]]')==1;s=s.replace('CUT=[[2,1],[2.7,1.5],[4.7,3.3],[6.4,5.3]]','CUT='+json.dumps(C,separators=(',',':')))
    open(o+'/index.html','w').write(s);json.dump(D,open(o+'/data.json','w'),separators=(',',':'),ensure_ascii=False);print(tag,C)
