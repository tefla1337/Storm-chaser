# test copy of the storm map page: Copper only, new light, trees and photo. FLOW block untouched.
import re,json,shutil
S='/root/w/sm/maps/';O='/root/w/tc/';s=open(S+'index.html').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
r("fetch('../data/storm.json',{cache:'no-cache'})","fetch('storm.json')");r("if(q.maps&&age>-36e5&&age<14*36e5)FS=q","if(q.maps)FS=q")
# moving wind: a dusk-blue tint that keeps sun and shade, in place of flat slate
r("q=mix(q,mix(vec3(.24,.27,.32),vec3(.54,.57,.62),dot(q,vec3(.3,.6,.1))),f*g*k);","q*=mix(vec3(1.),vec3(.57,.60,.64),f*g*k);")
# light by the hour: the texture is swapped when the hour on show changes
r("float H=texture2D(d,u).r;","vec3 H=texture2D(d,u).rgb;")
r("mix(H,pow(H,1.5)*1.12,f)","mix(H,pow(H,vec3(1.25))*1.03,f)")
r("q*=mix(1.,mix(H,","q*=mix(vec3(1.),mix(H,")
r("img(m+'-shade.jpg')","img(m+'-'+litNow()+'.jpg')")
r("const Q=new THREE.Texture(sh);Q.format=THREE.RGBFormat;Q.anisotropy=T.anisotropy;Q.needsUpdate=true;mat.uniforms.d.value=Q}","M.lit=litNow();mat.uniforms.d.value=litTex(sh);TREES.load()}")
r("async function load(m){","""// Light pictures: lit-8 to lit-15 are the sun at that clock hour on Dec 24, lit-cloud is an overcast day
const litNow=()=>{const x=X&&HX>=0&&X.col[HX];if(!X||!x)return st.sk==0&&X&&X.light[0]=='flat'?'lit-cloud':'lit-10';const h=(16+HX)%24;return st.sk==0&&lit(x)==0?'lit-cloud':h<8?'lit-8':h>15?'lit-15':'lit-'+h};
const litTex=i=>{const Q=new THREE.Texture(i);Q.format=THREE.RGBFormat;Q.anisotropy=Math.min(8,R3.capabilities.getMaxAnisotropy());Q.needsUpdate=true;return Q};
let lq=0;async function relight(){if(!gl||!M||!M.lit)return;const k=litNow(),m=M;if(k==M.lit)return;const n=++lq;const i=await img(m.m+'-'+k+'.jpg').catch(()=>null);if(n!=lq||M!=m||!i)return;M.lit=k;mat.uniforms.d.value.dispose();mat.uniforms.d.value=litTex(i);TREES.sun();ask()}
// Trees from the laser scan: groups of about 250 m, thinned and widened with distance so a phone can keep up
const TREES=(()=>{let G=[],raw=null;const small=matchMedia('(pointer:coarse)').matches,dark={value:0},cl={value:0},sd={value:new THREE.Vector3(.4,.4,.8)};
 const mt=gl?new THREE.ShaderMaterial({uniforms:{f:dark,o:cl,s:sd},vertexShader:'uniform float o;uniform vec3 s;varying vec3 c;void main(){vec3 n=normalize(vec3(normal.x,.35,normal.z));float l=clamp(dot(n,s),0.,1.)*(1.-o)+.4*o;float r=fract(sin(dot(instanceMatrix[3].xz,vec2(12.9,78.2)))*43758.5);c=mix(vec3(.115,.18,.165),vec3(.33,.43,.37),l)*(.85+.3*r);c=mix(c,vec3(.80,.86,.91),.20*position.y);gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}',fragmentShader:'uniform float f;varying vec3 c;void main(){gl_FragColor=vec4(c*(1.-.35*f),1.);}'}):null;
 async function load(){G.forEach(q=>scene.remove(q.m));G=[];if(!gl)return;const me=M;if(!raw)raw=new Uint16Array(await(await fetch(M.m+'-trees.bin')).arrayBuffer());if(M!=me)return;
  const B=new Map,C=250;for(let i=0;i<raw.length;i+=3){const k=(raw[i]/10/C|0)+','+(raw[i+1]/10/C|0);(B.get(k)||B.set(k,[]).get(k)).push(i)}
  const g=new THREE.ConeGeometry(1,1,small?5:6,1,true);g.translate(0,.5,0);const X4=new THREE.Matrix4;
  for(const a of B.values()){const m=new THREE.InstancedMesh(g,mt,a.length);let cx=0,cz=0;a.forEach((i,j)=>{const x=raw[i]/10,z=raw[i+1]/10,h=raw[i+2]/10,w=Math.max(1.1,h*.17);cx+=x;cz+=z;X4.makeScale(w,h,w);X4.setPosition(x,hAt(x,z)-.6,z);m.setMatrixAt(j,X4)});const c=new THREE.Vector3(cx/a.length,0,cz/a.length);c.y=hAt(c.x,c.z);
   m.geometry=g;m.frustumCulled=false;m.renderOrder=1;scene.add(m);G.push({m,c,n:a.length})}sun();ask()}
 const F=new THREE.Frustum,Z=new THREE.Matrix4,SP=new THREE.Sphere(new THREE.Vector3,230);
 function sun(){const k=M&&M.lit;cl.value=k=='lit-cloud'?1:0;const h=parseInt((k||'').slice(4));if(h>=0){const q=LIT[h];sd.value.set(...q)}}
 function cull(){dark.value=mat.uniforms.f.value;const on=st.t!==0;F.setFromProjectionMatrix(Z.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));const near=small?900:2200;for(const q of G){SP.center.copy(q.c);q.m.visible=on&&F.intersectsSphere(SP);if(q.m.visible){const d=cam.position.distanceTo(q.c);q.m.count=Math.ceil(q.n*Math.max(small?.16:.35,Math.min(1,near/d)))}}}
 return{load,cull,sun,get n(){return G.reduce((a,q)=>a+q.n,0)},get shown(){return G.reduce((a,q)=>a+(q.m.visible?q.m.count:0),0)}}})();
if(gl){const f=R3.render.bind(R3);R3.render=(a,b)=>{b.updateMatrixWorld();b.matrixWorldInverse.copy(b.matrixWorld).invert();TREES.cull();f(a,b)}}window.TREES=TREES;if(location.hostname==='localhost')window.DBG=f=>eval(f);
async function load(m){""")
r("function hourUI(){","function hourUI(){relight();")
r('M.mk.width=b.width>>1;M.mk.height=b.height>>1;','const cvk=matchMedia("(pointer:coarse)").matches?.65:1;M.mk.width=b.width*cvk>>1;M.mk.height=b.height*cvk>>1;')
r('M.cv.width=b.width;M.cv.height=b.height;','M.cv.width=b.width*cvk;M.cv.height=b.height*cvk;')
# a Trees switch beside Elevation lines
i=s.index('<div><span class="lb">Elevation lines</span>');s=s[:i]+'<div><span class="lb">Trees</span><div class="seg" id="trs"></div></div><div><span class="lb">Light on the snow</span><div class="seg" id="sks"></div></div>'+s[i:]
r("seg('ctr',['Off','On'],'l');","seg('ctr',['Off','On'],'l');if(st.t==null)st.t=1;$('trs').innerHTML=['Off','On'].map((x,i)=>`<button aria-pressed=\"${st.t==i}\">${x}</button>`).join('');[...$('trs').children].forEach((b,i)=>b.onclick=()=>{st.t=i;[...$('trs').children].forEach((c,j)=>c.setAttribute('aria-pressed',i==j));keep();ask()});if(st.sk==null)st.sk=1;$('sks').innerHTML=['As forecast','Clear day'].map((x,i)=>`<button aria-pressed=\"${st.sk==i}\">${x}</button>`).join('');[...$('sks').children].forEach((b,i)=>b.onclick=()=>{st.sk=i;[...$('sks').children].forEach((c,j)=>c.setAttribute('aria-pressed',i==j));keep();relight()});")
r("d:4,s:1,c:0,g:0,l:1,v:1,","d:4,s:1,c:0,g:0,l:0,v:1,t:1,sk:1,")
s=s.replace('localStorage.wind6','localStorage.wind6test')
L={}
exec(open('/root/w/src/lit.py').read().split('def sun(h):')[0].split('gy,gx')[0].split("z=nd")[0]) if 0 else None
import math
def sun(h):
    d=math.radians(-23.41);la=math.radians(39.48);ha=math.radians((h-(12+(106.15-105)/15+.005))*15);q=math.sin(la)*math.sin(d)+math.cos(la)*math.cos(d)*math.cos(ha);al=math.asin(q);az=math.atan2(-math.cos(d)*math.sin(ha),math.cos(la)*math.sin(d)-math.sin(la)*math.cos(d)*math.cos(ha));return[round(math.sin(az)*math.cos(al),3),round(math.sin(al),3),round(-math.cos(az)*math.cos(al),3)]
