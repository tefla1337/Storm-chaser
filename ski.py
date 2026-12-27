# ski.py <page from real.py> <out> : adds sharp run lines, sun for any date, measuring and skiing a line (tools.js)
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]);t=t.replace(a,b)
r("window.REAL=REAL;","window.REAL=REAL;\n"+open('/root/w/real/tools.js',encoding='utf-8').read())
r("/*CD*/gl_FragColor=vec4(1.);return;","/*CD*/gl_FragColor=lk.w>1.5?vec4(wp,1.):vec4(1.);return;")
r("RQ={sun:","RQ={lines:0,sun:")
# lines: not painted on the fine squares while the ribbons are on
r("if(rated){ln(m.paths,'#fff',26);","if(o&&RQ.lines){}else if(rated){ln(m.paths,'#fff',26);")
r("{const P=locals().filter(l=>l.P).map(l=>l.P);if(P.length)","{const P=o&&RQ.lines?[]:locals().filter(l=>l.P).map(l=>l.P);if(P.length)")
r("sel.flatMap(i=>[m.paths[i],...m.zs","sel.flatMap(i=>[...(o&&RQ.lines?[]:[m.paths[i]]),...m.zs")
r("CP.value.setFromMatrixPosition(cam.matrixWorld);","CP.value.setFromMatrixPosition(cam.matrixWorld);LINES.pre();")
# sun: its color and strength follow its height; trees and rock follow it too
r("Math.asin(s[1])<.2?LU.Lw.value.set(1.02,.80,.56):LU.Lw.value.set(1.06,.94,.77);","if(RQ.at!=null&&!RQ.today){const a=Math.asin(s[1]),u=Math.max(0,Math.min(1,(a-.02)/.33)),f=Math.max(.002,Math.min(1,(a+.005)/.05));LU.Lw.value.set((1.04+.02*u)*f,(.66+.28*u)*f,(.38+.39*u)*f)}else Math.asin(s[1])<.2?LU.Lw.value.set(1.02,.80,.56):LU.Lw.value.set(1.06,.94,.77);")
r("h=FINE.hr(F.lit.slice(4));if(U.h0==h)return;U.h0=h;const s=LIT[S.m]?.[h];","h=FINE.hr(F.lit.slice(4)),hk=RQ.at!=null&&!RQ.today?RQ.at:h;if(U.h0==hk)return;U.h0=hk;const s=hk==h?LIT[S.m]?.[h]:RQ.sun();")
r("if(h>=0){const q=LIT[M.m][h];sd.value","if(h>=0){const q=RQ.at!=null?RQ.sun():LIT[M.m][h];sd.value")
# the camera may stand on the snow while skiing
r("if(gl){if(inn(cam.position.x,cam.position.z)){","if(gl){if(!SKI.on&&inn(cam.position.x,cam.position.z)){")
r("FLOW.wake();R3.render(scene,cam)}else{let c=box","FLOW.wake();R3.render(scene,cam);AFTER()}else{let c=box")
r("dn=null;if(d>6)return;","dn=null;if(d>6)return;if(MEAS.on){MEAS.tap(p);return}")
r("return{again(){last=''},at,","return{again(){last=''},has:k=>list.has(k),steepq:k=>!!(S&&S.fine&&S.fine[k]),cliffq:k=>!!(S&&S.cliff&&S.cliff.includes(k)),at,")
# trees seen from the snow: they stand upright when you look up at them, and one right at your ski tips steps aside
r("float D=length(V);V/=D;vec3 X=normalize(vec3(V.z,0.,-V.x))","float D=length(V);V/=D;if(V.y<0.){V.y=0.;V=normalize(V+vec3(1e-5,0.,0.));}vec3 X=normalize(vec3(V.z,0.,-V.x))")
r("sh=clamp((min(F,1.)*1.12-rank)/.12,0.,1.);\n  // kinds","sh=clamp((min(F,1.)*1.12-rank)/.12,0.,1.);if(cameraPosition.y<b.y+h+1.)sh*=smoothstep(2.,4.,distance(cameraPosition.xz,b.xz));\n  // kinds")
r("async function load(m){const me=++busy,R=D[m];","async function load(m){SKI.shut();if(MEAS.on)MEAS.set(false);const me=++busy,R=D[m];")
r("'+','-'].includes(k)&&e.target==box){","'+','-'].includes(k)&&e.target==box&&!SKI.on){")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('ski ok')
