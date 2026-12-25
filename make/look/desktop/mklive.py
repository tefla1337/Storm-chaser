# mklive.py <mkfine output> <maps folder>: puts the squares and <map>-fine.json beside the page
import sys,json,glob,os,re,shutil
from collections import defaultdict
A,B=sys.argv[1:];D=defaultdict(dict);n=0
for f in sorted(glob.glob(A+'/*-t*_*.json')):
    m,k=re.match(r'(\w+)-t(\d+_\d+)\.json',os.path.basename(f)).groups();s=json.load(open(f))['s']
    if len(s)-s.count('4')<12:continue   # a few steep yards aren't worth another file and mesh
    D[m][k]=s;g=f'{m}-t{k}-fine.webp';shutil.copyfile(f'{A}/{g}',f'{B}/{g}');n+=os.path.getsize(f'{B}/{g}')
for m,d in D.items():json.dump(d,open(f'{B}/{m}-fine.json','w'),separators=(',',':'))
print({m:len(d) for m,d in D.items()},round(n/1e6,1),'MB')
