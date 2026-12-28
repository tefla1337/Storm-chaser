# do the maps follow a changed call by themselves? takes the app's file as it is live, runs the real build step (pipeline/app_bands.py put_calls), changes every call, runs it again, and reads an open page. serve.py must be running
import json,sys,time,shutil,pathlib,re,copy
sys.path.insert(0,'../repo-main/pipeline')
import app_bands as ab
from cdp import Chrome
import allmaps as am
S=pathlib.Path('site/data'); T=pathlib.Path('../work/follow'); T.mkdir(exist_ok=True); keep=(S/'bands.json').read_bytes(); app=json.load(open('../work/app.json',encoding='utf8')); live=open('../work/livebands.json','rb').read()
def build(a): (T/'app.json').write_text(json.dumps(a)); (T/'bands.json').write_bytes(live); ab.put_calls(T); shutil.copy(T/'bands.json',S/'bands.json'); return json.load(open(T/'bands.json'))
READ="""JSON.stringify({head:shd.innerText,sum:ssum.innerText,rows:[...document.querySelectorAll('#sb .bd')].map(b=>[b.querySelector('b').textContent,b.querySelector('b').style.background,b.querySelectorAll('button').length]),labs:[...document.querySelectorAll('#lab text')].map(e=>e.textContent).filter(t=>/^\\d+\\u2013\\d+"$|^\\d+"$|^under 1"$/.test(t))})"""
new=copy.deepcopy(app); new['updates']={'at':'2026-12-29T15:05Z'}
for s in new['sites'].values():
    for c in s.get('calls') or []:
        for k in (c,c.get('rest') or {}):
            if k.get('ml'): f=2.1; k['ml']=round(k['ml']*f*2)/2; k['lo'],k['hi']=[round(k[x]*f,1) for x in('lo','hi')]; k['issued']='2026-12-29'
            if k.get('band'): k['band']=[round(x*2.1) for x in k['band']]
            if k.get('split'): k['split']=k['split'][:1]+[dict(x,share=0) for x in k['split'][1:]]; k['split'][0]=dict(k['split'][0],share=1)
bad=0
try:
    with Chrome() as c:
        for m in ('copper','winterpark','abasin','steamboat','highlands','altabird','jackson'):
            b0=build(app); t=c.tab(w=1500,h=1000); t.go(f'http://localhost:8126/maps/index.html?m={m}&show=snow'); t.till(am.READY); time.sleep(2.5); a=json.loads(t.js(READ))
            b1=build(new); t.js("DBG('bdAt=0;freshBd()');1"); time.sleep(2.5); b=json.loads(t.js(READ)); w0=[w for w in b0['maps'][m].get('call',[]) if w['t'][-1]>am.NOW]; w1=[w for w in b1['maps'][m].get('call',[]) if w['t'][-1]>am.NOW]
            if not w1: print(m,'no call of ours |',a['head'],'|',b['head'],'|',b['sum'][:90]); continue
            half=w1[0]['t'][1]; t.js(f"DBG(`SV.at='{half}';snowUI();paint()`);1"); time.sleep(1.2); h=json.loads(t.js(READ)); t.js("DBG(`SV.at='';snowUI();paint()`);1")
            say=lambda w:f"{w['in']:g}\""; ok=[say(w0[0]) in a['head'],say(w1[0]) in b['head'],'8:05\u00a0AM Tue, Dec 29 update' in b['sum'],a['labs']!=b['labs'],f"{w1[0]['likely'][0]} to {w1[0]['likely'][1]}\"" in b['sum'] if w1[0]['likely'] else True]; bad+=not all(ok)
            print(m,ok,'\n  ',a['head'],a['rows'],a['labs'][:4],'\n  ',b['head'],b['rows'],b['labs'][:4],'\n  ',b['sum'],'\n   after the first piece:',w0[0]['so_far'][1],'then',w1[0]['so_far'][1],h['labs'][:4],t.err)
            t.close()
        # a missed build: the file is ten hours old
        o=json.loads((T/'bands.json').read_text()); o['made']=o['as_of']=time.strftime('%Y-%m-%dT%H:%MZ',time.gmtime(time.time()-36000)); (S/'bands.json').write_text(json.dumps(o)); t=c.tab(w=1500,h=1000); t.go('http://localhost:8126/maps/index.html?m=jackson&show=snow'); t.till(am.READY); time.sleep(2); print('old file:',json.loads(t.js(READ))['sum'])
        (S/'bands.json').unlink(); t.go('http://localhost:8126/maps/index.html?m=jackson&show=snow'); time.sleep(6); r=json.loads(t.js(READ)); print('no file:',r['head'],r['sum'])
finally: (S/'bands.json').write_bytes(keep)
print('wrong:',bad)
