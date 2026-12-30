# patch2.py <maps folder>: real branches instead of the twigs of patch.py, on index.html as patch.py left it
import sys
D=sys.argv[1];p=D+'/index.html';s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
# 1. the twigs go
r("Promise.all([BLD.load(me.m),LOCP])","Promise.all([BLD.load(me.m),BUSH.load(me.m)])")
r("const n=Q.length/6,tw=(small&&!ROCK.on?[]:LOC&&LOC[me.m]||[]).flatMap(l=>l.b||[]),raw=new Uint16Array((n+tw.length)*3);tw.forEach((b,i)=>raw.set(b.map(v=>Math.round(v*10)),(n+i)*3));","const n=Q.length/6,raw=new Uint16Array(n*3);")
r("if(few&&i<n*3&&raw[i+2]<60&&tall[fc(i)]||i<n*3&&raw[i+2]<30&&tw.some(b=>Math.abs(b[0]*10-raw[i])<12&&Math.abs(b[1]*10-raw[i+1])<12)||","if(few&&raw[i+2]<60&&tall[fc(i)]||raw[i+2]<30&&BUSH.hit(raw[i]/10,raw[i+1]/10)||")
r("if(PIC)q[o+3]=(j+.5)/a.length+(i<n*3?0:2)}","if(PIC)q[o+3]=(j+.5)/a.length}")
r("rank=mod(instanceMatrix[0].w,2.),r=R(0.)","rank=instanceMatrix[0].w,r=R(0.)")
r("if(h<4.)t=1;}if(instanceMatrix[0].w>1.5)t=r<.5?3:6;\n","if(h<4.)t=1;}\n")
r("a[i+13]=y-(a[i+3]>1.5?.05+.25*FINE.sn:.6+(off?0:FINE.sn*.8));n++","a[i+13]=y-.6-(off?0:FINE.sn*.8);n++")
r("*(instanceMatrix[0].w>1.5?2.1:1.);float H=h*sh*on;",";float H=h*sh*on;")
r("/max(.35,U.y-dot(gs,U.xz)));if(instanceMatrix[0].w>1.5)gd.w+=.32;\n","/max(.35,U.y-dot(gs,U.xz)));\n")
r("w=i<n*3?Math.max(1.1,h*.17):h*.35;cx+=x","w=Math.max(1.1,h*.17);cx+=x")
# 2. the branches
r("function seat(q,off){for(const{m,c}of G)","function seat(q,off){BUSH.seat(q,off);for(const{m,c}of G)")
r("BLD.key(),TREES.k()","BLD.key(),BUSH.n,TREES.k()")
r("if(gl){const f=R3.render.bind(R3);R3.render=(a,b)=>{",r"""// Bushes that carry a jump (make/look/bush): real branches, only at spots whose line in local.json names a file (b). a: where they stand, map meters; r: scanned bushes this close give way to them; h: heading of the caps, degrees;
// s: shoots, 9 numbers each (middle of the foot x, up, y; direction; length; how open to the sky; color), in thousandths; p: caps of snow, 7 each (middle, half sizes along, up, across; shape). They stand on the half-meter ground and are drawn only where that is
const BUSH=(()=>{const no={can:()=>false,load:()=>Promise.resolve(),seat(){},hit:()=>false,n:0};if(!gl||!R3.capabilities.isWebGL2)return no;let ms=null,A=null,mk='',tk=0,ready=Promise.resolve();const U=mat.uniforms;
 const mt=new THREE.ShaderMaterial({side:THREE.DoubleSide,extensions:{derivatives:true},uniforms:{d:U.d,f:U.f,ia:U.ia,ig:U.ig,ib:U.ib,bt:U.bt,bw:U.bw},vertexShader:'attribute vec3 n;attribute vec4 e;attribute float k;uniform float bw;uniform sampler2D bt;uniform vec4 ia;uniform vec3 ib[8];uniform vec2 ig;varying vec4 bcl,E;varying vec3 wp,N0;varying float K;vec3 bc(float b){b=clamp(b-ia.y,0.,ia.z);vec3 c=ib[0];for(int i=1;i<8;i++)if(float(i)<b+.5)c=ib[i];return c;}void main(){vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;N0=n;E=e;K=k;bcl=vec4(0.);if(bw>0.)bcl=vec4(bc(floor(textureLod(bt,(wp.xz/20.+.25)/ig,0.).r/ia.x)),bw*ia.w);gl_Position=projectionMatrix*viewMatrix*w;}',fragmentShader:'x'});
 // E: x meters along the shoot (below 0: snow), y -1 to 1 across it, z its length, w how open to the sky
 const FR=`uniform sampler2D d;uniform float f;varying vec4 bcl,E;varying vec3 N0;varying float K;
`+LGL+`void main(){vec3 N=normalize(N0),G=vec3(0.,1.,0.),q;float ao=E.w;bool sno=E.x<0.;if(sno)q=vec3(.985,.99,1.);else{float x=E.x/E.z,a=abs(E.y),t=fract((E.x-a*.018)/.014+K*7.),sp=step(fract(K*13.),.26);if(K<1.5&&a>(1.-smoothstep(.72,1.,x)*.8)*mix(1.,.42,t))discard;q=K>1.5?vec3(.34,.29,.24):mix(mix(vec3(.12,.16,.12),vec3(.22,.24,.15),K),vec3(.38,.37,.24),x*x*.45);q*=1.-.35*smoothstep(.5,.0,a);if(K<1.5)q=mix(q*(.70+.55*fract(K*29.)),vec3(.93,.95,.98),sp*.8*smoothstep(.75,.35,a+.25*t)*smoothstep(.95,.7,x)*smoothstep(.0,.3,x));}
 vec3 H=texture2D(d,vec2(wp.x/rz.x,1.-wp.z/rz.y),3.).rgb;float hl=smoothstep(.45,.75,H.r*.6+H.g*.4),nd=Lw.x>0.?max(dot(N,Ld),0.):.5;vec3 h=Lw.x>0.?mix(vec3(.52,.60,.73),vec3(1.,.97,.93),clamp(nd*1.25,0.,1.)*hl)*(.86+.14*N.y):vec3(.93,.96,1.)*(.74+.24*N.y);h*=ao;
 /*C1*/if(lk.x>0.){if(ac.x>.5)h=TM(LS(d,wp,N,N,IT(H),1.)*ao);else h=mix(h,LT(N,ao,Lw.x>0.?SH(wp,N):0.,1.),lk.x);}/*C2*/
 if(sno){h=mix(h,H*(.80+.24*N.y),.5);if(bcl.a>0.){q=mix(q,bcl.rgb,.9*bcl.a);h=mix(h,vec3(mix(dot(h,vec3(.3,.59,.11)),1.02,.30)),.82*bcl.a);}}q*=h;q*=1.-.35*f;q=mix(q,mix(vec3(.72,.825,.925),vec3(.82,.845,.87),la.w),(1.-exp(-max(0.,1./gl_FragCoord.w-900.)/32000.))*la.x);gl_FragColor=vec4(ac.x>.5?IT(max(q,vec3(0.))):min(q,vec3(1.)),1.);}`;
 Object.assign(mt.uniforms,LU);kin(mt,FR,1);mt.dark='void main(){gl_FragColor=vec4(1.);}';
 const nums=b=>{const s=atob(b),u=new Uint8Array(s.length);for(let i=0;i<u.length;i++)u[i]=s.charCodeAt(i);return new Int16Array(u.buffer)};
 function build(j){const P=[],N=[],E=[],K=[],I=[],S=nums(j.s),C=nums(j.p),V=(...a)=>new THREE.Vector3(...a);
  // a shoot is two crossed blades, cut to needles in the shader
  for(let o=0;o<S.length;o+=9){const p=V(S[o],S[o+1],S[o+2]).divideScalar(1e3),v=V(S[o+3],S[o+4],S[o+5]).divideScalar(1e3).normalize(),L=S[o+6]/1e3,ao=S[o+7]/1e3,k=S[o+8]/1e3,a=V(-v.z,0,v.x);if(a.lengthSq()<.01)a.set(1,0,0);a.normalize();const b=V().crossVectors(v,a),w=k>1.5?.006:.021,n=v.clone().multiplyScalar(.7).add(V(0,.6,0)).normalize();
   for(const c of[a,b]){const i=P.length/3;for(const[x,y]of[[0,-1],[0,1],[1,-1],[1,1]]){P.push(p.x+v.x*L*x+c.x*w*y,p.y+v.y*L*x+c.y*w*y,p.z+v.z*L*x+c.z*w*y);N.push(n.x,n.y,n.z);E.push(L*x,y,L,ao*(.75+.25*x));K.push(k)}I.push(i,i+1,i+2,i+1,i+3,i+2)}}
  // a cap is a lumpy round, flatter underneath
  const h=j.h*Math.PI/180,ch=Math.cos(h),sh=Math.sin(h);for(let o=0;o<C.length;o+=7){const NU=C[o+3]>150?26:10,NV=C[o+3]>150?14:6,i0=P.length/3,t=C[o+6]/1e3*40,at=(u,v)=>{const y=Math.cos(v),r=Math.sin(v),X=r*Math.cos(u),Z=r*Math.sin(u),m=1+.13*Math.sin(X*3.1+t)*Math.cos(Z*2.7+t*2)+.09*Math.sin(X*6.3-t+Z*5.1)+.06*Math.cos(y*7+t)+.05*Math.sin(X*11+y*6+t*3),a=X*m*C[o+3]/1e3,b=Z*m*C[o+5]/1e3;return[C[o]/1e3+a*ch-b*sh,C[o+1]/1e3+y*m*(y<0?.7:1)*C[o+4]/1e3,C[o+2]/1e3+a*sh+b*ch]};
   for(let q=0;q<=NV;q++)for(let i=0;i<=NU;i++){const u=i/NU*2*Math.PI,v=Math.max(.02,Math.min(3.12,q/NV*Math.PI)),p=at(u,v),a=at(u+.02,v),b=at(u,v+.02),n=V(a[0]-p[0],a[1]-p[1],a[2]-p[2]).cross(V(b[0]-p[0],b[1]-p[1],b[2]-p[2])).normalize();if(n.x*(p[0]-C[o]/1e3)+n.y*(p[1]-C[o+1]/1e3)+n.z*(p[2]-C[o+2]/1e3)<0)n.negate();P.push(...p);N.push(n.x,n.y,n.z);E.push(-1,0,0,.80+.20*Math.min(1,Math.max(0,n.y+.5)));K.push(0);if(q&&i){const k=i0+q*(NU+1)+i;I.push(k-NU-2,k-NU-1,k-1,k-NU-1,k,k-1)}}}
  const g=new THREE.BufferGeometry;for(const[k,a,c]of[['position',P,3],['n',N,3],['e',E,4],['k',K,1]])g.setAttribute(k,new THREE.Float32BufferAttribute(a,c));g.setIndex(I);return g}
 async function get(m){const t=++tk;await LOCP;const l=((LOC||{})[m]||[]).find(l=>l.b);if(!l||t!=tk||!B.can())return;const r=await fetch(l.b);if(!r.ok)throw 0;const j=await r.json();if(t!=tk)return;A=j;ms=new THREE.Mesh(build(j),mt);ms.visible=false;ms.frustumCulled=false;scene.add(ms);B.n++;FINE.seat();ask()}
 const B={n:0,can:()=>!matchMedia('(pointer:coarse)').matches||ROCK.on,load(m,again){if(m==mk&&!again)return ready;mk=m;if(ms){scene.remove(ms);ms.geometry.dispose()}ms=A=null;B.n++;return ready=get(m).catch(()=>{if(mk==m)mk=''})},hit:(x,z)=>!!A&&Math.hypot(x-A.a[0],z-A.a[1])<A.r,
  seat(q,off){if(!ms)return;const[x,z]=A.a;if(x<q.x||z<q.y||x>=q.x+q.w||z>=q.y+q.h)return;const y=!off&&q.fm?FINE.at(x,z):null,v=y!=null;if(v)ms.position.set(x,y,z);if(ms.visible!=v||v)B.n++;ms.visible=v;ms.updateMatrixWorld()}};
 return B})();
if(gl){const f=R3.render.bind(R3);R3.render=(a,b)=>{""")
# 3. close enough to see the branches
r("+(low()?2:25);","+(low()?1.4:25);")
r("Math.max(low()?8:20,q.radius)","Math.max(low()?4:20,q.radius)")
r("nr=low()?2:8","nr=low()?1:8")
# 4. a spot may look at something a step away from its pin
r("const[a,b,u,top]=l.s,C=new THREE.Vector3(x,Math.max(hAt(x,z),top||0),z)","const[a,b,u,top,X=x,Z=z]=l.s,C=new THREE.Vector3(X,Math.max(hAt(X,Z),top||0),Z)")
# 5. close in, the pin's name no longer lies over what it points at
r("for(const l of locals()){if(l.f&&(cl<l.f[0]||cl>l.f[1]))continue;const p=proj(l.x,l.y,.8);","for(const l of locals()){if(l.f&&(cl<l.f[0]||cl>l.f[1])||l.s&&CLO&&cl<30)continue;const p=proj(l.x,l.y,.8);")
# 6. phones with the 3D detail switched off keep the usual view of the spot, and get the branches when it is switched back on
r("CLO=l.s?{m:M.m,x:l.x,y:l.y}:null;if(l.s){","CLO=l.s&&BUSH.can()?{m:M.m,x:l.x,y:l.y}:null;if(CLO){")
r("$('rkO').onclick=()=>{r={};put(r);R.on=able;$('rkB').hidden=true;FINE.open()};","$('rkO').onclick=()=>{r={};put(r);R.on=able;$('rkB').hidden=true;FINE.open();if(M)BUSH.load(M.m,1)};")
open(p,'w').write(s);print('done')
