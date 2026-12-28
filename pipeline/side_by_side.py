#!/usr/bin/env python3
"""Our snow call and every model we grade, on the same resorts, report mornings and lead times. A description, never a test.

  side_by_side.py MAIN ARCHIVE RUNS POSTS      (run by obs.yml after score_forecasts.py; exit 1 and nothing written if an input isn't there)
  MAIN: a checkout of main. ARCHIVE: the obs checkout, after scoring. RUNS: runs-<season> (utah/*-fam, *-lines, alta). POSTS: the plumes
  branch's publish-times.csv. Writes latest/side-by-side.md and nothing else.

Why (Aybars, Dec 27 2026: "are we grading the other models we're ingesting and tracking as well?"). The scorecard sets most
sources beside NBM, each on its own mornings, so two of its lines can't be compared with each other. Here they can.
It reads the scorer's own files and changes no row, score, ledger or grade. Fixed Dec 27 2026, before any of these comparisons
was computed; the scorecard was read for its layout with every digit masked, apart from the coverage counts and which side
was closer on the four three-model mornings it lists.

ROWS. One per counted `system` snow row (score_forecasts.py: the counted row of its call, own range, every morning a verified
report) issued from Dec 17 2026 (SLICE_FROM) with its last report morning by Apr 30 2027. A row is a TOTAL over its report mornings; ours can't
be split, so every model is summed over the same mornings. Lead = days from the issue date to the first morning, in the
scorecard's groups (1, 2-3, 4-7). Our rows from after the Jan 4 grading change stay by issue date here, not by the 7 pm rule.

EACH MODEL'S NUMBER for a row, from what it had out on our issue date:
  nbm               the NBM snow frozen beside the row. Rows with NBM read at the old point (score_forecasts.py, "Forecast point") are left out.
  ecmwf, gefs       Utah Snow Ensemble's two family means off its charts: the 00z run of the issue date, only if that resort's chart is shown to have
                    been up by 10:00 am MT that day (the scorecard's posting check), as fam_total.read_run() reads it: the running total at the end
                    of the last morning's 24 h less that at the start of the first's. So only two points of the chart are needed, and a European
                    line under the American one is read from its visible edge ("Covered lines"). The scorecard's own family rows
                    don't use that reading: where the lines lie together they give both families the visible line's value,
                    and where one line isn't found they have none. A site without a chart here (Targhee) has no number. Where the lines hide each other
                    and the total is only known as a range: its middle if the range is WIDE (1") or less, else no number.
  nws, opensnow-model   the logged row of the same issue date, site and mornings. NWS read at the old point: left out.
  hrrr, rrfs, rrfs-utah   the scorer's next-morning rows, so only rows of one morning at lead 1. Copper, A-Basin and Winter Park are read at the
                    resort (HRRR, RRFS); Utah's chart where it is drawn. Their run is the 12z of our issue date (06z at Alta, and everywhere from Mar 14), so
                    often newer than what our row had.
  three-way         the three-model average logged that day (the last run's, which can be later than our row), same rows as those three. Its own mix holds two of them.
INFERRED HOURS (Aybars, Dec 27 2026, card: "Only Winter Park"; added before any misses print). Winter Park states no hour for its 24 h number. Six past winters of
its reports against hourly gauges put it at 24 h to about 5 am (research/backtest.md, "Which 24 hours do Winter Park's ..."; no forecast was read for that). So for
this page alone its Utah charts, HRRR and RRFS are summed to INFERRED's hour: the charts as anywhere else, HRRR and RRFS by the scorer's own code, HRRR and RRFS at the
resort. No other script reads INFERRED, nothing goes in a score or ledger, obs.json has no report_mt there, and no test already fixed uses it. A stated hour
in obs.json wins over it. A line whose models are summed to it says how many of its rows are such rows. If its hours turn out otherwise (TODO.md), take it out of INFERRED.
No three-model average is made at Winter Park, so that line has no row there.

"Same lead" means the same day, not the same hour: our row may be from 5 am and Utah's 00z run from 9 am.

TWO TABLES per lead group. "Together": us, NBM, ecmwf and gefs, only on rows that have all four. "One at a time": each other
model beside us and NBM on the rows that have those three; two of its lines still can't be compared with each other.
A row is in a line when any member of that line says 3"+ (a second line: 6"+) for the total. Chosen by forecast, never by what fell.

NUMBERS. A storm = report mornings that touch or overlap, in one region (SLICE_REGION), among a line's own rows; one weather
system can count in two regions. Every storm counts once, however many rows it has: miss = the mean over storms of its rows' mean absolute error; lean = the same
of forecast minus reported (+ too much). Closer than NBM = storms where the source's mean miss is smaller, larger, level.
Under MIN_ROWS rows or MIN_STORMS storms: counts only. No winner is named, no P is given, and no number or rule of ours changes because of it.

WHEN IT PRINTS. Counts only before EARLY_FROM, Feb 10 2027 (Aybars's pick, Dec 27 2026: "From Feb 10, as a first impression").
Then the lines that are not HELD print. OPEN (May 1 2027) opens every line: by then every dated read has been held (TODO.md, Apr 30). HELD:
hrrr, rrfs, rrfs-utah and three-way, whose own reads are dated (research/PLAN.md section 11; "Three-model start").
The counts use whether a report counts, never its amount (test_side_by_side.py changes every amount and compares the page byte for byte).

NOT HERE, and named on the page: CAIC WRF 2 km, the Colorado avalanche center's model (research/PLAN.md section 72; it can join as one more
entry in OTHERS after its Apr 30 verdict), and the 15-day chart's ensembles, the AI ones included (saved since Dec 24, read Apr 30). Snowmass
has no stated report hour (pipeline/obs.json), and Aybars left its looser guess out, so the Utah charts, HRRR and RRFS have no row there. Utah's own pooled
median (Alta) is the same two families again, so it has no line.
"""
import csv
import datetime as dt
import pathlib
import statistics as st
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fam_total as ft  # noqa: E402
import score_forecasts as sf  # noqa: E402

