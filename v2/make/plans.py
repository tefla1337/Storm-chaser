"""Take the ski day plans of `skiday.js` into v2: python3 v2/make/plans.py OUT [OUT ...]   (one OUT for each run of skiday.js). Prints each plan, to read before anyone else does."""
import json
import pathlib
import sys

from PIL import Image

V2 = pathlib.Path(__file__).resolve().parent.parent
ORDER = "alta snowbird jackson steamboat winter-park copper a-basin highlands".split()
all_ = {}
for d in map(pathlib.Path, sys.argv[1:]):
    all_ |= json.loads((d / "skiday.json").read_text(encoding="utf-8"))
if sorted(all_) != sorted(ORDER):
    sys.exit(f"plans for {sorted(all_)}, not for all eight; nothing is written")
for d in map(pathlib.Path, sys.argv[1:]):
    for f in d.glob("day-*.png"):
        Image.open(f).convert("RGB").save(V2 / "assets" / f"{f.stem}.webp", quality=80, method=6)
(V2 / "skiday.json").write_text(json.dumps({k: all_[k] for k in ORDER}), encoding="utf-8")
for k in ORDER:
    for day, p in all_[k]["days"].items():
        print(f"== {k} {day}: {p['title']}\n   {p['say']}\n   closed: {', '.join(s['n'] for s in p['shut']) or 'none in the plan'}")
