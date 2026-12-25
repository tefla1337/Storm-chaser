# Level the squares with each other. level5.py <map>
# ground5.py shifts each square onto the older 1 m ground by its middle difference; where that ground is off, the square ends up a step below its neighbours. Undo that part, once per square
import glob,json,sys,numpy as np
m=sys.argv[1];F=sorted(glob.glob(f'/root/w/gd/{m}-*.json'));I=[json.load(open(f)) for f in F];o=[next((q[2] for q in i if len(q)==3),None) for i in I];c=np.median([v for v in o if v is not None]);print(m,'middle shift %.2f'%c)
for f,i,v in zip(F,I,o):
    if v is not None and abs(v-c)>.12 and not any(q[0]=='level' for q in i):
        p=f[:-5]+'.npy';g=np.load(p);np.save(p,(g+(v-c)).astype(g.dtype));i.append(['level',round(v-c,2)]);json.dump(i,open(f,'w'));print(f[11:],'raised %.2f m'%(v-c))
