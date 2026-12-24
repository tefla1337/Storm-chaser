# the live storm map page with the new look, for all eight maps. patch2.py <in maps dir> <out dir>. FLOW block untouched.
import sys,json,math
from pyproj import Transformer
S,O=sys.argv[1]+'/',sys.argv[2]+'/';s=open(S+'index.html').read();src=open(__file__.replace('patch2.py','patch.py')).read()
flow=s[s.index('const FLOW='):s.index('function hAt(')]
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
# take the page edits from the test copy's script, minus its test-only parts
part=src[src.index('# moving wind:'):src.index('# a Trees switch')];exec(part)
i=s.index('<div><span class="lb">Elevation lines</span>');s=s[:i]+'<div><span class="lb">Trees</span><div class="seg" id="trs"></div></div><div><span class="lb">Light on the snow</span><div class="seg" id="sks"></div></div>'+s[i:]
line=[l for l in src.split('\n') if l.startswith("r(\"seg('ctr'")][0];exec(line)
r('if(st.sk==null)st.sk=1;','if(st.sk==null)st.sk=0;')
r("d:4,s:1,c:0,g:0,l:1,v:1,","d:4,s:1,c:0,g:0,l:0,v:1,t:1,sk:0,")
# trees: one file per map, forgotten when the map changes
r("if(!raw)raw=new Uint16Array(await(await fetch(M.m+'-trees.bin')).arrayBuffer());if(M!=me)return;","const f=await fetch(M.m+'-trees.bin').catch(()=>null);if(!f||!f.ok||M!=me)return;const raw=new Uint16Array(await f.arrayBuffer());if(M!=me)return;")
r("let G=[],raw=null;","let G=[];")
r("async function load(){G.forEach(q=>scene.remove(q.m));G=[];","async function load(){G.forEach(q=>{scene.remove(q.m);q.m.dispose()});G=[];")
L={}
for n,(a,b,c,d,z) in json.load(open('/root/w/sm/make/box.json')).items():
    lo,la=Transformer.from_crs(z,4326,always_xy=True).transform((a+c)/2,(b+d)/2);la=math.radians(la);D=math.radians(-23.41);L[n]={}
    for h in range(8,16):
        ha=math.radians((h+.5-(12+(-lo-105)/15+.005))*15);q=math.sin(la)*math.sin(D)+math.cos(la)*math.cos(D)*math.cos(ha);al=math.asin(q);az=math.atan2(-math.cos(D)*math.sin(ha),math.cos(la)*math.sin(D)-math.sin(la)*math.cos(D)*math.cos(ha));L[n][h]=[round(math.sin(az)*math.cos(al),3),round(math.sin(al),3),round(-math.cos(az)*math.cos(al),3)]
