# new.py: puts the redrawn files (new/) into the test sites without touching the live copy they link to
import os,json,shutil
N='/root/w/new/'
for s in('/root/w/site7/','/root/w/site8/'):
    for f in os.listdir(N):
        if os.path.lexists(s+f):os.remove(s+f)
        os.symlink(N+f,s+f)
c='/home/user/cp2/'
for f in('altabird-tr.bin','data.json','altabird-tiles.json','altabird-fine.json'):shutil.copy(N+f,c+f)
p=c+'altabird-t1_4.pack.bin';b=open(p,'rb').read();n=int.from_bytes(b[:4],'little');H=json.loads(b[4:4+n]);D=b[4+n:];P={k:D[a:a+l] for k,(a,l) in H.items()};print({k:len(v) for k,v in P.items()})
P['cliff.bin']=open(N+'altabird-t1_4-cliff.bin','rb').read();P['rock.webp']=open(N+'altabird-t1_4-rock.webp','rb').read();P['fine.webp']=open(N+'altabird-t1_4-fine.webp','rb').read();o=0;h={};q=b''
for k,v in P.items():h[k]=[o,len(v)];o+=len(v);q+=v
h=json.dumps(h).encode();open(p,'wb').write(len(h).to_bytes(4,'little')+h+q)
