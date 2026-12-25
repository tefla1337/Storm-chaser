// pan.js <page> <map> <draw 0|1> : real touch gestures at phone size, 4x slower CPU; per-frame main-thread time, squares loaded, camera jumps
const {chromium}=require('/opt/node22/lib/node_modules/playwright');(async()=>{const [,,page,map,draw]=process.argv;
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']});
const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:draw=='1'?2:1,hasTouch:true,isMobile:true});const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8198/'+page+'?m='+map);await p.waitForSelector('#map canvas[data-drawn]',{timeout:60000});await p.waitForFunction(()=>TREES.n>0,null,{timeout:40000});
await p.evaluate(d=>DBG(`(()=>{const g=R3.getContext();if(${d}==0)for(const k of['drawElements','drawElementsInstanced','drawArrays','drawArraysInstanced'])g[k]=()=>{};
 window.LOG=[];let cur={};const wrap=(n,f)=>function(...a){const t=performance.now(),r=f.apply(this,a);cur[n]=(cur[n]||0)+performance.now()-t;return r};
 show=wrap('show',show);comp=wrap('comp',comp);R3.render=wrap('render',R3.render);TREES.seat=wrap('seat',TREES.seat);pivot=wrap('pivot',pivot);
 g.texImage2D=wrap('tex',g.texImage2D);if(g.texSubImage2D)g.texSubImage2D=wrap('tex',g.texSubImage2D);g.bufferSubData=wrap('buf',g.bufferSubData);g.bufferData=wrap('buf',g.bufferData);
 let l=performance.now();const tk=()=>{const n=performance.now();cur.gap=n-l;l=n;cur.n=FINE.n;cur.ry=R3.getPixelRatio();cur.r=cam.position.distanceTo(ctl.target);cur.p=cam.position.toArray();LOG.push(cur);cur={};requestAnimationFrame(tk)};requestAnimationFrame(tk)})()`),draw);
const s=await c.newCDPSession(p);await s.send('Emulation.setCPUThrottlingRate',{rate:draw=='1'?1:4});
await p.evaluate(()=>document.querySelector('#map').scrollIntoView({block:'center'}));await p.waitForTimeout(500);const B=await p.evaluate(()=>{const r=document.querySelector('#map').getBoundingClientRect();return[r.left,r.top,r.width,r.height]});const cx=B[0]+B[2]/2,cy=B[1]+B[3]/2;
const T=(type,pts)=>s.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map((q,i)=>({x:q[0],y:q[1],id:i}))});
const at=()=>p.evaluate(()=>LOG.length),rep=async(n,i)=>console.log(page,map,n,await p.evaluate(([i])=>{const L=LOG.slice(i+1),q=(k,u)=>{const a=L.map(f=>f[k]||0).sort((x,y)=>x-y);return a.length?+a[Math.min(a.length-1,a.length*u|0)].toFixed(1):0};const o={frames:L.length};for(const k of['gap','show','render','seat','tex','buf','pivot','comp'])o[k]=[q(k,.5),q(k,.95),q(k,1)];o.over50=L.filter(f=>f.gap>50).length;o.sq=L.at(-1).n;o.r=[L[0].r|0,L.at(-1).r|0];
 let ch=0;for(let j=1;j<L.length;j++)if(L[j].n!=L[j-1].n)ch++;o.changes=ch;o.ratio=[q("ry",0),q("ry",1)];return JSON.stringify(o)},[i]));
const zoom=async(a,z,n)=>{const i=await at();await T('touchStart',[[cx-a,cy],[cx+a,cy]]);for(let k=1;k<=n;k++){const d=a+(z-a)*k/n;await T('touchMove',[[cx-d,cy],[cx+d,cy]]);await p.waitForTimeout(12)}await T('touchEnd',[]);return i};
const pan=async(dx,dy,n)=>{const i=await at();await T('touchStart',[[cx-dx/2,cy-dy/2]]);for(let k=1;k<=n;k++){await T('touchMove',[[cx-dx/2+dx*k/n,cy-dy/2+dy*k/n]]);await p.waitForTimeout(12)}await T('touchEnd',[]);return i};
let i=await at();const N=draw=='1'?20:40;for(let k=0;k<4;k++)await zoom(30,110,N);await rep('zoom in',i);await p.waitForTimeout(4000);await rep('after zoom, still',i);
i=await at();for(let k=0;k<5;k++)await pan(-180,60,N);await rep('pan across',i);i=await at();for(let k=0;k<4;k++)await pan(20,200,N);await rep('pan up',i);await p.waitForTimeout(3000);
i=await at();for(let k=0;k<2;k++)await zoom(30,110,N);await rep('zoom closer',i);i=await at();for(let k=0;k<5;k++)await pan(150,-80,N);await rep('pan close',i);i=await at();for(let k=0;k<3;k++)await zoom(110,30,N);await rep('zoom out',i);
await b.close()})().catch(e=>console.log('FAIL',e.message.slice(0,300)))
