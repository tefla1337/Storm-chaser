# still.py <index.html> <out> : when the view is held still, the picture is drawn many times over with the sun, the sky and the dots each moved a little, and averaged
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]);t=t.replace(a,b)
# --- shared: sk = direction of this picture's piece of sky (w: 1 while averaging), sc = its light (a: size of a shadow dot), s3 = its shadow picture, rz = size of the map, ac = 1 while averaging, seed, sharper pictures
sub("uniform vec4 lk,la;uniform vec2 ns,tz;varying vec3 wp;","uniform vec4 lk,la,sk,sc,ac;uniform mat4 s3;uniform vec2 ns,tz,rz;varying vec3 wp;\n vec3 IT(vec3 h){return -log(1.-.93*min(h,vec3(1.)))/1.55;}\n vec3 TM(vec3 h){return min((1.-exp(-1.55*h))/.93,vec3(1.));}")
sub(" float h3(vec3 p){",""" // one piece of sky at a time: does it reach this spot, or what does the snow in the way send back? dd = the wide light picture
 vec3 SKY(sampler2D dd,vec3 p,vec3 n,vec3 g){float c=dot(n,sk.xyz);if(c<=0.)return vec3(0.);vec3 L=sc.rgb,q=(s3*vec4(p+g*(sc.a*1.6+.1),1.)).xyz;if(in1(q)){float z=texture2D(sh,q.xy*.5+.5).r;if(z<q.z-1e-5){float t=(q.z-z)*13990.;vec2 h=p.xz+sk.xz*t;L=2.*IT(texture2D(dd,vec2(h.x/rz.x,1.-h.y/rz.y),2.).rgb)*mix(.42,.82,smoothstep(8.,60.,t));}}return L*c;}
 float SUN(vec3 p,vec3 g){vec3 c=(s0*vec4(p+g*(sz.x*1.6+.03),1.)).xyz;if(in1(c))return step(c.z-1e-5,texture2D(sh,c.xy*.5).r);c=(s1*vec4(p+g*(sz.y*1.6+.1),1.)).xyz;if(in1(c))return step(c.z-1e-5,texture2D(sh,c.xy*.5+vec2(.5,0.)).r);c=(s2*vec4(p+g*sz.z*1.6+vec3(0.,1.,0.),1.)).xyz;return in1(c)?step(c.z,texture2D(sh,c.xy*.5+vec2(0.,.5)).r):1.;}
 vec3 LS(sampler2D dd,vec3 p,vec3 n,vec3 g,vec3 near,float rl){vec3 E=(SKY(dd,p,n,g)+near*.75*(1.-n.y)*.5)*rl;if(Lw.x>0.)E+=Lw*max(dot(n,Ld),0.)*.96*SUN(p,g);return E;}
 float h3(vec3 p){""")
