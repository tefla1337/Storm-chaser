const{chromium}=require('playwright'),fs=require('fs');
const VIEWS=['copper','winterpark','abasin','steamboat','snowmass','highlands','altabird:Alta','altabird:Snowbird','jackson'],KEYS=['copper','winterpark','abasin','steamboat','snowmass','highlands','altabird','jackson'];
const W=(f,extra={},sun=0,temp=10)=>{const hours=[];for(let k=0;k<48;k++){const i=k-5;const t=new Date(Date.parse('2026-12-23T19:00Z')+k*36e5).toISOString().slice(0,16)+'Z';const[dir,mph,snow]=(i>=0&&i<24)?f(i):[270,5,0];hours.push({t,dir,mph,snow,sun,temp})}return{run:'2026-12-23T18:00Z',maps:Object.fromEntries(KEYS.map(k=>[k,{tested:true,...extra,hours}]))}};
const F={between:i=>i==10||i==11?[292.5,35,.25]:[90,5,0],oblique:i=>i==10?[250,30,.5]:[90,5,0],sunnysmall:i=>i<5?[202,25,.1]:[0,3,0],sw08:i=>i<8?[225,20,.1]:[0,3,0],opp:i=>[i<12?90:270,35,.2],
dribble:i=>i==10?[270,30,.02]:[90,5,.019],calmbig:i=>[270,8,.3],dryblow:i=>[270,45,0],c4:i=>[[0,90,180,270][Math.floor(i/6)],25,.2],c360:i=>[i*15,25,.2],c360off:i=>[(100+i*15)%360,25,.2],turn:i=>[i<12?200:320,28,.15]};
let seed=7;const rnd=()=>(seed=seed*48271%2147483647)/2147483647;
for(let n=0;n<14;n++){const base=rnd()*360,sw=rnd()*200-100,amt=[.015,.03,.06,.12][n%4],v=Array.from({length:24},(_,i)=>[Math.round(base+sw*i/23+rnd()*40)%360+0,Math.round(6+rnd()*30),rnd()<.5?+(rnd()*amt*2).toFixed(3):0]);v.forEach(x=>x[0]=(x[0]+360)%360);F['r'+n]=i=>v[i]}
const S=Object.fromEntries(Object.entries(F).map(([n,f])=>[n,W(f,{},n=='sunnysmall'?600:0)]));
S.spring=null;delete S.spring;
S.utah=W(F.calmbig,{source:'University of Utah'});S.utahdry=W(F.dryblow,{source:'University of Utah'});S.evil=W(F.calmbig,{source:'<img src=x onerror=window.__pw=1>'});S.evil2=W(F.sw08,{source:'University of Utah<img src=x onerror=window.__pw=1>'});
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=swiftshader','--ignore-gpu-blocklist']});const all=[];
await Promise.all([0,1,2].map(async k=>{for(const v of VIEWS.filter((_,i)=>i%3==k)){const c=await b.newContext({viewport:{width:1100,height:800}}),p=await c.newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.clock.setFixedTime(new Date('2026-12-23T21:40Z'));await p.route('**/data/storm.json',r=>r.fulfill({json:S.opp}));await p.route('**/maps/?*',r=>r.fulfill({contentType:'text/html',body:fs.readFileSync('maps/index.html','utf8').replace('}</script><script>{',()=>';window.__e=c=>eval(c)}</script><script>{')}));
await p.goto('http://127.0.0.1:8171/maps/?m='+v);const key=v.split(':')[0];await p.waitForFunction(k=>document.querySelector('#map canvas')?.dataset.drawn==k,key,{timeout:60000});
for(const[n,s]of Object.entries(S)){const r=await p.evaluate(s=>{window.__S=s;return __e(`(()=>{FS=window.__S;st.f='';draw();const R=D[st.m],mn=mine(R);return{d:X?.d,y:X?.y,s:X?.s,tot:X?.tot,turn:!!X?.turn,mess:!!X?.mess,
areas:R.areas.map((a,i)=>mn.includes(a)&&PL.a[i]?{n:PL.a[i].n,m:PL.a[i].m,w:a.w,why:PL.why(PL.a[i])}:null).filter(Boolean),mix:X?.mix,care:!$('care').hidden&&$('care').textContent,say:$('fsay').textContent,html:$('fsay').innerHTML,sum:$('sum').textContent,pw:!!window.__pw,level:$('hd').textContent}})()`)},s);
 const col=s.maps[key].hours.slice(5,29),steep=r.areas.filter(a=>a.m>=3);
 const sc=(w,d)=>{const a=d/45,i=Math.floor(a)%8,f=a-Math.floor(a);return w[i]*(1-f)+w[(i+1)%8]*f};
 const amt=steep.map(a=>[a.n,col.filter(x=>x.snow>=.02&&x.mph>=12&&sc(a.w,x.dir)>=.15-1e-9).reduce((t,x)=>t+x.snow,0),(r.mix||[]).reduce((t,q,j)=>t+(a.w[j]>=.15?q:0),0)*r.tot]);
 const tot=col.reduce((t,x)=>t+x.snow,0),day=col.slice(17).reduce((t,x)=>t+x.mph,0)/7,strong=tot>=1&&day>=25&&steep.length>0;
 const best=amt.sort((a,b)=>b[1]-a[1])[0],exp=r.y!=3&&((best&&best[1]>=.3-1e-9)||strong);
 all.push({v,n,y:r.y,s:r.s,d:r.d,tot:+tot.toFixed(2),exp,got:!!r.care,best:best&&[best[0],+best[1].toFixed(2),+best[2].toFixed(2)],maxcode:+Math.max(0,...amt.map(a=>a[2])).toFixed(2),turn:r.turn,mess:r.mess,say:r.say,sum:r.sum,pw:r.pw,html:r.html,
  cancel:r.areas.filter(a=>/mostly cancel/.test(a.why)).map(a=>[a.n,+Math.max(...r.mix.map((q,j)=>q>.001?Math.abs(a.w[j]):0)).toFixed(2)]),areas:steep.length})}
if(errs.length)console.log('ERR',v,errs.slice(0,3));await c.close()}}));
fs.writeFileSync('r.json',JSON.stringify(all));
console.log('runs',all.length,'days',[...new Set(all.map(a=>a.d))],'warnShown',all.filter(a=>a.got).length);
const mm=all.filter(a=>a.got!=a.exp);const by={};for(const a of mm)(by[a.n+(a.got?' FALSE':' MISSING')]=by[a.n+(a.got?' FALSE':' MISSING')]||[]).push([a.v,a.tot,a.y,a.best]);
console.log('mismatch',mm.length);for(const[k,x]of Object.entries(by))console.log(k,x.length,JSON.stringify(x.slice(0,3)));
console.log('cancelNoEffect',JSON.stringify(all.flatMap(a=>a.cancel.filter(c=>c[1]<.15).map(c=>[a.v,a.n,c]))),'cancelCount',all.reduce((t,a)=>t+a.cancel.length,0));
for(const n of['c4','c360','c360off','turn','opp','dryblow','calmbig','utah','utahdry','evil','evil2','dribble','sunnysmall']){const a=all.find(a=>a.n==n&&a.v=='copper');console.log('##',n,'y'+a.y,'s'+a.s,'turn',a.turn,'mess',a.mess,'care',a.got,'pw',a.pw,'|',a.say,'| SUM',a.sum.slice(0,120))}
console.log(all.find(a=>a.n=='evil2'&&a.v=='copper').html.slice(-300));await b.close()})();
