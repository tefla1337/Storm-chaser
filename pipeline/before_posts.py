#!/usr/bin/env python3
"""Our numbers before the forecasters' posts are opened, and what the posts then changed (pipeline/SCAN.md, "Before the posts"; Aybars, Dec 30 2026). Why, and how it is read: research/PLAN.md section 103.

  python3 pipeline/before_posts.py lock --writer opus-5.6/morning --why Utah "..." --why Colorado "..." [--number CLN 2027-01-02 2027-01-03 16]
        before any post is opened: writes down each storm number of ours whose report mornings are all still ahead, and one reason a state. Numbers are taken from live/forecasts.csv;
        --number, once for each one that this morning's reports or newer runs move first (or make).
  python3 pipeline/before_posts.py close --writer opus-5.6/morning [--moved CLN 2027-01-02 2027-01-03 "Evan Thayer" setup "..."] [--not-posts JHRV 2027-01-02 2027-01-03 "..."]
        after the day's rows are in live/experts.csv and live/forecasts.csv: finds each number that differs from the locked one and asks whose post did it. Two people: "Joel Gratz+Sam Collentine".
  python3 pipeline/before_posts.py count          how many were locked and moved, by whom, by what they brought. No report is opened
  python3 pipeline/before_posts.py read           the grade, by section 103's rules; refuses before Mar 10 2027
lock and close belong to the morning update (--writer <model>/morning), whichever model does each. They write live/before_posts.csv (its header has the columns) or refuse and write nothing. A lock is never rewritten; close may be run again, and then replaces its own rows.
"""
import argparse
import csv
import datetime as dt
import pathlib
import random
import re
import statistics as st
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import band_score as bs  # noqa: E402
import score_forecasts as sf  # noqa: E402

COLUMNS = "day,time,step,site,snow_from,snow_to,inches,post,brought,why,writer"
BROUGHT = ("amount", "setup", "place", "model", "ground", "other")
NOT_POSTS = "not posts"
CHANGED = ("moved", "new", "days")                                            # the steps of a number that isn't as it was locked
POSTS = ("opensnow", "steenburgh", "linden", "horner")                        # sources in live/experts.csv that are a person's post
NAMED = re.compile(r"\b(?:Evan|Thayer|Alan|Smith|Joel|Gratz|Sam|Collentine|Jim|Steenburgh|Seth|Linden|Chris|Horner|OpenSnow)\b", re.I)
STATE = {"Utah": "Utah", "Jackson": "Wyoming", "Colorado": "Colorado"}
FROM = "2026-12-31"                                                           # the first morning the check asks for it
FIRST_LOOK, READING, STORMS, SAME = dt.date(2027, 3, 10), dt.date(2027, 4, 30), 10, 0.5
WHY = 200
RUN = "morning"


