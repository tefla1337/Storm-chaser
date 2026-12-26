# patch2.py <page in> <page out> [compare]: true 3D cliff faces for computers. Needs cliffs.json (each map's list of squares) and <map>-t<i>_<j>-cliff.bin (b4.py) beside the page. The first part is what a live version needs; 'compare' adds the test copy's split view
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]);t=t.replace(a,b)
# the shader: the snow sheet is left out where the rock picture shows rock on a cliff (ct), and the cliffs reuse the map's own colors
r("uniform float c,k,f;varying vec2 u,pu;varying float e,pe;\n float ln","uniform sampler2D ct;uniform float cn;uniform float c,k,f;varying vec2 u,pu;varying float e,pe;\n float ln")
r("void main(){if(tn.x>0.){if(texture2D(tm","void main(){if(cn>.5){if(texture2D(ct,pu).r>.3==cn<1.5)discard;}if(tn.x>0.){if(texture2D(tm")
r("else{q=q1;H=H1;ma=m1;}}\n","else{q=q1;H=H1;ma=m1;}}/*C1*//*C2*/\n")
r("po:{value:0},","po:{value:0},ct:{value:null},cn:{value:0},")
r("S.fine=fj;","S.fine=fj;if(!small&&window.DecompressionStream)(CJ??=fetch('cliffs.json').then(r=>{if(r.ok)return r.json();throw 0}).catch(()=>{CJ=null;return{}})).then(j=>{if(n==seq&&S){S.cliff=j[m];ask()}});")
r("let DJ=null;","let DJ=null,CJ=null;")
r("function drop(){seq++;","function drop(){seq++;S?.get?.abort();")
r("rough=F=>{if(!F.fm)return;","rough=F=>{bald(F);F.cb=null;if(!F.fm)return;")
r("const gap=F=>","const bald=F=>{if(!F.cl)return;scene.remove(F.cl);scene.remove(F.cu);F.cu.material.dispose();F.cl.geometry.dispose();F.cl.material.dispose();F.ct.dispose();F.cl=null;if(F.fm){F.fm.material.dispose();F.fm.material=F.mat}},gap=F=>")
r("let f=null;[...L.values()].filter(F=>S.fine","let f=null,f2=null,i1=99,i2=99;[...L.values()].filter(F=>S.fine")
r("F.mesh.visible=!F.fm.visible}}","F.mesh.visible=!F.fm.visible;const c=F.fm.visible&&q<reach*.75&&i<6;if(F.cl){F.cshow=c;F.cu.visible=F.cl.visible=c;F.fm.material.uniforms.cn.value=c?1:0;c?hour(F):i>7&&bald(F)}else if(c&&!f2&&!F.noc&&F.rk&&S.cliff?.includes(key(F.i,F.j)))f2=F,i2=i}}")
r(" async function finer(F,s,n0){",""" // the file comes in on its own, one at a time and given up after a minute, so a slow line holds up nothing else; only the building takes its turn with the finer ground
 if(f2&&!f2.cb&&!S.get){const s=S,F=f2,a=s.get=new AbortController,t=setTimeout(()=>a.abort(),60000);fetch(`${s.m}-t${F.i}_${F.j}-cliff.bin`,{signal:a.signal}).then(r=>{if(r.ok)return r.arrayBuffer();F.noc=1}).then(b=>F.cb=b).catch(()=>{F.miss=(F.miss||0)+1;if(F.miss>2)F.noc=1}).finally(()=>{clearTimeout(t);s.get=null;ask()})}
 if(f2&&f2.cb&&i2<i1&&!making){const n0=seq,F=f2,ok=async()=>{await rest();return n0==seq&&!F.gone&&!!F.fm};making=1;cliffs(F,ok).catch(e=>{F.noc=1;console.log('cliffs',e)}).finally(()=>{F.cb=null;making=0;ask()})}}
 async function finer(F,s,n0){""")
