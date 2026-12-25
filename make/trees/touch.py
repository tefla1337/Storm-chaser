# touch.py <page in> <page out>: smoother zoom and pan on phones. Starts from storm-maps 75220fa's page; every edit must match exactly once
import sys
s=open(sys.argv[1],encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
# 1. how close: one limit, which never pushes the view the wrong way
r("q.radius=Math.min(16000,Math.max(FINE.list?80:200,q.radius));","q.radius=Math.min(16000,Math.max(20,q.radius));")
r("f=Math.min(16000/r,Math.max(200/r,f));","f=Math.min(Math.max(1,16000/r),Math.max(Math.min(1,(FINE.list?PHONE?120:80:200)/r),f));")
r("if(cam.position.y<f)cam.position.y=f}","if(cam.position.y<f){ctl.target.y+=f-cam.position.y;cam.position.y=f}}")
# 2. fingers on the map: heavy work waits, and the picture is drawn a little coarser
r("const box=$('map');let R3,","""// On a phone, while fingers move the map (and a quarter second after), finer squares wait and the picture is drawn a little coarser, so it keeps up
let HAND=0,MOVED=-1e9,idle=0,pace=0,coarse=1.5;const PHONE=matchMedia('(pointer:coarse)').matches,moving=()=>PHONE&&performance.now()-MOVED<(HAND?3000:250),touched=n=>{HAND=n;MOVED=performance.now()},settle=()=>{if(!idle)idle=setTimeout(()=>{idle=0;moving()?settle():ask()},270)};
const box=$('map');let R3,""")
r("R3.render=(a,b)=>{b.updateMatrixWorld()","""R3.render=(a,b)=>{const full=Math.min(devicePixelRatio,2),mv=moving(),t=performance.now();if(mv){settle();requestAnimationFrame(n=>{const d=n-t;if(d<250){pace+=(d-pace)*.15;if(pace>38)coarse=1.1}})}const z=mv?Math.min(full,coarse):full;if(z!=R3.getPixelRatio()){FLOW.px(z/R3.getPixelRatio());R3.setPixelRatio(z)}b.updateMatrixWorld()""")
r("else{on.set(e.pointerId,p);if(on.size>2){on.clear();g=null;return}","else{on.set(e.pointerId,p);touched(on.size);if(on.size>2){on.clear();touched(0);g=null;return}")
r("const p=xy(e);on.set(e.pointerId,p);\n  if(g.m=='spin')","const p=xy(e);on.set(e.pointerId,p);if(e.pointerType!='mouse')touched(on.size);\n  if(g.m=='spin')")
r("const end=e=>{if(!on.delete(e.pointerId))return;","const end=e=>{if(!on.delete(e.pointerId))return;if(e.pointerType!='mouse'){touched(on.size);settle()}")
r("return{wake,load,has:","return{wake,load,px:k=>{mt.uniforms.x.value*=k},has:")
# 3. a square is built in small steps, a frame apart, and none is swapped while fingers are down
r("const name=(q,x)=>","const rest=()=>new Promise(y=>{const t=()=>moving()?setTimeout(t,80):requestAnimationFrame(()=>setTimeout(y));t()}),gnd=()=>st.g,kk=()=>st.g+','+(M&&M.bk),pic=u=>img(u).then(i=>i.decode?i.decode().then(()=>i,()=>i):i);\n const name=(q,x)=>")
r("await Promise.all([img(name(q,'h.png')),q.r?img(name(q,'rock.webp')):null,img(name(q,k0+'.webp'))]).catch(()=>null);if(n!=seq||M!=me)return;","await Promise.all([pic(name(q,'h.png')),q.r?pic(name(q,'rock.webp')):null,pic(name(q,k0+'.webp'))]).catch(()=>null),ok=async()=>{await rest();return n==seq&&M==me};if(!await ok())return;")
r("  let rk=null;if(g[1])","  if(!await ok())return;let rk=null;if(g[1])")
r("  const li=fit(g[2]),F={","  if(!await ok())return;const li=fit(g[2]);if(!await ok())return;const F={")
r("  await draw2(F);if(n!=seq||M!=me){free(F,1);return}","""  // drawn again if the ground or the run colors were switched meanwhile; its pictures go to the graphics chip one at a time
  let b;do{b=kk();await draw2(F,1);for(const k of['pd','pt','pm']){if(!await ok()){free(F,1);return}R3.initTexture(N.uniforms[k].value)}if(!await ok()){free(F,1);return}}while(b!==kk()||F.g!==gnd())""")
r("async function draw2(F){","async function draw2(F,slow){F.g=st.g;")
r("lines(x,0,0,rated,o);\n  const y=F.mk","lines(x,0,0,rated,o);if(slow){await rest();if(M!=me)return}\n  const y=F.mk")
r("if(!S||!M||!M.lit||!list.size)return;","if(!S||!M||!M.lit||!list.size)return;if(moving())return settle();")
r("if(busy2>1)break;","if(busy2>(small?0:1))break;")
r("const d=Math.hypot(F.x+F.w/2-t.x,F.y+F.h/2-t.z);if(d>g)","const d=(W.find(v=>v[1]==k)||[1e9])[0];if(d>g)")
r("if(f==null)break;free(","if(f==null||g<w[0]*1.2+60)break;free(")
r("  if(!st.g)F.ph=null;","  if(!st.g)F.ph=null;F.g=st.g;")
r(" function paint(){for(const F of L.values())draw2(F)}"," function paint(){for(const F of L.values())draw2(F)}\n // squares that were drawn for the other ground, after a quick switch there and back\n function stale(){for(const F of L.values())if(F.g!==st.g)draw2(F)}")
r("return{at,drop,open,paint,","return{at,drop,open,paint,stale,")
r("  mat.uniforms.c.value=st.l;mat.uniforms.k.value=g?.35:1;ask();","  FINE.stale();mat.uniforms.c.value=st.l;mat.uniforms.k.value=g?.35:1;ask();")
# 4. leaving a mountain with squares loaded: its trees go too, so they are not put back on the coarse ground (that failed, and the next mountain never came)
r("for(const F of L.values())free(F);L.clear();S=null;","for(const F of L.values())free(F,1);L.clear();S=null;")
# 5. the point the view turns around stays at least that limit away, or tilting flat and back would end much closer
r("addScaledVector(d,g.sub(cam.position).dot(d));}","addScaledVector(d,Math.max(FINE.list?PHONE?120:80:200,g.sub(cam.position).dot(d)));}")
open(sys.argv[2],'w',encoding='utf-8').write(s)
