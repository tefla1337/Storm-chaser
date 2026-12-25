# finer ground for a patch that loads as you zoom in (first: A-Basin's East Wall). patch4.py <in maps> <out maps>
import sys
s=open(sys.argv[1]+'/index.html').read();flow=s[s.index('FLOW=(()=>'):s.index('function hAt(')]
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
# shader: inside the patch, its own ground, light and line pictures, blended over the last 3% of its edge
r("mk:{value:null},f:{value:0},","mk:{value:null},pt:{value:null},pd:{value:null},pm:{value:null},pr:{value:new THREE.Vector4(0,0,1,1)},po:{value:0},f:{value:0},")
r("uniform sampler2D t,d,l0,l1,l2,l3,mk;uniform vec4 w,z;uniform float c,k,f;","uniform sampler2D t,d,l0,l1,l2,l3,mk,pt,pd,pm;uniform vec4 w,z,pr;uniform float c,k,f,po;")
r("void main(){vec3 q=texture2D(t,u).rgb;","void main(){vec3 q=texture2D(t,u).rgb;vec2 pu=(u-pr.xy)/pr.zw,pe=smoothstep(vec2(0.),vec2(.03),min(pu,1.-pu));float pb=po*pe.x*pe.y;q=mix(q,texture2D(pt,pu).rgb,pb);")
r("float g=1.-texture2D(mk,u).a,","float g=1.-mix(texture2D(mk,u).a,texture2D(pm,pu).a,pb),")
r("vec3 H=texture2D(d,u).rgb;","vec3 H=mix(texture2D(d,u).rgb,texture2D(pd,pu).rgb,pb);")
# heights come from the patch where there is one
r("function hAt(x,z){const R=M.R,","function hAt(x,z){const y=FINE.at(x,z);return y==null?hBase(x,z):y}\nfunction hBase(x,z){const R=M.R,")
r("a=(hAt(x+s,z)-hAt(x-s,z))/2/s,b=(hAt(x,z+s)-hAt(x,z-s))/2/s","a=(hBase(x+s,z)-hBase(x-s,z))/2/s,b=(hBase(x,z+s)-hBase(x,z-s))/2/s")
# lines() can draw on the patch's canvas, thinner
r("function lines(x,W,H,rated){const m=M,R=m.R;x.setTransform(W/R.w,0,0,H/R.h,0,0);","function lines(x,W,H,rated,o){const m=M,R=m.R,q=o?o.q:1;o?x.setTransform(o.s,0,0,o.s,-o.x*o.s,-o.y*o.s):x.setTransform(W/R.w,0,0,H/R.h,0,0);")
r("const ln=(P,s,w)=>{x.strokeStyle=s;x.lineWidth=w;","const ln=(P,s,w)=>{x.strokeStyle=s;x.lineWidth=w*q;")
r("mat.uniforms.t.value.needsUpdate=mat.uniforms.mk.value.needsUpdate=true}","mat.uniforms.t.value.needsUpdate=mat.uniforms.mk.value.needsUpdate=true;FINE.paint()}")
r("M.lit=k;mat.uniforms.d.value.dispose();mat.uniforms.d.value=litTex(i);TREES.sun();","M.lit=k;mat.uniforms.d.value.dispose();mat.uniforms.d.value=litTex(i);FINE.light();TREES.sun();")
r("TX.forEach(t=>t.dispose());TX.clear();bare();M={","FINE.drop();TX.forEach(t=>t.dispose());TX.clear();bare();M={")
r("b.matrixWorldInverse.copy(b.matrixWorld).invert();TREES.cull();","b.matrixWorldInverse.copy(b.matrixWorld).invert();FINE.near();TREES.cull();")
code=r'''// A patch of finer ground, loaded when you zoom in on it: heights every 2 m from a 0.5 m grid (3 m on phones), light and ground every 0.6 m, run lines a third as wide so they don't cover the chutes.
// Bare rock is painted where the ground is steeper than about 55 degrees, too steep to hold much snow: a drawing choice, not a look at today's cover
const FINES={abasin:[{n:'ew',x:2000,y:960,w:1120,h:1600,lo:3000,q:.02}]};
const FINE=(()=>{let F=null,asked=0,Q=[],seq=0,lk=0;const small=matchMedia('(pointer:coarse)').matches,U=gl?mat.uniforms:null,sm=(a,b,v)=>{v=Math.min(1,Math.max(0,(v-a)/(b-a)));return v*v*(3-2*v)};
 const tx=(c,rgb)=>{const T=c.getContext?new THREE.CanvasTexture(c):new THREE.Texture(c);if(rgb)T.format=THREE.RGBFormat;T.anisotropy=Math.min(8,R3.capabilities.getMaxAnisotropy());T.needsUpdate=true;return T};
 function at(x,z){if(!F||x<F.x+1||z<F.y+1||x>F.x+F.w-1||z>F.y+F.h-1)return null;const i=x-F.x-.5,j=z-F.y-.5,a=Math.min(F.w-2,Math.max(0,i|0)),b=Math.min(F.h-2,Math.max(0,j|0)),u=i-a,v=j-b,h=F.H,w=F.w,o=b*w+a,y=(h[o]*(1-u)+h[o+1]*u)*(1-v)+(h[o+w]*(1-u)+h[o+w+1]*u)*v,e=sm(0,18,Math.min(x-F.x,z-F.y,F.x+F.w-x,F.y+F.h-z));return e<1?hBase(x,z)*(1-e)+y*e:y}
 function drop(){seq++;asked=0;F=null;Q.forEach(m=>{scene.remove(m);m.geometry.dispose()});Q=[];if(U){U.po.value=0;for(const k of['pt','pd','pm'])if(U[k].value){U[k].value.dispose();U[k].value=null}}}
 async function load(P){const me=M,n=++seq,b=P.n,g=await Promise.all(['h.png','rock.webp'].map(q=>img(`${me.m}-${b}-${q}`))).catch(()=>null);if(!g||n!=seq||M!=me)return;
  const c=document.createElement('canvas');c.width=P.w;c.height=P.h;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(g[0],0,0);const p=x.getImageData(0,0,P.w,P.h).data,H=new Float32Array(P.w*P.h);for(let i=0;i<H.length;i++)H[i]=P.lo+(p[i*4]*256+p[i*4+1])*P.q;
  const rk=document.createElement('canvas');rk.width=g[1].width;rk.height=g[1].height;const y=rk.getContext('2d');y.drawImage(g[1],0,0);const d=y.getImageData(0,0,rk.width,rk.height),D=d.data;for(let i=0;i<D.length;i+=4){D[i+3]=D[i]*.86;D[i]=104;D[i+1]=99;D[i+2]=95}y.putImageData(d,0,0);
  const k0=me.lit,li=await img(`${me.m}-${b}-${k0}.webp`).catch(()=>null);if(!li||n!=seq||M!=me)return;F={...P,H,rk,ph:null,lit:k0,cv:document.createElement('canvas'),mk:document.createElement('canvas')};const k=small?.6:1;F.cv.width=rk.width*k|0;F.cv.height=rk.height*k|0;F.mk.width=F.cv.width>>1;F.mk.height=F.cv.height>>1;
  U.pt.value=tx(F.cv);U.pm.value=tx(F.mk);U.pd.value=tx(li,1);U.pr.value.set(P.x/me.R.w,1-(P.y+P.h)/me.R.h,P.w/me.R.w,P.h/me.R.h);
  // the ground in blocks, so blocks out of view cost nothing
  const st=small?3:2,B=160;for(let bj=0;bj<P.h;bj+=B)for(let bi=0;bi<P.w;bi+=B){const nx=Math.ceil(Math.min(B,P.w-bi)/st)+1,ny=Math.ceil(Math.min(B,P.h-bj)/st)+1,V=new Float32Array(nx*ny*3),T=new Float32Array(nx*ny*2),I=[];for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const X=P.x+Math.min(P.w,bi+B,bi+i*st),Z=P.y+Math.min(P.h,bj+B,bj+j*st),o=j*nx+i;V[o*3]=X;V[o*3+1]=at(X,Z)??hBase(X,Z);V[o*3+2]=Z;T[o*2]=X/me.R.w;T[o*2+1]=1-Z/me.R.h;if(i<nx-1&&j<ny-1)I.push(o,o+nx,o+1,o+1,o+nx,o+nx+1)}
   const G=new THREE.BufferGeometry;G.setAttribute('position',new THREE.BufferAttribute(V,3));G.setAttribute('uv',new THREE.BufferAttribute(T,2));G.setIndex(I);const m=new THREE.Mesh(G,mat);scene.add(m);Q.push(m)}
  // take the coarse ground out from under it
  const A=mesh.geometry.index.array,V=mesh.geometry.attributes.position.array,K=[];for(let i=0;i<A.length;i+=3){let inside=1;for(let j=0;j<3;j++){const X=V[A[i+j]*3],Z=V[A[i+j]*3+2];if(X<P.x||X>P.x+P.w||Z<P.y||Z>P.y+P.h)inside=0}if(!inside)K.push(A[i],A[i+1],A[i+2])}mesh.geometry.setIndex(K);
  await paint2();if(n!=seq)return;light();ask()}
 async function paint2(){if(!F||!M)return;const f=F;if(st.g&&!f.ph){U.po.value=0;f.ph=await img(`${M.m}-${f.n}-photo.jpg`).catch(()=>null);if(F!=f)return}const g=st.g;if(g&&!f.ph)return ask();
  const c=f.cv,x=c.getContext('2d'),s=c.width/f.w,o={s,x:f.x,y:f.y,q:.34},rated=LY().c==3;x.setTransform(1,0,0,1,0,0);if(g)x.drawImage(f.ph,0,0,c.width,c.height);else{x.fillStyle='rgb(244,248,253)';x.fillRect(0,0,c.width,c.height);x.drawImage(f.rk,0,0,c.width,c.height)}lines(x,0,0,rated,o);
  const y=f.mk.getContext('2d');y.setTransform(1,0,0,1,0,0);y.clearRect(0,0,f.mk.width,f.mk.height);lines(y,0,0,rated,{...o,s:f.mk.width/f.w});U.pt.value.needsUpdate=U.pm.value.needsUpdate=true;U.po.value=1;ask()}
 async function light(){if(!F||!M||F.lit==M.lit)return;const f=F,k=M.lit,n=++lk,i=await img(`${M.m}-${f.n}-${k}.webp`).catch(()=>null);if(!i||n!=lk||F!=f||M.lit!=k)return;f.lit=k;U.pd.value.dispose();U.pd.value=tx(i,1);ask()}
 function near(){if(!gl||!M||F||asked)return;const P=(FINES[M.m]||[])[0];if(!P||!mesh||!M.lit)return;const x=P.x+P.w/2,z=P.y+P.h/2;if(Math.hypot(cam.position.x-x,cam.position.z-z,cam.position.y-M.hi)<2000){asked=1;load(P)}}
 return{at,drop,paint:paint2,light,near,get on(){return!!F}}})();window.FINE=FINE;
'''
r("// Trees from the laser scan: groups of about 250 m",code+"// Trees from the laser scan: groups of about 250 m")
r("so some names or lines may differ from the resort’s map.","so some names or lines may differ from the resort’s map. On A-Basin’s East Wall, closer views load finer ground from the 2016 scan, and the snow view draws bare rock where it is steeper than about 55°: that is steepness, not today’s snow cover.")
assert s[s.index('FLOW=(()=>'):s.index('function hAt(')]==flow
open(sys.argv[2]+'/index.html','w').write(s)
