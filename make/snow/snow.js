// ---- Forecast snow: a model's snowfall over the mountain, in bands (make/RULE-16.md). Everything here loads only once the view is opened, and nothing is worked
// out while the map moves. SV: the view's own state, on or off, model, morning. BD: ../data/bands.json (pipeline/app_bands.py), made with the app every hour.
const F_=F,SV={on:0,m:'avg',end:'',a:0,was:null},MOD=[['avg','Our average'],['nbm','NBM'],['hrrr','HRRR'],['rrfs','RRFS'],['ecmwf','ECMWF']],THREE_=['nbm','hrrr','rrfs'];let BD=null,bdAt=-1e15,bdWait=null;
const RAMP=[[0,'#fff6c8'],[1,'#d5ea94'],[2,'#86d29a'],[3,'#40c4c6'],[4,'#3d9fec'],[5,'#2f64d8'],[6,'#4b37b4'],[8,'#7f249e'],[11,'#b8187e'],[15,'#dc2f4f'],[22,'#ff8a3c']].map(([v,c])=>[v,[1,3,5].map(i=>parseInt(c.slice(i,i+2),16))]),
 inchCol=v=>{v=Math.min(21.99,v);const i=RAMP.findIndex(r=>r[0]>v)-1,[a,p]=RAMP[i],[b,q]=RAMP[i+1];return p.map((x,k)=>Math.round(x+(q[k]-x)*(v-a)/(b-a)))},rgb=c=>`rgb(${c})`,inkOn=c=>c[0]*.3+c[1]*.59+c[2]*.11>140?'#13211d':'#fff';
// Mornings still ahead that this model holds whole, as places in BD.ends; until one is picked, the first with an inch or more somewhere on the map
const runOf=(m,k)=>{const B=BD.maps[st.m];return m=='avg'?B.avg.r[k]:B.r[m][k]},ahead=m=>BD&&BD.maps[st.m]?BD.ends.map((e,k)=>k).filter(k=>Date.parse(BD.ends[k])>Date.now()&&runOf(m,k)):[],svK=()=>{const a=ahead(SV.m),p=SV.m=='avg'?THREE_:[SV.m];return a.find(k=>BD.ends[k]==SV.end)??a.find(k=>p.some(m=>BD.maps[st.m].p[m].some(q=>q[3][k]>=1)))??a[0]??-1};
// [[x, y, ground ft, inches]] and the inches at the stake for one model
function given(m,k,avg){const B=BD.maps[st.m],o=avg&&B.avg.k[k];return[B.p[m].map((p,i)=>[p[0],p[1],p[2],o?o[m][i]:p[3][k]]),o?B.avg.s[k][m]:B.s[m]?.[k]??null]}
async function getBD(){const t=Date.now();bdAt=t;try{const r=await fetch('../data/bands.json',{cache:'no-cache'});if(!r.ok)throw 0;const q=await r.json();if(q.maps&&q.ends)BD=q}catch(e){bdAt=t-354e4}}  // a failed read is tried again after a minute
// The ground at 20 m, smoothed over about 100 m, and where the wind tends to leave snow for each of eight directions (-1 to 1, blurred)
function ground20(){if(M.g20)return M.g20;const w=M.so.width,h=M.so.height/8,o=new Float32Array(w*h),t=new Float32Array(w*h);for(let j=0;j<h;j++)for(let i=0;i<w;i++)o[j*w+i]=hBase((2*i+.5)*10,(2*j+.5)*10)*FT;
 for(let p=0;p<2;p++){for(let j=0;j<h;j++)for(let i=0;i<w;i++){let s=0;for(let k=-2;k<=2;k++)s+=o[j*w+Math.min(w-1,Math.max(0,i+k))];t[j*w+i]=s/5}for(let j=0;j<h;j++)for(let i=0;i<w;i++){let s=0;for(let k=-2;k<=2;k++)s+=t[Math.min(h-1,Math.max(0,j+k))*w+i];o[j*w+i]=s/5}}
 const c=document.createElement('canvas');c.width=w;c.height=h*8;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(M.so,0,0);const p=x.getImageData(0,0,w,h*8).data,q=new Int8Array(w*h*8);for(let i=0;i<q.length;i++)q[i]=p[i*4]-128;return M.g20={w,h,z:o,q}}
