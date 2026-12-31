#!/usr/bin/env python3
"""What is open and who is due a look back in live/lookbacks.csv (pipeline/SCAN.md, "The setup" and "The second opinion"; what each column holds: the file's header).

Usage:
    lookbacks.py [YYYY-MM-DD]      as of that morning (default today, MT): each storm still ahead with its last `before` row, each storm due its `after` row (its last report
                                   morning has come and it has none), any miss that has now come in three storms, and each TEST a second opinion named that he still has to decide on
    lookbacks.py --moves           each number of ours that has moved far enough for a `move` row and has none (the file's header, "MOVE ROWS"), with what our own rows say of water and ratio, or "No move without its reason."
    lookbacks.py --tests           for a short update: only a TEST that can be read by now and is needed before the next main update that writes to him, or "No test to read."

A trip (kind trip) is due the morning after its last ski day. A storm is one kind and place, and mornings that share a day or touch (kind move, why a number of ours moved: that share a day). One system over two or three places counts once toward the three, and so does one
told both as a storm and as a trip.
"""
import csv
import datetime as dt
import json
import pathlib
import sys
import zoneinfo

import considering as cs

FILE, TIMES = pathlib.Path(__file__).resolve().parent.parent / "live/lookbacks.csv", 3
COLUMNS = "row,kind,when,where,snow_from,snow_to,hangs_on,way,chance,went,shown,held,miss,lesson,writer,decide_by,good_days,turns_if,known"
MAINS, LOOKS = ("10:00", "13:45"), 3       # when the main updates that send him a message are in, MT, a little late (the overnight one is silent); the most opinions a trip the updates write themselves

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
        elif same := [s for s in at if meet(s[0][-1], r, r["kind"] != "move")]:      # a move is one storm's number: the next storm's mornings may touch it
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


def tests(rows, now, said=(), short=False):
    """[TEST lines]: what the last opinion on each trip said would turn it, until he has to decide (SCAN.md, "The test it named"). now: "YYYY-MM-DD HH:MM", MT; said: the rows of live/considering.csv, where a no ends it."""
    out, day = [], dt.date.fromisoformat(now[:10])
    ahead = min(m for d in (day, day + dt.timedelta(1)) for m in (f"{d} {h}" for h in MAINS) if m > now)
    trips = [r for r in rows if (r["row"], r["kind"]) == ("before", "trip")]
    for before, after in storms(rows):
        b = before[-1]
        same = [r for r in trips if meet(r, b, 0)]          # the other place's too: a pick that moved is one trip to him, and its last opinion counts
        if b["kind"] != "trip" or after or same[-1] is not b or not b.get("turns_if") or now > b["decide_by"] or cs.answer(said, (b["snow_from"], b["snow_to"]))[0] == "no":
            continue
        if short and (b["known"] > now or b["decide_by"] > ahead):
            continue
        n = sum(not r["writer"].endswith("/chat") and "/chat@" not in r["writer"] for r in same)
        out.append(f"TEST, {b['where']}, ski days {b['snow_from']} to {b['snow_to']}: the opinion of {b['when']} (\"{b['way']}\") turns on: {b['turns_if']}. Can be read from {b['known']}; he decides by {b['decide_by']}. "
                   + (f"{n} of {LOOKS} opinions written by the updates." if n < LOOKS else f"All {LOOKS} opinions are written: the sentence alone, no second look."))
    return out


# ------------------------------------------------------------------ a number that moved with no reason saved
PLACES = {"CLN": "Alta", "JHRV": "Jackson", "STORM": "Steamboat", "CABTP": "Winter Park", "CO070": "Copper", "SCEC2": "A-Basin", "SMASS": "Snowmass"}
INCHES, SHARE, NEAR_DAYS = 2, 0.2, 3          # the header's "When": 2" and a fifth, first report morning 3 days away or less
MOVES_FROM = "2026-12-31"                     # numbers logged before the rule owe no reason