OPEN = dt.date(2027, 5, 1)
EARLY_FROM = dt.date(2027, 2, 10)
LAST = dt.date(2027, 4, 30)
BIG = (3.0, 6.0)
WIDE = 1.0
MIN_ROWS, MIN_STORMS, EPS = sf.SLICE_THIN, 10, 1e-9
NAMES = {"ours": "Our call", "nbm": "NBM", "ecmwf": "Utah charts, European", "gefs": "Utah charts, American",
         "nws": "NWS point forecast", "opensnow-model": "OpenSnow's model",
         "hrrr": "HRRR", "rrfs": "RRFS", "rrfs-utah": "RRFS, Utah's chart", "three-way": "Three-model average"}
TOGETHER = ("ours", "nbm", "ecmwf", "gefs")
OTHERS = ("nws", "opensnow-model", "hrrr", "rrfs", "rrfs-utah", "three-way")
HELD = ("hrrr", "rrfs", "rrfs-utah", "three-way")
FAMILY = ("ecmwf", "gefs")
NO_HOUR = "no stated report hour at this resort"
NEXT = {"hrrr": "hrrr-model", "rrfs": "rrfs-model", "rrfs-utah": "rrfs-utah"}
INFERRED = {"CABTP": "05:00"}    # header, INFERRED HOURS: a guess, for this page alone
SUMMED = (*FAMILY, *NEXT)        # the members summed over the report's hours, so the ones a guessed hour touches
AT_RESORT = ("CO070", "SCEC2", "CABTP")   # HRRR and RRFS snow is read at the resort here (score_forecasts.py, "RRFS and HRRR at the resort")
DAY = dt.timedelta(1)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def three_way(main_dir):
    """{(issued, site): inches} of the day's last three-model run; a last run without an average gives none."""
    last = {}
    with (main_dir / "live" / "forecasts.csv").open(newline="") as f:
        for r in csv.DictReader(x for x in f if not x.startswith("#")):
            x = sf.start_row(r) if sf.is_start(r) else None
            if x:
                k = (r["issued"], x["site"])
                if k not in last or last[k]["run"] != x["run"]:
                    last[k] = {"run": x["run"]}
                last[k][sf.source_of(r)] = sf.num(r["snow_ml"])
    return {k: v["three-way"] for k, v in last.items() if "three-way" in v}


