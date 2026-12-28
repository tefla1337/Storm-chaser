# patchlive.py <index.html at the storm-maps tip> <out>: the review copy of the live map. Snowfall by height, wind as a choice, one color an inch, real lift towers at Jackson, and no small base lifts in the snowfall view
import sys,json
t=open(sys.argv[1],encoding='utf8',newline='').read().replace('\r\n','\n')
def r(a,b,n=1):
    global t; assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
# snowfall by height; the wind part only when picked
r("SV={on:0,m:'avg',end:'',a:0,was:null}","SV={on:0,m:'avg',w:'',end:'',a:0,was:null}")
r("const id=[st.m,SV.m,BD.ends[k],BD.made].join()","const id=[st.m,SV.m,SV.w,BD.ends[k],BD.made].join()")
r("wind=B.wind[k],E=rise(B)","wind=SV.w&&B.wind[k],E=rise(B)")
r("const s=[.5,1,2,3,5].find(s=>Math.floor(hi/s)-Math.floor(lo/s)<7)||10,a=","""const s=[.5,1,2,3,5].find(s=>Math.floor(hi/s)-Math.floor(lo/s)<7)||10;
 // a patch that never gets a quarter of a band past a line is not drawn as a band of its own: the forecast can't tell that apart
 hi=calm(V,w,h,s,lo,hi);const a=""")
