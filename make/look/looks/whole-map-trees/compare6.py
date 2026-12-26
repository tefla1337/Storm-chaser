# compare6.py <page from moretrees.py> <out>: the test copy that shows the live trees (<map>-tr-live.bin) beside the new ones
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]);t=t.replace(a,b)
# the test copy's banner, buttons and split view (run inside patchcliff.py)
import json
VW=json.load(open('/root/w/scripts/views6.json'))
r('<section class="stick"><div id="map"','''<section class="stick"><div id="cmp"><p><b>Trees test copy, for a computer.</b> Left of the line are the trees on the live map now. Right are trees found by reading the laser scan again across all of Alta and Snowbird: about 356,000, up from 212,000. Most of the new ones are small or stand on cliff edges. Gone are old “trees” that were really rocks, roofs or chairs. The scan is from 2018, so trees that grew or came down since then aren’t right.</p><p><b>New name:</b> The Wave at Snowbird, shown on both sides. The light is always 10 am on December 24, and the forecast is a saved one, so don’t plan from it.</p><p class="ph" hidden>This is a phone or tablet, so you see the new trees only. Open it on a computer to compare.</p><div class="r"><span class="g" id="cgo"></span><span class="g" id="cmo"></span><label class="g">Line <input id="cx" type="range" min="0" max="100" value="50"></label><span id="cst" role="status"></span></div></div><div id="map"''')
r("<title>Where the wind leaves snow</title>","<title>Trees test, Alta and Snowbird</title><meta name=\"claude:search\" content=\"3D ski map of Alta and Snowbird with a line to slide across the view: the live map’s trees on one side, trees read again from the laser scan on the other. A test page with a saved forecast, made for a computer.\">")
r('href="../"','href="https://tefla1337.github.io/Storm-chaser/"')
r('<div id="load">Loading the mountain</div>','<div id="load">Loading the mountain</div><div id="cut" hidden><i>Live now</i><b>New trees</b></div>')
r('</head><body>','''<style>#cmp{padding:12px 14px;margin-bottom:10px;border-radius:8px;background:#fff3c4;color:#222;font-size:15px;line-height:1.4}#cmp p{margin:0 0 10px;max-width:75ch}#cmp .r{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center}#cmp .g{display:flex;flex-wrap:wrap;gap:6px;align-items:center}#cmp button{font:inherit;font-weight:600;padding:7px 13px;border:1px solid #8a7a3a;border-radius:8px;background:#fffdf2;color:#222;cursor:pointer}#cmp button[aria-pressed=true]{background:#1d3557;color:#fff;border-color:#1d3557}#cmp input{width:min(340px,70vw)}#cut{position:absolute;top:0;bottom:0;width:0;border-left:2px solid #fff;box-shadow:0 0 0 1px rgba(0,0,0,.45);z-index:3;pointer-events:none}#cut i,#cut b{position:absolute;top:64px;font:600 15px Barlow,sans-serif;background:rgba(20,30,45,.85);color:#fff;padding:4px 10px;border-radius:6px;white-space:nowrap}#cut i{right:10px}#cut b{left:10px}#cut[hidden]{display:none}</style></head><body>''')
r("window.TREES=TREES;if(location","""window.TREES=TREES;
{const P=%s;window.CMPP=P;const cut=$('cut'),ph=matchMedia('(pointer:coarse)').matches||!gl;let mode=ph?1:2,x=.5;
const side=y=>{window.TSIDE=y};
if(gl){const f=R3.render.bind(R3);let inn=0;R3.render=(a,b)=>{if(b!==cam||R3.getRenderTarget()||inn)return f(a,b);inn=1;try{if(mode!=2){window.CMPS=mode;f(a,b)}else{const w=box.clientWidth,h=box.clientHeight,k=Math.round(w*x);R3.setScissorTest(true);window.CMPS=0;R3.setScissor(0,0,k,h);f(a,b);window.CMPS=1;R3.setScissor(k,0,w-k,h);f(a,b);R3.setScissorTest(false)}}finally{inn=0}}}
FINE.hold=1;window.CMPside=side;const stat=()=>{$('cst').textContent=(ui.m!=M?.m&&(ui.m=M?.m,ui()),ph)?'':M&&M.m!='altabird'?'Jackson has one set of trees, so both sides are the same.':TREES.sets<2?'Loading the trees.':''},ui=()=>{cut.hidden=mode!=2||M&&M.m!='altabird';cut.style.left=x*100+'%%';[...$('cmo').children].forEach((b,i)=>b.setAttribute('aria-pressed',[2,0,1][i]==mode));$('cx').disabled=mode!=2;stat()};window.oncliff=stat;
$('cmo').innerHTML=['Split','Live now','New trees'].map(q=>`<button>${q}</button>`).join('');[...$('cmo').children].forEach((b,i)=>b.onclick=()=>{mode=[2,0,1][i];ui();ask()});if(ph){$('cmo').hidden=true;$('cx').parentNode.hidden=true;document.querySelector('#cmp .ph').hidden=false}
$('cx').oninput=e=>{x=e.target.value/100;ui();ask()};
let fk=0;const fly=(p,n=0,k)=>{if(!n)k=++fk;else if(k!=fk)return;const w=p[5]||'jackson';if(st.m!=w){const o=[...$('mt').options].find(o=>o.value.split(':')[0]==w);$('mt').value=o.value;$('mt').dispatchEvent(new Event('change'))}if(!M||M.m!=w){if(n<200)setTimeout(()=>fly(p,n+1,k),150);return}if(!M||M.so===undefined&&n<4){if(n<200)setTimeout(()=>fly(p,n+1,k),150);return}const plain=()=>{if(k==fk&&(st.c!=4||st.v)){st.v=0;st.c=4;draw()}};plain();[700,2000,4000].forEach(t=>setTimeout(plain,t));ctl.target.set(p[1][0],hBase(...p[1])+p[3],p[1][1]);cam.position.set(p[2][0],hBase(...p[2])+p[4],p[2][1]);ctl.update();ask()};window.CMPF=p=>fly(p);
$('cgo').innerHTML=P.map(p=>`<button>${p[0]}</button>`).join('');[...$('cgo').children].forEach((b,i)=>b.onclick=()=>fly(P[i]));ui();setInterval(stat,1500);if(!ph){const t=setInterval(()=>{if(M&&M.m&&box.querySelector('canvas')?.dataset.drawn){clearInterval(t);if(!fk)fly(P[0]);$('cmp').scrollIntoView({block:'start'})}},200)}}
if(location"""%json.dumps(VW))
r("LOOKS.pre();TREES.cull();","window.CMPside&&CMPside(window.CMPS);LOOKS.pre();TREES.cull();")
r("st={m:'copper'","st={m:'altabird'");r("if(!D[st.m])st.m='copper'","if(!D[st.m])st.m='altabird'")
r("'../data/storm.json'","'storm.json'",3);r("q.includes(o.m)?o.m:'copper',j=","q.includes(o.m)&&(o.m=='jackson')?o.m:'altabird',j=");r("fetch('../data/bands.json'","fetch('bands.json'");r('age<14*36e5)FS=q','age<4000*36e5)FS=q')
i=t.index("const litNow=()=>");j=t.index("};",i)+2;t=t[:i]+"const litNow=()=>'lit-10';"+t[j:]   # the copy carries one light picture
# the test copy keeps each square's files in one pack, so there are fewer files to send: 4 bytes header length, {name:[start,length]}, the files
r("scene.add(F.cl);hour(F);ask()}","scene.add(F.cl);hour(F);if(window.oncliff)oncliff();ask()}")
r("img2=u=>new Promise(","img2=u=>PK.is(u)?PK.pic(u):new Promise(")
r("fetch(`${s.m}-t${F.i}_${F.j}-cliff.bin`,{signal:a.signal})","PK.file(`${s.m}-t${F.i}_${F.j}-cliff.bin`).then(b=>({ok:!!b,arrayBuffer:()=>b.arrayBuffer()}))")
r("const early=u=>{","""const PK=(()=>{const X=new Map,re=/^([a-z]+-t\\d+_\\d+)-(.+)$/,load=k=>{let p=X.get(k);if(!p){p=fetch(k+'.pack.bin').then(r=>{if(!r.ok)throw Error(k);return r.arrayBuffer()}).then(b=>{const n=new DataView(b).getUint32(0,true);return{b,o:4+n,d:JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)))}});p.catch(()=>X.delete(k));X.set(k,p);if(X.size>14)X.delete(X.keys().next().value)}return p};
const file=async u=>{const[,k,f]=re.exec(u),q=await load(k),e=q.d[f];return e?new Blob([new Uint8Array(q.b,q.o+e[0],e[1])],{type:/png$/.test(f)?'image/png':/webp$/.test(f)?'image/webp':'application/octet-stream'}):null};
return{is:u=>re.test(u),file,pic:async u=>{const b=await file(u);if(!b)throw Error(u);const i=await createImageBitmap(b,{premultiplyAlpha:'none',colorSpaceConversion:'none'}),c=document.createElement('canvas');c.width=i.width;c.height=i.height;c.getContext('2d',{willReadFrequently:/h\\.png|rock|fine/.test(u)}).drawImage(i,0,0);i.close();return c}}})();const early=u=>{""")

