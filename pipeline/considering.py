#!/usr/bin/env python3
"""Is he considering this trip? What he said about each longer trip ahead, and when to ask him (pipeline/SCAN.md, "The second opinion").

Usage:
    considering.py                                                 each Tier 1-2 window still ahead that has been a GO or a WATCH, and what he said
    considering.py --due                                           ASK and the card's words, or "Nothing to ask."
    considering.py --log asked|yes|no --days A..B [--who solo|company]   append his answer (or that he was asked) to live/considering.csv, stamped now

Aybars, Dec 28 2026: "if I'm even considering a trip, then this second opinion should be active. And you can just ask me if I'm considering it. Make sure you get my answer on that."
Asked once when a window first is a GO or a WATCH, and once more if he hasn't said and its first ski day is SECOND_ASK days away or less: never on the same day, never a third time. No answer
counts as yes. Windows are the Tier 1-2 `call` rows of live/decisions.csv; ones whose ski days overlap are one trip, in whatever state, so "Alta, or Jackson" is one question. His last yes or no
for days that overlap a trip's is what he says of it, also after its days or our call moved.
"""
import argparse
import csv
import datetime as dt
import pathlib
import sys
import zoneinfo

HERE = pathlib.Path(__file__).resolve().parent
COLUMNS, SAID, WHO, SECOND_ASK = "when,ski_from,ski_to,said,who", ("asked", "yes", "no"), ("", "solo", "company"), 4
PLACE = {"Utah": "Alta/Snowbird", "Jackson": "Jackson Hole", "Colorado": "Colorado"}


def table(path):
    return list(csv.DictReader((x for x in path.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")), restval="")) if path.exists() else []


def share(a, b):
    """Whether two (first, last) spans of YYYY-MM-DD days share a day."""
    return a[0] <= b[1] and b[0] <= a[1]


def windows(main, today):
    """[{days, places, live}] of the trips still ahead, soonest first: the days of its newest calls, and only one that has been a GO or a WATCH."""
    calls = [r for r in table(main / "live/decisions.csv") if r["kind"] == "call" and r["tier"] in ("1", "2") and r["ski_from"]]
    out = []
    for r in sorted(calls, key=lambda r: (r["issued"], r["time"].zfill(5))):
        days = (r["ski_from"], r["ski_to"] or r["ski_from"])
        same = [w for w in out if any(share(d, days) for d in w["by"].values())]
        w = {"by": {}, "live": False}
        for s in same:          # a later call can join two
            out.remove(s)
            w = {"by": {**w["by"], **s["by"]}, "live": w["live"] or s["live"]}
        w["by"][r["region"]] = days
        w["live"] |= r["call"] in ("GO", "WATCH")
        out.append(w)
    out = [{"days": (min(a for a, _ in w["by"].values()), max(b for _, b in w["by"].values())), "places": list(w["by"])} for w in out if w["live"]]
    return sorted((w for w in out if w["days"][0] > today), key=lambda w: w["days"])


def answer(rows, days):
    """(yes, no or "" when he hasn't said; solo, company or ""; the days he was asked since his last answer)."""
    mine = [r for r in rows if share((r["ski_from"], r["ski_to"]), days)]
    last = max((n for n, r in enumerate(mine) if r["said"] != "asked"), default=None)
    who = next((r["who"] for r in reversed(mine) if r["who"]), "")
    return "" if last is None else mine[last]["said"], who, [r["when"][:10] for r in mine if r["said"] == "asked"]


def due(rows, days, today):
    said, _, asked = answer(rows, days)
    near = (dt.date.fromisoformat(days[0]) - dt.date.fromisoformat(today)).days <= SECOND_ASK
    return not said and (not asked or len(asked) == 1 and near and asked[0] < today)


def named(w):
    a, b = (dt.date.fromisoformat(x) for x in w["days"])
    return f"{' or '.join(PLACE[p] for p in w['places'])}, {a:%a %b} {a.day} to {b:%a %b} {b.day}"


def text(main, today, asking=False):
    rows, L = table(main / "live/considering.csv"), []
    for w in windows(main, today):
        said, who, asked = answer(rows, w["days"])
        if not asking:
            L.append(f"{named(w)}: " + ({"yes": "he is considering it", "no": "he said no: no second opinion, until he says otherwise", "": "he hasn't said, asked "
                     + (" and ".join(asked) or "never") + ": take it as yes"}[said]) + {"solo": "; solo, so Tier 2", "company": "; with company, so Tier 1", "": "; solo or with company not said"}[who])
        elif due(rows, w["days"], today):
            L.append(f"ASK (days {w['days'][0]}..{w['days'][1]}): Are you considering {named(w)}?\n  Yes, solo | Yes, with company | Not sure yet | No")
    return "\n".join(L) or ("Nothing to ask." if asking else "No longer trip is ahead.")


def problems(rows):
    """[(which row, what is wrong)] in live/considering.csv, for preflight.py."""
    out, before = [], ""
    for n, r in enumerate(rows):
        try:
            dt.datetime.strptime(r["when"], "%Y-%m-%d %H:%M")
            if not dt.date.fromisoformat(r["ski_from"]) <= dt.date.fromisoformat(r["ski_to"]):
                out.append((n, "ski_from is after ski_to"))
        except ValueError:
            out.append((n, "when is not YYYY-MM-DD HH:MM, or a ski day not YYYY-MM-DD"))
        if r["said"] not in SAID or r["who"] not in WHO:
            out.append((n, f"said is one of {', '.join(SAID)}; who solo, company or empty"))
        if r["when"] < before:
            out.append((n, "earlier than the row above it"))
        before = r["when"]
    return out


def main(argv=None, now=None, main_dir=HERE.parent):
    now = now or dt.datetime.now(zoneinfo.ZoneInfo("America/Denver"))
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--due", action="store_true")
    ap.add_argument("--log", choices=SAID)
    ap.add_argument("--days", metavar="YYYY-MM-DD..YYYY-MM-DD")
    ap.add_argument("--who", choices=WHO[1:], default="")
    a = ap.parse_args(argv)
    if a.log:
        first, _, last = (a.days or "").partition("..")
        row = dict(zip(COLUMNS.split(","), (f"{now:%Y-%m-%d %H:%M}", first, last or first, a.log, a.who)))
        if wrong := problems([row]):
            ap.error(wrong[0][1] + "; give --days 2027-02-05..2027-02-07")
        path = main_dir / "live/considering.csv"
        if not any(share((first, last or first), w["days"]) for w in windows(main_dir, f"{now:%F}")):
            ap.error(f"no longer trip ahead has those days:\n{text(main_dir, f'{now:%F}')}")
        with path.open("a", encoding="utf-8", newline="") as fh:
            csv.writer(fh, lineterminator="\n").writerow(row.values())
        print(f"live/considering.csv: {','.join(row.values())}")
        return 0
    print(text(main_dir, f"{now:%F}", asking=a.due))
    return 0


if __name__ == "__main__":
    sys.exit(main())
