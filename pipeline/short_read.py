#!/usr/bin/env python3
"""What a short update reads (pipeline/SCAN-SHORT.md): the newest model run against the run before it at our resorts, and whether it moves any number of ours.

  python3 pipeline/short_read.py --due                                  which short update this clock time is, and whether it is due, done, or the afternoon one was missed
  python3 pipeline/short_read.py --for noon|utah|evening|night          the read below (needs git; numpy and pillow for the single run)
  python3 pipeline/short_read.py --row CLN 2026-12-31 12                the row for a number of ours that moves to 12", ready to paste
  python3 pipeline/short_read.py --landed                               after a refused push: did a main update land meanwhile?
From the repo root; none of them writes a file. --for prints, in this order:
  0. when the last update, short or not, was saved
  1. the new release against the previous run of the SAME model, never one model against another:
       noon, evening   the American ensemble's average water, by day, midnight to midnight
       noon, evening, night   the European single run's water by report morning (5 am to 5 am), off the app's storm-track pictures (site branch: up an hour before its snow map), and how far it reaches
       utah            the lines of fam_total.py's page that give amounts and a start, for each number of ours whose chart is newer than the one it had
       evening         whether today's 12z Utah charts are in and since when, and the same lines for each number logged before they were
  2. each of our snow numbers still ahead, with the models now against those at hand when that number was last logged, and LOOK, BY EYE or "stands" (the rule, below)
  3. each standing GO or WATCH, with what the new single run did to its mornings, and DANGER (below)
  4. what to put in a row's `method` and `writer`, and a last line that says it all.

THE RULE (fixed Dec 26 2026 and revised that day after its review, both before any short update ran; the page's own for "newer runs", save_update.moved()). For a number of ours, take the average of NBM, the European and the
American ensemble over its report mornings still ahead: then (the saved update in which that number was last logged, since(): an update that left the number alone doesn't
start the count again, so small moves add up) and now. Moved by 5" or more, or by 2" or more and at least a third: LOOK. Where it had come that far by the last saved update too, it says so.
Then: the inches the page showed at that update. Now: NBM's newest inches; for the two ensembles the same inches times the change in their average water between the newest run in by then
and the newest run now, days midnight to midnight. (The afternoon update reads the 12z European ensemble early, before that copy: SCAN-SHORT.md step 4 says what to do then.) After the Utah charts (utah) their inches come from the charts themselves, both times, where both can be read;
in the evening the charts are a second line of their own, by the same bar. So one new ensemble run
is one vote of three, and a model with no newer run hasn't moved, and is named. Fewer than two models with inches, or an ensemble with under THIN" of water then and more now: no answer, and it says so ("by eye").
Tomorrow's report takes today's hours, and a run that began today holds only the last of them. The hours it lacks brought between nothing and all that the older run had for today, so the
average now has two ends. Both reach the bar the same way: LOOK. Neither does: it stands. Else: by eye, with both ends and today's water in each run.
A single run never counts here: it is one run (research/backtest.md, "Is the newest European run closer than the average of the last three?"). DANGER is the one thing it can raise:
under half the water of its run before over a standing GO's or WATCH's report mornings, from at least DANGER_IN" of it.

THE ROW (--row). Range: a storm already falling, or a number to or from 0": rest_of_storm.spread(); 6" or more first due 4 to 9 days out, and Colorado's tested calls: band_score.py --range; else the old ends times new over old.
Water, and water at the stake: times new over old (blank from 0"). Confidence: as it was. A best day's single-morning row moves in the same proportion; tomorrow's in Colorado: band_score.py --range.
"""
import argparse
import csv
import datetime as dt
import io
import json
import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_data as ad  # noqa: E402
import app_maps as am  # noqa: E402
import band_score as bs  # noqa: E402
import brief_check as bc  # noqa: E402
import fam_total as ft  # noqa: E402
import rest_of_storm as rs  # noqa: E402
import save_update as su  # noqa: E402
import score_forecasts as sf  # noqa: E402

