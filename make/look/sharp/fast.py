# fast.py <in> <out> : three versions of each ground and rock shader. dark: only what decides the outline, for shadow pictures. full: everything. Phones draw with a thin one while moving, without the close-up look
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:110]);t=t.replace(a,b)
i=t.index(" // phones never run the close-up look");j=t.index("\n",t.index("\n",i)+1)+1;assert "mat.fragmentShader=mat.fragmentShader.replace" in t[i:j] and j-i<500;t=t[:i]+t[j:]
sub("Object.assign(mat.uniforms,LU);\n","Object.assign(mat.uniforms,LU);kin(mat,mat.fragmentShader);\n")
sub("const VS2=gl?","const VS2=!gl?'':")if 0 else None
sub("let RAW,R3,scene,","const THIN=matchMedia('(pointer:coarse)').matches;const KIN=new Set;let INCH=false;\nlet RAW,R3,scene,")
# kin: remember the full and the outline-only text, and give the material the one it draws with. dress: put another version on everything in view for one picture (k = full, dark or 0 for its own)
i=t.index("const FINE=(()=>{")
t=t[:i]+r"""// what a phone draws with while moving: the text without the parts only the still picture needs, and without the snowfall bands while they are off. Unused parts cost an Apple chip as much as used ones
// (what is always 0 while moving is written as 0, so the compiler drops everything that hangs on it)
function thin(s,rock){if(!rock)s=s.replace(/\/\*C1\*\/[^]*\/\*C2\*\//,'');s=s.replace(/\b(lk\.[xyz]|la\.[xz]|ac\.x)\b/g,'0.');return INCH?s:s.replace('dot(iv,vec4(1.))','0.').replace('bcl.a>0.','false')}
function inch(v){if(!THIN||INCH==v)return;INCH=v;for(const m of KIN)if(m.inch!=v){m.inch=v;m.fragmentShader=thin(m.full,m.rock);m.needsUpdate=true}}
function kin(m,full,all){m.full=full;m.dark=all?full:full.replace(/vec2 pv=vec2\(pu\.x[^]*$/,(m.rock?'if(texture2D(ct,pu).r<.03)discard;':'')+'gl_FragColor=vec4(1.);}');if(THIN){if(!KIN.has(m)){KIN.add(m);m.addEventListener('dispose',()=>KIN.delete(m))}m.inch=INCH;m.fragmentShader=thin(full,m.rock)}else m.fragmentShader=full;return m}
function dress(k){scene.traverse(o=>{let m=o.material;if(!m||Array.isArray(m)||!o.isMesh)return;m=m.base||m;if(!m.full)return;if(!k||m.fragmentShader==m[k]){if(o.material!=m)o.material=m;return}const T=m.twins||(m.twins={},m.addEventListener('dispose',()=>{for(const q in m.twins)m.twins[q].dispose();m.twins=null}),m.twins);if(!T[k]){const u=m.uniforms;m.uniforms={};const q=T[k]=m.clone();q.uniforms=m.uniforms=u;q.fragmentShader=m[k];q.base=m}o.material=T[k]})}
"""+t[i:]
sub("N.uniforms={...mat.uniforms,pt:","kin(N,mat.full);N.uniforms={...mat.uniforms,pt:")
sub("cut.uniforms={...F.mat.uniforms,","kin(cut,mat.full);cut.uniforms={...F.mat.uniforms,")
sub("un.vertexShader=un.vertexShader.replace(","kin(un,mat.full);un.vertexShader=un.vertexShader.replace(")
sub("mt.uniforms=U;","mt.rock=1;kin(mt,mt.fragmentShader);mt.uniforms=U;")
# rock is made from the full text
sub("fragmentShader:mat.fragmentShader.replace(/\\/\\*C1","fragmentShader:mat.full.replace(/\\/\\*C1")
# trees, on phones only
sub("if(mt3)mt3.uniforms.la=LU.la;","if(mt3)mt3.uniforms.la=LU.la;if(mt3&&THIN)kin(mt3,mt3.fragmentShader,1);")
# bands on or off
sub("U.iv.value.set(...v);","U.iv.value.set(...v);inch(v.some(x=>x>0));")
# shadow pictures
sub("R3.clear();RAW(scene,cm);","R3.clear();dress('dark');RAW(scene,cm);dress(0);")
sub("R3.setRenderTarget(rt);R3.autoClear=false;R3.clear();[0,1,2].forEach(","R3.setRenderTarget(rt);R3.autoClear=false;R3.clear();dress('dark');[0,1,2].forEach(")
sub(" LU.sz.value.set(R[0]*2/N,"," dress(0);LU.sz.value.set(R[0]*2/N,")
# the still picture
sub("R3.autoClear=true;RAW(scene,cam);","R3.autoClear=true;dress('full');RAW(scene,cam);dress(0);")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('fast ok')
