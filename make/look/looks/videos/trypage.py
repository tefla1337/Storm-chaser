# trypage.py <page after clips.py> <out>: the same page as a trial, with its own names file and a note on top
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:80]);t=t.replace(a,b)
r("fetch('local.json')","fetch('local-try.json')")
r('<title>Where the wind leaves snow</title>','<title>Trial: videos on the jumps and cliffs</title>')
r('<p id="exp"><a href="../">Back to the forecast</a>','<p id="exp"><b>Trial page: videos on the known jumps, cliffs and chutes.</b> The live maps don’t have this yet.</p><p id="exp"><a href="../">Back to the forecast</a>'.replace('<p id="exp"><b>Trial','<p style="max-width:none;margin:-8px 0 20px;padding:8px 12px;border-radius:6px;background:#fff;color:#13211d"><b>Trial'))
open(sys.argv[2],'w',encoding='utf-8').write(t);print('try ok')
