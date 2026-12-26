// lost.js port name lose(0/1): same view, plain page, before / after a graphics reset
const{chromium}=require('/opt/node-tools/node_modules/playwright');(async()=>{const[,,port,name,lose]=process.argv;const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:900,height:900}});p.on('pageerror',e=>console.log(name,'ERR',e.message));
await p.goto(`http://localhost:${port}/?m=jackson`);await p.waitForSelector('[data-drawn]',{timeout:60000});await p.evaluate(()=>{FINE.hold=1;DBG(`ctl.target.set(815,hBase(815,1800),1800);cam.position.set(985,hBase(985,1700)+18,1700);ctl.update();ask()`)});
const st=()=>p.evaluate(()=>{DBG('ask()');return[FINE.n,FINE.fine,(FINE.cl||[]).length,DBG('R3.info.memory.geometries'),DBG('R3.info.memory.textures')]});
const settle=async ms=>{const t=Date.now();let q,o='',same=0;while(Date.now()-t<ms&&same<6){await p.waitForTimeout(1000);q=await st();same=JSON.stringify(q)==o&&q[0]>5?same+1:0;o=JSON.stringify(q)}return q};
const shot=async k=>{await p.evaluate(async()=>{for(let i=0;i<3;i++){DBG('ask()');await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}});await p.locator('canvas').first().scrollIntoViewIfNeeded();await p.screenshot({path:`/root/w/shots/lost-${name}-${k}.png`})};
console.log(name,'before',await settle(55000));await shot('a');
if(+lose){await p.evaluate(()=>{window.LX=DBG('R3.getContext()').getExtension('WEBGL_lose_context');LX.loseContext()});await p.waitForTimeout(1200);await p.evaluate(()=>LX.restoreContext());console.log(name,'after',await settle(45000));await shot('b')}
await b.close()})()
