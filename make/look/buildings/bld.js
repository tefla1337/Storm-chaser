// Buildings (make/look/buildings): lodges, patrol huts, lift stations and houses near the runs. <map>-bld.json: roofs as flat faces from the laser scans, or placed from photos where a building is newer than the scan (g 1 photo, 2 height guessed).
// The walls are made here, from the roof edges down into the ground, so any snow depth fits. n name, k kind, t what a tap says, c roof color in the aerial photo
const BLD=(()=>{const no={load(){},list:()=>[],hit:()=>false,key:()=>'',set(){},snow(){}};if(!gl||!R3.capabilities.isWebGL2)return no;let ms=null,mk='',L=[],CELL=new Set,ready=Promise.resolve(),n=0,on=1,tk=0;const SN={value:1};
 const mt=new THREE.ShaderMaterial({side:THREE.DoubleSide,extensions:{derivatives:true},uniforms:{d:mat.uniforms.d,f:mat.uniforms.f,sn:SN},vertexShader:'attribute vec3 n,col;attribute vec4 e;varying vec3 wp,N0,C;varying vec4 E;void main(){wp=position;N0=n;C=col;E=e;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',
  fragmentShader:'x'});
 // e: x 0 roof 1 wall, y metres below the roof edge, z metres along the wall, w 1 for a glass front (only lodges known to have one; the panes themselves are a pattern, not measured)
 const FR=`uniform sampler2D d;uniform float f,sn;varying vec3 N0,C;varying vec4 E;
`+LGL+`void main(){vec3 N=normalize(N0),G=vec3(0.,1.,0.),V=normalize(cameraPosition-wp);if(E.x>.5&&dot(N,V)<0.)N=-N;float fp=length(fwidth(wp))*.7,near=1.-smoothstep(.05,.5,fp);vec3 q=C;float ao=1.,snow=0.;
 if(E.x<.5){snow=sn*smoothstep(.50,.72,N.y);q=mix(q,vec3(.985,.99,1.),snow*.96);}
 else{float y=E.y;float b=fract(E.z*3.2);q*=1.-.16*near*smoothstep(.10,.0,min(b,1.-b));q=mix(q,q*.62,smoothstep(.62,.50,y));if(E.w>.5){float t=mod(y-.7,3.9),fx=abs(fract(E.z/2.4)-.5)*2.4,px=max(fwidth(E.z),.02),py=max(fwidth(y),.02),gl=smoothstep(.85-py,.85+py,y)*(1.-smoothstep(7.4-py,7.4+py,y))*smoothstep(.2-py,.2+py,t)*(1.-smoothstep(3.1-py,3.1+py,t))*(1.-smoothstep(1.12-px,1.12+px,fx));q=mix(q,mix(vec3(.10,.14,.18),vec3(.55,.66,.78),pow(1.-abs(dot(N,V)),2.)*.8+.12),gl*.92);}float w=max(fwidth(y),.02);snow=sn*(1.-smoothstep(.27-w,.27+w,y));q=mix(q,vec3(.955,.965,.985),snow);ao=mix(.62,1.,smoothstep(0.,1.1,y))*.94;if(y<.55)ao=1.;}
 vec3 H=texture2D(d,vec2(wp.x/rz.x,1.-wp.z/rz.y),3.).rgb;float hl=smoothstep(.45,.75,H.r*.6+H.g*.4);
 float nd=Lw.x>0.?max(dot(N,Ld),0.):.5;vec3 h=Lw.x>0.?mix(vec3(.52,.60,.73),vec3(1.,.97,.93),clamp(nd*1.25,0.,1.)*hl)*(.86+.14*N.y):vec3(.93,.96,1.)*(.74+.24*N.y);h*=ao;
 /*C1*/if(lk.x>0.){if(ac.x>.5)h=TM(LS(d,wp,N,N,IT(H),1.)*mix(1.,ao,.6));else h=mix(h,LT(N,ao,Lw.x>0.?SH(wp,N):0.,1.),lk.x);}/*C2*/
 q*=h;q*=1.-.35*f;q=mix(q,mix(vec3(.72,.825,.925),vec3(.82,.845,.87),la.w),(1.-exp(-max(0.,1./gl_FragCoord.w-900.)/32000.))*la.x);gl_FragColor=vec4(ac.x>.5?IT(max(q,vec3(0.))):min(q,vec3(1.)),1.);}`;
 Object.assign(mt.uniforms,LU);kin(mt,FR,1);mt.dark='void main(){gl_FragColor=vec4(1.);}';
 const WALL={food:[.37,.28,.21],patrol:[.40,.21,.17],wc:[.40,.36,.31],lift:[.36,.38,.40]},MIX=[[.42,.33,.25],[.50,.44,.36],[.38,.36,.34],[.46,.36,.27],[.55,.51,.45]];
 function drop(){tk++;if(ms){scene.remove(ms);ms.geometry.dispose();ms=null}L=[];CELL=new Set;n++}
 async function get(m){const t=++tk,r=await fetch(m+'-bld.json').catch(()=>null);if(!r||!r.ok){if(t==tk)mk='';return}const j=await r.json();if(t!=tk||mk!=m)return;
  const s=atob(j.v),u=new Uint8Array(s.length);for(let i=0;i<u.length;i++)u[i]=s.charCodeAt(i);const c=u.length/8,X=new Int16Array(u.buffer,0,c),Y=new Int16Array(u.buffer,c*2,c),Z=new Uint16Array(u.buffer,c*4,c),W=new Uint16Array(u.buffer,c*6,c),P=[],Q=[],K=[],E=[],I=[];let o=0;const V2=(a,b)=>new THREE.Vector2(a,b);
  j.b.forEach((b,bi)=>{const roof=b.c.map(v=>(v/255)**1.0),h=(bi*7919)%97/97,w=(WALL[b.k]||MIX[bi%5]).map(v=>v*(.9+.2*h));const at=i=>[b.x+X[i]/20,b.h+Z[i]/20,b.y+Y[i]/20];
   for(const f of b.f){const R=[];let q=o;for(const k of f){const r=[];for(let i=0;i<k;i++)r.push(at(q+i));R.push(r);q+=k}
    const flat=R.map(r=>r.map(p=>V2(p[0],p[2]))),T=THREE.ShapeUtils.triangulateShape(flat[0],flat.slice(1)),A=R.flat(),v0=P.length/3;let N=[0,0,0];
    for(const t of T){const[a,e,g]=t.map(i=>A[i]),x=[e[0]-a[0],e[1]-a[1],e[2]-a[2]],y=[g[0]-a[0],g[1]-a[1],g[2]-a[2]],z=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]],sg=z[1]<0?-1:1;for(let i=0;i<3;i++)N[i]+=z[i]*sg;I.push(v0+t[0],v0+t[1],v0+t[2]);
     // 2 m cells under the roof, where no tree stands
     for(let i=Math.floor(Math.min(a[0],e[0],g[0])/2);i<=Math.max(a[0],e[0],g[0])/2;i++)for(let k=Math.floor(Math.min(a[2],e[2],g[2])/2);k<=Math.max(a[2],e[2],g[2])/2;k++){const px=i*2+1,pz=k*2+1,s=(p,q)=>(q[0]-p[0])*(pz-p[2])-(q[2]-p[2])*(px-p[0]),s1=s(a,e),s2=s(e,g),s3=s(g,a);if((s1>=0&&s2>=0&&s3>=0)||(s1<=0&&s2<=0&&s3<=0))CELL.add(i*1e5+k)}}
    const l=Math.hypot(...N)||1;N=N.map(v=>v/l);for(const p of A){P.push(...p);Q.push(...N);K.push(...roof);E.push(0,0,0,0)}
    // walls: under every edge with no other roof beside it, or a lower one
    q=o;for(const r of R){for(let i=0,al=0;i<r.length;i++){const a=r[i],e=r[(i+1)%r.length],ww=W[q+i],d0=ww&255,d1=ww>>8,len=Math.hypot(e[0]-a[0],e[2]-a[2]);if((d0||d1)&&len>.05){const ya=d0==255?hBase(a[0],a[2])-5:a[1]-d0/10-.1,yb=d1==255?hBase(e[0],e[2])-5:e[1]-d1/10-.1,v=P.length/3,nx=(e[2]-a[2])/len,nz=-(e[0]-a[0])/len;
       P.push(...a,...e,a[0],Math.min(ya,a[1]),a[2],e[0],Math.min(yb,e[1]),e[2]);for(let k=0;k<4;k++){Q.push(nx,0,nz);K.push(...w)}const G=b.w?1:0;E.push(1,0,al,G,1,0,al+len,G,1,Math.max(0,a[1]-ya),al,G,1,Math.max(0,e[1]-yb),al+len,G);I.push(v,v+2,v+1,v+1,v+2,v+3)}al+=len}q+=r.length}
    o=q}
   if(b.n){const f={food:3400,patrol:1900,wc:900}[b.k]||900;L.push({n:b.n,k:'bld',b:b.k,x:b.x,y:b.y,u:(b.u||5)+2,t:b.t,f:[0,f]})}});
  for(const[a,z,e,q]of j.x||[])for(let i=a>>1;i*2<e;i++)for(let k=z>>1;k*2<q;k++)CELL.add(i*1e5+k);
  const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('n',new THREE.Float32BufferAttribute(Q,3));g.setAttribute('col',new THREE.Float32BufferAttribute(K,3));g.setAttribute('e',new THREE.Float32BufferAttribute(E,4));g.setIndex(new THREE.BufferAttribute(new Uint32Array(I),1));
  ms=new THREE.Mesh(g,mt);ms.frustumCulled=false;ms.visible=!!on;scene.add(ms);n++;SPOT.list();ask()}
 return{load(m){if(m==mk)return ready;drop();mk=m;return ready=get(m).catch(()=>{if(mk==m)mk=''})},list:()=>on&&mk==st.m?L:[],hit:(x,z)=>CELL.has(Math.floor(x/2)*1e5+Math.floor(z/2)),key:()=>n+'.'+on+'.'+SN.value,snow(v){SN.value=v},set(v){on=v;if(ms)ms.visible=!!v;SPOT.list();ask()},get mesh(){return ms}}})();
