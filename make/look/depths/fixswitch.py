# fixswitch.py <file in> <file out>: for a page (or desk.py) that already has the half-meter ground: a build stops when the mountain is switched under it. Before, it could read the map after it was cleared and log "finer TypeError"
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a);t=t.replace(a,b)
r("if(small||!S||!S.fine)return;","if(small||!M||!S||!S.fine)return;")
r("const ok=async()=>{await rest();return n0==seq&&!F.gone}","const me=M,ok=async()=>{await rest();return n0==seq&&M===me&&!F.gone}")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('ok')
