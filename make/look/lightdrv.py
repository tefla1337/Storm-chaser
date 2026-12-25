# light every square whose ground is ready; N at once. lightdrv.py <N> <seconds>
import glob,os,sys,time,subprocess
N,end=int(sys.argv[1]),time.time()+float(sys.argv[2]);P=[];run=set();O=['abasin','altabird','jackson','winterpark','copper','highlands','snowmass','steamboat']
while time.time()<end:
    P=[p for p in P if p.poll() is None];J=[]
    for f in glob.glob('/root/w/gd/*.json'):
        m,ij=os.path.basename(f)[:-5].split('-');i,j=ij.split('_')
        if (m,i,j) not in run and not os.path.exists(f'/root/w/tiles6/{m}-t{i}_{j}-x.json') and os.path.exists(f'/root/w/farr/{m}-15.npy'):J.append((O.index(m),int(j),int(i),m))
    J.sort()
    g={}
    for o,j,i,m in J:g.setdefault(m,[]).append((i,j))
    n=int(open('/root/w/lightn').read())
    while g and len(P)<n:
        m=min(g,key=O.index);t=[g[m].pop(0) for _ in range(min(3,len(g[m])))]
        if not g[m]:del g[m]
        for i,j in t:run.add((m,str(i),str(j)))
        P.append(subprocess.Popen([sys.executable,'/root/w/src/light5.py',m,*[f'{i},{j}' for i,j in t]],stdout=open('/root/w/light.log','a'),stderr=subprocess.STDOUT))
    time.sleep(2)
