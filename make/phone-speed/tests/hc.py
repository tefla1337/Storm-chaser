# hc.py <out> <change>...: phone-speed changes on storm-maps 8c57553's page, each one named; every edit must match exactly once
import sys
s=open('/home/user/hc/site/base.html',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]);s=s.replace(a,b)
C={}
def c(f):C[f.__name__]=f;return f
@c
def grid():   # which finer square is under a point: a table, not a text key built for every snow streak and label
    r("const F=S&&L.get(key(x/T|0,z/T|0));if(!F||x<0||z<0)return null;","if(!S||x<0||z<0)return null;const i=x/T|0,F=i<S.nx?S.on[(z/T|0)*S.nx+i]:null;if(!F)return null;")
    r("S={m,nx,ny,sn:j.sn};","S={m,nx,ny,sn:j.sn,on:[]};")
    r(" L.set(key(q.i,q.j),F);"," L.set(key(q.i,q.j),F);S.on[q.j*S.nx+q.i]=F;")
    r("free(L.get(f));L.delete(f);","{const F=L.get(f);S.on[F.j*S.nx+F.i]=null;free(F)}L.delete(f);")
@c
def rects():  # where the map's buttons are: read once per gesture, not on every frame
    r("const bb=box.getBoundingClientRect();box.querySelectorAll('button,#comp,#sky').forEach(e=>{const r=e.getBoundingClientRect();B.push([r.left-bb.left-3,r.top-bb.top-3,r.right-bb.left+3,r.bottom-bb.top+3])});",
      "if(!moving()||!show.b||show.w!=w+','+h){const bb=box.getBoundingClientRect();show.w=w+','+h;show.b=[...box.querySelectorAll('button,#comp,#sky')].map(e=>{const r=e.getBoundingClientRect();return[r.left-bb.left-3,r.top-bb.top-3,r.right-bb.left+3,r.bottom-bb.top+3]})}B.push(...show.b);")
@c
def early():  # data, forecast and the mountain's own pictures start at once and together, not one after the other
    r('<script>window.LIVE=1</script><script src="three.min.js">',"""<script>window.LIVE=1;window.PRE={};try{const a=(new URLSearchParams(location.search).get('m')||'').split(':')[0],o=JSON.parse(localStorage.wind6||'{}'),q=['copper','winterpark','abasin','steamboat','snowmass','highlands','altabird','jackson'],m=q.includes(a)?a:q.includes(o.m)?o.m:'copper',j=(u,c)=>{PRE[u]=fetch(u,c).then(r=>r.json());PRE[u].catch(()=>{})},n={cache:'no-cache'};j('data.json');j('status.json',n);j('../data/storm.json',n);
for(const u of[m+'-h.png',m+(o.g?'-photo.jpg':'-snow.jpg'),m+'-wind.png']){PRE[u]=new Promise((y,n)=>{const i=new Image();i.onload=()=>y(i);i.onerror=n;i.src=u});PRE[u].catch(()=>{})}}catch(e){}</script><script src="three.min.js">""")
    r("const img=u=>new Promise((y,n)=>","const early=u=>{const p=window.PRE&&PRE[u];if(p)delete PRE[u];return p},img=u=>{const p=early(u);return p?p.catch(()=>img(u)):img2(u)},img2=u=>new Promise((y,n)=>")
    r("await(await fetch('../data/storm.json',{cache:'no-cache'})).json()","await(early('../data/storm.json')||fetch('../data/storm.json',{cache:'no-cache'}).then(r=>r.json()))")
    r("await(await fetch('status.json',{cache:'no-cache'})).json()","await(early('status.json')||fetch('status.json',{cache:'no-cache'}).then(r=>r.json()))")
    r("fetch('data.json').then(r=>r.json()).then(async j=>","(early('data.json')||Promise.reject()).catch(()=>fetch('data.json').then(r=>r.json())).then(async j=>")
@c
def dates():  # one clock for Denver time, not a new one for each hour of the forecast
    r("const mtn=ms=>{const[d,h]=new Date(ms).toLocaleString('sv-SE',{timeZone:'America/Denver'}).split(' ');","const DEN=new Intl.DateTimeFormat('sv-SE',{timeZone:'America/Denver',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit'}),mtn=ms=>{const[d,h]=DEN.format(new Date(ms)).split(' ');")
