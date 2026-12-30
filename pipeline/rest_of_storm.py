#!/usr/bin/env python3
"""What is left of each storm already falling: where our number for it starts, and the row it owes.

Run by the morning and afternoon updates, once the reports are in and before the rows are written, from the repo root:
  python3 pipeline/rest_of_storm.py          writes nothing
The storm's own call was fixed when it began and is the one graded (score_forecasts.py header, "What is left of a storm"). It says nothing about what is still
to come once more, or less, has fallen than it had. So while mornings of it are left, each of those two updates logs an ordinary system row for those alone, and
the app shows that row as what is still to come. The overnight update has no reports yet and logs none: yesterday's row stays up until this morning's is in. For each storm of ours whose first report morning has come and whose last has not, this prints:
  - the call: our last row from before the storm's first report morning, never a total logged once it was falling (one is named beside it);
  - what the scored stake has reported (live/reported.csv), any morning with no report, and the call less the reports. That last one is shown to be looked past;
  - the mornings left: tomorrow's report to the storm's last. A storm that grew keeps the end its newest row gave it. A new extra morning is yours to add;
  - NBM for each of those mornings: the live page's 6 h snowfall, the same steps day_split.py shares our totals by, so the numbers agree;
  - for tomorrow's report at the five resorts of three_way.py, its average, which is where that morning starts (SCAN.md, "Tomorrow morning's start");
  - at Alta, to Apr 30 2027, that average has the Weather Service in, and so does the morning after it, averaged with NBM (three_way.py header, ALTA);
  - the most likely (start()) and range (spread()) to start the row from, in whole inches, and the row's snow_from and snow_to.
The rule: playbook/model-trust.md, "The rest of a falling storm"; the test behind it: research/backtest.md, "What is left of a falling storm".
REFUSED, with the reason and no start: the live page can't be read or is over save_update.PAGE_HOURS old, its NBM run is over owed.NBM_MAX_H old, or it does not
have every hour of the mornings left. No average for tomorrow: NBM stands in for it, and the line says so.
Exit 1 if any start was refused.
  --page FILE  an app.json instead of the live page;  --runs DIR  a checkout of runs-<season> for three_way.py;  --now TIME  as of this UTC time (2026-12-26T17:30Z)
"""
import argparse
import datetime as dt
import json
import math
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app_data as ad  # noqa: E402
import day_split as ds  # noqa: E402
import owed  # noqa: E402
import save_update as su  # noqa: E402
import score_forecasts as sf  # noqa: E402
import three_way as tw  # noqa: E402

COLORADO = ad.REGIONS["colorado"]["sites"]


def whole(x):
    """To a whole inch, half up."""
    return math.floor(round(x, 6) + 0.5)


def start(nbm, average, second=None):
    """The starting most likely for the mornings left, in inches: the newest NBM run's own amount, neither our call less the reports nor leaned by how the storm
    has run (the rule and its test: top of this file). nbm: [inches] per morning left; average: three_way.py's for the first of them, or None. second: Alta's start for the one after (three_way.py header, ALTA), or None."""
    return (nbm[0] if average is None else average) + sum(nbm[1:] if second is None or len(nbm) < 2 else [second, *nbm[2:]])


def spread(ml):
    """(low, high) in whole inches to start the range from, around a most likely of ml: the rule that passed the same test."""
    ml = whole(ml)
    return max(0, whole(ml - 1.2 * math.sqrt(ml + 1))), whole(ml + 2.5 * math.sqrt(ml + 1))