sub("o.la={value:new THREE.Vector4};","o.la={value:new THREE.Vector4};o.sk={value:new THREE.Vector4(0,1,0,0)};o.sc={value:new THREE.Vector4};o.ac={value:new THREE.Vector4};o.s3={value:new THREE.Matrix4};o.rz={value:new THREE.Vector2(1,1)};")
# --- ground
sub("if(nr>0.)H=mix(H,LT(N,ao,s,rl),pe*lk.x*nr);NR=nr;}","if(ac.x>.5){vec3 Hn=IT(H);H=mix(H,TM(LS(d,wp,N,N0,Hn,mix(1.,clamp(1.+mix(1.35,1.1,rkP)*d0*1.15+.28*(dot(N,Rd)-.45),.45,1.5)*min(1.1,ao),ac.w))),pe*lk.x);NR=pe;}else{if(nr>0.)H=mix(H,LT(N,ao,s,rl),pe*lk.x*nr);NR=nr;}}")
sub("float s=Lw.x>0.&&lk.x>0.&&nr+sn>0.?SH(wp,N0):0.;","float s=Lw.x>0.&&lk.x>0.&&nr+sn>0.?ac.x>.5?SUN(wp,N0):SH(wp,N0):0.;")
# the pictures laid on the ground can be read a step sharper, as many looks are averaged
sub("vec3 q1=texture2D(pt,pv).rgb,H1=texture2D(pd,pv).rgb;float m1=texture2D(pm,pv).a;","vec3 q1=texture2D(pt,pv,ac.z).rgb,H1=texture2D(pd,pv,ac.z).rgb;float m1=texture2D(pm,pv,ac.z).a;")
sub("vec4 T=texture2D(nt,(pu*(ns-1.)+.5)/ns);","vec4 T=texture2D(nt,(pu*(ns-1.)+.5)/ns,ac.z);")
sub("gl_FragColor=vec4(min(q,vec3(1.)),1.);}`});Object.assign(mat.uniforms,LU);","gl_FragColor=vec4(ac.x>.5?IT(max(q,vec3(0.))):min(q,vec3(1.)),1.);}`});Object.assign(mat.uniforms,LU);")
sub("g.y+g2.y*.6)*.55*sn);","g.y+g2.y*.6)*.55*sn*(ac.x>.5?1.-.85*smoothstep(.05,.22,fp):1.));")
# --- cliffs
sub("float s=Lw.x>0.?SH(wp,ng):0.;vec3 V=normalize(cameraPosition-wp);float rs=","if(ac.x>.5){H=TM(LS(d,wp,nn,ng,IT(H),mix(1.,clamp(1.+1.6*(dot(nn,rd)-dot(normalize(a2),rd)),.52,1.75),av.y*.8*ac.w))*mix(1.,.55+.45*av.x,.6));}else{float s=Lw.x>0.?SH(wp,ng):0.;vec3 V=normalize(cameraPosition-wp);float rs=")
sub("mix(1.,rs,lk.y)),lk.x);NR=1.;}}`)","mix(1.,rs,lk.y)),lk.x);}NR=1.;}}`)")
# --- sky, lifts, run lines, cones
sub("uniforms:{la:LU.la},fragmentShader:'uniform vec4 la;varying float y;void main(){","uniforms:{la:LU.la,ac:LU.ac},fragmentShader:'uniform vec4 la,ac;varying float y;void main(){")
INV="if(ac.x>.5)gl_FragColor.rgb=-log(1.-.93*min(gl_FragColor.rgb,vec3(1.)))/1.55;"
sub("gl_FragColor=vec4(mix(a,b,la.x),1.);}'","gl_FragColor=vec4(mix(a,b,la.x),1.);"+INV+"}'")
sub("la:LU.la,sl:{value:-1}","la:LU.la,ac:LU.ac,sl:{value:-1}")
sub("fragmentShader:'uniform vec4 la;varying float v,z;","fragmentShader:'uniform vec4 la,ac;varying float v,z;")
sub("(1.-exp(-z/17000.))*la.x*.6),1.);}'","(1.-exp(-z/17000.))*la.x*.6),1.);"+INV+"}'")
sub("uniforms:{R:{value:new THREE.Vector2(1,1)},pr:{value:1}},vertexShader:'attribute vec3 b,c;","uniforms:{R:{value:new THREE.Vector2(1,1)},pr:{value:1},ac:LU.ac},vertexShader:'attribute vec3 b,c;")
sub("fragmentShader:'varying float v,w,cs;varying vec3 k;varying float fd;void main(){","fragmentShader:'uniform vec4 ac;varying float v,w,cs;varying vec3 k;varying float fd;void main(){")
sub("*(1.-smoothstep(1.-1.6/w,1.,abs(v))));}'","*(1.-smoothstep(1.-1.6/w,1.,abs(v))));"+INV+"}'")
sub("uniforms:{f:dark,o:cl,s:sd},vertexShader:'uniform float o;","uniforms:{f:dark,o:cl,s:sd,ac:LU.ac},vertexShader:'uniform float o;")
sub("fragmentShader:'uniform float f;varying vec3 c;void main(){gl_FragColor=vec4(c*(1.-.35*f),1.);}'","fragmentShader:'uniform vec4 ac;uniform float f;varying vec3 c;void main(){gl_FragColor=vec4(c*(1.-.35*f),1.);"+INV+"}'")
# --- trees: which piece of sky and whether the sun reaches this part of the tree past the others, and see-through edges drawn by chance
sub("bx:{value:BOX}},\n","bx:{value:BOX},ac:LU.ac,sk:LU.sk,sc:LU.sc,Ld:LU.Ld,shp:LU.sh,s0:LU.s0,s1:LU.s1,s3:LU.s3},\n")
sub("varying vec4 gd;varying float Qx,lo;\n  float R(float a)","varying vec4 gd;varying float Qx,lo;varying vec4 wq;\n  float R(float a)")
sub("*H;\n  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);vec4 q=","*H;wq=vec4(p,h);\n  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);vec4 q=")
sub("varying vec4 gd;varying float Qx,lo;\n  // one view of the tree","""varying vec4 gd;varying float Qx,lo;varying vec4 wq;uniform vec4 ac,sk,sc;uniform vec3 Ld;uniform sampler2D shp;uniform mat4 s0,s1,s3;
  bool i1(vec3 c){return all(lessThan(abs(c-.5),vec3(.492)));}
  float vis(vec3 d,mat4 a,vec2 o){vec3 c=(a*vec4(wq.xyz+d*(.20*wq.w+1.2),1.)).xyz;return i1(c)?step(c.z,texture2D(shp,c.xy*.5+o).r):1.;}
  float vsun(){vec3 p=wq.xyz+Ld*(.20*wq.w+1.2),c=(s0*vec4(p,1.)).xyz;if(i1(c))return step(c.z,texture2D(shp,c.xy*.5).r);c=(s1*vec4(p,1.)).xyz;return i1(c)?step(c.z,texture2D(shp,c.xy*.5+vec2(.5,0.)).r):1.;}
  // one view of the tree""")
