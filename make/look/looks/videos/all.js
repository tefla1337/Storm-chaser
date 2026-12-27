// every spot on a map: picked from the list, does its card open and its name show on the map?
const {chromium}=require('playwright');const [,,m,phone='']=process.argv;
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const c=await b.newContext({viewport:phone?{width:390,height:844}:{width:700,height:500},reducedMotion:'reduce',...(phone?{hasTouch:true,isMobile:true}:{})});const p=await c.newPage();
p.on('pageerror',e=>console.log('ERR',e.message));await p.route(/ytimg/,r=>r.abort());
await p.goto('http://localhost:8130/maps/?m='+m);await p.waitForSelector('#map canvas[data-drawn]',{timeout:90000,state:'attached'});await p.waitForTimeout(1500);
const O=await p.$$eval('#sps option',o=>o.filter(x=>x.value).map(x=>[x.value,x.textContent,x.parentNode.label]));
const k=+(process.env.K||0);for(const[v,n,g]of O.slice(k,k+7)){await p.selectOption('#sps',v);await p.waitForTimeout(2200);const r=await p.evaluate(n=>[[...document.querySelectorAll('#lab text')].some(t=>t.textContent.endsWith(n)),document.querySelector('#spn')?.textContent==n,!!document.querySelector('#spot .vb'),[...document.querySelectorAll('#spot a')].map(a=>a.href).join(' ')],n);console.log(r[0]&&r[1]?'ok ':'MISS',m,n,g,JSON.stringify(r))}
await b.close()})()