def falling(calls, days, log, today):
    """[{"site", "call": our last number from before it began or None, "later": a whole-storm number logged since or None, "rest": [our newest rows for what is
    left], "got": [(morning, inches or None)], "first", "last"}] of our storms (app_data.our_calls) with a report morning come and one still ahead.
    days: {site: its reports (app_data.fell)}. log: our rows (backtest_score.system_ranged)."""
    out, date = {}, dt.date.fromisoformat

    def before(c, k):
        """The newest row for card k's storm from before its first morning, as a card has it, or None."""
        mine = [(sf.logged_at(r), n, r) for n, r in enumerate(log) if r["site"].strip() == c and r["issued"].strip() < k["first"]
                and sf.share_morning([str(x) for x in sf.snow_window(r)[:2]], (k["first"], k["last"]))]
        if not mine:
            return None
        r = max(mine, key=lambda x: x[:2])[2]
        a, b, _ = sf.snow_window(r)
        return {"issued": r["issued"].strip(), "first": str(a), "last": str(b), **{x: sf.num(r[f"snow_{x}"]) for x in ("lo", "ml", "hi")}}
    for c, cards in calls.items():
        for k in cards:
            late = not k.get("part") and k["issued"] >= k["first"]       # logged once it was falling: it can't be the call
            call = k.get("part") or (before(c, k) if late else k)
            first, last = date((call or k)["first"]), date((k.get("rest") or k)["last"])
            if first <= today < last:
                had = {x["d"]: x["in"] for x in days[c]}
                got = [(d, had.get(d.isoformat())) for d in (first + dt.timedelta(n) for n in range((today - first).days + 1))]
                s = out.setdefault((c, first), {"site": c, "call": call, "later": k if late else None, "rest": [], "got": got, "first": today + dt.timedelta(1), "last": last})
                s["rest"] += [x for x in (k.get("rest"), k.get("part") and k) if x]          # side by side: one storm, one row owed
                s["last"] = max(s["last"], last)
    return list(out.values())


def nbm_mornings(site, first, last):
    """[inches] per report morning off the page's 6 h steps, or a ValueError naming the first morning it does not have whole."""
    six = site.get("nbm6")
    if not six:
        raise ValueError("the page has no 6 h NBM for this resort")
    t0, out = ad.when(six["from"]), []
    for n in range((last - first).days + 1):
        day = first + dt.timedelta(n)
        i = (ds.pieces(day, day, day)[0][0] - t0) // ds.H6
        steps = six["in"][i:i + 4] if i >= 0 else []
        if len(steps) < 4 or None in steps:
            raise ValueError(f"NBM does not have all of the {owed.label(day)} report")
        out.append(sum(steps))
    return out


def stale(page, now):
    """Why the page can't be used, or None."""
    for what, t, most in (("the live page", page["made"], su.PAGE_HOURS), ("its NBM run", (page["runs"].get("nbm") or {}).get("run"), owed.NBM_MAX_H)):
        if t is None or now - ad.when(t) > dt.timedelta(hours=most):
            return f"{what} is {'missing' if t is None else f'from {t}, over {most} h old'}"
    return None


