# desk.py <page in> <page out>: half-meter ground on steep terrain, computers only (Aybars, Dec 25 2026). Needs mkfine.py's <map>-t<i>_<j>-fine.webp and <map>-fine.json beside the page. Every edit must match exactly once. Works before or after phone-speed/speed.py
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:90]);t=t.replace(a,b)
r("const nx=Math.ceil(M.R.w/T),ny=Math.ceil(M.R.h/T);S={","const fj=small?{}:await fetch(m+'-fine.json').then(r=>r.ok?r.json():{}).catch(()=>({}));if(n!=seq||!M||M.m!=m)return;const nx=Math.ceil(M.R.w/T),ny=Math.ceil(M.R.h/T);S={")
r("for(const[i,k,w,h,lo,r]of j.t)","S.fine=fj;reach=1600;tick=slow=0;for(const[i,k,w,h,lo,r]of j.t)")
# heights under the pointer, trees and labels come from the finer ground where a square has it
i=t.index(" function at(x,z){");j=t.index("const w=F.w/2+1,",i);t=t[:j]+"if(F.fm){const n=F.w*2+1,p=(x-F.x)*2,q=(z-F.y)*2,a=Math.min(n-2,p|0),b=Math.min(F.h*2-1,q|0),u=p-a,v=q-b,h=F.H5,o=b*n+a;return(h[o]*(1-u)+h[o+1]*u)*(1-v)+(h[o+n]*(1-u)+h[o+n+1]*u)*v}"+t[j:]
r("scene.remove(F.mesh);F.mesh.geometry.dispose();","F.gone=1;rough(F);scene.remove(F.mesh);F.mesh.geometry.dispose();")
r(" // one square's ground, rock or photo, and run lines.",""" // Half-meter heights on steep ground, for computers. The picture holds how far that surface is above or below the 2 m one, in 5 cm steps. Each 16 m block is drawn every 2, 1 or half meter (s), whichever stays within 12 cm; a block's edge follows its coarser neighbour, so no cracks show
 if(!small&&gl)R3.domElement.addEventListener('webglcontextlost',()=>{for(const F of L.values())rough(F)});
 let reach=1600,making=0,slow=0,tick=0;
 const gap=F=>Math.hypot(Math.max(0,Math.abs(cam.position.x-F.x-F.w/2)-F.w/2),Math.max(0,cam.position.y-F.lo-400),Math.max(0,Math.abs(cam.position.z-F.y-F.h/2)-F.h/2)),rough=F=>{if(!F.fm)return;scene.remove(F.fm);F.fm.geometry.dispose();F.fm=F.H5=null;F.mesh.visible=true};
 // before each picture: past `reach` the 2 m ground is drawn, where half a meter is well under a pixel; the nearest steep square still without its finer ground gets it next. When 40 of 60 pictures are slow (over 45 ms, 140 while squares load) it is kept only nearer by, until the next mountain. At most 8 squares have it, the nearest
 function steep(){if(small||!M||!S||!S.fine)return;const t0=performance.now();requestAnimationFrame(()=>{const d=performance.now()-t0;if(d>2000||FINE.hold)return;slow+=d>(making||busy2?140:45);if(++tick<60)return;if(slow>40&&reach>300){reach*=.65;ask()}tick=slow=0});
  let f=null;[...L.values()].filter(F=>S.fine[key(F.i,F.j)]&&!F.nof).map(F=>[gap(F),F]).sort((a,b)=>a[0]-b[0]).forEach(([q,F],i)=>{if(F.fm){if(q>reach*1.4||i>9)rough(F),TREES.seat(F);else{F.fm.visible=q<reach&&i<8;F.mesh.visible=!F.fm.visible}}else if(!f&&q<reach&&i<8)f=F});
  if(f&&!making){making=1;finer(f,S.fine[key(f.i,f.j)],seq).catch(e=>{f.nof=1;console.log('finer',e)}).finally(()=>{making=0;ask()})}}
 async function finer(F,s,n0){const me=M,ok=async()=>{await rest();return n0==seq&&M===me&&!F.gone},g=await pic(name(F,'fine.webp')).catch(()=>null);if(!g){F.nof=1;return}if(!await ok())return;const n=F.w*2+1,m=F.h*2+1,c=document.createElement('canvas');c.width=n;c.height=m;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(g,0,0);const D=x.getImageData(0,0,n,m).data;if(!await ok())return;
  const H=new Float32Array(n*m),h=F.H,w=F.w/2+1;for(let j=0;j<m;j++){if(j%500==499&&!await ok())return;const b=Math.min(F.h/2-1,j>>2),v=j/4-b;for(let i=0;i<n;i++){const a=Math.min(w-2,i>>2),u=i/4-a,o=b*w+a;H[j*n+i]=(h[o]*(1-u)+h[o+1]*u)*(1-v)+(h[o+w]*(1-u)+h[o+w+1]*u)*v+(D[(j*n+i)*4]-128)*.05}}
  if(!await ok())return;const bw=Math.ceil((n-1)/32),bh=Math.ceil((m-1)/32),st=(i,j)=>i<0||j<0||i>=bw||j>=bh?1:+s[j*bw+i];let nv=(n+m)*4,nt=(n+m)*4;for(let k=0;k<bw*bh;k++){const q=32/+s[k];nv+=(q+1)*(q+1)+(q+1)*8;nt+=q*q*2+q*8}
  const V=new Float32Array(nv*3),U=new Float32Array(nv*2),K=new Float32Array(nv*3),I=new Uint32Array(nt*3),R=M.R;let o=0,z=0;const put=(i,j,y,dn)=>{const X=F.x+i/2,Z=F.y+j/2;V[o*3]=X;V[o*3+1]=y-dn;V[o*3+2]=Z;U[o*2]=X/R.w;U[o*2+1]=1-Z/R.h;K[o*3]=hBase(X,Z)-dn;K[o*3+1]=i/2/F.w;K[o*3+2]=j/2/F.h;return o++};
  for(let b=0;b<bh;b++){if(b%6==5&&!await ok())return;for(let a=0;a<bw;a++){const e=st(a,b),q=32/e,i0=a*32,j0=b*32,N=[st(a-1,b),st(a+1,b),st(a,b-1),st(a,b+1)],o0=o;
   for(let v=0;v<=q;v++)for(let u=0;u<=q;u++){const i=Math.min(n-1,i0+u*e),j=Math.min(m-1,j0+v*e);let y=H[j*n+i];const side=u==0?N[0]:u==q?N[1]:0,top=v==0?N[2]:v==q?N[3]:0;if(side>e&&v*e%side){const p=v*e,k=p-p%side,y0=H[Math.min(m-1,j0+k)*n+i],y1=H[Math.min(m-1,j0+k+side)*n+i];y=y0+(y1-y0)*(p-k)/side}else if(top>e&&u*e%top){const p=u*e,k=p-p%top,y0=H[j*n+Math.min(n-1,i0+k)],y1=H[j*n+Math.min(n-1,i0+k+top)];y=y0+(y1-y0)*(p-k)/top}put(i,j,y,0)}
   for(let v=0;v<q;v++)for(let u=0;u<q;u++){const k=o0+v*(q+1)+u;I[z++]=k;I[z++]=k+q+1;I[z++]=k+1;I[z++]=k+1;I[z++]=k+q+1;I[z++]=k+q+2}
   // rounding leaves pinholes where a fine edge meets a coarse one, so a foot of the same ground hangs behind it
   const hang=f=>{for(let i=0;i<=q;i++){const p=o0+f(i);for(let c=0;c<3;c++){V[o*3+c]=V[p*3+c];K[o*3+c]=K[p*3+c]}V[o*3+1]-=.4;K[o*3]-=.4;U[o*2]=U[p*2];U[o*2+1]=U[p*2+1];o++;if(i){const p0=o0+f(i-1);I[z++]=p0;I[z++]=o-2;I[z++]=p;I[z++]=p;I[z++]=o-2;I[z++]=o-1}}};if(N[0]!=e)hang(i=>i*(q+1));if(N[1]!=e)hang(i=>i*(q+1)+q);if(N[2]!=e)hang(i=>i);if(N[3]!=e)hang(i=>q*(q+1)+i)}}
  const edge=(k,f)=>{for(let i=0;i<k;i++){const[a,b]=f(i),y=H[b*n+a],p=put(a,b,y,0);put(a,b,y,12);if(i){I[z++]=p-2;I[z++]=p-1;I[z++]=p;I[z++]=p;I[z++]=p-1;I[z++]=p+1}}};edge(n,i=>[i,0]);edge(n,i=>[i,m-1]);edge(m,i=>[0,i]);edge(m,i=>[n-1,i]);
  if(!await ok())return;const G=new THREE.BufferGeometry;G.setAttribute('position',new THREE.BufferAttribute(V.slice(0,o*3),3));G.setAttribute('uv',new THREE.BufferAttribute(U.slice(0,o*2),2));G.setAttribute('g',new THREE.BufferAttribute(K.slice(0,o*3),3));G.setIndex(new THREE.BufferAttribute(I.slice(0,z),1));
  let lo=1e9,hi=-1e9;for(let i=1;i<o*3;i+=3){const y=V[i];if(y<lo)lo=y;if(y>hi)hi=y}G.boundingSphere=new THREE.Sphere(new THREE.Vector3(F.x+F.w/2,(lo+hi)/2,F.y+F.h/2),Math.hypot(F.w,hi-lo,F.h)/2);
  // once they are on the graphics chip the page's own copies go; if the chip drops them, the 2 m ground is drawn until they are made again
  const none=new Float32Array(0);for(const k in G.attributes)G.attributes[k].onUpload(function(){this.array=none});G.index.onUpload(function(){this.array=none});
  F.H5=H;F.fm=new THREE.Mesh(G,F.mat);F.fm.visible=false;scene.add(F.fm);TREES.seat(F)}
 // one square's ground, rock or photo, and run lines.""")
r("return{at,drop,open,paint,stale,light,near,","return{at,drop,open,paint,stale,light,near,steep,get fine(){return[...L.values()].filter(F=>F.fm&&F.fm.visible).length},get reach(){return reach},")
r("FINE.near();TREES.cull();","FINE.near();FINE.steep();TREES.cull();")
r("// Finer ground in 768 m squares, loaded for what you zoom in on: heights every 2 m,","// Finer ground in 768 m squares, loaded for what you zoom in on: heights every 2 m (half a meter on steep ground, on computers: make/look/desktop/desk.py),")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('ok')