r('const litNow=','const LIT='+json.dumps(L,separators=(',',':'))+';const litNow=')
r("img(m+'-'+litNow()+'.jpg')","img(m+'-'+litNow()+'.webp')")
r("img(m.m+'-'+k+'.jpg')","img(m.m+'-'+k+'.webp')")
r('const q=LIT[h];','const q=LIT[M.m][h];')
# phones: no map draws more trees than Copper's, the one timed on a real phone; and a night hour gets no low sun
r("q.m.count=Math.ceil(q.n*Math.max(small?.16:.35,Math.min(1,near/d)))","q.m.count=Math.ceil(q.n*cap*Math.max(small?.16:.35,Math.min(1,near/d)))")
r("let G=[];const small","let G=[],cap=1;const small");r("const B=new Map,C=250;","cap=small?Math.min(1,945e3/raw.length):1;const B=new Map,C=250;")
r("return st.sk==0&&lit(x)==0?'lit-cloud'","return st.sk==0&&(lit(x)==0||h<7||h>16)?'lit-cloud'")
# after the second-model check: the light on the map is always the one asked for
r("img(m+'-'+litNow()+'.webp')","img(m+'-'+lk0+'.webp')");r(" const g=st.g?'photo':'snow';const[h,b,w,sh]="," const g=st.g?'photo':'snow',lk0=gl?litNow():'lit-cloud';const[h,b,w,sh]=")
r("M.lit=litNow();","M.lit=lk0;");r("TREES.load()}\n $('load')","relight()}TREES.load();\n $('load')")
r("const k=litNow(),m=M;if(k==M.lit)return;const n=++lq;","const k=litNow(),m=M,n=++lq;if(k==M.lit)return;")
r("return st.sk==0&&(lit(x)==0||h<7||h>16)?","return h<7||h>16||st.sk==0&&lit(x)==0?")
r("strip();hourUI();cursor()}}","strip();hourUI();cursor()}$('sks').parentNode.hidden=!gl||!X;relight()}")
# trees with 3D off, or with no 3D at all: flat marks painted on the snow, once per map
r("async function load(){G.forEach(q=>{scene.remove(q.m);q.m.dispose()});G=[];if(!gl)return;const me=M;","let g=null;async function load(){G.forEach(q=>{scene.remove(q.m);q.m.dispose()});G=[];if(g)g.dispose();g=null;const me=M;")
r("const raw=new Uint16Array(await f.arrayBuffer());if(M!=me)return;","const raw=new Uint16Array(await f.arrayBuffer());if(M!=me)return;M.tr=raw;if(!gl||!st.t){M.bk=null;paint()}if(!gl)return;")
r("const g=new THREE.ConeGeometry(","g=new THREE.ConeGeometry(");r("new THREE.Vector3,230)","new THREE.Vector3,290)")
r("async function paint(){","""function treeMarks(x,W,H){const m=M;if(st.g||gl&&st.t||!m.tr)return;if(!m.fl){const c=m.fl=document.createElement('canvas'),k=W/m.R.w/10,t=m.tr;c.width=W;c.height=H;const y=c.getContext('2d');y.fillStyle='#4d625c';for(let i=0;i<t.length;i+=3){const s=Math.max(1.2,t[i+2]*k*.32);y.fillRect(t[i]*k-s/2,t[i+1]*k-s/2,s,s)}}x.drawImage(m.fl,0,0)}
async function paint(){""")
r("bk=[g,o.c==3,sel,sl].join('|')","bk=[g,o.c==3,sel,sl,st.t].join('|')");r("x.drawImage(m.base[g],0,0,W,H);lines(","x.drawImage(m.base[g],0,0,W,H);treeMarks(x,W,H);lines(");r("x.drawImage(m.base[g],0,0,W,H);if(!g){","x.drawImage(m.base[g],0,0,W,H);treeMarks(x,W,H);if(!g){")
r("$('trs').innerHTML=['Off','On']","$('trs').parentNode.hidden=!gl;$('trs').innerHTML=['Flat','3D']");r("c.setAttribute('aria-pressed',i==j));keep();ask()});if(st.sk","c.setAttribute('aria-pressed',i==j));keep();paint();ask()});if(st.sk")
# people who opened the old page have its elevation lines saved as on; start them off once
r("Object.assign(st,JSON.parse(localStorage.wind6||'{}'))","const o=JSON.parse(localStorage.wind6||'{}');if(o.sk==null)delete o.l;Object.assign(st,o)")
r("The snow ground keeps the real trees from the aerial photo and paints the rest white, so it doesn’t show current coverage. The aerial photos are old too: mostly summer, and one past day with snow at Alta and Snowbird.","The snow ground is plain white with single trees where a laser scan from a plane found them, so it doesn’t show current coverage, or glades cut since. The aerial photos are from the summers of 2023 and 2024. The light on the slopes is the sun of December 24, so later in the winter the real shadows are shorter.")
assert s[s.index('const FLOW='):s.index('function hAt(')]==flow
open(O+'index.html','w').write(s)