// Mean of at() over lines, by length
const over=(P,at)=>{let t=0,n=0;for(const l of P)for(let i=1;i<l.length;i++){const[a,b]=l[i-1],[c,d]=l[i],k=Math.hypot(c-a,d-b);t+=k*at((a+c)/2,(b+d)/2);n+=k}return n?t/n:null};
// Snow at a height against the rest of the mountain: straight lines between measured heights and flat above the last (curve); elsewhere a steady rate
const rise=B=>{const c=B.curve;if(!c)return ft=>Math.min(1.6,Math.max(.4,1+B.g*(ft-B.ref)/1000));return ft=>{let i=1;while(i<c.length-1&&ft>c[i][0])i++;const[a,p]=c[i-1],[b,q]=c[i];return Math.max(.2,p+(q-p)*(Math.min(ft,c[c.length-1][0])-a)/(b-a))}};
// Inches everywhere = the model's points without their height x height x wind
function surface(){const k=svK();if(!M||M.m!=st.m||!M.so||k<0)return null;const id=[st.m,SV.m,BD.ends[k],BD.made].join();if(M.sf?.id==id)return M.sf;
 const G=ground20(),{w,h,z,q}=G,B=BD.maps[st.m],n=w*h,V=new Float32Array(n),wind=B.wind[k],E=rise(B),avg=SV.m=='avg',ms=avg?THREE_:[SV.m];
 const near=(P,X,Y)=>{let a=0,b=0;for(const p of P){const g=Math.exp(-((p[0]-X)**2+(p[1]-Y)**2)/4.5e6);a+=g*p[2];b+=g}return a/b},L=ms.map(m=>{const[g,s]=given(m,k,avg),P=g.map(p=>[p[0],p[1],p[3]/E(p[2])]),t=B.stake,v=t?near(P,t[0],t[1])*E(t[2]):0;return{P,f:(t&&s!=null&&v>.05?Math.min(1.4,Math.max(.6,s/v)):1)/ms.length}});
 // that part changes slowly, so it is worked out every 200 m and read between
 const C=10,W=Math.ceil(w/C)+2,H=Math.ceil(h/C)+2,r=new Float32Array(W*H);for(let j=0;j<H;j++)for(let i=0;i<W;i++)for(const{P,f}of L)r[j*W+i]+=f*near(P,(2*C*i+.5)*10,(2*C*j+.5)*10);
 let lo=1e9,hi=0;for(let j=0;j<h;j++){const y=j/C|0,b=j/C-y;for(let i=0;i<w;i++){const x=i/C|0,a=i/C-x,c=y*W+x,o=j*w+i;let u=0;if(wind)for(let d=0;d<8;d++)if(wind.q[d])u+=wind.q[d]*q[d*n+o]/127;
  const v=V[o]=((r[c]*(1-a)+r[c+1]*a)*(1-b)+(r[c+W]*(1-a)+r[c+W+1]*a)*b)*E(z[o])*Math.min(1.15,Math.max(.85,1+u/2));if(v<lo)lo=v;if(v>hi)hi=v}}
 const s=[.5,1,2,3,5].find(s=>Math.floor(hi/s)-Math.floor(lo/s)<7)||10,a=Math.floor(lo/s),e=Math.floor(hi/s),bands=[];for(let b=a;b<=e;b++)bands.push({b,c:inchCol((b+.5)*s),t:b?`${b*s}–${(b+1)*s}"`:`under ${s}"`});
 const at=(x,y)=>{const u=Math.min(w-1.001,Math.max(0,(x/10-.5)/2)),v=Math.min(h-1.001,Math.max(0,(y/10-.5)/2)),i=u|0,j=v|0,f=u-i,g=v-j,o=j*w+i;return(V[o]*(1-f)+V[o+1]*f)*(1-g)+(V[o+w]*(1-f)+V[o+w+1]*f)*g};
 const F=M.sf={id,k,s,a,bands,at,dry:hi<.1,of:v=>bands[Math.min(bands.length-1,Math.max(0,Math.floor(v/s)-a))]};
 F.areas=M.R.areas.map((a,i)=>{const p=M.R.runs.flatMap((r,j)=>a.r.includes(r[0])?M.pts[j]:[]);return{a,i,v:over(p,at)??at(a.x,a.y)}}).sort((p,q)=>q.v-p.v);return F}