@c
def windstart():  # the blowing snow is prepared in pieces, and not while fingers move the map
    r("const open=()=>{if(F.o||!M.tr)return;","const open=()=>{if(F.o||!M.tr||moving())return;")
    r("if(!im||dk==k)return;dk=k;","if(!im||dk==k||DP&&moving())return;dk=k;")
    r("  turn(lastW);if(!born)first(lastW,12);step(lastW,dt);","  if(born<7){if(moving()){fade=0;mt.uniforms.o.value=mat.uniforms.f.value=0;last=0;settle();requestAnimationFrame(run);return}if(!born)turn(lastW);else if(born<3)for(let i=born==1?0:N>>1,e=born==1?N>>1:N;i<e;i++){birth(i,lastW);q4[i*4]=-Math.random()*2}else for(let i=0;i<3;i++)step(lastW,.2);born++;fade=0;mt.uniforms.o.value=mat.uniforms.f.value=0;requestAnimationFrame(run);return}\n  turn(lastW);step(lastW,dt);")
    r("step(W,2.4/n);born=1};","step(W,2.4/n);born=7};")
@c
def labels(): # while fingers move, names glide with the ground; which ones fit is worked out again a few times a second and when you stop
    r("const B=[],o=[],R=M.R,free=","""if(gl&&moving()&&show.a&&show.k==M.m+w+','+h&&performance.now()-show.t<220){const K=$('lab').querySelectorAll('g.q');show.a.forEach((a,i)=>{const p=proj(a[0],a[1]),e=K[i];if(!e)return;e.setAttribute('transform',p?`translate(${(p[0]-a[2]).toFixed(1)} ${(p[1]-a[3]).toFixed(1)})`:'translate(-9999 0)')});comp();return}
 const AN=[],put=(x,z,p,s)=>{AN.push([x,z,p[0],p[1]]);o.push('<g class="q">'+s+'</g>')};
 const B=[],o=[],R=M.R,free=""")
    r("{B.push(b);o.push(tx(x,y+13,t,14));break}","{B.push(b);put(a.x,a.y,p,tx(x,y+13,t,14));break}")
    r("o.push(`<circle cx=\"${p[0]}\" cy=\"${p[1]}\" r=\"11\"","put(a.x,a.y,p,`<circle cx=\"${p[0]}\" cy=\"${p[1]}\" r=\"11\"")
    r("o.push(`<circle cx=\"${p[0]}\" cy=\"${p[1]}\" r=\"5\"","put(x,y,p,`<circle cx=\"${p[0]}\" cy=\"${p[1]}\" r=\"5\"")
    r("done[t]=1;o.push(","done[t]=1;put(q[0],q[1],p,")
    r("rd[t]=1;o.push(","rd[t]=1;put(q[0],q[1],p,")
    r("B.push(b);\n  o.push(`<rect","B.push(b);\n  put(x,y,p,`<rect")
    r("n++;o.push(tx(b[0],p[1]+4","n++;put(m[0],m[1],p,tx(b[0],p[1]+4")
    r("c[f]=(c[f]||0)+1;o.push(","c[f]=(c[f]||0)+1;put(x,z,p,")
    r("$('lab').innerHTML=o.join('');","$('lab').innerHTML=o.join('');show.a=AN;show.k=M.m+w+','+h;show.t=performance.now();")
@c
def snow():   # the snow numbers glide too (only on a page that has the Forecast snow view)
    if 'M.na.push([b,i]);o.push(' in s:r("M.na.push([b,i]);o.push(","M.na.push([b,i]);put(a.x,a.y,p,")
@c
def blendfast(): # the whole-day wind colors: read the eight pictures once, in plain loops
    r("X.mix.forEach((q,k)=>{if(q<.005)return;x.clearRect(0,0,w,h);x.drawImage(m.wind,0,k*h,w,h,0,0,w,h);const p=x.getImageData(0,0,w,h).data;for(let i=0;i<n;i++){const a=p[i*4+3];if(a)S[i]+=q*(a>130?.75:.32)*(p[i*4+2]>120?1:-1)}});",
      "for(let k=0;k<8;k++){const q=X.mix[k];if(q<.005)continue;x.clearRect(0,0,w,h);x.drawImage(m.wind,0,k*h,w,h,0,0,w,h);const p=x.getImageData(0,0,w,h).data;for(let i=0,j=0;i<n;i++,j+=4){const a=p[j+3];if(a)S[i]+=q*(a>130?.75:.32)*(p[j+2]>120?1:-1)}}")
    r("const v=S[i],a=Math.abs(v);if(a<.15)continue;const C=v>0?a>=.4?[10,70,215,165]:[20,100,235,95]:a>=.4?[225,90,0,165]:[240,120,20,95];p.set(C,i*4)}","const v=S[i],a=v<0?-v:v;if(a<.15)continue;const j=i*4;if(v>0){if(a>=.4){p[j]=10;p[j+1]=70;p[j+2]=215;p[j+3]=165}else{p[j]=20;p[j+1]=100;p[j+2]=235;p[j+3]=95}}else if(a>=.4){p[j]=225;p[j+1]=90;p[j+3]=165}else{p[j]=240;p[j+1]=120;p[j+2]=20;p[j+3]=95}}")
