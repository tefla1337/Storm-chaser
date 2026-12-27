# mkcopy.py <out>: the test copy in packs (claude.ai takes 512 files and 256 MB, and no .bin). One pack a square, its 3D rock apart
import os,re,sys,json,gzip,glob,shutil,math,struct
S='/home/user/w/site/';O=sys.argv[1];MAPS='copper winterpark abasin steamboat highlands altabird jackson'.split()
shutil.rmtree(O,ignore_errors=True);os.makedirs(O+'/p');G={};loc=json.load(open(S+'local.json'))
near={m:[(b['x'],b['y']) for b in json.load(open(f'{S}{m}-bld.json'))['b'] if b.get('n') and b['k']!='wc']+[(l['x'],l['y']) for l in loc.get(m,[])] for m in MAPS}
C=[]
for f in glob.glob(S+'*-cliff.bin'):
    f=os.path.basename(f);m,i,j=re.match(r'(\w+)-t(\d+)_(\d+)',f).groups();x,y=int(i)*768+384,int(j)*768+384
    C.append((min(max(abs(x-a),abs(y-b)) for a,b in near[m]),os.path.getsize(S+f),f))
C.sort();keep=set();n=0
for d,z,f in C:
    if n+z>62e6:break
    keep.add(f);n+=z
print('3D rock squares',len(keep),'of',len(C))
for f in sorted(os.listdir(S)):
    if os.path.isdir(S+f) or f in('index.html','three.min.js') or re.match(r'm\d\.jpg',f) or f.endswith('.woff2') or f.startswith('snowmass'):continue
    if f.endswith('-cliff.bin'):
        if f in keep:G['c-'+f[:-10]]=[f]
        continue
    if '-lit-' in f and not re.search(r'-lit-(10|15|cloud)\.webp$',f):continue
    m=re.match(r'(\w+?)-(t\d+_\d+)-',f)
    if re.fullmatch('('+'|'.join(MAPS)+r')-h\.png',f):continue
    k='r-'+f[:-10] if f.endswith('-rock3.bin') else m[1]+'-'+m[2] if m else next((q for q in MAPS if f.startswith(q+'-')),'all')
    G.setdefault(k,[]).append(f)
# neighbours share a pack: four squares, or two of rock
g2={}
for k,L in G.items():
    q=re.match(r'(c-|r-)?(\w+)-t(\d+)_(\d+)$',k)
    n=f"{q[1] or 's-'}{q[2]}-{int(q[3])//2}{int(q[4])//(1 if q[1]=='c-' else 2)}" if q else k
    g2.setdefault(n,[]).extend(L)
G={re.sub('winterpark','w',re.sub('altabird','a',re.sub('steamboat','s',re.sub('highlands','h',re.sub('jackson','j',re.sub('copper','c',re.sub('abasin','b',k))))))):L for k,L in g2.items()}
PK={}
for k,L in G.items():
    h={};b=b''
    for f in L:
        x=open(S+f,'rb').read()
        if f=='depths.json':x=b'{}'
        z=0
        if f.endswith(('.json','-h.bin','-tr.bin','-trees.bin')):
            y=gzip.compress(x,6,mtime=0)
            if len(y)<len(x)*.92:x,z=y,1
        h[f]=[len(b),len(x),z];b+=x;PK[f]=k
    j=json.dumps(h,separators=(',',':')).encode();open(f'{O}/p/{k}.wasm','wb').write(struct.pack('<I',len(j))+j+b)
SH=r"""<head><script>
// test copy: the map's files come in packs, PK says which pack holds a file. Only three of the hours of painted light are here
{const PK=/*PK*/,W={},T={};const fetch0=window.fetch.bind(window);
 const nm=u=>{let s=String(u&&u.url||u).split('/').pop();s=s.replace(/-lit-(\d+)\.webp$/,(_,h)=>'-lit-'+(+h<13?10:15)+'.webp');return PK[s]!=null?s:null};
 const pack=k=>W[k]??=fetch0('p/'+k+'.wasm').then(r=>{if(!r.ok)throw Error(k);return r.arrayBuffer()}).then(b=>{const n=new DataView(b).getUint32(0,true);return{b,o:4+n,h:JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)))}}).catch(e=>{delete W[k];throw e});
 const TY={webp:'image/webp',png:'image/png',jpg:'image/jpeg',json:'application/json'};
 const get=async n=>{const k=PK[n],p=await pack(k);clearTimeout(T[k]);T[k]=setTimeout(()=>{delete W[k]},15000);const[a,l,z]=p.h[n],q=new Uint8Array(p.b,p.o+a,l),t=TY[n.split('.').pop()]||'application/octet-stream';return z?new Response(new Blob([q]).stream().pipeThrough(new DecompressionStream('gzip'))).blob().then(b=>new Blob([b],{type:t})):new Blob([q],{type:t})};
 const gone=/\.(bin|webp|png|jpg|json)$/;
 window.fetch=(u,o)=>{const n=nm(u);return n?get(n).then(b=>new Response(b)):gone.test(String(u&&u.url||u).split('?')[0])?Promise.resolve(new Response('',{status:404})):fetch0(u,o)};
 const d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(HTMLImageElement.prototype,'src',{get:d.get,set(v){const n=nm(v);if(!n||/^(blob|data):/.test(v))return d.set.call(this,v);get(n).then(b=>{const u=URL.createObjectURL(b);this.addEventListener('load',()=>setTimeout(()=>URL.revokeObjectURL(u),20000),{once:true});d.set.call(this,u)},()=>this.dispatchEvent(new Event('error')))}})}
</script>"""
b=open('/home/user/w/live/storm.json','rb').read();c=open('/home/user/w/live/bands.json','rb').read()
for n,x in(('storm.json',b),('bands.json',c)):
    j=json.dumps({n:[0,len(x),0]}).encode();open(f'{O}/p/{n[:-5]}.wasm','wb').write(struct.pack('<I',len(j))+j+x);PK[n]=n[:-5]
