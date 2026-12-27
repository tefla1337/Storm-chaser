const fs=require('fs'),pw=require('playwright');const J=JSON.parse(fs.readFileSync('job.json'));
(async()=>{for(const j of J){const T0=Date.now();try{
 const b=await pw[j.b].launch(j.b=='chromium'?{args:['--use-angle=metal','--ignore-gpu-blocklist','--enable-gpu'],headless:j.headless!==false}:{});
 const c=await b.newContext(j.phone?{viewport:{width:j.w||394,height:j.h||760},deviceScaleFactor:2}:{viewport:{width:j.w||1400,height:j.h||900},deviceScaleFactor:j.dpr||1});const p=await c.newPage();
 p.on('pageerror',e=>console.log('  pageerror',e.message.slice(0,300)));p.on('console',m=>{if(m.type()=='error'||/shader|webgl|cliffs|finer|square/i.test(m.text()))console.log('  console',m.text().slice(0,400))});
 if(j.phone)await p.addInitScript(()=>{const o=window.matchMedia.bind(window);window.matchMedia=q=>/pointer:coarse/.test(q)?{matches:true,media:q,addEventListener(){},removeEventListener(){},addListener(){}}:o(q)});
 await p.addInitScript(fs.readFileSync('lib.js','utf8'));
 await p.goto(`http://localhost:8123/maps/${j.page||'index.html'}?m=${j.m||'jackson'}`);
 await p.waitForFunction(()=>window.DBG&&document.querySelector('#map canvas')?.dataset.drawn,null,{timeout:90000});
 console.log('\n## '+(j.name||'')+' '+j.b+' '+(j.phone?'phone':'desktop')+' '+(await p.evaluate(()=>BM.info())));
 const R=await p.evaluate(j=>BM.job(j),j);for(const r of R)console.log(typeof r=='string'?r:JSON.stringify(r));
 if(j.shot){fs.mkdirSync('shots',{recursive:true});await p.locator('#map').screenshot({path:'shots/'+j.shot+'.png'})}
 await b.close()}catch(e){console.log('FAIL',j.name,String(e).slice(0,500))}console.log('   took',((Date.now()-T0)/1000).toFixed(0)+'s')}})();
