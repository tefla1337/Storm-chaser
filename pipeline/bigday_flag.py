#!/usr/bin/env python3
"""The big-day warning: do ECMWF and GEFS together run well above NBM? On trial: logged daily, moves no number.
Rules and the past record: research/PLAN.md section 17, "Carry-over to NBM snow at Alta". Run last by .github/workflows/flow.yml.

Usage:
    bigday_flag.py due   <flow checkout>                    exit 0 if today's numbers are not stored yet (the workflow then installs the readers)
    bigday_flag.py run   <flow checkout> [--day D]          store them once a day and write latest/bigday.md
    bigday_flag.py score <runs-<season> checkout> [live/reported.csv]   counts only until Apr 30 2027 or 20 warned rows

run needs numpy, xarray, zarr and icechunk (ens_archive.py). Day D is the date in Denver. Forecasts: the 00z ECMWF and GEFS runs of D from
dynamical.org (CC BY 4.0) and the flow lane's stored NBM fetch of the 06z run of D, never another run: a missing one is named.
  runs/bigday/<D>00.json   raw values, all six places, both windows; keep_runs.yml copies it to runs-<season>, kept for good
  latest/bigday.md         Alta's one line for days 1 to 2, or "no line" and why; in no brief unless pipeline/SCAN.md says to paste it

Hours: from 6 am MT on D+1 to 6 am on D+3 (days 1 to 2: the report mornings D+2 and D+3), and on to D+6 (days 3 to 5). NBM's stored days run
6 am to 6 am, so both sides are read there; the past record used 4 am to 4 am MST on both. The other five places are read at section 17's
gauges, with NBM at the matching plume site. They get no on or off: that was never tested on snow.
"""
import csv
import datetime as dt
import json
import pathlib
import sys
from zoneinfo import ZoneInfo

MT, UTC, D1 = ZoneInfo("America/Denver"), dt.timezone.utc, dt.timedelta(days=1)
WINDOWS = {"1-2": (1, 2), "3-5": (3, 5)}
MEMBERS = {"ecmwf": 51, "gefs": 31}
NAMES = {"ecmwf": "ECMWF 00z", "gefs": "GEFS 00z", "nbm": "NBM 06z"}
FACTOR = {"1-2": 26.55, "3-5": 27.59}                   # inches of snow at Collins per inch of raw ensemble water, winters 2023-24 to 2025-26
WARN, LO, HI = 1.25, 3.0, 12.0
BIG, BIG_BY = 1.5, 4.0
OPENS, ENOUGH, KEEP_DAYS, EPS = dt.date(2027, 4, 30), 20, 7, 1e-9


def mornings(day, win):
    a, b = WINDOWS[win]
    return [day + k * D1 for k in range(a + 1, b + 2)]


def hours(day, win):
    """(first, last) hour after 00z of day: 6 am MT the day before the first report morning, to 6 am on the last."""
    m = mornings(day, win)
    zero = dt.datetime.combine(day, dt.time(), UTC)
    return tuple(round((dt.datetime.combine(d, dt.time(6), MT) - zero).total_seconds() / 3600) for d in (m[0] - D1, m[-1]))


def stored(flow, day):
    return flow / f"runs/bigday/{day:%Y%m%d}00.json"


# ---------- reading ----------
def nbm_fetch(flow, day):
    """The first stored fetch of day's 06z NBM run that has Alta whole, or None."""
    for f in sorted((flow / "runs/nbm").glob("*.json")):
        if f.stem[:8] in (f"{day:%Y%m%d}", f"{day + D1:%Y%m%d}"):
            try:
                j = json.loads(f.read_text())
            except ValueError:
                continue
            if (j.get("run") or "").startswith(f"{day}T06") and all(v is not None for w in WINDOWS for v in nbm_snow(j, "CLN", day, w)):
                return j
    return None


def nbm_snow(fetch, code, day, win):
    """[inches each report morning] at the plume site; None where the fetch has none."""
    s = fetch["sites"].get(code) or {}
    if "gauge_check" in s:                              # a site read at the resort keeps its plume site here
        s = s["gauge_check"] or {}
    got = {x["morning"]: x["snow_in"] for x in s.get("days", [])}
    return [got.get(str(m)) for m in mornings(day, win)]


