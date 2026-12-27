#!/usr/bin/env python3
"""RRFS and HRRR water this fall against four snow gauges. Every rule is research/PLAN.md §18, fixed before this was written.

  python3 research/fall_reading.py fetch  GAUGES.csv                    once: NRCS daily PREC, with the fetch date; never overwrites
  python3 research/fall_reading.py counts SAVE GAUGES.csv               counts only: forecast amounts are dropped before anything is counted
  python3 research/fall_reading.py read   SAVE GAUGES.csv --reviewed    the reading; refuses without the flag, and while `counts` leaves
                                                                        a day out (an old checkout, a gauge day not posted yet) unless
                                                                        --left-out gives their number, so the one read isn't spent early
SAVE is a checkout of runs-<season> (it holds rrfs/). --first and --last are the night-before days (default Oct 2 to Dec 11);
morning-of days stop one day sooner, so both use the same runs. The winter check: --first 2026-12-12 --last 2027-01-01.
--model-storms adds §18's storm count to `counts`. It marks a date by either model or a gauge, so it is off unless asked for.

Run choice, windows and no-row rules are score_forecasts.py's own functions; the gauge day is backtest_score.snotel_water's.
Every daily water value is rounded to 0.01" once, on the way in, and held as whole hundredths, so ties and lines are exact.
"""
import argparse
import collections
import csv
import datetime as dt
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import backtest_fetch as bf  # noqa: E402
import backtest_score as bs  # noqa: E402
import score_forecasts as sf  # noqa: E402

PAIRS = {"Copper Mountain": "CO070-resort", "Grizzly Peak": "SCEC2-resort", "Loveland Basin": "SCEC2", "Berthoud Summit": "CABTP"}
MODELS = ("RRFS", "HRRR")
FIRST, LAST = dt.date(2026, 10, 2), dt.date(2026, 12, 11)
OPERATIONAL = dt.date(2026, 11, 4)     # the first day whose night-before run (18z Nov 3) is the operational RRFS
NIGHT, MORNING = sf.RRFS_LABELS
DAY = dt.timedelta(1)
WET, BIG, DROP = 10, 30, 10            # hundredths of an inch
WET_PCT, DRY_PCT = 133, 75             # the ratio, in hundredths
Row = collections.namedtuple("Row", "gauge rrfs hrrr")


def hundredths(inches):
    return round(round(inches, 2) * 100)


def stations():
    return {s["name"]: s for site in json.loads((ROOT / "pipeline" / "obs.json").read_text())["sites"] for s in site["stations"]
            if s["name"] in PAIRS}


# ---------------------------------------------------------------- gauges
def fetch(path, first, last):
    if path.exists():
        sys.exit(f"{path} exists: the gauges are fetched once")
    ids = [stations()[g]["triplet"] for g in PAIRS]
    got = bf.get(f"{bf.AWDB}/data", {"stationTriplets": ",".join(ids), "elements": "PREC", "duration": "DAILY", "periodRef": "END",
                                     "returnFlags": "false", "beginDate": f"{first - DAY}", "endDate": f"{last}"})
    if not isinstance(got, list) or {s["stationTriplet"] for s in got if s.get("data")} != set(ids):
        sys.exit("NRCS did not answer for all four gauges: nothing written")
    today = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d}"
    rows = [(s["stationTriplet"], v["date"][:10], bf.fmt(v.get("value")), today) for s in got for e in s["data"] for v in e["values"]]
    bf.write_csv(path, ["triplet", "date", "prec", "fetched_utc"], sorted(rows))
    print(f"{len(rows)} readings from {len(ids)} gauges stored in {path}")


def load_gauges(path):
    """({gauge: {date: PREC}}, fetch dates)."""
    name = {s["triplet"]: g for g, s in stations().items()}
    acc, when = {g: {} for g in PAIRS}, set()
    with path.open() as fh:
        for r in csv.DictReader(fh):
            when.add(r["fetched_utc"])
            if r["prec"] != "":
                acc[name[r["triplet"]]][dt.date.fromisoformat(r["date"])] = float(r["prec"])
    return acc, sorted(when)


def gauge_day(acc, water, d):
    """(hundredths, None) or (None, why it is left out). The drop is read off the raw readings: snotel_water hides it."""
    if d not in water:
        return None, "gauge reading missing"
    if hundredths(acc[d] - acc[d - DAY]) < -DROP:
        return None, 'gauge fell more than 0.10"'
    return hundredths(water[d]), None


