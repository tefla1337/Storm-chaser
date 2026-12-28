# mkcopy.py <maps folder> <out folder> : a private test copy with Jackson only, today's way and the new way behind two buttons, with a clock. .bin files go in JSON, as the page's host refuses them
import sys,os,json,base64,shutil
S,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
t=open(S+'/index.html',encoding='utf-8').read()
def sub(a,b,n=None):
    global t
    assert t.count(a)>0 and (n is None or t.count(a)==n),(t.count(a),a[:80]);t=t.replace(a,b)
B64="const b64=async r=>{const s=(await r.json())[0],q=atob(s),u=new Uint8Array(q.length);for(let i=0;i<u.length;i++)u[i]=q.charCodeAt(i);return new Response(u)};"
HEAD='''<script>'''+B64+'''{const f=window.fetch.bind(window);window.fetch=(u,o)=>/\\.bin$/.test(u)?f(String(u)+'.json',o).then(r=>r.ok?b64(r):r):f(u,o)}
window.LS={get(k){try{const v=localStorage[k];return v==null?'':v}catch(e){}try{return JSON.parse(window.name)[k]||''}catch(e){return''}},set(k,v){try{localStorage[k]=v;return}catch(e){}let o={};try{o=JSON.parse(window.name)}catch(e){}o[k]=v;window.name=JSON.stringify(o)}};window.OLD=LS.get('sq_old')=='1';window.SEARCH='?m=jackson'+(OLD?'&plain=1':'');try{localStorage.wind6='{"v":0}';localStorage.removeItem('rock3d')}catch(e){}</script>'''
sub('location.search','window.SEARCH');sub("if(location.hostname==='localhost')window.DBG=","window.DBG=",1)
t=t.replace('<head>','<head>'+HEAD,1)
t=t.replace('<title>Where the wind leaves snow</title>','<title>Faster storm map, Jackson test</title><meta name="claude:search" content="A test copy of a 3D ski mountain map of Jackson Hole. Two buttons switch between the current way of loading terrain and a faster one, view buttons fly to steep spots, and a clock shows how long full detail takes.">',1)
BAR='''<style>#tb{position:fixed;left:0;right:0;bottom:0;z-index:9999;background:#12382e;color:#fff;font:600 15px/1.3 Barlow,"Segoe UI",sans-serif;padding:8px 10px calc(8px + env(safe-area-inset-bottom));display:flex;flex-wrap:wrap;gap:6px;align-items:center}#tb button{font:inherit;min-height:44px;padding:0 12px;border:1px solid #fff8;border-radius:6px;background:none;color:#fff}#tb button[aria-pressed=true]{background:#fff;color:#12382e}#tb b,#tb span{flex-basis:100%;font-size:16px}#tb span{font-weight:500}#tbt0{background:#fff!important;color:#12382e!important}#mt{display:none!important}body{padding-bottom:150px}#map.tbf{position:fixed!important;left:0;top:0;width:100vw!important;height:calc(100dvh - var(--tb,120px))!important;max-width:none!important;z-index:9998}</style>
<div id="tb"><b id="tbt">Loading the mountain</b><span id="tbs" role="status">Press Run the test and leave the page open for about 4 minutes. It saves by itself.</span><button id="tbt0">Run the test</button><button id="tb0">Today's way</button><button id="tb1">New way</button><button data-v="tower">Tower Three</button><button data-v="corbet">Corbet's</button><button data-v="far">From far</button></div>
<script>{const $=i=>document.getElementById(i),V={tower:[[1735,1875],[1905,1735],0,105],corbet:[[850,1833],[960,1745],0,60],far:[[1735,1875],[2500,1300],0,300]};
for(const[i,o]of[['tb0',true],['tb1',false]]){$(i).setAttribute('aria-pressed',OLD==o);$(i).onclick=()=>{LS.set('sq_test','');LS.set('sq_old',o?'1':'0');location.reload()}}
// each run is saved in the page's own database (runs/...), and kept in the browser until it is
const DBP=(async()=>{try{return await window.claude?.use('db')||null}catch(e){return null}})(),lim=(p,ms)=>Promise.race([p,new Promise((_,j)=>setTimeout(()=>j(Error('no answer')),ms))]);
let way=OLD,sw='',wait=[];try{wait=JSON.parse(LS.get('sq_wait')||'[]')}catch(e){}let sending=Promise.resolve();
const flush=()=>sending=sending.then(async()=>{const db=await lim(DBP,65000);if(!db)throw Error('no database');while(wait.length){await lim(db.doc('runs/'+wait[0].id).set(wait[0]),15000);wait.shift();LS.set('sq_wait',JSON.stringify(wait))}return true}).catch(e=>{cl('save',e);return false});
const save=o=>{wait.push({id:Date.now().toString(36)+Math.random().toString(36).slice(2,6),at:new Date().toISOString(),build:5,way:way?'today':'new',w:innerWidth,h:innerHeight,dpr:devicePixelRatio,touch:navigator.maxTouchPoints>0,ua:navigator.userAgent.slice(0,200),...o});LS.set('sq_wait',JSON.stringify(wait));return flush()};
// the whole test, all in one page load: once to download, each way twice (today, new, new, today), then a tour of six views in each. The way is switched by letting go of every square, as when the mountain changes. The last thing begun is saved too, so a crash shows where.
// Both ways share this page's early shader programs, so today's way is helped a little. On a computer it also gets the new reach
const PLAN=[[0,0],[1,1],[0,1],[0,1],[1,1],[0,2],[1,2]];let T=null;try{T=JSON.parse(LS.get('sq_test')||'null')}catch(e){}const setT=()=>LS.set('sq_test',T?JSON.stringify(T):'');
const say=x=>$('tbs').textContent=x,nap=ms=>new Promise(r=>setTimeout(r,ms));
$('tbt0').onclick=()=>{T={b:5,i:0,id:Date.now().toString(36),on:0,res:[]};setT();if(OLD){LS.set('sq_old','0');location.reload()}else test()};
const mark=(stage,view)=>{if(!T)return;save({id:'stage-'+T.id,stage,view:view||'',test:T.id,step:T.i,mode:PLAN[T.i][1],since:Math.round(performance.now())})};
const finish=()=>{const R=T.res;T=null;setT();const m=(w,v)=>{const a=R.filter(x=>x[0]==w&&x[1]==v).map(x=>x[2]);return a.length?(a.reduce((p,c)=>p+c)/a.length).toFixed(1)+' s':'no result'};return flush().then(ok=>say(`Test done${ok?' and saved. You can close this page.':', but saving failed. Please send a screenshot.'} Tower Three: today ${m('today','tower')}, new ${m('new','tower')}. Corbet's: today ${m('today','corbet')}, new ${m('new','corbet')}.`))};
const test=async()=>{const me=T.id;try{await navigator.wakeLock?.request('screen')}catch(e){}
 while(T&&T.id==me&&T.i<PLAN.length){const[o,md]=PLAN[T.i];T.on=1;setT();way=!!o;sw=`FINE.drop();SQ.ok=${o?0:1}`;
  for(const v of md==2?['tower','corbet','far','tower','corbet','far']:md?['tower','corbet']:['tower']){say(`Test ${T.i+1} of ${PLAN.length} is running. Keep this page open and the screen on.`);mark('view',v);const q=await go(v);if(!q||!T||T.id!=me)return;if(md==1&&!q.away)T.res.push([o?'today':'new',v,q.full])}
  T.i++;T.on=0;setT()}
 if(T&&T.id==me)finish()};
const E=[],cl=console.log.bind(console);console.log=(...a)=>{if(/^(fast|cliffs|finer|square|grade|early)/.test(a[0]))E.push(a.map(v=>v&&v.message||v).join(' ').slice(-90));cl(...a)};let LT=null;try{if(PerformanceObserver.supportedEntryTypes.includes('longtask')){LT=[];new PerformanceObserver(l=>LT.push(...l.getEntries())).observe({entryTypes:['longtask']})}}catch(e){}let run=0,first=1,hid=0,drawnAt=0;document.addEventListener('visibilitychange',()=>{if(document.hidden)hid=1});const fly=k=>{const v=V[k];DBG(`(()=>{const p=${JSON.stringify(v)};st.v=0;st.c=4;setLay({});ctl.target.set(p[0][0],hBase(...p[0])+p[2],p[0][1]);cam.position.set(p[1][0],hBase(...p[1])+p[3],p[1][1]);ctl.update();draw();ask()})()`)};
const go=async k=>{const me=++run,t0=performance.now(),was=first,first1=was;first=0;hid=document.hidden?1:0;if(sw)DBG(sw);fly(k);if(sw)DBG('FINE.open()');sw='';let s0='',t=t0,slow=0,last=t0,seen=t0,away=0;const fr=()=>{const n=performance.now();if(LT)slow=Math.max(0,...LT.filter(e=>e.startTime+e.duration>t0).map(e=>e.duration));else if(!document.hidden)slow=Math.max(slow,n-last);last=n;if(me==run&&n-t<2500)requestAnimationFrame(fr)};requestAnimationFrame(fr);
 while(me==run){await new Promise(r=>setTimeout(r,60));await new Promise(r=>requestAnimationFrame(r));{const n=performance.now(),g=n-seen;seen=n;if(hid)away=1;if(LT&&g>1500&&!(slow>1000)){away=1;t+=g}}DBG('ask()');const s=DBG('[FINE.n,FINE.fine,FINE.cl.filter(F=>F.cshow).length].join()'),n=performance.now();if(s!=s0){s0=s;t=n}const q=s0.split(',');$('tbt').textContent=(way?"Today's way: ":'New way: ')+(n-t>2500&&q[0]>0?`full detail after ${((t-t0)/1000).toFixed(1)} s, longest freeze ${(slow/1000).toFixed(2)} s`+(was?' (first view, with the download)':' (this view)'):`${((n-t0)/1000).toFixed(1)} s, loading`)+`. ${q[0]} squares, ${q[2]} with 3D rock`+(way||DBG('SQ.ok')?'':'. Helpers off, fell back to the old way')+(away?'. The page was in the background, so press a view again for a fair time':'')+(E.length?`. ${E.length} faults, last: ${E[E.length-1]}`:'');if(n-t>(first1?T?4000:6000:2500)&&q[0]>0||n-t0>60000){const o={view:k,full:+((t-t0)/1000).toFixed(2),done:n-t0<=60000,freeze:+(slow/1000).toFixed(2),freezeBy:LT?'longtask':'frames',squares:+q[0],fine:+q[1],rock:+q[2],first:!!was,away:!!away,helpers:!!DBG('SQ.ok'),rockOn:!!DBG('ROCK.on||!FINE.small'),lost:DBG('R3.getContext().isContextLost()'),drawn:+(drawnAt/1000).toFixed(2),faults:E.length,fault:E[E.length-1]||'',test:T?T.id:'',step:T?T.i:-1,mode:T?PLAN[T.i][1]:0};
  if(!T)say('Saving this run');const p=save(o).then(ok=>{if(!T)say(ok?'This run is saved':'Saving failed, please send a screenshot')});return o}}};
if(T&&T.b!=5){save({view:'',test:T.id,step:T.i,note:'older test found, on '+T.on+', tries '+T.tries});T=null;setT()}
if(T&&T.on){save({view:'',test:T.id,step:T.i,died:true,way:PLAN[T.i][0]?'today':'new'});T.on=0;T.i++;setT()}
if(T&&OLD){T=null;setT()}
mark('opened');flush();
document.querySelectorAll('#tb [data-v]').forEach(b=>b.onclick=()=>{if(T){T=null;setT();say('Test stopped')}go(b.dataset.v)});
const w=()=>{if(window.DBG&&document.querySelector('#map canvas')?.dataset.drawn){const m=$('map');m.classList.add('tbf');new ResizeObserver(()=>{document.documentElement.style.setProperty('--tb',$('tb').offsetHeight+'px');dispatchEvent(new Event('resize'))}).observe($('tb'));drawnAt=performance.now();mark('drawn');setTimeout(()=>{if(T)test();else go('tower')},1200)}else setTimeout(w,60)};w()}</script>'''
i=t.rindex('</body>') if '</body>' in t else len(t);t=t[:i]+BAR+t[i:]
open(O+'/index.html','w',encoding='utf-8',newline='\n').write(t)
w=open(S+'/square.js',encoding='utf-8').read();a="const get=async u=>{const r=await fetch(u,";assert w.count(a)==1 and w.count("if(r.ok)return r;")==1
w=B64+'\n'+w.replace(a,"const get=async u=>{const bin=u.endsWith('.bin'),r=await fetch(bin?u+'.json':u,").replace("if(r.ok)return r;","if(r.ok)return bin?b64(r):r;");open(O+'/square.js','w',encoding='utf-8',newline='\n').write(w)
F=['three.min.js','data.json','cliffs.json','depths.json','local.json','grain-rock.webp','grain-snow.webp']+[f'barlow-{k}.woff2' for k in (400,500,600,700)]+['trees-a.webp','trees-b.webp']
m='jackson';F+=[f'{m}-{x}' for x in 'h.bin tr.bin snow.jpg photo.jpg wind.png lit-10.webp lit-cloud.webp tiles.json fine.json bld.json tint.webp woods.png flow.png soft.png sun.png'.split()]
for i,k,*_ in json.load(open(f'{S}/{m}-tiles.json'))['t']:F+=[f'{m}-t{i}_{k}-{x}' for x in ('h.png','lit-10.webp','fine.webp','rock.webp','cliff.bin','rock3.bin')]
n=0
for f in F:
    p=f'{S}/{f}'
    if not os.path.exists(p):continue
    n+=1
    if f.endswith('.bin'):json.dump([base64.b64encode(open(p,'rb').read()).decode()],open(f'{O}/{f}.json','w'))
    else:shutil.copy(p,f'{O}/{f}')
print(n+2,'files',round(sum(os.path.getsize(f'{O}/{f}') for f in os.listdir(O))/1e6,1),'MB')
