# Trees with branches and snow on the storm maps, in place of cones: trees7.py <page in> <page out>
import sys
s=open(sys.argv[1]).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
IMP=r'''
 // How a tree looks: nine trees (four spruces, a lodgepole, two bare aspens, a high-ridge pine and a rimed fir) are built from thousands of triangles once, drawn from six heights into two small pictures on the device, and each tree is one card that faces you, lit by the hour's sun. Branches, width and snow are drawn, not measured. Without WebGL 2 the trees stay cones
 const PIC=gl&&R3.capabilities.isWebGL2,SNOW={value:.8},WOODS={value:null},plain=()=>{const t=new THREE.DataTexture(new Uint8Array(4),1,1,THREE.RGBAFormat);t.needsUpdate=true;return t},EL=[0,14,28,44,62,84],NV=9,CW=small||gl&&R3.capabilities.maxTextureSize<8192?128:256,CH=CW*2;
 let cards=null;function bake(){const S=(n=>()=>(n=(n*16807)%2147483647)/2147483647);if(!cards)cards=[0,1].map(()=>{const q=new THREE.WebGLRenderTarget(CW*EL.length,CH*NV,{format:THREE.RGBAFormat,depthBuffer:false});q.texture.minFilter=THREE.LinearMipmapLinearFilter;q.texture.anisotropy=4;return q});const[at,nt]=cards;
  for(const q of cards)q.texture.generateMipmaps=false;
  // one small smoothed target, copied cell by cell, so the big pictures need no extra memory
  const cell=new THREE.WebGLMultisampleRenderTarget(CW,CH,{format:THREE.RGBAFormat});cell.samples=4;const cp=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({depthTest:false,depthWrite:false,blending:THREE.NoBlending,uniforms:{t:{value:cell.texture}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'uniform sampler2D t;varying vec2 v;void main(){gl_FragColor=texture2D(t,v);}'}));cp.frustumCulled=false;const c2=new THREE.Scene;c2.add(cp);
  const m=k=>new THREE.ShaderMaterial({side:THREE.DoubleSide,vertexShader:'attribute vec4 w;varying vec4 c;varying vec3 n;void main(){c=w;n=normalMatrix*normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:k?'varying vec4 c;varying vec3 n;void main(){gl_FragColor=vec4(normalize(n)*.5+.5,1.);}':'varying vec4 c;varying vec3 n;void main(){gl_FragColor=vec4(c.rgb,1.);}'}),M0=m(0),M1=m(1);
  const sc=new THREE.Scene,cm=new THREE.OrthographicCamera(-.28,.28,.56,-.56,.1,9),old=R3.getClearColor(new THREE.Color).clone(),oa=R3.getClearAlpha();R3.setClearColor(0,0);
  const KIND=[{R:.12,lo:.05,p:.80,n:27,dr:.62,g:.30},{R:.165,lo:.07,p:.95,n:24,dr:.48,g:.36},{R:.185,lo:.12,p:1.02,n:21,dr:.34,g:.46},{R:.22,lo:.02,p:.80,n:18,dr:.20,g:.22},{R:.125,lo:.42,p:.55,n:17,dr:.05,g:.42},{asp:1},{asp:2},{R:.25,lo:.16,p:.42,n:13,dr:-.45,g:.40},{R:.17,lo:.03,p:.80,n:20,dr:.62,g:.10,fat:1}];
  for(const t of[at,nt]){R3.setRenderTarget(t);t.scissorTest=false;R3.clear()}
  KIND.forEach((K,v)=>{const rnd=S(91+v*37),P=[],N=[],A=[];
   // w: how readily snow sits here, how open to the sky, needle tint (0 = bark)
   const tri=(a,b,c,n,wa,wb,wc)=>{P.push(...a,...b,...c);for(let i=0;i<3;i++)N.push(...n);A.push(...wa,1,...wb,1,...wc,1)};
   const tr=[.013,.004];for(let k=0;k<6;k++){const a=k*1.047,b=a+1.047,p=(q,y,r)=>[Math.cos(q)*r,y,Math.sin(q)*r],n=[Math.cos(a+.5),0,Math.sin(a+.5)],w=K.fat?[1,.6,.5]:[0,.5,0];tri(p(a,-.03,tr[0]),p(b,-.03,tr[0]),p(a,.95,.002),n,w,w,w);tri(p(b,-.03,tr[0]),p(b,.95,.002),p(a,.95,.002),n,w,w,w)}
   if(K.asp){P.length=N.length=A.length=0;const seg=(a,b,ra,rb,tint,sn)=>{for(let k=0;k<3;k++){const q=k*2.094,u=q+2.094,o=(p,v,r)=>[p[0]+Math.cos(v)*r,p[1],p[2]+Math.sin(v)*r],n=[Math.cos(q+1.05),.25,Math.sin(q+1.05)],w=[sn,.8,tint];tri(o(a,q,ra),o(a,u,ra),o(b,q,rb),n,w,w,w);tri(o(a,u,ra),o(b,u,rb),o(b,q,rb),n,w,w,w)}};
    const X=(rnd()-.5)*.06,Z=(rnd()-.5)*.06,at=y=>[X*y*y,y,Z*y*y];for(let i=0;i<6;i++)seg(at(i/6*.93-.03*!i),at((i+1)/6*.93),.012*(1-i/6.6),.012*(1-(i+1)/6.6),1,0);
    const lo=K.asp==1?.40:.24,nb=K.asp==1?30:36,Rm=K.asp==1?.15:.19;for(let i=0;i<nb;i++){const f=(i+rnd())/nb,y=lo+(.93-lo)*f,a=i*2.4+rnd(),L=Rm*(.55+.6*rnd())*(1-.62*f)*(f<.2?.7+1.5*f:1),up=.75+.7*rnd(),b=at(y),e=[b[0]+Math.cos(a)*L,Math.min(.995,y+L*up),b[2]+Math.sin(a)*L];seg(b,e,.0036,.0014,.6,.55*rnd());
     for(let k=0;k<11;k++){const u=.25+.75*rnd(),q=b.map((v,j)=>v+(e[j]-v)*u),a2=a+(rnd()-.5)*3.4,l=L*(.18+.5*rnd());seg(q,[q[0]+Math.cos(a2)*l,Math.min(1,q[1]+l*(.4+.9*rnd())),q[2]+Math.sin(a2)*l],.0015,.0007,.3,.6*rnd())}}}
   for(let t=0;t<(K.n||0);t++){const f=(t+rnd()*.6)/K.n,y=K.lo+(.975-K.lo)*f**.93,R=K.R*((1-f)**K.p)*(f<.12?.72+f*2.4:1)+.003,nb=Math.round(11-6*f);const o=rnd()*6.28;
    for(let k=0;k<nb;k++){if(rnd()<K.g*(1-f))continue;const a=o+(k+rnd()*.5)/nb*6.283,L=R*(.55+.68*rnd()),dr=K.dr*(.7+.6*rnd())*(1-.75*f)-.35*f,ca=Math.cos(a),sa=Math.sin(a),snow=K.fat?1:.35+.65*rnd(),tint=.35+.65*rnd(),yy=y+(rnd()-.5)*.03*(1-f);
     // the branch bends down, then its tip lifts; twigs hang off both sides
     const at=(u,s,d)=>{const h=yy-L*dr*(u*1.25-.45*u*u)-d;return[ca*L*u-sa*s,h,sa*L*u+ca*s]};const Q=7;
     for(let q=0;q<Q;q++){const u=(q+.4)/Q,wd=L*.44*Math.sin(Math.min(1,u*1.15+.18)*2.7)*(.7+.5*rnd())*(K.fat?1.35:1)+.004;
      for(const s of[-1,1]){const p0=at(u-.09,0,0),p1=at(u+.10,0,0),p2=at(Math.min(1.08,u+.16+.1*rnd()),s*wd,wd*(.25+.45*rnd())),n0=[ca*.55-sa*s*.35,.75,sa*.55+ca*s*.35],l=Math.hypot(...n0),n=n0.map(x=>x/l),o0=.22+.62*u,sn=K.fat?1:snow*(.55+.45*rnd());
       tri(p0,p1,p2,n,[sn,o0,tint],[sn,o0+.1,tint],[sn*.35,Math.min(1,o0+.28),tint]);
       // dark needles hanging under it
       const p3=at(u+.03,s*wd*.55,wd*.5+L*.10+.006),nn=[ca*.9,-.15,sa*.9];const ff=K.fat?.93:0;tri(p0,p2,p3,nn,[ff,o0*.5,tint*.8],[ff||.05,o0*.75+.1*ff,tint],[ff*.8,o0*.3,tint*.7])}}
     const tp=at(1.12,0,.002),t0=at(.86,-L*.07,0),t1=at(.86,L*.07,0);tri(t0,t1,tp,[ca*.6,.8,sa*.6],[snow,.85,tint],[snow,.85,tint],[snow*.5,1,tint])}}
   const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('w',new THREE.Float32BufferAttribute(A,4));const me=new THREE.Mesh(g,M0);sc.add(me);
   EL.forEach((e,i)=>{const q=e*Math.PI/180;cm.position.set(0,.5+4*Math.sin(q),4*Math.cos(q));cm.lookAt(0,.5,0);cm.updateMatrixWorld();cm.matrixWorldInverse.copy(cm.matrixWorld).invert();for(const[T1,m1]of[[at,M0],[nt,M1]]){me.material=m1;R3.setRenderTarget(cell);R3.autoClear=true;REN(sc,cm);T1.viewport.set(i*CW,v*CH,CW,CH);T1.scissor.set(i*CW,v*CH,CW,CH);T1.scissorTest=true;T1.texture.generateMipmaps=v==NV-1&&i==EL.length-1;R3.setRenderTarget(T1);R3.autoClear=false;REN(c2,cm)}});
   sc.remove(me);g.dispose()});
  M0.dispose();M1.dispose();cell.dispose();cp.material.dispose();cp.geometry.dispose();R3.autoClear=true;R3.setRenderTarget(null);R3.setClearColor(old,oa);mt3.uniforms.A.value=at.texture;mt3.uniforms.B.value=nt.texture}
 const REN=gl?R3.render.bind(R3):null;
 const quad=PIC?(()=>{const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);return g})():null;
 const mt3=PIC?new THREE.ShaderMaterial({alphaToCoverage:true,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.ZeroFactor,blendSrcAlpha:THREE.OneFactor,blendDstAlpha:THREE.OneFactor,side:THREE.DoubleSide,extensions:{derivatives:true},uniforms:{f:dark,o:cl,s:sd,A:{value:null},B:{value:null},d:mat.uniforms.d,wh:{value:new THREE.Vector2(1,1)},sn:SNOW,W:WOODS},
  vertexShader:`uniform float o;uniform vec3 s;uniform sampler2D d,W;uniform vec2 wh;uniform float sn;varying vec4 kd;varying vec3 kU;varying vec2 v;varying vec3 S;varying vec2 k;varying float lit,yy;varying vec3 G;
  float R(float a){return fract(sin(dot(instanceMatrix[3].xz,vec2(12.9,78.2))+a)*43758.5);}
  void main(){vec3 b=instanceMatrix[3].xyz;float h=instanceMatrix[1].y,r=R(0.),r2=R(1.7),r3=R(4.1);vec3 C=b+vec3(0.,.5*h,0.),V=normalize(cameraPosition-C),X=normalize(vec3(V.z,0.,-V.x)),U=cross(V,X);
  float e=degrees(asin(clamp(V.y,0.,1.)))+(r3-.5)*8.,i=e<7.?0.:e<21.?1.:e<36.?2.:e<53.?3.:e<73.?4.:5.;
  // kinds: 0 spruce and fir, 1 lodgepole, 2 aspen, 3 aspen and conifer mixed, 4 Douglas-fir, 5 limber or whitebark pine, 6 oak and tall shrubs
  vec4 g4=textureLod(W,vec2(b.x,b.z)/wh,0.);float K=floor(g4.r*255.+.5),ri=g4.g,r5=R(7.3);if(K==3.)K=r5<.5?2.:floor(g4.b*255.+.5);if(K==6.&&h>7.)K=2.;
  float t=h<6.?(r<.7?3.:1.):h<11.?(r<.25?3.:r<.6?2.:1.):(r<.42?0.:r<.8?1.:2.);if(K==1.&&r5<.85&&h>5.)t=4.;if(K==2.||K==6.)t=r<.6&&K==2.?5.:6.;if(K==4.)t=r<.6?2.:1.;if(K==5.)t=r<.8?7.:3.;
  float bare=t==5.||t==6.?1.:0.,gh=step(R(9.1)*.9+.05,ri)*(1.-bare)*step(.5,sn);if(gh>.5)t=8.;kd=vec4(bare,K==4.?1.:K==1.||K==5.?.6:0.,ri*step(.5,sn),K);
  float fl=r2<.5?-1.:1.;v=vec2((i+.5+.5*position.x*fl*.985)/6.,(t+.5+.49*position.y)/9.);float wd=(.88+.34*r2)*(h<6.?1.12:1.)*(K==6.?1.9:K==5.?clamp(9./h,.5,1.):1.)*(1.+.12*ri);
  vec3 p=C+X*position.x*.276*h*wd+U*position.y*.549*h;p.xz+=(vec2(r,r3)-.5)*.05*h*position.y;
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);vec4 q=projectionMatrix*viewMatrix*vec4(p+V*h*.13*(.5+.5*position.y),1.);gl_Position.z=q.z/q.w*gl_Position.w;
  kU=vec3(0.,U.y,V.y);S=vec3(dot(s,X)*fl,dot(s,U),dot(s,V));k=vec2(r,r2);yy=.5+.5*position.y;
  // in the mountain's shade, so is the tree: the light on the snow around it, smoothed over about 30 m
  vec3 g=textureLod(d,vec2(b.x/wh.x,1.-b.z/wh.y),5.).rgb;G=g;lit=smoothstep(.52,.80,g.r*.6+g.g*.4)*(1.-o);}`,
  fragmentShader:`uniform sampler2D A,B;uniform float f,o,sn;varying vec4 kd;varying vec3 kU;varying vec2 v;varying vec3 S;varying vec2 k;varying float lit,yy;varying vec3 G;
  void main(){vec4 a=texture2D(A,v);float w=fwidth(a.a),al=a.a;vec2 px=fwidth(v)*vec2(__AW__,__AH__);float far=clamp(log2(max(px.x,px.y)),0.,5.);al=mix(clamp((al*(1.+.30*min(far,3.))-.42)/max(w,.12)+.5,0.,1.),min(1.,al*2.3),smoothstep(1.8,3.2,far));if(kd.x>.5)al=min(1.,al*1.25);if(al<.08||yy>.935||yy<.015)discard;
  a.rgb/=max(a.a,.02);vec3 n=normalize(texture2D(B,v).rgb/max(a.a,.02)*2.-1.);float ao=a.g*.85+.22,L=clamp(dot(n,S)*.75+.25,0.,1.)*lit;
  float hv=clamp(yy*1.1,0.,1.),fz=smoothstep(2.2,4.2,far);ao*=mix(.72,1.05,hv);ao=mix(ao,.92,fz);L=mix(L,.42*lit,fz*.7);
  vec3 sky=vec3(.54,.62,.76)*(1.05+.35*o),sun=vec3(1.02,.93,.80)*1.35;
  vec3 g=mix(vec3(.115,.170,.135),vec3(.215,.285,.195),a.b)*(.78+.5*k.x);g=mix(g,g*vec3(1.10,1.06,.88),kd.y);g=mix(g,vec3(.20,.155,.13),step(a.b,.04));if(kd.x>.5){vec3 tw=mix(vec3(.40,.355,.33),vec3(.53,.485,.44),k.x);g=kd.w>5.5?tw*.8:mix(tw,vec3(.86,.84,.76),smoothstep(.5,.95,a.b));ao=mix(ao,.95,.7);}
  float wd=clamp((far-.6)/2.,0.,1.),sa=sn+.32*kd.z-.22*kd.x,q=smoothstep(1.02-sa-.18*wd,1.24-sa+.30*wd,a.r+.12*(k.y-.5));q=mix(q,q*(.7+.25*kd.z)+.10*sn*(1.-kd.x),fz);
  vec3 c=g*(sky*ao+sun*L*mix(ao,1.,.35));c=(1.-exp(-1.75*c))/.93;float up=clamp(dot(n,kU)*.6+.4,0.,1.);vec3 sw=mix(G*mix(.85,1.3,min(1.,ao)),vec3(1.,.985,.95),L*.8);vec3 rm=mix(G*vec3(.80,.87,.95)+.03,mix(G*1.15+vec3(.10,.11,.12),vec3(1.,.99,.96),L*.85),mix(clamp(a.g*1.7-.2,0.,1.)*mix(.65,1.,up),.7,fz));c=mix(c,mix(sw,min(rm,vec3(1.)),kd.z),q*.95);gl_FragColor=vec4(min(c,1.)*(1.-.35*f),al);}`.replace('__AW__',(CW*6).toFixed(1)).replace('__AH__',(CH*9).toFixed(1))}):null;
 // after the phone drops and restores the drawing context, the two pictures are drawn again
 if(PIC)R3.domElement.addEventListener('webglcontextrestored',()=>{if(cards){bake();ask()}});
 let g=null;async function load(){'''