FLOW = {"ecmwf": "ecmwf_ifs025_ensemble", "gefs": "ncep_gefs05"}
NAMES = {"nbm": "NBM", "ecmwf": "European", "gefs": "American"}
SITES = ("CLN", "JHRV", "STORM", "CABTP", "SCEC2", "CO070", "SMASS")
THIN, DANGER_IN, SHOW = 0.1, 0.3, 0.1            # inches of water
NEW_H = 9                                        # a single run is in 5 to 7 hours after its start; an older one is the last update's
DAY = dt.timedelta(1)
SAVES = 40                                       # saved updates looked through for the one that logged a number: over five days
STARTS = {"noon": ("11:45", "12:45"), "utah": ("16:00", "17:15"), "evening": ("17:45", "20:00"), "night": ("23:00", "23:45")}   # MT, when each may start (SCAN-SHORT.md step 1)


def days(a, b):
    a, b = (dt.date.fromisoformat(x) for x in (a, b))
    return [(a + dt.timedelta(n)).isoformat() for n in range((b - a).days + 1)]


def clock(t):
    return f"{t.astimezone(ad.MT):%a %-I:%M %p}"


def z(run):
    return f"{run[8:]}z {dt.date(int(run[:4]), int(run[4:6]), int(run[6:8])):%a} {int(run[4:6])}/{int(run[6:8])}"


def day(d):
    d = dt.date.fromisoformat(d)
    return f"{d:%a} {d.month}/{d.day}"


# ------------------------------------------------------------------ the runs
def flow_runs(git, model):
    """[(when it was saved, run, {site: {day: average water}}, {site: {day: (average water, hours)}})] of an ensemble, oldest first: its whole days, and the day it begins on where it holds only a part."""
    out = []
    for p in git.newest("flow", f"runs/{model}", 9, r"/\d{10}\.json$"):
        j, whole, part = json.loads(git.read("flow", p)), {}, {}
        for c, s in j["sites"].items():
            water = {d: (.3 * x["water_in"][0] + .4 * x["water_in"][1] + .3 * x["water_in"][2], x["hours"]) for d, x in s.get("days", {}).items() if x["water_in"]}
            whole[c] = {d: w for d, (w, h) in water.items() if h >= 24}
            part[c] = {d: x for d, x in water.items() if x[1] < 24 and d == min(water)}
        out.append((ad.when(j["fetched"]), j["run"], whole, part))
    return out


def nbm(git):
    """{site: {report morning: inches}} of the newest NBM page."""
    j = json.loads(git.read("flow", git.newest("flow", "runs/nbm")[0]))
    return {c: {x["morning"]: x["snow_in"] for x in s["days"] if x["snow_in"] is not None} for c, s in j["sites"].items()}


def single(git, run):
    """{site: {report morning: water}} of a European single run, off its storm-track pictures (app_maps.py: red = round(100 * sqrt(inches in the 6 h before)))."""
    from PIL import Image
    top = "data/track.json" if json.loads(git.read("site", "data/track.json"))["run"] == run else f"data/runs/{''.join(x for x in run if x.isdigit())[:10]}/track.json"
    j, start, got = json.loads(git.read("site", top)), ad.when(run), {c: {} for c in SITES}
    assert j["run"] == run, (top, j["run"], run)
    at = {c: (round((am.SITES[c]["lon"] - j["w"]) / j["step"]), round((j["n"] - am.SITES[c]["lat"]) / j["step"])) for c in SITES}
    for f in j["frames"]:
        t = start + dt.timedelta(hours=f["h"])
        if t.hour % 6 == 0:
            im = Image.open(io.BytesIO(subprocess.run(["git", "-C", str(ad.ROOT), "show", f"origin/site:data/{f['img']}"], capture_output=True, check=True).stdout)).convert("RGB")
            d = (t - dt.timedelta(hours=12, seconds=1)).date() + DAY                   # the report of this 12Z, 5 am standard time
            for c in SITES:
                got[c].setdefault(d.isoformat(), []).append((im.getpixel(at[c])[0] / 100) ** 2)
    return {c: {d: sum(v) for d, v in x.items() if len(v) == 4} for c, x in got.items()}


def pair(runs, evening):
    """(new, before) of the single run, from the page's own list (data/runs.json): for `evening` the 18z one against that day's 12z, else the newest 00z or 12z against the one before."""
    whole = runs["track"]
    new = runs["short"]["track"][:1] if evening else whole[:1]
    return new[0], next(r for r in whole if r < new[0])


