# rockph.py <index.html> <out> : phones draw the half-meter ground and the real 3D rock at the mountains that have it, from the lighter -rock3.bin files
import sys,os
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]);t=t.replace(a,b)
# rock.js: whether this phone draws it, and the way back for one that can't
r("const FINE=(()=>{const T=768,",open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rock.js'),encoding='utf-8').read()+"const FINE=(()=>{const T=768,")
r("const fj=small?{}:await fetch(","const cj=small&&ROCK.able&&await CJ||{};if(n!=seq||!M||M.m!=m)return;const fj=small&&!(ROCK.on&&cj[m])?{}:await fetch(")
r("S.fine=fj;if(!small&&window.DecompressionStream)","S.fine=fj;if(small){if(ROCK.on)S.cliff=cj[m];ROCK.note(m,!!cj[m])}else if(window.DecompressionStream)")
# asked for beside the list of squares, so a phone waits no longer than before
r("const j=await fetch(dir(m)+m+'-tiles.json')","if(small&&ROCK.able)CJ??=fetch('cliffs.json',{signal:AbortSignal.timeout?.(5000)}).then(r=>{if(r.ok)return r.json();throw 0}).catch(()=>{CJ=null;return{}});const j=await fetch(dir(m)+m+'-tiles.json')")
r("function drop(){seq++;","function drop(){seq++;ROCK.stop();")
r("$('fineN').hidden=true}\n const close","$('fineN').hidden=true;ROCK.note()}\n const close")
r("function steep(){if(small||!M","function steep(){if(small&&!ROCK.on||!M")
r("if(f&&i1<i2&&!making){making=1;","if(f&&i1<i2&&!making){making=1;if(small)ROCK.live();")
r(" if(!small&&gl)R3.domElement.addEventListener('webglcontextlost',()=>{for(const F of L.values())rough(F)});"," if(gl)R3.domElement.addEventListener('webglcontextlost',()=>{for(const F of L.values())rough(F);if(small)ROCK.lost()});")
r('<div id="dpb" hidden>','<div id="rkB" hidden><span class="lb">Real 3D rock</span><div class="seg"><button type="button" id="rkO">Turn it back on</button></div><p id="rkP" style="margin:6px 0 0">It’s off because this map closed itself or ran out of memory here. The mountain still works, with less detail in the cliffs.</p></div><div id="dpb" hidden>')
r("At Jackson, Alta/Snowbird, Winter Park and Steamboat a computer draws more rock up close:","At Jackson, Alta/Snowbird, Winter Park, Steamboat and Highlands the map draws more rock up close:")
r("on computers: make/look/desktop/desk.py)","on computers, and on phones where there is 3D rock: make/look/desktop/desk.py, make/look/phones)")
r("Half-meter heights on steep ground, for computers.","Half-meter heights on steep ground, for computers, and for phones at the mountains with 3D rock.")
r("const fit=i=>{if(!small)return i;","const fit=(i,z)=>{if(!small||z)return i;")
r("if(g[1]){rk=fit(g[1]);","if(g[1]){rk=fit(g[1],S.cliff?.includes(key(q.i,q.j)));")
r("fetch(`${s.m}-t${F.i}_${F.j}-cliff.bin`","fetch(`${s.m}-t${F.i}_${F.j}-${small?'rock3':'cliff'}.bin`")
# on a phone each 16 m block takes the widest step (8 m to 1 m) that keeps it within 6 inches near rock, 14 inches elsewhere
r("if(!await ok())return;const bw=Math.ceil((n-1)/32)","if(!await ok())return;if(small){c.width=c.height=0;const W=Math.ceil((n-1)/32),Q=Math.ceil((m-1)/32);s=Array(W*Q).fill(4);let A=null;if(F.rk){const y=document.createElement('canvas');y.width=y.height=192;const z=y.getContext('2d');z.drawImage(F.rk,0,0,192,192);A=z.getImageData(0,0,192,192).data;y.width=0}for(let b=0;b<Q;b++){if(b%8==7&&!await ok())return;for(let a=0;a<W;a++){let nr=0;if(A)for(let j=Math.max(0,b*4-2);j<Math.min(192,b*4+6);j++)for(let i=Math.max(0,a*4-2);i<Math.min(192,a*4+6);i++)if(A[(j*192+i)*4+3]>12)nr=1;const i0=a*32,j0=b*32,g=(i,j)=>H[Math.min(m-1,j0+j)*n+Math.min(n-1,i0+i)],tol=(nr?.15:.35);let k=16;for(;k>(nr?2:4);k/=2){let e=0;for(let j=0;j<=32&&e<=tol;j+=2)for(let i=0;i<=32;i+=2){const i1=Math.min(32-k,i-i%k),j1=Math.min(32-k,j-j%k),u=(i-i1)/k,v=(j-j1)/k,h=u+v<=1?g(i1,j1)+(g(i1+k,j1)-g(i1,j1))*u+(g(i1,j1+k)-g(i1,j1))*v:g(i1+k,j1+k)+(g(i1,j1+k)-g(i1+k,j1+k))*(1-u)+(g(i1+k,j1)-g(i1+k,j1+k))*(1-v);e=Math.max(e,Math.abs(g(i,j)-h))}if(e<=tol)break}s[b*W+a]=k}}}const bw=Math.ceil((n-1)/32)")
r("V.slice(0,o*3)","small?V.subarray(0,o*3):V.slice(0,o*3)");r("U.slice(0,o*2)","small?U.subarray(0,o*2):U.slice(0,o*2)");r("K.slice(0,o*3)","small?K.subarray(0,o*3):K.slice(0,o*3)");r("I.slice(0,z)","small?I.subarray(0,z):I.slice(0,z)")
# the page's own copies of the shapes really go once they are on the graphics chip: a callback made inside the builder kept everything the builder had made
r("onUpload(function(){this.array=none})","onUpload(GONE)",4)
r("const FINE=(()=>{const T=768,","const EMPTY0=new Float32Array(0),GONE=function(){this.array=EMPTY0};const FINE=(()=>{const T=768,")
r("let B=new Uint8Array(F.cb);","let B=new Uint8Array(F.cb);F.cb=true;")
r("const cw=F.rk.width,ch=F.rk.height,D=F.rk.getContext('2d').getImageData(0,0,cw,ch).data,","if(!F.rc){const w=F.rk.width,h=F.rk.height,d=F.rk.getContext('2d').getImageData(0,0,w,h).data,a=new Uint8Array(w*h);for(let i=0;i<a.length;i++)a[i]=d[i*4+3];F.rc={w,h,a}}const cw=F.rc.w,ch=F.rc.h,D=F.rc.a,")
r("D[(j*cw+i)*4+3]/.86","D[j*cw+i]/.86")
r("const[a,b]=f(i),y=H[b*n+a],p=put(a,b,y,0);","const[a,b]=f(i);let y=H[b*n+a];if(small){const e=st(Math.min(bw-1,a>>5),Math.min(bh-1,b>>5)),hz=k==n&&(b==0||b==m-1)&&f(1)[0]==1,q=hz?a:b,L=hz?n-1:m-1,k0=Math.min(L-e,q-q%e),z=v=>hz?H[b*n+v]:H[v*n+a];y=z(k0)+(z(k0+e)-z(k0))*(q-k0)/e}const p=put(a,b,y,0);")
r("H[i]=q.lo+(p[i*4]*256+p[i*4+1])*.02;","H[i]=q.lo+(p[i*4]*256+p[i*4+1])*.02;c.width=c.height=0;")
# the full rock picture is only needed while the rock is built
r("scene.add(F.cl);hour(F);ask()}","scene.add(F.cl);hour(F);if(small&&F.rk.width==cw){const k=document.createElement('canvas');k.width=cw*.6;k.height=ch*.6;k.getContext('2d').drawImage(F.rk,0,0,k.width,k.height);F.rk.width=F.rk.height=0;F.rk=k}ask()}")
# the hidden sheet behind snow edges needs no fine mesh on a phone: halves the triangles
r('F.cu=new THREE.Mesh(F.fm.geometry,un)','F.cu=new THREE.Mesh(small?F.mesh.geometry:F.fm.geometry,un)')
r("F.mat.dispose()}\n function drop(){","F.mat.dispose();if(small)for(const c of[F.cv,F.mk,F.rk])if(c)c.width=c.height=0}\n function drop(){")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('rock on phones ok',len(t))