sub("vec3 c=(q.r*nc*1.15+q.g*sc+q.b*kc)*am*(.45+.55*lo)+dot(l,sw)*(mxc/mw)*su*lo;","float lq=lo;vec3 a2=am,u2=su;if(ac.x>.5){lq=mix(lo,1.,.75);a2*=mix(.46,1.16,vis(sk.xyz,s3,vec2(.5)));u2*=vsun();}vec3 c=(q.r*nc*1.15+q.g*SCC+q.b*kc)*a2*(.45+.55*lq)+dot(l,sw)*(mxc/mw)*u2*lq;")
sub("nc=mix(vec3(.036,.060,.034),vec3(.054,.072,.034),kd.y),sc=vec3(.90,.925,.96),","nc=mix(vec3(.036,.060,.034),vec3(.054,.072,.034),kd.y),SCC=vec3(.90,.925,.96),")
sub("q.r*.16*nc/.060+q.g*sc+q.b*.6*kc/.36","q.r*.16*nc/.060+q.g*SCC+q.b*.6*kc/.36")
sub("*la.x);gl_FragColor=vec4(c*(1.-.35*f),al);}`}):null;","*la.x);c*=1.-.35*f;if(ac.x>.5){if(al<fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+ac.y))discard;al=1.;c=-log(1.-.93*min(c,vec3(1.)))/1.55;}gl_FragColor=vec4(c,al);}`}):null;")
# --- shadow pictures: one quarter at a time, for any direction
sub(" // slopes and openness to the sky for one square, from the heights it is drawn with",""" // quarter q of the shadow picture (0 near, 1 around, 2 whole mountain, 3 sky), from direction L, a box 2r wide around c, moved by a part of a dot. wide: how far around trees are drawn
 function quad(q,L,r,c,jx,jy){LOOKS.rt;const cm=lc[Math.min(q,2)],x=q&1?N:0,y=q&2?N:0,k=2*r/N;cm.left=-r+jx*k;cm.right=r+jx*k;cm.bottom=-r+jy*k;cm.top=r+jy*k;cm.position.copy(c).addScaledVector(L,7000);cm.up.set(0,Math.abs(L.y)>.99?0:1,Math.abs(L.y)>.99?1:0);cm.lookAt(c);cm.updateMatrixWorld();cm.updateProjectionMatrix();
  rt.viewport.set(x,y,N,N);rt.scissor.set(x,y,N,N);rt.scissorTest=true;R3.setRenderTarget(rt);R3.clear();RAW(scene,cm);LU['s'+q].value.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(cm.projectionMatrix).multiply(cm.matrixWorldInverse);return k}
 const hide=()=>{const hid=[];scene.traverse(o=>{if(o!==scene&&o.visible&&(o.isPoints||o.renderOrder==-9||o.userData.cab||o.renderOrder==-1)){hid.push(o);o.visible=false}});return()=>hid.forEach(o=>o.visible=true)};
 // slopes and openness to the sky for one square, from the heights it is drawn with""")