# ------------------------------------------------------------------ the rule
def moved(was, now):
    """save_update.py's bar on two averages."""
    by = abs(now - was)
    return by >= 5 or by >= 2 and by >= was / 3


def water(run, site, want):
    """(water of all those days, of the one the run holds only in part, its hours) in a run; None if it lacks one."""
    whole, part = run[2].get(site, {}), run[3].get(site, {})
    cut = [d for d in want if d not in whole]
    if any(d not in part for d in cut):
        return None
    return (sum(whole[d] if d in whole else part[d][0] for d in want), *(part[cut[0]] if cut else (whole[want[0]], 24)))


def change(runs, site, want, by):
    """An ensemble over some days, between the newest run saved by `by` and the newest one: {"then", "least", "most": water, "new": False where both are one run, "today": what each holds of the first day, or ""}.
    A new run that began on the first of those days lacks its first hours: they brought between nothing and what the older run had for the day. None where either run lacks a day."""
    then, now = [r for r in runs if r[0] <= by][-1:], runs[-1:]
    a, b = (r and water(r[0], site, want) for r in (then, now))
    if not a or not b:
        return None
    lost = a[1] if b[2] < a[2] else 0
    each = [[r[0][2][site].get(d) for d in want] for r in (then, now)]               # a run past its own end holds the one before it (fetch_flow.py): the same water to the hundredth on every day
    return {"then": a[0], "least": b[0], "most": b[0] + lost, "new": then[0][1] != now[0][1] and (None in each[1] or each[0] != each[1] or not a[0]),
            "today": f"{a[1]:.2f}\" in {a[2]} h of today -> {b[1]:.2f}\" in its last {b[2]} h" if b[2] < a[2] else ""}


def since(saves, site, k):
    """The saved update in which this number was last logged: the oldest of the newest ones that hold it as it is now (its day, mornings, amounts and last call), or one after it that kept the
    models. The newest where none holds it."""
    same = lambda x: [(y or {}).get(f) for y in (x, x.get("rest")) for f in ("issued", "first", "last", "lo", "ml", "hi")] + (x.get("trend") or [])[-1:]   # noqa: E731
    out = []
    for u in saves:
        if not any(same(x) == same(k) for x in u["calls"].get(site, [])):
            break
        out.append(u)
    return next((u for u in reversed(out) if u["models"].get(site)), (out or saves[:1])[-1])


def card(site, k, base, flow, new_nbm, today, charts=None):
    """One number of ours: {"name", "text", "look": True, False, or None for by eye, "was", "now": the average, its end nearer our last one}."""
    k = k.get("rest") or k
    first = max(k["first"], (today + DAY).isoformat())
    want = days(first, k["last"])
    then = {m["d"]: m for m in base["models"].get(site, [])}
    inches = lambda m: sum(then[d][m] for d in want) if all(then.get(d, {}).get(m) is not None for d in want) else None  # noqa: E731
    got, told, eye, part, newer = {}, [], [], [], False
    if (a := inches("nbm")) is not None and all(d in new_nbm.get(site, {}) for d in want):
        got["nbm"] = a, *[sum(new_nbm[site][d] for d in want)] * 2
        told.append(f"NBM {a:.1f} -> {got['nbm'][1]:.1f}")
    for m, runs in flow.items():
        if charts and m in charts:
            got[m], newer = (charts[m][0], *[charts[m][1]] * 2), True
            told.append(f"{NAMES[m]} {charts[m][0]:.1f} -> {charts[m][1]:.1f}")
        elif (a := inches(m)) is not None:
            r = change(runs, site, [(dt.date.fromisoformat(d) - DAY).isoformat() for d in want], ad.when(base["at"]))
            if not r:
                told.append(f"{NAMES[m]} can't be compared")
            elif not r["new"]:
                got[m] = a, a, a
                told.append(f"{NAMES[m]} {a:.1f}, no newer run for it")
            elif r["then"] < THIN <= r["least"]:
                eye.append(f"{NAMES[m]} was dry and now has {r['least']:.1f}\" of water")
            else:
                by = [r[x] / r["then"] if r["then"] >= THIN else 1 for x in ("least", "most")]
                got[m], newer = (a, *(a * x for x in by)), True
                told.append(f"{NAMES[m]} {a:.1f} -> {a * by[0]:.1f}" + (f" to {a * by[1]:.1f}" if f"{a * by[0]:.1f}" != f"{a * by[1]:.1f}" else ""))
                part += [f"{NAMES[m]} {r['today']}"] * bool(r["today"])
    out = {"name": f"{bc.NAMES[site]} {first}..{k['last']}: ours {k['ml']:g}\"" + (f" ({k['lo']:g}-{k['hi']:g})" if k.get("lo") is not None else ""), "look": None, "was": None, "now": None}
    said = ", ".join(told)
    if len(got) < 2 or eye:
        return out | {"text": f"BY EYE: {'; '.join(eye) or 'fewer than two models can be compared'} ({said or 'nothing to compare'})"}
    was, *ends = (sum(x[i] for x in got.values()) / len(got) for i in range(3))
    reach = [moved(was, x) for x in ends]
    text = f"Average {was:.1f}\" -> {ends[0]:.1f}\"" + (f" to {ends[1]:.1f}\"" if f"{ends[0]:.1f}" != f"{ends[1]:.1f}" else "") + f" ({said}): "
    if any(reach) and not (all(reach) and (ends[0] > was) == (ends[1] > was)):
        return out | {"text": text + f"BY EYE: the new run lacks today's first hours, so tomorrow's report can't be matched. {'; '.join(part)}"}
    return out | {"look": reach[0], "was": was, "now": min(ends, key=lambda x: abs(x - was)),
                  "text": text + ("LOOK" if reach[0] else "stands" if newer else "no newer ensemble run, so only NBM could move it")}