# two tree lists: S=1 the new one, S=0 the live one, S=2 a mountain with only one
r("let g=null;async function load(){G.forEach(","let g=null;async function load(){const me=M;await one('-tr.bin',M.m=='altabird'?1:2);if(M==me&&M.m=='altabird')await one('-tr-live.bin',0)}async function one(file,S){if(S){G.forEach(")
r("g=null;const me=M;const f=await fetch(M.m+'-tr.bin')","g=null}const me=M;const f=await fetch(M.m+file)")
r("M.tr=raw;if(!gl||!st.t){M.bk=null;paint()}","if(S){M.tr=raw;if(!gl||!st.t){M.bk=null;paint()}}")
r("  g=new THREE.ConeGeometry(1,1,small?5:6,1,true);g.translate(0,.5,0);","  if(S||!g){g=new THREE.ConeGeometry(1,1,small?5:6,1,true);g.translate(0,.5,0)}")
r("G.push({m,c,n:a.length})","G.push({m,c,S,n:a.length})")
r("q.m.visible=on&&F.intersectsSphere(SP)","q.m.visible=on&&(q.S==2||q.S==(window.TSIDE??1))&&F.intersectsSphere(SP)")
r("const k=()=>G.reduce((a,q)=>a+q.n,0)+","const k=()=>(window.TSIDE??1)+'t'+G.reduce((a,q)=>a+q.n,0)+")
r("q.m.visible=on&&Math.hypot(","q.m.visible=on&&(q.S==2||q.S==(window.TSIDE??1))&&Math.hypot(")
r("return{load,cull,sun,seat,","return{get sets(){return new Set(G.map(q=>q.S)).size},load,cull,sun,seat,")
# each side keeps its own shadow picture, so sliding the line doesn't draw both again
r("function shade(s){const T=ctl.target,D=","let sbn=1;const sbk={};function shade(s){const b=window.TSIDE??1;if(b!=sbn){sbk[sbn]={rt,key,s:[0,1,2].map(i=>LU['s'+i].value.clone()),z:LU.sz.value.clone()};sbn=b;const q=sbk[b];rt=q?q.rt:null;key=q?q.key:'';if(rt){LU.sh.value=rt.depthTexture;[0,1,2].forEach(i=>LU['s'+i].value.copy(q.s[i]));LU.sz.value.copy(q.z)}}const T=ctl.target,D=")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('compare ok')
