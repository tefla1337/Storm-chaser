#!/usr/bin/env python3
"""What is open and who is due a look back in live/lookbacks.csv (pipeline/SCAN.md, "The setup" and "The second opinion"; what each column holds: the file's header).

Usage:
    lookbacks.py [YYYY-MM-DD]      as of that morning (default today, MT): each storm still ahead with its last `before` row, each storm due its `after` row (its last report
                                   morning has come and it has none), and any miss that has now come in three storms

A trip (kind trip) is due the morning after its last ski day. A storm is one kind and place, and mornings that share a day or touch. One system over two or three places counts once toward the three, and so does one
told both as a storm and as a trip.
"""
import csv
import datetime as dt
import pathlib
import sys
import zoneinfo

FILE, TIMES = pathlib.Path(__file__).resolve().parent.parent / "live/lookbacks.csv", 3
COLUMNS = "row,kind,when,where,snow_from,snow_to,hangs_on,way,chance,went,shown,held,miss,lesson,writer,decide_by,good_days"

ANSWERS = ("Yes, it's good", "Yes, but not those days", "Big, not good", "Good, not a trip", "Can't say yet")      # a trip row's `way` (SECOND-OPINION.md)


def read(path=FILE):
    return list(csv.DictReader((x for x in path.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")), restval=""))      # rows from before the trip's columns are short


def meet(a, b, gap=1):
    """Whether two rows' mornings share a day, or with gap 1 touch."""
    day = lambda s, n=0: dt.date.fromisoformat(s) + dt.timedelta(n)          # noqa: E731
    return day(a["snow_from"]) <= day(b["snow_to"], gap) and day(b["snow_from"]) <= day(a["snow_to"], gap)


def storms(rows):
    """[[its before rows, oldest first], its after row or None], in file order. An after row answers the open storm whose last before row has its very mornings."""
    out = []
    for r in rows:
        at = [s for s in out if not s[1] and (s[0][-1]["kind"], s[0][-1]["where"]) == (r["kind"], r["where"])]
        if r["row"] == "after":
            same = [s for s in at if (s[0][-1]["snow_from"], s[0][-1]["snow_to"]) == (r["snow_from"], r["snow_to"])]
            if same:
                same[-1][1] = r
        elif same := [s for s in at if meet(s[0][-1], r)]:
            same[-1][0].append(r)
        else:
            out.append([[r], None])
    return out


def due(rows, today):
    ended = lambda b: b["snow_to"] < today if b["kind"] == "trip" else b["snow_to"] <= today          # noqa: E731  a trip's last ski day is not over on its own morning
    return [before[-1] for before, after in storms(rows) if not after and ended(before[-1])]


def often(rows):
    """{miss: the after rows it came in}, for those that have come in three storms or more. Places hit on the same mornings are one storm; "other" is no one thing."""
    n = {}
    for _, r in storms(rows):
        if r and r["miss"] not in ("none", "other") and not any(meet(r, q, 0) for q in n.setdefault(r["miss"], [])):
            n[r["miss"]].append(r)
    return {k: v for k, v in n.items() if len(v) >= TIMES}


def text(rows, today):
    def say(word, b):
        return f"{word} {b['kind']}, {b['where']}, {'ski days' if b['kind'] == 'trip' else 'reports'} {b['snow_from']} to {b['snow_to']}. Written {b['when']}: hangs on: {b['hangs_on']} | way: {b['way']} | chance {b['chance'] or 'none'}"
    late = due(rows, today)
    L = [say("OPEN", before[-1]) for before, after in storms(rows) if not after and before[-1] not in late]
    L += [say("DUE", b) for b in late] or ["No look back is due."]
    L += [f"SAME MISS {len(v)} TIMES, {k}: {'; '.join(r['where'] + ' ' + r['snow_from'] for r in v)}. If no test of it is in IMPROVE.md or research/PLAN.md yet, propose one on past winters." for k, v in often(rows).items()]
    return "\n".join(L + [f"Columns: {COLUMNS}"])


if __name__ == "__main__":
    print(text(read(), sys.argv[1] if len(sys.argv) > 1 else f"{dt.datetime.now(zoneinfo.ZoneInfo('America/Denver')):%F}"))
