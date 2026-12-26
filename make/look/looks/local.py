# local.py <page in> <page out>: names of known lines, cliffs and jumps from maps/local.json, shown once you are close. A mountain without any, or no file, changes nothing
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]);t=t.replace(a,b)
r("function lines(x,W,H,rated,o){","""// Known lines, cliffs and jumps that are on no trail map (local.json): n name, k 'line', 'jump' or 'area' (a zone, name only), p path in metres, x and y where its name hangs, t what a tap says, g 1 for a best match, shown with a question mark
let LOC=null;fetch('local.json').then(q=>q.ok?q.json():null).then(q=>{LOC=q;for(const m in q)for(const l of q[m])if(l.p){l.P=new Path2D(l.p);l.q=l.p.slice(1).split('L').map(s=>s.split(' ').map(Number))}if(M&&q&&q[M.m]){M.bk=0;paint()}}).catch(()=>{});
const locals=()=>LOC&&M&&LOC[M.m]||[],localAt=p=>{const g=(M.lo||[]).find(([b])=>p[0]>=b[0]-2&&p[0]<=b[2]+2&&p[1]>=b[1]-2&&p[1]<=b[3]+2);return g?locSay(g[1]):''},locSay=l=>l.n+': '+l.t,
// the known line within r metres of a spot on the ground, once their names show
locNear=(h,r)=>{if(!h||!(M.lo||[]).length)return'';let b=null;for(const l of locals())if(l.q)for(let i=1;i<l.q.length;i++){const[x,y]=l.q[i-1],u=l.q[i][0]-x,v=l.q[i][1]-y,k=Math.max(0,Math.min(1,((h[0]-x)*u+(h[1]-y)*v)/(u*u+v*v||1))),d=Math.hypot(h[0]-x-u*k,h[1]-y-v*k);if(d<r){r=d;b=l}}return b?locSay(b):''};
function lines(x,W,H,rated,o){""")
r("function proj(x,z){","function proj(x,z,up=6){");r("V.set(x,hAt(x,z)+6,z).project(cam)","V.set(x,hAt(x,z)+up,z).project(cam)")
r(" if(sel){const P=sel.map(i=>m.paths[i]);ln(P,"," {const P=locals().filter(l=>l.P).map(l=>l.P);if(P.length){if(st.g){ln(P,'#0009',5);ln(P,'#fff',2.6)}else ln(P,'#14231eb8',2.6)}}\n if(sel){const P=sel.map(i=>m.paths[i]);ln(P,")
r(" if(zoom){let n=0;R.runs.forEach((r,i)=>{"," M.lo=[];const cl=gl?cam.position.distanceTo(ctl.target):1e9;if(cl<1100)for(const l of locals()){if(l.f&&(cl<l.f[0]||cl>l.f[1]))continue;const p=proj(l.x,l.y,.8);if(!p||p[0]<0||p[1]<0||p[0]>w||p[1]>h||!seen(l.x,l.y))continue;const j=l.k=='jump',ar=l.k=='area',mk=j||ar?'':mks([0,0,[4]]),W=l.n.length*6.6+(j||ar?0:26);\n  let done=0;for(let y=j||!l.P?-20:0;y>=-128&&!done;y-=18)for(const X of[p[0]-W/2,p[0]+6,p[0]-W-6,p[0]+30,p[0]-W-30]){if(y>-20&&X!=p[0]-W/2)continue;const b=[X,p[1]+y-8,X+W,p[1]+y+8];if(!free(b))continue;B.push(b);M.lo.push([b,l]);if(j){const d=[p[0]-8,p[1]-8,p[0]+8,p[1]+8];M.lo.push([d,l]);B.push(d)}const a=Math.max(b[0]+4,Math.min(b[2]-4,p[0]));\n   put(l.x,l.y,p,(y?`<path d=\"M${a} ${b[3]-1}L${p[0]} ${p[1]}\" stroke=\"#fff\" stroke-width=\"3\"/><path d=\"M${a} ${b[3]-1}L${p[0]} ${p[1]}\" stroke=\"#13211d\" stroke-width=\"1.3\"/>`:'')+(j?`<path d=\"M${p[0]} ${p[1]-6}l6 6l-6 6l-6-6z\" fill=\"#ff8a00\" stroke=\"#13211d\" stroke-width=\"1.5\"/>`:!y?'':`<circle cx=\"${p[0]}\" cy=\"${p[1]}\" r=\"2.6\" fill=\"#13211d\" stroke=\"#fff\"/>`)+tx(b[0],p[1]+y+4,'@@',12.5).replace('@@',()=>mk+esc(l.n)+(l.g?'?':'')),.8);done=1;break}}\n if(zoom){let n=0;R.runs.forEach((r,i)=>{")
r("const AN=[],put=(x,z,p,s)=>{AN.push([x,z,p[0],p[1]]);","const AN=[],put=(x,z,p,s,up)=>{AN.push([x,z,p[0],p[1],up]);")
r("const p=proj(a[0],a[1]),e=K[i]","const p=proj(a[0],a[1],a[4]),e=K[i]")
r(" if(!h){paint();return}const i=near(h);"," if(!h){paint();return}{const q=locNear(h,e.pointerType=='mouse'?5:9);if(q){sel=null;mark(0);paint();$('read').textContent=q;tip(p,q);return}}const i=near(h);")
r("tip(p,g);return}if(h){const i=near(h)","tip(p,g);return}const ln=locNear(h,5);if(ln){$('read').textContent=ln;tip(p,ln);return}if(h){const i=near(h)")
r(" const h=hit(...p),f=liftAt(p,h,e.pointerType=='mouse'?8:15);sl=f;"," {const q=localAt(p);if(q){sl=-1;sel=null;mark(0);paint();$('read').textContent=q;tip(p,q);return}}\n const h=hit(...p),f=liftAt(p,h,e.pointerType=='mouse'?8:15);sl=f;")
r("mv=0;if(!M)return;const h=hit(...p),f=liftAt(p,h,8);","mv=0;if(!M)return;const lq=localAt(p);if(lq){$('read').textContent=lq;tip(p,lq);return}const h=hit(...p),f=liftAt(p,h,8);")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('local ok')
