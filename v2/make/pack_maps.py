"""Put the live map into v2's artifact: python3 v2/make/pack_maps.py MAPS OUT/maps   (MAPS: folder `maps/` of branch `storm-maps`, with stage.html made by stage.py)

The maps are 8,000 files and 800 MB; an artifact holds 512 files and 256 MB. So a mountain's own files go into one, two squares of its close-up ground into another, and a few lines
at the top of stage.html hand them out. Packed files are named .wasm only because an artifact won't hand a page a .bin.
Left out: the other snow depths, the aerial photos, five of the eight hours of light (the nearest hour kept stands in), Snowmass's close-up ground, and 3D rock except at Jackson and
in the squares that hold a named jump, cliff or chute. The live site needs none of this."""
import json
import pathlib
import re
import shutil
import sys

src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
ONLY = sys.argv[3].split(",") if len(sys.argv) > 3 else None  # a copy with some of the mountains; v2 is told which through here.js
out.mkdir(parents=True)
BASE = ("h.bin", "tr.bin", "snow.jpg", "wind.png", "flow.png", "soft.png", "sun.png", "woods.png", "tiles.json", "fine.json", "tint.webp", "lit-cloud.webp")
LIT = ("lit-10.webp", "lit-12.webp", "lit-15.webp")
ALL_ROCK = ONLY or ("jackson",)
SQUARE = 768  # meters


def pack(to, fs):
    """One file of many: the length of the list, the list of names and sizes, then the files."""
    head = json.dumps([[f.name, f.stat().st_size] for f in fs], separators=(",", ":")).encode()
    (out / to).write_bytes(len(head).to_bytes(4, "little") + head + b"".join(f.read_bytes() for f in fs))


data, spots, rock = (json.loads((src / f).read_text()) for f in ("data.json", "local.json", "cliffs.json"))
for m in ONLY or data:
    pack(f"{m}-base.wasm", [f for k in BASE if (f := src / f"{m}-{k}").exists()])
    for k in LIT:
        shutil.copy(src / f"{m}-{k}", out / f"{m}-{k}")
    if m in rock and m not in ALL_ROCK:
        near = {f"{int(s['x'] // SQUARE)}_{int(s['y'] // SQUARE)}" for s in spots.get(m, [])}
        rock[m] = [t for t in rock[m] if t in near]
    for t in rock.get(m, []):
        for k in ("cliff", "rock3"):  # rock3: the same rock, lighter, for phones
            shutil.copy(src / f"{m}-t{t}-{k}.bin", out / f"{m}-t{t}-{k}.wasm")
    pairs = {}
    for f in src.glob(f"{m}-t[0-9]*") if m != "snowmass" else ():  # the close-up ground of the one mountain that isn't skied
        a, b, k = re.fullmatch(rf"({m}-t\d+)_(\d+)-(.+)", f.name).groups()
        if k not in ("cliff.bin", "rock3.bin") and not k.startswith("photo") and (not k.startswith("lit") or k in (*LIT, "lit-cloud.webp")):
            pairs.setdefault(f"{a}_{int(b) // 2 * 2}", []).append(f)
    for t, fs in pairs.items():
        pack(f"{t}.wasm", sorted(fs))
(out / "cliffs.json").write_text(json.dumps(rock, separators=(",", ":")))
for f in ("data.json", "status.json", "local.json", "three.min.js"):
    shutil.copy(src / f, out / f)
for f in (*src.glob("barlow*"), *src.glob("trees*"), *src.glob("grain-*")):
    shutil.copy(f, out / f.name)
if ONLY:
    (out.parent / "here.js").write_text(f"window.MAPS_HERE = {json.dumps(ONLY)};\nif (!location.hash) history.replaceState(null, \"\", \"#proposal\"); // this copy opens on what it proposes\n")
    page = out.parent / "index.html"
    p = page.read_text(encoding="utf-8")
    assert p.count('<script src="atlas.js">') == 1, "index.html loads atlas.js another way now"
    page.write_text(p.replace('<script src="atlas.js">', '<script src="here.js"></script>\n<script src="atlas.js">'), encoding="utf-8")
(out / "depths.json").write_text("{}")
h = (src / "stage.html").read_text(encoding="utf-8")
was = "DP[S.m]?x.replace("
assert h.count(was) == 1, "the map's page names its light another way now"
h = h.replace(was, "1?x.replace(")
SHIM = """<script>/* Many files packed into one for the artifact (make/pack_maps.py) */
{const got={},real=fetch.bind(window),T=/^(.*-t\\d+_)(\\d+)-(?!cliff|rock3)(.+)$/,B=/^([a-z]+)-(BASE_)$/,NEAR={8:10,9:10,11:12,13:12,14:15},
near=u=>typeof u=='string'?u.replace(/-lit-(\\d+)\\.webp$/,(a,h)=>`-lit-${NEAR[h]||h}.webp`).replace(/-(cliff|rock3)\\.bin$/,'-$1.wasm'):u,
at=u=>{if(typeof u!='string')return;let q=T.exec(u);if(q)return q[1]+(q[2]&~1)+'.wasm';q=B.exec(u);return q&&q[1]+'-base.wasm'},
part=async u=>{const t=at(u),b=await(got[t]||=real(t).then(r=>{if(!r.ok)throw Error(t);return r.arrayBuffer()}).catch(e=>{delete got[t];throw e}).finally(()=>setTimeout(()=>delete got[t],2e4))),n=new DataView(b).getUint32(0,true);let o=4+n;for(const[a,z]of JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)))){if(a==u)return new Blob([new Uint8Array(b,o,z)],{type:/webp$/.test(u)?'image/webp':/jpg$/.test(u)?'image/jpeg':'image/png'});o+=z}return null};
window.fetch=async(u,o)=>{u=near(u);if(!at(u))return real(u,o);const b=await part(u);return b?new Response(b):new Response('',{status:404})};
const P=HTMLImageElement.prototype,D=Object.getOwnPropertyDescriptor(P,'src');Object.defineProperty(P,'src',{...D,set(u){u=near(u);if(!at(u))return D.set.call(this,u);part(u).then(b=>{if(!b)throw 0;const x=URL.createObjectURL(b);this.addEventListener('load',()=>URL.revokeObjectURL(x),{once:true});D.set.call(this,x)}).catch(()=>this.dispatchEvent(new Event('error')))}})}</script>
""".replace("BASE_", "|".join(map(re.escape, BASE)))
assert h.count("<head>") == 1
(out / "stage.html").write_text(h.replace("<head>", "<head>" + SHIM), encoding="utf-8")
fs = [f for f in out.rglob("*") if f.is_file()]
print(len(fs), "files,", round(sum(f.stat().st_size for f in fs) / 1e6, 1), "MB")