t=open(S+'index.html',encoding='utf-8').read();assert t.count('<head>')==1
t=re.sub(r'<title>.*?</title>','<title>Storm maps with lodges, a test copy</title>\n<meta name="claude:search" content="Seven 3D ski mountain maps with the lodges, food huts, patrol huts and restrooms drawn in as 3D buildings. Name tags over the roofs open a short note on each one, and a menu flies to any of them. A test copy of the storm maps, not the live page.">',t,count=1,flags=re.S)
t=t.replace('<head>',SH.replace('/*PK*/',json.dumps(PK,separators=(',',':'))),1)
BAR='''<div id="tb"><b>Test copy: lodges on the maps.</b> <span>Fly to</span> <button data-g="copper|The Aerie">The Aerie, Copper</button><button data-g="altabird|The Nest">The Nest, Snowbird</button><button data-g="altabird|Watson Shelter">Watson Shelter, Alta</button><button data-g="jackson|Corbet's Cabin">Corbet’s Cabin, Jackson</button><button data-g="steamboat|Four Points Lodge">Four Points, Steamboat</button><button id="tbo" aria-pressed="true">Buildings on</button></div>
<style>#tb{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:0 0 10px;font-size:15px}#tb b{flex-basis:100%}#tb button{font:600 14px/1.1 Barlow,system-ui,sans-serif;min-height:40px;padding:0 11px;border:1px solid #12382e;border-radius:8px;background:#fff;color:#12382e;cursor:pointer}#tb button:focus-visible{outline:3px solid #ff5fa2}#tbo[aria-pressed=true]{background:#12382e!important;color:#fff!important}</style>
<script>{const E=i=>document.getElementById(i);let go=0;E('tb').onclick=async e=>{const b=e.target.closest('button');if(!b||!window.BLD)return;if(b.id=='tbo'){const v=b.getAttribute('aria-pressed')!='true';b.setAttribute('aria-pressed',v);b.textContent='Buildings '+(v?'on':'off');BLD.set(v?1:0);return}
 const[m,n]=b.dataset.g.split('|'),me=++go,s=E('mt');const mv=[...s.options].find(o=>o.value==m||o.value==m+':'+(n=='The Nest'?'Snowbird':'Alta')).value;E('tb').scrollIntoView({block:'start'});if(s.value!=mv){s.value=mv;s.dispatchEvent(new Event('change',{bubbles:true}))}
 for(let i=0;i<200&&me==go;i++){const o=[...E('sps').options].find(o=>o.textContent==n);if(o&&s.value==mv&&!E('load').textContent&&document.querySelector('#map canvas')?.dataset.drawn==m){E('sps').value=o.value;E('sps').dispatchEvent(new Event('change'));return}await new Promise(r=>setTimeout(r,150))}}}</script>
'''
assert t.count('<section class="stick">')==1;t=t.replace('<section class="stick">','<section class="stick">'+BAR)
t=t.replace('href="../"','hidden',1)
t=re.sub(r'<script[^>]*src="https?://[^>]*></script>','',t)
open(O+'/index.html','w',encoding='utf-8').write(t)
for f in os.listdir(S):
    if f.endswith('.woff2') or f=='three.min.js' or re.match(r'm\d\.jpg',f):shutil.copy(S+f,O)
z=[os.path.getsize(os.path.join(d,f)) for d,_,F in os.walk(O) for f in F];print(len(z),'files',round(sum(z)/1e6,1),'MB, largest',round(max(z)/1e6,1))
