# real.py <live index.html> <out> : the live page plus eight switches (window.REAL) for looking at and timing more realistic light. Stops if a spot it changes has moved
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]);t=t.replace(a,b)
# uniforms: rx = live sun everywhere, snow glow, computed sky, blowing snow sheets; tw = wind x, z, time, strength; iv = screen back to directions
sub("uniform vec4 lk,la;uniform vec2 ns,tz;","uniform vec4 lk,la,rx,tw;uniform vec2 ns,tz;")
sub("o.la={value:new THREE.Vector4};","o.la={value:new THREE.Vector4};o.rx={value:new THREE.Vector4};o.tw={value:new THREE.Vector4};")
# depth only, for the shade and air pass
sub("vec2 pv=vec2(pu.x,1.-pu.y);bool fine=po>0.","if(lk.w>.5){/*CD*/gl_FragColor=vec4(1.);return;}vec2 pv=vec2(pu.x,1.-pu.y);bool fine=po>0.")
sub("fragmentShader:mat.fragmentShader.replace(/\\/\\*C1","fragmentShader:mat.fragmentShader.replace('/*CD*/','if(texture2D(ct,pu).r<.03)discard;').replace(/\\/\\*C1")
# live sun everywhere on the half-meter squares, instead of the painted light
sub("nr=(1.-smoothstep(.35,1.1,fp))*smoothstep(.45,.68,N.y)*(1.-rkP)*sm;","nr=mix((1.-smoothstep(.35,1.1,fp))*smoothstep(.45,.68,N.y)*(1.-rkP),1.,rx.x)*sm;")
sub("nr*=(.35+.65*s)*smoothstep(0.,.03,ed);","nr*=mix(.35+.65*s,1.,rx.x)*smoothstep(0.,.03,ed);")
sub("N=normalize(N+vec3(g.x+g2.x*.6,0.,g.y+g2.y*.6)*.55*sn);","N=normalize(N+vec3(g.x+g2.x*.6,0.,g.y+g2.y*.6)*.55*sn*(1.+.5*rx.y));if(rx.y>0.){float k0=1.-smoothstep(.05,.20,fp);if(k0>0.){vec2 e=vec2(.05,0.),p=wp.xz;float a=rip(p);N=normalize(N+vec3(a-rip(p+e),0.,a-rip(p+e.yx))*.42*k0*sn*rx.y*smoothstep(.30,.80,vn(p*.045+7.)*.7+vn(p*.21)*.3));}}")
# the edge where snow meets rock, rounded between the half-meter dots instead of following their corners
sub("float r0=texture2D(ct,pu).r;if(lk.z>0.","float r0=ed3>0.?BC(ct,pu,vec2(1536.)):texture2D(ct,pu).r;if(lk.z>0.")
sub("uniform float c,k,f;varying vec2 u,pu;","uniform float c,k,f,ed3;varying vec2 u,pu;")
sub("o.tw={value:new THREE.Vector4};","o.tw={value:new THREE.Vector4};o.ed3={value:0};")
sub("r0+=(texture2D(sw,wp.xz*.21).b-.5)*.5+(texture2D(sw,wp.xz*.63).b-.5)*.3;","r0+=((texture2D(sw,wp.xz*.21).b-.5)*.5+(texture2D(sw,wp.xz*.63).b-.5)*.3)*(1.-.85*ed3*smoothstep(.9,2.2,length(vec2(length(dFdx(wp.y)*vec2(1.)),dFdy(wp.y)))/max(1e-4,length(fwidth(wp.xz)))));")
# snow glow: light that enters snow comes out again a little way off, so the edge of the shade is soft and bluish, and snow shines toward a low sun
sub("if(nr>0.)H=mix(H,LT(N,ao,s,rl),pe*lk.x*nr);NR=nr;}","if(nr>0.)H=mix(H,LT(N,ao,s,rl),pe*lk.x*nr);NR=nr;if(rx.y>0.&&Lw.x>0.){float sw1=(1.-rkP)*sm*pe*rx.y,dl=dot(N,Ld);vec3 W=max(vec3(0.),(dl+vec3(.10,.17,.30))/(1.+vec3(.10,.17,.30)))-max(dl,0.);H+=W*Lw*s*.55*sw1;ad+=Lw*s*sw1*.30*pow(max(0.,dot(-V,Ld)*.5+.5),6.)*pow(1.-max(dot(N0,V),0.),2.);}}")
# blowing snow in thin sheets over the ground, moving with the wind
sub("q=mix(q,q*q*(3.-2.*q),.22*lk.x*step(.9,k)*NR);","""if(rx.w>0.&&tw.w>0.){vec2 W=tw.xy,Q=vec2(dot(wp.xz,W),dot(wp.xz,vec2(-W.y,W.x)));float T=tw.z,a=vn(vec2(Q.x/70.-T*.30,Q.y/11.+sin(Q.x/160.)*1.2)),b=vn(vec2(Q.x/26.-T*.85,Q.y/3.6+a*2.)),g0=vn(vec2(Q.x/420.-T*.11,Q.y/260.)),px=length(fwidth(wp.xz));b=mix(b,.5,smoothstep(1.5,6.,px));float D=smoothstep(.42,.95,a*.62+b*.38)*smoothstep(.28,.75,g0)*tw.w;q=mix(q,mix(vec3(.80,.88,.97),vec3(1.),.6),min(.85,D*1.5)*rx.w*step(.9,k)*(1.-ma*.5));}
 if(rx.z>0.){q=mix(q,q*q*(3.-2.*q),.20*rx.z*step(.9,k));q=pow(q,vec3(1.02,1.0,.99));}q=mix(q,q*q*(3.-2.*q),.22*lk.x*step(.9,k)*NR);""")
