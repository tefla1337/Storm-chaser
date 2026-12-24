# RULE-9, fourth look: snow plumes off the ridges and ground drift, in place of the lines. python3 patch12.py <index.html> (after make/look/patch2.py, tip f2c6728)
import sys
p=sys.argv[1];s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
i=s.index("const FLOW=(()=>{");e="return{wake,load,has:m=>F?.m==m}})();";j=s.index(e)+len(e)
s=s[:i]+r'''const FLOW=(()=>{if(!gl)return{wake(){},load(){},has:()=>false};
 // Blowing snow, as soft thin streaks. The first NR are plumes off ridges, the rest is drift along the ground. a = ink and length, b = which way the streak lies
 const small=matchMedia('(pointer:coarse)').matches,NR=small?1500:4200,N=NR+(small?2200:6500),pos=new Float32Array(N*3),ink=new Float32Array(N*2),lie=new Float32Array(N*3),q4=new Float32Array(N*4),hh=new Float32Array(N),G=new THREE.BufferGeometry(),AT=[['position',pos,3],['a',ink,2],['b',lie,3]].map(([k,v,z])=>{const t=new THREE.BufferAttribute(v,z);t.setUsage(THREE.DynamicDrawUsage);G.setAttribute(k,t);return t});
 const mt=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{o:{value:0},x:{value:1},s:{value:1}},
  vertexShader:`attribute vec2 a;attribute vec3 b;uniform float x,s;varying float h,n;varying vec2 k;void main(){h=a.x;vec4 C=projectionMatrix*modelViewMatrix*vec4(position,1.),D=projectionMatrix*modelViewMatrix*vec4(position+b*40.,1.);if(h<=0.||C.w<1.||D.w<1.){gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;return;}vec2 d=(D.xy/D.w-C.xy/C.w)*vec2(s,1.);float l=length(d);k=l>1e-6?d/l:vec2(1.,0.);float c=min(1.,length(b));C.z-=.003*C.w;float z=a.y*x/C.w;gl_Position=C;gl_PointSize=clamp(z,3.,200.);n=max(z>x*70./C.w?.19:.13,min(.5,2.8/max(z,3.)));n=mix(.8,n,c*c);}`,
  fragmentShader:`uniform float o;varying float h,n;varying vec2 k;void main(){vec2 q=vec2(gl_PointCoord.x-.5,.5-gl_PointCoord.y)*2.;float a=dot(q,k),b=dot(q,vec2(-k.y,k.x))/n,e=max(0.,1.-a*a-b*b);gl_FragColor=vec4(mix(vec3(.72,.84,1.),vec3(1.),smoothstep(.08,.45,h)),o*h*e*sqrt(e));}`});
 const ms=new THREE.Points(G,mt);ms.frustumCulled=false;ms.renderOrder=2;ms.visible=false;scene.add(ms);
 let F=null,share=1,on=false,view=true,last=0,slow=0,cnt=0,key='',born=0,fade=0,time=0,lastW=null,wx=0,wz=1,E=[],DP=null,dk='';
 // Under 9 mph on top nothing blows, and the ground keeps its plain look
 const blows=()=>{const W=windNow();return W&&W.v>=9?W:null};
 const dist=()=>cam.position.distanceTo(ctl.target);
 const g=(q,x,z)=>{const u=Math.min(F.w-1.001,Math.max(0,x/M.R.w*F.w-.5)),v=Math.min(F.h-1.001,Math.max(0,z/M.R.h*F.h-.5)),i=u|0,j=v|0,f=u-i,t=v-j,k=j*F.w+i;return(q[k]*(1-f)+q[k+1]*f)*(1-t)+(q[k+F.w]*(1-f)+q[k+F.w+1]*f)*t};
 const load=async m=>{F=null;born=fade=0;key=dk='';DP=null;E=[];$('mvb').hidden=true;ms.visible=false;mt.uniforms.o.value=mat.uniforms.f.value=0;const i=await img(m+'-flow.png').catch(()=>null);if(!i||!M||M.m!=m)return;const w=i.width,h=i.height/8,c=document.createElement('canvas');c.width=w;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);const d=x.getImageData(0,0,w,i.height).data,q=Array.from({length:8},()=>[new Float32Array(w*h),new Float32Array(w*h)]);
  q.forEach((v,k)=>{for(let j=0;j<w*h;j++){const o=(k*w*h+j)*4;v[0][j]=(d[o]-128)/50;v[1][j]=(d[o+1]-128)/50}});
  // lo, hi: the range of this mountain's own wind, sheltered to exposed; the streaks stretch over it. top: the height of its highest ground
  const S=[],Y=[];q.forEach(v=>{for(let j=0;j<w*h;j+=5)S.push(Math.hypot(v[0][j],v[1][j]))});S.sort((a,b)=>a-b);for(let j=0;j<h;j+=2)for(let i=0;i<w;i+=2)Y.push(hAt((i+.5)/w*M.R.w,(j+.5)/h*M.R.h));Y.sort((a,b)=>a-b);F={m,w,h,q,lo:S[S.length*.08|0],hi:S[S.length*.985|0],top:Y[Y.length*.995|0],a:q[0],b:q[0],t:0,n:0};$('mvb').hidden=false;wake()};
 // How open the ground is, 1 to .25 in thick trees, from the measured trees once they have loaded: crowns about a third as wide as the tree is tall, summed over 40 m squares. The quarter is from our own unchecked simulation with trees at Copper (RULE-9.md)
 const open=()=>{if(F.o||!M.tr)return;const{w,h}=F,c=new Float32Array(w*h),t=M.tr,a=M.R.w/w*M.R.h/h;for(let i=0;i<t.length;i+=3){const k=Math.min(h-1,t[i+1]/10/M.R.h*h|0)*w+Math.min(w-1,t[i]/10/M.R.w*w|0),d=t[i+2]*.032;c[k]+=d*d*.8/a}F.o=c.map(v=>1-.75*Math.min(1,v/.5))};
 // Wind at a place as a share of the wind on top. V = the way it blows, east and south; between two of the eight directions, their mix
 const V=[0,0],air=(x,z)=>{for(let c=0;c<2;c++)V[c]=g(F.a[c],x,z)*(1-F.t)+g(F.b[c],x,z)*F.t;return Math.max(.01,Math.hypot(V[0],V[1]))};
 // How far to trust which way the wind goes: 1 near the top, 0 from 240 m below it. Three Jackson stations lower than that had the wind from another side (RULE-11.md), so there the streaks turn into slow, faint, round puffs that turn in place and point nowhere
 const sure=y=>1-Math.min(1,Math.max(0,(F.top-80-y)/160));
 const amp=W=>Math.min(1,Math.max(0,(W.v-4)/30)),hard=v=>Math.pow(Math.min(1,Math.max(0,(v-F.lo)/(F.hi-F.lo))),1.25);// hard: 0 at the gentlest places, 1 at the hardest hit; sets length, pace, brightness and tint together
 // How much loose snow moves, 0 to 1: gusts, taken as 1.4 times the wind, from 8 mph near the ground
 const loose=(v,W)=>{const u=Math.min(1,Math.max(0,(v*1.4*W.v-8)/15));return u*u*(3-2*u)};
 // Where this wind adds snow (above 0) or strips it (below), from the picture that colors the slopes
 const dep=(x,z)=>{const i=Math.min(DP.w-1,Math.max(0,x/M.R.w*DP.w|0)),j=Math.min(DP.h-1,Math.max(0,z/M.R.h*DP.h|0));return DP.v[j*DP.w+i]};
 const turn=W=>{open();const e=(W.a%360+360)%360/45,a=Math.floor(e)%8,t=e-Math.floor(e);F.a=F.q[a];F.b=F.q[(a+1)%8];F.t=t;wx=-Math.sin(W.a/57.29578);wz=Math.cos(W.a/57.29578);const im=M.wind,k=[M.m,Math.round(W.a/6),!!F.o].join();if(!im||dk==k)return;dk=k;
  const w=small?350:600,h=Math.round(w*im.height/8/im.width),v=new Float32Array(w*h),c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d',{willReadFrequently:true});for(const[n,q]of[[a,1-t],[(a+1)%8,t]]){if(q<.02)continue;x.clearRect(0,0,w,h);x.drawImage(im,0,n*im.height/8,im.width,im.height/8,0,0,w,h);const d=x.getImageData(0,0,w,h).data;for(let i=0;i<v.length;i++){const o=i*4;if(d[o+3])v[i]+=q*(d[o+2]>d[o]?1:-1)*d[o+3]/255}}DP={w,h,v};
  // Ridges: bare on this side, loaded 60 m downwind, and the ground drops 16 m or more over the next 110
  E=[];const s=M.R.w/w;for(let j=2;j<h-2;j++)for(let i=2;i<w-2;i++){if(v[j*w+i]>.15)continue;const x=(i+.5)*s,z=(j+.5)*s;if(dep(x+wx*60,z+wz*60)<.3||!inn(x+wx*150,z+wz*150))continue;const y=hAt(x,z),f=y-hAt(x+wx*110,z+wz*110);if(f<16)continue;const p=air(x,z),o=F.o?g(F.o,x,z):1;E.push([x,z,p,Math.min(1,.35+(f-16)/45)*o*(.5+.5*sure(y))])}};
 const birth=(i,W)=>{const o=i*4,j=i*3,r=dist()*.75;q4[o]=0;q4[o+1]=.2;q4[o+3]=Math.random();ink[i*2]=0;if(i<NR){if(!E.length)return;let e,k=0;do e=E[Math.random()*E.length|0];while((Math.random()>(.22+.78*hard(e[2]))*e[3]||Math.abs(e[0]-ctl.target.x)>r||Math.abs(e[1]-ctl.target.z)>r)&&++k<12);pos[j]=e[0]+(Math.random()-.5)*12;pos[j+1]=hAt(e[0],e[1])+2;pos[j+2]=e[1]+(Math.random()-.5)*12;const d=hard(e[2]);q4[o+1]=(1.1+Math.random()*1.7)*(.4+.6*e[3])*(.55+.45*d);q4[o+2]=(.35+.65*d)*(.7+.5*Math.random());hh[i]=e[3]*loose(e[2]*1.3,W);return}
  let x=0,z=0,k=0,c=0;do{x=ctl.target.x+(Math.random()-.5)*1.5*r;z=ctl.target.z+(Math.random()-.5)*1.5*r;c=0;if(!inn(x,z))continue;const v=air(x,z),n=F.o?g(F.o,x,z):1;c=loose(v*n,W)*(.7+.3*hard(v))}while(Math.random()>c+.003&&++k<8);pos[j]=x;pos[j+2]=z;if(c>.01){pos[j+1]=hAt(x,z)+2.5;q4[o+1]=.7+Math.random()*1.2}hh[i]=1.5+Math.random()*4};
 const step=(W,dt)=>{const H=amp(W),sc=Math.min(1,dist()/9000),k=430*(.4+.9*H)*sc*dt,near=Math.min(1,.35+dist()/6500);time+=dt;const T=time*300*sc;for(let i=0;i<N;i++){const o=i*4,j=i*3,a=i*2;if((i<NR?i/NR:(i-NR)/(N-NR))>share){ink[a]=0;continue}q4[o]+=dt;let t=q4[o]/q4[o+1];if(t<0){ink[a]=0;continue}if(!(t<1)){birth(i,W);t=0}const w=q4[o+3];let x=pos[j],z=pos[j+2];
   if(i<NR){if(!E.length){ink[a]=0;continue}const u=sure(hAt(x,z)),s=q4[o+2]*(.4+.6*u),c=.05+.95*u,an=w*44+time*.6,e=.1*k*(1-u);x+=wx*s*k*u+Math.cos(an)*e;z+=wz*s*k*u+Math.sin(an)*e;if(!inn(x,z)){ink[a]=0;q4[o]=1e3;continue}pos[j+1]=Math.max(hAt(x,z)+4,pos[j+1]+dt*(26+30*w)*(1-t*2.6)*(.4+.6*hh[i]));pos[j]=x;pos[j+2]=z;lie[j]=wx*c;lie[j+1]=.12*(1-2*t)*c;lie[j+2]=wz*c;ink[a]=(.62-.17*w)*(.2+.8*s)*hh[i]*Math.min(1,t*9)*Math.pow(1-t,1.1)*near*(.5+.5*H);ink[a+1]=(34+112*Math.pow(t,.7)*(.5+.9*w))*(.5+.5*hh[i])*(.5+.5*s)*(.55+.45*u)}
   else{const y=hAt(x,z),v=air(x,z),n=F.o?g(F.o,x,z):1,m=loose(v*n,W),d=hard(v)*n,u=sure(y),c=.05+.95*u,p=k*(.16+1.05*d)*u,an=w*44+time*.6,e=.1*k*(1-u),x1=x+V[0]/v*p+Math.cos(an)*e,z1=z+V[1]/v*p+Math.sin(an)*e;if(!inn(x1,z1)){ink[a]=0;q4[o]=1e3;continue}const y1=hAt(x1,z1);
    // gusts: bands of thicker drift that travel with the wind
    const al=x1*wx+z1*wz-T,ac=x1*wz-z1*wx,gu=.5+.5*u*Math.sin(al/95+1.7*Math.sin(ac/140)+.8*Math.sin(ac/53+al/210));pos[j]=x1;pos[j+1]=y1+hh[i];pos[j+2]=z1;lie[j]=V[0]/v*c;lie[j+1]=p>.01?Math.max(-1,Math.min(1,(y1-y)/p))*c:0;lie[j+2]=V[1]/v*c;ink[a]=.95*Math.sqrt(m)*(.36+.64*d)*(.35+.65*gu)*(.4+.6*H)*(.55+.45*u)*(1-.7*Math.min(1,Math.max(0,dep(x1,z1)/.6)))*Math.min(1,t*5)*Math.min(1,(1-t)*2.2)*near;ink[a+1]=26+16*w+62*d*(.6+.6*w)}}
  AT.forEach(q=>q.needsUpdate=true);const z=R3.getPixelRatio();mt.uniforms.x.value=z*box.clientHeight*1.45*Math.min(3,Math.max(1,dist()/3500));mt.uniforms.s.value=box.clientWidth/box.clientHeight};
 // From nothing to a full sky of streaks at once, so it doesn't start empty
 const first=(W,n)=>{for(let i=0;i<N;i++){birth(i,W);q4[i*4]=-Math.random()*2}for(let i=0;i<n;i++)step(W,2.4/n);born=1};
 const run=t=>{if(!on)return;if(!F||!M||F.m!=M.m||document.hidden||!view||!M.wind){on=false;return}
  const W=st.v?blows():null,ms0=last?t-last:16,dt=Math.min(.05,ms0/1000);last=t;if(W)lastW=W;fade=W?Math.min(1,fade+dt*3):Math.max(0,fade-dt*3);mt.uniforms.o.value=fade;mat.uniforms.f.value=.8*fade;if(!W&&!fade){on=false;ms.visible=false;ask();return}
  turn(lastW);if(!born)first(lastW,12);step(lastW,dt);ms.visible=true;
  // Fewer streaks on a device that can't keep up
  slow+=ms0;if(++cnt==40){if(slow/cnt>38)share=Math.max(.25,share*.7);slow=cnt=0}
  if(q){cancelAnimationFrame(q);q=0;if(rq){cancelAnimationFrame(rq);rq=0}show()}else{const c=rq;if(c){cancelAnimationFrame(rq);rq=0}R3.render(scene,cam);if(c)comp()}
  requestAnimationFrame(run)};
 // With reduced motion: the same picture, standing still
 const freeze=()=>{const W=st.v&&M.wind?blows():null;ms.visible=!!W;mat.uniforms.f.value=W?.8:0;if(!W){if(key){key='';ask()}return}const k=[W.a,W.v,F.m,!!M.tr,dist()|0,ctl.target.x|0,ctl.target.z|0].join();if(k==key)return;key=k;turn(W);first(W,14);mt.uniforms.o.value=1;ask()};
 function note(){const W=windNow();$('mvs').textContent=!st.v||!F?'':!W?X?HX<0&&st.c>0&&st.c<4?EM?'Press Play to see the wind move, hour by hour.':'Pick Wind or None above to see the blowing snow.':HX<0?'The wind comes from different sides that day, so there is no blowing snow for the whole day. Press Play to watch it hour by hour.':'No wind to draw for this hour.':EM?'No wind to draw for this kind of day.':'Pick Wind above to see the blowing snow.':W.v<9?'Too little wind this hour to move much snow.':'Longer, brighter, faster streaks are where a wind simulation blows harder, stretched so you can see the difference. It doesn’t know whether there is loose snow to move. Lower down, you see soft puffs that go nowhere, because we don’t know the wind’s direction there: at three Jackson weather stations below the top, the simulation missed it by about 90 degrees on average. So don’t use this to find shelter. How high the snow flies off a ridge is our drawing.'}
 let was=null;function wake(){note();const now=!!(st.v&&F&&M&&F.m==M.m&&blows());if(now!=was){was=now;PLUME=now;legend()}if(!F||!M||F.m!=M.m||!M.wind)return;if(still())return freeze();if(on)return;if(!now&&ms.visible){fade=0;ms.visible=false;mt.uniforms.o.value=mat.uniforms.f.value=0;ask()}if(!view||document.hidden||!now)return;on=true;last=0;requestAnimationFrame(run)}
 new IntersectionObserver(e=>{view=e.at(-1).isIntersecting;if(view)wake()}).observe(box);document.addEventListener('visibilitychange',()=>wake());
 return{wake,load,has:m=>F?.m==m,on:()=>was}})();'''+s[j:]
