# copy.py <page from real.py> <out> : the test copy, today's map beside the new one
import sys,json,re
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]);t=t.replace(a,b)
c5=open('/root/w/scripts/compare5.py',encoding='utf-8').read()
P=[["The mountain from the east",[1050,1700],[2350,1500],0,120],["Corbet’s and Tensleep Bowl",[960,1790],[1330,1480],0,230],["Corbet’s, close",[890,1770],[1010,1690],8,95],["Snow and rock, up close",[868,1776],[942,1716],0,44],["Alta Chutes side",[1500,2200],[1900,1750],0,260]]
r('<section class="stick"><div id="map"','''<section class="stick"><div id="cmp"><p><b>More realistic light, snow and rock. Test copy for a computer, Jackson only.</b> Left of the line is the map as it is live now, right is the new one, on the same view. Give it about 15 seconds after each jump to bring in the detail.</p><details><summary>What is measured and what is drawn</summary><p>The snow ripples, sparkle, sky and haze are drawn, not measured, and the ripples stay under about a foot. The rock, ground and trees come from the laser scan. The sun follows December 24 and assumes a clear sky. The forecast is a saved one, so don’t plan from it. Today’s side looks a little better here than on the live map, because it shares the extra ground squares.</p></details><p class="ph" hidden>This is a phone or tablet, so you see today’s map only. Open it on a computer to compare.</p><div class="r"><span class="g" id="cgo"></span></div><div class="r" style="margin-top:8px"><span class="g" id="cmo"></span><label class="g">Line <input id="cx" type="range" min="0" max="100" value="50"></label><label class="g" id="csl">Sun <input id="cs" type="range" min="480" max="900" step="5" value="600"><output id="cso">10:00 am</output></label></div><div class="r" style="margin-top:8px"><span class="g" id="lks"></span></div><p id="cst" style="margin:8px 0 0" aria-live="polite"></p></div><div id="map"''')
r("<title>Where the wind leaves snow</title>","<title>More realistic Jackson map test</title>")
r('href="../"','href="https://tefla1337.github.io/Storm-chaser/"')
r('<div id="load">Loading the mountain</div>','<div id="load">Loading the mountain</div><div id="cut" hidden><i>Today</i><b>New</b></div>')
css=re.search(r"r\('</head><body>','''(.*?)'''\)",c5,re.S)[1].replace('</style>','#cmp{padding:9px 12px;font-size:14px}#cmp p{margin:0 0 6px}#cmp details{margin:0 0 7px}#cmp button{padding:4px 10px;font-size:14px}#cmp .r{gap:6px 14px}#cmp input{width:min(260px,60vw)}</style>');r('</head><body>',css)
r("window.REAL=REAL;","""window.REAL=REAL;
{const P=%s,cut=$('cut'),ph=matchMedia('(pointer:coarse)').matches||!gl;let mode=ph?0:2,x=.5;window.SUNT=10;
const N=[['farther','Real rock farther out',1],['ao','Shade in creases',1],['sun','Live sun',1],['glow','Snow surface',1],['sky','Sky and haze',1],['sharp','Sharper (both sides)',1],['drift','Drifting snow (needs wind on)',0],['shafts','Sun through haze',0]],on={};N.forEach(n=>on[n[0]]=ph?0:n[2]);
const RQn=RQ;let cur=-1;const side=y=>{if(cur===y)return;cur=y;RQn.today=y?0:1;for(const k in on)REAL.on[k]=y?on[k]:0;LU.rx.value.set(...(y?[on.sun,on.glow,on.sky,on.drift]:[0,0,0,0]))};
if(gl){const f=R3.render.bind(R3);let inn=0;R3.render=(a,b)=>{if(b!==cam||R3.getRenderTarget()||inn)return f(a,b);inn=1;RQn.farther=on.farther&&mode!=0?1:0;RQn.sharp=on.sharp&&mode!=0?1:0;RQn.at=on.sun?window.SUNT:null;try{if(mode!=2){side(mode);f(a,b)}else{const w=box.clientWidth,h=box.clientHeight,k=Math.round(w*x);R3.setScissorTest(true);side(0);R3.setScissor(0,0,k,h);f(a,b);side(1);R3.setScissor(k,0,w-k,h);f(a,b);R3.setScissorTest(false)}}finally{inn=0}}}
FINE.hold=1;N.forEach(n=>{const b=document.createElement('button');b.textContent=n[1];b.setAttribute('aria-pressed',!!on[n[0]]);b.onclick=()=>{on[n[0]]=1-on[n[0]];cur=-1;b.setAttribute('aria-pressed',!!on[n[0]]);if(n[0]=='sun')$('csl').hidden=!on.sun;FINE.again();ask()};$('lks').append(b)});if(ph)$('lks').parentNode.hidden=true;
const stat=()=>{const n=FINE.cl.length,w=FINE.all.length;$('cst').textContent=ph?'':!R3.capabilities.isWebGL2?'This browser can’t draw the new look, so both sides are the same.':R3.info.programs.some(p=>p.diagnostics&&!p.diagnostics.runnable)?'Part of the new look can’t be drawn by this computer’s graphics.':w?`Loaded: ${w} squares of fine ground, ${n} with real 3D rock.`:'Loading the fine ground.'};
const ui=()=>{cur=-1;cut.hidden=mode!=2;cut.style.left=x*100+'%%';[...$('cmo').children].forEach((b,i)=>b.setAttribute('aria-pressed',[2,0,1][i]==mode));$('cx').disabled=mode!=2;stat()};window.oncliff=stat;
$('cmo').innerHTML=['Split','Today','New'].map(q=>`<button>${q}</button>`).join('');[...$('cmo').children].forEach((b,i)=>b.onclick=()=>{mode=[2,0,1][i];ui();FINE.again();ask()});if(ph){$('cmo').hidden=true;$('cx').parentNode.hidden=$('csl').hidden=true;document.querySelector('#cmp .ph').hidden=false}
$('cx').oninput=e=>{x=e.target.value/100;ui();ask()};
let sq=0;$('cs').oninput=e=>{const v=+e.target.value,h=v/60|0,m=v%%60;window.SUNT=v/60;$('cso').textContent=`${(h+11)%%12+1}:${String(m).padStart(2,'0')} ${h<12?'am':'pm'}`;clearTimeout(sq);sq=setTimeout(relight,150);ask()};
let fk=0;const fly=(p,n=0,k)=>{if(!n)k=++fk;else if(k!=fk)return;if(!M||M.so===undefined&&n<4){if(n<200)setTimeout(()=>fly(p,n+1,k),150);return}const plain=()=>{if(k==fk&&(st.c!=4||st.v)){st.v=0;st.c=4;draw()}};plain();[700,2000].forEach(t=>setTimeout(plain,t));ctl.target.set(p[1][0],hBase(...p[1])+p[3],p[1][1]);cam.position.set(p[2][0],hBase(...p[2])+p[4],p[2][1]);ctl.update();ask()};
$('cgo').innerHTML=P.map(p=>`<button>${p[0]}</button>`).join('');[...$('cgo').children].forEach((b,i)=>b.onclick=()=>fly(P[i]));ui();setInterval(stat,1500);if(!ph){const t=setInterval(()=>{if(M&&M.m&&box.querySelector('canvas')?.dataset.drawn){clearInterval(t);fly(P[0]);$('cmp').scrollIntoView({block:'start'})}},200)}window.CMPX={fly,P,on,set:(m,v)=>{mode=m;x=v;ui();ask()}}}
"""%json.dumps(P))
r("st={m:'copper'","st={m:'jackson'");r("if(!D[st.m])st.m='copper'","if(!D[st.m])st.m='jackson'")
r("'../data/storm.json'","'../data/storm.json'" if '--nopack' in sys.argv else "'storm.json'",3);r("q.includes(o.m)?o.m:'copper',j=","'jackson',j=");r("m=q.includes(a)?a:","m=");r("fetch('../data/bands.json'","fetch('../data/bands.json'" if '--nopack' in sys.argv else "fetch('bands.json'");r('age<14*36e5)FS=q','age<4000*36e5)FS=q')
i=t.index("const litNow=()=>");j=t.index("};",i)+2;t=t[:i]+"const litNow=()=>'lit-'+Math.min(15,Math.max(8,Math.round(window.SUNT||10)));"+t[j:]
NP='--nopack' in sys.argv
for l in ([] if NP else c5.split('\n')):   # the packs, as in the last test copy
    if l.startswith('r("img2=u=>') or l.startswith('r("fetch(`${s.m}-t'):exec(l)
if not NP:
 a=c5.index('r("const early=u=>{","""');b=c5.index('""")',a)+4;exec(c5[a:b]);r("X.size>14","X.size>45")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('copy ok',len(t))
