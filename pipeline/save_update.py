#!/usr/bin/env python3
"""Keeps each written update of the forecast, so the app can show what changed and open an earlier one.

Run last before the commit by every run that writes words, snow numbers or calls (pipeline/SCAN.md), from the repo root:
  python3 pipeline/save_update.py
Writes live/updates/<YYYY-MM-DD>-<HHMM>.json (Mountain time) and prints its name; commit it with the rest. Everything in it comes from the files
that run just wrote and from the live page; nothing is typed:
  at         when it was saved (UTC)
  written    the day of the words (a 5 am check is a new update with the evening's words)
  overview   the sections of live/overview.md the app shows today
  states     the sections of live/states.md, by state
  brief      its day, link, opening and "On the radar" rows (not the long text, which stays in live/briefs/)
  issued, calls, timing, decisions   our numbers (most likely, range, likely band, odds) per resort and window, and our calls: as app_data.py reads them
  models     {resort: [{d, nbm, ecmwf, gefs}]}, inches per report morning, and runs: which model runs. Read from the live page, so they are the numbers a
             reader saw then. {} if the page can't be read or is over 3 h old: the app's "newer runs" line then waits for the next update.
Append only: a saved update is never changed. Run again before the commit, it replaces this run's own uncommitted file.

The app (app_data.py) uses the rest of this module every hour:
  changes()  our calls and numbers now against the update before the newest one
  moved()    storms where the newest model runs have moved a lot since the newest update was written

How big a move counts (fixed Dec 23 2026, before looking at how often it fires). For each resort and window we gave a number, add up the report mornings still
ahead, for each of NBM, the European and the American ensemble that has all of them both then and now; at least two are needed. Average them then, and now.
It counts when the average moved by 5" or more, or by 2" or more and at least a third of the old average (the page's own "sharply" for our number).
"""
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys
import urllib.request
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
MT, UTC = ZoneInfo("America/Denver"), dt.timezone.utc
PAGE = "https://tefla1337.github.io/Storm-chaser/data/app.json"
MODELS = ("nbm", "ecmwf", "gefs")
NAME = re.compile(r"\d{4}-\d\d-\d\d-\d{4}\.json")
PAGE_HOURS = 3
CARD = ("first", "last", "dates", "ml", "band")          # what of a snow number is compared: its mornings, most likely and likely band


# ------------------------------------------------------------------ saving
def snapshot(main, now, page):
    """The update as it stands in main's live/ files. page: the live app.json, or None."""
    import app_data as ad
    today = now.astimezone(MT).date()
    b = ad.brief(main)
    words, states, _ = ad.words(main, today, b)
    issued, calls, timing = ad.our_calls(main, today)
    fresh = page and now - ad.when(page["made"]) <= dt.timedelta(hours=PAGE_HOURS)
    return {"at": ad.iso(now), "written": ad.written_day(main, today), "overview": words, "brief": {k: b[k] for k in ("day", "issued", "url", "lead", "pmLead", "rows")}, "states": states,
            "issued": issued, "calls": calls, "timing": timing, "decisions": ad.decisions(main, today),
            "models": {c: [{k: m[k] for k in ("d", *MODELS) if m.get(k) is not None} for m in s["mornings"]]
                       for c, s in page["sites"].items()} if fresh else {},
            "runs": {k: page["runs"].get(k) for k in ("nbm", "utah")} if fresh else {}}


def live_page():
    with urllib.request.urlopen(PAGE, timeout=30) as r:
        return json.load(r)


