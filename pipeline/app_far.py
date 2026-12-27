#!/usr/bin/env python3
"""One word for the mornings past the end of NBM, for the new app: "snowier" than usual, "about usual" or "quieter" than usual, at the five Colorado mountains and at Alta and Jackson.

`python3 pipeline/app_far.py SITE` writes SITE/data/far-words.json, which is also its own memory. Needs numpy. Asks Open-Meteo for ten series when a 00z run is new, nothing otherwise.
{"made", "run": Colorado's, "last": the 14th report morning after its date, "chart": Alta's and Jackson's run, "places": {code: {first morning: {"word", "of", "to": the last morning it covers, "avg", in Colorado "say", "by", "why", and at Alta and Jackson, when it leans, "lean", "leans"}}}, "held": {ensemble: {run: {code: {first morning: inches}}}}}

THE WORD is the one tested in research/PLAN.md sections 67 (Colorado) and 69 (Alta, Jackson); findings: research/backtest.md, "Colorado past the end of NBM in words" and "Alta and Jackson ten to fourteen mornings out". Each ensemble's average snow
from the 10th or 11th report morning to the 14th (no factor), over what the same ensemble usually shows there on that date (far_usual.json, from `usual` in research/far_words.py and far_utah_wyoming.py), then the average of the two. "of" is that share.
The page takes the word that starts on its first morning without NBM. In Colorado it stands alone; at Alta and Jackson over the inches, which came closer to what fell than the word did (Aybars, Dec 27 2026).
"avg" is what those mornings bring together on average, in inches, so the page can say what the usual is and what an ensemble comes to beside it (Aybars, Dec 27 2026). In Colorado from six winters of the resort's own reports,
by date; an ensemble's inches are its share of its own usual ("by") times that. Made that way without the winter in hand (mornings 10 to 14, both ensembles, over words.md's "Fell a morning"), a whole winter came to 1.2 to 1.6 times what fell in 2025-26 and 0.75 to 0.9 in 2023-24, much as section 66's corrected inches did: whole inches only, and "about".
At Alta and Jackson it is the chart's own usual, what its inches come to on an average run for that date (over six winters they were 0.97 and 0.96 of what fell), so the chart's inches go beside it as they are.
"lean", early or late, and "leans", its sentence, at Alta and Jackson only (in Colorado the tap says it): the same measure as in Colorado, tested there in section 71 (Aybars, Dec 27 2026, both places). It says which part does better against its own usual, not where most of the snow is.
Said on 45% of past runs at Alta and 32% at Jackson from the 10th morning, 36 and 21% from the 11th. Jackson's is thinner: without any one of three winters it could be chance.
THE SNOW. In Colorado: water in the one cell Open-Meteo answers with, times Utah's snow ratio at the resort's stake. Alta and Jackson: the 15-day chart's own members (radar.json, app_radar.py) with the water factor taken out again, so the word stands on the snow under it.
Those two have their own run, the newest 00z in the chart from both ensembles; for a few hours its European can be our own early read (app_radar.py, EARLY), about 6% high at Alta on the one day checked, which moves the share by about 0.03. Alta's usual holds the chart's 10% off (app_radar.TRIM): if that changes, make far_usual.json again.
WHAT COLORADO'S BOX SAYS (Aybars, Dec 27 2026: a word and no inches, "just keeping it descriptive", and a tap that explains the signals). "say": Active, Around average or Quiet for the three words, with Very in front at half as much again as the ensembles' usual, or at half of it.
"by": each ensemble's own share. "why": what the tap opens, whole sentences in up to three paragraphs, made here from what is at hand and nothing else:
1. each ensemble against its usual; early or late, when one part stands out against its own usual (section 70); what the run a day before said of these days but the last, which it doesn't reach.
2. compare.json (app_maps.py; its newest run, which can be the 12z after the word's 00z): where the trough is, the longitude with the lowest 500 mb heights against usual, how heights over the West compare with usual, and whether the European AI ensemble has them otherwise there. It describes; no past winters were read for it, so it never says what the trough will do for Colorado. A file it can't read costs this paragraph and nothing else.
3. what fell at the five mountains after that word, FELL. "Very quiet" and early or late passed section 70's readings. "Very active" had no reading there: on invented winters the test would have passed only 4 times of 60 with the word true, so none was set. Its number is printed beside: 1.22 times as much as after a plain "active" (1.07 to 1.38; Copper 1.00).
LIMITS. The 00z runs only, as tested, with a run date from Nov 24 to Mar 23 (Mar 22 in a leap winter): no word outside. The test was on mornings 10 to 14 together; from the 11th on is the same word on one morning less, and at Alta and Jackson it held as well. It says nothing on which morning or how many inches.
Report mornings end at 5 am here; the test had Alta's at 4 am and Jackson's at 11 am (the same word on 97% of past runs).
A word moves with a model's own level: when a new version of either ensemble goes live, set its snow over the other's against the last winters' first (section 67).
"""
import concurrent.futures as cf
import datetime as dt
import json
import pathlib
import statistics
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402

