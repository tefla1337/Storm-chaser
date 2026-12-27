"""Make v2's copy of the storm map's page: python3 v2/make/stage.py MAPS OUT   (MAPS: folder `maps/` of branch `storm-maps`; OUT: the file to write, beside MAPS' files)

The page itself isn't ours to change, so nothing is edited by hand here: this puts a few rules, sundate.js, measure.js, names.js and stage.js into a copy of its index.html. If a line it looks for has changed, it stops."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
src, out = pathlib.Path(sys.argv[1]) / "index.html", pathlib.Path(sys.argv[2])
h = src.read_text(encoding="utf-8")


def put(was, now, n=1):
    global h
    if h.count(was) != n:
        sys.exit(f"the map's page has {h.count(was)} of this, not {n}: {was[:80]}")
    h = h.replace(was, now)


CSS = """<style>
html,body{height:100%;margin:0;overflow:hidden;background:#5b8fd0}
body>*:not(#map):not(#stgx){display:none!important}
#map{position:fixed!important;inset:0;width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;margin:0!important;border:0!important;border-radius:0!important}
#stgx>*,#map .look,#map .pad{display:none!important}
#map #comp{right:12px;top:12px;width:56px!important;height:56px!important}#map #sky{right:12px;top:76px;width:72px!important;height:auto!important}
#load{color:#fff}
#map svg.nm g{fill:#101c18;stroke:#ffffffe6;stroke-width:3px;stroke-linejoin:round;paint-order:stroke;opacity:0;transition:opacity .18s}
#map svg.nm text{font-family:Barlow,"Segoe UI",sans-serif;font-weight:600;letter-spacing:.02em}#map svg.nm .x{text-anchor:middle;font-weight:700}
#map svg.nm .b{fill:#1450c8}#map svg.nm .g{fill:#0b7a35}#map svg.nm .lift{fill:#b3001b}
#map svg.nm .on{fill:#a8005a;stroke:#fff;stroke-width:4.4px}#map svg.nm .on text{font-weight:700}#map svg.nm .on :is(.k,.x){fill:#101c18}
@media(prefers-reduced-motion:reduce){#map svg.nm g{transition:none}}
@media(pointer:coarse){#tip{display:none!important}}
</style>
<script>/* A saved copy of the data is read as of when it was saved, or its forecast would count as stale */
{const at=+new URLSearchParams(location.search).get('at'),R=Date;if(at){const t0=performance.now();window.Date=class extends R{constructor(...a){a.length?super(...a):super(at+performance.now()-t0)}static now(){return at+performance.now()-t0}}}}</script>
"""
put("</head>", CSS + "</head>")
# nothing of the viewer's own saved choices is read or written: the page around the map decides
put("localStorage.wind6||", "null||", 2)
put("const keep=()=>{if(!EM)", "const keep=()=>{if(0)")
put(".then(SPOT.arrived)", "")
# the snow is a tint over the ground, not a coat of paint, in the colors v2's tables have for the same inches
put("px(b.c,200)", "px(b.c.map((v,i)=>v*.55+[150,195,255][i]*.45|0),120)")
put("edge=px([20,40,60],150)", "edge=px([20,40,60],60)")
put("const RAMP=[[0,'#fff6c8'],[1,'#d5ea94'],[2,'#86d29a'],[3,'#40c4c6'],[4,'#3d9fec'],[5,'#2f64d8'],[6,'#4b37b4'],[8,'#7f249e'],[11,'#b8187e'],[15,'#dc2f4f'],[22,'#ff8a3c']]", "const RAMP=[[0,'#f3f9fd'],[2,'#c5e1f6'],[4.5,'#84c1f0'],[8,'#3a8ae0'],[12,'#1d2f86'],[17,'#861a9c'],[22,'#ff5a92']]")
# the plan is only for what the resort has open: closed runs are left out of an area, and an area with nothing open is left out of the plan (stage.js says which)
put("const k=picked(R),top=", "if(shut(R,a))return null;const k=picked(R),top=")
put("all=a.r.map(n=>rows(R).get(n)).filter(Boolean),q=", "all0=a.r.map(n=>rows(R).get(n)).filter(Boolean),all=all0.filter(r=>R.st?.r[r[0]]!='c'),q=")
put("if(q.length==all.length)return{...a,q};", "if(q.length==all0.length)return{...a,q};")
# an area is named by what's open in it: "Corbet's, Tensleep Bowl" is Tensleep Bowl while Corbet's is closed. With every run it is named for closed, it is left out, even if another run in it is open
put("nm:short(a.n),", "nm:openName(R,{n:a.n,r:b.r})[0],part:part(R,b),")
# where under half of an area is open, its line says so, and the plan's sentence goes to a fuller one of the same kind if there is one
put("sunUp(a,b)):y==2?(k?sunUp:dn):k==3?sunUp:sunUp));", "sunUp(a,b)):y==2?(k?sunUp:dn):k==3?sunUp:sunUp));G.forEach(g=>g.sort((a,b)=>!!a.part-!!b.part));")
put(".filter(a=>a!=A).sort((a,b)=>Math.hypot(", ".filter(a=>a!=A).sort((a,b)=>!!a.part-!!b.part||Math.hypot(")
put(".sort((a,b)=>windy?b.v-a.v:b.f-a.f)[0],tr=", ".sort((a,b)=>!!a.part-!!b.part||(windy?b.v-a.v:b.f-a.f))[0],tr=")
put("const t=short(a.n),W=t.length*7.3", "const t=a.nm||short(a.n),W=t.length*7.3")
put("function through(R,a){", "function openName(R,a,all){const n=short(a.n),k=n.indexOf(': ')+1,P=n.slice(k&&k+1).split(', '),f=s=>s.toLowerCase().replace(/[^a-z0-9]/g,''),off=P.filter(p=>{const q=f(p).length>3?a.r.filter(r=>R.st?.r[r]&&f(r).startsWith(f(p))):[];return R.st&&q.length&&q.every(r=>R.st.r[r]=='c')});if(all)return off.length==P.length;return off.length&&off.length<P.length?[n.slice(0,k&&k+1)+P.filter(p=>!off.includes(p)).join(', '),off]:[n,[]]}\nconst shut=(R,a)=>!!R.st&&a.r.some(n=>R.st.r[n]=='c')&&(!a.r.some(n=>'gpoh'.includes(R.st.r[n]||'?'))||openName(R,a,1));\nconst part=(R,a)=>{const on=a.r.filter(n=>R.st?.r[n]),op=on.filter(n=>R.st.r[n]!='c');return op.length*2<on.length?[op.length,on.length]:null};\nfunction through(R,a){")
# the compass has a needle when there is no wind or sun to show
put("text-anchor=\"middle\">N</text>${N?", "text-anchor=\"middle\">N</text>${N||arrow(W,1)||arrow(S,1)?'':'<path d=\"M0-19L7 2H-7Z\" fill=\"#fff\"/><path d=\"M0 23L7 2H-7Z\" fill=\"#fff\" opacity=\".35\"/>'}${N?")
# Scout's own: the sun on any date (sundate.js) as one more color layer over an evenly lit mountain, and measuring a drop (measure.js)
put("const lk=o=>", "let SUNDATE={on:0},MEASURE={on:0,draw(){}},NAMES={keep:[],at(){},tap(){},frame(){}};const lk=o=>o.c==6?{['x'+SUNDATE.key]:1}:")
u, g = ("la:LU.la,ac:LU.ac", "la,ac") if "uniforms:{la:LU.la,ac:LU.ac},fragmentShader:'uniform vec4 la,ac;varying float y;" in h else ("la:LU.la", "la")
put(f"uniforms:{{{u}}},fragmentShader:'uniform vec4 {g};varying float y;", f"uniforms:{{{u},cs:LU.cs={{value:0}}}},fragmentShader:'uniform vec4 {g};uniform float cs;varying float y;")  # Scout's sun keeps a clear sky
put("vec3(.70,.745,.79),y),la.w);", "vec3(.70,.745,.79),y),la.w*(1.-cs));")
put("function layCv(k){", "function layCv(k){if(k[0]=='x')return SUNDATE.canvas(k.slice(1));")
put("const litNow=()=>{", "const litNow=()=>{if(SUNDATE.on)return'lit-cloud';")
put("S=o=>o.c==1&&o.hr?", "S=o=>o.c==6?SUNDATE.az:o.c==1&&o.hr?")
put("vec2 pv=vec2(pu.x,1.-pu.y);bool fine=po>0.", "if(lk.w>1.5){/*CD*/gl_FragColor=vec4(wp,1.);return;}vec2 pv=vec2(pu.x,1.-pu.y);bool fine=po>0.")
of = "fragmentShader:mat.full.replace(" if "fragmentShader:mat.full.replace(" in h else "fragmentShader:mat.fragmentShader.replace("  # the sharper page keeps the whole text apart
put(of + "/\\/\\*C1", of + "'/*CD*/','if(texture2D(ct,pu).r<.03)discard;').replace(/\\/\\*C1")
put("dn=null;if(d>6)return;", "dn=null;if(d>6)return;if(MEASURE.on){MEASURE.tap(p);return}if(NAMES.tap(p))return;")
# names along the runs and lifts (names.js) in place of the flat ones; a name under the pointer says which run or lift it is
put("B.push(...show.b);", "B.push(...show.b,...NAMES.keep);")
put("M.lb=[];const done={};R.lifts.forEach(", "M.lb=[];const done={};if(!gl)R.lifts.forEach(")
put("if(zoom){let n=0;R.runs.forEach(", "if(zoom&&!gl){let n=0;R.runs.forEach(")
put("$('lab').innerHTML=o.join('');show.a=AN", "$('lab').innerHTML=o.join('');show.B=B;show.a=AN")
put("hang:1,low,pick,", "hang:1,get LP(){return LP},low,pick,")
put("const p=xy(e);mv=requestAnimationFrame(()=>{mv=0;if(!M)return;", "const p=xy(e);mv=requestAnimationFrame(()=>{mv=0;if(!M)return;const nq=NAMES.at(p);box.style.cursor=nq?'pointer':MEASURE.on?'crosshair':'';if(nq){tip(p,NAMES.say(nq));return}")
# a lift is framed like a run, and something short from closer by
put("k=1100;P.forEach(p=>{const v=p.clone().sub(C),z=v.dot(d)", "k=520;P.forEach(p=>{const v=p.clone().sub(C),z=v.dot(d)")
put("const Q=I.flatMap(i=>M.pts[i].flat()),P=Q.filter((_,i)=>i%Math.ceil(Q.length/400)==0)", "const Q=I.at0||I.flatMap(i=>M.pts[i].flat()),P=Q.filter((_,i)=>i%Math.ceil(Q.length/400)==0)")
# far away a run's ribbon on the finer squares fades to about what the painted lines beside it look like, or the squares show as a patch of heavy lines
put("fd=smoothstep(1.5,6.,L);", "fd=smoothstep(1.5,6.,L)*mix(1.,.4,smoothstep(2000.,4500.,L)*(1.-cs));")
tail = "</script>"
i = h.index("async function getBD()")
j = h.index(tail, i)
if h[:j].rstrip()[-1] != "}":
    sys.exit("the map's script no longer ends in a block")
k = h[:j].rstrip().rindex("}")
h = h[:k] + "\n" + "\n".join((HERE / f).read_text(encoding="utf-8") for f in ("sundate.js", "measure.js", "names.js", "stage.js")) + h[k:]
out.write_text(h, encoding="utf-8")
print(out, len(h) // 1000, "kB")