def reports(main):
    """{(site, morning): inches} the scored stake reported; a later row for a morning wins."""
    slug = {x["slug"]: c for c, xs in json.loads((pathlib.Path(__file__).resolve().parent / "obs.json").read_text(encoding="utf-8"))["reports"].items() for x in xs if x["primary"]}
    out = {}
    for r in cs.table(main / "live/reported.csv"):
        if r["resort"] in slug and r["kind"] == "reported" and (r["window"] or "report") == "report" and r["snow_24h"]:
            out[slug[r["resort"]], r["morning"]] = float(r["snow_24h"])
    return out


def numbers(rows, got):
    """{site: [storm]}, a storm: {"from", "to", "at": [{"issued", "total", "had", "water", "days"}]}, our number for the same report mornings each time we logged one, oldest first; had: the part of it already reported. rows: `system` rows of live/forecasts.csv, in file
    order. A row for what is left of a falling storm counts with what is already reported (got); a report missing: no number that time. A storm that lasts
    longer, logged as SCAN.md has it (a row for the added mornings, then the longer one), goes on: its earlier numbers
    gain what the added mornings started with (grew: each earlier last morning, and what its numbers gained since). Else other mornings than before start it again."""
    day, out = dt.date.fromisoformat, {}
    for r in rows:
        a, b, ml = r["snow_from"], r["snow_to"], r["snow_ml"]
        if r["source"] != "system" or r["site"] not in PLACES or not (a and b and ml):
            continue
        mine, fell, water, days = out.setdefault(r["site"], []), 0, float(r["water_ml"]) if r.get("water_ml") else None, (r["start"], r["end"])
        if days != (f"{day(a) - dt.timedelta(1)}", f"{day(b) - dt.timedelta(1)}"):          # its water is for other days than its snow
            water = None
        met = sorted((s for s in mine if s["from"] <= b and a <= s["to"]), key=lambda s: s["from"])
        s = met[0] if met else None
        if s and s["from"] <= a and b <= s["to"] and (a, b) != (s["from"], s["to"]) and not (b == s["to"] and day(a) <= day(r["issued"]) + dt.timedelta(1)):
            continue          # some of its mornings alone: not its number
        if s and s["from"] <= a and b > s["to"]:          # it lasts longer: every earlier number gains what the added mornings start with, from this update's own row for them
            add = next((x for x in met[1:] if x["from"] == f"{day(s['to']) + dt.timedelta(1)}" and x["to"] == b and x["at"][-1]["by"] == (r["issued"], r["writer"])), None)
            if add:
                more = add["at"][-1]["total"]
                s["grew"] = [(to, n + more) for to, n in [*s["grew"], (s["to"], 0)]]
                s["at"] = [{**x, "total": x["total"] + more, "water": None} for x in s["at"]]
                s["to"] = b
                mine.remove(add)
        if s and a > s["from"] and b == s["to"] and day(a) <= day(r["issued"]) + dt.timedelta(1):          # what is left of it
            had = [got.get((r["site"], f"{day(s['from']) + dt.timedelta(n)}")) for n in range((day(a) - day(s["from"])).days)]
            if None in had:
                continue
            fell = sum(had)
        elif not s or (a, b) != (s["from"], s["to"]):
            for x in met:
                mine.remove(x)
            s = {"from": a, "to": b, "at": [], "grew": []}
            mine.append(s)
        s["at"].append({"issued": r["issued"], "by": (r["issued"], r["writer"]), "total": fell + float(ml), "had": fell, "water": water, "days": days})
    return out