r("const FLOW=(()=>{if(!gl)","// PLUME: blowing snow is on. Then the ground keeps its own look, and only the slopes where snow piles up are tinted\nlet PLUME=false;const legend=()=>key(),FLOW=(()=>{if(!gl)")
r("/255.,s*g);q=q*(1.-Z.a*g)","/255.,s*g*(1.-mo));q=mix(q,mix(vec3(.45,.66,1.),vec3(.25,.50,.98),n),smoothstep(.05,.62,v)*.55*g*mo);q=q*(1.-Z.a*g)")
r("s=abs(v),n=clamp((s-.373)/.274,0.,1.);","s=abs(v),n=clamp((s-.373)/.274,0.,1.),mo=min(1.,f*1.25);")
r("// Under the moving wind the snow turns to slate, plain enough for bright lines, and the aerial photo darker; the slope colors stay, softer","// Under the blowing snow the ground turns to slate, plain enough for white streaks, and the aerial photo darker. mo: of the wind's colors only the blue stays, softer")
r(":o.c==0&&o.s?[",":o.c==0&&o.s&&PLUME?['Same|#eef2f4','A bit deeper|#bcd0f7','Deeper|#7fa5ef','Stronger wind|linear-gradient(90deg,#9fb0c6,#fff)'].map(t=>t.split('|')).map(t=>`<span style=\"background:${t[1]}\">${t[0]}</span>`).join(''):o.c==0&&o.s?[")
r("The ski plan doesn’t use the moving lines","The ski plan doesn’t use the blowing snow")
r('The lines stretch the differences on purpose','The streaks stretch the differences on purpose')
open(p,'w').write(s)
