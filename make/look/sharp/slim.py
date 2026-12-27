# slim.py <in> <out> : corners of the ground carry only what can't be worked out from where they are (20 bytes instead of 36), and phones skip the close-up look while moving
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:110]);t=t.replace(a,b)
# squares: map position and place in the square come from x and z
sub("const N=F.mat=new THREE.ShaderMaterial({side:THREE.DoubleSide,extensions:{derivatives:true},vertexShader:mat.vertexShader,","const N=F.mat=new THREE.ShaderMaterial({side:THREE.DoubleSide,extensions:{derivatives:true},vertexShader:VS2,")
sub("nt:{value:null},ns:{value:new THREE.Vector2()}};F.mesh=new THREE.Mesh(G,N);","nt:{value:null},ns:{value:new THREE.Vector2()},fr:{value:new THREE.Vector4(F.x,F.y,F.w,F.h)},rs:{value:new THREE.Vector2(me.R.w,me.R.h)}};F.mesh=new THREE.Mesh(G,N);")
sub("const cut=new THREE.ShaderMaterial({side:THREE.DoubleSide,extensions:{derivatives:true},vertexShader:mat.vertexShader,","const cut=new THREE.ShaderMaterial({side:THREE.DoubleSide,extensions:{derivatives:true},vertexShader:VS2,")
sub(" async function load(q){"," const VS2=gl?mat.vertexShader.replace('attribute vec3 g;','attribute float g;uniform vec4 fr;uniform vec2 rs;').replace('u=uv;pu=g.yz;','u=vec2(position.x/rs.x,1.-position.z/rs.y);pu=(position.xz-fr.xy)/fr.zw;').replace('mix(g.x,','mix(g,'):'';\n async function load(q){")
sub("V=new Float32Array(A*B*3),U=new Float32Array(A*B*2),K=new Float32Array(A*B*3),","V=new Float32Array(A*B*3),K=new Float32Array(A*B),")
sub("U[o*2]=X/me.R.w;U[o*2+1]=1-Z/me.R.h;K[o*3]=hBase(X,Z)-dn;K[o*3+1]=ax[a]*2/q.w;K[o*3+2]=ay[b]*2/q.h;","K[o]=hBase(X,Z)-dn;")
sub("G.setAttribute('uv',new THREE.BufferAttribute(U,2));G.setAttribute('g',new THREE.BufferAttribute(K,3));","G.setAttribute('g',new THREE.BufferAttribute(K,1));")
sub("U=new Float32Array(nv*2),K=new Float32Array(nv*3),EY","K=new Float32Array(nv),EY")
sub("U[o*2]=X/R.w;U[o*2+1]=1-Z/R.h;K[o*3]=hBase(X,Z)-dn;K[o*3+1]=i/2/F.w;K[o*3+2]=j/2/F.h;return o++","K[o]=hBase(X,Z)-dn;return o++")
sub("for(let c=0;c<3;c++){V[o*3+c]=V[p*3+c];K[o*3+c]=K[p*3+c]}","for(let c=0;c<3;c++)V[o*3+c]=V[p*3+c];")
sub("K[o*3]-=.4;U[o*2]=U[p*2];U[o*2+1]=U[p*2+1];o++;","K[o]=K[p]-.4;o++;")
sub("G.setAttribute('uv',new THREE.BufferAttribute(small?U.subarray(0,o*2):U.slice(0,o*2),2));G.setAttribute('g',new THREE.BufferAttribute(small?K.subarray(0,o*3):K.slice(0,o*3),3));","G.setAttribute('g',new THREE.BufferAttribute(small?K.subarray(0,o):K.slice(0,o),1));")
# phones: the look's code is skipped while its switches are off
sub("/*C1*/if(fine&&ns.x>0.){","/*C1*/if(fine&&ns.x>0.&&lk.x+lk.y+lk.z>0.){")
# slow card: the farther detail goes first, then reach comes in as before
sub("RC=big?2.2:1,","RC0=big?2.2:1,")
sub("let reach=1600,making=0,slow=0,tick=0;","let reach=1600,RC=RC0,making=0,slow=0,tick=0;")
sub("if(slow>40&&reach>300){reach*=.65;ask()}","if(slow>40&&reach>300){if(RC>1)RC=1;else reach*=.65;ask()}")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('slim ok')
