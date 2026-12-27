// the card's behavior: taps on the map, playing (with a stand-in for YouTube), other video, close, change of mountain, small version, blocked player
const {chromium}=require('playwright');const which=process.argv[2];let bad=0;const is=(n,x,extra='')=>{if(!x)bad++;console.log(x?'ok  ':'FAIL',which,n,extra)};
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ph=which=='phone',c=await b.newContext({viewport:ph?{width:390,height:844}:{width:900,height:620},reducedMotion:'reduce',colorScheme:which=='embed'?'light':'dark',...(ph?{hasTouch:true,isMobile:true}:{})}),p=await c.newPage();let yt=0;
p.on('pageerror',e=>is('no page error',false,e.message));p.on('request',r=>{if(/ytimg|youtube/.test(r.url()))yt++});await p.route(/ytimg/,r=>r.fulfill({status:200,contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="9"/>'}));
await p.route(/youtube-nocookie/,r=>r.fulfill({contentType:'text/html',body:`<script>let ok=0;addEventListener('message',e=>{const d=JSON.parse(e.data);parent.postMessage(JSON.stringify(d.event=='listening'?{event:'initialDelivery'}:{event:'x'}),e.origin);document.title+='';(window.L=window.L||[]).push(d.func?d.func+':'+d.args:d.event)})</script>`}));
if(which=='blocked')await p.route(/maps\/\?/,async r=>{const q=await r.fetch();r.fulfill({response:q,headers:{...q.headers(),'content-security-policy':"frame-src 'none'; img-src 'self' data: blob:"}})});
const go=async m=>{await p.goto('http://localhost:8130/maps/?m='+m);await p.waitForSelector('#map canvas[data-drawn]',{timeout:60000,state:'attached'});await p.waitForTimeout(1200)};
const pick=async n=>{const v=await p.$eval('#sps',(s,n)=>[...s.options].find(o=>o.text.startsWith(n)).value,n);await p.selectOption('#sps',v);await p.waitForTimeout(1800)};
const label=n=>p.evaluate(n=>{const t=[...document.querySelectorAll('#lab text')].find(t=>t.textContent.endsWith(n));if(!t)return null;const r=t.getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]},n);
const tap=async q=>{ph?await p.touchscreen.tap(...q):await p.mouse.click(...q);await p.waitForTimeout(1500)};const S=()=>p.evaluate(()=>({n:document.getElementById('spn')?.textContent,hid:document.getElementById('spot').hidden,read:document.getElementById('read').textContent,tip:document.getElementById('tip').hidden,sel:document.getElementById('sps').value,par:document.getElementById('spot').previousElementSibling?.id||document.getElementById('spot').previousElementSibling?.className}));
const calls=()=>p.frames().find(f=>/youtube-nocookie/.test(f.url()))?.evaluate(()=>window.L);
if(which=='embed'){await go('copper&embed=1&map=1');is('no list, no card',await p.evaluate(()=>getComputedStyle(document.getElementById('spb')).display=='none'&&document.getElementById('spot').hidden));is('nothing from YouTube',yt==0);await b.close();return}
await go(which=='blocked'?'copper':'abasin');const late=which=='desk2';if(late)await pick('Granddad');else{is('nothing from YouTube at first',yt==0);
if(which=='blocked'){await pick('Bush jump');await p.click('.vp');await p.waitForTimeout(700);is('blocked player leaves a link',await p.$eval('#spot .vb a',a=>a.href.includes('qv0Pi2u4OUI&t=10s')).catch(()=>false));await b.close();return}
await pick("Two boulders");let q=await label('Rock band by the tree pair');is('neighbor shows',!!q);if(q){await tap(q);const s=await S();is('tap on a name opens its card',s.n=='Rock band by the tree pair'&&!s.hid,JSON.stringify(s));is('tip short or closed',s.tip||s.read=='Rock band by the tree pair')}
is('place',(await S()).par==(ph?'read':'stick'));
await p.click('.vp');await p.waitForTimeout(900);const u=p.frames().find(f=>/nocookie/.test(f.url()))?.url();is('player address',/ndFzINYDSnw\?autoplay=1.*start=16&/.test(u||''),u);is('exact start asked',(await calls()).includes('seekTo:16.7,true'),JSON.stringify(await calls()));
await p.click('.ag');await p.click('.hs');await p.waitForTimeout(200);const k=await calls();is('again and half speed',k.filter(x=>x=='seekTo:16.7,true').length==2&&k.includes('playVideo:')&&k.includes('setPlaybackRate:0.5'),JSON.stringify(k));
if(!ph){q=await label('Rock band by the tree pair');if(q){await tap(q);is('a second tap keeps it playing',!!(await calls()))}}
await p.screenshot({path:which+'.png'});
await pick("Granddad");is('reel is a link',await p.$$eval('#spot a',a=>a.some(x=>/instagram/.test(x.href)&&/Watch on Instagram/.test(x.textContent))));
}let s;if(!late&&which!='phone'){console.log(which,bad?'BAD':'all good');return b.close()}
await p.click('.sx');s=await S();is('close',s.hid&&s.sel=='');
if(!ph){const r=await p.evaluate(()=>{const b=document.getElementById('map').getBoundingClientRect();return[b.x+b.width*.3,b.y+b.height*.55]});await p.mouse.move(...r);await p.waitForTimeout(300);await tap(r);s=await S();is('other taps still answer',s.read.length>5&&s.hid,s.read.slice(0,60))}
await pick('Falcon');await p.click('#vw button:nth-child(2)');await p.waitForTimeout(700);is('card stays in the snow view',!(await S()).hid);if(!ph)await p.screenshot({path:'snow.png'});
await p.selectOption('#mt','copper');await p.waitForTimeout(2500);s=await S();is('new mountain closes it',s.hid&&await p.$$eval('#sps option',o=>o.length)==5);
console.log(which,bad?'BAD '+bad:'all good');await b.close()})().catch(e=>console.log('FAIL',which,e.message.slice(0,300)))
