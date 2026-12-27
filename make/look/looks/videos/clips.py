# clips.py <page in> <page out>: a card beside the map for a named jump, cliff or chute, with its video, and a short flight to it.
# Runs after local.py. The videos are in local.json (field v, see PROCESS.md, "A video for every spot"). Stops if a spot it changes has moved
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]);t=t.replace(a,b)
# ---- looks
r("</style></head><body>","""#spot{margin:0 0 20px;padding:12px 14px 14px;border:1px solid var(--line);border-radius:8px}#spot .sh{display:flex;gap:10px;justify-content:space-between;align-items:start}#spot h2{margin:5px 0 8px;font-size:22px}#spot p{margin:10px 0 0;font-size:15.5px;line-height:1.45}#spot .sx{flex:none;width:44px;margin:-6px -8px 0 0;border:0;background:none;color:inherit;font-size:24px;line-height:1}#spot .vb{position:relative;aspect-ratio:16/9;border-radius:6px;overflow:hidden;background:#0c1512}#spot .vb>*{position:absolute;inset:0;width:100%;height:100%;border:0;padding:0;margin:0}#spot .vb img{object-fit:cover}#spot .vp{display:grid;place-items:center;background:none;color:#fff;border-radius:6px}#spot .vp span{display:flex;gap:9px;align-items:center;padding:9px 16px 9px 12px;border-radius:24px;background:#0d1a16e8;font-size:16px}#spot .vp a{color:inherit}#spot .vp svg{width:20px;height:20px}#spot .vt{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px;align-items:center}#spot .vt a{color:inherit;font-weight:600;font-size:15px;min-height:44px;display:inline-flex;align-items:center}#sps{border:1px solid var(--line);background:none;color:inherit;width:100%}#sps option{background:var(--bg);color:var(--ink)}@media(min-width:861px){html:not(.em) .main{gap:0 26px;grid-template-rows:auto 1fr}html:not(.em) .main>.stick{grid-column:1;grid-row:1/3}html:not(.em) .main>section:not(.stick){grid-column:2;grid-row:2}.main>#spot{grid-column:2;grid-row:1}}@media(max-width:860px){#read:empty{min-height:0;margin:0}#spot{margin:10px 0 4px}#spb{flex:1 1 100%}}</style></head><body>""")
r('<div class="tools"><div class="pp"><span class="lb">Color slopes by</span>','<div class="tools"><div id="spb" hidden><label for="sps">Known jumps, cliffs and chutes</label><select id="sps"></select></div><div class="pp"><span class="lb">Color slopes by</span>')
r('<section class="ps"><h2 id="shd">','<div id="spot" role="region" aria-labelledby="spn" hidden></div><section class="ps"><h2 id="shd">')
# ---- what is under the pointer: the spot itself instead of its words
r("return g?locSay(g[1]):''},","return g?g[1]:null},")
r("if(!h||!(M.lo||[]).length)return'';let b=null;","if(!h||!(M.lo||[]).length)return null;let b=null;")
r("return b?locSay(b):''};","return b};")
r("if(M&&q&&q[M.m]){M.bk=0;paint()}}).catch(","if(M&&q&&q[M.m]){M.bk=0;paint()}SPOT.list()}).catch(")
r("$('read').textContent=q;tip(p,q);return}}\n const h=hit(","SPOT.open(q,p);return}}\n const h=hit(")
r("const q=locNear(h,e.pointerType=='mouse'?5:9);if(q){sel=null;mark(0);paint();$('read').textContent=q;tip(p,q);return}","const q=locNear(h,e.pointerType=='mouse'?5:9);if(q){sel=null;mark(0);paint();SPOT.open(q,p);return}")
r("if(lq){$('read').textContent=lq;tip(p,lq);return}","if(lq){$('read').textContent=SPOT.brief(lq);tip(p,SPOT.brief(lq));return}")
r("if(ln){$('read').textContent=ln;tip(p,ln);return}","if(ln){$('read').textContent=SPOT.brief(ln);tip(p,SPOT.brief(ln));return}")
r(" if(!M||M.m!=st.m){sel=null;sl=-1;M=null;tip();"," if(!M||M.m!=st.m){sel=null;sl=-1;M=null;tip();SPOT.close(st.m);SPOT.list();")
r("wait||load(st.m).catch(","wait||load(st.m).then(SPOT.arrived).catch(")
# ---- the flight, shared with the runs' own
r(" const p0=cam.position.clone(),t0=ctl.target.clone(),d0="," glide(C,to)}\nfunction glide(C,to){const still=matchMedia('(prefers-reduced-motion:reduce)').matches,p0=cam.position.clone(),t0=ctl.target.clone(),d0=")
r("let fly=0;function fit(I){","""// The card for a known jump, cliff or chute. l.v in local.json: videos, best first. u link, h the second they take off, s where to start (4 seconds before h if left out), w what it shows.
// Nothing comes from YouTube before a card is opened, then one still picture, and the player only once you press Play. A page that may not hold the player (a test copy) keeps the link
const SPOT=(()=>{const el=$('spot'),wide=matchMedia('(min-width:861px)'),YT='https://www.youtube-nocookie.com',home=el.nextElementSibling;let L=null,LM='',V=null,fr=null,ok=0,half=0;
 const id=u=>(/^https:\\/\\/(?:www\\.|m\\.)?(?:youtube\\.com\\/(?:watch\\?(?:.*&)?v=|shorts\\/|embed\\/)|youtu\\.be\\/)([\\w-]{11})/.exec(u)||[])[1],from=v=>Math.max(0,v.s??(v.h??0)-4),clock=s=>`${Math.floor(s/60)}:${String(Math.floor(s%60)).padStart(2,'0')}`,
  safe=v=>/^https:\\/\\//.test(v.u),site=u=>/instagram\\.com/.test(u)?'Instagram':/tiktok\\.com/.test(u)?'TikTok':/vimeo\\.com/.test(u)?'Vimeo':'its site',out=v=>id(v.u)?`https://www.youtube.com/watch?v=${id(v.u)}&t=${Math.floor(from(v))}s`:v.u,
  link=(v,t)=>`<a href="${esc(out(v))}" target="_blank" rel="noopener">${t}</a>`,say=(func,args)=>fr&&fr.contentWindow.postMessage(JSON.stringify({event:'command',func,args}),YT);
 const place=()=>{if(wide.matches){if(el.nextElementSibling!=home)home.before(el)}else if($('read').nextElementSibling!=el)$('read').after(el)};wide.addEventListener('change',()=>{if(!fr)place()});  // moving a player would start it over, so it stays where it is until it's closed
 function draw(){fr=null;half=0;const A=(L.v||[]).filter(safe);V=V&&A.includes(V)?V:A.find(v=>id(v.u))||null;const more=A.filter(v=>v!=V),n=esc(L.n)+(L.g?'?':'');
  el.innerHTML=`<div class="sh"><h2 id="spn">${n}</h2><button class="sx" aria-label="Close ${esc(L.n)}">×</button></div>${V?`<div class="vb"><img alt="" src="https://i.ytimg.com/vi/${id(V.u)}/hqdefault.jpg"><button class="vp"><span><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 2.5v15l12-7.5z" fill="#ffd400"/></svg>Play from ${clock(from(V))}</span></button></div><p class="m">${V.w?esc(V.w[0].toUpperCase()+V.w.slice(1))+'. ':''}${V.h==null?'':`Starts just before ${L.k=='jump'?'the jump':'it comes up'}.`}</p><div class="vt"><button class="pl ag" hidden>Play it again</button><button class="pl hs" aria-pressed="false" hidden>Half speed</button>${link(V,'Open on YouTube')}</div>`:''}${more.map(v=>id(v.u)?`<div class="vt"><button class="pl ot" data-i="${A.indexOf(v)}">Other video${v.w?': '+esc(v.w):''}</button></div>`:`<div class="vt">${link(v,`Watch on ${site(v.u)}${v.w?': '+esc(v.w):''}`)}${v.h==null?'':`<span class="m">Look at ${clock(v.h)}; it can’t start there by itself.</span>`}</div>`).join('')}<p>${esc(L.t[0].toUpperCase()+L.t.slice(1))}.</p>`;
  el.querySelector('.sx').onclick=()=>{close();box.focus({preventScroll:true})};const im=el.querySelector('.vb img');if(im)im.onerror=()=>im.remove();el.querySelectorAll('.ot').forEach(b=>b.onclick=()=>{V=A[b.dataset.i];draw();play()});
  if(V){el.querySelector('.vp').onclick=play;el.querySelector('.ag').onclick=()=>{say('seekTo',[from(V),true]);say('playVideo',[])};el.querySelector('.hs').onclick=e=>{half^=1;say('setPlaybackRate',[half?.5:1]);e.target.setAttribute('aria-pressed',!!half);e.target.textContent=half?'Normal speed':'Half speed'}}}
 function play(){const s=from(V),f=document.createElement('iframe');ok=0;f.title=`Video of ${L.n}`;f.allow='autoplay; encrypted-media; fullscreen; picture-in-picture';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';
  f.src=`${YT}/embed/${id(V.u)}?autoplay=1&playsinline=1&rel=0&enablejsapi=1&start=${Math.floor(s)}&origin=${encodeURIComponent(location.origin)}`;
  // the address takes whole seconds only, so a start between two is asked for once the player answers
  f.onload=()=>{let n=0;const ask=()=>{if(fr==f&&!ok&&n++<20){f.contentWindow.postMessage('{"event":"listening","id":1}',YT);setTimeout(ask,250)}};ask()};const b=el.querySelector('.vb');b.replaceChildren(f);fr=f;f.focus({preventScroll:true})}
 addEventListener('message',e=>{if(!fr||ok||e.origin!=YT||e.source!=fr.contentWindow)return;ok=1;const s=from(V);if(s%1>.05)say('seekTo',[s,true]);el.querySelectorAll('.ag,.hs').forEach(b=>b.hidden=false)});
 document.addEventListener('securitypolicyviolation',e=>{if(fr&&/youtube/.test(e.blockedURI)){fr=null;el.querySelector('.vb').innerHTML=`<div class="vp">${link(V,'<span>This page can’t play it here. Open on YouTube</span>')}</div>`}});
 function close(m){if(!L||LM==m)return;L=V=fr=null;el.hidden=true;el.textContent='';$('sps').value='';place()}
 // All the known spots on this mountain, ones with a video first
 function list(){const A=LOC&&LOC[st.m]||[],s=$('sps');$('spb').hidden=!A.length;const O=(f,t)=>{const o=A.map((l,i)=>[l,i]).filter(([l])=>!!(l.v||[]).some(safe)==f).sort((a,b)=>a[0].n.localeCompare(b[0].n));return o.length?`<optgroup label="${t}">${o.map(([l,i])=>`<option value="${i}">${esc(l.n)}${l.g?'?':''}</option>`).join('')}</optgroup>`:''};
  s.innerHTML='<option value="">Pick one to see it</option>'+O(true,'With a video')+O(false,'No video yet');s.onchange=()=>{const l=A[s.value];if(l)open(l,null)};if(L)s.value=A.indexOf(L)}
 // Flies in from below, where the drop shows. Close enough already: the map stays put, unless it was picked from the list
 function go(l,far){if(!gl||!M||M.m!=st.m||!inn(l.x,l.y))return;const Q=l.q||[[l.x,l.y]],mid=k=>{const a=Q.map(q=>q[k]);return(Math.min(...a)+Math.max(...a))/2},x=mid(0),z=mid(1),e=Math.max(...[0,1].map(k=>{const a=Q.map(q=>q[k]);return Math.max(...a)-Math.min(...a)})),[f0,f1]=l.f||[0,1100],d=Math.max(f0*1.15,Math.min(f1*.85,l.q?Math.max(260,Math.min(900,e*2)):l.k=='jump'?250:650)),now=cam.position.distanceTo(ctl.target);
  if(!far&&now<=d*1.3)return;let gx=0,gz=0;for(const[a,b]of[[0,0],[25,0],[-25,0],[0,25],[0,-25]])if(inn(x+a,z+b)){const[g,f]=slope(x+a,z+b);gx+=g*Math.sin(f/57.3);gz-=g*Math.cos(f/57.3)}
  const C=new THREE.Vector3(x,hAt(x,z),z),B=Math.atan2(gx,gz),at=(az,el)=>C.clone().add(new THREE.Vector3(Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el)).multiplyScalar(d)),o=cam.position.clone();let to=null;
  for(const[a,u]of[[B,.5],[B+.5,.55],[B-.5,.55],[B,.8],[B,1.2]]){const c=at(a,u);cam.position.copy(c);const s=(!inn(c.x,c.z)||hAt(c.x,c.z)+25<c.y)&&seen(l.x,l.y);cam.position.copy(o);if(!to||s){to=c;if(s)break}}glide(C,to)}
 function open(l,p){if(EM){if(p){$('read').textContent=locSay(l);tip(p,locSay(l))}return}tip();if(l!=L||!fr){L=l;LM=st.m;V=null;fr=null;place();el.hidden=false;draw()}$('read').textContent=wide.matches?l.n+(l.g?'?':''):'';$('sps').value=LOC[st.m].indexOf(l);
  if(!p){sl=-1;sel=null;mark(0);if(M)paint()}const b=wide.matches?'auto':matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',c=el.getBoundingClientRect(),m=box.getBoundingClientRect();
  if(wide.matches){if(c.top<0||c.top>innerHeight*.6)el.scrollIntoView({block:'start',behavior:b})}else if(!p||c.top+300>innerHeight||m.top<0)box.scrollIntoView({block:'start',behavior:b});go(l,!p)}
 // Under the pointer: the words, or only the name while its card is open
 const brief=l=>l==L?l.n+(l.g?'?':''):locSay(l);
 return{open,close,list,brief,arrived:()=>{if(L)go(L,true)}}})();
let fly=0;function fit(I){""")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('clips ok')