// The colored picture: 5 m a dot, 10 m on a phone
function bandCv(){const F=surface();if(!F)return null;const R=M.R,W=Math.round(R.w/(PHONE?10:5)),H=Math.round(R.h/(PHONE?10:5)),c=document.createElement('canvas');c.width=W;c.height=H;if(F.dry)return c;const x=c.getContext('2d'),o=x.createImageData(W,H),d=new Uint32Array(o.data.buffer),I=new Int16Array(W*H),n=F.bands.length-1,px=(c,a)=>(a<<24|c[2]<<16|c[1]<<8|c[0])>>>0,col=F.bands.map(b=>px(b.c,200)),edge=px([20,40,60],150);
 for(let j=0;j<H;j++)for(let i=0;i<W;i++)I[j*W+i]=Math.min(n,Math.max(0,Math.floor(F.at((i+.5)*R.w/W,(j+.5)*R.h/H)/F.s)-F.a));
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){const k=j*W+i,b=I[k];d[k]=i+1<W&&I[k+1]!=b||j+1<H&&I[k+W]!=b||!PHONE&&(i&&I[k-1]!=b||j&&I[k-W]!=b)?edge:col[b]}
 x.putImageData(o,0,0);return c}
// The picked resort's own areas
const ours=F=>{const m=mine(M.R);return F.areas.filter(q=>m.includes(q.a))};
const bandKey=()=>{const F=surface();return!F||F.dry?'':F.bands.map(b=>`<span style="background:${rgb(b.c)};color:${inkOn(b.c)}">${b.t}</span>`).join('')};
// "12z 12/24"
const zrun=r=>`${r.slice(11,13)}z ${+r.slice(5,7)}/${+r.slice(8,10)}`,endAt=(e,o)=>new Date(e).toLocaleString('en-US',{timeZone:'America/Denver',...o}),endHour=e=>endAt(e,{hour:'numeric'}),endDay=(e,w)=>endAt(e,{weekday:w,month:'short',day:'numeric'});
// Load what the view needs, once, and draw again when it is here
function svLoad(){if(bdWait)return;const m=st.m,need=Date.now()-bdAt>36e5,pic=M&&M.m==m&&M.so===undefined;if(!need&&!pic)return;
 bdWait=Promise.all([need?getBD():0,pic?img(m+'-soft.png').then(i=>{if(M&&M.m==m)M.so=i},()=>{if(M&&M.m==m)M.so=0}):0]).then(()=>{bdWait=null;if(SV.on){snowUI();SV.a?pick(SV.a):paint()}})}
// Open the view, or go back to the ski plan as it was left: its hour, its picked runs and their line
function swap(i){if(SV.on==i)return;SV.on=i;tip();if(i){SV.was={m:st.m+st.r,h:HX,sel,sl,t:$('read').textContent,n:document.querySelector('#list li.on')?.dataset.n};sel=null;sl=-1;SV.a=0;$('read').textContent='';return draw()}
 const w=SV.was,ok=w&&w.m==st.m+st.r;sel=ok?w.sel:null;sl=ok?w.sl:-1;draw();$('read').textContent=ok?w.t:'';if(ok&&w.n)mark(w.n);if(ok&&w.h>=0&&X)setHour(w.h)}