def danger(new, old, site, want):
    """(water before, now) of the single run over some report mornings it has in both runs, and whether it is a danger."""
    have = [d for d in want if d in new[site] and d in old[site]]
    a, b = (sum(x[site][d] for d in have) for x in (old, new))
    return a, b, a >= DANGER_IN and b < a / 2


# ------------------------------------------------------------------ the page
def table(title, new, old, today):
    out = [title]
    for c in SITES:
        both = [d for d in sorted(new.get(c, {})) if d in old.get(c, {}) and d > today.isoformat()]
        cells = [f"{dt.date.fromisoformat(d):%a} {int(d[5:7])}/{int(d[8:])} {old[c][d]:.2f}>{new[c][d]:.2f}" for d in both if max(old[c][d], new[c][d]) >= SHOW]
        out.append(f"  {c:5} all {sum(old[c][d] for d in both):.1f}>{sum(new[c][d] for d in both):.1f}" + (": " + ", ".join(cells) if cells else ": dry"))
    return out


def charts_of(tmp, site, now):
    """The checkout of one site's Utah charts, fetched once a run."""
    runs = pathlib.Path(tmp) / site
    if not runs.exists():
        ft.fetch(ft.uf.SITES[site], now.astimezone(ft.MST).date(), runs)
    return runs


def charts_since(tmp, now):
    """When today's 12z Utah charts were saved to our branch, or None if they aren't in."""
    path = f"utah/{ft.uf.SITES['CLN']}-fam/{now.astimezone(ad.MT):%Y%m%d}12.json"
    runs = charts_of(tmp, "CLN", now)
    if not (runs / path).exists():
        return None
    git = lambda *a: subprocess.run(["git", "-C", str(runs), *a], check=True, capture_output=True, text=True).stdout   # noqa: E731
    git("fetch", "-q", f"--shallow-since={now.astimezone(ad.MT):%Y-%m-%d}T12:00:00Z", "--filter=blob:none", "origin", git("branch", "--show-current").strip())
    return ad.when(git("log", "FETCH_HEAD", "--diff-filter=A", "--format=%cI", "--", path).split()[-1])


