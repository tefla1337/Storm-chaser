#!/usr/bin/env python3
"""Our snow numbers, sorted into storms, and the few words the update writes for each (the "## Storms" section of live/overview.md, v2/UPDATES.md).

  python3 pipeline/storms.py            prints that section's "###" lines for today's numbers; the writer adds a name after the last dot and the words under it
Used by app_data.py (`storms` in app.json, and in every earlier update it offers).

- One storm: our biggest number and every other whose report mornings share one with it; then the biggest left over, and so on. A number that shares mornings
  with two goes to the one it shares more with, the earlier on a tie. So a chain of overlapping windows can't become one long storm.
- A storm's dates are its biggest number's (`first`, `last`), which no other storm's share; `from`, `to` hold all of its mornings.
- Worth words: a most likely of WORTH or more at some mountain. A smaller one is still a storm, with no words asked for.
- Words are matched by dates, so a window that moved a day keeps them. A block that matches no storm is named, never dropped in silence.
"""
import argparse
import datetime as dt
import pathlib
import re
import sys

WORTH = 3.0
LABELS = {"how sure": "sure", "what would change it": "change"}
HEAD = re.compile(r"(\d{1,2})/(\d{1,2})(?:\s*[–-]\s*(\d{1,2})/(\d{1,2}))?\s*·\s*(.*)")


def share(a, b, c, d):
    """How many mornings a..b and c..d (ISO dates) have in common."""
    day = dt.date.fromisoformat
    return max(0, (min(day(b), day(d)) - max(day(a), day(c))).days + 1)


def group(calls):
    """[{first, last, from, to, sites, most}] by date. calls: {site: [{first, last, ml}]}, as app_data.our_calls gives them."""
    mine = sorted(((k["ml"] or 0, k["first"], k["last"], site) for site, v in calls.items() for k in v), key=lambda x: (-x[0], x[1], x[3]))
    out = []
    for ml, first, last, site in mine:
        if not any(share(first, last, s["first"], s["last"]) for s in out):
            out.append({"first": first, "last": last, "from": first, "to": last, "sites": [], "most": ml})
    for ml, first, last, site in mine:
        s = max(out, key=lambda s: (share(first, last, s["first"], s["last"]), -dt.date.fromisoformat(s["first"]).toordinal()))
        s["from"], s["to"] = min(s["from"], first), max(s["to"], last)
        s["sites"] += [site] * (site not in s["sites"])
    return sorted(out, key=lambda s: s["first"])


def written(text, day):
    """[{first, last, name, say, sure, change}] from the section's words. day: the date they were written, for the year."""
    out = []
    for block in re.split(r"^###[ \t]*", text or "", flags=re.M)[1:]:
        head, _, body = block.partition("\n")
        m = HEAD.fullmatch(head.strip())
        try:
            a = near(int(m[1]), int(m[2]), day)
            b = near(int(m[3]), int(m[4]), day) if m[3] else a
        except (TypeError, ValueError):
            out.append({"bad": head.strip()})
            continue
        parts = re.split(r"\*\*(how sure|what would change it)[^*\w]*\*\*[:.]?\s*", body, flags=re.I)
        got = {"say": parts[0].strip()} | {LABELS[k.lower()]: said.strip() for k, said in zip(parts[1::2], parts[2::2])}
        out.append({"first": a.isoformat(), "last": b.isoformat(), "name": m[5].rpartition("·")[2].strip(), **{k: v for k, v in got.items() if v}})
    return out


def near(month, day, today):
    """That month and day in the year closest to today; 2/29 only in the years that have it."""
    got = []
    for n in range(-1, 2):
        try:
            got.append(dt.date(today.year + n, month, day))
        except ValueError:
            continue
    return min(got, key=lambda d: abs(d - today))      # none: ValueError, as for any day that isn't one


def build(calls, text, day):
    """(the storms with their words, what couldn't be placed). A storm without words has only its dates."""
    out, words, odd = group(calls), written(text, day), []
    for w in words:
        best = max(out, key=lambda s: share(w["first"], w["last"], s["first"], s["last"]), default=None) if "bad" not in w else None
        if best and share(w["first"], w["last"], best["first"], best["last"]) and "name" not in best:
            best |= {k: v for k, v in w.items() if k not in ("first", "last") and v} | {"name": w["name"]}
        elif "bad" in w or w["last"] >= day.isoformat():     # words left over from a storm that is through are only old
            odd.append(f"Storms, {w.get('bad') or w['name'] or w['first']}")
    return out, odd


def heading(s, names):
    say = lambda x: f"{int(x[5:7])}/{int(x[8:])}"  # noqa: E731
    return f"### {say(s['first'])}" + (f" – {say(s['last'])}" if s["last"] != s["first"] else "") + f" · {', '.join(names[c] for c in s['sites'])} · "


def main(argv=None):
    import app_data as ad
    import brief_visual as bv
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--main", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent.parent)
    a = ap.parse_args(argv)
    got = group(ad.our_calls(a.main, dt.datetime.now(ad.MT).date())[1])
    for s in got:
        print(heading(s, bv.NAMES) if s["most"] >= WORTH else f"(no words needed: {heading(s, bv.NAMES)[4:-3]}, {s['most']:g}\" at most)")
    if not got:
        print("No number of ours is open: leave the section out.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