r("else if(!f&&q<reach&&i<8)f=F});","else if(!f&&q<reach&&i<8)f=F,i1=i});")
r("if(f&&!making){making=1;finer","if(f&&i1<i2&&!making){making=1;finer")
r("finally(()=>{making=0;ask()})}}\n // the file","finally(()=>{making=0;ask()})}\n // the file")
r(" // one square's ground, rock or photo, and run lines.",""" // Cliff faces as a true 3D surface built from the raw laser points (make/look/cliffs), corners about 2 feet apart. It is bare rock; the snow lies over it as the ground above and is left out where the rock picture shows rock. Each corner carries its own light for the eight hours, how much sky it sees, whether it is rock, and how bright the rock sent the laser back
 const hour=F=>{const U=F.cl.material.uniforms,h=F.lit.slice(4);if(U.h0==h)return;U.h0=h;const s=LIT[S.m]?.[h];U.hr.value=s?+h-8:-1;if(s){U.sd.value.set(...s);const l=Math.hypot(s[0],s[2]),al=Math.asin(s[1]);U.rd.value.set(s[0]/l*Math.cos(.75),Math.sin(.75),s[2]/l*Math.cos(.75));al<.2?U.wm.value.set(1.02,.865,.656):U.wm.value.set(1.02,.93,.8)}else{const a=5.4978;U.rd.value.set(Math.sin(a)*Math.cos(.9),Math.sin(.9),-Math.cos(a)*Math.cos(.9))}};
 async function cliffs(F,ok){let B=new Uint8Array(F.cb);if(B[0]==31&&B[1]==139)B=new Uint8Array(await new Response(new Blob([B]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());if(!await ok())return;
  const hl=new DataView(B.buffer).getUint32(0,true),hd=JSON.parse(new TextDecoder().decode(B.subarray(4,4+hl))),n=hd.n;let o=4+hl;
  const cw=F.rk.width,ch=F.rk.height,D=F.rk.getContext('2d').getImageData(0,0,cw,ch).data,C=new Uint8Array(cw*ch);for(let j=0;j<ch;j++)for(let i=0;i<cw;i++){const z=(j*hd.h/ch|0)*hd.w+(i*hd.w/cw|0);if(B[o+(z>>3)]>>(7-(z&7))&1)C[j*cw+i]=D[(j*cw+i)*4+3]/.86}
  // snow that would stand steeper than about 57 degrees on a bare wall doesn't stay there, so the rock shows there too
  {const o2=o+Math.ceil(hd.w*hd.h/8),H=F.H5,w=F.w*2+1,h=F.h*2+1;if(cw==w-1&&ch==h-1)for(let j=1;j<ch;j++)for(let i=1;i<cw;i++){const z=(j*hd.h/ch|0)*hd.w+(i*hd.w/cw|0);if(!(B[o2+(z>>3)]>>(7-(z&7))&1))continue;const k=j*w+i,a=H[k+1]-H[k-1],b=H[k+w]-H[k-w],t=a*a+b*b;if(t>2.2){const v=Math.min(255,(Math.sqrt(t)-1.45)*600);if(v>C[j*cw+i])C[j*cw+i]=v}}}
  // 12 marks what lies within about 6 to 8 m of rock: farther off the snow covers the faces, so they aren't drawn there
  {const bw=cw>>2,bh=ch>>2,K=new Uint8Array(bw*bh);const Q=new Uint8Array(bw*bh);for(let j=0;j<bh*4;j++)for(let i=0;i<bw*4;i++)if(C[j*cw+i]>50)Q[(j>>2)*bw+(i>>2)]=1;for(let b=0;b<bh;b++)for(let a=0;a<bw;a++)if(Q[b*bw+a]){for(let y=Math.max(0,b-3);y<=Math.min(bh-1,b+3);y++)for(let x=Math.max(0,a-3);x<=Math.min(bw-1,a+3);x++)K[y*bw+x]=1}for(let j=0;j<bh*4;j++)for(let i=0;i<bw*4;i++)if(C[j*cw+i]<12&&K[(j>>2)*bw+(i>>2)])C[j*cw+i]=12}
  o+=Math.ceil(hd.w*hd.h/8)*2;
  const P=new Uint16Array(n*4),N1=new Int8Array(n*4),N2=new Int8Array(n*4),A=new Uint8Array(n*4),W=new Uint8Array(n*4),E=new Float32Array(n);
  for(let a=0;a<3;a++){let v=0;for(let i=0;i<n;i++){const z=B[o+i]|B[o+n+i]<<8|B[o+2*n+i]<<16;v+=z>>>1^-(z&1);P[i*4+a]=v}o+=3*n}if(!await ok())return;
  const col=f=>{let v=0;for(let i=0;i<n;i++){v=v+B[o+i]&255;f(i,v)}o+=n},X=new Uint8Array(n);col((i,v)=>X[i]=v);
  col((i,v)=>{let a=X[i]/31-1,b=v/31-1;const z=1-Math.abs(a)-Math.abs(b);if(z<0){const c=a;a=(1-Math.abs(b))*(c<0?-1:1);b=(1-Math.abs(c))*(b<0?-1:1)}const l=127/Math.hypot(a,b,z);N1[i*4]=a*l;N1[i*4+1]=b*l;N1[i*4+2]=z*l});
  col((i,v)=>A[i*4]=v*255/31);col((i,v)=>{A[i*4+1]=(v>>4)*17;A[i*4+2]=(v&15)*255/14});for(let a=0;a<4;a++)col((i,v)=>W[i*4+a]=v);if(!await ok())return;
  // the wide lean of the slope, and how far the coarse ground is, for the ease along a side with no loaded neighbour
  const H=F.H5,w=F.w*2+1,h=F.h*2+1,g=(i,j)=>H[Math.max(0,Math.min(h-1,j))*w+Math.max(0,Math.min(w-1,i))];for(let i=0;i<n;i++){const x=hd.lo[0]+P[i*4]*hd.st,z=hd.lo[2]+P[i*4+1]*hd.st,a=(x-F.x)*2+.5|0,b=(z-F.y)*2+.5|0,dx=(g(a-6,b)-g(a+6,b))/6,dz=(g(a,b-6)-g(a,b+6))/6,l=127/Math.hypot(dx,dz,1);N2[i*4]=dx*l;N2[i*4+1]=dz*l;N2[i*4+2]=l;E[i]=hBase(x,z)-g(a,b);if(i%60000==59999&&!await ok())return}
  const m=hd.f*3,I=new Uint32Array(m);let hi=0;for(let i=0;i<m;i++){const v=hi-(B[o+i]|B[o+m+i]<<8|B[o+2*m+i]<<16);I[i]=v;if(v>=hi)hi=v+1}if(!await ok())return;
  const G=new THREE.BufferGeometry,none=new Float32Array(0),put=(k,v,s,z)=>{const b=new THREE.BufferAttribute(v,s,!!z);b.onUpload(function(){this.array=none});G.setAttribute(k,b)};put('position',P,4);put('n1',N1,4,1);put('n2',N2,4,1);put('at',A,4,1);put('vs',W,4);put('ez',E,1);G.setIndex(new THREE.BufferAttribute(I,1));G.index.onUpload(function(){this.array=none});
  F.ct=new THREE.DataTexture(C,cw,ch,THREE.LuminanceFormat);F.ct.unpackAlignment=1;F.ct.magFilter=F.ct.minFilter=THREE.LinearFilter;F.ct.needsUpdate=true;
  const V3=()=>({value:new THREE.Vector3}),U={...F.mat.uniforms,ct:{value:F.ct},lo:{value:new THREE.Vector4(hd.lo[0],hd.lo[1],hd.lo[2],hd.st)},fr:{value:new THREE.Vector4(F.x,F.y,F.w,F.h)},rs:{value:new THREE.Vector2(M.R.w,M.R.h)},hr:{value:-1},sd:V3(),rd:V3(),wm:V3(),gd:F.gd??={value:0}};
  const mt=new THREE.ShaderMaterial({side:THREE.DoubleSide,extensions:{derivatives:true},vertexShader:'attribute vec3 n1,n2;attribute vec4 at,vs;attribute float ez;uniform vec4 lo,fr,nb;uniform vec2 rs;uniform float hr;varying vec2 u,pu;varying float e,pe,vi;varying vec3 a1,a2;varying vec4 av;void main(){vec3 p=lo.xyz+position.xzy*lo.w;u=vec2(p.x/rs.x,1.-p.z/rs.y);pu=(p.xz-fr.xy)/fr.zw;vec4 a=mix(vec4(1.),smoothstep(vec4(0.),vec4(.025),vec4(pu.x,1.-pu.x,pu.y,1.-pu.y)),nb);p.y+=ez*(1.-a.x*a.y*a.z*a.w);e=p.y;pe=1.;a1=n1.xzy;a2=n2.xzy;av=at;float h=max(hr,0.),b=h<2.?vs.x:h<4.?vs.y:h<6.?vs.z:vs.w,l=mod(b,16.);vi=(mod(h,2.)<.5?(b-l)/16.:l)/15.;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}',
   fragmentShader:mat.fragmentShader.replace('varying vec2 u,pu;','uniform float hr,gd;uniform vec3 sd,rd,wm;varying float vi;varying vec3 a1,a2;varying vec4 av;varying vec2 u,pu;').replace('/*C1*/',`
 if(texture2D(ct,pu).r<.03)discard;vec3 nn=normalize(a1);if(gd<.5){vec3 rk=vec3(104.,99.,95.)/255.*exp2((av.z*2.-1.)*.75);q=mix(q,mix(vec3(244.,248.,253.)/255.,rk,av.y*.9),1.-ma);}`).replace('/*C2*/',`
 {float o=av.x*1.04,rl=clamp(1.+(hr<0.?.5:.95)*(dot(nn,rd)-dot(normalize(a2),rd)),.55,1.4);rl=min(rl,mix(1.06,1.4,av.y));H=hr<0.?vec3(.93,.96,1.)*clamp(.93+.4*(o-1.),.5,1.03)*rl*.98:vec3(.5,.6,.76)*o*rl+wm*max(dot(nn,sd),0.)*vi;H=min((1.-exp(-1.55*H))/.93,vec3(1.));}`)});mt.uniforms=U;
  const cut=new THREE.ShaderMaterial({side:THREE.DoubleSide,extensions:{derivatives:true},vertexShader:mat.vertexShader,fragmentShader:mat.fragmentShader});cut.uniforms={...F.mat.uniforms,ct:{value:F.ct},cn:{value:0}};
  F.fm.material=cut;
  // today's surface of the cut-away part goes on the picture first, behind everything, 4 m deeper than it is, so a gap under a snow edge shows it and not the far side of the mountain
  const un=cut.clone();un.uniforms={...cut.uniforms,cn:{value:2}};un.vertexShader=un.vertexShader.replace(/}$/,'vec4 b=projectionMatrix*(modelViewMatrix*vec4(p,1.)-vec4(0.,0.,4.,0.));gl_Position.z=b.z/b.w*gl_Position.w;}');F.cu=new THREE.Mesh(F.fm.geometry,un);F.cu.renderOrder=-1;F.cu.visible=false;scene.add(F.cu);{const a=[65535,65535,65535],b=[0,0,0];let ez=0;for(let i=0;i<n;i++){for(let c=0;c<3;c++){const v=P[i*4+c];if(v<a[c])a[c]=v;if(v>b[c])b[c]=v}ez=Math.max(ez,Math.abs(E[i]))}const mid=(o,c)=>hd.lo[o]+(a[c]+b[c])/2*hd.st;G.boundingSphere=new THREE.Sphere(new THREE.Vector3(mid(0,0),mid(1,2),mid(2,1)),Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])/2*hd.st+ez)}F.cl=new THREE.Mesh(G,mt);F.cl.visible=false;scene.add(F.cl);hour(F);ask()}
 // one square's ground, rock or photo, and run lines.""")
r("async function draw2(F,slow){F.g=st.g;","async function draw2(F,slow){F.g=st.g;(F.gd??={value:0}).value=st.g?1:0;")
r("return{at,drop,open,paint,stale,light,near,steep,","return{at,drop,open,paint,stale,light,near,steep,get cl(){return[...L.values()].filter(F=>F.cl)},")
if len(sys.argv)>3:exec(open('/root/w/scripts/compare3.py').read())
open(sys.argv[2],'w',encoding='utf-8').write(t);print('ok')