@c
def ground(): # the ground looks up only the pictures it will show: the wide ones, the fine square's, or both along a seam; empty color layers and contour lines that are off are skipped
    r("uniform sampler2D t,d,l0,l1,l2,l3,mk,pt,pd,pm,tm;uniform vec4 w,z;","uniform sampler2D t,d,l0,l1,l2,l3,mk,pt,pd,pm,tm;uniform vec4 w,z,nb;uniform float po;")
    r("void main(){vec3 q=texture2D(t,u).rgb;if(tn.x>0.&&texture2D(tm,vec2(u.x,1.-u.y)*tn).r>.5)discard;vec2 pv=vec2(pu.x,1.-pu.y);float pb=pe;q=mix(q,texture2D(pt,pv).rgb,pb);",
      "void main(){if(tn.x>0.){if(texture2D(tm,vec2(u.x,1.-u.y)*tn).r>.5)discard;}vec2 pv=vec2(pu.x,1.-pu.y);bool fine=po>0.,wide=!fine||dot(nb,nb)>0.;vec3 q=vec3(0.),H=vec3(0.);float ma=0.;if(wide){q=texture2D(t,u).rgb;H=texture2D(d,u).rgb;ma=texture2D(mk,u).a;}if(fine){vec3 q1=texture2D(pt,pv).rgb,H1=texture2D(pd,pv).rgb;float m1=texture2D(pm,pv).a;if(wide){q=mix(q,q1,pe);H=mix(H,H1,pe);ma=mix(ma,m1,pe);}else{q=q1;H=H1;ma=m1;}}")
    r("vec4 A=texture2D(l0,u),B=texture2D(l1,u),C=texture2D(l2,u),D=texture2D(l3,u),Z=","vec4 A=vec4(0.),B=A,C=A,D=A;if(w.x+z.x>0.)A=texture2D(l0,u);if(w.y+z.y>0.)B=texture2D(l1,u);if(w.z+z.z>0.)C=texture2D(l2,u);if(w.w+z.w>0.)D=texture2D(l3,u);vec4 Z=")
    r("g=1.-mix(texture2D(mk,u).a,texture2D(pm,pv).a,pb)","g=1.-ma")
    r("vec3 H=mix(texture2D(d,u).rgb,texture2D(pd,pv).rgb,pb);q*=","q*=")
    r("float a=max(ln(h,200.,.5)*.3,ln(h,1000.,1.1)*.75)*c*(1.-.4*FL);q=mix(q,","if(c>0.){float a=max(ln(h,200.,.5)*.3,ln(h,1000.,1.1)*.75)*c*(1.-.4*FL);q=mix(q,")
    r("vec3(.98,.95,.82),a);gl_FragColor","vec3(.98,.95,.82),a);}gl_FragColor")
@c
def plain():  # no blowing snow: skip the math that only it needs
    r("mix(H,pow(H,vec3(1.25))*1.03,f)","(f>0.?mix(H,pow(H,vec3(1.25))*1.03,f):H)")
