# patchsnow.py <storm maps page in> <page out>: adds the "Forecast snow" view (snow.js, RULE-16.md). Every edit must match exactly once.
import pathlib,sys
s=open(sys.argv[1],encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
js=pathlib.Path(__file__).with_name('snow.js').read_text(encoding='utf-8')
# page
r('<h1>Where the wind leaves snow</h1>\n<p>','<h1><span class="pp">Where the wind leaves snow</span><span class="ps">Forecast snow on the mountain</span></h1>\n<p class="ps">A model’s snowfall for one morning’s report, spread over the mountain by height and wind.</p><p class="pp">')
r('<select id="mt"></select></div>','<select id="mt"></select></div>\n<div><span class="lb">Show</span><div class="seg" id="vw"><button>Ski plan</button><button>Forecast snow</button></div></div>')
r('<div><span class="lb">Show me these runs (pick any)</span>','<div class="pp"><span class="lb">Show me these runs (pick any)</span>')
r('<p id="read" aria-live="polite"></p>','<p id="read" aria-live="polite"></p>\n<div class="tools ps" id="snc" hidden><div><span class="lb">Whose forecast</span><div class="seg" id="smod"></div></div><div><span class="lb" id="sdl"></span><div class="seg" id="sday"></div></div></div>')
r('<div class="tools"><div><span class="lb">Color slopes by</span>','<div class="tools"><div class="pp"><span class="lb">Color slopes by</span>')
r('<section><p id="exp2"></p>','<section class="ps"><h2 id="shd"></h2><p id="ssum"></p><p id="scare" class="m"></p><div id="sb"></div></section><section class="pp"><p id="exp2"></p>')
r('<section class="band" style="border-top:1px solid var(--line)"><div class="in"><h2>How far to trust it</h2>','''<section class="band ps" style="border-top:1px solid var(--line)"><div class="in"><h2>How the bands are made</h2><div class="two">
<p><b>1. Start from the model’s points.</b> NBM, HRRR and RRFS give snowfall at points 1.6 to 1.9 miles apart, so the model alone only knows the broad pattern. ECMWF gives one number for the whole mountain, so its pattern is all height and wind.</p>
<p><b>2. Spread them by height.</b> Higher ground gets more, at the rate winters have averaged on that mountain over 30 years: about 14% more per 1,000 feet at Alta. Copper’s rate, 5%, is the shakiest, because height explains little there. Jackson follows its own four snow stakes instead: over 26 winters the middle of the mountain got 83% of Rendezvous Bowl’s snow and the base 35%. At the snow stake each model stays at or near its own number, before wind. Aspen Highlands has no stake in our files, so nothing holds it there.</p>
<p><b>3. Lean them with the wind.</b> Sheltered sides get up to 15% more and exposed sides up to 15% less, blurred so it only says which side of a ridge, not which chute. Below 12 mph it does nothing. The wind is HRRR’s on top of the mountain for the days it covers, then ECMWF’s wind higher up.</p>
<p><b>How much to believe.</b> The model’s total matters most: if it is off, every band is off with it. Height is the part of the pattern to trust. The wind part is unproven for single storms: tested on snow measured by laser and from the air over weeks of storms, it did fairly well in Spain and Idaho and hardly better than chance in Switzerland. That is why it moves the numbers so little.</p>
<p><b>Our average is NBM, HRRR and RRFS, a third each, from one run.</b> The number we log starts from the same three, except that it uses the University of Utah’s RRFS chart, so the two can differ.</p>
<p><b>Left out.</b> Settling, rain lower down, slides, skiers, and snow the wind moves after the storm. The bands cover ground outside the resort too. They say nothing about whether it is safe or open.</p>
</div></div></section>
<section class="band pp" style="border-top:1px solid var(--line)"><div class="in"><h2>How far to trust it</h2>''')
r('</style></head>','html:not(.sn) .ps,.sn .pp,.sn #wf,.sn #wy,.sn #wd,.sn #ws,.sn #wm,.sn #mvb,.sn #mvs,.sn #sunc{display:none!important}.bd{display:grid;grid-template-columns:92px minmax(0,1fr);gap:12px;padding:8px 0;border-top:1px solid var(--line);align-items:start}.bd b{border-radius:12px;text-align:center;font-size:15px;line-height:26px}.bd span{line-height:1.6}#sb{margin-top:14px}#ssum{margin:0 0 12px;font-size:19px;line-height:1.4}#scare{margin:0}@media(max-width:860px){.main>section.ps{display:contents}#shd,#ssum{order:-1}#shd{margin:0 0 -20px}#ssum{margin:0}}</style></head>')
# the color layer
r("function LY(i=HX){","function LY(i=HX){if(SV.on)return{...st,c:5};")
r("const lk=o=>o.c==0&&o.s?","const lk=o=>o.c==5?{['i'+(surface()?.id||'')]:1}:o.c==0&&o.s?")
r("function layCv(k){","function layCv(k){if(k[0]=='i')return bandCv();")
r("function key(){const o=LY();$('key').innerHTML=","function key(){const o=LY();$('key').innerHTML=o.c==5?bandKey():")
r("blows=()=>{const W=windNow()","blows=()=>{if(SV.on)return null;const W=windNow()")
# numbers on the map, taps
r("const P=R.areas.map((a,i)=>{if(!PL.n[i])return null;","const P=R.areas.map((a,i)=>{if(SV.on||!PL.n[i])return null;")
r(" M.bb=[];R.bases.forEach("," M.na=[];if(SV.on){const S=surface();if(S&&!S.dry)ours(S).forEach(({a,i,v})=>{const p=proj(a.x,a.y);if(!p||!seen(a.x,a.y))return;const z=S.of(v),n=short(a.n),W=z.t.length*7.6+14,N=n.length*6.9,Q=Math.max(W,N),b=[p[0]-Q/2,p[1]-20,p[0]+Q/2,p[1]+18];if(!free(b))return;B.push(b);M.na.push([b,i]);o.push(`<rect x=\"${p[0]-W/2}\" y=\"${p[1]-20}\" width=\"${W}\" height=\"21\" rx=\"10.5\" fill=\"${rgb(z.c)}\" stroke=\"#13211d\" stroke-width=\"1.5\"/><text x=\"${p[0]}\" y=\"${p[1]-4.6}\" font-size=\"14\" font-weight=\"700\" text-anchor=\"middle\" fill=\"${inkOn(z.c)}\">${esc(z.t)}</text>`+tx(p[0]-N/2,p[1]+14,n,13))})}\n M.bb=[];R.bases.forEach(")
r("const R=M.R;let k=-1,b=16;R.areas.forEach((a,i)=>{a=PL.a[i]||a;const q=PL.n[i]&&","const R=M.R;let k=SV.on?((M.na||[]).find(([b])=>p[0]>=b[0]&&p[0]<=b[2]&&p[1]>=b[1]&&p[1]<=b[3])||[0,-1])[1]:-1,b=16;R.areas.forEach((a,i)=>{a=PL.a[i]||a;const q=!SV.on&&PL.n[i]&&")
r("const tell=(x,z,n)=>{const[s,f]=slope(x,z);$('read').textContent=`${n?n+': ':''}","const tell=(x,z,n)=>{const[s,f]=slope(x,z);$('read').textContent=`${n?n+': ':''}${snowAt(x,z)}")
r("const a=PL.a[n-1]||M.R.areas[n-1];sel=","if(SV.on)SV.a=n;const a=!SV.on&&PL.a[n-1]||M.R.areas[n-1];sel=")
r("const p=xy(e),d=Math.hypot(p[0]-dn[0],p[1]-dn[1]);dn=null;if(d>6)return;","const p=xy(e),d=Math.hypot(p[0]-dn[0],p[1]-dn[1]);dn=null;if(d>6)return;SV.a=0;")
r("$('read').textContent=`${a.n}: ${num(a.e[0])}","$('read').textContent=`${a.n}: ${snowOf(n-1)}${num(a.e[0])}")
# draw, load, address
r("function draw(){keep();\n",js+"function draw(){keep();SV.a=0;if(EM)SV.on=0;\n")
r("wait||load(st.m).catch(()=>{$('load').textContent='The map did not load. Reload the page.'})}else paint();if(EM)small()}","wait||load(st.m).catch(()=>{$('load').textContent='The map did not load. Reload the page.'})}snowUI();if(M&&M.m==st.m)paint();if(EM)small()}")
r("$('load').textContent='';await paint();view(1);","$('load').textContent='';snowUI();await paint();view(1);")
r("hour0=n('hour',24)}","hour0=n('hour',24);if(q.get('show')=='snow')SV.on=1}")
open(sys.argv[2],'w',encoding='utf-8').write(s);print(len(s))
