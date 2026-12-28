"""The season so far, for v2's Look back page: every finished storm we gave a number for, how that number moved, what the stakes
reported, and the ski days logged. Read from live/*.csv and written to season.json. Run: python3 v2/make/season.py scored_snow.csv > v2/season.json
(scored_snow.csv is scores/scored_snow.csv on branch obs; without it the NBM column stays empty.)

Beside each of our numbers sits what the models had for the same mornings when we wrote it: NBM from scored_snow.csv, the Weather Service from its own rows in
forecasts.csv (its grid, the last one that day), and the European and American ensembles from the row's note, where the update wrote down Utah's chart
("ENS ~11 GEFS ~27"). A number the update didn't write down stays out.

Same rules as pipeline/score_forecasts.py: rows of one site whose mornings overlap or touch are one storm, and its final call is the
last row written before the storm's first morning that covers all of it. A same-day revision replaces the row before it."""
import csv
import json
import re
import sys
from datetime import date, timedelta

SITES = ["CLN", "JHRV", "STORM", "CABTP", "CO070", "SCEC2", "SMASS"]


def rows(name):
    with open(f"live/{name}.csv", newline="") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def after(day, n=1):
    return (date.fromisoformat(day) + timedelta(n)).isoformat()


reports = json.load(open("pipeline/obs.json"))["reports"]
fell = {}
for r in rows("reported"):
    for c in SITES:
        slug = next(x["slug"] for x in reports[c] if x["primary"])
        if r["resort"] == slug and r["kind"] == "reported" and (r["window"] or "report") == "report" and r["snow_24h"] != "":
            fell.setdefault(c, {})[r["morning"]] = float(r["snow_24h"])

def number(x):
    return round(float(x), 1) if x not in ("", None) else None


nbm, old = {}, {}
if len(sys.argv) > 1:
    with open(sys.argv[1], newline="") as f:
        for r in csv.DictReader(f):
            if r["source"] == "system" and r["nbm_snow"]:
                k = (r["site"], r["issued"], r["snow_from"], r["snow_to"])
                nbm[k], old[k] = number(r["nbm_snow"]), r["nbm_old_point"] == "True"
nws = {(r["site"], r["issued"], r["snow_from"], r["snow_to"]): number(r["snow_ml"]) for r in rows("forecasts") if r["source"] == "nws" and r["snow_ml"] and r["note"].startswith("grid")}


def beside(c, d, g, note, again):
    """What the others had that day for the same mornings. again: a later look that day, whose NBM is the one its note names (the scorer keeps the morning's)."""
    k = (c, d, g["first"], g["last"])
    said = {"nbm": nbm.get(k), "nws": nws.get(k)}
    for name, code in (("euro", "ENS"), ("amer", "GEFS")):
        m = re.search(rf"\b{code} ~?(\d+(?:\.\d+)?)", note)
        said[name] = number(m[1]) if m else None
    if again and (m := re.search(r"\b(?:Blend|NBM) (?:\d+z )?(?:[\d.+]+=)?(\d+(?:\.\d+)?)in", note)):
        said["nbm"] = number(m[1])
    if old.get(k):
        said["far"] = True  # NBM still read a few miles from the resort: shown, never averaged
    return {n: v for n, v in said.items() if v is not None}


storms = []
for c in SITES:
    mine = [r for r in rows("forecasts") if r["site"] == c and (r["source"] or "system") == "system" and r["snow_lo"] and r["snow_from"] and r["snow_ml"]]
    mine.sort(key=lambda r: r["snow_from"])
    groups = []
    for r in mine:
        if groups and r["snow_from"] <= after(groups[-1]["last"]):
            groups[-1]["rows"].append(r)
            groups[-1]["last"] = max(groups[-1]["last"], r["snow_to"])
        else:
            groups.append({"first": r["snow_from"], "last": r["snow_to"], "rows": [r]})
    for g in groups:
        whole = [r for r in g["rows"] if r["issued"] < g["first"] and (r["snow_from"], r["snow_to"]) == (g["first"], g["last"])]
        days = [after(g["first"], i) for i in range((date.fromisoformat(g["last"]) - date.fromisoformat(g["first"])).days + 1)]
        got = [fell.get(c, {}).get(d) for d in days]
        if not whole or None in got:
            continue
        # the file is in the order it was written, so the last row of a day is that day's latest
        by_day = {r["issued"]: r for r in whole}
        calls = [{"day": d, "ml": float(r["snow_ml"]), "lo": float(r["snow_lo"]), "hi": float(r["snow_hi"]), **beside(c, d, g, r["note"], sum(x["issued"] == d for x in whole) > 1)} for d, r in sorted(by_day.items())]
        storms.append({"site": c, "first": g["first"], "last": g["last"], "calls": calls, "got": round(sum(got), 1), "days": dict(zip(days, got))})

# what the page says of a ski day: how the snow, light and lifts were. Who was along and how the score was settled stay in the log
ASIDE = re.compile(r"companion|friend|partner|\bwith (?:a|my|their)\b|score|not given|overall|better than|side about|^was \d|^\d for", re.I)
skied = [
    {"day": r["ski_from"], "did": r["did"], "where": r["where"], "worth": r["worth"], "note": "; ".join(x for x in r["note"].split("; ") if not ASIDE.search(x))}
    for r in rows("decisions")
    if r["kind"] == "did"
]
# Aspen Highlands, where Aybars skis: its own report beside Snowmass's, which stays the one we grade (Aybars, Dec 26 2026)
high = {r["morning"]: r for r in rows("reported") if r["resort"] == "aspenhighlands" and r["kind"] == "reported" and r["snow_24h"] != ""}
newest = high[max(high)] if high else {"base": "", "pct_open": ""}
highlands = high and {"days": {d: float(r["snow_24h"]) for d, r in sorted(high.items())}, "base": number(newest["base"]), "open": number(newest["pct_open"])}
print(json.dumps({"storms": storms, "fell": fell, "highlands": highlands, "skied": skied}, indent=1))