def water(rates, ends, lats, lons, pts, day):
    """{(place, window): members' mean inches} of one run, or None if any value is blank. rates as ens_archive.read_run gives them."""
    import numpy as np
    import ens_archive as ea
    step, out = np.diff([0] + list(ends)), {}
    for p, (lat, lon, _) in pts.items():
        series = sum(w * rates[:, :, i, j] for i, j, w in ea.corners(lat, lon, lats, lons))
        ends6, amounts = ea.to_steps(ends, series * step[:, None] * 3600 / ea.IN_MM)
        for win in WINDOWS:
            out[p, win] = float(ea.window_total(ends6, amounts, *hours(day, win)).mean())
    return None if any(np.isnan(v) for v in out.values()) else out


def ensemble(family, day):
    """water() of day's 00z run, or None if it is not up, or not whole, yet."""
    import ens_archive as ea
    from bigday_ens import SITE
    pts = {p: v for p, v in ea.places().items() if p in SITE}
    b = ea.box(ea.open_archive(family))
    if day not in b.init_time.values.astype("datetime64[D]").astype(object):
        return None
    rates, ends = ea.read_run(b, day)
    return water(rates, ends, b.latitude.values, b.longitude.values, pts, day) if rates.shape[1] == MEMBERS[family] else None


# ---------- the flag ----------
def flag(n, ecmwf, gefs, factor):
    e = (ecmwf + gefs) / 2 * factor
    size = LO - EPS <= n < HI - EPS
    return {"nbm": round(n, 1), "ens": round(e, 2), "ratio": round(e / n, 2) if n else None, "size": size, "on": size and e >= WARN * n - EPS}


def record(day, fetch, ens):
    """What is stored for the day. fetch and ens are whole."""
    from bigday_ens import SITE
    places = {code: {"gauge": p, **{win: {"ecmwf": round(ens["ecmwf"][p, win], 4), "gefs": round(ens["gefs"][p, win], 4), "nbm_snow": nbm_snow(fetch, code, day, win)}
                                    for win in WINDOWS}} for p, code in SITE.items()}
    alta = {win: flag(sum(v["nbm_snow"]), v["ecmwf"], v["gefs"], FACTOR[win]) for win in WINDOWS for v in [places["CLN"][win]]}
    return {"run": str(day), "nbm_fetched": fetch["fetched"], "mornings": {w: [str(m) for m in mornings(day, w)] for w in WINDOWS},
            "factor": FACTOR, "alta": alta, "places": places}


def line(rec, day):
    """No past rate is quoted: the six-winter one leans on winters when NBM's snow ran far too low (research/backtest.md, item 7)."""
    a, b = (f"{m:%a %b} {m.day}" for m in mornings(day, "1-2"))
    v, n = rec["places"]["CLN"]["1-2"], rec["alta"]["1-2"]["nbm"]
    under = [k for k in MEMBERS if v[k] * FACTOR["1-2"] < n]    # at most one when the flag is on
    who = {"ecmwf": " All of that comes from the American; the European is under NBM.",
           "gefs": " All of that comes from the European; the American is under NBM."}[under[0]] if under else ""
    return (f"**Big day watch, Alta:** for the {a} and {b} morning reports together, the average of the European and American ensembles runs well above NBM.{who} "
            "In older winters that made a storm far bigger than NBM said more likely; the last two winters have not shown it. It misses many big days too, and it does not change our number.")


def page(day, rec, missing):
    head = ["# Big day watch, Alta (generated)", "", f"For {day}: ECMWF and GEFS 00z, NBM 06z. Any other date here means today's is missing. On trial: not for a brief unless `pipeline/SCAN.md` says to paste it.", ""]
    if rec is None:
        return "\n".join(head + ["no line", "", f"MISSING: {', '.join(missing)} of {day}. Not worked out from another run.", ""])
    a = rec["alta"]["1-2"]
    why = "on" if a["on"] else "off" if a["size"] else "off: NBM is not at 3 to under 12 inches, the only size tested"
    return "\n".join(head + [line(rec, day) if a["on"] else "no line", "", f"Days 1 to 2 are {why}. Do not quote the values behind it (`runs/bigday/`).", ""])


