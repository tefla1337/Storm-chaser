# patchpage.py <maps folder>: the page's part of the bush jump, on index.html and square.js as of 8444fa8
import sys
D=sys.argv[1];p=D+'/index.html';s=open(p).read();q=D+'/square.js';t=open(q).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
def w(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:80]);t=t.replace(a,b)
# 1. phones load the half-meter ground of the squares named under "sharp" at every mountain, and draw those 16 m blocks in full
r("const fj=small&&!(ROCK.on&&cj[m])?{}:await fetch(dir(m)+m+'-fine.json').then(r=>r.ok?r.json():{}).catch(()=>({}));","let fj=small&&!ROCK.on?{}:await fetch(dir(m)+m+'-fine.json').then(r=>r.ok?r.json():{}).catch(()=>({}));const shp=fj.sharp||{};delete fj.sharp;if(small&&!(ROCK.on&&cj[m]))fj=Object.fromEntries(Object.keys(shp).map(k=>[k,fj[k]]));")
r("S.fine=fj;if(small)","S.fine=fj;S.sharp=shp;if(small)")
r("'fine',{u:url(name(F,'fine.webp')),s,","'fine',{u:url(name(F,'fine.webp')),s,x:S.sharp[key(F.i,F.j)],")
r("if(e<=tol)break}s[b*W+a]=k}}}const bw=","if(e<=tol)break}s[b*W+a]=k}}for(const k of S.sharp[key(F.i,F.j)]||[])s[k]=1}const bw=")
w("if(e<=tol)break}s[b*bw+a]=k}}","if(e<=tol)break}s[b*bw+a]=k}for(const k of m.x||[])s[k]=1}")
r("square.js?v=2","square.js?v=3")
# 2. twigs that stick out of the snow at a spot (local.json, b: x, y, height as a tree), always drawn as small firs, never thinned out as brush beside tall trees
r("let LOC=null;fetch('local.json')","let LOC=null;LOCP=fetch('local.json')")
r("const TREES=(()=>{","let LOCP=null;const TREES=(()=>{")
r("await Promise.race([BLD.load(me.m),new Promise(r=>setTimeout(r,4000))]);if(M!=me)return;const n=Q.length/6,raw=new Uint16Array(n*3);","await Promise.race([Promise.all([BLD.load(me.m),LOCP]),new Promise(r=>setTimeout(r,4000))]);if(M!=me)return;const n=Q.length/6,tw=(small&&!ROCK.on?[]:LOC&&LOC[me.m]||[]).flatMap(l=>l.b||[]),raw=new Uint16Array((n+tw.length)*3);tw.forEach((b,i)=>raw.set(b.map(v=>Math.round(v*10)),(n+i)*3));")
r("if(few&&raw[i+2]<60&&tall[fc(i)]||","if(few&&i<n*3&&raw[i+2]<60&&tall[fc(i)]||i<n*3&&raw[i+2]<30&&tw.some(b=>Math.abs(b[0]*10-raw[i])<12&&Math.abs(b[1]*10-raw[i+1])<12)||")
r("if(PIC)q[o+3]=(j+.5)/a.length}","if(PIC)q[o+3]=(j+.5)/a.length+(i<n*3?0:2)}")
r("rank=instanceMatrix[0].w,r=R(0.)","rank=mod(instanceMatrix[0].w,2.),r=R(0.)")
r("if(h<4.)t=1;}\n","if(h<4.)t=1;}if(instanceMatrix[0].w>1.5)t=r<.5?3:6;\n")
r("a[i+13]=y-.6-(off?0:FINE.sn*.8);n++","a[i+13]=y-(a[i+3]>1.5?.05+.25*FINE.sn:.6+(off?0:FINE.sn*.8));n++")
r("1.+.25*(12.-max(h,4.))/8.:1.);float H=h*sh*on;","1.+.25*(12.-max(h,4.))/8.:1.)*(instanceMatrix[0].w>1.5?2.1:1.);float H=h*sh*on;")
r("/max(.35,U.y-dot(gs,U.xz)));\n","/max(.35,U.y-dot(gs,U.xz)));if(instanceMatrix[0].w>1.5)gd.w+=.32;\n")
# (a scanned bush within 1.2 m of a twig gives way to it)
r("w=Math.max(1.1,h*.17);cx+=x","w=i<n*3?Math.max(1.1,h*.17):h*.35;cx+=x")
# 3. a spot can say where to look from (s: x, y, meters above the snow). Near it the view may come down to the snow and look up
r("function hAt(x,z){","let CLO=null;const low=()=>{if(!CLO||!M||CLO.m!=M.m)return 0;const t=ctl.target;return cam.position.distanceTo(t)<90&&Math.hypot(t.x-CLO.x,t.z-CLO.y)<60};\nfunction hAt(x,z){")
r("q.phi=Math.min(1.5,Math.max(.002,q.phi));q.radius","q.phi=Math.min(low()?2.05:1.5,Math.max(.002,q.phi));q.radius")
r("q.phi=Math.min(1.5,Math.max(.002,q.phi+b))","q.phi=Math.min(low()?2.05:1.5,Math.max(.002,q.phi+b))")
r("const f=hAt(cam.position.x,cam.position.z)+25;","const f=hAt(cam.position.x,cam.position.z)+(low()?2:25);")
r("now=cam.position.distanceTo(ctl.target);\n","now=cam.position.distanceTo(ctl.target);\n  CLO=l.s?{m:M.m,x:l.x,y:l.y}:null;if(l.s){const[a,b,u,top]=l.s,C=new THREE.Vector3(x,Math.max(hAt(x,z),top||0),z),to=new THREE.Vector3(a,hAt(a,b)+u,b);if(far||now>to.distanceTo(C)*1.5)glide(C,to);return}\n")
r("q.radius=Math.min(16000,Math.max(20,q.radius))","q.radius=Math.min(16000,Math.max(low()?8:20,q.radius))")
r("function show(){if(!M)return;const w=box.clientWidth,h=box.clientHeight;if(!w||!h)return;\n if(gl){","function show(){if(!M)return;const w=box.clientWidth,h=box.clientHeight;if(!w||!h)return;\n if(gl){const nr=low()?2:8;if(cam.near<=8&&cam.near!=nr){cam.near=nr;cam.updateProjectionMatrix()}")
open(p,'w').write(s);open(q,'w').write(t);print('done')
