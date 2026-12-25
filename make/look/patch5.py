# finer ground in squares that cover a mountain and load as you zoom in; replaces patch4's one patch. patch5.py <in maps (page with patch4)> <out maps>
import sys,re
s=open(sys.argv[1]+'/index.html').read();flow=s[s.index('FLOW=(()=>'):s.index('function hAt(')]
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
r("po:{value:0},f:{value:0},","po:{value:0},nb:{value:new THREE.Vector4()},tm:{value:null},tn:{value:new THREE.Vector2()},f:{value:0},")
r("vertexShader:'varying vec2 u;varying float e;void main(){u=uv;e=position.y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}'",
  "vertexShader:'attribute vec3 g;uniform vec4 nb;uniform float po;varying vec2 u,pu;varying float e,pe;void main(){u=uv;pu=g.yz;vec4 a=mix(vec4(1.),smoothstep(vec4(0.),vec4(.025),vec4(pu.x,1.-pu.x,pu.y,1.-pu.y)),nb);pe=po*a.x*a.y*a.z*a.w;vec3 p=position;if(po>0.)p.y=mix(g.x,p.y,pe);e=p.y;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}'")
r("uniform sampler2D t,d,l0,l1,l2,l3,mk,pt,pd,pm;uniform vec4 w,z,pr;uniform float c,k,f,po;varying vec2 u;varying float e;","uniform sampler2D t,d,l0,l1,l2,l3,mk,pt,pd,pm,tm;uniform vec4 w,z;uniform vec2 tn;uniform float c,k,f;varying vec2 u,pu;varying float e,pe;")
r("vec2 pu=(u-pr.xy)/pr.zw,pe=smoothstep(vec2(0.),vec2(.03),min(pu,1.-pu));float pb=po*pe.x*pe.y;","if(tn.x>0.&&texture2D(tm,vec2(u.x,1.-u.y)*tn).r>.5)discard;vec2 pv=vec2(pu.x,1.-pu.y);float pb=pe;")
r("texture2D(pt,pu)","texture2D(pt,pv)");r("texture2D(pm,pu)","texture2D(pm,pv)");r("texture2D(pd,pu)","texture2D(pd,pv)")
r("pr:{value:new THREE.Vector4(0,0,1,1)},","")
r("Math.max(200,q.radius)","Math.max(FINE.list?80:200,q.radius)");r("PerspectiveCamera(38,1,20,40000)","PerspectiveCamera(38,1,8,40000)")
i=s.index("// A patch of finer ground, loaded when you zoom in on it");j=s.index("// Trees from the laser scan: groups of about 250 m")
s=s[:i]+r'''// Finer ground in 768 m squares, loaded for what you zoom in on: heights every 2 m, light, photo and bare rock every half meter, thinner run lines. The surface is an average
// February 1 snowpack on the bare ground (make/look/light5.py): small gullies are filled, cliffs stay. Bare rock is where the bare ground is steeper than about 50 degrees and holds little snow
const FINE=(()=>{const T=768,small=matchMedia('(pointer:coarse)').matches,MAX=small?4:(navigator.deviceMemory||8)<8?8:12,FAR=small?1500:2600,L=new Map;let S=null,list=new Map,busy2=0,seq=0,lk=0,mask=null,last='';
 const tx=(c,rgb)=>{const t=c.getContext?new THREE.CanvasTexture(c):new THREE.Texture(c);if(rgb)t.format=THREE.RGBFormat;t.anisotropy=Math.min(8,R3.capabilities.getMaxAnisotropy());t.needsUpdate=true;return t},key=(i,j)=>i+'_'+j;
 // phones keep a smaller copy of each picture
 const fit=i=>{if(!small)return i;const c=document.createElement('canvas');c.width=i.width*.6;c.height=i.height*.6;c.getContext('2d').drawImage(i,0,0,c.width,c.height);return c};
 const name=(q,x)=>`${S.m}-t${q.i}_${q.j}-${x}`;
 function at(x,z){const F=S&&L.get(key(x/T|0,z/T|0));if(!F||x<0||z<0)return null;const w=F.w/2+1,a=Math.min(w-2,(x-F.x)/2|0),b=Math.min(F.h/2-1,(z-F.y)/2|0),u=(x-F.x)/2-a,v=(z-F.y)/2-b,h=F.H,o=b*w+a;return(h[o]*(1-u)+h[o+1]*u)*(1-v)+(h[o+w]*(1-u)+h[o+w+1]*u)*v}
 // the coarse ground is cut away under a loaded square, and a square eases into it along the sides that have no loaded neighbour
 function join(){if(!S)return;const d=mask.image.data;d.fill(0);for(const F of L.values()){d[(F.j*S.nx+F.i)*4]=255;const n=(i,j)=>L.has(key(i,j))?0:1;F.mat.uniforms.nb.value.set(n(F.i-1,F.j),n(F.i+1,F.j),n(F.i,F.j-1),n(F.i,F.j+1))}mask.needsUpdate=true;ask()}
 function free(F,never){if(!never)TREES.seat(F,1);scene.remove(F.mesh);F.mesh.geometry.dispose();for(const k of['pt','pd','pm'])F.mat.uniforms[k].value.dispose();F.mat.dispose()}
 function drop(){seq++;busy2=0;last='';for(const F of L.values())free(F);L.clear();S=null;list=new Map;if(gl){mat.uniforms.tn.value.set(0,0);close(0)}$('fineN').hidden=true}
 const close=y=>{cam.near=y?8:20;cam.updateProjectionMatrix()};
 async function open(){drop();if(!gl)return;const m=M.m,n=seq,j=await fetch(m+'-tiles.json').then(r=>r.ok?r.json():null).catch(()=>null);if(!j||n!=seq||!M||M.m!=m)return;const nx=Math.ceil(M.R.w/T),ny=Math.ceil(M.R.h/T);S={m,nx,ny,sn:j.sn};for(const[i,k,w,h,lo,r]of j.t)list.set(key(i,k),{i,j:k,x:i*T,y:k*T,w,h,lo,r});
  if(mask)mask.dispose();mask=new THREE.DataTexture(new Uint8Array(nx*ny*4),nx,ny,THREE.RGBAFormat);mask.needsUpdate=true;mat.uniforms.tm.value=mask;mat.uniforms.tn.value.set(M.R.w/T/nx,M.R.h/T/ny);close(1);$('fineN').hidden=false;ask()}
 async function load(q){const me=M,n=seq,k0=me.lit;const g=await Promise.all([img(name(q,'h.png')),q.r?img(name(q,'rock.webp')):null,img(name(q,k0+'.webp'))]).catch(()=>null);if(n!=seq||M!=me)return;if(!g){q.try=(q.try||0)+1;if(q.try>2)q.bad=1;last='';return}
  const w=q.w/2+1,h=q.h/2+1,c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(g[0],0,0);const p=x.getImageData(0,0,w,h).data,H=new Float32Array(w*h);for(let i=0;i<H.length;i++)H[i]=q.lo+(p[i*4]*256+p[i*4+1])*.02;
  let rk=null;if(g[1]){rk=fit(g[1]);if(!rk.getContext){rk=document.createElement('canvas');rk.width=g[1].width;rk.height=g[1].height;rk.getContext('2d').drawImage(g[1],0,0)}const y=rk.getContext('2d'),d=y.getImageData(0,0,rk.width,rk.height),D=d.data;for(let i=0;i<D.length;i+=4){D[i+3]=D[i]*.86;D[i]=104;D[i+1]=99;D[i+2]=95}y.putImageData(d,0,0)}
  const li=fit(g[2]),F={...q,H,rk,ph:null,lit:k0,cv:document.createElement('canvas'),mk:document.createElement('canvas')};F.cv.width=li.width;F.cv.height=li.height;F.mk.width=li.width>>1;F.mk.height=li.height>>1;
  const st=small?2:1,ax=[0],ay=[0];for(let i=0;i<w-1;i+=st)ax.push(i);ax.push(w-1,w-1);for(let j=0;j<h-1;j+=st)ay.push(j);ay.push(h-1,h-1);const A=ax.length,B=ay.length,V=new Float32Array(A*B*3),U=new Float32Array(A*B*2),K=new Float32Array(A*B*3),I=new Uint32Array((A-1)*(B-1)*6);let o=0,z=0;
  // a short skirt hangs from the edge, so no gap shows beside coarser ground
  for(let b=0;b<B;b++)for(let a=0;a<A;a++,o++){const X=q.x+ax[a]*2,Z=q.y+ay[b]*2,dn=!a||!b||a==A-1||b==B-1?12:0;V[o*3]=X;V[o*3+1]=H[ay[b]*w+ax[a]]-dn;V[o*3+2]=Z;U[o*2]=X/me.R.w;U[o*2+1]=1-Z/me.R.h;K[o*3]=hBase(X,Z)-dn;K[o*3+1]=ax[a]*2/q.w;K[o*3+2]=ay[b]*2/q.h;if(a<A-1&&b<B-1){I[z++]=o;I[z++]=o+A;I[z++]=o+1;I[z++]=o+1;I[z++]=o+A;I[z++]=o+A+1}}
  const G=new THREE.BufferGeometry;G.setAttribute('position',new THREE.BufferAttribute(V,3));G.setAttribute('uv',new THREE.BufferAttribute(U,2));G.setAttribute('g',new THREE.BufferAttribute(K,3));G.setIndex(new THREE.BufferAttribute(I,1));
  const N=F.mat=new THREE.ShaderMaterial({side:THREE.DoubleSide,extensions:{derivatives:true},vertexShader:mat.vertexShader,fragmentShader:mat.fragmentShader});N.uniforms={...mat.uniforms,pt:{value:tx(F.cv)},pm:{value:tx(F.mk)},pd:{value:tx(li,1)},po:{value:1},nb:{value:new THREE.Vector4(1,1,1,1)},tn:{value:new THREE.Vector2()}};F.mesh=new THREE.Mesh(G,N);
  await draw2(F);if(n!=seq||M!=me){free(F,1);return}
  L.set(key(q.i,q.j),F);scene.add(F.mesh);join();TREES.seat(F);light()}
 // one square's ground, rock or photo, and run lines. While its photo is on the way, or if it never comes, the wide photo stays
 async function draw2(F){const me=M,m=me.m;if(st.g&&!F.ph&&!F.nop){F.ph=await img(`${m}-t${F.i}_${F.j}-photo.webp`).then(fit).catch(()=>{F.nop=1;return null});if(M!=me)return}
  if(!st.g)F.ph=null;
  const c=F.cv,x=c.getContext('2d'),k=c.width/F.w,o={s:k,x:F.x,y:F.y,q:.34},rated=LY().c==3;x.setTransform(1,0,0,1,0,0);
  if(st.g&&F.ph)x.drawImage(F.ph,0,0,c.width,c.height);else if(st.g){const b=me.base[1],sx=b?b.width/me.R.w:0,sy=b?b.height/me.R.h:0;if(b)x.drawImage(b,F.x*sx,F.y*sy,F.w*sx,F.h*sy,0,0,c.width,c.height)}else{x.fillStyle='rgb(244,248,253)';x.fillRect(0,0,c.width,c.height);if(F.rk)x.drawImage(F.rk,0,0,c.width,c.height)}lines(x,0,0,rated,o);
  const y=F.mk.getContext('2d');y.setTransform(1,0,0,1,0,0);y.clearRect(0,0,F.mk.width,F.mk.height);lines(y,0,0,rated,{...o,s:F.mk.width/F.w});F.mat.uniforms.pt.value.needsUpdate=F.mat.uniforms.pm.value.needsUpdate=true;ask()}
 function paint(){for(const F of L.values())draw2(F)}
 async function light(){if(!M)return;const me=M,k=me.lit,n=++lk;await Promise.all([...L.values()].filter(F=>F.lit!=k).map(async F=>{const i=await img(name(F,k+'.webp')).catch(()=>null);if(!i||n!=lk||M!=me||me.lit!=k||!L.has(key(F.i,F.j)))return;F.lit=k;const u=F.mat.uniforms.pd;u.value.dispose();u.value=tx(fit(i),1);ask()}))}
 // which squares: those near the line from the camera to the spot it turns around, nearest first
 function near(){if(!S||!M||!M.lit||!list.size)return;const p=cam.position,t=ctl.target,sig=[p.x,p.y,p.z,t.x,t.z].map(v=>Math.round(v/25)).join()+busy2+L.size;if(sig==last)return;last=sig;const dx=t.x-p.x,dz=t.z-p.z,q2=dx*dx+dz*dz||1,W=[];
  for(const[k,q]of list){if(q.bad)continue;const x=q.x+q.w/2,z=q.y+q.h/2,d=Math.hypot(x-p.x,z-p.z,hBase(x,z)-p.y);if(d>FAR)continue;const u=Math.min(1.25,Math.max(0,((x-p.x)*dx+(z-p.z)*dz)/q2));W.push([Math.hypot(x-p.x-dx*u,z-p.z-dz*u)+d*.35,k,q])}
  W.sort((a,b)=>a[0]-b[0]);const want=W.slice(0,MAX);for(const w of want){if(busy2>1)break;if(L.has(w[1])||w[2].on)continue;
   if(L.size+busy2>=MAX){const keep=new Set(want.map(w=>w[1]));let f=null,g=-1;for(const[k,F]of L)if(!keep.has(k)){const d=Math.hypot(F.x+F.w/2-t.x,F.y+F.h/2-t.z);if(d>g){g=d;f=k}}if(f==null)break;free(L.get(f));L.delete(f);join()}
   const n=seq;busy2++;w[2].on=1;load(w[2]).catch(e=>{w[2].bad=1;console.log('square',e)}).finally(()=>{w[2].on=0;if(n==seq){busy2--;ask()}})}}
 return{at,drop,open,paint,light,near,get on(){return L.size>0},get n(){return L.size},get sn(){return S?S.sn:0},get list(){return list.size},seat(){for(const F of L.values())TREES.seat(F)}}})();window.FINE=FINE;
'''+s[j:]
r("sun();ask()}\n const F=new THREE.Frustum","sun();FINE.seat();ask()}\n // trees on a finer square stand on its ground, their feet in the snow\n function seat(q,off){for(const{m,c}of G){if(c.x<q.x-260||c.x>q.x+q.w+260||c.z<q.y-260||c.z>q.y+q.h+260)continue;const a=m.instanceMatrix.array;let n=0;for(let i=0;i<a.length;i+=16){const x=a[i+12],z=a[i+14];if(x<q.x||z<q.y||x>=q.x+q.w||z>=q.y+q.h)continue;const y=off?hBase(x,z):FINE.at(x,z);if(y!=null){a[i+13]=y-.6-(off?0:FINE.sn*.8);n++}}if(n)m.instanceMatrix.needsUpdate=true}}\n const F=new THREE.Frustum")
r("return{load,cull,sun,","return{load,cull,sun,seat,")
r("mat.uniforms.d.value=litTex(sh);relight()}TREES.load();","mat.uniforms.d.value=litTex(sh);relight()}TREES.load();FINE.open();")
r("X4.setPosition(x,hAt(x,z)-.6,z)","X4.setPosition(x,hBase(x,z)-.6,z)")
i=s.index(" On A-Basin’s East Wall, closer views load finer ground");j=s.index("not today’s snow cover.",i)+len("not today’s snow cover.")
s=s[:i]+"<span id=\"fineN\" hidden> Up close, the ground is drawn as an average February 1: the bare-ground scan with a usual midwinter snowpack laid on it (the middle depth since 2000 at nearby SNOTEL stations), which fills small gullies. Bare rock is drawn on the snow view on cliffs steeper than about 50° that hold little snow. It isn’t today’s snow cover. On steep rock, a few run lines are shifted up to 50 feet to follow the chute beside them.</span>"+s[j:]
assert s[s.index('FLOW=(()=>'):s.index('function hAt(')]==flow
open(sys.argv[2]+'/index.html','w').write(s)