r("// Inches everywhere = the model's points without their height x height x wind\n","""function calm(V,w,h,s,lo,hi){for(let l=Math.ceil(lo/s)*s;l<=hi;l+=s){const S=new Uint8Array(V.length);for(let o=0;o<V.length;o++){if(S[o]||V[o]<l)continue;const Q=[o];S[o]=1;let m=0;for(let i=0;i<Q.length;i++){const p=Q[i],x=p%w;if(V[p]>m)m=V[p];for(const[q,ok]of[[p-1,x>0],[p+1,x<w-1],[p-w,p>=w],[p+w,p<V.length-w]])if(ok&&!S[q]&&V[q]>=l){S[q]=1;Q.push(q)}}if(m<l+s/4)for(const p of Q)V[p]=l-.02*s}}
 hi=0;for(const v of V)if(v>hi)hi=v;return hi}
// Inches everywhere = the model's points without their height x height, and x wind when that is picked
""")
r('<div><span class="lb" id="sdl"></span><div class="seg" id="sday"></div></div>','<div><span class="lb" id="sdl"></span><div class="seg" id="sday"></div></div><div><span class="lb">Wind guess</span><div class="seg" id="swnd"></div></div>')
r("$('sdl').textContent=`Snow in","bar('swnd',[['','Off'],['1','On']],SV.w,v=>SV.w=v);$('sdl').textContent=`Snow in")
r("${!A.length?'':!W?","${!A.length?'':!SV.w?' Spread by height only.':!W?")
r("'Experimental. More snow higher up is the part to trust. Which side of a ridge gets more is a guess, unproven for single storms. '+","'Experimental. More snow higher up is the part to trust. '+(SV.w?'Which side of a ridge gets more is a guess, unproven for single storms. ':'One bowl can still get more than the next at the same height; the models can’t tell. ')+")
r("spread over the mountain by height and wind.</p>","spread over the mountain by height.</p>")
r("so its pattern is all height and wind.</p>","so its pattern is all height.</p>")
r("<b>3. Lean them with the wind.</b> Sheltered","<b>3. Add the wind, if you want it.</b> Off until you turn on Wind guess. Then sheltered")
r("stays at or near its own number, before wind.","stays at or near its own number, before any wind guess.")
r("That is why it moves the numbers so little.","That is why it is off until you ask for it.")
# nearly solid, a little stronger where each inch starts
r("q=mix(q,bq,.90*o)","q=mix(q,bq,(.74+.20*pow(1.-fract(y),2.2))*o)")
# no snow at all: leave the mountain as it is (today's page paints it black)
r("if(e)(e[0][0]=='i'&&R3.capabilities.isWebGL2?v:","if(e&&!(e[0][0]=='i'&&U[q].value==NONE))(e[0][0]=='i'&&R3.capabilities.isWebGL2?v:")
# lifts
TW={}
for n,ty,c,tw in json.load(open('lifts-3d.json')): TW[n]=[[[round(v,1) for v in p[:3]] for p in c],[[round(v,1) for v in p[:4]] for p in tw]]
r(" // lifts hang where a rope"," // Jackson's towers and stations stand where OpenStreetMap has them, their heights guessed; TINY: small base lifts left out of the snowfall view\n const TOWERS={jackson:"+json.dumps(TW,separators=(',',':'),ensure_ascii=False)+"};\n // elsewhere lifts hang where a rope")
r("li0=li;const lp=LP[li]=[];","li0=tiny(l)?-10-li:li;const lp=LP[li]=[],tw=TOWERS[M.m]?.[l[0]];if(tw){tw[0].forEach((p,i,c)=>{if(i)seg(c[i-1],p);lp.push(p)});for(const[x,y,z,n]of tw[1])seg([x,y-n-2,z],[x,y,z]);continue}")
r("attribute float l;uniform float sl,pr;","attribute float l;uniform float sl,pr,ty;"); r("(abs(l-sl)<.5?2.1:1.);","(abs((l<-5.?-10.-l:l)-sl)<.5?2.1:1.);if(l<-5.&&ty>.5)w=0.;"); r("sl:{value:-1},pr:{value:1}}","sl:{value:-1},pr:{value:1},ty:{value:0}}")
r("cmt.uniforms.pr.value=R3.getPixelRatio();","cmt.uniforms.pr.value=R3.getPixelRatio();cmt.uniforms.ty.value=SV.on;")
r("LP.forEach((L,i)=>{let o=null;","LP.forEach((L,i)=>{if(SV.on&&tiny(M.R.lifts[i]))return;let o=null;")
r("const lab=s=>","const tiny=l=>st.m=='jackson'&&[\"Eagle's Rest\",'Union Pass Quad','Moose Creek Quad'].includes(l[0]);\nconst lab=s=>")
r("H=15;if(done[t])return;const L=M.lf[i]","H=15;if(done[t]||SV.on&&tiny(l))return;const L=M.lf[i]")
# the snow range at every base, in the snowfall view
r("M.bb=[];R.bases.forEach(([t,x,y])=>{const p=proj(x,y);if(!p||!seen(x,y))return;const W=t.length*6.9+14,H=19;","M.bb=[];const SB=SV.on&&surface();R.bases.forEach(([t,x,y])=>{const p=proj(x,y);if(!p||!seen(x,y))return;const z=SB&&!SB.dry?SB.of(SB.at(x,y)):null,cw=z?z.t.length*7.4+13:0,W=t.length*6.9+14+cw,H=19;")
r('rx="9.5" fill="#12382e" stroke="#fff"/><text x="${X+W/2}"','rx="9.5" fill="#12382e" stroke="#fff"/>${z?`<rect x="${X+1.5}" y="${Y+1.5}" width="${cw}" height="16" rx="8" fill="${rgb(z.c)}"/><text x="${X+1.5+cw/2}" y="${Y+13.8}" font-size="12.5" font-weight="700" text-anchor="middle" fill="${inkOn(z.c)}">${esc(z.t)}</text>`:\'\'}<text x="${X+(W+cw)/2}"')
# ---- our own call as the first forecast, and one way to spread snow by height wherever it has been measured (Jackson)
r("SV={on:0,m:'avg',w:'',end:'',a:0,was:null},MOD=[['avg',","SV={on:0,m:'call',w:'',end:'',win:'',at:'',a:0,was:null},MOD=[['call','Our forecast'],['avg',")
r("const runOf=(m,k)=>","// Our call for a storm (bands.json, call): inches at the stake every 6 hours. Its place in the lists of mornings is 1000 and up\nconst calls=()=>(BD?.maps[st.m]?.call||[]).filter(w=>Date.parse(w.t[w.t.length-1])>Date.now()),winOf=k=>calls()[k-1000],soFar=(w,at)=>{const T=w.t.map(Date.parse),t=at?Math.min(T[T.length-1],Math.max(T[0],Date.parse(at))):T[T.length-1],i=Math.max(1,T.findIndex(q=>q>=t));return w.so_far[i-1]+(w.so_far[i]-w.so_far[i-1])*(t-T[i-1])/(T[i]-T[i-1])};\nconst runOf=(m,k)=>")
r("ahead=m=>BD&&BD.maps[st.m]?","ahead=m=>m=='call'?calls().map((w,i)=>1000+i):BD&&BD.maps[st.m]?")
r("svK=()=>{const a=ahead(SV.m),","svK=()=>{if(SV.m=='call'){const c=calls(),i=c.findIndex(w=>w.first==SV.win);return c.length?1000+Math.max(0,i):-1}const a=ahead(SV.m),")
r("(Math.min(ft,c[c.length-1][0])-a)","(Math.max(c[0][0],Math.min(ft,c[c.length-1][0]))-a)")
r("const id=[st.m,SV.m,SV.w,BD.ends[k],BD.made].join();if(M.sf?.id==id)return M.sf;","const W0=k>999?winOf(k):null,id=[st.m,SV.m,W0?W0.first+'/'+W0.in+SV.at:SV.w+BD.ends[k],BD.made].join();if(M.sf?.id==id)return M.sf;")
r("wind=SV.w&&B.wind[k],E=rise(B)","wind=!W0&&SV.w&&B.wind[k],E=rise(B)")
r("ms=avg?THREE_:[SV.m];\n","ms=W0?[]:avg?THREE_:[SV.m];\n")
r("L=ms.map(m=>{const[g,s]=given(m,k,avg),","L=W0?[{P:[[0,0,1]],f:soFar(W0,SV.at)/E(B.stake[2])}]:ms.map(m=>{const[g,s]=given(m,k,avg);if(B.curve&&s!=null)return{P:[[0,0,1]],f:s/E(B.stake[2])/ms.length};const ")
r(" const s=[.5,1,2,3,5].find(s=>Math.floor(hi/s)-Math.floor(lo/s)<7)||10;"," // our call keeps one step from the first flake to the last\n const g1=W0?Math.max(1e-6,soFar(W0,SV.at))/W0.in:1,s=[.5,1,2,3,5].find(s=>Math.floor(hi/g1/s)-Math.floor(lo/g1/s)<7)||10;")
r("dry:hi<.1,","dry:hi<.1,win:W0,say:v=>W0?v<.5?'under 1\"':Math.round(v)+'\"':F.of(v).t,")
# words
r("const k=svK(),e=BD.ends[k];bar('smod',has,SV.m,v=>SV.m=v);bar('sday',ahead(SV.m).map(i=>[BD.ends[i],endDay(BD.ends[i],'short').replace(',','')]),e,v=>SV.end=v);","const k=svK(),WC=k>999?winOf(k):null,e=WC?SV.at||WC.t[WC.t.length-1]:BD.ends[k];bar('smod',has,SV.m,v=>SV.m=v);if(WC)bar('sday',calls().map(w=>[w.first,w.days]),WC.first,v=>{SV.win=v;SV.at=''});else bar('sday',ahead(SV.m).map(i=>[BD.ends[i],endDay(BD.ends[i],'short').replace(',','')]),e,v=>SV.end=v);$('swnd').parentNode.hidden=!!WC;")
r("$('sdl').textContent=`Snow in the 24 hours ending ${endHour(e)} on`;","$('sdl').textContent=WC?'Which storm':`Snow in the 24 hours ending ${endHour(e)} on`;")
r("W=BD.maps[st.m].wind[k],","W=WC?null:BD.maps[st.m].wind[k],")
r("${((a,b)=>b?","${WC?((a,b)=>a==b?`${b}\"`:`${a} to ${b}\"`)(...[A.length-1,0].map(i=>Math.round(A[i].v))):((a,b)=>b?")
r("$('ssum').textContent=`From","if(WC){const q=soFar(WC,SV.at),done=q>WC.in-.05,D_=t=>`${endHour(t)} ${endDay(t,'short')}`;$('ssum').textContent=`Our forecast, ${D_(WC.t[0])} to ${D_(WC.t[WC.t.length-1])}: ${WC.in}\" at the snow stake${WC.likely?`, most likely ${WC.likely[0]} to ${WC.likely[1]}\"`:''}.${done?'':` The map shows the snow up to ${D_(e)}, about ${Math.round(q)}\" there.`} Spread by height only.`}else $('ssum').textContent=`From")
r("'The spread by height comes from four snow stakes on this mountain; one storm can differ a lot.'","'The spread by height comes from 26 winters of snow measured at four heights on this mountain; one storm can differ a lot.'")
r("return F?F.dry?'no snow, ':F.of(F.at(x,z)).t+', ':''}","return F?F.dry?'no snow, ':F.say(F.at(x,z))+', ':''}"); r("`${F.of(q.v).t} averaged over its runs, `","`${F.say(q.v)} averaged over its runs, `")
r("const z=S.of(v),n=short(a.n),W=z.t.length*7.6+14,","const z={c:S.of(v).c,t:S.say(v)},n=short(a.n),W=z.t.length*7.6+14,")
r("const z=SB&&!SB.dry?SB.of(SB.at(x,y)):null,","const z=SB&&!SB.dry?{c:SB.of(SB.at(x,y)).c,t:SB.say(SB.at(x,y))}:null,")
r("<b>1. Start from the model’s points.</b> ","<b>1. Start from a forecast.</b> Our forecast is the one we log for the resort’s snow stake, storm by storm. The others are models: ")
# ---- the picture's own camera, and links that open the map there with the same storm
r("const box=$('map');","const box=$('map'),URLQ=new URLSearchParams(location.search);")
r("function view(k){if(!gl||!M)return;","""// Where the still picture of the mountain was drawn from. Its whole frame (16:9) stays inside the map whatever the map's shape, or fills it with fit=cover
const PIC={jackson:{cam:[8600,3050,3700],to:[2700,2385,1900],fov:20.5}};let FV=0;
const lens=f=>{cam.fov=f;cam.updateProjectionMatrix()},T2=f=>Math.tan(f/114.6),picFov=()=>{const p=PIC[M.m],a=box.clientWidth/box.clientHeight,k=16/9/a;return 114.6*Math.atan(T2(p.fov)*(URLQ.get('fit')=='cover'?Math.min(1,k):Math.max(1,k)))};
function picView(){if(!gl||!M||!PIC[M.m])return false;const p=PIC[M.m];fly++;FV=1;lens(picFov());ctl.target.set(...p.to);cam.position.set(...p.cam);ctl.update();ask();return true}
// The picture was taken with a long lens. Once the map is moved it eases back to its usual one, keeping the mountain the same size
function lensBack(now){if(!FV)return;FV=0;const f0=cam.fov,T=performance.now();let was=f0;const step=()=>{if(FV)return;const u=now?1:Math.min(1,(performance.now()-T)/600),f=f0+(38-f0)*u*u*(3-2*u);cam.position.sub(ctl.target).multiplyScalar(T2(was)/T2(f)).add(ctl.target);was=f;lens(f);ctl.update();ask();if(u<1)requestAnimationFrame(step)};step()}
function view(k){if(!gl||!M)return;lensBack(1);""")
r("function glide(C,to){","function glide(C,to){if(FV){const k=T2(cam.fov)/T2(38);lensBack(1);}")
r("box.addEventListener(e,()=>fly++,true);","box.addEventListener(e,()=>{fly++;lensBack()},true);")
r("await paint();view(1);if(M)FLOW.load(M.m);box.querySelector('canvas').dataset.drawn=M?M.m:''}","await paint();if(!(URLQ.get('view')=='picture'&&!seenPic&&picView()))view(1);seenPic=1;if(M)FLOW.load(M.m);box.querySelector('canvas').dataset.drawn=M?M.m:'';tellUp()}\nlet seenPic=0;")
r("cam.aspect=w/h;cam.updateProjectionMatrix()}ask()})","cam.aspect=w/h;if(FV&&M)cam.fov=picFov();cam.updateProjectionMatrix()}ask()})")
# messages to and from the page that holds the map in a panel
r("const ask=()=>{if(!q)q=requestAnimationFrame(()=>{q=0;show()})};","let lastAsk=0;const ask=()=>{lastAsk=performance.now();if(!q)q=requestAnimationFrame(()=>{q=0;show()})};")
r("const keep=()=>{if(!EM)","""// ?panel=1: the map alone, for a panel over another page. It says when it can be shown, and takes the storm and the time from that page
const PN=URLQ.get('panel')=='1',post=(type,o)=>{const e={type,map:st.m,...o};if(parent!=window)parent.postMessage(e,'*');window.mapTell?.(e)};if(PN)document.documentElement.classList.add('pn');
function tellUp(){const m=M;let n=0;requestAnimationFrame(()=>requestAnimationFrame(()=>{if(M==m)post('map-ready',{ms:Math.round(performance.now())})}));const w=()=>{if(M!=m)return;if(performance.now()-lastAsk>900||++n>80)return post('map-sharp',{ms:Math.round(performance.now())});setTimeout(w,200)};setTimeout(w,1200)}
const setTo=q=>{const day=/^\\d{4}-\\d\\d-\\d\\d$/,t=/^\\d{4}-\\d\\d-\\d\\dT\\d\\d:\\d\\d(:\\d\\d(\\.\\d+)?)?Z$/;if(q.show=='snow')SV.on=1;if(q.show=='plan')SV.on=0;if(MOD.some(m=>m[0]==q.by))SV.m=q.by;if(day.test(q.storm||'')){SV.win=q.storm;SV.m='call';SV.at=''}if(t.test(q.at||'')&&Date.parse(q.at)){SV.m='call';SV.at=q.at}if(q.at==='')SV.at=''};
addEventListener('message',e=>{if(parent==window||e.source!=parent||!e.data||e.data.type!='map-set')return;mapSet(e.data)});
function mapSet(d){if(!D)return;const on=SV.on;setTo(d);if(SV.on!=on){const v=SV.on;SV.on=on;swap(v)}else if(SV.on){snowUI();if(M&&M.m==st.m)paint()}if(d.view=='picture')picView();// the storm the map shows now: not always the one asked for, once that one is over
 const told=()=>requestAnimationFrame(()=>requestAnimationFrame(()=>post('map-set-done',{showing:SV.at,storm:SV.m=='call'&&winOf(svK())?.first||null})));SV.on&&!BD?Promise.resolve(bdWait).then(told):told()}
const keep=()=>{if(!EM&&!PN)""")
r("if(q.get('show')=='snow')SV.on=1}","setTo(Object.fromEntries(q))}")
r("</style></head><body>",".pn,.pn body{height:100%;margin:0;overflow:hidden}.pn header,.pn footer,.pn main~section,.pn .main>section:not(.stick),.pn #spot,.pn #read,.pn .tools{display:none!important}.pn main.band{padding:0}.pn .in.main{display:block;max-width:none;margin:0}.pn .stick{position:static;margin:0}.pn #map{height:100vh!important;min-height:0;border-radius:0}</style></head><body>")
r('<button id="v1">Trail map view</button>','<button id="v3" hidden>Same view as the picture</button><button id="v1">Trail map view</button>')
r("$('v1').onclick=()=>view(1);","$('v1').onclick=()=>view(1);$('v3').onclick=picView;")
r("$('load').textContent='';snowUI();await paint();","$('load').textContent='';$('v3').hidden=!gl||!PIC[m];snowUI();await paint();")
# seen through the picture's long lens, squares count as nearer than they are
r("gap=F=>Math.hypot(","gap=F=>T2(cam.fov)/T2(38)*Math.hypot(")
# a lift's name keeps off the other lifts' lines where it can
r("M.lb=[];const done={};R.lifts.forEach((l,i)=>{","const LN2=R.lifts.map((l,i)=>SV.on&&tiny(l)?[]:M.lf[i].flatMap(s=>s.length<2?[]:Array.from({length:25},(_,k)=>proj(...along(s,k/24)))).filter(Boolean)),offs=(b,i)=>!LN2.some((q,j)=>j!=i&&q.some((p,k)=>{const o=q[k+1]||p;for(let t=0;t<1;t+=.2){const x=p[0]+(o[0]-p[0])*t,y=p[1]+(o[1]-p[1])*t;if(x>b[0]-3&&x<b[2]+3&&y>b[1]-3&&y<b[3]+3)return true}return false}));M.lb=[];const done={};for(const strict of SV.on?[1,0]:[0])R.lifts.forEach((l,i)=>{")
r("p[0]-6-W,p[0]-W/2]){const b=[X,p[1]-H/2,X+W,p[1]+H/2];if(free(b)){B.push(b);M.lb","p[0]-6-W,p[0]-W/2]){const b=[X,p[1]-H/2,X+W,p[1]+H/2];if(free(b)&&(!strict||offs(b,i))){B.push(b);M.lb")
# a mountain without a call of ours shows the models, and the next one goes back to our forecast
r("if(!has.some(([m])=>m==SV.m))SV.m=has[0][0];","if(!has.some(([m])=>m==SV.m)){SV.auto=SV.m=='call';SV.m=has[0][0]}else if(SV.auto&&has[0][0]=='call'){SV.auto=0;SV.m='call'}")
r("bar('smod',has,SV.m,v=>SV.m=v)","bar('smod',has,SV.m,v=>{SV.m=v;SV.auto=0})")
r("A model’s snowfall for one morning’s report, spread over the mountain by height.","New snow in the next storm, spread over the mountain by height.")
# ---- the page around the map: where its picture sits, its sky, when it is hidden, and the way back to the picture
r("let lastAsk=0;const ask=()=>{lastAsk=performance.now();if(!q)q=","// asleep: a page around the map has it hidden, and once its fine ground is in nothing more is drawn until it is shown again\nlet lastAsk=0,asleep=0,sharp=0,owed=0;const PSKY=gl&&{k:{value:new THREE.Vector4(0,0,0,0)},r:{value:new THREE.Vector2}},ask=()=>{if(asleep&&sharp){owed=1;return}lastAsk=performance.now();if(!q)q=")
r("uniforms:{la:LU.la,ac:LU.ac},fragmentShader:'uniform vec4 la,ac;varying float y;","uniforms:{la:LU.la,ac:LU.ac,pk:PSKY.k,pr:PSKY.r},fragmentShader:'uniform vec4 la,ac,pk;uniform vec2 pr;varying float y;")
r("gl_FragColor=vec4(mix(a,b,la.x),1.);if(ac.x>.5)","gl_FragColor=vec4(mix(a,b,la.x),1.);if(pk.w>0.){float t=pr.x+pr.y*(1.-y);gl_FragColor.rgb=mix(pk.rgb,vec3(.36,.52,.68),.5*smoothstep(.02,.42,t)*(1.-smoothstep(.5,.85,t)));}if(ac.x>.5)")
r("return[cam.matrixWorld.elements.map(v=>v.toFixed(3)).join(),","return[cam.matrixWorld.elements.map(v=>v.toFixed(3)).join(),cam.projectionMatrix.elements.map(v=>v.toFixed(5)).join(),PSKY.k.value.toArray(),PSKY.r.value.toArray(),")
r("const tick=()=>{if(!S.on||!M){going=0;return}","const tick=()=>{if(!S.on||!M||S.nap){going=0;return}")
r("S.set=v=>{S.on=v;","S.sleep=v=>{S.nap=v;if(!v&&S.on)later()};S.set=v=>{S.on=v;")
r("const no={held:()=>false,changed(){},on:0,set(){}}","const no={held:()=>false,changed(){},on:0,set(){},sleep(){}}")
r("*2*Math.tan(19/57.3)/box.clientHeight:1/Math.min(","*2*T2(cam.fov)/(PB?PB.box[3]:box.clientHeight):1/Math.min(")
r("picFov=()=>{const p=PIC[M.m],a=","picFov=()=>{const p=PIC[M.m];if(PB)return p.fov;const a=")
r("if(FV&&M)cam.fov=picFov();cam.updateProjectionMatrix()}ask()})","if(FV&&M)cam.fov=picFov();cam.updateProjectionMatrix();framed()}ask()})")
r("let FV=0;","""let FV=0,PB=null,homing=0;
// PB: the box the page's picture sits in, inside this frame, so the map can fill more than the picture and still line up with it; bg is that page's color behind the mountain
function framed(){if(!PB||!gl)return;const w=box.clientWidth,h=box.clientHeight,[x,y,W,H]=PB.box;if(!w||!h)return;cam.aspect=W/H;if(FV&&M&&!homing)cam.fov=picFov();cam.setViewOffset(W,H,-x,-y,w,h);PSKY.k.value.set(...PB.bg,PB.sky);PSKY.r.value.set(-y/H,h/H);ask()}
function setFrame(d){const n=(a,k)=>Array.isArray(a)&&a.length>=k&&a.slice(0,k).every(Number.isFinite)?a.slice(0,k).map(Number):null,b=n(d.box,4),c=n(d.bg,3),R=document.documentElement;
 if(d.box===null&&PB){PB=null;R.classList.remove('fr');if(gl){PSKY.k.value.w=0;cam.clearViewOffset();cam.aspect=box.clientWidth/box.clientHeight;if(FV&&M)cam.fov=picFov();cam.updateProjectionMatrix();ask()}}
 if(b&&b[2]>=1&&b[3]>=1){PB={box:b,bg:c?c.map(v=>Math.min(255,Math.max(0,v))/255):PB?PB.bg:[0,0,0],sky:c||PB&&PB.sky?1:0};R.classList.add('fr');framed()}
 const m=n(d.room,4);if(m)m.forEach((v,i)=>R.style.setProperty('--r'+i,Math.min(400,Math.max(0,v))+'px'));
 if(d.awake!=null){const was=asleep;asleep=d.awake?0:1;if(asleep!=was){STILL.sleep(asleep);if(!asleep&&owed){owed=0;ask()}}}
 requestAnimationFrame(()=>requestAnimationFrame(()=>post('map-frame-done',{awake:asleep?0:1})))}
// Back to the picture's angle. It always answers, also when there is nothing to move, so the page is never left waiting; touching the map on the way doesn't stop it
function goHome(){const done=()=>requestAnimationFrame(()=>post('map-home-done')),p=gl&&M&&PIC[M.m];if(!p)return done();const me=++homing,a=cam.position.clone(),b=ctl.target.clone(),f0=cam.fov,f1=picFov(),A=new THREE.Vector3(...p.cam),B=new THREE.Vector3(...p.to),m=M,there=a.distanceTo(A)<1&&b.distanceTo(B)<1&&Math.abs(f0-f1)<.01,T=there||asleep||matchMedia('(prefers-reduced-motion:reduce)').matches?0:600,t0=performance.now(),sph=(p,c,f)=>new THREE.Spherical().setFromVector3(p.clone().sub(c).multiplyScalar(T2(f))),s0=sph(a,b,f0),s1=sph(A,B,f1);let dth=s1.theta-s0.theta;dth=Math.atan2(Math.sin(dth),Math.cos(dth));fly++;FV=1;
 const step=()=>{if(me!=homing)return;if(M!=m){homing=0;return done()}const u=T?Math.min(1,(performance.now()-t0)/T):1,k=u*u*(3-2*u);const f=f0+(f1-f0)*k;ctl.target.lerpVectors(b,B,k);if(u<1)cam.position.setFromSphericalCoords(s0.radius*Math.pow(s1.radius/s0.radius,k)/T2(f),s0.phi+(s1.phi-s0.phi)*k,s0.theta+dth*k).add(ctl.target);else cam.position.copy(A);FV=1;lens(f);ctl.update();ask();if(u<1)requestAnimationFrame(step);else{homing=0;done()}};step()}""")
