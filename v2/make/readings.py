"""One reading of what is open and of the light, for the forecast's pages and the maps alike: python3 v2/make/readings.py SITE/data MAPS

What is open: groomed.json holds one reading a morning of each resort's own list (pipeline/app_runs.py); the newest goes into MAPS/data.json. On the live site the map's page reads
maps/status.json instead, so only a saved copy needs this half. A run that the newest reading doesn't list keeps its older one.

The light: the days table goes by light.json (pipeline/app_light.py, checked against measured sunshine), the maps' day plan by the sun at a ridge-top point in storm.json, and the
two could disagree for the same morning. Here light.json wins from 9 am to 3 pm: a flat hour in it is a flat hour in the plan. Going live, this belongs in the hourly build."""
import datetime as dt
import json
import pathlib
import sys
from zoneinfo import ZoneInfo

SUNNY = 250  # the map's own line for a sunny hour, W/m2
PLACE = {"copper": "CO070", "winterpark": "CABTP", "abasin": "SCEC2", "steamboat": "STORM", "snowmass": "SMASS", "highlands": "SMASS", "alta": "CLN", "snowbird": "CLN", "altabird": "CLN", "jackson": "JHRV"}
site, maps = map(pathlib.Path, sys.argv[1:3])


def save(f, d):
    if f.is_symlink():
        f.unlink()
    f.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


D = json.loads((maps / "data.json").read_text(encoding="utf-8"))
for m, g in json.loads((site / "groomed.json").read_text(encoding="utf-8")).items():
    if m not in D or not g["days"] or max(g["days"]) < D[m]["st"]["d"]:
        continue
    day = max(g["days"])
    new = {n: c for n, c in zip(g["runs"], g["days"][day], strict=True) if c != "-"}
    D[m]["st"] = {"d": day, "r": D[m]["st"]["r"] | new}
    print(m, day, len(new), "runs")
save(maps / "data.json", D)

S, light = (json.loads((site / f).read_text(encoding="utf-8")) for f in ("storm.json", "light.json"))
for m, x in S["maps"].items():
    turned = 0
    for h in x["hours"]:
        t = dt.datetime.fromisoformat(h["t"].replace("Z", "+00:00")).astimezone(ZoneInfo("America/Denver"))
        seen = light["days"].get(PLACE[m], {}).get(t.date().isoformat())
        if seen and 9 <= t.hour <= 15 and h.get("sun") is not None:
            word, was = seen["hours"][t.hour - 9], h["sun"]
            h["sun"] = max(was, SUNNY) if word == "good" else min(was, SUNNY - 1) if word == "flat" else was
            turned += h["sun"] != was
    print(m, turned, "hours of light changed")
save(site / "storm.json", S)