# ---------------------------------------------------------------- pairing
def forecasts(save, first, last, amounts):
    """{model: ({(point, day, label): hundredths}, {(point, day, label): why not})}, each built by the scorecard's build_rrfs_rows.
    Without `amounts` every value is None: the counts step knows only that a forecast is there."""
    out, gauges = {}, stations()
    for model, store in zip(MODELS, (sf.load_rrfs(save), sf.load_hrrr(save))):
        for g, point in PAIRS.items():
            if point not in store["points"]:
                sys.exit(f"{model}: no saved values at {point}")
            km = sf.rrfs_km(*(float(x) for x in store["points"][point][:2]), gauges[g]["lat"], gauges[g]["lon"])
            if km > sf.RRFS_CO_LOCATED_KM:
                sys.exit(f"{model}: {point} is {km:.1f} km from {g}, over {sf.RRFS_CO_LOCATED_KM} km")
        rows, notes, _ = sf.build_rrfs_rows(store, list(PAIRS.values()), [], {}, first, last, None)
        out[model] = ({(r["site"], r["day"], r["label"]): hundredths(r["value"]) if amounts else None for r in rows},
                      {(site, day, label): why for _, site, day, label, why in notes})
    return out


def pair_up(acc, fc, label, first, last):
    """({(gauge, day): Row}, {(gauge, day): [why left out]}). A day counts at a pair for both models or neither."""
    kept, left = {}, {}
    for g, point in PAIRS.items():
        water = bs.snotel_water(acc[g])
        for i in range((last - first).days + (label == NIGHT)):
            d = first + i * DAY
            obs, why = gauge_day(acc[g], water, d)
            whys = [why] if why else []
            whys += [f"{m}: {fc[m][1][point, d, label]}" for m in MODELS if (point, d, label) not in fc[m][0]]
            if whys:
                left[g, d] = whys
            else:
                kept[g, d] = Row(obs, *(fc[m][0][point, d, label] for m in MODELS))
    return kept, left


def runs_of(dates):
    """Runs of consecutive dates, in date order."""
    out = []
    for d in sorted(set(dates)):
        if out and d - out[-1][-1] == DAY:
            out[-1].append(d)
        else:
            out.append([d])
    return out


def storms(kept):
    return runs_of(d for (_, d), r in kept.items() if max(r) >= WET)


# ---------------------------------------------------------------- the reading
def total(kept, field, dates=None):
    return sum(getattr(r, field) for (_, d), r in kept.items() if dates is None or d in dates)


def lean(kept, model):
    """(label, ratio, the removed storm or None, ratio without it) for one model over the counted night-before days."""
    f = model.lower()
    fc, g = total(kept, f), total(kept, "gauge")
    wet, dry = (lambda a, b: b > 0 and 100 * a >= WET_PCT * b), (lambda a, b: b > 0 and 100 * a <= DRY_PCT * b)
    for label, holds, sign in (("ran wet", wet, 1), ("ran dry", dry, -1)):
        if holds(fc, g):
            # max keeps the first of equals, and storms are in date order: in a tie the earlier storm goes
            gone = max(storms(kept), key=lambda s: sign * (total(kept, f, s) - total(kept, "gauge", s)))
            fc2, g2 = fc - total(kept, f, gone), g - total(kept, "gauge", gone)
            return (label if holds(fc2, g2) else "neither shown"), fc / g, gone, (fc2 / g2 if g2 else None)
    return "neither shown", (fc / g if g else None), None, None


# ---------------------------------------------------------------- pages
def counts_page(by_label, fetched, amounts):
    out = [f"Gauges fetched {', '.join(fetched)}"]
    for label, (kept, left) in by_label.items():
        days = sorted({d for _, d in [*kept, *left]})
        wet = {d for (_, d), r in kept.items() if r.gauge >= WET}
        out += ["", f"{label}: {len(days)} dates, {days[0]} to {days[-1]}", f"  dates with a gauge at 0.1\"+: {len(wet)}, "
                f"in {len(runs_of(wet))} runs of gauge-wet days"]
        if amounts and label == NIGHT:
            out.append(f"  storms (a gauge or either model at 0.1\"+): {len(storms(kept))}")
        for g, point in PAIRS.items():
            mine = [r for (x, _), r in kept.items() if x == g]
            whys = [w for (x, _), ws in left.items() if x == g for w in ws]
            out.append(f"  {g} / {point}: {len(mine)} days counted, {sum(r.gauge >= WET for r in mine)} wet; "
                       f"{sum(x == g for x, _ in left)} left out (gauge {sum(w.startswith('gauge') for w in whys)}, "
                       + ", ".join(f"no {m} value {sum(w.startswith(m) for w in whys)}" for m in MODELS) + ")")
        out += [f"  left out: {g} {d}: {'; '.join(ws)}" for (g, d), ws in sorted(left.items(), key=lambda x: (x[0][1], x[0][0]))]
    return out