def utah(tmp, site, first, last, base, now):
    """(fam_total.py's page, {model: (inches then, now)}) for some mornings, where there is a newer chart than `base` had; its reason, {} where it can't be read."""
    try:
        runs = charts_of(tmp, site, now)
        page = ft.report(runs, site, first, last, now)
        ends = ft.nr.needed(first, last)[::4] + [ft.nr.needed(last, last)[-1] + dt.timedelta(hours=6)]
        saved = sorted(p.stem for p in (runs / "utah" / f"{ft.uf.SITES[site]}-fam").glob("*.json"))
        was = "".join(x for x in ((base["runs"].get("utah") or {}).get(site) or "") if x.isdigit())[:10]
        newest, both = saved[-1], {}
        if was and newest > was:
            a, b = (ft.read_run(runs, site, r, ends) for r in (was, newest))
            both = {f: tuple(sum(x[f]["total"]) / 2 for x in (a, b)) for f in FLOW if "total" in a[f] and "total" in b[f]}
        if newest <= was:
            return [], {}
        keep = ("run ", "European", "American", "SPLIT", "ALTA'S START", "COLORADO'S START", "STORM TEMPERATURE", "SNOW WORDS", "INFORMATION", "NOT THE NEWEST")
        return [page[0], *(x for x in page[1:] if x.startswith("  ") and x.strip().startswith(keep))], both
    except (ValueError, OSError) as e:
        return [f"  {site} {first}..{last}: no chart figure ({e})"], {}


def report(what, git, now, tmp):
    today, looks, eye, dangers = now.astimezone(ad.MT).date(), [], [], []
    saves = su.load(ad.ROOT, SAVES)
    last = saves[0]
    out = [f"LAST UPDATE SAVED: {clock(ad.when(last['at']))}" + (", a short one" if last.get("short") else "")]
    flow = {m: flow_runs(git, k) for m, k in FLOW.items()}
    new = old = charted = None
    if what != "utah":
        try:
            a, b = pair(json.loads(git.read("site", "data/runs.json")), what == "evening")
            if now - ad.when(a) > dt.timedelta(hours=NEW_H):
                raise LookupError(f"the newest there is {a}, not a new one")
            new, old = single(git, a), single(git, b)
            reach = max(new["CLN"])
            out += table(f"EUROPEAN SINGLE RUN, {a} against {b}. Water in inches by report morning, before>new. One run, and it ends with the report of {day(reach)}: credit it with nothing later:", new, old, today)
        except Exception as e:  # noqa: BLE001  the ensembles still count
            out.append(f"EUROPEAN SINGLE RUN: couldn't be read ({type(e).__name__}: {e}). Say so in the note.")
    if what in ("noon", "evening"):
        (_, r0, w0, _), (t, r1, w1, _) = flow["gefs"][-2:]
        out += table(f"AMERICAN ENSEMBLE, {z(r1)} (saved {t.astimezone(ad.MT):%-I:%M %p}) against {z(r0)}. Average water in inches by day, before>new:", w1, w0, today)
    if what == "utah":
        out.append("UTAH'S CHARTS:")
    if what == "evening":
        try:
            charted = charts_since(tmp, now)
            out.append("UTAH'S 12z CHARTS: " + ("not in." if not charted else f"in since {clock(charted)}, " + (
                "before the last update was saved." if charted <= ad.when(last["at"]) else "after the last update was saved: NEW, weigh them as a new run.")))
        except (ValueError, OSError, IndexError, subprocess.CalledProcessError) as e:
            out.append(f"UTAH'S 12z CHARTS: couldn't look ({type(e).__name__}).")
    cards, page, start = [], nbm(git), len(out)
    for site, held in ad.our_calls(ad.ROOT, today)[1].items():
        for k in json.loads(json.dumps(held)):
            left = k.get("rest") or k
            if left["last"] <= today.isoformat() or left["ml"] is None:
                continue
            charts, base = {}, since(saves, site, k)
            if what == "utah" or charted and charted > ad.when(base["at"]):
                lines, charts = utah(tmp, site, dt.date.fromisoformat(max(left["first"], (today + DAY).isoformat())), dt.date.fromisoformat(left["last"]), base, now)
                out += lines
            got = [card(site, k, base, flow, page, today, charts if what == "utah" else None)] + [card(site, k, base, flow, page, today, charts)] * bool(charts and what == "evening")
            was = card(site, k, base, {m: [r for r in v if r[0] <= ad.when(last["at"])] for m, v in flow.items()}, {site: {m["d"]: m["nbm"] for m in last["models"].get(site, []) if "nbm" in m}}, today)
            for n, c in enumerate(got):
                text = c["text"] + (f", start at {max(0, rs.whole(left['ml'] + c['now'] - c['was']))}\"" if c["look"] else "")
                if c["look"] and was["look"] and base is not last and not charts:
                    text += f". It had come to {was['now']:.1f}\" by the last update too"
                cards.append(f"  {c['name']}. Logged {clock(ad.when(base['at']))}. {text}" if not n else f"    By Utah's 12z charts: {text}")
            seen = [c["look"] for c in got]
            (looks if True in seen else eye if None in seen else []).append(f"{bc.NAMES[site]} {left['first']}..{left['last']}")
    out += ["  none newer than those our numbers had"] * (what == "utah" and len(out) == start)
    ran = ", ".join(f"{NAMES[m]} {z(v[-1][1])}" for m, v in flow.items())
    out += [f"OUR NUMBERS, each against the models at hand when it was last logged (newest now: {ran}):", *(cards or ["  none ahead"]), "OUR CALLS:"]
    calls = [(r, c) for r, v in ad.decisions(ad.ROOT, today).items() for c in v if c["call"] != "SKIP" and c["to"] > today.isoformat()]
    for r, c in calls:
        said = ""
        if new and c["site"] in new:
            was, is_, bad = danger(new, old, c["site"], days(max(c["from"], (today + DAY).isoformat()), c["to"]))
            said = ". Single run, water on its mornings" + (f" to {day(reach)}, where it ends" if reach < c["to"] else "") + f": {was:.2f} -> {is_:.2f}" + (": DANGER" if bad else "")
            dangers += [f"{c['call']} {ad.REGIONS[r]['name']} {c['from']}..{c['to']}"] * bad
        out.append(f"  {c['call']} {ad.REGIONS[r]['name']} ({bc.NAMES.get(c['site'], c['site'])}) {c['from']}..{c['to']}, tier {c['tier']}{said}")
    out += ["  none ahead"] * (not calls)
    out.append(f"A row, if one is due: method {bc.current_method()}, writer <model>/short@{now.astimezone(ad.MT):%H:%M}")
    said = [f"{word}: {'; '.join(x)}." for word, x in (("DANGER", dangers), ("LOOK AT", looks), ("BY EYE", eye)) if x]
    return out + [" ".join(said) or "NOTHING REACHES THE BAR: no number and no call moves."]


