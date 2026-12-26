"""trees9.py <page in> <page out> <atlas json>: trees from the branch-by-branch models (models.py, bake.py, atlas.py). Goes on after speed.py or straight on the live page."""
import sys,json,re
t=open(sys.argv[1]).read();T=json.load(open(sys.argv[3]))
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(a[:70],t.count(a)); t=t.replace(a,b)
i=t.index(' // How a tree looks: nine trees');j=t.index(' // after the phone drops and restores the drawing context')
names=['rime1','rime2','load1','load2','dark1','dark2','young','lodge','aspen1','aspen2','white','krumm','shrub']
box=','.join('%.3f,%.3f,%.3f,%.3f'%tuple(b) for n in names for b in T[n])
new=''' // How a tree looks: thirteen winter trees (rimed firs, spruces with much or little snow, lodgepole, bare aspens, whitebark pine, treeline clumps, shrubs) were built branch by branch
 // after photos of these mountains and drawn beforehand from five heights. Each tree is one card that faces you. The pictures hold how much sky and how much low sun from four sides
 // reaches needles, snow and bark, all of it averaging correctly, so a tree keeps its brightness at any distance. Shape and snow are drawn, not measured. Without WebGL 2 the trees stay cones
 const PIC=gl&&R3.capabilities.isWebGL2,SNOW={value:.8},HILL={value:null},LOAD={value:.6},CAP={value:1},NEAR={value:2200},FLOOR={value:.35},WOODS={value:null},plain=()=>{const t=new THREE.DataTexture(new Uint8Array(4),1,1,THREE.RGBAFormat);t.needsUpdate=true;return t},AW=1920,AH=1536;
 // share of evergreens that carry much snow, judged from trip photos at each mountain
 const LOADS={steamboat:.92,altabird:.72,jackson:.68,winterpark:.74,snowmass:.46,highlands:.40,copper:.32,abasin:.20};
 const BOX=[__BOX__];
 // the two pictures hold four grey sheets each, decoded off the main thread where the browser can. One at a time, to spare a phone's memory. If the drawing context is lost on the way, the round fails and is tried again, so half of them can't stay blank
 let cards=null,ctx=0;const sheet=async u=>{try{const r=await fetch(u);if(!r.ok)throw 0;return await createImageBitmap(await r.blob())}catch(e){return img(u)}};
 async function bake(){const c0=ctx;if(!cards)cards=[0,1].map(()=>{const q=new THREE.WebGLRenderTarget(AW,AH,{format:THREE.RGBAFormat,depthBuffer:false});q.texture.minFilter=THREE.LinearMipmapLinearFilter;q.texture.generateMipmaps=true;return q});
    for(let i=0;i<2;i++){const g=await sheet('trees-'+'ab'[i]+'.webp');if(c0!=ctx)throw Error('drawing context lost');const t=new THREE.Texture(g);t.format=THREE.LuminanceFormat;t.flipY=false;t.generateMipmaps=false;t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;
   const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({depthTest:false,depthWrite:false,blending:THREE.NoBlending,uniforms:{t:{value:t},b:{value:i}},vertexShader:'varying vec2 v;void main(){v=vec2(uv.x,1.-uv.y);gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'uniform sampler2D t;uniform float b;varying vec2 v;void main(){vec2 h=v*.5;vec4 c=vec4(texture2D(t,h).r,texture2D(t,h+vec2(.5,0.)).r,texture2D(t,h+vec2(0.,.5)).r,texture2D(t,h+.5).r);c=max(vec4(0.),c-.008)*1.008;gl_FragColor=vec4(c.rgb*c.rgb,b>.5?c.a*c.a:c.a);}'})),s=new THREE.Scene;q.frustumCulled=false;s.add(q);
   const o=R3.getRenderTarget();R3.setRenderTarget(cards[i]);REN(s,cam);R3.setRenderTarget(o);t.dispose();q.material.dispose();q.geometry.dispose();if(g.close)g.close()}
  mt3.uniforms.A.value=cards[0].texture;mt3.uniforms.B.value=cards[1].texture;mt3.uniforms.on.value=1}
 // until the pictures are here nothing is drawn for a few seconds, then plain cones; a failed download is tried again five times, and at the next mountain
 let drawn=0,late=0,tries=0,going=0,again=0;const look=()=>{for(const q of G){const a=drawn||!late;q.m.geometry=a?quad:g;q.m.material=a?mt3:mt}ask()};
 async function pics(){clearTimeout(again);if(going||drawn)return;going=1;const w=setTimeout(()=>{late=1;look()},6000);try{await bake();drawn=1;late=tries=0}catch(e){late=1;if(tries<5)again=setTimeout(pics,3000*2**tries++)}clearTimeout(w);going=0;look()}
 const REN=gl?R3.render.bind(R3):null;
 const quad=PIC?(()=>{const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute([0,0,0,1,0,0,1,.4,0,.8,1,1,.2,1,1,0,.4,0],3));g.setIndex([0,1,2,0,2,5,5,2,3,5,3,4]);return g})():null;
 const mt3=PIC?new THREE.ShaderMaterial({alphaToCoverage:true,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.ZeroFactor,blendSrcAlpha:THREE.OneFactor,blendDstAlpha:THREE.OneFactor,side:THREE.DoubleSide,extensions:{derivatives:true},uniforms:{f:dark,o:cl,s:sd,A:{value:null},B:{value:null},on:{value:0},d:mat.uniforms.d,wh:{value:new THREE.Vector2(1,1)},sn:SNOW,ld:LOAD,W:WOODS,hs:HILL,cap:CAP,nr:NEAR,fl:FLOOR,bx:{value:BOX}},
  vertexShader:`uniform float o,sn,ld,cap,nr,fl,on;uniform vec3 s;uniform sampler2D d,W,hs;uniform vec2 wh;uniform vec4 bx[65];varying vec4 uv2;varying vec4 cA,cB;varying vec4 sw;varying vec3 am,su;varying vec4 kd;varying float mx;varying vec4 gd;varying float Qx,lo;
  float R(float a){return fract(sin(dot(instanceMatrix[3].xz,vec2(12.9,78.2))+a)*43758.5);}
  float el(int i){return i==0?0.:i==1?18.:i==2?36.:i==3?55.:78.;}
  // where view i of tree t sits in the big picture: left, top, width, height in shares of it
  vec4 cell(int t,int i){float y=i==0?0.:i==1?384.:i==2?768.:i==3?1088.:1344.,h=i<2?384.:i==2?320.:i==3?256.:192.,x=float(t>11?11:t)*160.;if(t>10+0&&t!=10){y*=.5;h*=.5;if(t==12)y+=768.;}return vec4(x/1920.,y/1536.,160./1920.,h/1536.);}
  void main(){vec3 b=instanceMatrix[3].xyz;float h=instanceMatrix[1].y,rank=instanceMatrix[0].w,r=R(0.),r2=R(1.7),r3=R(4.1),r5=R(7.3),r6=R(9.1);
  vec3 C=b+vec3(0.,.5*h,0.),V=cameraPosition-C;float D=length(V);V/=D;vec3 X=normalize(vec3(V.z,0.,-V.x)),U=cross(V,X);
  // farther off fewer trees are drawn: they shrink away one by one, and those left widen to keep the woods as thick
  float F=cap*clamp(nr/D,fl,1.),sh=clamp((min(F,1.)*1.12-rank)/.12,0.,1.);
  // kinds of place: 0 spruce and fir, 1 lodgepole, 2 aspen, 3 aspen and conifer mixed, 4 Douglas-fir, 5 limber or whitebark pine, 6 oak and tall shrubs
  vec4 g4=textureLod(W,vec2(b.x,b.z)/wh,0.);float K=floor(g4.r*255.+.5),ri=g4.g*step(.5,sn);if(K==3.)K=r5<.5?2.:floor(g4.b*255.+.5);if(K==6.&&h>7.)K=2.;
  float L=sn>.5?ld:0.;bool sno=R(2.9)<L,rim=ri>.26+.10*r6;int t=sno?(r<.55?2:3):(r<.55?4:5);if(h<9.)t=sno?3:5;if(h<5.5&&r2<.8)t=6;if(h<3.4&&r2<.45)t=11;
  if(K==1.&&r5<.8&&h>7.)t=7;if(K==2.)t=r<.55?8:9;if(K==6.)t=12;if(K==4.)t=sno?3:5;if(K==5.&&!rim)t=h<4.?11:r5<.7?10:sno?3:5;if(rim&&K!=2.&&K!=6.){t=K==5.?10:r<.6?0:1;if(h<4.)t=1;}
  bool bare=t==8||t==9||t==12;
  float e=clamp(degrees(asin(clamp(V.y,-1.,1.)))+(r3-.5)*5.,0.,78.);int i=e<18.?0:e<36.?1:e<55.?2:3;float e0=el(i),e1=el(i+1);mx=smoothstep(.25,.75,(e-e0)/(e1-e0));
  // the two nearest views, stretched to the true height angle, so one melts into the next
  float w=bare?.12:.10,q0=(cos(radians(e))+w*sin(radians(e)))/(cos(radians(e0))+w*sin(radians(e0))),q1=(cos(radians(e))+w*sin(radians(e)))/(cos(radians(e1))+w*sin(radians(e1)));
  vec4 b0=bx[t*5+i]*vec4(1.,1.,q0,q0),b1=bx[t*5+i+1]*vec4(1.,1.,q1,q1),bb=mx<=0.?b0:mx>=1.?b1:vec4(min(b0.x,b1.x),max(b0.y,b1.y),min(b0.z,b1.z),max(b0.w,b1.w));
  float tp=t<7&&e<50.?.18:0.;vec2 Q=vec2(mix(bb.x,bb.y,position.z>.5?step(.5,position.x)*(1.-2.*tp)+tp:position.x),mix(bb.z,bb.w,position.y));cA=cell(t,i);cB=cell(t,i+1);
  uv2=vec4((Q.x-b0.x)/(b0.y-b0.x),(b0.w-Q.y)/(b0.w-b0.z),(Q.x-b1.x)/(b1.y-b1.x),(b1.w-Q.y)/(b1.w-b1.z));bool m=r2<.5,m2=m;
  float wd=(.86+.34*R(5.7))*min(1.7,1.+.38*(1./clamp(F,.05,1.)-1.))*(t==12?1.25:t<10&&h<12.?1.+.25*(12.-max(h,4.))/8.:1.);float H=h*sh*on;gd=vec4(textureLod(d,vec2(b.x/wh.x,1.-b.z/wh.y),2.).rgb,(Q.y-bb.z)*h);Qx=Q.x/max(-bb.x,bb.y);vec3 hg=textureLod(hs,b.xz/wh,0.).rgb;vec2 gs=(hg.gb*255.-128.)/85.;gd.w=min(gd.w,Q.y*H+.02*h-.4-dot(gs,X.xz)*Q.x*(m2?-1.:1.)*wd*H/max(.35,U.y-dot(gs,U.xz)));
  if(m)Q.x=-Q.x;vec3 lean=vec3(r-.5,0.,r3-.5)*.05*Q.y,p=b+vec3(0.,.02*h,0.)+(X*Q.x*wd+U*Q.y+lean)*H;
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);vec4 q=projectionMatrix*viewMatrix*vec4(p+V*h*(.10+.05*max(0.,Q.y)),1.);gl_Position.z=q.z/q.w*gl_Position.w;
  // the sun splits between the four sides it was drawn from
  vec2 z=vec2(dot(s.xz,normalize(V.xz+1e-5)),dot(s.xz,X.xz));z/=max(length(z),1e-4);float rt=z.y>0.?z.y*z.y:0.,lt=z.y<0.?z.y*z.y:0.;if(m){float u=rt;rt=lt;lt=u;}sw=vec4(z.x>0.?z.x*z.x:0.,rt,z.x<0.?z.x*z.x:0.,lt);
  // in the mountain's shade, so is the tree: the light on the snow around it, smoothed over about 30 m
  vec3 g=textureLod(d,vec2(b.x/wh.x,1.-b.z/wh.y),5.).rgb;float gl=smoothstep(.45,.75,g.r*.6+g.g*.4),lit=hg.r*(1.-o);
  am=mix(vec3(.53,.71,1.06),vec3(.80,.87,.98),o)*mix(.92,1.12,lit)*(.93+.14*r);su=vec3(1.,.94,.84)*1.45*lit;kd=vec4(bare?1.:0.,r2,t==10?.45+.40*r3+(rim?.15+.45*smoothstep(.3,.8,ri):0.):t<2?min(1.,.42+.22*r3+.60*smoothstep(.26,.8,ri)):t==7?.10+.35*r3:sn>.5?mix(.3,1.,R(8.2)*.3+.7*ld):.12,min(1.,D/(h*60.)));lo=mix(1.,.25+.75*gl,1.-smoothstep(.15,.8,Q.y));}`,
  fragmentShader:`uniform sampler2D A,B;uniform float f,sn;varying vec4 uv2;varying vec4 cA,cB;varying vec4 sw;varying vec3 am,su;varying vec4 kd;varying float mx;varying vec4 gd;varying float Qx,lo;
  // one view of the tree: where to look and how blurred, then the shape first and the light only where there is tree
  vec3 at(vec4 c,vec2 u){vec2 z=vec2(1920.,1536.),dx=dFdx(u)*c.zw*z,dy=dFdy(u)*c.zw*z;float l=clamp(.5*log2(max(dot(dx,dx),dot(dy,dy)))-.25,0.,5.);vec2 m=.5*exp2(ceil(l))/z,q=clamp(c.xy+u*c.zw,c.xy+m,c.xy+c.zw-m);return vec3(q.x,1.-q.y,l);}
  float inn(vec2 u){return step(0.,u.x)*step(u.x,1.)*step(0.,u.y)*step(u.y,1.);}
  void main(){vec3 p0=at(cA,uv2.xy),p1=at(cB,uv2.zw);float w0=(1.-mx)*inn(uv2.xy),w1=mx*inn(uv2.zw);vec4 ga=vec4(0.),gb=vec4(0.);if(w0>0.)ga+=w0*textureLod(A,p0.xy,p0.z);if(w1>0.)ga+=w1*textureLod(A,p1.xy,p1.z);
  float a=ga.a,w=fwidth(a),al=mix(clamp((a-.45)/max(w,.25)+.5,0.,1.),a,smoothstep(.35,1.,kd.w));if(kd.x>.5)al=min(1.,a*mix(1.25,1.7,kd.w));if(al<.10)discard;
  if(w0>0.)gb+=w0*textureLod(B,p0.xy,p0.z);if(w1>0.)gb+=w1*textureLod(B,p1.xy,p1.z);
  float iv=1./max(a,.03);vec3 q=ga.rgb*vec3(1.3,1.15,1.)*iv;vec4 l=gb*iv;
  vec3 nc=mix(vec3(.036,.060,.034),vec3(.054,.072,.034),kd.y),sc=vec3(.90,.925,.96),kc=vec3(.42,.38,.325);
  l*=(q.r*.16+q.g*mix(.16,1.,min(1.,kd.z))+q.b*.6+1e-4)/(q.r*.16+q.g+q.b*.6+1e-4);float fr=max(0.,kd.z-1.)*q.r,mt=min(1.,kd.z);q.r+=(1.-mt)*q.g-fr;q.g=q.g*mt+fr;
  vec3 mxc=q.r*.16*nc/.060+q.g*sc+q.b*.6*kc/.36;float mw=q.r*.16+q.g+q.b*.6+1e-4;
  vec3 c=(q.r*nc*1.15+q.g*sc+q.b*kc)*am*(.45+.55*lo)+dot(l,sw)*(mxc/mw)*su*lo;
  c=c*(1.+.12*c)/(1.+.22*c*c);c=pow(min(c,vec3(1.)),vec3(.4545));if(kd.x<.5){float bs=gd.w-2.4*Qx*Qx+.3*sin(Qx*7.+kd.y*40.)+.22*sin(Qx*17.+kd.y*90.);c*=mix(.82,1.,smoothstep(0.,1.6,bs));al*=smoothstep(-.6,.3,bs);if(al<.10)discard;}gl_FragColor=vec4(c*(1.-.35*f),al);}`}):null;
'''.replace('__BOX__',box)
t=t[:i]+new+t[j:]
r("BOX=["," BOX=[".strip()) if False else None
r("if(cards){bake();ask()}","ctx++;drawn=tries=0;mt3.uniforms.on.value=0;pics()")
r("float r=fract(sin(dot(instanceMatrix[3].xz,vec2(12.9,78.2)))*43758.5);c=mix(vec3(.115","mat4 I=instanceMatrix;I[0].w=0.;float r=fract(sin(dot(instanceMatrix[3].xz,vec2(12.9,78.2)))*43758.5);c=mix(vec3(.115");r("modelViewMatrix*instanceMatrix*vec4(position,1.);}',fragmentShader:'uniform float f;varying vec3 c;","modelViewMatrix*I*vec4(position,1.);}',fragmentShader:'uniform float f;varying vec3 c;")
r("m.geometry=PIC?quad:g;if(PIC)m.material=mt3;","if(PIC&&(drawn||!late)){m.geometry=quad;m.material=mt3}")
r("if(!cards)bake();","LOAD.value=LOADS[M.m]??.6;tries=0;pics();")
r("q[o+15]=1}","q[o+15]=1;if(PIC)q[o+3]=(j+.5)/a.length}")
r("sd.value.set(...q)}","sd.value.set(...q);if(PIC)hill(q)}else if(PIC)hill(null)")
r(" function sun(){",""" // which ground the mountain itself keeps in shade at this hour, on a 40 m grid: treetops stand in the sun even where trees shade the snow below them
 let hk='';function hill(q){const k=M.m+(q||'');if(k==hk&&HILL.value)return;hk=k;const w=Math.ceil(M.R.w/40),h=Math.ceil(M.R.h/40),p=new Uint8Array(w*h*4);for(let j=0;j<h;j++)for(let i=0;i<w;i++){let s=1;if(q){const x=(i+.5)*M.R.w/w,z=(j+.5)*M.R.h/h,y=hBase(x,z)+12;for(let d=40;d<4000&&s>0;d*=1.12){const X=x+q[0]*d,Z=z+q[2]*d;if(X<0||Z<0||X>=M.R.w||Z>=M.R.h)break;s=Math.min(s,.5+(y+q[1]*d-hBase(X,Z))/(.06*d))}}const q4=(j*w+i)*4,x=(i+.5)*M.R.w/w,z=(j+.5)*M.R.h/h,c=v=>Math.max(0,Math.min(255,128+85*v));p[q4]=255*Math.max(0,Math.min(1,s));p[q4+1]=c((hBase(x+12,z)-hBase(x-12,z))/24);p[q4+2]=c((hBase(x,z+12)-hBase(x,z-12))/24)}
  const t=new THREE.DataTexture(p,w,h,THREE.RGBAFormat);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;if(HILL.value)HILL.value.dispose();HILL.value=t}
 function sun(){if(!M)return;""")
r("const near=small?900:2200;","const near=small?900:2200,lo=small?.16:.35;NEAR.value=near;FLOOR.value=lo;CAP.value=cap;")
r("const d=cam.position.distanceTo(q.c);q.m.count=Math.ceil(q.n*cap*Math.max(small?.16:.35,Math.min(1,near/d)))","const d=Math.max(1,cam.position.distanceTo(q.c)-(PIC?290:0));if(PIC)q.m.renderOrder=1+d*1e-6;q.m.count=Math.ceil(q.n*Math.min(1,(PIC?1.12:1)*cap*Math.max(lo,Math.min(1,near/d))))")
open(sys.argv[2],'w').write(t)