def charts(runs, site, clock, issued, first, last, posts, cache):
    """({family: inches}, {family: why not}) for the two family means over the row's mornings (header, ecmwf and gefs)."""
    s, e = sf.utah_window(first, clock)[0], sf.utah_window(last, clock)[1]
    if s is None or e is None:
        return {}, {m: NO_HOUR if not clock else "the resort's report hour is off the chart's steps" for m in FAMILY}
    if site not in posts:
        return {}, {m: "no Utah chart saved for this resort" for m in FAMILY}
    lead = (first - issued).days
    issue = sf.utah_issue(first, lead)
    run = sf.rrfs_run_id(sf.utah_run_for(issue))
    if sf.utah_unposted(run, issue, posts[site]):
        return {}, {m: "chart not shown to be up by 10 am that day" for m in FAMILY}
    if (site, run, s, e) not in cache:
        try:
            got = ft.read_run(runs, site, run, [s, e])
        except (ValueError, OSError):
            got = {m: {"why": ""} for m in FAMILY}
        cache[(site, run, s, e)] = got
    got, f, why = cache[(site, run, s, e)], {}, {}
    for m in FAMILY:
        if "why" in got[m]:
            why[m] = "chart not saved, or its line not readable"
        elif got[m]["total"][1] - got[m]["total"][0] > WIDE + EPS:
            why[m] = "hidden under the other line"
        else:
            f[m] = sum(got[m]["total"]) / 2
    return f, why


def guessed_days(runs, clocks, first, last):
    """{(source, site, day): inches} for `clocks` (header, INFERRED HOURS), under the scorer's source names and built by its code; saved nowhere."""
    if not clocks:
        return {}
    out, rrfs, hrrr = {}, sf.load_rrfs(runs), sf.load_hrrr(runs)
    rows = [r for r in sf.build_rrfs_rows(rrfs, [], sorted(clocks), clocks, first, None, last)[0] if r["source"] == "rrfs-utah"]
    rows += sf.resort_rows(rrfs, {}, clocks, clocks, first, None, last)
    rows += [{**r, "source": r["source"].replace("rrfs", "hrrr")} for r in sf.resort_rows(hrrr, {}, clocks, clocks, first, None, last)]
    for r in rows:
        out[(r["source"], r["site"], r["day"].isoformat())] = r["value"]
    return out


