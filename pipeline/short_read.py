#!/usr/bin/env python3
"""What a short update reads (pipeline/SCAN-SHORT.md): the newest model run against the run before it at our resorts, and whether it moves any number of ours.

  python3 pipeline/short_read.py --for noon|utah|evening|night          (from the repo root; needs git; numpy and pillow for the single run; writes nothing)
Prints, in this order:
  1. the new release against the previous run of the SAME model, never one model against another:
       noon, evening   the American ensemble's average water, by day, midnight to midnight
       noon, evening, night   the European single run's water by report morning (5 am to 5 am), off the app's storm-track pictures (site branch: up an hour before its snow map)
       utah            the lines of fam_total.py's page that give amounts and a start, for each number of ours whose chart is newer than the one it had
  2. each of our snow numbers still ahead, with the ensembles now against those at hand when we last changed something, and LOOK or "stands" (the rule, below)
  3. each standing GO or WATCH, with what the new single run did to its mornings, and DANGER (below)
  4. what to put in a row's `method` and `writer`, and a last line that says it all.

THE RULE (fixed Dec 26 2026, before any short update ran; the page's own for "newer runs", save_update.moved()). For a number of ours, take the average of NBM, the European and the
American ensemble over its report mornings still ahead: then (the newest update that changed something, live/updates/) and now. Moved by 5" or more, or by 2" or more and at least a third: LOOK.
Then: the inches the page showed at that update. Now: NBM's newest inches; for the two ensembles the same inches times the change in their average water between the newest run in by then
and the newest run now, days midnight to midnight. (The afternoon update reads the 12z European ensemble early, before that copy: SCAN-SHORT.md step 4 says what to do then.) After the Utah charts (utah) their inches come from the charts themselves, both times, where both can be read. So one new ensemble run
is one vote of three, and a model with no newer run hasn't moved. Fewer than two models with inches, or an ensemble with under THIN" of water then and more now: no answer, and it says so ("by eye").
A single run never counts here: it is one run (research/backtest.md, "Is the newest European run closer than the average of the last three?"). DANGER is the one thing it can raise:
under half the water of its run before over a standing GO's or WATCH's report mornings, from at least DANGER_IN" of it.
"""
import argparse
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
import brief_check as bc  # noqa: E402
import fam_total as ft  # noqa: E402
import save_update as su  # noqa: E402

FLOW = {"ecmwf": "ecmwf_ifs025_ensemble", "gefs": "ncep_gefs05"}
NAMES = {"nbm": "NBM", "ecmwf": "European", "gefs": "American"}
SITES = ("CLN", "JHRV", "STORM", "CABTP", "SCEC2", "CO070", "SMASS")
THIN, DANGER_IN, SHOW = 0.1, 0.3, 0.1            # inches of water
NEW_H = 9                                        # a single run is in 5 to 7 hours after its start; an older one is the last update's
DAY = dt.timedelta(1)


def days(a, b):
    a, b = (dt.date.fromisoformat(x) for x in (a, b))
    return [(a + dt.timedelta(n)).isoformat() for n in range((b - a).days + 1)]


def z(run):
    return f"{run[8:]}z {dt.date(int(run[:4]), int(run[4:6]), int(run[6:8])):%a} {int(run[4:6])}/{int(run[6:8])}"


# ------------------------------------------------------------------ the runs
def flow_runs(git, model):
    """[(when it was saved, run, {site: {day: average water}})] of an ensemble, oldest first; whole days only."""
    out = []
    for p in git.newest("flow", f"runs/{model}", 9, r"/\d{10}\.json$"):
        j = json.loads(git.read("flow", p))
        water = {c: {d: .3 * x["water_in"][0] + .4 * x["water_in"][1] + .3 * x["water_in"][2] for d, x in s["days"].items() if x["hours"] == 24} for c, s in j["sites"].items()}
        out.append((ad.when(j["fetched"]), j["run"], water))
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


def ratio(runs, site, want, by):
    """(water then, water now, run now) of an ensemble over some days: the newest run saved by `by` that has them all, and the newest one now. None where there isn't one."""
    whole = [(t, r, sum(w[site][d] for d in want)) for t, r, w in runs if all(d in w.get(site, {}) for d in want)]
    then = [x for x in whole if x[0] <= by]
    return (then[-1][2], whole[-1][2], whole[-1][1]) if then else None


def card(site, k, base, flow, new_nbm, today, charts=None):
    """One number of ours: (its line, True for LOOK, False, or None for by eye)."""
    k = k.get("rest") or k
    first = max(k["first"], (today + DAY).isoformat())
    want = days(first, k["last"])
    then = {m["d"]: m for m in base["models"].get(site, [])}
    inches = lambda m: sum(then[d][m] for d in want) if all(then.get(d, {}).get(m) is not None for d in want) else None  # noqa: E731
    got, wet = {}, []
    if (a := inches("nbm")) is not None and all(d in new_nbm.get(site, {}) for d in want):
        got["nbm"] = a, sum(new_nbm[site][d] for d in want)
    for m, runs in flow.items():
        if charts and m in charts:
            got[m] = charts[m]
        elif (a := inches(m)) is not None and (r := ratio(runs, site, days((dt.date.fromisoformat(first) - DAY).isoformat(), (dt.date.fromisoformat(k["last"]) - DAY).isoformat()), ad.when(base["at"]))):
            if r[0] >= THIN:
                got[m] = a, a * r[1] / r[0]
            elif r[1] < THIN:
                got[m] = a, a
            else:
                wet.append(f"{NAMES[m]} was dry and now has {r[1]:.1f}\" of water")
    name = f"{bc.NAMES[site]} {first}..{k['last']}: ours {k['ml']:g}\"" + (f" ({k['lo']:g}-{k['hi']:g})" if k.get("lo") is not None else "")
    told = ", ".join(f"{NAMES[m]} {a:.1f} -> {b:.1f}" for m, (a, b) in got.items())
    if len(got) < 2 or wet:
        return f"  {name}. BY EYE: {'; '.join(wet) or 'only ' + (told or 'nothing') + ' can be compared'}", None
    was, now = (sum(x[i] for x in got.values()) / len(got) for i in (0, 1))
    look = moved(was, now)
    return f"  {name}. Average {was:.1f}\" -> {now:.1f}\" ({told}): {'LOOK' if look else 'stands'}", look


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