sub(" float h3(vec3 p){"," float h2(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}\n float vn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1.,0.)),f.x),mix(h2(i+vec2(0.,1.)),h2(i+1.),f.x),f.y);}\n float rip(vec2 p){float w=vn(p*.42)*2.6;return vn(vec2(dot(p,vec2(.78,.62))*4.4+w,dot(p,vec2(-.62,.78))*1.05+w*.4));}\n vec4 cb(float v){vec4 n=vec4(1.,2.,3.,4.)-v,s=n*n*n;float x=s.x,y=s.y-4.*s.x,z=s.z-4.*s.y+6.*s.x;return vec4(x,y,z,6.-x-y-z)/6.;}\n float BC(sampler2D t,vec2 u,vec2 z){u=u*z-.5;vec2 f=fract(u);u-=f;vec4 X=cb(f.x),Y=cb(f.y),c=u.xxyy+vec2(-.5,1.5).xyxy,s=vec4(X.xz+X.yw,Y.xz+Y.yw),o=(c+vec4(X.yw,Y.yw)/s)/z.xxyy;float a=s.x/(s.x+s.y),b=s.z/(s.z+s.w);return mix(mix(texture2D(t,o.yw).r,texture2D(t,o.xw).r,a),mix(texture2D(t,o.yz).r,texture2D(t,o.xz).r,a),b);}\n float h3(vec3 p){")
sub("s=LIT[M.m]?.[h];LU.la.value.w=s?0:1;","s=RQ.at!=null&&!RQ.today?RQ.sun(RQ.at):LIT[M.m]?.[h];LU.la.value.w=s?0:1;")
sub("k=[M.m,M.lit,Math.round(T.x/sp)","k=[M.m,M.lit,RQ.today?'':RQ.at,Math.round(T.x/sp)")
# far haze takes the sky's color in that direction
sub("q=mix(q,mix(vec3(.72,.825,.925),vec3(.82,.845,.87),la.w),(1.-exp(-max(0.,1./gl_FragCoord.w-900.)/32000.))*la.x);","{vec3 hz=mix(vec3(.72,.825,.925),vec3(.82,.845,.87),la.w);float ex=32000.;if(rx.z>0.&&la.w<.5){float mu=max(0.,dot(normalize(wp-cameraPosition),normalize(Ld)));hz=mix(vec3(.62,.77,.92),vec3(1.,.92,.78),pow(mu,6.)*.6);ex=24000.;}q=mix(q,hz,(1.-exp(-max(0.,1./gl_FragCoord.w-900.)/ex))*la.x);}")
# the sky, worked out from the sun's place
sub("uniforms:{la:LU.la},fragmentShader:'uniform vec4 la;varying float y;void main(){","uniforms:{la:LU.la,rx:LU.rx,Ld:LU.Ld,iv:IV,cp:CP},fragmentShader:'uniform vec4 la,rx;uniform vec3 Ld,cp;uniform mat4 iv;uniform vec2 rz;varying float y;varying vec2 xy;void main(){if(rx.z>0.&&la.w<.5){vec4 p=iv*vec4(xy,1.,1.);vec3 d=normalize(p.xyz/p.w-cp),s=normalize(Ld);float u=max(d.y,0.),mu=max(dot(d,s),0.),lo=1.-smoothstep(.15,.6,s.y),e=1.-exp(-max(0.,d.y+.10)*3.2);vec3 c=mix(vec3(.70,.82,.93),vec3(.15,.38,.72),e);c+=mix(vec3(.20,.17,.10),vec3(.34,.22,.05),lo)*pow(mu,5.)*(1.-u*.5)+vec3(.30,.24,.12)*pow(mu,60.);c+=vec3(1.,.95,.85)*(pow(mu,900.)*.6+smoothstep(.99985,.99992,mu));gl_FragColor=vec4(min(c,vec3(1.)),1.);return;}")
sub("vertexShader:'varying float y;void main(){y=uv.y;gl_Position=vec4(position.xy,0.,1.);}',uniforms:{la:LU.la,","vertexShader:'varying float y;varying vec2 xy;void main(){y=uv.y;xy=position.xy;gl_Position=vec4(position.xy,0.,1.);}',uniforms:{la:LU.la,")
sub("const box=$('map');let RAW,","const IV={value:new THREE.Matrix4},CP={value:new THREE.Vector3},RQ={sun:h=>{const L=LIT[M.m],a=Math.min(14,Math.max(8,Math.floor(h))),u=h-a;return L[a].map((v,i)=>v*(1-u)+L[a+1][i]*u)},farther:0,sharp:0,today:0,at:null};const box=$('map');let RAW,")
# finer ground and 3D rock farther out
sub("MAX=small?4:(navigator.deviceMemory||8)<8?8:12,FAR=small?1500:2600,","MAX0=small?4:(navigator.deviceMemory||8)<8?8:12,FAR0=small?1500:2600,")
sub("const want=W.slice(0,MAX);","const MAX=RQ.farther?30:MAX0;const want=W.slice(0,MAX);")
sub("if(d>FAR)continue;","if(d>(RQ.farther?5200:FAR0))continue;")
sub("if(F.fm){if(q>reach*1.4||i>9)rough(F),TREES.seat(F);else{F.fm.visible=q<reach&&i<8;","const rc=RQ.farther?reach*2.4:reach,ma=RQ.farther?24:8,mc=RQ.farther?20:6;if(F.fm){if(q>rc*1.4||i>ma+1)rough(F),TREES.seat(F);else{F.fm.visible=q<(RQ.today?reach:rc)&&i<(RQ.today?8:ma);")
sub("const c=F.fm.visible&&q<reach*.75&&i<6;","const c=F.fm.visible&&q<(RQ.today?reach:rc)*.75&&i<(RQ.today?6:mc);")
sub("c?hour(F):i>7&&bald(F)","c?hour(F):i>mc+1&&bald(F)")
sub("else if(!f&&q<reach&&i<8)f=F,i1=i","else if(!f&&q<rc&&i<ma)f=F,i1=i")
sub("return{at,drop,open,paint,","return{again(){last=''},at,drop,open,paint,")
sub("if(busy2>(small?0:1))break;","if(busy2>(small?0:RQ.farther?3:1))break;")
# building a square rests only when it has worked 9 ms, not after every small step
sub("const rest=()=>new Promise(","let rst=0;const rest=()=>RQ.farther&&!moving()&&performance.now()-rst<9?Promise.resolve():new Promise(")
sub("setTimeout(t,80):requestAnimationFrame(()=>setTimeout(y));t()})","setTimeout(t,80):requestAnimationFrame(()=>setTimeout(()=>{rst=performance.now();y()}));t()})")
# drawn larger than the screen and shrunk
sub("const full=Math.min(devicePixelRatio,2),mv=moving()","const full=RQ.sharp?Math.min(devicePixelRatio*1.5,3):Math.min(devicePixelRatio,2),mv=moving()")
sub("TREES.cull();f(a,b)}}window.TREES=TREES;","TREES.cull();REAL.pre();f(a,b);REAL.post()}}window.TREES=TREES;"+r"""
// REAL: switches for the test. shade in creases and light shafts are worked out at half size from a depth picture, then laid over the finished picture
const REAL=(()=>{const names=['farther','sharp','edges','sun','ao','glow','sky','drift','shafts'],on={};names.forEach(k=>on[k]=0);if(!gl)return{pre(){},post(){},on,names,set(){}};
 let dt=null,at=null,W=0,H=0;const qs=new THREE.Scene,qm=new THREE.Mesh(new THREE.PlaneGeometry(2,2)),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);qm.frustumCulled=false;qs.add(qm);
 const V='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',U={d:{value:null},sh:LU.sh,s2:LU.s2,iv:IV,cp:CP,Ld:LU.Ld,Lw:LU.Lw,px:{value:new THREE.Vector2},pj:{value:new THREE.Vector4},ik:{value:new THREE.Vector2(1,0)},lo:{value:0},a:{value:null}};
 const COM='uniform sampler2D d;uniform vec4 pj;uniform vec2 px;varying vec2 v;float Z(float h){return pj.z/(h-pj.w);}vec3 P(vec2 u){float z=Z(texture2D(d,u).r);return vec3((u*2.-1.)*pj.xy*z,-z);}';
 const m1=new THREE.ShaderMaterial({depthTest:false,depthWrite:false,blending:THREE.NoBlending,uniforms:U,vertexShader:V,fragmentShader:COM+`uniform sampler2D sh;uniform mat4 s2,iv;uniform vec3 cp,Ld,Lw;uniform vec2 ik;uniform float lo;
  void main(){float h=texture2D(d,v).r,ao=1.,g=0.,ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
   if(ik.x>0.&&h<.9999999){vec3 p=P(v),l=P(v-vec2(px.x,0.)),r=P(v+vec2(px.x,0.)),b=P(v-vec2(0.,px.y)),t=P(v+vec2(0.,px.y));vec3 X=abs(l.z-p.z)<abs(r.z-p.z)?p-l:r-p,Y=abs(b.z-p.z)<abs(t.z-p.z)?p-b:t-p,n=normalize(cross(X,Y));float o=0.;
    for(int k=0;k<2;k++){float R=k==0?5.:32.,rs=R/(-p.z*2.),s=0.;rs=clamp(rs,px.y*3.,.12);float Rw=max(R,rs*-p.z*2.);for(int i=0;i<8;i++){float f=(float(i)+ig)/8.,an=f*15.7+ig*6.283+float(k);vec2 u=v+vec2(cos(an)*pj.y/pj.x,sin(an))*rs*(.12+.88*f);vec3 q=P(u)-p;float L=length(q);s+=max(0.,dot(q,n)/max(L,.01)-.10-.004*-p.z/Rw)*max(0.,1.-L*L/(Rw*Rw));}o+=s/8.*(k==0?1.5:1.3);}ao=max(.3,1.-o);}
   if(ik.y>0.&&Lw.x>0.){vec4 w=iv*vec4(v*2.-1.,1.,1.);vec3 r=normalize(w.xyz/w.w-cp);float D=h<.9999999?length(P(v)):9000.;D=min(D,9000.);float dn=0.;for(int i=0;i<24;i++){float f=(float(i)+ig)/24.;vec3 q=cp+r*D*f;vec3 c=(s2*vec4(q,1.)).xyz;float e=exp(-max(0.,q.y-lo)/700.),s=1.;if(all(lessThan(abs(c-.5),vec3(.49))))s=step(c.z,texture2D(sh,c.xy*.5+vec2(0.,.5)).r);g+=s*e;dn+=e;}float mu=dot(r,normalize(Ld)),ph=.18+1.3*pow(max(0.,mu*.5+.5),7.);g=g/24.*(1.-exp(-D/7000.))*ph;}
   gl_FragColor=vec4(ao,min(1.,g),0.,1.);}`});
 const m2=new THREE.ShaderMaterial({depthTest:false,depthWrite:false,transparent:true,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.SrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,uniforms:U,vertexShader:V,fragmentShader:COM+`uniform sampler2D a;uniform vec3 Lw;uniform vec2 ik;void main(){float z=Z(texture2D(d,v).r),w=0.;vec2 s=vec2(0.);for(int i=0;i<4;i++)for(int j=0;j<4;j++){vec2 u=v+(vec2(float(i),float(j))-1.5)*px;float k=1./(.02+abs(Z(texture2D(d,u).r)-z)/z);s+=texture2D(a,u).rg*k;w+=k;}s/=w;float g=s.y*.55*ik.y;gl_FragColor=vec4(Lw*vec3(.95,.97,1.02)*g,mix(1.,s.x,ik.x)*(1.-g*.75));}`});
 const size=()=>{const c=R3.domElement,w=Math.max(2,c.width>>1),h=Math.max(2,c.height>>1);if(dt&&W==w&&H==h)return;W=w;H=h;for(const q of[dt,at])if(q){q.depthTexture&&q.depthTexture.dispose();q.dispose()}dt=new THREE.WebGLRenderTarget(w,h,{minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});dt.depthTexture=new THREE.DepthTexture(w,h,THREE.UnsignedIntType);at=new THREE.WebGLRenderTarget(w,h,{depthBuffer:false,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter})};
 function pre(){IV.value.copy(cam.projectionMatrix).multiply(cam.matrixWorldInverse).invert();CP.value.setFromMatrixPosition(cam.matrixWorld);const F=window.FLOWV?FLOWV():null;LU.tw.value.set(F?F[0]:0,F?F[1]:1,performance.now()/1000%3600,F?F[2]:0)}
 function post(){if(!on.ao&&!(on.shafts&&LU.Lw.value.x>0)||!M)return;size();const hid=[],old=R3.getRenderTarget(),ac=R3.autoClear;scene.traverse(o=>{if(o!==scene&&o.visible&&(o.isPoints||o.renderOrder==-9||o.renderOrder==-1||o.userData.cab)){hid.push(o);o.visible=false}});LU.lk.value.w=1;R3.autoClear=true;R3.setRenderTarget(dt);RAW(scene,cam);LU.lk.value.w=0;hid.forEach(o=>o.visible=true);
  const e=cam.projectionMatrix.elements,n=cam.near,f=cam.far;U.d.value=dt.depthTexture;U.px.value.set(1/W,1/H);U.pj.value.set(1/e[0],1/e[5],-f*n/(f-n),f/(f-n));U.ik.value.set(on.ao,on.shafts);U.lo.value=M.lo;qm.material=m1;R3.setRenderTarget(at);RAW(qs,qc);U.a.value=at.texture;qm.material=m2;R3.setRenderTarget(old);R3.autoClear=false;RAW(qs,qc);R3.autoClear=ac}
 function set(o){Object.assign(on,o);Object.assign(RQ,{farther:on.farther,sharp:on.sharp});FINE.again();LU.ed3.value=on.edges;LU.rx.value.set(on.sun,on.glow,on.sky,on.drift);ask()}
 return{pre,post,on,names,set}})();window.REAL=REAL;window.TREES=TREES;""")
# the wind the plumes use, for the sheets
sub("ms.visible=false;scene.add(ms);\n let F=null,share=1","ms.visible=false;scene.add(ms);window.FLOWV=()=>{const W=blows();return on&&F&&W?[wx,wz,Math.min(1,Math.max(0,(W.v-9)/26))*mt.uniforms.o.value]:null};\n let F=null,share=1")
if '--dbg' in sys.argv:
    L=open('/root/w/scripts/compare6.py').read().split('\n');f=next(l for l in L if l.startswith('let fk=0;const fly='))
    sub("window.REAL=REAL;","window.REAL=REAL;window.DBG=s=>eval(s);{"+f.replace('%%','%').split('window.CMPF=')[0]+"window.CMPF=p=>fly(p)}")
open(sys.argv[2],'w',encoding='utf-8').write(t)
