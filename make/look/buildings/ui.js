// ui.js <url base> <map> <phone 0/1> <engine> : words, taps, 404s
const pw=require('/opt/node22/lib/node_modules/playwright');const [,,base,m,ph,eng]=process.argv;
(async()=>{const b=eng=='webkit'?await pw.webkit.launch():await pw.chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']});
const c=await b.newContext(ph=='1'?{viewport:{width:390,height:844},isMobile:true,hasTouch:true}:{viewport:{width:900,height:700}});const p=await c.newPage();
p.on('pageerror',e=>console.log('PE',e.message));p.on('response',r=>r.status()>=400&&console.log(r.status(),r.url()));
await p.goto(base+'/?m='+m,{waitUntil:'domcontentloaded'});await p.waitForFunction(m=>window.DBG&&DBG('M&&M.m==st.m&&st.m')==m&&(!window.BLD||BLD.mesh),m,{timeout:80000});await p.waitForTimeout(6000);
const words=await p.evaluate(()=>{const g=i=>document.getElementById(i)?.innerText||'';return document.body.innerText.replace(/\s+/g,' ')});require('fs').writeFileSync(`chk/${m}-${base.slice(-4)}-${ph}.txt`,words);
const has=await p.evaluate(()=>!!window.BLD);
if(has){const o=await p.evaluate(()=>[document.getElementById('spb').hidden,...[...document.querySelectorAll('#sps optgroup:last-child option')].map(o=>o.value+' '+o.textContent)]);console.log(m,JSON.stringify(o));
 const v=o[1]&&o[1].split(' ')[0];await p.evaluate(v=>{const s=document.getElementById('sps');s.value=v;s.dispatchEvent(new Event('change'))},v);await p.waitForTimeout(5000);
 console.log('picked',await p.evaluate(()=>document.getElementById('sps').value),'|',await p.evaluate(()=>{const e=[...document.querySelectorAll('*')].filter(e=>/spot|spc|card/i.test(e.id)&&e.offsetHeight);return e.map(e=>e.id+': '+e.innerText.slice(0,300)).join(' || ')}));
 await p.screenshot({path:`chk/${m}-ui-${ph}${eng||''}.png`,timeout:90000}).catch(e=>console.log('noshot'))}
await b.close()})().catch(e=>{console.error(String(e).slice(0,400));process.exit(1)});