MODELS = {"ecmwf_ifs025_ensemble": "European", "ncep_gefs05": "American"}
MORNING = {"STORM": (1.91, 2.17, 2.23, 2.27, 2.27, 2.49, 2.34, 2.21, 2.05, 2.02, 1.89, 1.58, 1.50),    # what a morning brings, inches, from Dec 1 every 10th day, 30 days either side:
           "CABTP": (1.56, 1.69, 1.86, 1.80, 1.74, 1.86, 1.75, 1.75, 1.75, 1.84, 1.85, 1.81, 1.77),    # research-data colorado-chart/detail.md, last table (research/far_detail.py)
           "CO070": (1.35, 1.35, 1.51, 1.47, 1.36, 1.58, 1.48, 1.49, 1.39, 1.46, 1.44, 1.35, 1.40),
           "SCEC2": (1.10, 1.16, 1.27, 1.22, 1.21, 1.41, 1.34, 1.31, 1.27, 1.32, 1.29, 1.25, 1.32),
           "SMASS": (1.64, 1.71, 1.67, 1.57, 1.50, 1.72, 1.70, 1.69, 1.80, 1.99, 2.04, 1.92, 1.83)}    # Snowmass's stands in for Highlands
SNOWIER, QUIETER = 1.25, .75                                                      # far_words.py's
FIRST, LAST = (10, 11), 14                                                        # report mornings after the run's date; NBM ends on the 10th or the 11th
PARTS = (*FIRST, *(m + 2 for m in FIRST))                                          # and where the late part of each starts
REPORT = 12                                                                       # UTC hour of the 5 am report (MST)
KEEP = dt.timedelta(days=2)                                                       # an older run says nothing any more
BEFORE = dt.timedelta(days=3)                                                     # but the one before is kept to set beside it
USUAL = json.loads((pathlib.Path(__file__).resolve().parent / "far_usual.json").read_text())
MUCH, LEAN = {"snowier": 1.5, "quieter": .5}, .4                                  # far_detail.py's
SAY = {"snowier": "active", "about usual": "around average", "quieter": "quiet"}
FELL = {"very quiet": .28, "quiet": .63, "around average": 1.01, "active": 1.30, "very active": 1.73}    # of the usual, mornings 11 to 14 (10 to 14 for the middle one): research-data colorado-chart/detail.md, "How much", and words.md
BEAT = {"quiet": "about 1 time in 6", "average": "about 4 times in 10", "active": "about 2 times in 3"}      # more than the usual fell, words.md: 17, 42, 66%
SHARES = ((.13, "almost none of"), (.29, "about a quarter of"), (.42, "about a third of"), (.58, "about half"), (.7, "about two thirds of"), (.87, "about three quarters of"), (1.13, "about"),
          (1.29, "about a quarter more than"), (1.42, "about a third more than"), (1.62, "about half again"), (1.87, "about three quarters more than"), (2.3, "about twice"))