r("const litNow=","const LIT="+json.dumps({h:sun(h+.5) for h in range(8,16)})+";const litNow=")
r('<div id="wf" hidden>','<p style="background:#ffd400;color:#13211d;padding:8px 12px;border-radius:8px;margin:0 0 10px"><b>Test copy of Copper.</b> New light, trees and photo. The forecast is frozen at the 18z 12/24 run, so don’t plan a day from this page. It opens in clear-day light; the switch for that is under the map.</p><div id="wf" hidden>')
s=re.sub(r'<title>[^<]*</title>','<title>Copper test copy, sharper look</title><meta name="claude:search" content="3D ski map of Copper Mountain with realistic snow light by the hour, individual trees and an aerial photo. Spin, zoom and slide through the day. An experimental test page with a frozen forecast.">',s,count=1)
s=re.sub(r'<a [^>]*href="\.\./[^>]*>.*?</a>','',s)
open(O+'index.html','w').write(s)
d=json.load(open(S+'data.json'));json.dump({'copper':d['copper']},open(O+'data.json','w'),separators=(',',':'))
for f in('copper-h.png','copper-wind.png','copper-sun.png','copper-flow.png','three.min.js','status.json','m1.jpg','m2.jpg','m3.jpg','m4.jpg','m5.jpg','m6.jpg','barlow-400.woff2','barlow-500.woff2','barlow-600.woff2','barlow-700.woff2'):
    try:shutil.copy(S+f,O+f)
    except FileNotFoundError as e:print(e)