def inches(n):
    return f'{n / 100:.2f}"'


def table(kept, title):
    out = ["", title, "| Pair | Days | Wet days | Gauge | RRFS | HRRR |", "|---|---|---|---|---|---|"]
    for g in PAIRS:
        mine = {k: r for k, r in kept.items() if k[0] == g}
        out.append(f"| {g} | {len(mine)} | {sum(r.gauge >= WET for r in mine.values())} | "
                   + " | ".join(inches(total(mine, f)) for f in Row._fields) + " |")
    return out


def reading_page(by_label):
    kept = by_label[NIGHT][0]
    span = lambda s: f"{s[0]}" if len(s) == 1 else f"{s[0]} to {s[-1]}"  # noqa: E731
    out = ["", f"The reading (night-before run, four pairs, {len(storms(kept))} storms)"]
    for m in MODELS:
        label, ratio, gone, rest = lean(kept, m)
        out.append(f"  {m}: {label}. " + ("No gauge water, no ratio." if ratio is None else f"{ratio:.3f} times the gauges")
                   + (f"; {'no gauge water left' if rest is None else f'{rest:.3f}'} without {span(gone)}" if gone else ""))
    for label, (k, _) in by_label.items():
        out += table(k, f"{label} run")
    if any(d < OPERATIONAL for _, d in kept) and any(d >= OPERATIONAL for _, d in kept):
        out += table({k: r for k, r in kept.items() if k[1] < OPERATIONAL}, f"{NIGHT} run, days to {OPERATIONAL - DAY}")
        out += table({k: r for k, r in kept.items() if k[1] >= OPERATIONAL}, f"{NIGHT} run, days from {OPERATIONAL} (RRFS operational)")
    for title, pick in (("Days a gauge had 0.3\"+ (picked by what fell: shows misses, not false alarms)", lambda r: r.gauge >= BIG),
                        ("Days either model said 0.3\"+ and the gauge had under 0.1\"", lambda r: max(r[1:]) >= BIG and r.gauge < WET)):
        out += ["", f"{title}; {NIGHT} run", "| Day | Pair | Gauge | RRFS | HRRR |", "|---|---|---|---|---|"]
        out += [f"| {d} | {g} | " + " | ".join(map(inches, r)) + " |" for (g, d), r in sorted(kept.items(), key=lambda x: (x[0][1], x[0][0]))
                if pick(r)]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="step", required=True)
    for step in ("fetch", "counts", "read"):
        p = sub.add_parser(step)
        if step != "fetch":
            p.add_argument("save", type=pathlib.Path)
        p.add_argument("gauges", type=pathlib.Path)
        p.add_argument("--first", type=dt.date.fromisoformat, default=FIRST)
        p.add_argument("--last", type=dt.date.fromisoformat, default=LAST)
        if step == "counts":
            p.add_argument("--model-storms", action="store_true")
        if step == "read":
            p.add_argument("--reviewed", action="store_true")
            p.add_argument("--left-out", type=int, default=0, help="how many `left out` lines `counts` prints, once each is known to be lost for good")
    a = ap.parse_args(argv)
    if a.step == "read" and not a.reviewed:
        sys.exit("refused: `read` sets forecasts beside gauges. Pass --reviewed once this script is reviewed (research/PLAN.md §18)")
    if a.step == "fetch":
        return fetch(a.gauges, a.first, a.last)
    acc, fetched = load_gauges(a.gauges)
    amounts = a.step == "read" or a.model_storms
    fc = forecasts(a.save, a.first, a.last, amounts)
    by_label = {label: pair_up(acc, fc, label, a.first, a.last) for label in sf.RRFS_LABELS}
    gone = sum(len(left) for _, left in by_label.values())
    if a.step == "read" and gone != a.left_out:
        sys.exit(f"refused: {gone} left out in `counts`, not {a.left_out}. Its lines say why each is out. "
                 "Late: pull SAVE again, or delete the gauge file and fetch it again. Only for days lost for good: --left-out and their number")
    out = counts_page(by_label, fetched, amounts)
    print("\n".join(out + (reading_page(by_label) if a.step == "read" else [])))


if __name__ == "__main__":
    main()