def build(main_dir, archive, runs, posts_path):
    """[{site, region, first, last, lead, rep, guess, f: {member: inches}, why: {member: reason}}], one per row of ours. guess: its hours are inferred."""
    scores, points = archive / "scores", sf.fcst_points(main_dir)
    snow = [r for r in read(scores / "scored_snow.csv") if r["counted"] == "True"]
    by_day, logged = {}, {}
    for name in ("scored_hrrr.csv", "scored_rrfs.csv"):
        for r in read(scores / name) if (scores / name).exists() else []:
            if r["counted"] == "True":
                by_day[(r["source"], r["site"], r["day"])] = float(r["forecast"])
    for r in snow:
        if sf.source_of(r) in ("nws", "opensnow-model") and sf.num(r["snow_ml"]) is not None:
            old = sf.nws_old_point(points, r)
            logged[(sf.source_of(r), r["issued"], r["site"], r["snow_from"], r["snow_to"])] = (float(r["snow_ml"]), old)
    average, clocks, rows, cache = three_way(main_dir), sf.report_clocks(main_dir), [], {}
    guess = {s: h for s, h in INFERRED.items() if not clocks.get(s)}
    days = [sf.d(r["snow_to"]) for r in snow if r["site"] in guess]
    if days:
        by_day.update(guessed_days(runs, guess, sf.SLICE_FROM, min(max(days), LAST)))
    posts = {s: sf.load_posts(posts_path, None, s) for s in ft.uf.SITES}
    for r in snow:
        issued, first, last = (sf.d(r[k]) for k in ("issued", "snow_from", "snow_to"))
        if sf.source_of(r) != "system" or issued < sf.SLICE_FROM or last > LAST:
            continue
        site, lead, f, why = r["site"], (first - issued).days, {"ours": float(r["snow_ml"])}, {}
        nbm = sf.num(r["nbm_snow"])
        if nbm is None or r["nbm_old_point"] == "True":
            why["nbm"] = "none saved beside our row" if nbm is None else "read 6 to 8 km from the resort (before Dec 22)"
        else:
            f["nbm"] = nbm
        more, no = charts(runs, site, clocks.get(site) or guess.get(site), issued, first, last, posts, cache)
        f.update(more)
        why.update(no)
        for m in ("nws", "opensnow-model"):
            v, old = logged.get((m, r["issued"], site, r["snow_from"], r["snow_to"]), (None, False))
            if v is not None and not old:
                f[m] = v
        if lead == 1 and first == last:
            for m, source in NEXT.items():
                at = sf.RESORT if site in AT_RESORT and m != "rrfs-utah" else ""
                v = by_day.get((source + at, site, r["snow_from"]))
                if v is not None:
                    f[m] = v
            if (r["issued"], site) in average:
                f["three-way"] = average[(r["issued"], site)]
        rows.append({"site": site, "region": sf.SLICE_REGION.get(site, site), "first": first, "last": last, "lead": lead,
                     "rep": float(r["obs_snow"]), "guess": site in guess, "f": f, "why": why})
    return rows


def pick(rows, members, big):
    """The rows that have every member, one of which says `big` or more for the total."""
    return [r for r in rows if all(m in r["f"] for m in members) and max(r["f"][m] for m in members) >= big - EPS]


def storms(rows):
    """[[rows of one storm]]: report mornings that touch or overlap, in one region."""
    out = []
    for r in sorted(rows, key=lambda r: (r["region"], r["first"], r["last"])):
        if out and out[-1][0]["region"] == r["region"] and r["first"] <= max(x["last"] for x in out[-1]) + DAY:
            out[-1].append(r)
        else:
            out.append([r])
    return out


def figures(rows, members):
    """{member: (miss, lean, closer, farther, level)}, every storm counting once; plus "rep", the mean reported total."""
    groups = storms(rows)

    def per(fn):
        return [st.fmean(fn(r) for r in g) for g in groups]
    miss = {m: per(lambda r: abs(r["f"][m] - r["rep"])) for m in members}
    out = {"rep": st.fmean(per(lambda r: r["rep"]))}
    for m in members:
        gap = [b - a for a, b in zip(miss[m], miss["nbm"])]
        out[m] = (st.fmean(miss[m]), st.fmean(per(lambda r: r["f"][m] - r["rep"])), sum(g > EPS for g in gap),
                  sum(g < -EPS for g in gap), sum(abs(g) <= EPS for g in gap))
    return out


def shown(members, today):
    """Whether a line's misses may print today (header, WHEN IT PRINTS)."""
    return today >= OPEN or (EARLY_FROM is not None and today >= EARLY_FROM and not set(members) & set(HELD))


def block(title, rows, members, today):
    """The lines of one comparison in one lead group: a row of counts, and the figures once they may print."""
    out = []
    for big in BIG:
        xs = pick(rows, members, big)
        n, k = len(xs), len(storms(xs))
        g = sum(r["guess"] for r in xs) if set(members) & set(SUMMED) else 0
        count = f"{n} ({g} by guessed hours)" if g else n
        what = f"{title}, {big:g}\"+ said"
        if not shown(members, today) or n < MIN_ROWS or k < MIN_STORMS:
            out.append(f"| {what} | {count} | {k} | — | — | — | — |")
            continue
        fig = figures(xs, members)
        for m in members:
            miss, lean, a, b, c = fig[m]
            vs = "—" if m == "nbm" else f"{a} closer, {b} farther" + (f", {c} level" if c else "")
            out.append(f"| {what}: **{NAMES[m]}** | {count} | {k} | {miss:.1f}\" | {lean:+.1f}\" | {vs} | {fig['rep']:.1f}\" |")
    return out


