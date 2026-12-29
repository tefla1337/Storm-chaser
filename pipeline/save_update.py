#!/usr/bin/env python3
"""Keeps each written update of the forecast, so the app can show what changed and open an earlier one.

Run last before the commit by every run that writes words, snow numbers or calls (pipeline/SCAN.md), from the repo root:
  python3 pipeline/save_update.py                       (a short update, SCAN-SHORT.md: --short, with its sentence on stdin)
Writes live/updates/<YYYY-MM-DD>-<HHMM>.json (Mountain time) and prints its name; commit it with the rest. Everything in it comes from the files
that run just wrote and from the live page; nothing is typed:
  at         when it was saved (UTC)
  written    the day of the words (an early check is a new update with the evening's words)
  overview   the sections of live/overview.md the app shows today
  states     the sections of live/states.md, by state
  brief      its day, link, opening and "On the radar" rows (not the long text, which stays in live/briefs/)
  issued, calls, timing, decisions   our numbers (most likely, range, likely band, odds) per resort and window, with
             the days and nights each falls in ("split", day_split.py), and our calls: as app_data.py reads them
  models     {resort: [{d, nbm, ecmwf, gefs}]}, inches per report morning (one: one line was read for both ensembles that day), and runs: which model runs. Read from the live page, so they are the numbers a
             reader saw then. {} if the page can't be read or is over 3 h old: the app's "newer runs" line then waits for the next update.
  short, quiet   only on a short update's: its clock (MT), and whether it left the words, numbers, timing and calls of the update before as they were
--short first writes the sentence under "## Latest look (YYYY-MM-DD, 4:41 pm)" in live/overview.md, in place of an older one, and touches no other heading.
Append only: a saved update is never changed. Run again before the commit, it replaces this run's own uncommitted file.

The app (app_data.py) uses the rest of this module every hour:
  changes()  our calls and numbers now against the update before the newest one
  moved()    storms where the newest model runs have moved a lot since the newest update was written

How big a move counts (fixed Dec 23 2026, before looking at how often it fires). For each resort and window we gave a number, add up the report mornings still
ahead, for each of NBM, the European and the American ensemble that has all of them both then and now; at least two are needed. Where one line was read for
both ensembles on any of those mornings, it counts once. Average them then, and now.
It counts when the average moved by 5" or more, or by 2" or more and at least a third of the old average (the page's own "sharply" for our number).
"""
import argparse
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys
import urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import day_split  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
MT, UTC = ZoneInfo("America/Denver"), dt.timezone.utc
PAGE = "https://tefla1337.github.io/Storm-chaser/data/app.json"
MODELS = ("nbm", "ecmwf", "gefs")
NAME = re.compile(r"\d{4}-\d\d-\d\d-\d{4}\.json")
PAGE_HOURS = 3
PARTS = {"at", "written", "overview", "states", "brief", "issued", "calls", "timing", "decisions", "models"}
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
    was = load(main, day_split.KEPT)
    # the early check adds only a dated sentence under Overall (SCAN-EARLY.md): a new update rewrites the headline, what changed and the rest
    plain = lambda o: {k: v for k, v in o.items() if not k.startswith(("ai", "plume")) and k not in ("overall", "story", "mid", "pm", "look")}  # noqa: E731
    day_split.add(calls, page["sites"] if fresh else {}, today, now, was, keep=bool(was) and plain(was[0]["overview"]) == plain(words))
    return {"at": ad.iso(now), "written": ad.written_day(main, today), "overview": words, "brief": {k: b[k] for k in ("day", "issued", "url", "lead", "pmLead", "rows")} | ({} if b["rows"] else {"radar": b["radar"]}), "states": states,
            "issued": issued, "calls": calls, "timing": timing, "decisions": ad.decisions(main, today),
            "models": {c: [{k: m[k] for k in ("d", *MODELS, "one") if m.get(k) is not None} for m in s["mornings"]]
                       for c, s in page["sites"].items()} if fresh else {},
            "runs": {k: page["runs"].get(k) for k in ("nbm", "utah")} if fresh else {}}


def live_page():
    with urllib.request.urlopen(PAGE, timeout=30) as r:
        return json.load(r)


def looked(main, now, said):
    """Puts a short update's sentence in live/overview.md."""
    import app_data as ad
    import score_forecasts as sf
    p, t = main / "live" / "overview.md", now.astimezone(MT)
    text = re.sub(ad.LOOK, "", p.read_text(encoding="utf-8"), flags=re.M).rstrip("\n")
    p.write_text(f"{text}\n\n## Latest look ({t:%Y-%m-%d}, {sf.clock(t)})\n{' '.join(said.split())}\n", encoding="utf-8")