function snowUI(){document.documentElement.classList.toggle('sn',!!SV.on);[...$('vw').children].forEach((b,i)=>{b.setAttribute('aria-pressed',i==SV.on);b.onclick=()=>swap(i)});if(!SV.on)return;
 const R=D[st.m],nm=st.r||R.name,bar=(id,a,on,f)=>{$(id).innerHTML=a.map(([v,t])=>`<button data-v="${v}" aria-pressed="${v==on}">${t}</button>`).join('');[...$(id).children].forEach(b=>b.onclick=()=>{f(b.dataset.v);snowUI();if(SV.a)pick(SV.a);else{sel=null;$('read').textContent='';tip();paint()}$(id).querySelector(`[data-v="${b.dataset.v}"]`)?.focus()})};
 const has=MOD.filter(([m])=>ahead(m).length),say=(h,p)=>{$('shd').textContent=h;$('ssum').textContent=p;$('scare').textContent=$('sb').innerHTML=$('key').innerHTML=''};
 $('snc').hidden=!has.length;if(!has.length){svLoad();return say(`${nm}: ${bdWait?'getting the forecast':'no fresh snow forecast right now'}`,bdWait?'':BD?`The last one was made ${endDay(BD.made,'short')}, ${endHour(BD.made)}.`:'It will be back with the next update.')}
 if(!has.some(([m])=>m==SV.m))SV.m=has[0][0];const k=svK(),e=BD.ends[k];bar('smod',has,SV.m,v=>SV.m=v);bar('sday',ahead(SV.m).map(i=>[BD.ends[i],endDay(BD.ends[i],'short').replace(',','')]),e,v=>SV.end=v);$('sdl').textContent=`Snow in the 24 hours ending ${endHour(e)} on`;
 svLoad();if(!M||M.m!=st.m||M.so===undefined)return say(`${nm}: working out the snow`,'');if(!M.so)return say(`${nm}: the snow map did not load`,'Reload the page to try again.');
 const F=surface(),A=F.dry?[]:ours(F),W=BD.maps[st.m].wind[k],old=(Date.now()-Date.parse(BD.made))/36e5;key();
 $('shd').textContent=!A.length?`${nm}: no snow`:`${nm}: ${((a,b)=>b?`${a*F.s} to ${(b+1)*F.s}"`:`under ${F.s}"`)(F.of(A[A.length-1].v).b,F.of(A[0].v).b)}`;
 $('ssum').textContent=`From ${endHour(new Date(Date.parse(e)-864e5))} ${endDay(new Date(Date.parse(e)-864e5),'short')} to ${endHour(e)} ${endDay(e,'short')}, ${SV.m=='avg'?'the average of NBM, HRRR and RRFS':MOD.find(q=>q[0]==SV.m)[1]}, ${zrun(runOf(SV.m,k))} run.${!A.length?'':!W?' No wind counted: nothing here to say when that day’s snow falls.':W.mph<12?' Too little wind on top to matter.':` Wind on top while it snows: about ${W.mph} mph from the ${F_[Math.round(W.dir/45)%8]}.`}${old>12?` Made ${Math.round(old)} hours ago; newer runs haven’t come in.`:''}`;
 $('scare').textContent='Experimental. More snow higher up is the part to trust. Which side of a ridge gets more is a guess, unproven for single storms. '+(st.m=='jackson'?'The spread by height comes from four snow stakes on this mountain; one storm can differ a lot.':'None of it has been checked against snow measured here.');
 $('sb').innerHTML=F.dry?'':F.bands.slice().reverse().map(b=>[b,A.filter(q=>F.of(q.v)==b)]).filter(g=>g[1].length).map(([b,g])=>`<div class="bd"><b style="background:${rgb(b.c)};color:${inkOn(b.c)}">${b.t}</b><span>${g.map(q=>`<button class="rn" data-a="${q.i+1}">${esc(short(q.a.n))}</button>`).join(' · ')}</span></div>`).join('');
 $('sb').querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>pick(+b.dataset.a,1))}
const snowAt=(x,z)=>{const F=SV.on&&surface();return F?F.dry?'no snow, ':F.of(F.at(x,z)).t+', ':''},snowOf=i=>{const F=SV.on&&surface(),q=F&&F.areas.find(q=>q.i==i);return q&&!F.dry?`${F.of(q.v).t} averaged over its runs, `:''};