# ------------------------------------------------------------------ the other three
def due(now, saves, states):
    """The line that says which short update this is and whether to do it (SCAN-SHORT.md step 1). saves: the saved updates; states: live/states.md."""
    t = now.astimezone(ad.MT)
    today, at = t.date(), f"{t:%H:%M}"
    name = next((n for n, (a, b) in STARTS.items() if a <= at <= b), None)
    if not name or name == "utah" and today < sf.PM_EARLY_FROM:                  # until then the afternoon update itself runs at that hour
        return "NOT DUE: no short update starts now."
    done = [u["short"] for u in saves if u.get("short") and ad.when(u["at"]).astimezone(ad.MT).date() == today and u["short"] >= STARTS[name][0]]
    if done:
        return f"ALREADY DONE: {name}, saved at {done[0]}."
    if name == "utah" and f"({today}, afternoon)" not in "".join(x for x in states.splitlines() if x.startswith("## ")):
        return "AFTERNOON MISSED: do that update instead, whole."
    return f"DUE: {name}"


def row(log, calls, site, first, ml, now):
    """The csv lines for a number of ours that moves to `ml` (header, "The row"). log: the rows of live/forecasts.csv; calls: app_data.our_calls()'s."""
    t = now.astimezone(ad.MT)
    today, tomorrow = t.date(), t.date() + DAY
    k = next((k for k in calls.get(site, []) if (k.get("rest") or k)["first"] == first), None)
    if not k:
        raise SystemExit(f"STOP: no number of ours at {site} starts {first}. Those there: {', '.join((x.get('rest') or x)['first'] for x in calls.get(site, [])) or 'none'}.")
    falling, k = k["first"] <= today.isoformat() or bool(k.get("part")), k.get("rest") or k
    if k["first"] <= today.isoformat():
        raise SystemExit("STOP: this storm is falling and has no row for what is left. Run python3 pipeline/rest_of_storm.py and log the row it asks for.")
    a, b = (dt.date.fromisoformat(k[x]) for x in ("first", "last"))
    old = next(r for r in reversed(bs.system_ranged(log)) if r["site"].strip() == site and sf.snow_window(r)[:2] == (a, b))
    by, past = ml / k["ml"] if k["ml"] else None, bs.learned_range(site, ml, (a - today).days, (b - a).days + 1)
    share = tuple(x / ml for x in past) if past else bs.start_shares(ml, (a - today).days)

    def ends(lo, hi, ml, share=None):
        lo, hi = rs.spread(ml) if falling or not by else (bs.half_up(x) for x in ((ml * share[0], ml * share[1]) if share else (lo * by, hi * by)))
        return {"snow_ml": f"{ml:g}", "snow_lo": min(lo, ml), "snow_hi": max(hi, ml)}
    end = b - DAY
    new = {"issued": today, "site": site, "start": end if end == today else max(a - DAY, tomorrow), "end": end, "conf": old["conf"], "source": "system",
           "note": f"short: {k['ml']:g} to {ml:g}in; <why>", "snow_from": a, "snow_to": b, **ends(k["lo"], k["hi"], ml, share),
           **{x: f"{float(old[x]) * by:.2f}" for x in ("water_ml", "water_lo", "water_hi", "pw_ml", "pw_lo", "pw_hi") if by is not None and (old[x] or "").strip()},
           "method": bc.current_method(), "writer": f"<model>/short@{t:%H:%M}"}
    out, alone = [new], k.get("alone")
    if alone and alone["ml"] is not None and alone["day"] > today.isoformat():
        one = min(ml, rs.whole(alone["ml"] * (by or 0)))
        past = bs.learned_range(site, one, (dt.date.fromisoformat(alone["day"]) - today).days, 1)
        out.append({x: new[x] for x in ("issued", "site", "conf", "method", "writer")} | dict.fromkeys(("start", "end", "snow_from", "snow_to"), alone["day"]) | {
            "source": "system-day", "note": "short: moved with its storm; <why>", **ends(alone["lo"], alone["hi"], one, past and tuple(x / one for x in past))})
    text = io.StringIO()
    csv.DictWriter(text, list(old), restval="", lineterminator="\n").writerows(out)
    return text.getvalue().rstrip("\n")