sub("return{on,hang:1,low,pick,pre,","return{quad,hide,N,get rt(){if(!rt){rt=new THREE.WebGLRenderTarget(N*2,N*2,{format:THREE.RedFormat,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});rt.depthTexture=new THREE.DepthTexture(N*2,N*2,THREE.UnsignedIntType)}return rt},sunny:()=>LU.Lw.value.x>0,ready:()=>FINE.all.every(F=>F.mat.uniforms.nt.value&&F.ntk==!!F.fm),redo(){key=''},on,hang:1,low,pick,pre,")
sub("return{on,pick:()=>-1,pre(){}","return{on,N:0,pick:()=>-1,pre(){}")
sub("function pre(){if(!M||!M.R||!M.h)return;tint();","function pre(){if(!M||!M.R||!M.h)return;LU.rz.value.set(M.R.w,M.R.h);tint();")
# --- the page's drawing
sub("TREES.cull();LINES.pre();f(a,b)}}","TREES.cull();LINES.pre();if(!STILL.held()){f(a,b);STILL.changed()}}}")
sub("const k=()=>G.reduce((a,q)=>a+q.n,0)+","const k=()=>G.reduce((a,q)=>a+q.n,0)+'.'+late+(WOODS.value?'w'+WOODS.value.id+'.'+WOODS.value.version:'')+")
sub("window.LINES=LINES;window.TREES=TREES;",open('still.js',encoding='utf-8').read()+"window.LINES=LINES;window.TREES=TREES;")
# the color half of the shadow picture is never read, so it takes one byte a dot instead of four
sub("if(!rt){rt=new THREE.WebGLRenderTarget(N*2,N*2,{minFilter","if(!rt){rt=new THREE.WebGLRenderTarget(N*2,N*2,{format:THREE.RedFormat,minFilter")
# hollows and humps at the edge of a square: past the edge the slope goes on as it was, instead of flat, which had drawn a line between squares
sub("for(let i=-r;i<=r;i++)s+=a[o+Math.max(0,Math.min(w-1,i))];for(let i=0;i<w;i++){b[o+i]=s/(2*r+1);s+=a[o+Math.min(w-1,i+r+1)]-a[o+Math.max(0,i-r)]}","const q=i=>i<0?2*a[o]-a[o-i]:i>=w?2*a[o+w-1]-a[o+2*w-2-i]:a[o+i];for(let i=-r;i<=r;i++)s+=q(i);for(let i=0;i<w;i++){b[o+i]=s/(2*r+1);s+=q(i+r+1)-q(i-r)}")
sub("for(let j=-r;j<=r;j++)s+=b[Math.max(0,Math.min(h-1,j))*w+i];for(let j=0;j<h;j++){c[j*w+i]=s/(2*r+1);s+=b[Math.min(h-1,j+r+1)*w+i]-b[Math.max(0,j-r)*w+i]}","const q=j=>j<0?2*b[i]-b[i-j*w]:j>=h?2*b[(h-1)*w+i]-b[(2*h-2-j)*w+i]:b[j*w+i];for(let j=-r;j<=r;j++)s+=q(j);for(let j=0;j<h;j++){c[j*w+i]=s/(2*r+1);s+=q(j+r+1)-q(j-r)}")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('ok',len(t))
