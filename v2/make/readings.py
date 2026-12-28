"""One reading of what is open and of the light, for the forecast's pages and the maps alike: python3 v2/make/readings.py SITE/data MAPS

What is open: groomed.json holds one reading a morning of each resort's own list (pipeline/app_runs.py), and the live site's maps/status.json (again.sh saves it in SITE/data) the last one of
the day; the newest goes into MAPS/data.json. On the live site the map's page reads status.json itself, so only a saved copy needs this half. A run that the newest reading doesn't list keeps its older one.

The light: the days table goes by light.json (pipeline/app_light.py, checked against measured sunshine), the maps' day plan by the sun at a ridge-top point in storm.json, and the
two could disagree for the same morning. Here light.json wins from 9 am to 3 pm: a flat hour in it is a flat hour in the plan. In the hourly build pipeline/app_v2.py does this half (light()) for v2's map alone, and the page reads the lists itself."""
import datetime as dt
import json
import pathlib
import sys
from zoneinfo import ZoneInfo

SUNNY = 250  # the map's own line for a sunny hour, W/m2
PLACE = {"copper": "CO070", "winterpark": "CABTP", "abasin": "SCEC2", "steamboat": "STORM", "snowmass": "SMASS", "highlands": "SMASS", "alta": "CLN", "snowbird": "CLN", "altabird": "CLN", "jackson": "JHRV"}


def save(f, d):
    if f.is_symlink():
        f.unlink()
    f.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def lists(site, maps):
    D = json.loads((maps / "data.json").read_text(encoding="utf-8"))
    live = json.loads((site / "status.json").read_text(encoding="utf-8")) if (site / "status.json").exists() else {}  # read all day, where groomed.json has the mornings
    for m, g in json.loads((site / "groomed.json").read_text(encoding="utf-8")).items():
        if m not in D or not g["days"]:
            continue
        day = max(g["days"])
        got = [(D[m]["st"]["d"], D[m]["st"])]
        got.append((day, {"r": {n: c for n, c in zip(g["runs"], g["days"][day], strict=True) if c != "-"}}))
        if m in live:
            got.append((live[m]["d"], live[m]))
        st = {"r": {}}
        for d, x in sorted(got, key=lambda q: q[0]):
            st = st | x | {"d": d, "r": st["r"] | x["r"]}
        # the last morning a run closed now was open, so wind or patrol can be told from a run that has not opened yet; the live status.json will carry this itself
        # an older day's string is shorter: runs listed since are added at the end
        seen = {n: d for d in sorted(g["days"]) for n, c in zip(g["runs"], g["days"][d], strict=False) if c in "gpoh"} | st.get("seen", {})
        st["seen"] = {n: d for n, d in seen.items() if st["r"].get(n) == "c"}
        D[m]["st"] = st
        print(m, st["d"], len(st["r"]), "runs,", len(st["seen"]), "closed ones open lately")
    save(maps / "data.json", D)
    save(maps / "status.json", {m: x["st"] for m, x in D.items()})  # the page asks for this file too, and it would win


def light(site, to):
    """storm.json with the days table's light, written to `to`."""
    S, sun = (json.loads((site / f).read_text(encoding="utf-8")) for f in ("storm.json", "light.json"))
    for m, x in S["maps"].items():
        turned = 0
        for h in x["hours"]:
            t = dt.datetime.fromisoformat(h["t"].replace("Z", "+00:00")).astimezone(ZoneInfo("America/Denver"))
            seen = sun["days"].get(PLACE[m], {}).get(t.date().isoformat())
            if seen and 9 <= t.hour <= 15 and h.get("sun") is not None:
                word, was = seen["hours"][t.hour - 9], h["sun"]
                h["sun"] = max(was, SUNNY) if word == "good" else min(was, SUNNY - 1) if word == "flat" else was
                turned += h["sun"] != was
        print(m, turned, "hours of light changed")
    save(to, S)


if __name__ == "__main__":
    site, maps = map(pathlib.Path, sys.argv[1:3])
    lists(site, maps)
    light(site, site / "storm.json")
