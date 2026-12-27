# phone.py <in> <out> : phones get the computer's light, shadows, snow and rock surface once the view is held still, and use less graphics memory
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:110]);t=t.replace(a,b)
sub("on=[1,1,1,1,1],N=2048;if(!gl||small||!R3.capabilities.isWebGL2)return","on=small?[0,0,0,0,0]:[1,1,1,1,1],N=small?1024:2048;if(!gl||!R3.capabilities.isWebGL2)return")
# pictures of grain: phones ask for them only when the first still picture is due, at half size
sub("for(const[k,f]of[['gr','grain-rock'],['sw','grain-snow']])img(f+'.webp').then(i=>{","let grain=0;const grains=()=>{if(!grain++)for(const[k,f]of[['gr','grain-rock'],['sw','grain-snow']])img(f+'.webp').then(i=>{if(small){const c=document.createElement('canvas');c.width=c.height=512;c.getContext('2d').drawImage(i,0,0,512,512);i=c}")
sub("LU[k].value=t;ask()}).catch(()=>{});","LU[k].value=t;grain++;ask()}).catch(()=>{grain++})};if(!small)grains();")
sub("LU.rz.value.set(M.R.w,M.R.h);tint();lifts();LU.tz","LU.rz.value.set(M.R.w,M.R.h);if(!small)tint();lifts();LU.tz")
sub("const s=sun();if(!on[0]&&!on[2])return;","const s=sun();if(small||!on[0]&&!on[2])return;")
sub(" function pre(){"," // phones: everything the still picture needs, a piece at a time; true once it is all there. live: the computer's look on or off\n const prep=()=>{if(!small)return FINE.all.every(F=>F.mat.uniforms.nt.value&&F.ntk==!!F.fm);grains();tint();const s=sun();for(const F of FINE.all)if(!F.mat.uniforms.nt.value||F.ntk!=!!F.fm){relief(F);return false}if(grain<3)return false;if(s&&FINE.all.length)shade(s);return true},live=v=>{if(small){LU.lk.value.set(v,v,v,0);LU.la.value.x=LU.la.value.z=v}};\n function pre(){")
sub("ready:()=>FINE.all.every(F=>F.mat.uniforms.nt.value&&F.ntk==!!F.fm),","ready:prep,live,")
sub("return{quad,hide,","return{small,quad,hide,")
# lifts hang in the air on phones too: painted on the ground, the tram ran down the face of the cliff
sub("m.visible=!!on[4];scene.add(m);cab.push(m)","m.visible=small||!!on[4];scene.add(m);cab.push(m)")
sub("function pick(p,r){if(!on[4]","function pick(p,r){if(!small&&!on[4]")
sub("const H=F.fm?F.H5:H0,s=F.fm?.5:2,w=F.fm?F.w*2+1:w0,h=F.fm?F.h*2+1:h0,k=F.fm?4:1,","let H=F.fm?F.H5:H0,s=F.fm?.5:2,w=F.fm?F.w*2+1:w0,h=F.fm?F.h*2+1:h0,k=F.fm?4:1;if(small&&F.fm){const w5=w,G=new Float32Array((F.w+1)*(F.h+1));s=1;k=2;w=F.w+1;h=F.h+1;for(let j=0,o=0;j<h;j++)for(let i=0;i<w;i++)G[o++]=H[j*2*w5+i*2];H=G}const ")
# the still picture
sub("if(!g.getExtension('EXT_color_buffer_float'))return no;const fb=!!g.getExtension('EXT_float_blend');","const cf=g.getExtension('EXT_color_buffer_float');if(!cf&&!g.getExtension('EXT_color_buffer_half_float'))return no;const fb=!!cf&&!LOOKS.small&&!!g.getExtension('EXT_float_blend');")
sub("lum:1.22,max:96,","lum:1.22,max:LOOKS.small?48:96,")
sub("function sample(i){","function sample(i){LOOKS.live(1);sample2(i);LOOKS.live(0)}\n function sample2(i){")
# the pictures of the ground in 16 bits a dot instead of 32: they hold flat snow, rock and lines, not light
sub("if(rgb)t.format=THREE.RGBFormat;t.anisotropy","if(rgb)t.format=THREE.RGBFormat;if(small&&rgb===5){t.format=THREE.RGBFormat;t.type=THREE.UnsignedShort565Type}t.anisotropy")
sub("pt:{value:tx(F.cv)}","pt:{value:tx(F.cv,5)}")
sub("const T=new THREE.CanvasTexture(M.cv);T.anisotropy","const T=new THREE.CanvasTexture(M.cv);if(LOOKS.small){T.format=THREE.RGBFormat;T.type=THREE.UnsignedShort565Type}T.anisotropy")
# the lip where snow meets rock was a bright rim in the still picture
sub("N=normalize(N+vec3(e2.x,0.,e2.y)*.6*","N=normalize(N+vec3(e2.x,0.,e2.y)*(ac.x>.5?.25:.6)*")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('phone ok')
