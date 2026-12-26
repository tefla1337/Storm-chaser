# test copy of the seven other mountains in few files. packall.py <site out> <map>... : each square's pictures at one depth in one file, photos small. The average view is in folder dd/<map>-avg, light for 10, 12, 15 and cloudy
import sys,os,glob,re,json,struct,shutil,io,concurrent.futures as cf
from PIL import Image
B=sys.argv[1];MS=sys.argv[2:];os.makedirs(B,exist_ok=True);[shutil.rmtree(f) if os.path.isdir(f) else os.remove(f) for f in glob.glob(B+'/*')];os.makedirs(B+'/p');L='/root/w/live/maps/';ST=json.load(open('/root/w/src/stations.json'));r=lambda x:int(x+.5)
def put(name,fs):
    o=0;h={}
    for n,b in fs:h[n]=[o,len(b)];o+=len(b)
    j=json.dumps(h,separators=(',',':')).encode();open(f'{B}/p/{name}.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(b for _,b in fs))
rd=lambda f:open(f,'rb').read()
def small(f):
    o=io.BytesIO();im=Image.open(f);im.resize((im.width//2,im.height//2),Image.LANCZOS).save(o,'webp',quality=45,method=3);return o.getvalue()
for m in MS:
    for f in glob.glob(L+m+'-*'):
        if not re.search(r'-t\d+_\d+-|-(tiles|fine)\.json|-(h|sun|soft)\.png$|-trees\.bin|-lit-(8|9|11|13|14)\.webp',f):shutil.copy(f,B)
    for f in(m+'-soft.png',m+'-sun.png'):
        if os.path.exists(L+f):shutil.copy(L+f,B)
    for v in('now','avg','rec'):
        d=f'{m}-d{r(ST[m][v]["inch"])}/' if v!='avg' else '';D=f'/root/w/dd/{m}-{v}/';os.makedirs(f'{B}/{d}',exist_ok=True);G={}
        for x in('tiles','fine'):shutil.copy(f'{D}{m}-{x}.json',f'{B}/{d}{m}-{x}.json')
        for f in sorted(glob.glob(f'{D}{m}-t*_*-*.*')):
            if re.search(r'x\.json|photo|lit-(8|9|11|13|14)\.',f):continue
            G.setdefault(re.search(r'-t(\d+)_',f)[1],[]).append((os.path.basename(f),rd(f)))
        for k,fs in G.items():put(f"{d[:-1] or m}-{k}",fs)
    P=sorted(glob.glob(f'{L}{m}-t*-photo.webp'));P=dict(zip(P,cf.ThreadPoolExecutor(2).map(small,P)));put('ph-'+m,[(os.path.basename(f),b) for f,b in P.items()])
for f in glob.glob(L+'*'):
    n=os.path.basename(f)
    if re.match(r'(three|barlow|trees-|m\d\.jpg)',n):shutil.copy(f,B)
for n in('data','status'):d=json.load(open(L+n+'.json'));json.dump({m:d[m] for m in MS},open(f'{B}/{n}.json','w'),separators=(',',':'))
for n in('bands','storm'):shutil.copy(f'/mnt/project-files/wind-loading/points/bands/{n}.json',B)
os.system(f'python3 /root/w/src/mkdepths.py {B}/depths.json '+' '.join(MS))
t=open(L+'index.html').read()
def e(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:80]);t=t.replace(a,b)
q=MS[0];e("st={m:'copper'","st={m:'"+q+"'");e("if(!D[st.m])st.m='copper'","if(!D[st.m])st.m='"+q+"'");e("?o.m:'copper'","?o.m:'"+q+"'");e("q=['copper','winterpark','abasin','steamboat','snowmass','highlands','altabird','jackson']","q="+json.dumps(MS).replace('"',"'"))
e("DP[S.m]?x.replace(","1?x.replace(")
e("img2=u=>new Promise(","img2=u=>packed(u),img0=u=>new Promise(")
e("const early=u=>","""// test copy: a column of squares at one depth comes in one file; the last few files are kept
const PK=new Map,pack=u=>{let p=PK.get(u);PK.delete(u);if(!p){p=fetch(u).then(r=>{if(!r.ok)throw Error(u);return r.arrayBuffer()}).then(b=>{const n=new DataView(b).getUint32(0,true);return{b,n:n+4,h:JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)))}});p.catch(()=>PK.delete(u))}PK.set(u,p);if(PK.size>12)PK.delete(PK.keys().next().value);return p};
async function packed(u){u=u.replace(/^([a-z]+-lit-)(\\d+)/,(a,b,h)=>b+({8:10,9:10,11:12,13:12,14:15}[h]||h));const m=u.match(/^(?:([a-z]+-d\\d+)\\/)?(([a-z]+)-t(\\d+)_\\d+-(.+))$/);if(!m)return img0(u);const q=await pack(m[5]=='photo.webp'?`p/ph-${m[3]}.bin`:`p/${m[1]||m[3]}-${m[4]}.bin`),e=q.h[m[2]];if(!e)throw Error(u);const o=URL.createObjectURL(new Blob([new Uint8Array(q.b,q.n+e[0],e[1])],{type:u.endsWith('png')?'image/png':'image/webp'}));try{const i=await img0(o);if(i.decode)await i.decode().catch(()=>0);return i}finally{URL.revokeObjectURL(o)}}
const early=u=>""")
import re as _r;Q=dict(copper='Copper',winterpark='Winter Park',abasin='A-Basin',steamboat='Steamboat',snowmass='Snowmass',highlands='Highlands',jackson='Jackson');NM=', '.join(Q[m] for m in MS);TT='Snow depth test copy: '+NM;t=_r.sub(r'<title>.*?</title>','<title>'+TT+'</title><meta name="claude:search" content="Test copy of the 3D storm maps for '+NM+', with buttons that redraw steep ground at three snow depths: December 24, an average February 1 and the record.">',t,count=1)
open(B+'/index.html','w').write(t);n=[os.path.join(a,f) for a,_,q in os.walk(B) for f in q];print(len(n),'files',sum(map(os.path.getsize,n))//10**6,'MB, largest',max(map(os.path.getsize,n))//10**6,'MB')
