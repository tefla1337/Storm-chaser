# mkcopy.py <maps folder> <out folder> : a private test copy with Jackson only, today's way and the new way behind two buttons, with a clock. .bin files go in JSON, as the page's host refuses them
import sys,os,json,base64,shutil
S,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
t=open(S+'/index.html',encoding='utf-8').read()
def sub(a,b,n=None):
    global t
    assert t.count(a)>0 and (n is None or t.count(a)==n),(t.count(a),a[:80]);t=t.replace(a,b)
B64="const b64=async r=>{const s=(await r.json())[0],q=atob(s),u=new Uint8Array(q.length);for(let i=0;i<u.length;i++)u[i]=q.charCodeAt(i);return new Response(u)};"
HEAD='''<script>'''+B64+'''{const f=window.fetch.bind(window);window.fetch=(u,o)=>/\\.bin$/.test(u)?f(String(u)+'.json',o).then(r=>r.ok?b64(r):r):f(u,o)}
window.OLD=(()=>{try{return localStorage.sq_old=='1'}catch(e){return false}})();window.SEARCH='?m=jackson'+(OLD?'&plain=1':'');try{localStorage.wind6='{"v":0}'}catch(e){}</script>'''
sub('location.search','window.SEARCH');sub("if(location.hostname==='localhost')window.DBG=","window.DBG=",1)
t=t.replace('<head>','<head>'+HEAD,1)
t=t.replace('<title>Where the wind leaves snow</title>','<title>Faster storm map, Jackson test</title><meta name="claude:search" content="A test copy of a 3D ski mountain map of Jackson Hole. Two buttons switch between the current way of loading terrain and a faster one, view buttons fly to steep spots, and a clock shows how long full detail takes.">',1)
BAR='''<style>#tb{position:fixed;left:0;right:0;bottom:0;z-index:9999;background:#12382e;color:#fff;font:600 15px/1.3 Barlow,"Segoe UI",sans-serif;padding:8px 10px calc(8px + env(safe-area-inset-bottom));display:flex;flex-wrap:wrap;gap:6px;align-items:center}#tb button{font:inherit;min-height:44px;padding:0 12px;border:1px solid #fff8;border-radius:6px;background:none;color:#fff}#tb button[aria-pressed=true]{background:#fff;color:#12382e}#tb b{flex-basis:100%;font-size:16px}#mt{display:none!important}body{padding-bottom:150px}#map.tbf{position:fixed!important;left:0;top:0;width:100vw!important;height:calc(100dvh - var(--tb,120px))!important;max-width:none!important;z-index:9998}</style>
<div id="tb"><b id="tbt" role="status">Loading the mountain</b><button id="tb0">Today's way</button><button id="tb1">New way</button><button data-v="tower">Tower Three</button><button data-v="corbet">Corbet's</button><button data-v="far">From far</button></div>
<script>{const $=i=>document.getElementById(i),V={tower:[[1735,1875],[1905,1735],0,105],corbet:[[850,1833],[960,1745],0,60],far:[[1735,1875],[2500,1300],0,300]};
for(const[i,o]of[['tb0',true],['tb1',false]]){$(i).setAttribute('aria-pressed',OLD==o);$(i).onclick=()=>{try{localStorage.sq_old=o?'1':'0'}catch(e){}location.reload()}}
const E=[],cl=console.log.bind(console);console.log=(...a)=>{if(/^(fast|cliffs|finer|square|grade|early)/.test(a[0]))E.push(a.map(v=>v&&v.message||v).join(' ').slice(-90));cl(...a)};let LT=null;try{if(PerformanceObserver.supportedEntryTypes.includes('longtask')){LT=[];new PerformanceObserver(l=>LT.push(...l.getEntries())).observe({entryTypes:['longtask']})}}catch(e){}let run=0,first=1;const fly=k=>{const v=V[k];DBG(`(()=>{const p=${JSON.stringify(v)};st.v=0;st.c=4;setLay({});ctl.target.set(p[0][0],hBase(...p[0])+p[2],p[0][1]);cam.position.set(p[1][0],hBase(...p[1])+p[3],p[1][1]);ctl.update();draw();ask()})()`)};
const go=async k=>{const me=++run,t0=performance.now(),was=first,first1=was;first=0;fly(k);let s0='',t=t0,slow=0,last=t0,seen=t0,away=0;const fr=()=>{const n=performance.now();if(LT)slow=Math.max(0,...LT.filter(e=>e.startTime+e.duration>t0).map(e=>e.duration));else if(!document.hidden)slow=Math.max(slow,n-last);last=n;if(me==run&&n-t<2500)requestAnimationFrame(fr)};requestAnimationFrame(fr);
 while(me==run){await new Promise(r=>setTimeout(r,60));await new Promise(r=>requestAnimationFrame(r));{const n=performance.now(),g=n-seen;seen=n;if(g>1500&&!(slow>1000)){away=1;t+=g}}DBG('ask()');const s=DBG('[FINE.n,FINE.fine,FINE.cl.filter(F=>F.cshow).length].join()'),n=performance.now();if(s!=s0){s0=s;t=n}const q=s0.split(',');$('tbt').textContent=(OLD?"Today's way: ":'New way: ')+(n-t>2500&&q[0]>0?`full detail after ${((t-t0)/1000).toFixed(1)} s, longest freeze ${(slow/1000).toFixed(2)} s`+(was?' (first view, with the download)':' (this view)'):`${((n-t0)/1000).toFixed(1)} s, loading`)+`. ${q[0]} squares, ${q[2]} with 3D rock`+(OLD||DBG('SQ.ok')?'':'. Helpers off, fell back to the old way')+(away?'. The page was in the background, so press a view again for a fair time':'')+(E.length?`. ${E.length} faults, last: ${E[E.length-1]}`:'');if(n-t>(first1?6000:2500)&&q[0]>0||n-t0>60000&&!away)break}};
document.querySelectorAll('#tb [data-v]').forEach(b=>b.onclick=()=>go(b.dataset.v));
const w=()=>{if(window.DBG&&document.querySelector('#map canvas')?.dataset.drawn){const m=$('map');m.classList.add('tbf');new ResizeObserver(()=>{document.documentElement.style.setProperty('--tb',$('tb').offsetHeight+'px');dispatchEvent(new Event('resize'))}).observe($('tb'));setTimeout(()=>go('tower'),1200)}else setTimeout(w,60)};w()}</script>'''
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
