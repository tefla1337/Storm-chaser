# foot.py <in> <out> : where snow meets the foot of a 3D cliff. The snow sheet climbs the wall in half-meter stairs, which stuck out of the rock as teeth. Its lowest cells now run on level into the rock, so the edge is the real line where the two surfaces meet
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]);t=t.replace(a,b)
sub("vertexShader:'attribute vec3 g;uniform vec4 nb;uniform float po;varying vec3 wp;","vertexShader:'attribute vec3 g;attribute float dy;uniform float cn;uniform sampler2D ct;varying float vl;uniform vec4 nb;uniform float po;varying vec3 wp;")
sub("vec3 p=position;if(po>0.)p.y=mix(g.x,p.y,pe);e=p.y;","vec3 p=position;vl=0.;if(cn>.5&&cn<1.5){if(dy<0.){p.y+=dy;vl=1.;}else p.y-=.35*smoothstep(.03,.32,texture2D(ct,pu).r);}else if(cn>1.5&&dy<0.)vl=1.;if(po>0.)p.y=mix(g.x,p.y,pe);e=p.y;")
sub("uniform float c,k,f;varying vec2 u,pu;varying float e,pe;","uniform float c,k,f;varying vec2 u,pu;varying float e,pe,vl;")
sub("void main(){if(cn>.5){float r0=texture2D(ct,pu).r;","void main(){if(cn>.5){float r0=texture2D(ct,pu).r;vec3 gn=normalize(cross(dFdx(wp),dFdy(wp)));if(cn<1.5&&vl>.02&&abs(gn.y)<.30)discard;")
# the drawn noise on that edge was stretched into spikes on steep ground: only on gentle ground now, and less of it
sub("r0+=(texture2D(sw,wp.xz*.21).b-.5)*.5+(texture2D(sw,wp.xz*.63).b-.5)*.3;","r0+=((texture2D(sw,wp.xz*.21).b-.5)*.36+(texture2D(sw,wp.xz*.63).b-.5)*.22)*smoothstep(.70,.93,abs(gn.y));")
# the sheet behind also covers what the steep rule leaves out, or the sky showed through
sub("if(r0>.3==cn<1.5)discard;","if(cn<1.5?r0>.3:r0<.04&&vl<.01)discard;")
# cliffs share the shader but have no such edge
sub("varying vec3 wp;varying vec2 u,pu;varying float e,pe,vi;varying vec3 a1,a2;","varying float vl;varying vec3 wp;varying vec2 u,pu;varying float e,pe,vi;varying vec3 a1,a2;")
sub("void main(){vec3 p=lo.xyz+position.xzy*lo.w;","void main(){vl=0.;vec3 p=lo.xyz+position.xzy*lo.w;")
sub("const V=new Float32Array(nv*3),U=new Float32Array(nv*2),K=new Float32Array(nv*3),I=new Uint32Array(nt*3),R=M.R;let o=0,z=0;const put=(i,j,y,dn)=>{","""let Y=null;if(S.cliff?.includes(key(F.i,F.j))){Y=new Float32Array(n*m);const Q=new Uint8Array(n*m),L=[];for(let j=2;j<m-2;j++)for(let i=2,k=j*n+2;i<n-2;i++,k++){const a=H[k+1]-H[k-1],b=H[k+n]-H[k-n];if(a*a+b*b>2.7){Q[k]=1;L.push(k)}}
   if(!await ok())return;const nb=[-1,1,-n,n,-n-1,-n+1,n-1,n+1],G=new Float32Array(n*m);let W=L;for(let p=0;p<5;p++){const N=[],A=[];for(const k of W){let s=0,c=0;for(const d of nb){const q=k+d;if(Q[q]==1)continue;const v=Q[q]==2?G[q]:H[q];if(v<H[k]-.05){s+=v;c++}}if(c)A.push(k,s/c);else N.push(k)}for(let i=0;i<A.length;i+=2){Q[A[i]]=2;G[A[i]]=A[i+1];Y[A[i]]=A[i+1]-H[A[i]]}W=N}if(!await ok())return}
  const V=new Float32Array(nv*3),U=new Float32Array(nv*2),K=new Float32Array(nv*3),EY=Y&&new Float32Array(nv),I=new Uint32Array(nt*3),R=M.R;let o=0,z=0;const put=(i,j,y,dn)=>{if(EY)EY[o]=Y[j*n+i];""")
sub("V[o*3+1]-=.4;K[o*3]-=.4;","if(EY)EY[o]=EY[p];V[o*3+1]-=.4;K[o*3]-=.4;")
sub("G.setIndex(new THREE.BufferAttribute(small?I.subarray(0,z)","if(EY)G.setAttribute('dy',new THREE.BufferAttribute(small?EY.subarray(0,o):EY.slice(0,o),1));G.setIndex(new THREE.BufferAttribute(small?I.subarray(0,z)")
# the outline of the rock, evened over about a meter, so it no longer follows the half-meter squares of the picture; a rock only one dot wide stays
sub("  // 12 marks what lies within about 6 to 8 m of rock","  {const T=new Uint8Array(cw*ch),c4=(a,b,c)=>(a+2*b+c)/4;for(let j=0;j<ch;j++)for(let i=1,k=j*cw+1;i<cw-1;i++,k++)T[k]=c4(C[k-1],C[k],C[k+1])+.5;for(let j=1;j<ch-1;j++)for(let i=0,k=j*cw;i<cw;i++,k++){const v=c4(T[k-cw],T[k],T[k+cw]);C[k]=Math.max(v,C[k]*.45)}}\n  // 12 marks what lies within about 6 to 8 m of rock")
# what shows through a gap at the rim reads as shaded rock, not as a white line
sub("float rkP=0.,NR=0.,","if(cn>1.5)q=mix(q,vec3(.40,.365,.32),.85*(1.-ma)*smoothstep(.10,.28,texture2D(ct,pu).r));float rkP=0.,NR=0.,")
# where the scan has no rock at all (a hole in a wall) the sheet shows: it gets the same drawn grain as the rock around it, in two sizes, instead of a flat gray panel
sub("float L;vec3 g=tri(wp,N0,L);N=","float L;vec3 g=tri(wp,N0,L);if(cn>1.5){float L2,L3;vec3 g2=tri(wp*.29+7.,N0,L2),g3=tri(wp*.11+3.,N0,L3);g=g*1.2+g2*1.1+g3*.7;L=L*1.3+L2*1.3+L3*.8;}N=")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('foot ok')