@c
def chunks(): # the wide ground in 7 by 7 blocks that share their points, so blocks out of view are not worked through
    r("I=new Uint32Array((W-1)*(Y-1)*6);let k=0;","NB=7,BW=Math.ceil((W-1)/NB),BY=Math.ceil((Y-1)/NB);")
    r("U[o*2+1]=1-Z/R.h;\n   if(i<W-1&&j<Y-1){I[k++]=o;I[k++]=o+W;I[k++]=o+1;I[k++]=o+1;I[k++]=o+W;I[k++]=o+W+1}}","U[o*2+1]=1-Z/R.h}")
    r("G.setAttribute('position',new THREE.BufferAttribute(P,3));G.setAttribute('uv',new THREE.BufferAttribute(U,2));G.setIndex(new THREE.BufferAttribute(I,1));\n  if(mesh){scene.remove(mesh);mesh.geometry.dispose()}mesh=new THREE.Mesh(G,mat);scene.add(mesh);",
      """const pa=new THREE.BufferAttribute(P,3),ua=new THREE.BufferAttribute(U,2);
  if(mesh){scene.remove(mesh);mesh.children.forEach(q=>q.geometry.dispose())}mesh=new THREE.Group;scene.add(mesh);
  for(let b=0;b<Y-1;b+=BY)for(let a=0;a<W-1;a+=BW){const ex=Math.min(W-1,a+BW),ey=Math.min(Y-1,b+BY),I=new Uint32Array((ex-a)*(ey-b)*6);let k=0,l=1e9,t=-1e9;for(let j=b;j<=ey;j++)for(let i=a;i<=ex;i++){const o=j*W+i,y=P[o*3+1];if(y<l)l=y;if(y>t)t=y;if(i<ex&&j<ey){I[k++]=o;I[k++]=o+W;I[k++]=o+1;I[k++]=o+1;I[k++]=o+W;I[k++]=o+W+1}}
   const g=new THREE.BufferGeometry,p=(b*W+a)*3,q=(ey*W+ex)*3;g.setAttribute('position',pa);g.setAttribute('uv',ua);g.setIndex(new THREE.BufferAttribute(I,1));g.boundingBox=new THREE.Box3(new THREE.Vector3(P[p],l,P[p+2]),new THREE.Vector3(P[q],t,P[q+2]));g.boundingSphere=g.boundingBox.getBoundingSphere(new THREE.Sphere);mesh.add(new THREE.Mesh(g,mat))}""")
    r("if(gl){const G=new THREE.BufferGeometry(),s=matchMedia","if(gl){const s=matchMedia")
@c
def trim():   # a tree's card is cut to the tree: each of the nine kinds has its own width, each viewing height its own top and bottom. wider far away, where the picture blurs
    r("void main(){vec3 b=instanceMatrix[3].xyz;","const float HW[9]=float[9](.48,.72,.82,.94,.54,.68,.83,1.,.74),LO[6]=float[6](.015,.015,.015,.03,.12,.24),HI[6]=float[6](.935,.935,.935,.90,.83,.78);\n  void main(){vec3 b=instanceMatrix[3].xyz;")
    r("float fl=r2<.5?-1.:1.;v=vec2((i+.5+.5*position.x*fl*.985)/6.,(t+.5+.49*position.y)/9.);","float fl=r2<.5?-1.:1.,bl=distance(cameraPosition,C)/(300.*h);int ti=int(t+.5),ii=int(i+.5);vec2 Q=vec2(position.x*min(1.,HW[ti]+.05+bl),mix(max(.015,LO[ii]-.02-bl*.3),min(.935,HI[ii]+.02+bl*.3),.5+.5*position.y)*2.-1.);v=vec2((i+.5+.5*Q.x*fl*.985)/6.,(t+.5+.49*Q.y)/9.);")
    r("vec3 p=C+X*position.x*.276*h*wd+U*position.y*.549*h;p.xz+=(vec2(r,r3)-.5)*.05*h*position.y;","vec3 p=C+X*Q.x*.276*h*wd+U*Q.y*.549*h;p.xz+=(vec2(r,r3)-.5)*.05*h*Q.y;")
    r("vec4(p+V*h*.13*(.5+.5*position.y),1.)","vec4(p+V*h*.13*(.5+.5*Q.y),1.)")
    r("k=vec2(r,r2);yy=.5+.5*position.y;","k=vec2(r,r2);yy=.5+.5*Q.y;")
@c
def front():  # nearest trees first, so the ones they hide are never colored in
    r("q.m.count=Math.ceil(q.n*cap*Math.max(small?.16:.35,Math.min(1,near/d)))}}}","q.m.count=Math.ceil(q.n*cap*Math.max(small?.16:.35,Math.min(1,near/d)));q.m.renderOrder=1+d*1e-6}}}")
@c
def decode(): # the big light picture is unpacked before it is needed, off the page's own thread
    r("i.onload=()=>y(i);i.onerror=()=>n(Error(u));i.src=u});","i.onload=()=>i.decode?i.decode().then(()=>y(i),()=>y(i)):y(i);i.onerror=()=>n(Error(u));i.src=u});")
