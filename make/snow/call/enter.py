# the way into the mountain from the page's picture and back: python enter.py [phone] [calm]   serve.py must be running
import sys,time,json
from cdp import Chrome
ph='phone' in sys.argv; calm='calm' in sys.argv
REC="""window.G=[];window.W=F.contentWindow;window.st=()=>JSON.parse(W.DBG("JSON.stringify([cam.fov,...cam.position.toArray(),...ctl.target.toArray(),cam.view&&cam.view.enabled?[cam.view.fullWidth,cam.view.fullHeight,cam.view.offsetX,cam.view.offsetY,cam.view.width,cam.view.height]:0,FV,homing,entering,IN,box.clientWidth,box.clientHeight])"));
window.rec=ms=>new Promise(r=>{G=[];const t0=performance.now(),go=()=>{const t=performance.now()-t0;G.push([Math.round(t),...st()]);t<ms?W.requestAnimationFrame(go):r(G.length)};go()});1"""
R=lambda s:[round(v,2) if isinstance(v,(int,float)) else v for v in s]
with Chrome() as c:
    t=c.tab(w=390 if ph else 1200,h=760,dpr=2 if ph else 1,phone=ph)
    if calm: t('Emulation.setEmulatedMedia',features=[{'name':'prefers-reduced-motion','value':'reduce'}])
    t.go('http://localhost:8126/frame.html'); print('sharp',t.till("LOG.some(l=>l[0]=='map-sharp')")); 
    if ph: t.js("b.style.width='390px';v.style.cssText+='left:0;top:60px;width:390px;height:219px';fr();1"); time.sleep(.6)
    t.js(REC); s0=t.js('st()'); print('at the picture',R(s0)); t.shot('../work/en0.jpg')
    def run(m,ms,ex='1'): t.js('LOG.length=0;1'); n=t.js(f"(async()=>{{const T=performance.now();window.T0=T-t0;say({m});const p=rec({ms});{ex};return await p}})()"); g=t.js('G'); d=[g[i+1][0]-g[i][0] for i in range(len(g)-1)]; mv=[x for x in g if x[1:8]!=g[-1][1:8]]; print(m,'frames',n,'longest',max(d),'| moving until',mv[-1][0] if mv else 0,'ms |',t.js("LOG.map(l=>[l[0],Math.round(l[1]-T0)])")); return g
    g=run("{type:'map-enter'}",2000)
    for k in(.1,.3,.5,.8): x=min(g,key=lambda q:abs(q[0]-1300*k)); print('  ',x[0],'fov',round(x[1],1),'box',[round(v) for v in x[8]] if x[8] else 0,'IN',round(x[12],2))
    s1=t.js('st()'); print('inside',R(s1)); t.shot('../work/en1.jpg')
    t.js("b.style.width=parseInt(b.style.width||1180)-40+'px';fr();1"); time.sleep(.5); print('after a resize inside',R(t.js('st()'))[7:])
    t.js("b.style.width=parseInt(b.style.width)+40+'px';fr();1"); time.sleep(.5)
    g=run("{type:'map-home'}",1600); s2=t.js('st()'); print('back, off by',max(abs(a-b) for a,b in zip(s0[:7],s2[:7])),'view same',s0[7]==s2[7],R(s2)[8:]); t.shot('../work/en2.jpg')
    # a drag on the way in takes over
    g=run("{type:'map-enter'}",2600,"setTimeout(()=>{const q=W.document.querySelector('#map canvas'),e=(k,x,y)=>q.dispatchEvent(new W.PointerEvent(k,{pointerId:1,pointerType:'mouse',button:0,buttons:1,clientX:x,clientY:y,bubbles:true,cancelable:true}));e('pointerdown',180,300);let i=0;const h=W.setInterval(()=>{e('pointermove',180+6*++i,300);if(i>20){W.clearInterval(h);e('pointerup',300,300)}},16)},500)")
    j=max((sum((a-b)**2 for a,b in zip(g[i+1][2:5],g[i][2:5]))**.5/max(1,g[i+1][0]-g[i][0]),g[i][0]) for i in range(len(g)-1)); print('fastest camera move',round(j[0],2),'m a ms at',j[1]); print('after the drag',R(t.js('st()'))); t.shot('../work/en3.jpg')
    # home while still on the way in
    run("{type:'map-home'}",1600); g=run("{type:'map-enter'}",2600,"setTimeout(()=>say({type:'map-home'}),400)"); s3=t.js('st()'); print('turned round on the way in, off by',max(abs(a-b) for a,b in zip(s0[:7],s3[:7])),s0[7]==s3[7],R(s3)[8:]); print('errors',t.err,t.bad)