def lines(path):
    return csv.DictReader(x for x in path.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")) if path.exists() else []


def read(main):
    return list(lines(main / "live/before_posts.csv"))


def ahead(main, day):
    """{(site, first, last): inches}: our newest number for each storm with every report morning after `day`. A newer row for the same place takes over any older one it shares a morning with."""
    out, seen = {}, []
    for r in reversed(bs.system_ranged(bs.read_forecasts(main))):
        site, w = r["site"].strip(), sf.snow_window(r)[:2]
        if r["issued"].strip() <= day and not any(s == site and sf.share_morning(w, x) for s, x in seen):
            seen.append((site, w))
            if f"{w[0]}" > day and sf.num(r["snow_ml"]) is not None:
                out[(site, f"{w[0]}", f"{w[1]}")] = float(r["snow_ml"])
    return dict(sorted(out.items()))


def posts(main, day, run):
    """This update's rows in live/experts.csv that are a person's post."""
    return [r for r in lines(main / "live/experts.csv") if r["source"] in POSTS and r["scan"] == run and mt(r["read_utc"]) == day]


def mt(utc):
    try:
        return f'{dt.datetime.strptime(utc, "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc).astimezone(sf.MT):%Y-%m-%d}'
    except ValueError:
        return ""


def run_of(writer):
    return writer.rpartition("/")[2]


def today(rows, day, writer):
    run = run_of(writer)
    return [r for r in rows if r["day"] == day and run_of(r["writer"]) == run]


def key(r):
    return r["site"], r["snow_from"], r["snow_to"]


def shown(k, v=None):
    return f"{k[0]} {k[1]}..{k[2]}" + ("" if v is None else f' {v:g}"')


def lock(main, now, writer, whys, numbers):
    """(rows to write, [what is wrong])."""
    day, run = f"{now.astimezone(sf.MT):%Y-%m-%d}", run_of(writer)
    have, bad = ahead(main, day), []
    if run != RUN:
        return [], [f"--writer {writer}: <model>/{RUN}, the update that opens the posts"]
    if today(read(main), day, writer):
        return [], ["this update has locked its numbers already; a lock is never written twice"]
    if posts(main, day, run):
        return [], ["a post of this morning is already in live/experts.csv: too late to lock. Say so in Data gaps"]
    for site, a, b, v in numbers:
        if site not in sf.SLICE_REGION or not (is_day(a) and is_day(b) and day < a <= b) or sf.num(v) is None:
            bad.append(f"--number {site} {a} {b} {v}: a site code, two report mornings after today, inches")
            continue
        w = (sf.d(a), sf.d(b))
        have = {k: x for k, x in have.items() if not (k[0] == site and sf.share_morning(w, (sf.d(k[1]), sf.d(k[2]))))} | {(site, a, b): float(v)}
    whys, need = dict(whys), {STATE[sf.SLICE_REGION[k[0]]] for k in have}
    bad += [f'--why {s} "...": our own reason, for a state with a number ahead' for s in sorted(need - set(whys))]
    for s, x in whys.items():
        if s not in STATE.values():
            bad.append(f"--why {s}: Utah, Wyoming or Colorado")
        if NAMED.search(x):
            bad.append(f'--why {s}: names {NAMED.search(x)[0]}; give the reason itself, or leave it out if theirs is all there is')
        if not x.strip() or len(x) > WHY or "\n" in x:
            bad.append(f"--why {s}: {len(x)} characters, on one line, 1 to {WHY}")
    base = {"day": day, "time": f"{now:%Y-%m-%dT%H:%MZ}", "writer": writer}
    out = [base | {"step": "lock", "site": k[0], "snow_from": k[1], "snow_to": k[2], "inches": f"{v:g}"} for k, v in sorted(have.items())]
    return ([] if bad else out + [base | {"step": "reason", "site": s, "why": x} for s, x in whys.items()] or [base | {"step": "lock"}]), bad


def is_day(s):
    try:
        return f"{dt.date.fromisoformat(s)}" == s
    except ValueError:
        return False


def changes(main, day, mine):
    """({window now: (step, inches before or None, inches now, [the locked windows it took over])} that differ from the lock, how many held). A number for other report mornings than the locked one it
    shares some with is `days`: a post may well have moved the timing, but the two can't be graded on the same snow. `new` shares a morning with none."""
    was, moved, held = {key(r): float(r["inches"]) for r in mine if r["step"] == "lock" and r["site"]}, {}, 0
    for k, v in ahead(main, day).items():
        old = was.get(k)
        if old == v:
            held += 1
        else:
            over = [w for w in was if old is None and w[0] == k[0] and sf.share_morning((sf.d(k[1]), sf.d(k[2])), (sf.d(w[1]), sf.d(w[2])))]
            moved[k] = ("days" if over else "new" if old is None else "moved", old, v, over)
    return moved, held


def close(main, now, writer, moves, others):
    day, run = f"{now.astimezone(sf.MT):%Y-%m-%d}", run_of(writer)
    mine, bad, out = today(read(main), day, writer), [], []
    if not any(r["step"] == "lock" for r in mine):
        return [], ["no lock by this update today: nothing to set the posts against. Say so in Data gaps"]
    said = {(m[0], m[1], m[2]): (m[3], m[4], m[5]) for m in moves} | {(m[0], m[1], m[2]): ("", NOT_POSTS, m[3]) for m in others}
    seen = posts(main, day, run)
    moved, held = changes(main, day, mine)
    base = {"day": day, "time": f"{now:%Y-%m-%dT%H:%MZ}", "writer": writer}
    was = {key(r): float(r["inches"]) for r in mine if r["step"] == "lock" and r["site"]}
    for k, (step, old, new, over) in moved.items():
        if k not in said:
            before = "locked as " + " and ".join(shown(w, was[w]) for w in over) + ", now" if over else "new," if old is None else f"{old:g} to"
            bad.append(f'{shown(k)}: {before} {new:g}" since the lock. Whose post? --moved {k[0]} {k[1]} {k[2]} "Name" {"|".join(BROUGHT)} "why"; or --not-posts {k[0]} {k[1]} {k[2]} "why"')
            continue
        who, what, why = said.pop(k)
        if what != NOT_POSTS and (what not in BROUGHT or not who):
            bad.append(f"{shown(k)}: {what!r} is none of {', '.join(BROUGHT)}, or no name")
        bad += [f"{shown(k)}: no post of {x!r} read by this update in live/experts.csv (its `author`)" for x in who.split("+") if what != NOT_POSTS and x not in {r["author"] for r in seen}]
        if not why.strip() or len(why) > WHY or "\n" in why:
            bad.append(f"{shown(k)}: why, on one line, 1 to {WHY} characters")
        out.append(base | {"step": step, "site": k[0], "snow_from": k[1], "snow_to": k[2], "inches": f"{new:g}", "post": who, "brought": what, "why": why})
    bad += [f"{shown(k)}: that number is as it was locked, or not in live/forecasts.csv" for k in said]
    at = min(r["time"] for r in mine if r["step"] == "lock")
    late = "" if all(r["read_utc"] >= at for r in seen) else "late: a post was read before the lock"
    return ([] if bad else out + [base | {"step": "closed", "inches": f"{held}", "why": late}]), bad


def write(main, rows):
    """Added at the end. A second close takes the place of this update's first; a lock is never touched."""
    p = main / "live/before_posts.csv"
    text = p.read_text(encoding="utf-8").splitlines(keepends=True)
    if rows[-1]["step"] == "closed":
        def old(line):
            r = dict(zip(COLUMNS.split(","), next(csv.reader([line]), [])))
            return r.get("step") in (*CHANGED, "closed") and r["day"] == rows[-1]["day"] and run_of(r["writer"]) == run_of(rows[-1]["writer"])
        text = [x for x in text if x.startswith("#") or not old(x)]
    with p.open("w", encoding="utf-8", newline="") as fh:
        fh.writelines(text)
        csv.DictWriter(fh, COLUMNS.split(","), restval="", lineterminator="\n").writerows(rows)


def problems(main, day, run=RUN):
    """What brief_check.py names in the update that opens the posts."""
    main = pathlib.Path(main)
    if day < FROM or not posts(main, day, run):
        return []
    mine = today(read(main), day, f"/{run}")
    if not any(r["step"] == "lock" for r in mine):
        return ['this update opened the posts with no lock (before_posts.py): it can\'t be made up now; write "numbers not locked before the posts" in Data gaps']
    if not any(r["step"] == "closed" for r in mine):
        return ["the numbers were locked before the posts and never closed: python3 pipeline/before_posts.py close"]
    done = {key(r): float(r["inches"]) for r in mine if r["step"] in CHANGED}
    moved = {k: v[2] for k, v in changes(main, day, mine)[0].items()}
    return [f"{shown(k)}: moved after before_posts.py close was run: run close again, with every --moved"
            for k in sorted(set(done) | set(moved)) if done.get(k) != moved.get(k)]


def moves(rows):
    """[{day, site, region, first, last, before, after, post, brought}]: what the posts moved, on mornings whose lock came first."""
    out = []
    for r in rows:
        if r["step"] != "moved" or r["brought"] == NOT_POSTS:
            continue
        mine = today(rows, r["day"], r["writer"])
        if any(x["step"] == "closed" and x["why"].startswith("late") for x in mine):
            continue
        before = next(float(x["inches"]) for x in mine if x["step"] == "lock" and key(x) == key(r))
        out.append({"day": r["day"], "site": r["site"], "region": sf.SLICE_REGION[r["site"]], "first": sf.d(r["snow_from"]), "last": sf.d(r["snow_to"]),
                    "before": before, "after": float(r["inches"]), "post": r["post"], "brought": r["brought"]})
    return out


def storms(rows):
    """[[moves of one storm]]: report mornings that touch or overlap, in one region."""
    out = []
    for r in sorted(rows, key=lambda r: (r["region"], r["first"], r["last"])):
        if out and out[-1][0]["region"] == r["region"] and r["first"] <= max(x["last"] for x in out[-1]) + dt.timedelta(1):
            out[-1].append(r)
        else:
            out.append([r])
    return out


def count(rows):
    got, locked = moves(rows), [r for r in rows if r["step"] == "lock" and r["site"]]
    late = sum(r["step"] == "closed" and r["why"].startswith("late") for r in rows)
    who = Counter(x for r in got for x in r["post"].split("+"))
    size = [abs(r["after"] - r["before"]) for r in got]
    out = [f"Mornings locked: {len({r['day'] for r in rows if r['step'] == 'lock'})}, left out because a post was read first: {late}",
           f"Numbers locked: {len(locked)}. Moved by posts: {len(got)}, in {len(storms(got))} storms" + (f', {st.fmean(size):.1f}" at a time' if size else "")]
    days = sum(r["step"] == "days" and r["brought"] != NOT_POSTS for r in rows)
    out += [f"Moved to other mornings by posts, not graded: {days}"] if days else []
    out += [f"  {title}: " + ", ".join(f"{k} {n}" for k, n in c.most_common()) for title, c in (("whose posts", who), ("what they brought", Counter(r["brought"] for r in got))) if c]
    return out


def grade(got, reported, resorts):
    """[(inches closer after the posts, one a storm)], how many moves had no whole report."""
    out, no = [], 0
    for r in got:
        fell = sf.snow_obs(resorts.get(r["site"]), reported, r["first"], r["last"])[0]
        if fell is None:
            no += 1
        else:
            out.append(r | {"closer": abs(r["before"] - fell) - abs(r["after"] - fell)})
    return [(st.fmean(r["closer"] for r in g), g) for g in storms(out)], no


def verdict(votes):
    """(mean, low, high, [what is said]) by section 103's table."""
    rnd = random.Random(103)
    means = sorted(st.fmean(rnd.choices(votes, k=len(votes))) for _ in range(10000))
    lo, hi, said = means[249], means[9749], []
    if len(votes) >= STORMS:
        said = ["The posts help"] * (lo > 0) + ["The posts hurt"] * (hi < 0) + ["No difference that matters"] * (-SAME < lo and hi < SAME)
    return st.fmean(votes), lo, hi, said or ["Can't tell"]


def graded(main, day):
    if day < FIRST_LOOK:
        return [f"REFUSED: not before {FIRST_LOOK} (research/PLAN.md section 103); `count` opens no report"]
    rows = read(main)
    votes, no = grade([r for r in moves(rows) if r["last"] <= READING], sf.load_reported(main), sf.load_resorts(main)[0])
    out = count(rows) + [f"Storms with a moved number and every report in: {len(votes)}; moves left out for a missing report: {no}"]
    if day < READING and len(votes) < STORMS:
        return out + [f"No figure: under {STORMS} storms before {READING}"]
    if not votes:
        return out + ["Can't tell: nothing to grade"]
    mean, lo, hi, said = verdict([v for v, _ in votes])
    out.append(f'After the posts our miss was {abs(mean):.2f}" a storm {"smaller" if mean >= 0 else "larger"} (95% range {lo:+.2f} to {hi:+.2f}, above 0 is closer)')
    out.append("; ".join(said) if day >= READING else "A first impression: nothing changes because of it")
    for what in BROUGHT:
        part = [st.fmean(x) for _, g in votes for x in [[r["closer"] for r in g if r["brought"] == what]] if x]
        out += [f'  {what}: {len(part)} storms, {st.fmean(part):+.2f}"'] if part else []
    return out


def main(argv=None, now=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--main", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent.parent)
    sub = ap.add_subparsers(dest="do", required=True)
    a, b = sub.add_parser("lock"), sub.add_parser("close")
    for p in (a, b):
        p.add_argument("--writer", required=True)
    a.add_argument("--why", nargs=2, action="append", default=[], metavar=("STATE", "WHY"))
    a.add_argument("--number", nargs=4, action="append", default=[], metavar=("SITE", "FROM", "TO", "INCHES"))
    b.add_argument("--moved", nargs=6, action="append", default=[], metavar=("SITE", "FROM", "TO", "WHO", "BROUGHT", "WHY"))
    b.add_argument("--not-posts", nargs=4, action="append", default=[], metavar=("SITE", "FROM", "TO", "WHY"))
    sub.add_parser("count")
    sub.add_parser("read")
    x, now = ap.parse_args(argv), now or dt.datetime.now(dt.timezone.utc)
    if x.do in ("count", "read"):
        print("\n".join(count(read(x.main)) if x.do == "count" else graded(x.main, now.astimezone(sf.MT).date())))
        return 0
    rows, bad = lock(x.main, now, x.writer, x.why, x.number) if x.do == "lock" else close(x.main, now, x.writer, x.moved, x.not_posts)
    if bad:
        print("\n".join(["NOTHING WRITTEN:"] + bad))
        return 1
    write(x.main, rows)
    for r in rows:
        print(" ".join(filter(None, (r["step"], r.get("site"), r.get("snow_from"), r.get("snow_to"), r.get("inches") and r["inches"] + ('"' if r["step"] != "closed" else " held"), r.get("post"), r.get("brought"), r.get("why")))))
    print("Now open the posts." if x.do == "lock" else "Closed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
