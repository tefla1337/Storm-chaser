const {chromium}=require('/opt/node22/lib/node_modules/playwright');const http=require('http'),fs=require('fs'),path=require('path');const R='/home/user/w/copy',ph=process.argv[2]=='1',port=8130+(ph?1:0);
const T={html:'text/html',js:'text/javascript',wasm:'application/wasm',jpg:'image/jpeg',woff2:'font/woff2'};
http.createServer((q,r)=>{const f=path.join(R,q.url.split('?')[0].replace(/\/$/,'/index.html'));fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[f.split('.').pop()]||'application/octet-stream'});r.end(b)})}).listen(port,async()=>{
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']});const c=await b.newContext(ph?{viewport:{width:390,height:844},isMobile:true,hasTouch:true}:{viewport:{width:1100,height:800}});const p=await c.newPage();
p.on('pageerror',e=>console.log('PE',e.message));p.on('response',r=>r.status()>=400&&console.log(r.status(),r.url()));p.on('console',m=>m.type()=='error'&&console.log('con',m.text().slice(0,150)));
await p.goto('http://localhost:'+port+'/');await p.waitForFunction(()=>window.BLD&&BLD.mesh,null,{timeout:40000});
for(const n of process.argv.slice(3)){await p.evaluate(n=>document.querySelector(`#tb [data-g*="${n}"]`).click(),n);await p.waitForFunction(()=>!document.getElementById('spot').hidden&&document.getElementById('spot').innerText,null,{timeout:40000}).catch(()=>console.log('no card'));await p.waitForTimeout(7000);
console.log(n,'|',await p.evaluate(()=>document.getElementById('spot').innerText.replace(/\s+/g,' ')+' | '+document.getElementById('mt').value+' | scroll '+document.documentElement.scrollWidth+'/'+innerWidth));
await p.evaluate(()=>{STILL.on=0});await p.screenshot({path:`chk/copy-${ph?'p':'c'}-${n.replace(/\W/g,'')}.png`,timeout:60000}).catch(()=>console.log('noshot'))}
await b.close();process.exit()});
