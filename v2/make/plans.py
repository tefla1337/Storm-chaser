"""Take in the ski day plans of `skiday.js`, one OUT for each run of it, and print them, to read before anyone else does.
  python3 v2/make/plans.py OUT [OUT ...]             into v2 itself, for a copy to look at: all eight mountains or nothing
  python3 v2/make/plans.py --to DIR OUT [OUT ...]    into DIR (skiday.json and the pictures), for the live app: a mountain that has no new plan keeps the one DIR holds"""
import json
import pathlib
import sys

from PIL import Image

V2 = pathlib.Path(__file__).resolve().parent.parent
ORDER = "alta snowbird jackson steamboat winter-park copper a-basin highlands".split()


def take(outs, to=None):
    new = {}
    for d in outs:
        if (d / "skiday.json").exists():
            new |= json.loads((d / "skiday.json").read_text(encoding="utf-8"))
    pictures = {f.stem[4:]: f for d in outs for f in d.glob("day-*.png")}
    new = {k: v for k, v in new.items() if k in pictures}
    if not new or (not to and sorted(new) != sorted(ORDER)):
        sys.exit(f"plans for {sorted(new)}, not for all eight; nothing is written")
    file, images = (to / "skiday.json", to) if to else (V2 / "skiday.json", V2 / "assets")
    images.mkdir(parents=True, exist_ok=True)
    for k in new:
        Image.open(pictures[k]).convert("RGB").save(images / f"day-{k}.webp", quality=80, method=6)
    all_ = (json.loads(file.read_text(encoding="utf-8")) if to and file.exists() else {}) | new
    file.write_text(json.dumps({k: all_[k] for k in ORDER if k in all_}), encoding="utf-8")
    return new


if __name__ == "__main__":
    args = sys.argv[1:]
    to = pathlib.Path(args[1]) if args[0] == "--to" else None
    for k, x in take([pathlib.Path(a) for a in args[2 if to else 0:]], to).items():
        for day, p in x["days"].items():
            print(f"== {k} {day}: {p['title']}\n   {p['say']}\n   closed: {', '.join(s['n'] for s in p['shut']) or 'none in the plan'}")
