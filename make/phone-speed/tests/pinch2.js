// pinch.js <page>: pinch in from 137 m; draws for real at DPR 2; checks distance, resolution while moving and at rest, and squares arriving after
const {chromium}=require('/opt/node22/lib/node_modules/playwright');(async()=>{const page=process.argv[2];
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']});
const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,hasTouch:true,isMobile:true,reducedMotion:'reduce'});const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>/square|error/i.test(m.text())&&!/404|ReadPix/.test(m.text())&&console.log(m.text().slice(0,200)));
await p.goto('http://localhost:8199/'+page+'?m=steamboat');await p.waitForSelector('#map canvas[data-drawn]',{timeout:60000});await p.waitForFunction(()=>TREES.n>0,null,{timeout:40000});
await p.evaluate(()=>{document.querySelector('#map').scrollIntoView({block:'center'});DBG(`(()=>{const x=M.R.w*.62,z=M.R.h*.45,y=hAt(x,z);ctl.target.set(x,y,z);cam.position.set(x+300,y+280,z+300);ctl.update();ask()})()`)});await p.waitForTimeout(6000);
const S=()=>p.evaluate(()=>DBG('JSON.stringify({r:+cam.position.distanceTo(ctl.target).toFixed(0),up:+(cam.position.y-hAt(cam.position.x,cam.position.z)).toFixed(0),px:R3.domElement.width,sq:FINE.n,prog:R3.info.programs.length})'));
const s=await c.newCDPSession(p);const B=await p.evaluate(()=>{const r=document.querySelector('#map').getBoundingClientRect();return[r.left,r.top,r.width,r.height]});const cx=B[0]+B[2]/2,cy=B[1]+B[3]/2;
const T=(type,pts)=>s.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map((q,i)=>({x:q[0],y:q[1],id:i}))});
console.log(page,'start',await S());for(let j=0;j<4;j++){await T('touchStart',[[cx-40,cy],[cx+40,cy]]);const o=[];for(let k=1;k<=8;k++){await T('touchMove',[[cx-40-k*5,cy],[cx+40+k*5,cy]]);await p.waitForTimeout(30);if(k%4==0)o.push(await S())}
if(j==0)await p.screenshot({path:'/home/user/mock/shots/mid-'+page+'.png'});await T('touchEnd',[]);console.log(page,'pinch',j,o.join(' '))}
await p.waitForTimeout(3000);console.log(page,'rest',await S());await p.screenshot({path:'/home/user/mock/shots/rest-'+page+'.png'});
for(const z of[2,1.5,1.1])console.log(page,'dpr',z,await p.evaluate(z=>DBG(`(()=>{const g=R3.getContext(),px=new Uint8Array(4),k=devicePixelRatio;Object.defineProperty(window,'devicePixelRatio',{value:${z},configurable:true});R3.setPixelRatio(${z});const a=[];for(let i=0;i<4;i++){const s=performance.now();R3.render(scene,cam);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);a.push(performance.now()-s)}return Math.min(...a)|0})()`),z));
await b.close()})().catch(e=>console.log('FAIL',e.message.slice(0,300)))