def utah(site, first, last, base, now):
    """(fam_total.py's page, {model: (inches then, now)}) for some mornings; its reason, {} where it can't be read."""
    with tempfile.TemporaryDirectory() as tmp:
        runs = pathlib.Path(tmp)
        try:
            ft.fetch(ft.uf.SITES[site], now.astimezone(ft.MST).date(), runs)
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
            keep = ("run ", "European", "American", "SPLIT", "ALTA'S START", "INFORMATION", "NOT THE NEWEST")
            return [page[0], *(x for x in page[1:] if x.startswith("  ") and x.strip().startswith(keep))], both
        except (ValueError, OSError) as e:
            return [f"  {site} {first}..{last}: no chart figure ({e})"], {}


def report(what, git, now):
    today, out, looks, eye, dangers = now.astimezone(ad.MT).date(), [], [], [], []
    base = next(iter(su.load(ad.ROOT, 1, quiet=False)))
    flow = {m: flow_runs(git, k) for m, k in FLOW.items()}
    new = old = None
    if what != "utah":
        try:
            a, b = pair(json.loads(git.read("site", "data/runs.json")), what == "evening")
            if now - ad.when(a) > dt.timedelta(hours=NEW_H):
                raise LookupError(f"the newest there is {a}, not a new one")
            new, old = single(git, a), single(git, b)
            out += table(f"EUROPEAN SINGLE RUN, {a} against {b}. Water in inches by report morning, before>new. One run:", new, old, today)
        except Exception as e:  # noqa: BLE001  the ensembles still count
            out.append(f"EUROPEAN SINGLE RUN: couldn't be read ({type(e).__name__}: {e}). Say so in the note.")
    else:
        out.append("UTAH'S CHARTS:")
    if what in ("noon", "evening"):
        (_, r0, w0), (t, r1, w1) = flow["gefs"][-2:]
        out += table(f"AMERICAN ENSEMBLE, {z(r1)} (saved {t.astimezone(ad.MT):%-I:%M %p}) against {z(r0)}. Average water in inches by day, before>new:", w1, w0, today)
    cards, page, start = [], nbm(git), len(out)
    for site, held in ad.our_calls(ad.ROOT, today)[1].items():
        for k in held:
            left = k.get("rest") or k
            if left["last"] <= today.isoformat() or left["ml"] is None:
                continue
            charts = {}
            if what == "utah":
                lines, charts = utah(site, dt.date.fromisoformat(max(left["first"], (today + DAY).isoformat())), dt.date.fromisoformat(left["last"]), base, now)
                out += lines
            line, look = card(site, k, base, flow, page, today, charts)
            cards.append(line)
            (looks if look else eye if look is None else []).append(f"{bc.NAMES[site]} {left['first']}..{left['last']}")
    out += ["  none newer than those our numbers had"] * (what == "utah" and len(out) == start)
    by = ad.when(base["at"])
    ran = ", ".join(f"{NAMES[m]} {z(next((r for t, r, _ in reversed(v) if t <= by), v[0][1]))}, now {z(v[-1][1])}" for m, v in flow.items())
    out += [f"OUR NUMBERS, against the models at hand for the update of {ad.when(base['at']).astimezone(ad.MT):%a %-I:%M %p} ({ran}):", *(cards or ["  none ahead"]), "OUR CALLS:"]
    calls = [(r, c) for r, v in ad.decisions(ad.ROOT, today).items() for c in v if c["call"] != "SKIP" and c["to"] > today.isoformat()]
    for r, c in calls:
        said = ""
        if new and c["site"] in new:
            was, is_, bad = danger(new, old, c["site"], days(max(c["from"], (today + DAY).isoformat()), c["to"]))
            said = f". Single run, water on its mornings: {was:.2f} -> {is_:.2f}" + (": DANGER" if bad else "")
            dangers += [f"{c['call']} {ad.REGIONS[r]['name']} {c['from']}..{c['to']}"] * bad
        out.append(f"  {c['call']} {ad.REGIONS[r]['name']} ({bc.NAMES.get(c['site'], c['site'])}) {c['from']}..{c['to']}, tier {c['tier']}{said}")
    out += ["  none ahead"] * (not calls)
    out.append(f"A row, if one is due: method {bc.current_method()}, writer <model>/short@{now.astimezone(ad.MT):%H:%M}")
    said = [f"{word}: {'; '.join(x)}." for word, x in (("DANGER", dangers), ("LOOK AT", looks), ("BY EYE", eye)) if x]
    return out + [" ".join(said) or "NOTHING REACHES THE BAR: no number and no call moves."]


def main(argv=None, now=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--for", dest="what", required=True, choices=("noon", "utah", "evening", "night"))
    a = ap.parse_args(argv)
    subprocess.run(["git", "-C", str(ad.ROOT), "fetch", "-q", "--depth", "1", "origin", *(f"+refs/heads/{b}:refs/remotes/origin/{b}" for b in ("flow", "site"))], check=True)
    print("\n".join(report(a.what, ad.Git(), now or dt.datetime.now(dt.timezone.utc))))


if __name__ == "__main__":
    main()