def still(old, new, mended=False):
    """Do two saved updates hold the same words, numbers, timing and calls? mended: words put right between them pass as the same (for the app; brief_check.py wants every word looked at)."""
    moved = changes(old, new["calls"], new["decisions"], dt.date.fromisoformat(new["written"]))
    return old["written"] == new["written"] and old["timing"] == new["timing"] and not any(moved.values()) and (
        same_words(old, new["overview"], new["states"], new["brief"]) or mended and same_but_mended(old, new["overview"], new["brief"]))


def save(main, now, page, short=False):
    folder = main / "live" / "updates"
    folder.mkdir(parents=True, exist_ok=True)
    new = subprocess.run(["git", "-C", str(main), "ls-files", "--others", "--", "live/updates"], capture_output=True, text=True).stdout.split()
    for p in new:                                   # this run's own earlier try
        if NAME.fullmatch(pathlib.PurePosixPath(p).name):
            (main / p).unlink()
    out = folder / f"{now.astimezone(MT):%Y-%m-%d-%H%M}.json"
    if out.exists():
        raise SystemExit(f"STOP: {out.name} is already saved. Nothing written.")
    new, last = snapshot(main, now, page), load(main, 1) if short else []
    if short:
        new |= {"short": f"{now.astimezone(MT):%H:%M}", "quiet": bool(last) and still(last[0], json.loads(json.dumps(new)))}
    out.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


# ------------------------------------------------------------------ reading
def load(main, n, bad=None, quiet=True):
    """The newest n updates, newest first. A file that can't be read is left out and its name put in `bad`. quiet=False: without the short ones that moved nothing."""
    names, out = sorted((p for p in (main / "live" / "updates").glob("*.json") if NAME.fullmatch(p.name)), reverse=True), []
    for p in names:
        if len(out) == n:
            break
        try:
            u = json.loads(p.read_text(encoding="utf-8"))
            if not u.keys() >= PARTS:
                raise ValueError
            if quiet or not u.get("quiet"):
                out.append(u)
        except (ValueError, AttributeError):
            if bad is not None:
                bad.append(p.name)
    return out


def slot(update):
    """Which of its day's updates a saved one is ("am", "mid", "pm": score_forecasts.SLOTS), by the headings of its words; a short one's is its own
    (score_forecasts.short_slot). An early check's file has the evening's."""
    if update.get("short"):
        import score_forecasts as sf
        return sf.short_slot(dt.time.fromisoformat(update["short"]), update["at"][:10])
    said = {k for x in (update["overview"], *update["states"].values()) if isinstance(x, dict) for k in ("mid", "pm") if x.get(k)}
    return max(said, default="am")


def same_words(update, words, states, b):
    """Is `update` what the page shows now? Not when a run wrote new words and didn't save them. The European comparison and the 15-day read drop out by age, and "look" by the next update, so they don't count."""
    plain = lambda o: {k: v for k, v in o.items() if not k.startswith(("ai", "plume")) and k != "look"}
    told = lambda x: {k: x.get(k) for k in ("day", "pmLead", "rows")}
    return json.loads(json.dumps([plain(words), states, told(b)])) == [plain(update["overview"]), update["states"], told(update["brief"])]


def same_but_mended(update, words, b):
    """Are the page's words `update` with something in them put right since it was saved? A mended update keeps its What changed; the next update writes its own. Without this, the
    words were taken for a new update, compared with their own first version, and the page said nothing had changed (Dec 28 2026)."""
    said = words.get("changed")
    return bool(said) and said == update["overview"].get("changed") and b.get("day") == update["brief"].get("day") and all(
        words.get(k) == update["overview"].get(k) for k in ("mid", "pm"))


def runs_of_days(was, now, today):
    """Calls told apart day by day, so a call that split or changed on one of its days is one line: [(was, now)], each None or a call for those days.
    A best day counts as changed only where both name one: a row for one day inside a window blanks it on the rest. A call that only moved its days is one line too."""
    held = []
    for calls in (was, now):
        held.append(by := {})
        for c in calls:
            d, last = max(dt.date.fromisoformat(c["from"]), today), dt.date.fromisoformat(c["to"])
            while d <= last:
                by[d] = {k: c.get(k) for k in ("call", "site", "best", "conf")}
                d += dt.timedelta(1)
    out = []
    for d in sorted({*held[0], *held[1]}):
        a, b = held[0].get(d), held[1].get(d)
        if a and b and not (a["best"] and b["best"] and a["best"] != b["best"]):
            a, b = ({**x, "best": ""} for x in (a, b))
        if a == b:
            continue
        if out and out[-1][:2] == [a, b] and out[-1][3] == d - dt.timedelta(1):
            out[-1][3] = d
        else:
            out.append([a, b, d, d])
    days = lambda x, first, last: x and {**x, "from": first.isoformat(), "to": last.isoformat()}
    out = [[days(a, first, last), days(b, first, last)] for a, b, first, last in out]
    for new in [x for x in out if not x[0]]:
        gone = next((x for x in out if not x[1] and x[0] and all(x[0][k] == new[1][k] for k in ("call", "site"))), None)
        if gone:
            new[0] = gone[0]
            out.remove(gone)
    return [tuple(x) for x in out]