COAST, MILES = 124.4, 50.6                                                        # degrees west and miles to a degree at 43 N, Oregon's coast


def left(fell):
    """{first morning: the members' average inches from it to the 14th}, and the same from the 12th and 13th, the late part of the first two. fell: [member, hour] from a 00z run's start."""
    return {str(m): round(float(fell[:, 24 * (m - 1) + REPORT:24 * LAST + REPORT].sum(1).mean()), 3) for m in PARTS}


def one(model, name, held):
    """(run, {place: its inches}) of a model's newest 00z run, or None when it is held or the newest is another."""
    run = ar.newest(model)
    if run.hour or am.iso(run) in held:
        return None
    got = {c: left(ar.snow(ar.read(model, am.SITES[c]), run, c, name, 1)[0]) for c in MORNING}
    if ar.newest(model) != run:
        raise OSError("a newer run came in while this one was read")
    return am.iso(run), got


def chart(site, now):
    """(run, {ensemble: {place: {first morning: inches}}}) of the newest 00z run that radar.json holds from both ensembles: its members' running totals, tenths of an inch, with the water factor taken out again."""
    j = json.loads((site / "data" / "radar.json").read_text())
    both = set.intersection(*(set(j["runs"].get(n, {})) for n in MODELS.values()))
    run = max((r for r in both if am.when(r).hour == 0 and now - am.when(r) <= KEEP), default=None)
    at = lambda m: (24 * m + REPORT) // ar.EVERY  # noqa: E731  the step that ends report morning m
    return run, {n: {c: {str(m): sum(v[at(LAST)] - v[at(m - 1)] for v in held) / len(held) / 10 / j["raised"][c][n] for m in PARTS} for c, held in j["runs"][n][run].items()} for n in MODELS.values()} if run else {}


def word(of):
    return "snowier" if of >= SNOWIER else "quieter" if of <= QUIETER else "about usual"


def share(x, whose="its"):
    return next((t for top, t in SHARES if x < top), "more than twice") + f" {whose} usual snow"


def short(t):
    """The second of two shares, with nothing hanging: "about half", "a quarter more", "about its usual"."""
    for end in (" of its usual snow", " than its usual snow", " its usual snow"):
        if t.endswith(end) and t != "about" + end:
            return t[:-len(end)]
    return t.removesuffix(" snow")


def say(of):
    w = word(of)
    return ("very " if w == "snowier" and of >= MUCH[w] or w == "quieter" and of <= MUCH[w] else "") + SAY[w]


def days(a, b):
    return f"{a:%B} {a.day} {'and' if (b - a).days == 1 else 'to'} {b.day if a.month == b.month else f'{b:%B} {b.day}'}"


def leans(lean, dates):
    """("early" or "late", the sentence), or None when neither part stands out. lean: early's share less late's, or None; dates: (first, last)."""
    if lean is None or abs(lean) < LEAN:
        return None
    a, b = dates
    return ("early", f"The snow leans early, toward {days(a, a + dt.timedelta(days=1))}.") if lean > 0 else ("late", f"The snow leans late, toward {days(a + dt.timedelta(days=2), b)}.")


def signals(each, lean, was, now, dates):
    """The first paragraph. each: {ensemble: its share}; lean: early's share less late's, or None; was: the word of the run before for these days, or None; dates: (first, last)."""
    eu, us = (each[n] for n in ("European", "American"))
    side = [(x >= 1.13) - (x < .87) for x in (eu, us)]
    both = f"each has {share(eu)}" if share(eu) == share(us) else f"the European has {share(eu)}, the American {short(share(us))}"
    out = ["Both ensembles are close to what they usually show this far out." if side == [0, 0] else f"Both ensembles are {'a little ' if now == SAY['about usual'] else ''}{'above' if side[0] > 0 else 'below'} what they usually show this far out: {both}." if side[0] == side[1]
           else f"The two ensembles disagree this far out: {both}. The word is the middle of the two." if side[0] == -side[1] and abs(eu - us) >= .4 else f"This far out, {both}."]
    if leans(lean, dates):
        out.append(leans(lean, dates)[1])
    if was:
        out.append(f"The run a day earlier {'also said' if was == now else 'said'} {was} for all but the last of these days{'' if was.split()[-1] == now.split()[-1] else ', so the word has changed'}.")
    return " ".join(out)


