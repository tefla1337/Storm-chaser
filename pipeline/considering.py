#!/usr/bin/env python3
"""Is he considering this trip? What he said about each longer trip ahead, and when to ask him (pipeline/SCAN.md, "The second opinion").

Usage:
    considering.py                                                 each Tier 1-2 window still ahead that has been a GO or a WATCH, and what he said
    considering.py --due                                           ASK and the card's words, or "Nothing to ask."
    considering.py --log asked|yes|no --days A..B [--who solo|company]   append his answer (or that he was asked) to live/considering.csv, stamped now

Aybars, Dec 28 2026: "if I'm even considering a trip, then this second opinion should be active. And you can just ask me if I'm considering it. Make sure you get my answer on that."
Asked once when a window first is a GO or a WATCH, and once more if he hasn't said, its first ski day is SECOND_ASK days away or less and the first question is GAP days old: never a third time.
No answer counts as yes. Windows are the Tier 1-2 `call` rows of live/decisions.csv; ones whose ski days overlap are one trip, in whatever state, so "Alta, or Jackson" is one question, and a
state's newer call within NEAR days of its older one is that trip, moved. His last answer for days that overlap a trip's is what he says of it, also after its days or our call moved; but a no
has to cover half of its days, or it was about another trip and he is asked.
"""
import argparse
import csv
import datetime as dt
import pathlib
import sys
import zoneinfo

HERE = pathlib.Path(__file__).resolve().parent
COLUMNS, SAID, WHO = "when,ski_from,ski_to,said,who", ("asked", "yes", "no"), ("", "solo", "company")
SECOND_ASK, GAP, NEAR = 4, 2, 2       # days
PLACE = {"Utah": "Alta/Snowbird", "Jackson": "Jackson Hole", "Colorado": "Colorado"}


def table(path):
    return list(csv.DictReader((x for x in path.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")), restval="")) if path.exists() else []


def share(a, b):
    """Whether two (first, last) spans of YYYY-MM-DD days share a day."""
    return a[0] <= b[1] and b[0] <= a[1]


def apart(a, b):
    """Whole days from one day to a later one."""
    return (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days


def covers(a, days):
    """Whether span a holds at least half of the days."""
    return 2 * (apart(max(a[0], days[0]), min(a[1], days[1])) + 1) >= apart(*days) + 1


def windows(main, today):
    """[{days, places, tier}] of the trips still ahead, soonest first: the days of its newest calls, and only one that has been a GO or a WATCH."""
    calls = [r for r in table(main / "live/decisions.csv") if r["kind"] == "call" and r["tier"] in ("1", "2") and r["ski_from"]]
    out = []
    for r in sorted(calls, key=lambda r: (r["issued"], r["time"].zfill(5))):
        days = (r["ski_from"], r["ski_to"] or r["ski_from"])
        same = [w for w in out if any(share(d, days) or p == r["region"] and max(apart(d[1], days[0]), apart(days[1], d[0])) <= NEAR for p, d in w["by"].items())]
        w = {"by": {}, "live": False}
        for s in same:          # a later call can join two
            out.remove(s)
            w = {"by": {**w["by"], **s["by"]}, "live": w["live"] or s["live"]}
        w["by"][r["region"]] = days
        w["tier"] = r["tier"]
        w["live"] |= r["call"] in ("GO", "WATCH")
        out.append(w)
    out = [{"days": (min(a for a, _ in w["by"].values()), max(b for _, b in w["by"].values())), "places": list(w["by"]), "tier": w["tier"]} for w in out if w["live"]]
    return sorted((w for w in out if w["days"][0] > today), key=lambda w: w["days"])


def answer(rows, days):
    """(yes, no or "" when he hasn't said; solo, company or ""; the days he was asked since his last answer)."""
    mine = [r for r in rows if share((r["ski_from"], r["ski_to"]), days)]
    last = max((n for n, r in enumerate(mine) if r["said"] != "asked"), default=None)
    who = next((r["who"] for r in reversed(mine) if r["who"]), "")
    asked = [r["when"][:10] for r in mine[0 if last is None else last + 1:] if r["said"] == "asked"]
    said = "" if last is None else mine[last]["said"]
    return "" if said == "no" and not covers((mine[last]["ski_from"], mine[last]["ski_to"]), days) else said, who, asked


def due(rows, days, today):
    said, _, asked = answer(rows, days)
    return not said and (not asked or len(asked) == 1 and apart(today, days[0]) <= SECOND_ASK and apart(asked[0], today) >= GAP)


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
            L.append(f"ASK (days {w['days'][0]}..{w['days'][1]}): Are you considering {named(w)}? Our call has it as Tier {w['tier']}.\n  "
                     + ("Yes, with company | Yes, solo" if w["tier"] == "1" else "Yes, solo | Yes, with company") + " | Not sure yet | No")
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
        if row["ski_to"] < f"{now:%F}" or apart(f"{now:%F}", first) > 60:
            ap.error("those days are over, or more than 60 days away")
        if not any(share((first, row["ski_to"]), w["days"]) for w in windows(main_dir, f"{now:%F}")):          # a heads-up has no call row; a trip already begun isn't ahead
            if a.log == "asked":
                ap.error(f"no longer trip ahead has those days:\n{text(main_dir, f'{now:%F}')}")
            print("No GO or WATCH ahead has those days: right for a heads-up or a trip begun; else look at the days again.")
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        with path.open("a", encoding="utf-8", newline="") as fh:
            fh.write("" if old.endswith("\n") else "\n" if old else COLUMNS + "\n")
            csv.writer(fh, lineterminator="\n").writerow(row.values())
        print(f"live/considering.csv: {','.join(row.values())}")
        return 0
    print(text(main_dir, f"{now:%F}", asking=a.due))
    return 0


if __name__ == "__main__":
    sys.exit(main())
