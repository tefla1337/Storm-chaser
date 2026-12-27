"""Ready a saved copy of the site's data for v2, before the live app writes v2's fields itself: python3 v2/make/snapshot.py SITE/data
Puts sample-words.md and our storms (pipeline/storms.py) into its app.json, by the code app_data.py uses. Safe to run twice."""
import datetime as dt
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import app_data as ad  # noqa: E402
import storms  # noqa: E402

ONLY = "--storms" in sys.argv  # the update has its own words by now, all but the storms'
f = pathlib.Path(sys.argv[1]) / "app.json"
D = json.loads(f.read_text(encoding="utf-8"))
calls = {c: s["calls"] for c, s in D["sites"].items() if s["calls"]}
for h, text in ad.sections((ROOT / "v2" / "sample-words.md").read_text(encoding="utf-8")).items():
    m = re.fullmatch(r"([\w ]+) \((\d{4}-\d\d-\d\d)\)", h)
    if m and m[2] == D["written"] and (m[1] == "Storms" or not ONLY):
        if m[1] == "Take":              # the open trip's words, in place of the cases for and against
            row = next(x for x in D["brief"]["rows"] if x.get("call") == "WATCH")
            row["take"] = re.split(r"\n\s*\n", text.strip())
            for k in ("for", "against", "shoes"):
                row.pop(k, None)
        else:
            D["overview"][ad.WORDS[m[1]]] = text
        D["sample"] = "storms" if ONLY else True          # the page says that these words are a sample
D["storms"], odd = storms.build(calls, D["overview"].get("storms"), dt.date.fromisoformat(D["today"]))
for u in (D.get("updates") or {}).get("earlier", []):
    u["storms"] = storms.build(u["calls"], u["overview"].get("storms"), ad.when(u["at"]).astimezone(ad.MT).date())[0]
f.write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(D["storms"]), "storms,", sum("name" in s for s in D["storms"]), "with words;", odd or "every block placed")