def landed():
    """After a refused push: has a main update been pushed since this clone was pulled? Those save a file in live/updates/ without "short"."""
    git = lambda *a: subprocess.run(["git", "-C", str(ad.ROOT), *a], check=True, capture_output=True, text=True).stdout   # noqa: E731
    git("fetch", "-q", "origin", "+refs/heads/main:refs/remotes/origin/main")
    files = git("diff", "--name-only", "--diff-filter=A", "HEAD...origin/main", "--", "live/updates").split()
    mains = [pathlib.PurePosixPath(p).name for p in files if not json.loads(git("show", f"origin/main:{p}")).get("short")]
    return f"A MAIN UPDATE LANDED ({', '.join(mains)}): push nothing and end." if mains else "NO MAIN UPDATE LANDED: rebase on origin/main, keep both runs' rows, preflight.py, push."


def main(argv=None, now=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    do = ap.add_mutually_exclusive_group(required=True)
    do.add_argument("--for", dest="what", choices=tuple(STARTS))
    do.add_argument("--due", action="store_true")
    do.add_argument("--row", nargs=3, metavar=("SITE", "FIRST", "INCHES"), help="a site code, its number's first report morning still ahead, the new most likely")
    do.add_argument("--landed", action="store_true")
    a, now = ap.parse_args(argv), now or dt.datetime.now(dt.timezone.utc)
    if a.due:
        return print(due(now, su.load(ad.ROOT, SAVES), (ad.ROOT / "live" / "states.md").read_text(encoding="utf-8")))
    if a.row:
        return print(row(bs.read_forecasts(ad.ROOT), ad.our_calls(ad.ROOT, now.astimezone(ad.MT).date())[1], a.row[0], a.row[1], float(a.row[2]), now))
    if a.landed:
        return print(landed())
    subprocess.run(["git", "-C", str(ad.ROOT), "fetch", "-q", "--depth", "1", "origin", *(f"+refs/heads/{b}:refs/remotes/origin/{b}" for b in ("flow", "site"))], check=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        print("\n".join(report(a.what, ad.Git(), now, tmp)))


if __name__ == "__main__":
    main()