HEAD = ["| Which rows, and whose number | Rows | Storms | Typical miss | Lean | Storms against NBM | Fell, on average |", "|---|---|---|---|---|---|---|"]


def page(rows, today):
    if today >= OPEN:
        when = "Every line prints its misses once it has enough rows and storms."
    elif EARLY_FROM is None:
        when = f"**Counts only until {OPEN:%b} {OPEN.day} {OPEN.year}**, so no test that is read on a set date is given away early."
    else:
        when = (f"Misses print from {EARLY_FROM:%b} {EARLY_FROM.day} {EARLY_FROM.year} as a first impression; those of " + "; ".join(NAMES[m] for m in HELD)
                + f" from {OPEN:%b} {OPEN.day} {OPEN.year}, after their own tests are read.")
    out = ["# Our call and the models, on the same mornings (generated)", "",
           "Snow at the resort, against its own report. Each row is one call of ours: a resort, its report mornings and the day it was made; every model is "
           "added up over the same mornings from what it had out that day, which for HRRR, RRFS and the three-model average is often a later run than our call had. A description: no winner is named and no forecast changes because of it. " + when, "",
           "Miss = how far off, on average; lean = too much (+) or too little (-). Every storm counts once. A line needs "
           f"{MIN_ROWS} rows and {MIN_STORMS} storms before its misses print. \"3\"+ said\" = at least one of the line's forecasts had 3\" or more. "
           + ("\"By guessed hours\" = Winter Park, which doesn't say which 24 hours its number covers: the models are added up to 5 am there, our best guess from six past winters. "
              if any(r["guess"] for r in rows) else "") +
           "Utah's charts for Winter Park, Copper and A-Basin are drawn at the nearest pass or tunnel, 6 to 8 km from the resort. "
           "Definitions: `pipeline/side_by_side.py` on main.", ""]
    for name, a, b in sf.SLICE_LEADS:
        xs = [r for r in rows if a <= r["lead"] <= b]
        full = pick(xs, TOGETHER, 0)
        out += [f"## First morning {a} day ahead" if a == b else f"## First morning {a} to {b} days ahead",
                f"Our calls: {len(xs)}, {len(full)} of them with all four numbers.", "", "**Together: the same rows for all four**", "", *HEAD,
                *block("All four", xs, TOGETHER, today), "",
                "**One at a time: each beside us and NBM, on its own rows**", "", *HEAD]
        for m in OTHERS:
            if m not in (*NEXT, "three-way") or a == 1:
                out += block(NAMES[m], xs, ("ours", "nbm", m), today)
        out += [""]
        for m in TOGETHER[1:]:
            why = {}
            for r in xs:
                if m in r["why"]:
                    why[r["why"][m]] = why.get(r["why"][m], 0) + 1
            if why:
                out.append(f"- Rows with no {NAMES[m]} number: " + "; ".join(f"{n} {w}" for w, n in sorted(why.items())) + ".")
        out += [""]
    out += ["## Not here", "- CAIC WRF 2 km and the 15-day chart's models (the AI ones included): each has its own test, with its verdict on Apr 30 2027, first.",
            "- Snowmass on the Utah charts, HRRR and RRFS: the resort doesn't state the hour its 24 h snow number ends, and our guess there is loose, so there is "
            "no window to add those models up over (`pipeline/obs.json`)."]
    return "\n".join(out) + "\n"


def main():
    main_dir, archive, runs, posts = (pathlib.Path(x) for x in (sys.argv[1:] + [""] * 4)[:4])
    if not ((archive / "scores" / "scored_snow.csv").is_file() and (runs / "utah").is_dir() and posts.is_file()):
        sys.exit("the snow scores, the season's Utah readings or the posting log can't be read: page left as it was")
    text = page(build(main_dir, archive, runs, posts), dt.datetime.now(sf.MT).date())
    (archive / "latest" / "side-by-side.md").write_text(text)
    print(text[:400])


if __name__ == "__main__":
    main()
