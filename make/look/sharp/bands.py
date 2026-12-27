# bands.py <in> <out> : the expected-snow bands drawn from the smooth inches themselves, not from a 5 m picture of them. Edges are fine crisp lines at any zoom, the colors stay
# the key's colors in sun and shade, and the trees take the color of the band they stand in, so a forest no longer hides it. The inches and the bands are unchanged
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:110]);t=t.replace(a,b)
sub("w:{value:new THREE.Vector4()},z:{value:new THREE.Vector4()}},","w:{value:new THREE.Vector4()},z:{value:new THREE.Vector4()},iv:{value:new THREE.Vector4()},ia:{value:new THREE.Vector3(1,0,0)},ig:{value:new THREE.Vector2(1,1)},ib:{value:Array.from({length:8},()=>new THREE.Vector3)},bt:{value:null},bw:{value:0}},")
# ground
BC="uniform vec3 ia,ib[8];uniform vec2 ig;vec3 bc(float b){b=clamp(b-ia.y,0.,ia.z);vec3 c=ib[0];for(int i=1;i<8;i++)if(float(i)<b+.5)c=ib[i];return c;}vec2 bu(vec2 p){return(p/20.+.25)/ig;}"
sub("uniform float c,k,f;varying vec2 u,pu;varying float e,pe,vl;","uniform float c,k,f;uniform vec4 iv;"+BC+"varying vec2 u,pu;varying float e,pe,vl;")
sub("q=q*(1.-Z.a*g)+Z.rgb*g;","""q=q*(1.-Z.a*g)+Z.rgb*g;
 vec3 HB=H;float iw=dot(iv,vec4(1.)),il=0.;if(iw>0.){vec2 b2=bu(wp.xz);float y=(iv.x>0.?texture2D(l0,b2).r*iv.x:0.)+(iv.y>0.?texture2D(l1,b2).r*iv.y:0.)+(iv.z>0.?texture2D(l2,b2).r*iv.z:0.)+(iv.w>0.?texture2D(l3,b2).r*iv.w:0.);y/=iw*ia.x;
  float fw=max(fwidth(y),1e-5),b0=floor(y+.5),dy=y-b0,on=step(ia.y+.5,b0)*step(b0,ia.y+ia.z+.5);vec3 c1=bc(b0),c0=bc(b0-1.),bq=mix(c0,c1,smoothstep(-.6,.6,dy/fw));il=on*(1.-smoothstep(.8,1.8,abs(dy)/fw))*(1.-smoothstep(.10,.30,fw));
  bq*=1.-on*.16*exp(-abs(dy)/fw/7.)*(1.-smoothstep(.03,.10,fw));float o=iw*g;q=mix(q,bq,.90*o);float hl=dot(H,vec3(.3,.59,.11));HB=mix(H,vec3(mix(hl,1.02,.30)),.82*o);il*=o*.72;}""")