r("box.addEventListener(e,()=>{fly++;lensBack()},true);","box.addEventListener(e,q=>{if(homing||q.type=='keydown'&&!/^(Arrow|[-+=_]$)/.test(q.key))return;fly++;lensBack()},true);")
r("e.data.type!='map-set')return;mapSet(e.data)});","typeof e.data!='object')return;const d=e.data;if(d.type=='map-set')mapSet(d);if(d.type=='map-frame')setFrame(d);if(d.type=='map-home')goHome()});\nif(PN){addEventListener('keydown',e=>{if(e.key=='Escape'&&!e.defaultPrevented)post('map-out')});setTimeout(()=>post('map-hello'))}")
r("function mapSet(d){if(!D)return;","// what is asked before the mountain's data is in waits for it\nfunction mapSet(d){if(!D){setTimeout(()=>mapSet(d),100);return}")
r("return post('map-sharp',{ms:Math.round(performance.now())})","{sharp=1;return post('map-sharp',{ms:Math.round(performance.now())})}")
r(".pn .stick{position:static;margin:0}",".pn .stick{position:static;margin:0}.fr #load,.fr #v3{display:none!important}.fr #map{background:none!important}.fr .look{top:auto;bottom:var(--r2,16px);left:var(--r3,16px)}.fr #comp{top:var(--r0,16px);right:var(--r1,16px)}.fr .pad{right:var(--r1,16px);bottom:var(--r2,16px)}")
r("if(M==m)post('map-ready',{ms:Math.round(performance.now())})}));","if(M!=m)return;post('map-ready',{ms:Math.round(performance.now())});setTimeout(w,1200)}));")
r("setTimeout(w,200)};setTimeout(w,1200)}","setTimeout(w,200)}}")
# no call of ours for this mountain: the first model that has an inch or more on some morning, not one that shows a dry tomorrow
r("{SV.auto=SV.m=='call';SV.m=has[0][0]}","{SV.auto=SV.m=='call';SV.m=(has.find(([m])=>(m=='avg'?THREE_:[m]).some(p=>ahead(m).some(k=>BD.maps[st.m].p[p].some(q=>q[3][k]>=1))))||has[0])[0]}")
r("$('ssum').textContent=`From","$('ssum').textContent=(st.m=='highlands'?'Our own forecast is for Snowmass, not Highlands, so this is a model. ':'')+`From")
r("New snow in the next storm, spread over the mountain by height.","New snow in our forecast or a model’s, spread over the mountain by height.")
# the new app's map puts its own surface() in, which has no say(): there an area reads its band and a base shows no inches, as before
r("const z={c:S.of(v).c,t:S.say(v)},","const z={c:S.of(v).c,t:S.say?S.say(v):S.of(v).t},")
r("const z=SB&&!SB.dry?","const z=SB&&!SB.dry&&SB.say?")
r("F.say(F.at(x,z))+', '","(F.say?F.say(F.at(x,z)):F.of(F.at(x,z)).t)+', '")
r("`${F.say(q.v)} averaged","`${F.say?F.say(q.v):F.of(q.v).t} averaged")
# ---- seven fixed bands, the same for every storm and mountain (Aybars, Dec 28: the inch bands were too narrow and hard to tell apart at the top). The edges and colors are in colors.py, nowhere else
from colors import EDGE,COLS
r(" inchCol=v=>{v="," // EDGE: where each band starts, in inches. tier: inches as a band number and how far into it. The new app's map still brings its own even bands (F.s inches each) with RAMP and inchCol\n EDGE=%s,COLS=%s.map(c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16))),\n tier=v=>{let i=EDGE.length-1;while(i&&v<EDGE[i])i--;return i+Math.min(.99,Math.max(0,(v-EDGE[i])/((EDGE[i+1]||2*EDGE[i])-EDGE[i])))},bandOf=(F,v)=>F.s?v/F.s:tier(v),bandName=(a,b=a,to='\u2013')=>EDGE[b+1]?a?EDGE[a]+to+EDGE[b+1]+'\"':b?`0${to}${EDGE[b+1]}\"`:`under ${EDGE[1]}\"`:a==b?EDGE[a]+'\"+':`${EDGE[a]} to over ${EDGE[b]}\"`,\n inchCol=v=>{v="%(json.dumps(EDGE,separators=(',',':')),json.dumps(COLS,separators=(',',':')).replace('"',"'")))
r("function calm(V,w,h,s,lo,hi){for(let l=Math.ceil(lo/s)*s;l<=hi;l+=s){","function calm(V,w,h,lo,hi){for(const[i,l]of EDGE.entries()){if(!i||l<lo||l>hi)continue;const s=1;")
r("// a patch that never gets a quarter of a band past a line is not drawn","// a patch that never gets a quarter of an inch past a line is not drawn")
r("if(!i||l<lo||l>hi)continue;const s=1;const S=","if(!i||l<lo||l>hi)continue;const S=")
r("if(m<l+s/4)for(const p of Q)V[p]=l-.02*s}","if(m<l+.25)for(const p of Q)V[p]=l-.02}")
r(""" // our call keeps one step from the first flake to the last
 const g1=W0?Math.max(1e-6,soFar(W0,SV.at))/W0.in:1,s=[.5,1,2,3,5].find(s=>Math.floor(hi/g1/s)-Math.floor(lo/g1/s)<7)||10;
""","")
r("""hi=calm(V,w,h,s,lo,hi);const a=Math.floor(lo/s),e=Math.floor(hi/s),bands=[];for(let b=a;b<=e;b++)bands.push({b,c:inchCol((b+.5)*s),t:b?`${b*s}–${(b+1)*s}"`:`under ${s}"`});""","""hi=calm(V,w,h,lo,hi);const a=Math.floor(tier(lo)),e=Math.floor(tier(hi)),bands=[];for(let b=a;b<=e;b++)bands.push({b,c:COLS[b],t:bandName(b)});""")
r("const F=M.sf={id,k,s,a,bands,","const F=M.sf={id,k,a,bands,")
r("Math.max(0,Math.floor(v/s)-a))]};","Math.max(0,Math.floor(tier(v))-a))]};")
r("Math.floor(F.at((i+.5)*R.w/W,(j+.5)*R.h/H)/F.s)-F.a","Math.floor(bandOf(F,F.at((i+.5)*R.w/W,(j+.5)*R.h/H)))-F.a")
r("// The same for the 3D map: the inches as numbers, and the drawing does the bands.","// The same for the 3D map: band numbers, and the drawing does the bands.")
r("Uint16Array.from(T.V,v=>THREE.DataUtils.toHalfFloat(v))","Uint16Array.from(T.V,v=>THREE.DataUtils.toHalfFloat(F.s?v:tier(v)))")
r("U.ia.value.set(F.s,F.a,F.bands.length-1)","U.ia.value.set(F.s||1,F.a,F.bands.length-1,F.s?1:.73)")
r("const{V,w,h}=F.grid,s=F.s,by=new Map;","const{V,w,h}=F.grid,by=new Map;")
r("a=Math.floor(V[o]/s);","a=Math.floor(bandOf(F,V[o]));")
r("const b=Math.floor(V[o+d]/s);if(a==b)continue;const e=Math.max(a,b),u=(e*s-V[o])/","const b=Math.floor(bandOf(F,V[o+d]));if(a==b)continue;const e=Math.max(a,b),E=F.s?e*F.s:EDGE[e],u=(E-V[o])/")
r("(2*(j+y*u)+.5)*10,e*s])","(2*(j+y*u)+.5)*10,E])")
r("""((a,b)=>b?`${a*F.s} to ${(b+1)*F.s}"`:`under ${F.s}"`)(F.of(A[A.length-1].v).b,F.of(A[0].v).b)""","bandName(F.of(A[A.length-1].v).b,F.of(A[0].v).b,' to ')")
r("q=mix(q,bq,(.74+.20*pow(1.-fract(y),2.2))*o);","bq=mix(q,bq,ia.w);q=mix(q,bq,.90*o);")          # flat color with the ground showing through
# our call is a range: once its whole storm is on the map, each place shows the likely range at the stake times its share of the stake's snow; part way through, the inches so far
r("say:v=>W0?v<.5?'under 1\"':Math.round(v)+'\"':F.of(v).t","say:v=>{if(!W0)return F.of(v).t;const R=(W0.likely&&soFar(W0,SV.at)>W0.in-.05?W0.likely.map(x=>x*v/W0.in):[v]).map(Math.round),a=R[0],b=R[R.length-1];return b<1?'under 1\"':a==b?a+'\"':`${a}\\u2013${b}\"`}")
r("""((a,b)=>a==b?`${b}"`:`${a} to ${b}"`)(...[A.length-1,0].map(i=>Math.round(A[i].v)))""","""`${(q=>q<.5?'under 1':Math.round(q*2)/2)(soFar(WC,SV.at))}" at ${st.m=='altabird'?'Alta’s':'the'} snow stake`""")
# ---- opening from the page's picture: the camera flies in, the long lens widens to the usual one and the picture's box grows to the whole frame, all together
r("function framed(){if(!PB||!gl)return;const w=box.clientWidth,h=box.clientHeight,[x,y,W,H]=PB.box;","""// IN: 0 while the map lines up with the picture, 1 once it fills the frame
let IN=0,inRun=0,entering=0;const inBox=()=>{const f=[0,0,box.clientWidth,box.clientHeight];return PB.box.map((v,i)=>v+(f[i]-v)*IN)},growBox=(to,T)=>{const f=IN,t0=performance.now(),me=++inRun,go=()=>{if(me!=inRun)return;const u=T?Math.min(1,(performance.now()-t0)/T):1;IN=f+(to-f)*u*u*(3-2*u);framed();if(u<1)requestAnimationFrame(go)};go()};
function framed(){if(!PB||!gl)return;const w=box.clientWidth,h=box.clientHeight,[x,y,W,H]=inBox();""")
r("(PB?PB.box[3]:box.clientHeight)","(PB?inBox()[3]:box.clientHeight)")
r("if(d.box===null&&PB){PB=null;","if(d.box===null&&PB){PB=null;IN=0;inRun++;")
i=t.index("// Back to the picture's angle. It always answers"); j=t.index("requestAnimationFrame(step);else{homing=0;done()}};step()}",i)+len("requestAnimationFrame(step);else{homing=0;done()}};step()}")
t=t[:i]+"""// Moves the camera from where it is to A looking at B with lens f1, turning about the mountain, in T ms
function flyTo(A,B,f1,T,done){const me=++homing,a=cam.position.clone(),b=ctl.target.clone(),f0=cam.fov,m=M,t0=performance.now(),sph=(p,c,f)=>new THREE.Spherical().setFromVector3(p.clone().sub(c).multiplyScalar(T2(f))),s0=sph(a,b,f0),s1=sph(A,B,f1);let dth=s1.theta-s0.theta;dth=Math.atan2(Math.sin(dth),Math.cos(dth));const me2=++fly;FV=1;
 const step=()=>{if(me!=homing)return done();if(M!=m||entering&&fly!=me2){homing=entering=0;return done()}const u=T?Math.min(1,(performance.now()-t0)/T):1,k=u*u*(3-2*u),f=f0+(f1-f0)*k;ctl.target.lerpVectors(b,B,k);if(u<1)cam.position.setFromSphericalCoords(s0.radius*Math.pow(s1.radius/s0.radius,k)/T2(f),s0.phi+(s1.phi-s0.phi)*k,s0.theta+dth*k).add(ctl.target);else cam.position.copy(A);FV=1;lens(f);ctl.update();ask();if(u<1)requestAnimationFrame(step);else{homing=0;if(entering)entering=FV=0;done()}};step()}
const noMove=()=>asleep||matchMedia('(prefers-reduced-motion:reduce)').matches;
// Back to the picture's angle. It always answers, also when there is nothing to move, so the page is never left waiting; touching the map on the way doesn't stop it
function goHome(){const done=()=>requestAnimationFrame(()=>post('map-home-done')),p=gl&&M&&PIC[M.m];entering=0;if(!p){IN=0;inRun++;framed();return done()}const A=new THREE.Vector3(...p.cam),B=new THREE.Vector3(...p.to),there=!IN&&cam.position.distanceTo(A)<1&&ctl.target.distanceTo(B)<1&&Math.abs(cam.fov-picFov())<.01,T=there||noMove()?0:IN?900:600;growBox(0,T);flyTo(A,B,picFov(),T,done)}
// Into the mountain from the picture: about half the distance, still toward the same spot, with the usual lens by the end. A drag or a tap on the way takes over: the lens finishes on its own (lensBack)
function goIn(){const done=()=>requestAnimationFrame(()=>post('map-enter-done')),p=gl&&M&&PIC[M.m],T=noMove()?0:1300;growBox(1,T);if(!p||!FV||entering)return done();const B=new THREE.Vector3(...p.to),k=Math.min(1.8,Math.max(1,16/9/(box.clientWidth/box.clientHeight)));entering=1;flyTo(new THREE.Vector3(...p.cam).sub(B).multiplyScalar(.92*k*T2(p.fov)/T2(38)).add(B),B,38,T,done)}"""+t[j:]
r("if(homing||q.type=='keydown'","if(homing&&!entering||q.type=='keydown'")
r("if(d.type=='map-home')goHome()","if(d.type=='map-home')goHome();if(d.type=='map-enter')goIn()")
r("const p=PIC[M.m];fly++;FV=1;lens(picFov());","const p=PIC[M.m];fly++;homing=entering=0;IN=0;inRun++;framed();FV=1;lens(picFov());")
r("if(FV&&M&&!homing)cam.fov=picFov();","if(FV&&M&&!homing&&!IN)cam.fov=picFov();")
r("ia:{value:new THREE.Vector3(1,0,0)}","ia:{value:new THREE.Vector4(1,0,0,1)}")
assert t.count("uniform vec3 ia,ib[8];")==2; t=t.replace("uniform vec3 ia,ib[8];","uniform vec4 ia;uniform vec3 ib[8];")
# the button for the picture's angle is only for a page that has the picture
r("$('v3').hidden=!gl||!PIC[m];","$('v3').hidden=!gl||!PIC[m]||URLQ.get('view')!='picture';")
# ---- the maps follow every update by themselves: they say which one they show, say so when it is old, and look again every ten minutes, on coming back to the page or when a page around the map wakes it
r("need=Date.now()-bdAt>36e5,","need=Date.now()-bdAt>6e5,")
r("bdAt=t-354e4}}","bdAt=t-54e4}}")
r("function svLoad(){","const freshBd=()=>{if(D&&SV.on&&!asleep&&!document.hidden)svLoad()};setInterval(freshBd,6e4);document.addEventListener('visibilitychange',freshBd);\n// which update of ours the number is from (update: when we made it; as_of: when the app it was copied from was made), and a word when that is long ago\nfunction callAge(W){const t=Date.parse(BD.as_of||BD.made),h=(Date.now()-t)/36e5;return` From our ${BD.update?endAt(BD.update,{hour:'numeric',minute:'2-digit'}).replace(/ /,'\u00a0')+' ':''}${endDay(BD.update||W.issued+'T19:00Z','short')} update, checked ${endAt(t,{hour:'numeric',minute:'2-digit'}).replace(/ /,'\u00a0')}${h>20?' '+endDay(t,'short'):''}.${h>8?` That was ${Math.round(h)} hours ago; newer updates haven’t come in, so check the app.`:''}`}\nfunction svLoad(){")
r(" there.`} Spread by height only.`"," there.`} Spread by height only.${callAge(WC)}`")
r("if(!asleep&&owed){owed=0;ask()}","if(!asleep){if(owed){owed=0;ask()}freshBd()}")
r("W0.first+'/'+W0.in+SV.at","[W0.first,W0.in,W0.likely,W0.so_far,W0.t[0],SV.at]+(BD.as_of||'')")
# the same file again changes nothing on the page
r("async function getBD(){","let bdTxt='';async function getBD(){")
r("const q=await r.json();if(q.maps&&q.ends)BD=q}","const s=await r.text();if(s!=bdTxt){const q=JSON.parse(s);if(q.maps&&q.ends){BD=q;bdTxt=s}}}")
r("if(!need&&!pic)return;","if(!need&&!pic)return;const was=BD;")
r(".then(()=>{bdWait=null;if(SV.on){",".then(()=>{bdWait=null;if(SV.on&&!pic&&BD&&was===BD){if(Date.now()-Date.parse(BD.as_of||BD.made)>288e5)snowUI();return}if(SV.on){")
open(sys.argv[2],'w',encoding='utf8',newline='\n').write(t); print('page',len(t))
