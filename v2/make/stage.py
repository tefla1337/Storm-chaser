"""Make v2's copy of the storm map's page: python3 v2/make/stage.py MAPS OUT   (MAPS: folder `maps/` of branch `storm-maps`; OUT: the file to write, beside MAPS' files)

The page itself isn't ours to change, so nothing is edited by hand here: this puts a few rules and stage.js into a copy of its index.html. If a line it looks for has changed, it stops."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
src, out = pathlib.Path(sys.argv[1]) / "index.html", pathlib.Path(sys.argv[2])
h = src.read_text(encoding="utf-8")


def put(was, now, n=1):
    global h
    if h.count(was) != n:
        sys.exit(f"the map's page has {h.count(was)} of this, not {n}: {was[:80]}")
    h = h.replace(was, now)


CSS = """<style>
html,body{height:100%;margin:0;overflow:hidden;background:#5b8fd0}
body>*:not(#map):not(#stgx){display:none!important}
#map{position:fixed!important;inset:0;width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;margin:0!important;border:0!important;border-radius:0!important}
#stgx>*{display:none!important}
#stgx>#spot:not([hidden]){display:block!important;position:fixed;z-index:9;left:12px;bottom:12px;width:min(340px,calc(100% - 24px));max-height:calc(100% - 84px);overflow:auto;margin:0;padding:10px 14px 14px;border:0;border-radius:8px;background:var(--bg,#fff);box-shadow:0 6px 28px #0006}
#spot .out{display:block;margin:8px 0;padding:12px 14px;border-radius:6px;background:#12382e;color:#fff;font-weight:600;text-decoration:none}
#load{color:#fff}
/* on a phone the card holds the name and the video; the page prints the rest under the map */
@media(max-width:560px){#spot>p,#spot .vt{display:none!important}#spot h2{margin-bottom:4px!important}#map #sky,#map .pad,#v2{display:none}#map .look{top:64px;left:12px}}
</style>
<script>/* A saved copy of the data is read as of when it was saved, or its forecast would count as stale */
{const at=+new URLSearchParams(location.search).get('at'),R=Date;if(at){const t0=performance.now();window.Date=class extends R{constructor(...a){a.length?super(...a):super(at+performance.now()-t0)}static now(){return at+performance.now()-t0}}}}</script>
"""
put("</head>", CSS + "</head>")
# nothing of the viewer's own saved choices is read or written: the page around the map decides
put("localStorage.wind6||", "null||", 2)
put("const keep=()=>{if(!EM)", "const keep=()=>{if(0)")
put(".then(SPOT.arrived)", "")
# the snow is a tint over the ground, not a coat of paint, in the colors v2's tables have for the same inches
put("px(b.c,200)", "px(b.c.map((v,i)=>v*.55+[150,195,255][i]*.45|0),120)")
put("edge=px([20,40,60],150)", "edge=px([20,40,60],60)")
put("const RAMP=[[0,'#fff6c8'],[1,'#d5ea94'],[2,'#86d29a'],[3,'#40c4c6'],[4,'#3d9fec'],[5,'#2f64d8'],[6,'#4b37b4'],[8,'#7f249e'],[11,'#b8187e'],[15,'#dc2f4f'],[22,'#ff8a3c']]", "const RAMP=[[0,'#f3f9fd'],[2,'#c5e1f6'],[4.5,'#84c1f0'],[8,'#3a8ae0'],[12,'#1d2f86'],[17,'#861a9c'],[22,'#ff5a92']]")
tail = "</script>"
i = h.index("async function getBD()")
j = h.index(tail, i)
if h[:j].rstrip()[-1] != "}":
    sys.exit("the map's script no longer ends in a block")
k = h[:j].rstrip().rindex("}")
h = h[:k] + "\n" + (HERE / "stage.js").read_text(encoding="utf-8") + h[k:]
out.write_text(h, encoding="utf-8")
print(out, len(h) // 1000, "kB")
