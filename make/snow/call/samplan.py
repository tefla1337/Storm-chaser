# the ski plan view, today's page against the new one: same words, lists and picture on every mountain?
import json,sys,time,io,base64,numpy as np
from PIL import Image
from cdp import Chrome
D=json.load(open('../map-copy/maps/data.json',encoding='utf8')); ids=['hd','sum','list','key','fsay','read','hxl','day','wind']
TXT="JSON.stringify(Object.fromEntries("+json.dumps(ids)+".map(i=>[i,document.getElementById(i)?.innerText??null])))"
LAB="JSON.stringify([...document.querySelectorAll('#lab text')].map(e=>e.textContent+' '+Math.round(e.getBoundingClientRect().x)+','+Math.round(e.getBoundingClientRect().y)))"
def one(c,u,k):
    t=c.tab(**k); t.go(u); t.till("document.querySelector('#map canvas')?.dataset.drawn"); time.sleep(9); r=[json.loads(t.js(TXT)),json.loads(t.js(LAB))]
    b=t.js("(()=>{const r=document.querySelector('#map canvas').getBoundingClientRect();return [r.x,r.y+scrollY,r.width,r.height]})()"); t.js("document.querySelector('#lab').style.visibility='hidden';1")
    p=t('Page.captureScreenshot',format='png',captureBeyondViewport=True,clip=dict(x=b[0],y=b[1],width=b[2],height=b[3],scale=1))['data']; r.append(np.asarray(Image.open(io.BytesIO(base64.b64decode(p))).convert('RGB')).astype(int)); r.append((t.err[:2],[x.split('/')[-1] for x in t.bad])); t.close(); return r
with Chrome() as c:
    for m in sys.argv[1:] or [k for k in D if 'areas' in D[k]]:
        for n,k in {'pc':dict(w=1500,h=1000),'phone':dict(w=390,h=844,dpr=2,phone=1)}.items():
            q=f'?m={m}&day=0&wind=6'; a=one(c,'http://localhost:8126/old/index.html'+q,k); b=one(c,'http://localhost:8126/maps/index.html'+q,k)
            dif=[i for i in ids if a[0][i]!=b[0][i]]; g=np.abs(a[2]-b[2]).max(2) if a[2].shape==b[2].shape else None
            if g is not None: Image.fromarray(np.hstack([a[2],b[2],np.repeat(np.minimum(255,g*4)[...,None],3,2)]).astype('uint8')).save(f'../work/plan-{m}-{n}.png')
            print(m,n,'| words differ:',dif,[ (a[0][i][:120],b[0][i][:120]) for i in dif][:2],'| labels only in old',[x for x in a[1] if x not in b[1]],'only in new',[x for x in b[1] if x not in a[1]],'| picture:',None if g is None else f'{(g>12).mean()*100:.2f}% of dots differ, mean {g.mean():.2f}','| filled',[i for i in ids if a[0][i]],b[3],flush=True)
