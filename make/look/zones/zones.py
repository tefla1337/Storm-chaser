# zones.py <page in> <page out>: a run whose path is a closed loop (it ends within 5 m of where it starts) is a zone (bowl, glade, chute group), not a way down. Its outline is dashed in its own color, its name sits inside it, and a tap anywhere in it names it. Data, scores and plans don't change
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]);t=t.replace(a,b)
# set-up: M.paths keeps only the real lines; M.zs holds the zones, largest first, so a small one inside a big one is drawn on top and found first
r("M.paths=R.runs.map(r=>new Path2D(r[1]));","")
r(" M.mid=M.pts.map(a=>{const l=a.reduce((p,c)=>c.length>p.length?c:p,[]);return l[l.length>>1]});",
""" // closed loops are zones, not ways down (make/look/zones)
 const loop=l=>l.length>3&&Math.hypot(l[0][0]-l[l.length-1][0],l[0][1]-l[l.length-1][1])<5,d2=l=>'M'+l.map(p=>p.join(' ')).join('L');
 M.zs=M.pts.flatMap((a,i)=>a.filter(loop).map(l=>[...l,l[0]]).map(l=>({i,l,p:new Path2D(d2(l)+'Z'),a:Math.abs(l.reduce((s,p,j)=>j?s+l[j-1][0]*p[1]-p[0]*l[j-1][1]:s,0))/2}))).sort((a,b)=>b.a-a.a);
 M.ln=M.pts.map(a=>a.filter(l=>!loop(l)));M.paths=M.ln.map(a=>new Path2D(a.map(d2).join('')));
 M.mid=M.pts.map((a,i)=>{const l=a.reduce((p,c)=>c.length>p.length?c:p,[]);return loop(l)?heart([...l,l[0]]):l[l.length>>1]});""")
r("const near=p=>{let b=1e9,k=-1;M.pts.forEach((r,i)=>",
"""// inside a loop, and its heart: the spot inside that is farthest from the edge, on a grid of 24 by 24, where the name goes
const inside=(l,x,y)=>{let c=false;for(let i=1;i<l.length;i++){const[a,b]=l[i-1],[e,f]=l[i];if(b>y!=f>y&&x<(e-a)*(y-b)/(f-b)+a)c=!c}return c},
 rim=(l,x,y)=>{let d=1e9;for(let j=1;j<l.length;j++){const[a,c]=l[j-1],u=l[j][0]-a,v=l[j][1]-c,t=Math.max(0,Math.min(1,((x-a)*u+(y-c)*v)/(u*u+v*v||1)));d=Math.min(d,Math.hypot(x-a-u*t,y-c-v*t))}return d},
 heart=l=>{const X=l.map(p=>p[0]),Y=l.map(p=>p[1]),x0=Math.min(...X),y0=Math.min(...Y),w=Math.max(...X)-x0,h=Math.max(...Y)-y0;let b=-1,o=l[0];for(let j=0;j<24;j++)for(let i=0;i<24;i++){const x=x0+w*(i+.5)/24,y=y0+h*(j+.5)/24;if(!inside(l,x,y))continue;const d=rim(l,x,y);if(d>b){b=d;o=[x,y]}}return o},
 zoneAt=p=>{for(let j=M.zs.length-1;j>=0;j--)if(inside(M.zs[j].l,p[0],p[1]))return M.zs[j].i;return-1};
// the run at a spot: a line within 20 m, else the zone around it, else a line within 45 m
const near=p=>{let b=1e9,k=-1;M.ln.forEach((r,i)=>""")
r("if(d<b){b=d;k=i}}}));return b<45?k:-1};","if(d<b){b=d;k=i}}}));if(b>=20){const z=zoneAt(p);if(z>=0)return z}return b<45?k:-1};")
# drawing: a dashed outline in its own color; on the run ratings it keeps its rating's color. Runs stay solid
r(" if(rated){ln(m.paths,'#fff',26);",""" const zn=(z,a,b,w)=>{ln([z.p],a,w*2.1);x.setLineDash([w*3.6*q,w*2.4*q]);ln([z.p],b,w);x.setLineDash([])};
 for(const z of m.zs){const v=R.runs[z.i][2];rated&&v?zn(z,'#fff',LC[v[v.length-1]],12):st.g?zn(z,'#0009','#e3b5ff',9):zn(z,'#ffffffa6',ZC,8)}
 if(rated){ln(m.paths,'#fff',26);""")
r(" if(sel){const P=sel.map(i=>m.paths[i]);"," if(sel){const P=sel.flatMap(i=>[m.paths[i],...m.zs.filter(z=>z.i==i).map(z=>z.p)]);")
r("LC=['#0f9d47'","ZC='#8a1fd6',LC=['#0f9d47'")
# words
r("named=r=>r[0]+(rate(r)?`, ${rate(r)}`:'')+gst(r);","named=r=>r[0]+(rate(r)?`, ${rate(r)}`:'')+(M&&M.zs.some(z=>M.R.runs[z.i]==r)&&!M.ln[M.R.runs.indexOf(r)].length?', a zone, not one line':'')+gst(r);")
r("so some names or lines may differ from the resort’s map.","so some names or lines may differ from the resort’s map. A dashed outline is a zone, such as a bowl or a glade, with no single line down it.")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('zones ok')