def moves(rows, calls, got, looks, today):
    """[one line per number that has moved far enough since the reason last saved for it, with none saved since]. calls: live/decisions.csv; looks: this file's rows. A last report morning that has come is past saving."""
    day, out = dt.date.fromisoformat, []
    last = {}
    for c in calls:
        if c["kind"] == "call" and c["tier"] in ("1", "2"):
            last[c["region"]] = c
    trips = {{"Utah": "CLN", "Jackson": "JHRV"}.get(k): c for k, c in last.items() if c["call"] in ("GO", "WATCH") and c["ski_to"] >= today}
    for site, storms_ in numbers(rows, got).items():
        for s in storms_:
            at = [x for x in s["at"] if x["issued"] >= MOVES_FROM and (day(s["from"]) - day(x["issued"])).days <= NEAR_DAYS]
            if s["to"] <= today or not at:
                continue
            gained = {**dict(s["grew"]), s["to"]: 0}          # a reason saved before it grew is for the shorter storm
            saved = [float(r["way"].split(" to ")[1]) + gained[r["snow_to"]] for r in looks if (r["row"], r["kind"], r["where"], r["snow_from"]) == ("before", "move", PLACES[site], s["from"]) and r["snow_to"] in gained
                     and r["way"].count(" to ") == 1 and r["way"].split(" to ")[1].replace(".", "", 1).isdigit()]
            was, now = at[0], at[-1]
            if saved:
                n = saved[-1]
                was = next((x for x in reversed(at) if x["total"] == n), {"total": n, "had": 0, "water": None, "days": None})
            by, t = abs(now["total"] - was["total"]), trips.get(site)
            trip = t and s["from"] <= t["ski_to"] and day(s["to"]) >= day(t["ski_from"]) - dt.timedelta(1)
            if by < INCHES or not trip and by < SHARE * was["total"]:
                continue
            line = f"{PLACES[site]}, reports {s['from']} to {s['to']}: {was['total']:g} to {now['total']:g}"
            line += f" ({now['had']:g}\" of that already reported, {was['had']:g}\" before)" if now["had"] != was["had"] else ""
            out.append(line + (parts(was, now) if was["water"] and now["water"] and was["days"] == now["days"] else ". Water isn't comparable (other days, or none logged): read both rows' notes for it"))
    return out


def parts(was, now):
    """How much of a move is water and how much is snow to water, by our own rows."""
    x, y = was["total"] - was["had"], now["total"] - now["had"]
    a, b = x / was["water"], y / now["water"]
    wet = (now["water"] - was["water"]) * (a + b) / 2
    return f'. By our own rows, water {was["water"]:g}" to {now["water"]:g}" is {wet:+.1f}" of it, and snow to water {a:.0f} to {b:.0f} is {y - x - wet:+.1f}"'


def unsaved(main, today):
    """moves() from the files of a checkout."""
    live = main / "live"
    return moves(cs.table(live / "forecasts.csv"), cs.table(live / "decisions.csv"), reports(main), read(live / "lookbacks.csv") if (live / "lookbacks.csv").exists() else [], today)


def text(rows, today, now=None, said=()):
    def say(word, b):
        return f"{word} {b['kind']}, {b['where']}, {'ski days' if b['kind'] == 'trip' else 'reports'} {b['snow_from']} to {b['snow_to']}. Written {b['when']}: hangs on: {b['hangs_on']} | way: {b['way']} | chance {b['chance'] or 'none'}"
    late = due(rows, today)
    L = [say("OPEN", before[-1]) for before, after in storms(rows) if not after and before[-1] not in late]
    L += [say("DUE", b) for b in late] or ["No look back is due."]
    L += [f"SAME MISS {len(v)} TIMES, {k}: {'; '.join(r['where'] + ' ' + r['snow_from'] for r in v)}. If no test of it is in IMPROVE.md or research/PLAN.md yet, propose one on past winters." for k, v in often(rows).items()]
    L += tests(rows, now or f"{today} 00:00", said)
    return "\n".join(L + [f"Columns: {COLUMNS}"])


if __name__ == "__main__":
    clock, asked = f"{dt.datetime.now(zoneinfo.ZoneInfo('America/Denver')):%F %H:%M}", cs.table(FILE.parent / "considering.csv")
    if sys.argv[1:] == ["--tests"]:
        print("\n".join(tests(read(), clock, asked, short=True)) or "No test to read.")
    elif sys.argv[1:] == ["--moves"]:
        print("\n".join(unsaved(FILE.parent.parent, clock[:10])) or "No move without its reason.")
    else:
        when = sys.argv[1] if len(sys.argv) > 1 else clock[:10]
        print(text(read(), when, clock if when == clock[:10] else None, asked))