def changes(old, calls, decided, today):
    """What is different now from the update `old`, for days not over yet: {"calls": [...], "numbers": [...]}.
    calls: {region, now, was}, each a call with the days it is about, or None (new, or no longer standing).
    numbers: {site, now, was}, each a list of the CARD parts of app_data.our_calls(). Windows that overlap are one storm, so a window that moved its ends,
    split or merged is one line; an empty list is a first number, or one no longer given. A storm under way is compared on what is left of it, marked "rest"."""
    out, day = {"calls": [], "numbers": []}, today.isoformat()
    bare = lambda v: [{x: k[x] for x in CARD} for k in v]  # noqa: E731
    for region in sorted({*old["decisions"], *decided}):
        out["calls"] += [{"region": region, "now": b, "was": a} for a, b in runs_of_days(old["decisions"].get(region, []), decided.get(region, []), today)]
    for site in sorted({*old["calls"], *calls}):
        cards = sorted(((k["first"], i, {x: list(k[x]) if x == "band" and k[x] else k[x] for x in CARD} | ({"rest": True} if k is not c else {}))
                        for i, v in enumerate((old["calls"], calls)) for c in v.get(site, []) for k in [c.get("rest") or c] if k["last"] >= day), key=lambda x: x[:2])
        storms, end = [], ""
        for first, i, k in cards:
            if first > end:
                storms.append(([], []))
            storms[-1][i].append(k)
            end = max(end, k["last"])
        out["numbers"] += [{"site": site, "now": b, "was": a} for a, b in storms if bare(a) != bare(b) and any(k["last"] > day for k in a + b)]
    total = lambda v: sum(k["ml"] for k in v)
    out["numbers"].sort(key=lambda x: ((x["now"] or x["was"])[0]["first"], -abs(total(x["now"]) - total(x["was"]))))
    return out


def moved(update, sites, today):
    """[{site, first, last, was, now}] for storms the models have moved a lot on since `update` (rule: top of this file)."""
    out = []
    for c, cards in update["calls"].items():
        then, new = ({m["d"]: m for m in x} for x in (update["models"].get(c, []), sites[c]["mornings"]))
        for k in cards:
            a, b = max(k["first"], (today + dt.timedelta(1)).isoformat()), (k.get("rest") or k)["last"]
            days = [(dt.date.fromisoformat(a) + dt.timedelta(i)).isoformat() for i in range((dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days + 1)]
            both = [x.get(d) or {} for d in days for x in (then, new)]
            sums = [[sum(x[d][m] for d in days) for x in (then, new)] for m in MODELS
                    if days and all(x.get(m) is not None for x in both) and not (m == "ecmwf" and any(x.get("one") for x in both))]
            if len(sums) < 2:
                continue
            was, now = (sum(s[i] for s in sums) / len(sums) for i in (0, 1))
            by = round(abs(now - was), 6)
            if by >= 5 or (by >= 2 and by >= round(was / 3, 6)):
                out.append({"site": c, "first": a, "last": b, "was": round(was, 1), "now": round(now, 1)})
    return sorted(out, key=lambda x: (x["first"], -abs(x["now"] - x["was"])))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--short", action="store_true")
    a, now = ap.parse_args(argv), dt.datetime.now(UTC)
    if a.short:
        said = sys.stdin.read().strip()
        if not said:
            raise SystemExit("STOP: --short needs its sentence on stdin. Nothing written.")
        looked(ROOT, now, said)
    try:
        page = live_page()
    except (OSError, ValueError) as e:
        page = None
        print(f"The live page couldn't be read ({type(e).__name__}); saved without the model numbers.")
    out = save(ROOT, now, page, a.short)
    got = json.loads(out.read_text(encoding="utf-8"))
    print(f"{out.relative_to(ROOT).as_posix()}: {len(got['overview'])} parts of the overview, {sum(map(len, got['calls'].values()))} snow numbers, "
          f"{sum(map(len, got['decisions'].values()))} calls, model numbers for {len(got['models'])} resorts. Commit it with the rest."
          + (" Nothing moved." if got.get("quiet") else ""))
    print("\n".join(day_split.lines(got["calls"])))


if __name__ == "__main__":
    main()
