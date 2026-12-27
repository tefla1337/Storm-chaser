# phone2.py <in> <out> : phones draw more squares, since fast.py made them quick. The four nearest as before, up to three farther ones at a smaller size, paid for with smaller far pictures
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:110]);t=t.replace(a,b)
sub("MAX=small?4:","MAX=small?7:");sub("FAR=small?1500:","FAR=small?2400:")
sub("const f=small?.6:.5,","const f=small?lite?.36:.6:.5,")
sub("lite=big&&gap({...q,H:0})>GR;","lite=(big||small)&&gap({...q,H:0})>GR;")
sub("const GR=650;","const GR=small?320:650;")
sub("if(o){if(big&&!making","if(o){if((big||small)&&!making")
sub("let H=F.fm?F.H5:H0,s=F.fm?.5:2,w=F.fm?F.w*2+1:w0,h=F.fm?F.h*2+1:h0,k=F.fm?4:1;if(small&&F.fm){","const f5=F.fm&&!(small&&F.lite);let H=f5?F.H5:H0,s=f5?.5:2,w=f5?F.w*2+1:w0,h=f5?F.h*2+1:h0,k=f5?4:1;if(small&&f5){")
sub("rt.depthTexture=new THREE.DepthTexture(N*2,N*2,THREE.UnsignedIntType)","rt.depthTexture=new THREE.DepthTexture(N*2,N*2,small?THREE.UnsignedShortType:THREE.UnsignedIntType)",2)
sub("const litTex=i=>{const Q=new THREE.Texture(i);","const litTex=i=>{if(LOOKS.small){const c=document.createElement('canvas');c.width=i.width*.8;c.height=i.height*.8;const x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(i,0,0,c.width,c.height);i=c}const Q=new THREE.Texture(i);")
sub("tol=(nr?.15:.35)","tol=small&&F.lite?(nr?.35:.8):(nr?.15:.35)")
sub("for(;k>(nr?2:4);k/=2)","for(;k>(small&&F.lite?nr?4:8:nr?2:4);k/=2)")
# a phone that went back to the lighter ground keeps to four squares
sub("const want=W.slice(0,MAX);","const MAX=small&&!ROCK.on?4:MAX0,want=W.slice(0,MAX);if(L.size>MAX){const w4=new Set(want.map(w=>w[1]));for(const[k,F]of[...L])if(L.size>MAX&&!w4.has(k)){S.on[F.j*S.nx+F.i]=null;free(F);L.delete(k)}join()}")
sub("MAX=small?7:","MAX0=small?7:")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('phone2 ok')