sub("q*=mix(vec3(1.),(f>0.?mix(H,pow(H,vec3(1.25))*1.03,f):H),k);","q*=mix(vec3(1.),(f>0.?mix(HB,pow(HB,vec3(1.25))*1.03,f):HB),k);q=mix(q,vec3(.05,.12,.18),il);")
# trees
sub("dark={value:","TB={iv:0},dark={value:")
sub("s3:LU.s3},\n  vertexShader:`uniform float o,sn,","s3:LU.s3,ia:mat.uniforms.ia,ig:mat.uniforms.ig,ib:mat.uniforms.ib,bt:mat.uniforms.bt,bw:mat.uniforms.bw},\n  vertexShader:`uniform float bw;uniform sampler2D bt;varying vec4 bcl;"+BC+"uniform float o,sn,")
sub("vec3 hg=textureLod(hs,b.xz/wh,0.).rgb;","bcl=vec4(0.);if(bw>0.)bcl=vec4(bc(floor(textureLod(bt,bu(b.xz),0.).r/ia.x)),bw);vec3 hg=textureLod(hs,b.xz/wh,0.).rgb;")
sub("fragmentShader:`uniform vec4 la;uniform sampler2D A,B;","fragmentShader:`varying vec4 bcl;uniform vec4 la;uniform sampler2D A,B;")
sub("c=pow(min(c,vec3(1.)),vec3(.4545));if(kd.x<.5)","c=pow(min(c,vec3(1.)),vec3(.4545));if(bcl.a>0.){float y=dot(c,vec3(.3,.59,.11));c=mix(c,bcl.rgb*min(1.,y*1.45+.06),bcl.a*.72);}if(kd.x<.5)")
t=t.replace("TB={iv:0},dark","dark")
# layers
sub("function layCv(k){if(k[0]=='i')return bandCv();","function layCv(k){if(k[0]=='i')return gl&&R3.capabilities.isWebGL2?bandTx():bandCv();")
sub("t=new THREE.CanvasTexture(c);t.premultiplyAlpha=true;t.minFilter=THREE.LinearFilter;t.generateMipmaps=false;","if(c.isTexture)t=c;else{t=new THREE.CanvasTexture(c);t.premultiplyAlpha=true;t.minFilter=THREE.LinearFilter;t.generateMipmaps=false}")
sub("w=[0,0,0,0],z=[0,0,0,0];SLOT","w=[0,0,0,0],z=[0,0,0,0],v=[0,0,0,0];U.bw.value=0;SLOT")
sub("if(e)(/^[wb]/.test(e[0])?w:z)[i]=e[1]});","if(e)(e[0][0]=='i'&&R3.capabilities.isWebGL2?v:/^[wb]/.test(e[0])?w:z)[i]=e[1];if(e&&e[0][0]=='i'&&U[q].value.use){if(!U.bw.value){U.bt.value=U[q].value;U.bt.value.use()}U.bw.value=Math.min(1,U.bw.value+e[1])}});if(!U.bw.value)U.bt.value=NONE;U.iv.value.set(...v);")
sub("// The picked resort's own areas\n","""// The same for the 3D map: the inches as numbers, and the drawing does the bands. Dry: nothing to draw
function bandTx(){const F=surface();if(!F||F.dry)return null;const T=F.grid,U=mat.uniforms,t=new THREE.DataTexture(Uint16Array.from(T.V,v=>THREE.DataUtils.toHalfFloat(v)),T.w,T.h,THREE.RedFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;t.use=()=>{U.ig.value.set(T.w,T.h);U.ia.value.set(F.s,F.a,F.bands.length-1);F.bands.slice(0,8).forEach((b,i)=>U.ib.value[i].set(...b.c.map(v=>v/255)))};return t}
// The picked resort's own areas
""")
sub("const F=M.sf={id,k,s,a,bands,at,","const F=M.sf={id,k,s,a,bands,at,grid:{V,w,h},")
# the inches written on the edges themselves, at most three on each edge in view
sub(' M.bb=[];R.bases.forEach(',''' if(SV.on){const S=surface();if(S&&!S.dry){const near=[];for(const[x,y,v]of cuts(S)){const p=proj(x,y);if(!p||p[0]<8||p[1]<8||p[0]>w-8||p[1]>h-8)continue;const t=v+String.fromCharCode(34),W=t.length*7.4,b=[p[0]-W/2-2,p[1]-8,p[0]+W/2+2,p[1]+8];if(near.some(q=>q[2]==v&&Math.hypot(q[0]-p[0],q[1]-p[1])<240)||near.filter(q=>q[2]==v).length>2||!free(b)||!seen(x,y))continue;near.push([p[0],p[1],v]);B.push(b);put(x,y,p,`<text x="${p[0]}" y="${p[1]+4.8}" font-size="13.5" font-weight="700" text-anchor="middle" fill="#fff" stroke="#0d2230" stroke-width="3.5" paint-order="stroke" stroke-linejoin="round">${t}</text>`)}}}'''+'\n M.bb=[];R.bases.forEach(')
sub("// The picked resort's own areas\n","""// Places along the band edges, spread out in a fixed order, for the inches written there: [x, y, inches]
function cuts(F){if(F.cu)return F.cu;const{V,w,h}=F.grid,s=F.s,by=new Map;for(let j=3;j<h-3;j++)for(let i=3;i<w-3;i++){const o=j*w+i,a=Math.floor(V[o]/s);for(const[d,x,y]of[[1,1,0],[w,0,1]]){const b=Math.floor(V[o+d]/s);if(a==b)continue;const e=Math.max(a,b),u=(e*s-V[o])/(V[o+d]-V[o]);if(!by.has(e))by.set(e,[]);by.get(e).push([(2*(i+x*u)+.5)*10,(2*(j+y*u)+.5)*10,e*s])}}
 const out=[];for(const L of by.values()){const n=Math.min(60,L.length);for(let k=0;k<n;k++)out.push(L[Math.floor(k*.6180339887%1*L.length)])}return F.cu=out}
// The picked resort's own areas
""")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('bands ok')