def run(flow, day, read=ensemble):
    path, missing, rec = stored(flow, day), [], None
    if path.exists():
        rec = json.loads(path.read_text())
    else:
        fetch, ens = nbm_fetch(flow, day), {}
        if fetch is None:
            missing.append(NAMES["nbm"])
        else:                                           # no use reading the ensembles without it
            for f in MEMBERS:
                try:
                    ens[f] = read(f, day)
                except Exception as e:                  # noqa: BLE001  the archive is someone else's: name the run as missing, try again next check
                    print(f"::warning::bigday_flag: {f}: {type(e).__name__}: {e}"[:300])
                    ens[f] = None
            missing += [NAMES[f] for f, v in ens.items() if v is None]
        if not missing:
            rec = record(day, fetch, ens)
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")              # renamed when whole: a cut-off write must not pass for a stored day
            tmp.write_text(json.dumps(rec, separators=(",", ":")))
            tmp.replace(path)
    for f in path.parent.glob("*.json"):
        if f.stem < f"{day - KEEP_DAYS * D1:%Y%m%d}00":
            f.unlink()
    (flow / "latest").mkdir(exist_ok=True)
    (flow / "latest/bigday.md").write_text(page(day, rec, missing))
    return rec, missing


# ---------- score ----------
def score(runs, reported, today):
    """Alta, days 1 to 2, NBM at the tested size. Counts only until it opens."""
    fell = {}
    with open(reported) as f:
        for r in csv.DictReader(x for x in f if not x.startswith("#")):
            if r["resort"] == "alta" and r["kind"] in ("reported", "history") and r["window"] == "report" and r["snow_24h"]:
                fell[r["morning"]] = float(r["snow_24h"])
    recs = [json.loads(f.read_text()) for f in sorted((runs / "runs/bigday").glob("*.json"))]
    rows = [(r["run"], r["alta"]["1-2"], [fell.get(m) for m in r["mornings"]["1-2"]]) for r in recs if r["alta"]["1-2"]["size"]]
    done = [(d, a, sum(y)) for d, a, y in rows if None not in y]
    warned = sum(a["on"] for _, a, _ in done)
    out = [f"{len(recs)} days logged; {len(rows)} with NBM at 3 to under 12 inches, {sum(a['on'] for _, a, _ in rows)} of them warned. Both reports in: {len(done)}, {warned} warned."]
    if today < OPENS and warned < ENOUGH:
        return out[0] + f" No value is shown before {OPENS} or {ENOUGH} warned rows with both reports in, whichever comes first."
    out += ["Rows are issue days, so one storm can fill several.", "", "| Run | Warned | NBM | Fell | Fell over NBM | Big miss |", "|---|---|---|---|---|---|"]
    out += [f"| {d} | {'yes' if a['on'] else 'no'} | {a['nbm']} | {y:g} | {y / a['nbm']:.2f} | {'yes' if big(a['nbm'], y) else 'no'} |" for d, a, y in done]
    for name, on in (("Warned", True), ("Not warned", False)):
        k = [(a["nbm"], y) for _, a, y in done if a["on"] == on]
        if k:
            out.append(f"\n{name}: {sum(big(n, y) for n, y in k)} big misses in {len(k)}; fell over NBM {sum(y for _, y in k) / sum(n for n, _ in k):.2f}.")
    return "\n".join(out)


def big(n, y):
    return y >= BIG * n - EPS and y >= n + BIG_BY - EPS


def main(a):
    today = dt.datetime.now(MT).date()
    if len(a) == 2 and a[0] == "due":
        sys.exit(stored(pathlib.Path(a[1]), today).exists())
    if len(a) in (2, 4) and a[0] == "run" and a[2:3] in ([], ["--day"]):
        day = dt.date.fromisoformat(a[3]) if a[3:] else today
        rec, missing = run(pathlib.Path(a[1]), day)
        print(f"bigday_flag {day}: " + (f"missing {', '.join(missing)}" if rec is None else json.dumps(rec["alta"])))
    elif len(a) in (2, 3) and a[0] == "score":
        print(score(pathlib.Path(a[1]), a[2] if a[2:] else pathlib.Path(__file__).parent.parent / "live/reported.csv", today))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
