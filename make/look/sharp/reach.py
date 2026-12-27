# reach.py <in> <out> : (1) each square's fine ground is cut into 128 m tiles, so what is off the picture isn't drawn, and only tiles with rock pay for the cut-out; (2) on computers, detail reaches farther: squares well away come in a lighter grade (half-size pictures, lighter mesh, the phones' rock files) and turn full grade as you get near
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:110]);t=t.replace(a,b)
# --- tiles
sub("for(let b=0;b<bh;b++){if(b%6==5&&!await ok())return;for(let a=0;a<bw;a++){const e=st(a,b),q=32/e,","const TW=Math.ceil(bw/8),TL=[],ord=Array.from({length:bw*bh},(_,k)=>k).sort((p,q)=>(((p/bw|0)>>3)*TW+((p%bw)>>3))-(((q/bw|0)>>3)*TW+((q%bw)>>3))||p-q);let tl=-1,tc=0;for(let t=0;t<ord.length;t++){const a=ord[t]%bw,b=ord[t]/bw|0,tk=(b>>3)*TW+(a>>3);if(tk!=tl){if(++tc%6==0&&!await ok())return;TL.push([a>>3,b>>3,z,0]);tl=tk}{const e=st(a,b),q=32/e,")
sub("const edge=(k,f)=>{for(let i=0;i<k;i++)","TL.forEach((q,i)=>q[3]=i+1<TL.length?TL[i+1][2]:z);const z1=z;const edge=(k,f)=>{for(let i=0;i<k;i++)")
sub("F.H5=H;F.fm=new THREE.Mesh(G,F.mat);","""F.H5=H;TL.push([-1,0,z1,z]);const ix=I.slice(0,z);G.setIndex(null);F.fm=tiled(G,F.mat);for(const[a,b,z0,z2]of TL){if(z2<=z0)continue;const g=new THREE.BufferGeometry;for(const k in G.attributes)g.setAttribute(k,G.attributes[k]);g.setIndex(new THREE.BufferAttribute(ix.slice(z0,z2),1));g.index.onUpload(GONE);if(a<0)g.boundingSphere=G.boundingSphere;else{let l=1e9,h=-1e9;const j1=Math.min(m-1,b*256+256),i1=Math.min(n-1,a*256+256);for(let j=b*256;j<=j1;j+=4)for(let i=a*256;i<=i1;i+=4){const y=H[j*n+i];if(y<l)l=y;if(y>h)h=y}l=Math.min(l,hBase(F.x+(a*256+i1)/4,F.y+(b*256+j1)/4))-6;h+=3;const w2=(i1-a*256)/2,h2=(j1-b*256)/2;g.boundingSphere=new THREE.Sphere(new THREE.Vector3(F.x+a*128+w2/2,(l+h)/2,F.y+b*128+h2/2),Math.hypot(w2,h2,h-l)/2+2)}const e=new THREE.Mesh(g,F.mat);e.userData.t=[a,b];F.fm.add(e)}""")
sub(" async function finer(F,s,n0){",""" // one square's fine ground as tiles that are skipped when out of the picture. Only tiles with rock (hot) use the material with the cut-out
 const tiled=(G,m)=>{const g=new THREE.Group;g.geometry={dispose(){for(const e of g.children)e.geometry.dispose()}};let cur=m;Object.defineProperty(g,'material',{get:()=>cur,set(v){cur=v;for(const e of g.children)e.material=v===m||e.userData.hot?v:m}});return g};
 async function finer(F,s,n0){""")
