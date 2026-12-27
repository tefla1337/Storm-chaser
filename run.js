const fs=require('fs'),pw=require('playwright');const J=JSON.parse(fs.readFileSync('job.json')).filter(j=>!process.argv[2]||j.b==process.argv[2]);
(async()=>{for(const j of J){const T0=Date.now();try{
 const b=await pw[j.b].launch(j.b=='chromium'?{args:['--use-angle=metal','--ignore-gpu-blocklist','--enable-gpu'],headless:j.headless!==false}:{});
 const c=await b.newContext(j.phone?{viewport:{width:j.w||394,height:j.h||760},deviceScaleFactor:2}:{viewport:{width:j.w||1400,height:j.h||900},deviceScaleFactor:j.dpr||1});const p=await c.newPage();
 p.on('pageerror',e=>console.log('  pageerror',e.message.slice(0,300)));let LOG=[];p.on('console',m=>{if(m.text().startsWith('BM '))console.log(m.text());if(m.type()=='error'||/shader|webgl|cliffs|finer|square/i.test(m.text()))console.log('  console',m.text().slice(0,400))});
 if(j.phone)await p.addInitScript(()=>{const o=window.matchMedia.bind(window);window.matchMedia=q=>/pointer:coarse/.test(q)?{matches:true,media:q,addEventListener(){},removeEventListener(){},addListener(){}}:o(q)});
 await p.addInitScript(fs.readFileSync('memhook.js','utf8'));await p.addInitScript(fs.readFileSync('lib.js','utf8'));
 await p.goto(`http://localhost:8123/maps/${j.page||'index.html'}?m=${j.m||'jackson'}`);
 await p.waitForFunction(()=>window.DBG&&document.querySelector('#map canvas')?.dataset.drawn,null,{timeout:90000});
 console.log('\n## '+(j.name||'')+' '+j.b+' '+(j.phone?'phone':'desktop')+' '+(await p.evaluate(()=>BM.info())));
 const R=await Promise.race([p.evaluate(j=>BM.job(j),j),new Promise((y,n)=>setTimeout(()=>n('too slow: '+LOG.slice(-3)),(j.limit||150)*1000))]);
 if(j.shots){fs.mkdirSync('shots',{recursive:true});for(const [n,v] of Object.entries(j.shots)){console.log('BM '+n+' '+await p.evaluate(async v=>{BM.fly(v);const r=await BM.load(30000);DBG('ask()');return r+' '+JSON.stringify(window.GMEM?GMEM():0)+' MB fetched '+(performance.getEntriesByType('resource').reduce((a,e)=>a+e.encodedBodySize,0)/1e6).toFixed(1)},v));await p.waitForTimeout(6000);await p.locator('#map').screenshot({path:'shots/'+j.name+'-'+n+'.png'})}}
 if(j.shot){fs.mkdirSync('shots',{recursive:true});await p.locator('#map').screenshot({path:'shots/'+j.shot+'.png'})}
 await b.close()}catch(e){console.log('FAIL',j.name,String(e).slice(0,500))}console.log('   took',((Date.now()-T0)/1000).toFixed(0)+'s')}process.exit(0)})();
