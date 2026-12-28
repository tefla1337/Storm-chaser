# opens every mountain in the review copy of the live map and compares what it shows with the snowfall sum done again here. serve.py must be running
import json,re,sys,time,numpy as np
from PIL import Image
from cdp import Chrome
MD='../map-copy/maps/'; D=json.load(open(MD+'data.json',encoding='utf8')); BD=json.load(open('site/data/bands.json')); NOW=time.strftime('%Y-%m-%dT%H:%MZ',time.gmtime()); U='http://localhost:8126/maps/index.html'
def pts(s): return [np.array(re.findall(r'[-\d.]+',m),float).reshape(-1,2) for m in s.split('M')[1:]] if isinstance(s,str) else [np.array(l,float) for l in s]
def expect(m,inch):       # inches for every named area and base, from one amount at the stake
    d=D[m]; B=BD['maps'][m]; a=np.asarray(Image.open(MD+m+'-h.png').convert('RGB')).astype(float); h=d['lo']+(a[...,0]*256+a[...,1])*d['q']; ny,nx=h.shape; cs=d['cs']
    def bil(G,i,j):
        i=np.clip(i,0,G.shape[1]-1.001); j=np.clip(j,0,G.shape[0]-1.001); a=i.astype(int); b=j.astype(int); u=i-a; v=j-b; return (G[b,a]*(1-u)+G[b,a+1]*u)*(1-v)+(G[b+1,a]*(1-u)+G[b+1,a+1]*u)*v
    q=Image.open(MD+m+'-soft.png').size; w,H=q[0],q[1]//8; I,J=np.meshgrid(np.arange(w),np.arange(H)); z=bil(h,(2*I+.5)*10/cs-.5,(2*J+.5)*10/cs-.5)*3.28084
    for _ in range(2):
        for ax in(1,0): z=sum(np.take(z,np.clip(np.arange(z.shape[ax])+k,0,z.shape[ax]-1),ax) for k in range(-2,3))/5
    c=B.get('curve'); E=(lambda f:np.interp(f,*zip(*c))) if c else (lambda f:np.clip(1+B['g']*(f-B['ref'])/1000,.4,1.6))
    V=inch*E(z)/E(B['stake'][2]); at=lambda x,y:bil(V,(np.asarray(x,float)/10-.5)/2,(np.asarray(y,float)/10-.5)/2); runs={}; [runs.setdefault(r[0],[]).extend(pts(r[1])) for r in d['runs']]; out={}
    for A in d['areas']:
        t=n=0
        for r in A['r']:
            for l in runs.get(r,[]): k=np.hypot(*(l[1:]-l[:-1]).T); p=(l[1:]+l[:-1])/2; t+=(k*at(p[:,0],p[:,1])).sum(); n+=k.sum()
        out[A['n']]=t/n if n else float(at(A['x'],A['y']))
    return out,{b[0]:float(at(b[1],b[2])) for b in d['bases']},(V.min(),V.max())
OVER="""(()=>{const r=[...document.querySelectorAll('#lab rect')].map(e=>e.getBoundingClientRect()).filter(b=>b.width>14&&b.height>9),o=[];for(let i=0;i<r.length;i++)for(let j=i+1;j<r.length;j++){const a=r[i],b=r[j],x=Math.min(a.right,b.right)-Math.max(a.left,b.left),y=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(x>1.5&&y>1.5&&!(a.left>=b.left-1&&a.right<=b.right+1)&&!(b.left>=a.left-1&&b.right<=a.right+1))o.push([Math.round(x),Math.round(y)])}return [r.length,o.length]})()"""
READY="document.querySelector('#map canvas')?.dataset.drawn"
if __name__=='__main__':
    worst=0
    with Chrome() as c:
        for m in sys.argv[1:] or [k for k in D if 'areas' in D[k]]:
            name=D[m].get('nm') or m; calls=[w for w in BD['maps'][m].get('call',[]) if w['t'][-1]>NOW]
            for wide,(w,h,dpr,ph) in {'pc':(1500,1000,1,0),'phone':(390,844,2,1)}.items():
                t=c.tab(w=w,h=h,dpr=dpr,phone=ph); t.go(f'{U}?m={m}&show=snow'); first=t.till(READY); time.sleep(3)
                for k in calls or [None]:
                    if k: t.js(f"DBG(`SV.win='{k['first']}';SV.at='';snowUI();paint()`);1"); time.sleep(1.2)
                    j=t.js("DBG(`(()=>{const F=surface();return {n:JSON.stringify(Object.fromEntries(M.R.areas.map((a,i)=>[a.n,areaVal?areaVal(a,F):null])))}})()`)") if 0 else None
                    s=t.js("""JSON.stringify({head:shd.innerText,sum:ssum.innerText,pick:[...smod.querySelectorAll('button')].map(b=>b.textContent+(b.getAttribute('aria-pressed')=='true'||b.classList.contains('on')?'*':'')),storm:[...sday.querySelectorAll('button')].map(b=>b.textContent),rows:[...sb.querySelectorAll('.bd')].map(r=>[r.querySelector('b').textContent,[...r.querySelectorAll('.rn')].map(b=>+b.dataset.a-1)]),map:[...document.querySelectorAll('#lab text')].map(e=>e.textContent),areas:DBG('M.R.areas.map(a=>a.n)')})"""); s=json.loads(s); over=t.js(OVER); msg=''
                    if k:
                        A,Bs,(lo,hi)=expect(m,k['in']); off=[]
                        for band,idx in s['rows']:
                            q=[float(v) for v in re.findall(r'[\d.]+',band)]; a_,b_=(q[0],q[1]) if len(q)>1 else (0,q[0]) if 'under' in band.lower() else (q[0],99)
                            off+=[max(a_-A[s['areas'][i]],A[s['areas'][i]]-b_,0) for i in idx]
                        shown=sum(len(r[1]) for r in s['rows']); worst=max([worst,*off]); base={b:round(v,1) for b,v in Bs.items()}
                        msg=f"areas {shown}/{len(A)}, most outside its band {max(off):.3f} in; {lo:.1f}-{hi:.1f}; bases {base}"
                    print(f"{m} {wide} {k and k['first']} {k and k['in']} | {s['head']} | {s['pick']} {s['storm']} | {msg} | labels {over[0]}, overlapping {over[1]} | errors {t.err[:2]} {[b.split('/')[-1] for b in t.bad][:4]} | first picture {first}s\n   {s['sum'][:230]}",flush=True)
                    t.shot(f"../work/all-{m}-{wide}{'-'+k['first'] if k else ''}.jpg")
                t.close()
    print('worst',round(worst,4))