sub("G.index.onUpload(GONE);\n  F.H5=H;","\n  F.H5=H;")
sub("G.setIndex(new THREE.BufferAttribute(small?I.subarray(0,z):I.slice(0,z),1));","")
# the sheet behind rock edges: only on tiles with rock, drawn last so most of it is hidden and costs nothing
sub("F.fm.material=cut;","for(const e of F.fm.children){const[a,b]=e.userData.t;let hot=0;if(a>=0){const x0=Math.max(0,a*256-4),x1=Math.min(cw,a*256+261),y1=Math.min(ch,b*256+261);for(let y=Math.max(0,b*256-4);y<y1&&!hot;y++)for(let x=x0,k=y*cw+x0;x<x1;x++,k++)if(C[k]>13){hot=1;break}}e.userData.hot=hot}F.fm.material=cut;")
sub("F.cu=new THREE.Mesh(small?F.mesh.geometry:F.fm.geometry,un);F.cu.renderOrder=-1;F.cu.visible=false;","F.cu=new THREE.Group;F.cu.material=un;for(const e of F.fm.children)if(e.userData.hot){const m=new THREE.Mesh(e.geometry,un);m.renderOrder=.5;m.userData.cu=1;F.cu.add(m)}F.cu.visible=false;")
sub("o.renderOrder==-1","o.userData.cu",int(t.count("o.renderOrder==-1")))
# a phone's rock picture may be smaller than the tiles assume
sub("for(let y=Math.max(0,b*256-4)","const sc=1;for(let y=Math.max(0,b*256-4)")
# --- grades
sub("const T=768,small=matchMedia('(pointer:coarse)').matches,MAX=small?4:(navigator.deviceMemory||8)<8?8:12,FAR=small?1500:2600,","const T=768,small=matchMedia('(pointer:coarse)').matches,big=!small&&(navigator.deviceMemory||8)>=8,MAX=small?4:big?28:8,FAR=small?1500:big?5200:2600,NF=big?22:8,NC=big?18:6,RC=big?2.2:1,")
sub("const fit=(i,z)=>{if(!small||z)return i;const c=document.createElement('canvas');c.width=i.width*.6;c.height=i.height*.6;","const fit=(i,z,lite)=>{if(!small&&!lite||z)return i;const f=small?.6:.5,c=document.createElement('canvas');c.width=i.width*f;c.height=i.height*f;")
sub("async function load(q){const me=M,n=seq,k0=me.lit;","async function load(q){const me=M,n=seq,k0=me.lit,lite=big&&gap({...q,H:0})>GR;")
sub("const li=fit(g[2]);if(!await ok())return;const F={...q,","const li=fit(g[2],0,lite);if(!await ok())return;const F={...q,lite,")
sub("F.ph=await img(`${m}-t${F.i}_${F.j}-photo.webp`).then(fit)","F.ph=await img(`${m}-t${F.i}_${F.j}-photo.webp`).then(i=>fit(i,0,F.lite))")
sub("u.value=tx(fit(i),1);ask()","u.value=tx(fit(i,0,F.lite),1);ask()")
sub("  L.set(key(q.i,q.j),F);S.on[q.j*S.nx+q.i]=F;","  {const o=L.get(key(q.i,q.j));if(o){if(o.gh){free(o.gh,1);o.gh=null}if(o.fm&&o.fm.visible){F.gh=o;F.mesh.visible=false}else free(o)}}L.set(key(q.i,q.j),F);S.on[q.j*S.nx+q.i]=F;")
# the lighter mesh for lite squares: the phones' rule
sub("if(!await ok())return;if(small){c.width=c.height=0;const W=","if(!await ok())return;if(small||F.lite){c.width=c.height=0;const W=")
sub("let y=H[b*n+a];if(small){const e=st(","let y=H[b*n+a];if(small||F.lite){const e=st(")
sub("const st=small?2:1,ax=[0]","const st=small||lite?2:1,ax=[0]")
sub("-${small?'rock3':'cliff'}.bin`","-${small||F.lite?'rock3':'cliff'}.bin`")
sub("tn/=1","tn/=1",0)
# how many, and how far. gh: the grade a square had before, kept on the picture until the new one is built, so nothing drops to coarse ground on the way
sub("function free(F,never){","function free(F,never){if(F.gh){free(F.gh,1);F.gh=null}")
sub("else if(!f&&q<reach&&i<8)f=F,i1=i})","else if(!f&&q<reach&&i<8)f=F,i1=i;if(F.gh){if(F.nof||q>reach*RC||i>=NF||F.fm&&(!F.fm.visible||F.cl||F.noc||!F.gh.cl)){free(F.gh,1);F.gh=null;F.mesh.visible=!(F.fm&&F.fm.visible)}else{F.mesh.visible=false;if(F.fm)F.fm.visible=false;if(F.cl)F.cl.visible=F.cu.visible=false}}})")
sub("if(q>reach*1.4||i>9)rough(F),TREES.seat(F);else{F.fm.visible=q<reach&&i<8;","const rc=reach*RC;if(q>rc*1.4||i>NF+1)rough(F),TREES.seat(F);else{F.fm.visible=q<rc&&i<NF;")
sub("const c=F.fm.visible&&q<reach*.75&&i<6;","const c=F.fm.visible&&q<rc*.75&&i<NC;")
sub("c?hour(F):i>7&&bald(F)","c?hour(F):i>NC+1&&bald(F)")
sub("else if(!f&&q<reach&&i<8)f=F,i1=i","else if(!f&&q<reach*RC&&i<NF)f=F,i1=i")
sub("let reach=1600,making=0,slow=0,tick=0;","let reach=1600,making=0,slow=0,tick=0;const GR=650;")
# loading: squares a visit needs first come first; a square that got near is loaded again in full grade, one that is far again in the light one
sub("for(const w of want){if(busy2>(small?0:1))break;if(L.has(w[1])||w[2].on)continue;","for(const w of want){if(busy2>(small?0:big?2:1))break;if(w[2].on)continue;{const o=L.get(w[1]);if(o){if(big&&!making&&!w[2].bad){const g=gap(o);if(o.lite&&g<GR*.7||!o.lite&&g>GR*2.2){const n=seq;busy2++;w[2].on=1;load(w[2]).catch(e=>console.log('grade',e)).finally(()=>{w[2].on=0;if(n==seq){busy2--;last='';ask()}})}}continue}}")
sub("if(L.size+busy2>=MAX){const keep","if(L.size>=MAX){const keep")
# building rests only after 9 ms of work, so the picture stays smooth and the wait is shorter
sub("const rest=()=>new Promise(","let rst=0;const rest=()=>big&&!moving()&&performance.now()-rst<9?Promise.resolve():new Promise(")
sub("setTimeout(t,80):requestAnimationFrame(()=>setTimeout(y));t()})","setTimeout(t,80):requestAnimationFrame(()=>setTimeout(()=>{rst=performance.now();y()}));t()})")
sub("()=>{for(const F of L.values())rough(F);if(small)ROCK.lost()}","()=>{for(const F of L.values()){if(F.gh){free(F.gh,1);F.gh=null;F.mesh.visible=true}rough(F)}if(small)ROCK.lost()}")
# the finer ground could not be had: back to this square's plain one
sub("  let f=null,f2=null,i1=99,i2=99;[...L.values()]","  for(const F of L.values())if(F.nof&&F.gh){free(F.gh,1);F.gh=null;F.mesh.visible=true}\n  let f=null,f2=null,i1=99,i2=99;[...L.values()]")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('reach ok')