@c
def trees():  # each tree's place and size are written straight into the list the graphics chip reads
    r("const B=new Map,C=250;for(let i=0;i<raw.length;i+=3){const k=(raw[i]/10/C|0)+','+(raw[i+1]/10/C|0);(B.get(k)||B.set(k,[]).get(k)).push(i)}","const B=new Map;for(let i=0;i<raw.length;i+=3){const k=(raw[i]/2500|0)*1000+(raw[i+1]/2500|0);let a=B.get(k);if(!a)B.set(k,a=[]);a.push(i)}")
    r("g.translate(0,.5,0);const X4=new THREE.Matrix4;","g.translate(0,.5,0);")
    r("let cx=0,cz=0;a.forEach((i,j)=>{const x=raw[i]/10,z=raw[i+1]/10,h=raw[i+2]/10,w=Math.max(1.1,h*.17);cx+=x;cz+=z;X4.makeScale(w,h,w);X4.setPosition(x,hBase(x,z)-.6,z);m.setMatrixAt(j,X4)});","const q=m.instanceMatrix.array;let cx=0,cz=0;for(let j=0,o=0;j<a.length;j++,o+=16){const i=a[j],x=raw[i]/10,z=raw[i+1]/10,h=raw[i+2]/10,w=Math.max(1.1,h*.17);cx+=x;cz+=z;q[o]=q[o+10]=w;q[o+5]=h;q[o+12]=x;q[o+13]=hBase(x,z)-.6;q[o+14]=z;q[o+15]=1}")
@c
def sunlater(): # the first view doesn't wait for the hourly sun colors; they appear when they arrive
    r("if(sunny(l)&&!m.sun)await sunImg();if(me!=fade||M!=m)return;const from=lay","if(sunny(l)&&!m.sun){if(now)return setLay(l);await sunImg()}if(me!=fade||M!=m)return;const from=lay")
@c
def packed(): # heights and trees come as small steps from one to the next (make/look/pack.py), the same numbers at half the size. The trees of each block are shuffled, because far blocks draw only the first part of their list
    r("for(const u of[m+'-h.png',m+(o.g?","const h=m+'-h.bin';PRE[h]=fetch(h).then(r=>{if(!r.ok)throw r;return r.arrayBuffer()});PRE[h].catch(()=>{});\nfor(const u of[m+(o.g?")
    r("async function load(m){const me=++busy","""const bin=u=>{const f=()=>fetch(u).then(r=>{if(!r.ok)throw Error(u);return r.arrayBuffer()}),p=early(u);return p?p.catch(f):f()};
// Heights: each point as the step from what its three neighbours lead you to expect, low bytes first, then high bytes
function heights(b,nx,ny){const q=new Uint8Array(b),n=nx*ny,v=new Uint16Array(n);if(q.length!=n*2)throw Error('heights');for(let j=0,o=0;j<ny;j++)for(let i=0;i<nx;i++,o++){const c=q[o]|q[o+n]<<8;v[o]=((c>>1)^-(c&1))+(i?v[o-1]:0)+(j?v[o-nx]:0)-(i&&j?v[o-nx-1]:0)}return v}
async function load(m){const me=++busy""")
    r("await Promise.all([img(m+'-h.png'),","await Promise.all([bin(m+'-h.bin'),")
    r("const c=document.createElement('canvas');c.width=R.nx;c.height=R.ny;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(h,0,0);const p=x.getImageData(0,0,R.nx,R.ny).data,H=new Float32Array(R.nx*R.ny);","const p=heights(h,R.nx,R.ny),H=new Float32Array(R.nx*R.ny);")
    r("H[i]=R.lo+(p[i*4]*256+p[i*4+1])*R.q;if(H[i]<lo)","H[i]=R.lo+p[i]*R.q;if(H[i]<lo)")
    r("const f=await fetch(M.m+'-trees.bin').catch(()=>null);if(!f||!f.ok||M!=me)return;const raw=new Uint16Array(await f.arrayBuffer());if(M!=me)return;","const f=await fetch(M.m+'-tr.bin').catch(()=>null);if(!f||!f.ok||M!=me)return;const Q=new Uint8Array(await f.arrayBuffer());if(M!=me)return;const n=Q.length/6,raw=new Uint16Array(n*3);for(let i=0,x=0,z=0;i<n;i++){const a=Q[i]|Q[i+n]<<8,b=Q[i+2*n]|Q[i+3*n]<<8;raw[i*3]=x+=(a>>1)^-(a&1);raw[i*3+1]=z+=(b>>1)^-(b&1);raw[i*3+2]=Q[i+4*n]|Q[i+5*n]<<8}")
    r("for(const a of B.values()){const m=new THREE.InstancedMesh","let sd=1;for(const a of B.values()){for(let i=a.length-1;i>0;i--){sd=sd*16807%2147483647;const j=sd%(i+1),t=a[i];a[i]=a[j];a[j]=t}const m=new THREE.InstancedMesh")
