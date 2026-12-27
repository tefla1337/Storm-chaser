# lines.py <index.html> <out> : run lines on the finer squares as ribbons (lines.js beside this file), on every mountain, computers and phones
import sys,os
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]);t=t.replace(a,b)
r("LOOKS.pre();TREES.cull();f(a,b)","LOOKS.pre();TREES.cull();LINES.pre();f(a,b)")
r("window.TREES=TREES;",'\n'+open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lines.js'),encoding='utf-8').read()+"window.LINES=LINES;window.TREES=TREES;")
r(" if(rated){ln(m.paths,'#fff',26);"," const rib=o&&LINES.on;if(rib){}else if(rated){ln(m.paths,'#fff',26);")
r("{const P=locals().filter(l=>l.P).map(l=>l.P);if(P.length)","{const P=rib?[]:locals().filter(l=>l.P).map(l=>l.P);if(P.length)")
r("sel.flatMap(i=>[m.paths[i],...m.zs","sel.flatMap(i=>[...(rib?[]:[m.paths[i]]),...m.zs")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('lines ok',len(t))