def report(storms, page, why, averages, no_average):
    """The page as text. why: a reason nothing on the live page can be used, or None. averages: {(site, morning): inches}."""
    inch, out = lambda x: f'{x:.1f}"', []   # noqa: E731
    for s in storms:
        c, k, a, b = s["site"], s["call"], s["first"], s["last"]
        said = lambda x: f"({x['issued']}): {x['ml']:g}\" ({x['lo']:g}-{x['hi']:g}), report mornings {x['first']} to {x['last']}"   # noqa: E731
        had = [x for _, x in s["got"] if x is not None]
        out += [f"{ad.bv.NAMES[c]} ({c}), storm of report mornings {owed.span(s['got'][0][0], b)}",
                f"  Called before it began {said(k)}. It stays the graded number." if k else "  NO CALL of ours from before it began"]
        if s["later"]:
            out.append(f"  Logged once it was falling {said(s['later'])}. The whole storm, so neither the graded number nor what is left")
        out += ["  Reported so far: " + (f"{sum(had):g}\"" if had else "nothing") + " (" + ", ".join(f"{owed.label(d)} " + ("MISSING" if x is None else f'{x:g}"') for d, x in s["got"]) + ")"]
        if len(had) < len(s["got"]):
            out.append("  A report is missing, so the storm's total so far isn't known. What is left doesn't depend on it.")
        elif k:
            by = k["ml"] - sum(had)
            out.append(f"  The call less the reports: {by:g}\". Not a forecast of the rest." if by > 0 else f"  The reports have reached the call{f' and passed it by {-by:g}{chr(34)}' if by else ''}. That does not mean the storm is done.")
        out += [f"  Our last number for what is left {said(r)}" for r in s["rest"]]
        row = f"  Row owed: snow_from {a}, snow_to {b}"
        try:
            if why:
                raise ValueError(why)
            nbm = nbm_mornings(page["sites"].get(c) or {}, a, b)
        except ValueError as e:
            out += [f"  REFUSED, no start: {e}. Read the amount yourself and name the gap in Data gaps.", row, ""]
            continue
        out.append(f"  NBM ({page['runs']['nbm']['run']}): {inch(sum(nbm))} (" + ", ".join(f"{owed.label(a + dt.timedelta(n))} {inch(x)}" for n, x in enumerate(nbm)) + ")")
        avg = averages.get((c, a))
        if c in tw.SITES:
            out.append(f"  Tomorrow's report starts from three_way.py's average, {inch(avg)}, not from NBM" if avg is not None else f"  NO AVERAGE for tomorrow's report ({no_average}): NBM stands in for it")
        second = averages.get((c, a + dt.timedelta(1))) if a < b else None
        if second is not None:
            out.append(f"  The {owed.label(a + dt.timedelta(1))} report starts from {inch(second)}, NBM averaged with the Weather Service, not from NBM")
        ml = start(nbm, avg, second)
        out += [f"  START, most likely for the mornings left: {whole(ml)}\" ({inch(ml)} before rounding)", "  Range to start from: {}-{}\"".format(*spread(ml))
                + (". The top may come in: past storms seldom reached it at A-Basin and Copper" if c in COLORADO else ""), row, ""]
    return "\n".join(out).rstrip() if storms else "No storm of ours is falling with mornings left. No such row is owed."


def main(argv=None, now=None, root=su.ROOT):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--page", type=pathlib.Path)
    ap.add_argument("--runs", type=pathlib.Path)
    ap.add_argument("--flow", type=pathlib.Path)
    ap.add_argument("--now")
    a = ap.parse_args(argv)
    now = ad.when(a.now) if a.now else now or dt.datetime.now(dt.timezone.utc)
    today = now.astimezone(ad.MT).date()
    storms = falling(ad.our_calls(root, today)[1], {c: v["days"] for c, v in ad.fell(root, today).items()}, ad.bs.system_ranged(ad.bs.read_forecasts(root)), today)
    page, why, averages, no_average = None, None, {}, "no run has all three models"
    if storms:
        try:
            page = json.loads(a.page.read_text(encoding="utf-8")) if a.page else su.live_page()
            why = stale(page, now)
        except (OSError, ValueError, KeyError) as e:
            why = f"the live page can't be read ({type(e).__name__})"
    if any(s["site"] in tw.SITES for s in storms):
        with tempfile.TemporaryDirectory() as tmp:
            try:
                if not a.runs:
                    tw.fetch([now.date() - dt.timedelta(1), now.date()], pathlib.Path(tmp) / "runs")
                xs = tw.build(tw.ROOT, a.runs or pathlib.Path(tmp) / "runs", now)
                if any(s["site"] == tw.ALTA for s in storms):
                    tw.with_nws(xs, *tw.flow_data(now, a.flow), now)
                averages = {(x["site"], x["day"]): x["average"] if x.get("start") is None else x["start"] for x in xs if x["average"] is not None}
                averages |= {(x["site"], x["after"]["day"]): x["after"]["start"] for x in xs if x.get("after") and x["after"]["start"] is not None}
            except (OSError, ValueError) as e:
                no_average = str(e)
    text = report(storms, page, why, averages, no_average)
    print(text)
    return 1 if "REFUSED" in text else 0


if __name__ == "__main__":
    sys.exit(main())
