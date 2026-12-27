# puts the buildings into a copy of the page: patch.py <index.html in> <out>
import sys
s=open(sys.argv[1]).read();bld=open('/home/user/w/bld.js').read()
# the live page keeps two things in M.lo, the lowest height and the list of name boxes, so the view buttons lost the camera whenever such a name was showing. The boxes get a name of their own here
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
r("localAt=p=>{const g=(M.lo||[]).find(","localAt=p=>{const g=(M.sp||[]).find(")
r("if(!h||!(M.lo||[]).length)return null;","if(!h||!(M.sp||[]).some(([,l])=>l.k!='bld'))return null;")
r(" M.lo=[];const cl="," M.sp=[];const cl=")
r("M.lo.push([b,l]);if(j)","M.sp.push([b,l]);if(j)")
r("M.lo.push([d,l]);","M.sp.push([d,l]);")
r("if(gl){const f=R3.render.bind(R3);R3.render=(a,b)=>",bld+"if(gl){const f=R3.render.bind(R3);R3.render=(a,b)=>")
r("if(!f||!f.ok||M!=me)return;const Q=new Uint8Array(await f.arrayBuffer());if(M!=me)return;","if(!f||!f.ok||M!=me)return;const Q=new Uint8Array(await f.arrayBuffer());if(M!=me)return;await Promise.race([BLD.load(me.m),new Promise(r=>setTimeout(r,4000))]);if(M!=me)return;")
r("if(few&&raw[i+2]<60&&tall[fc(i)])continue;const k=(raw[i]/2500|0)","if(few&&raw[i+2]<60&&tall[fc(i)]||BLD.hit(raw[i]/10,raw[i+1]/10))continue;const k=(raw[i]/2500|0)")
r("}TREES.load();FINE.open();","}BLD.load(m);TREES.load();FINE.open();")
r("SNOW.value=st.g?.3:.8;const on=st.t!==0;","SNOW.value=st.g?.3:.8;BLD.snow(st.g?0:1);const on=st.t!==0;")
r("return[M&&M.lit,TREES.k(),","return[M&&M.lit,BLD.key(),TREES.k(),")
r("$('sps').value=LOC[st.m].indexOf(l);","$('sps').value=l.k=='bld'?'':LOC[st.m].indexOf(l);")
r("l.k=='jump'?250:650)),now","l.k=='jump'?250:l.k=='bld'?420:650)),now")
r(" M.bb=[];R.bases.forEach(([t,x,y])=>{",""" // lodges, patrol huts and restrooms: a small tag over the roof. The close ones go before the lifts' names, the rest after
 const LG=[],huts=near=>{if(gl)for(const l of BLD.list()){if(l.near)continue;const cl=Math.hypot(cam.position.x-l.x,cam.position.z-l.y);if(cl>l.f[1]||near&&(cl>700||l.b=="wc"))continue;const p=proj(l.x,l.y,l.u);if(!p||p[0]<0||p[1]<0||p[0]>w||p[1]>h||!seen(l.x,l.y))continue;const nm=l.b=='wc'?'':l.n,W=nm.length*6.3+(nm?25:20),H=17,c={food:'#7a3b10',patrol:'#b00018',wc:'#1d4f91'}[l.b];
  for(const[X,Y]of[[p[0]-W/2,p[1]-H-7],[p[0]+8,p[1]-H-3],[p[0]-W-8,p[1]-H-3],[p[0]-W/2,p[1]-H-24]]){const b=[X,Y,X+W,Y+H];if(!free(b))continue;B.push(b);LG.push([b,l]);l.near=near;const ic=l.b=='food'?`<path d="M${X+7} ${Y+4}v3.2q0 1.6 1.6 1.6v4.6M${X+10.2} ${Y+4}v3.2q0 1.6-1.6 1.6M${X+8.6} ${Y+4}v4M${X+14.6} ${Y+13.4}V${Y+4}q-2.3 1.4-2.3 5h2.3" fill="none" stroke="#fff" stroke-width="1.25" stroke-linecap="round"/>`:l.b=='patrol'?`<path d="M${X+11} ${Y+4}v9M${X+6.5} ${Y+8.5}h9" stroke="#fff" stroke-width="3"/>`:`<text x="${X+W/2}" y="${Y+12.2}" font-size="10" font-weight="700" text-anchor="middle" fill="#fff">WC</text>`;
   put(l.x,l.y,p,`<path d="M${Math.max(b[0]+5,Math.min(b[2]-5,p[0]))} ${b[3]-1}L${p[0]} ${p[1]}" stroke="#fff" stroke-width="3"/><path d="M${Math.max(b[0]+5,Math.min(b[2]-5,p[0]))} ${b[3]-1}L${p[0]} ${p[1]}" stroke="${c}" stroke-width="1.4"/><rect x="${X}" y="${Y}" width="${W}" height="${H}" rx="4" fill="${c}" stroke="#fff"/>${ic}${nm?`<text x="${X+19}" y="${Y+12.6}" font-size="11.5" font-weight="700" fill="#fff">${esc(nm)}</text>`:''}`,l.u);break}}};BLD.list().forEach(l=>l.near=0);huts(1);
 M.bb=[];R.bases.forEach(([t,x,y])=>{""")
r(" if(zoom){let n=0;R.runs.forEach((r,i)=>{if(n>44)return;"," huts(0);M.sp.push(...LG);\n if(zoom){let n=0;R.runs.forEach((r,i)=>{if(n>44)return;")
r("O(false,'No video yet');s.onchange=()=>{const l=A[s.value];if(l)open(l,null)};if(L)s.value=A.indexOf(L)}","O(false,'No video yet')+BG;s.onchange=()=>{const l=s.value[0]=='b'?BL[+s.value.slice(1)]:A[s.value];if(l)open(l,null)};if(L)s.value=L.k=='bld'?'b'+BL.indexOf(L):A.indexOf(L)}")
r("const A=LOC&&LOC[st.m]||[],s=$('sps');$('spb').hidden=!A.length;",'''const A=LOC&&LOC[st.m]||[],s=$('sps'),BL=BLD.list().filter(l=>l.b!='wc').sort((a,b)=>a.n.localeCompare(b.n)),BG=BL.length?`<optgroup label="Lodges and patrol huts">${BL.map((l,i)=>`<option value="b${i}">${esc(l.n)}</option>`).join('')}</optgroup>`:'';$('spb').hidden=!A.length&&!BL.length;''')
r("Known jumps, cliffs and chutes</label>","Known jumps, cliffs, chutes and lodges</label>")
r("$('sps').value=l.k=='bld'?'':LOC[st.m].indexOf(l);","$('sps').value=l.k=='bld'?'b'+BLD.list().filter(l=>l.b!='wc').sort((a,b)=>a.n.localeCompare(b.n)).indexOf(l):LOC[st.m].indexOf(l);")
r("window.LINES=LINES;window.TREES=TREES;","window.LINES=LINES;window.TREES=TREES;window.BLD=BLD;")
open(sys.argv[2],'w').write(s)