def place(x, short=False):
    """Where a longitude (degrees west) between 36 and 50 N is, seen from Colorado; short: without what that means for Colorado."""
    off = round((x - COAST) * MILES, -2)
    at, seen = (f"about {off:,.0f} miles off the West Coast", "") if off >= 200 else ("near the West Coast", "") if x >= 119 else ("over the West", ", upstream of Colorado") if x >= 109 else ("over the Rockies", "") if x >= 103 else ("east of Colorado", ", already past it")
    return at if short else at + seen


def pattern(j, now, dates):
    """The second paragraph, from compare.json, or None when it doesn't reach over the stretch or can't be read."""
    try:
        a, b = dates
        t = [d for d in j["days"] if a <= (am.when(d["t"]) + dt.timedelta(hours=REPORT - 1)).date() <= b]        # 5 pm the day before (a 00z run) and 5 am the same day (a 12z one) are inside a morning's report
        if len(t) < (b - a).days:
            return None
        eu, ai = (sum(d["west"][i] for d in t) / len(t) for i in (0, 1))
        low, clear = [d["low"][0] for d in t if d["low"][0] is not None], 2 * sum(d["clear"] for d in t) >= len(t)
        west = "higher than usual" if eu >= 30 else "lower than usual" if eu <= -30 else "about usual"
        if 2 * len(low) <= len(t):
            out = f"No clear trough, the dip in the jet stream that carries storms, sits near the West, and pressure there is {west}."
        else:
            first, last, far, near = (place(x, True) for x in (low[0], low[-1], max(low), min(low)))
            where = (f"sits {place(statistics.median(low))}" if max(low) - min(low) < 15 or far == near else f"is {first} at first and {last} by the end" if abs(low[0] - low[-1]) >= 15 and first != last
                     else f"is anywhere from {far} to {near} over these days")
            out = f"The trough, the dip in the jet stream that carries storms, {where}. Pressure over the West is {west}."
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        return None
    if abs(ai - eu) < 30 or not clear:
        return f"{out} The European AI ensemble {'has nearly the same pressure over the West' if abs(ai - eu) < 30 else 'is not clearly different there'}."
    w = now.split()[-1]
    more, side = 1 if ai < eu else -1, {"active": 1, "quiet": -1}.get(w, 0)
    end = f"which leans toward {'more' if more > 0 else 'less'} snow" if not side else f'which fits "{w}"' if more == side else f'a sign against "{w}"'
    return f"{out} The European AI ensemble {'brings lower' if more > 0 else 'keeps higher'} pressure {'into' if more > 0 else 'over'} the West, {end}."


def meant(now):
    w = now.split()[-1]
    return (f'In six past winters the five Colorado mountains got {share(FELL[now], "their")} after "{now}" this far out.' + (" Unlike the other words, this one has had no test of its own." if now == "very active" else "")
            + f' {"It" if w == "average" else f"Counting all {w} runs together, it"} beat the usual {BEAT[w]}.')


def average(c, a, b):
    """What the mornings a to b bring together in Colorado, on average, in inches."""
    first = dt.date(a.year - (a.month < 7), 12, 1)
    return sum(float(np.interp((a - first).days + i, range(0, 130, 10), MORNING[c])) for i in range((b - a).days + 1))


