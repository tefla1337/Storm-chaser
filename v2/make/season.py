"""The season so far, for v2's Look back page: every finished storm we gave a number for, how that number moved, what the stakes
reported, and the ski days logged. Read from live/*.csv and written to season.json. Run: python3 v2/make/season.py [scorecard.md from branch obs] > v2/season.json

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
        calls = [{"day": d, "ml": float(r["snow_ml"]), "lo": float(r["snow_lo"]), "hi": float(r["snow_hi"])} for d, r in sorted(by_day.items())]
        storms.append({"site": c, "first": g["first"], "last": g["last"], "calls": calls, "got": round(sum(got), 1), "days": dict(zip(days, got))})

skied = [
    {"day": r["ski_from"], "did": r["did"], "where": r["where"], "worth": r["worth"], "note": r["note"]}
    for r in rows("decisions")
    if r["kind"] == "did"
]
# "2.2 vs NBM 4.2 (n=6, we're closer in 6); at the old NBM point: 1.7 vs NBM 1.4 (n=6, we're closer in 2)"
nbm = []
if len(sys.argv) > 1:
    card = next(x for x in open(sys.argv[1]) if x.startswith("| Snow: storms (final call each)"))
    m = re.findall(r"([\d.]+) vs NBM ([\d.]+) \(n=(\d+), we're closer in (\d+)", card)
    at = ["Where NBM is read at the resort itself", "Where NBM was still read a few miles from the resort (Winter Park, Copper, A-Basin)"]
    nbm = [f'{a}, ours was off by {us}" and NBM\'s by {them}", closer in {k} of {n} storms.' for a, (us, them, n, k) in zip(at, m)]
print(json.dumps({"storms": storms, "fell": fell, "skied": skied, "nbm": nbm}, indent=1))
