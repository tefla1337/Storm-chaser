# asm.sh : the test copy's folder, one light picture (10 am) and no depth folders, split into sets of at most 250 files and 60 MB
D=/home/user/cp2; rm -rf $D; mkdir -p $D; cd /root/w/site2
for f in *; do case "$f" in depths.json|altabird-d*|jackson-d[0-9]*|*-trees.bin|jackson-h.png|altabird-h.png) ;; *lit-*) case "$f" in *lit-10.webp) cp -L "$f" $D/;; esac;; *) cp -L "$f" $D/;; esac; done
echo "{}" > $D/depths.json; cd $D; ls | wc -l; du -sh .; python3 - <<'P'
import os,json,re,collections
G=collections.defaultdict(list)
for f in sorted(os.listdir('.')):
    m=re.match(r'([a-z]+-t\d+_\d+)-(.+)$',f)
    if m:G[m[1]].append((m[2],f))
for k,v in G.items():
    d={};b=b''
    for n,f in v:q=open(f,'rb').read();d[n]=[len(b),len(q)];b+=q;os.remove(f)
    h=json.dumps(d).encode();open(k+'.pack.bin','wb').write(len(h).to_bytes(4,'little')+h+b)
F=sorted(f for f in os.listdir('.') if f!='index.html');S=[[]];n=0
for f in F:
    s=os.path.getsize(f)
    if len(S[-1])>=250 or n+s>58e6:S.append([]);n=0
    S[-1].append(f);n+=s
S[-1].append('index.html');json.dump(S,open('/root/w/sets.json','w'));print([len(s) for s in S])
P
