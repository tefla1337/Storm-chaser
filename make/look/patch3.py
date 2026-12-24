# page words for the tree-shaded Sun view (RULE-12.md). patch3.py <in maps> <out maps>. Works on any later page: it touches two sentences and nothing else.
import sys
s=open(sys.argv[1]+'/index.html').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r("Times are for a clear day, from the shape of the ground. Dense trees are left uncolored because they shade the snow themselves.","Times are for a clear day, from the shape of the ground alone, so trees can mean less sun than the times say. The Sun colors on the map do count tree shade. Dense forest is left uncolored.")
r("<p><b>Soft and deep are different.</b>","<p><b>Tree shade is in the Sun view, not in the ski plan.</b> Laser scans show where each tree stands, and we guess a fifth of the light gets through. The plan’s picks moved when we nudged that guess, so the plan still goes by the ground alone. Bare aspens let more light through than we draw.</p>\n<p><b>Soft and deep are different.</b>")
r("check whether a ridge blocks it, and work out how directly it hits each slope.</p>","check whether a ridge blocks it, and work out how directly it hits each slope. The map’s Sun colors also count the trees beside a run; this picture doesn’t.</p>")
open(sys.argv[2]+'/index.html','w').write(s)
