# depthlive.py <page in> <page out>: snow depth buttons on the live storm maps, for every mountain listed in depths.json. Goes on before speed.py and trees9.py. Every edit must match exactly once
import sys
s=open(sys.argv[1],encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:100]);s=s.replace(a,b)
r("""<div><span class="lb">Trees</span>""","""<div id="dpb" hidden><span class="lb">Snow depth</span><div class="seg" id="dps"></div></div><div><span class="lb">Trees</span>""")
r("""<p id="mvs" class="m">""","""<p id="dpn" class="m" role="status" hidden></p><p id="mvs" class="m">""")
# Other depths live in <map>-<folder>/ and carry three hours of light and the cloudy one, so the others use the nearest
r("const name=(q,x)=>`${S.m}-t${q.i}_${q.j}-${x}`;","""// Snow depths: depths.json says which mountains have more than the usual one. The others sit in a folder each, with light for 10, 12, 15 and cloudy, so the hours between use the nearest
 let DJ=null;const DP={},dir=m=>DP[m]?m+'-'+DP[m]+'/':'',LN={8:10,9:10,11:12,13:12,14:15};
 const name=(q,x)=>`${dir(S.m)}${S.m}-t${q.i}_${q.j}-${DP[S.m]?x.replace(/^lit-(\\d+)/,(a,h)=>'lit-'+(LN[h]||h)):x}`;
 async function depths(m){if(!DJ)DJ=await fetch('depths.json',{signal:AbortSignal.timeout?.(5000)}).then(r=>r.ok?r.json():null).catch(()=>null);const q=M&&M.m==m&&DJ&&DJ[m];$('dpb').hidden=$('dpn').hidden=!q;if(!q)return;const B=$('dps');if(B.dataset.m==m)return;B.dataset.m=m;const now=DP[m]||'',c=q.d.find(d=>d[0]==now)||q.d[0];
  B.replaceChildren(...q.d.map(d=>{const b=document.createElement('button');b.textContent=d[1];b.setAttribute('aria-pressed',d==c);b.onclick=()=>{if((DP[m]||'')==d[0]||!M||M.m!=m)return;DP[m]=d[0];[...B.children].forEach(e=>e.setAttribute('aria-pressed',e==b));$('dpn').textContent=d[2]+' '+q.at;open()};return b}));$('dpn').textContent=c[2]+' '+q.at}""")
r("await fetch(m+'-tiles.json')","await fetch(dir(m)+m+'-tiles.json')");r("await fetch(m+'-fine.json')","await fetch(dir(m)+m+'-fine.json')")
r("async function open(){drop();if(!gl)return;const m=M.m,n=seq,","async function open(){drop();if(!gl)return;const m=M.m,n=seq;await depths(m);if(n!=seq||!M||M.m!=m)return;const ")
# trees go back to the wide ground first, or they float where the new depth's squares have not loaded
r("for(const F of L.values())free(F,1);L.clear()","for(const F of L.values()){if(M)TREES.seat(F,1);free(F,1)}L.clear()")
r("$('fineG').textContent='","$('fineG').textContent=DJ&&DJ[m]?DJ[m].how:'")
r('wind-loaded, which fits west and northwest wind. No measured depths yet.','wind-loaded, which fits west and northwest wind. No measured wind loading yet.')
open(sys.argv[2],'w',encoding='utf-8').write(s)