def save(main, now, page):
    folder = main / "live" / "updates"
    folder.mkdir(parents=True, exist_ok=True)
    new = subprocess.run(["git", "-C", str(main), "ls-files", "--others", "--", "live/updates"], capture_output=True, text=True).stdout.split()
    for p in new:                                   # this run's own earlier try
        if NAME.fullmatch(pathlib.PurePosixPath(p).name):
            (main / p).unlink()
    out = folder / f"{now.astimezone(MT):%Y-%m-%d-%H%M}.json"
    if out.exists():
        raise SystemExit(f"STOP: {out.name} is already saved. Nothing written.")
    out.write_text(json.dumps(snapshot(main, now, page), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


# ------------------------------------------------------------------ reading
def load(main, n):
    """The newest n updates, newest first."""
    names = sorted((p for p in (main / "live" / "updates").glob("*.json") if NAME.fullmatch(p.name)), reverse=True)
    return [json.loads(p.read_text(encoding="utf-8")) for p in names[:n]]


def changes(old, calls, decided, today):
    """What is different now from the update `old`, for days not over yet: {"calls": [...], "numbers": [...]}.
    calls: {region, now, was}, each a call of app_data.decisions() or None (new, or no longer standing).
    numbers: {site, now, was}, each the CARD part of a card of app_data.our_calls() or None. A window that only moved its ends is one storm: `was` is the old window."""
    out, day = {"calls": [], "numbers": []}, today.isoformat()
    key = lambda c: (c["call"], c["site"], max(c["from"], day), c["to"])
    for region in sorted({*old["decisions"], *decided}):
        was, now = ([c for c in x.get(region, []) if c["to"] >= day] for x in (old["decisions"], decided))
        left = [c for c in was if key(c) not in map(key, now)]
        for n in now:
            if key(n) in map(key, was):
                continue
            c = next((c for c in left if c["from"] <= n["to"] and n["from"] <= c["to"]), None)
            if c:
                left.remove(c)
            out["calls"].append({"region": region, "now": n, "was": c})
        out["calls"] += [{"region": region, "now": None, "was": c} for c in left]
    for site in sorted({*old["calls"], *calls}):
        was, now = ([{x: list(k[x]) if x == "band" and k[x] else k[x] for x in CARD} for k in v.get(site, []) if k["last"] > day] for v in (old["calls"], calls))
        exact = {(k["first"], k["last"]): k for k in was}
        left = [k for k in was if not any((n["first"], n["last"]) == (k["first"], k["last"]) for n in now)]
        for n in now:
            k = exact.get((n["first"], n["last"])) or next((k for k in left if k["first"] <= n["last"] and n["first"] <= k["last"]), None)
            if k in left:
                left.remove(k)
            if k != n:
                out["numbers"].append({"site": site, "now": n, "was": k})
        out["numbers"] += [{"site": site, "now": None, "was": k} for k in left]
    size = lambda x: abs((x["now"] or {"ml": 0})["ml"] - (x["was"] or {"ml": 0})["ml"])
    out["numbers"].sort(key=lambda x: ((x["now"] or x["was"])["first"], -size(x)))
    return out


def moved(update, sites, today):
    """[{site, first, last, was, now}] for storms the models have moved a lot on since `update` (rule: top of this file)."""
    out = []
    for c, cards in update["calls"].items():
        then, new = ({m["d"]: m for m in x} for x in (update["models"].get(c, []), sites[c]["mornings"]))
        for k in cards:
            a, b = max(k["first"], (today + dt.timedelta(1)).isoformat()), k["last"]
            days = [(dt.date.fromisoformat(a) + dt.timedelta(i)).isoformat() for i in range((dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days + 1)]
            sums = [[sum(x[d][m] for d in days) for x in (then, new)] for m in MODELS
                    if days and all((x.get(d) or {}).get(m) is not None for d in days for x in (then, new))]
            if len(sums) < 2:
                continue
            was, now = (sum(s[i] for s in sums) / len(sums) for i in (0, 1))
            by = round(abs(now - was), 6)
            if by >= 5 or (by >= 2 and by >= was / 3):
                out.append({"site": c, "first": a, "last": b, "was": round(was, 1), "now": round(now, 1)})
    return sorted(out, key=lambda x: (x["first"], -abs(x["now"] - x["was"])))


def main():
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    now = dt.datetime.now(UTC)
    try:
        page = live_page()
    except (OSError, ValueError) as e:
        page = None
        print(f"The live page couldn't be read ({type(e).__name__}); saved without the model numbers.")
    out = save(ROOT, now, page)
    got = json.loads(out.read_text(encoding="utf-8"))
    print(f"{out.relative_to(ROOT).as_posix()}: {len(got['overview'])} parts of the overview, {sum(map(len, got['calls'].values()))} snow numbers, "
          f"{sum(map(len, got['decisions'].values()))} calls, model numbers for {len(got['models'])} resorts. Commit it with the rest.")


if __name__ == "__main__":
    main()