r(" let g=null;async function load(){",IMP.lstrip('\n').replace('mt3.uniforms.A','mt3.uniforms.A'))
r("m.geometry=g;","m.geometry=PIC?quad:g;if(PIC)m.material=mt3;")
r("const B=new Map,C=250;","if(PIC){mt3.uniforms.wh.value.set(M.R.w,M.R.h);if(!cards)bake();const o=WOODS.value;WOODS.value=plain();if(o)o.dispose();img(M.m+'-woods.png').then(i=>{if(M!=me)return;const t=new THREE.Texture(i);t.flipY=false;t.generateMipmaps=false;t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;WOODS.value.dispose();WOODS.value=t;ask()}).catch(()=>{})}const B=new Map,C=250;")
# summer photos get bare branches
r("function cull(){dark.value=mat.uniforms.f.value;","function cull(){dark.value=mat.uniforms.f.value;SNOW.value=st.g?.3:.8;")
# the sky is drawn in the picture itself (same two colors as the page's), so tree edges against it stay clean
r("const mt=gl?new THREE.ShaderMaterial({uniforms:{f:dark","if(gl){const k=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({depthTest:false,depthWrite:false,vertexShader:'varying float y;void main(){y=uv.y;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying float y;void main(){gl_FragColor=vec4(mix(vec3(220.,236.,247.),vec3(127.,180.,224.),y)/255.,1.);}'}));k.frustumCulled=false;k.renderOrder=-9;scene.add(k)}\n const mt=gl?new THREE.ShaderMaterial({uniforms:{f:dark")
r("The snow ground is plain white with single trees where a laser scan from a plane found them, so it doesn’t","The snow ground is plain white with single trees where a laser scan from a plane found them. Their height is measured. Their kind comes from a national forest map and October satellite pictures. Their shape, the snow on them and the rime high on Steamboat and Jackson are drawn, the same all season. This ground doesn’t")
open(sys.argv[2],'w').write(s)