@c
def glide2(): # names: work out every place first, then move them all, so the browser lays the page out once
    r("show.a.forEach((a,i)=>{const p=proj(a[0],a[1]),e=K[i];if(!e)return;e.setAttribute('transform',p?","const L=show.a.map(a=>proj(a[0],a[1]));L.forEach((p,i)=>{const a=show.a[i],e=K[i];if(!e)return;e.setAttribute('transform',p?")
@c
def blend32(): # the whole-day wind colors again: whole pixels at a time, and runs of the same color reuse the last answer
    r("const p=x.getImageData(0,0,w,h).data;for(let i=0,j=0;i<n;i++,j+=4){const a=p[j+3];if(a)S[i]+=q*(a>130?.75:.32)*(p[j+2]>120?1:-1)}}","const p=new Uint32Array(x.getImageData(0,0,w,h).data.buffer);for(let i=0,c=0,v=0;i<n;i++){const d=p[i];if(d!==c){c=d;const a=d>>>24;v=a?q*(a>130?.75:.32)*((d>>>16&255)>120?1:-1):0}if(v)S[i]+=v}}")
@c
def webps():  # the wind, sun and tree-kind pictures in a smaller lossless format; the 40 sun hours sit four to a row
    r("m+'-wind.png']){PRE[u]","m+'-wind.webp']){PRE[u]")
    r("img(m+'-wind.png')","img(m+'-wind.webp')")
    r("img(m.m+'-sun.png')","img(m.m+'-sun.webp')")
    r("img(M.m+'-woods.png')","img(M.m+'-woods.webp')")
    r("const h=i.height/(s?40:8),f=s?1:.5,c=document.createElement('canvas');c.width=i.width*f;c.height=h*f;c.getContext('2d').drawImage(i,0,+k.slice(1)*h,i.width,h,0,0,c.width,c.height);return c}","const n=+k.slice(1),h=i.height/(s?10:8),w=i.width/(s?4:1),f=s?1:.5,c=document.createElement('canvas');c.width=w*f;c.height=h*f;c.getContext('2d').drawImage(i,s?n%4*w:0,(s?n>>2:n)*h,w,h,0,0,c.width,c.height);return c}")
@c
def streaks(): # a snow streak remembers the height of the ground it stands on, so each frame looks it up once, not twice
    r("hh=new Float32Array(N),","hh=new Float32Array(N),gy=new Float32Array(N),")
    r("pos[j+1]=hAt(e[0],e[1])+2;pos[j+2]=e[1]+(Math.random()-.5)*12;","pos[j+2]=e[1]+(Math.random()-.5)*12;gy[i]=hAt(pos[j],pos[j+2]);pos[j+1]=gy[i]+2;")
    r("if(c>.01){pos[j+1]=hAt(x,z)+2.5;","gy[i]=hAt(x,z);if(c>.01){pos[j+1]=gy[i]+2.5;")
    r("const u=sure(hAt(x,z)),s=q4[o+2]","const u=sure(gy[i]),s=q4[o+2]")
    r("pos[j+1]=Math.max(hAt(x,z)+4,","pos[j+1]=Math.max((gy[i]=hAt(x,z))+4,")
    r("else{const y=hAt(x,z),v=air(x,z)","else{const y=gy[i],v=air(x,z)")
    r("const y1=hAt(x1,z1);","const y1=gy[i]=hAt(x1,z1);")
@c
def memo():   # the compass and the sun dial are redrawn only when they change
    r(" $('comp').innerHTML=`"," const cs=`")
    r("</g>`;dial()}","</g>`;if(cs!=comp.s)$('comp').innerHTML=comp.s=cs;dial()}")
    r(" e.innerHTML=`<rect width=\"100\""," const ds=`<rect width=\"100\"")
    r("${on==1?', sun':on==0?', cloud':''}</text>`}","${on==1?', sun':on==0?', cloud':''}</text>`;if(ds!=dial.s)e.innerHTML=dial.s=ds}")
if __name__=='__main__':
    for n in sys.argv[2:]:C[n]()
    open('/home/user/hc/site/'+sys.argv[1]+'.html','w',encoding='utf-8').write(s)