def words(run, by, was=None, look=None):
    """{place: {first morning: its word and share}}. by: {ensemble: {place: {first morning: inches}}}; was: the same of the 00z run a day before, when it is held; look: compare.json."""
    d = am.when(run).date()
    k = (d - dt.date(d.year - (d.month < 7), 10, 1)).days - 54                    # days since Nov 24, as in far_usual.json
    if not 0 <= k < 120:
        return {}
    out, day = {}, lambda m: d + dt.timedelta(days=m)
    for c in next(iter(by.values())):
        out[c] = {}
        for m in FIRST:
            each = {n: by[n][c][str(m)] / USUAL[n][c][str(m)][k] for n in by}
            of = sum(each.values()) / len(each)
            x = out[c][day(m).isoformat()] = {"word": word(of), "of": round(of, 2), "to": day(LAST).isoformat()}
            x["avg"] = round(average(c, day(m), day(LAST)) if c in MORNING else sum(USUAL[n][c][str(m)][k] * ar.WATER[c][n] for n in by) / len(by), 1)
            now, late, dates, lean, before = say(of), str(m + 2), (day(m), day(LAST)), None, None
            if all(late in v[c] for v in by.values()):                            # a run held from before this was added has no late part
                lean = sum((v[c][str(m)] - v[c][late]) / (USUAL[n][c][str(m)][k] - USUAL[n][c][late][k]) - v[c][late] / USUAL[n][c][late][k] for n, v in by.items()) / len(by)
            if c not in MORNING:
                if leans(lean, dates):
                    x["lean"], x["leans"] = leans(lean, dates)
                continue
            if was and k and all(str(m + 1) in v[c] for v in was.values()):
                before = say(sum(v[c][str(m + 1)] / USUAL[n][c][str(m + 1)][k - 1] for n, v in was.items()) / len(was))
            x |= {"say": now.capitalize(), "by": {n: round(v, 2) for n, v in each.items()}, "why": [t for t in (signals(each, lean, before, now, dates), look and pattern(look, now, dates), meant(now)) if t]}
    return out


def far(site, now):
    """Writes far-words.json from what is at hand, then reads what is new and writes it again: Alta and Jackson ask nobody, so they never wait for a slow answer. Returns what went wrong."""
    f, bad = site / "data" / "far-words.json", []
    try:
        held = json.loads(f.read_text())["held"]
    except (OSError, ValueError, KeyError):
        held = {}
    try:
        look = json.loads((site / "data" / "compare.json").read_text())
    except (OSError, ValueError):
        look = None                                                               # the box then says nothing of the pattern
    try:
        theirs, by = chart(site, now)
        two = words(theirs, by) if theirs else {}
    except (OSError, ValueError, KeyError, IndexError) as e:
        theirs, two = None, {}
        bad.append(f"Alta and Jackson, from radar.json: {type(e).__name__}: {e}"[:200])

    def save():
        kept = {n: {r: v for r, v in sorted(by.items(), reverse=True) if now - am.when(r) <= BEFORE} for n, by in held.items()}
        both = set.intersection(*(set(kept.get(n, {})) for n in MODELS.values()))     # the newest run both ensembles have
        run = max((r for r in both if now - am.when(r) <= KEEP), default=None)
        was = run and am.iso(am.when(run) - dt.timedelta(days=1))
        places = words(run, *({n: kept[n][r] for n in MODELS.values()} if r in both else None for r in (run, was)), look) if run else {}
        out = {"made": am.iso(now), "run": run, "last": (am.when(run).date() + dt.timedelta(days=LAST)).isoformat() if run else None, "chart": theirs, "places": places | two, "held": kept}
        f.write_text(json.dumps(out, separators=(",", ":")))
    save()
    with cf.ThreadPoolExecutor(len(MODELS)) as pool:
        for name, job in {n: pool.submit(one, k, n, held.get(n, {}).keys()) for k, n in MODELS.items()}.items():
            try:
                got = job.result()
                if got:
                    held.setdefault(name, {})[got[0]] = got[1]
            except Exception as e:  # noqa: BLE001  one ensemble down must not take the other's runs
                bad.append(f"{name}: {type(e).__name__}: {e}"[:200])
    save()
    return bad


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    problems = far(pathlib.Path(sys.argv[1]), dt.datetime.now(am.UTC))
    for p in problems:
        print(f"::warning::the word past NBM: {p}")
    sys.exit(1 if problems else 0)
