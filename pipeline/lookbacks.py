#!/usr/bin/env python3
"""Who is due a look back: storms in live/lookbacks.csv whose last report morning has come and that have no `after` row (pipeline/SCAN.md, "The setup").

Usage:
    lookbacks.py [YYYY-MM-DD]      prints each storm due as of that morning (default today, MT) with the row to look back at, then any miss that has now come in three storms

A storm is one kind and place; its `before` rows share a report morning with each other, and its `after` row with the last of them. What each column holds: the file's header.
"""
import collections
import csv
import datetime as dt
import pathlib
import sys
import zoneinfo

FILE, TIMES = pathlib.Path(__file__).resolve().parent.parent / "live/lookbacks.csv", 3


def read(path=FILE):
    return list(csv.DictReader(x for x in path.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")))


def storms(rows):
    """[[its before rows, oldest first], its after row or None], in file order."""
    out = []
    for r in rows:
        same = [s for s in out if (s[0][-1]["kind"], s[0][-1]["where"]) == (r["kind"], r["where"]) and r["snow_from"] <= s[0][-1]["snow_to"] and s[0][-1]["snow_from"] <= r["snow_to"]]
        if r["row"] == "after":
            if same:
                same[-1][1] = r
        elif same and not same[-1][1]:
            same[-1][0].append(r)
        else:
            out.append([[r], None])
    return out


def due(rows, today):
    return [before[-1] for before, after in storms(rows) if not after and before[-1]["snow_to"] <= today]


def often(rows):
    """{miss: the storms it came in}, those that have come in three or more."""
    n = collections.defaultdict(list)
    for before, after in storms(rows):
        if after and after["miss"] != "none":
            n[after["miss"]].append(f"{after['where']} {after['snow_from']}")
    return {k: v for k, v in n.items() if len(v) >= TIMES}


def text(rows, today):
    L = [f"DUE {b['kind']}, {b['where']}, reports {b['snow_from']} to {b['snow_to']}. Written {b['when']}: it hangs on {b['hangs_on']} We leaned: {b['way']} ({b['chance']}%)." for b in due(rows, today)] or ["No look back is due."]
    return "\n".join(L + [f"SAME MISS {len(v)} TIMES, {k}: {'; '.join(v)}. If no test of it is in IMPROVE.md or research/PLAN.md yet, propose one on past winters." for k, v in often(rows).items()])


if __name__ == "__main__":
    print(text(read(), sys.argv[1] if len(sys.argv) > 1 else f"{dt.datetime.now(zoneinfo.ZoneInfo('America/Denver')):%F}"))
