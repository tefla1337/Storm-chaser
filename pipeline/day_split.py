#!/usr/bin/env python3
"""When a storm's snow falls: our storm total shared out over its days and nights, for the boxes under each range bar in the app.

Run by each update once its rows and words are in (pipeline/SCAN.md, Write step 7, item 1), from the repo root:
  python3 pipeline/day_split.py          prints the split of every number of ours; the day-by-day words are made to agree with it
save_update.py keeps the split with the update and prints it again, and app_data.py shows the kept one, so the boxes and the words stay together until
the next update. A save that rewrites nothing but Overall (the early check) keeps the split those words were written from.

The total is our call and is never changed here. Only its timing comes from models:
  day    5 am to 5 pm, night  5 pm to 5 am, Mountain standard time: two 6 h steps each, cut where the morning reports end
  days   24 h pieces, 5 am to 5 am, for a storm of more than HALF_MORNINGS reports or one that starts FAR_DAYS or more after today
  share  each model's snow in a piece over its snow in the whole window, then the plain average of the models: NBM (6 h snowfall, app_maps.py) and the NWS
         grid (6 h snow, fetch_nws.py). A model that is missing any step of the window, or has no snow in it, is left out. Neither: no split.
  tidy   pieces under MIN_IN are dropped and the rest scaled back up, then rounded to 0.5", or to 1" from WHOLE_IN up, so they add to our total exactly.
A storm under way keeps its last shares once the models no longer hold its first hours (5 am on its second day). If our total has changed since, the same
shares are used on it.
A storm under way whose update logged a row for the mornings left (app_data.rests()) has that number as "rest", and the boxes are its own: the rest's most likely
shared out over the mornings left, by the newest models, like any other total. The next paragraph is for a storm without one.
Once some of its mornings are reported (the call's own stake, live/reported.csv), the split above is left as it is and left() adds what to show instead:
the pieces of the mornings not yet reported, scaled down where they add to more than our total less what is reported (to the nearest half inch). They are
never scaled up: a storm that has come in short so far does not move its shortfall onto the days ahead. A morning missing from the reports before a later one leaves that part unknown, and no amounts are shown.
This is a display. Tested on six past winters for storms starting up to 4 days out, whole days only: NBM (version 4) had the biggest day right 6 to 7 times
in 10, guessing 4.3 to 5.4, and its inches a little closer than an even split. 4 days out that is two-morning storms only. Farther out, the day and night
halves, NBM v5 and the average with the NWS grid are untested (research/backtest.md, "Does NBM put a storm's snow on the right day?").
"""
import datetime as dt
import pathlib
import sys

HALF_MORNINGS, FAR_DAYS, MIN_IN, WHOLE_IN, KEPT = 4, 5, 0.25, 10, 20
UTC, H6 = dt.timezone.utc, dt.timedelta(hours=6)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%MZ")


def pieces(first, last, today):
    """[(start, number of 6 h steps)] of the report mornings first..last (dates)."""
    n = (last - first).days + 1
    long = 4 if n > HALF_MORNINGS or (first - dt.timedelta(1) - today).days >= FAR_DAYS else 2
    start = dt.datetime.combine(first - dt.timedelta(1), dt.time(12), UTC)
    return [(start + k * H6, long) for k in range(0, 4 * n, long)]


def label(start, steps):
    day = f"{start - dt.timedelta(hours=7):%a}"                 # 12Z is 5 am, 0Z is 5 pm the day before
    return f"{day} + night" if steps == 4 else f"{day} {'day' if start.hour == 12 else 'night'}"


def rounded(total, shares):
    """The total by its shares, in half inches (whole ones for a big storm), adding to it exactly. None if it can't."""
    unit = 1 if total >= WHOLE_IN and total == int(total) else 0.5
    if total <= 0 or total / unit != int(total / unit):
        return None
    keep = [x if x * total >= MIN_IN else 0 for x in shares]
    if not sum(keep):
        return None
    want = [x / sum(keep) * total / unit for x in keep]
    got = [int(x + 1e-9) for x in want]
    for i in sorted(range(len(want)), key=lambda i: (got[i] - want[i], i))[:round(total / unit) - sum(got)]:
        got[i] += 1
    return [x * unit for x in got]


def shares(cut, models):
    """The average share of each piece. models: [{step start: inches}]. None if no model covers the window with snow in it."""
    each = []
    for m in models:
        steps = [[m.get(iso(t + k * H6)) for k in range(n)] for t, n in cut]
        if any(x is None for s in steps for x in s) or not sum(map(sum, steps)):
            continue
        whole = sum(map(sum, steps))
        each.append([sum(s) / whole for s in steps])
    return [sum(x) / len(each) for x in zip(*each)] if each else None


def boxes(total, cut, share):
    got = share and rounded(total, share)
    return got and [{"at": iso(t), "steps": n, "label": label(t, n), "in": x, "share": round(s, 3)} for (t, n), x, s in zip(cut, got, share)]


def fresh(k, site, today):
    """The split of one of our numbers (app_data.our_calls) by the newest models. site: its entry in app.json."""
    cut = pieces(dt.date.fromisoformat(k["first"]), dt.date.fromisoformat(k["last"]), today)
    nbm = site.get("nbm6") or {}
    start = nbm and dt.datetime.strptime(nbm["from"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)
    models = [{iso(start + i * H6): x for i, x in enumerate(nbm["in"])} if nbm else {}, {r["t"]: r["snow"] for r in site.get("steps") or []}]
    return boxes(k["ml"], cut, shares(cut, models))


def kept(k, site, updates, same=False):
    """The split of the same mornings in the newest kept update that has one, on our total now. same: only if the total was the same too."""
    for u in updates:
        for old in (y for x in u["calls"].get(site, []) for y in (x.get("rest"), x) if y):
            if old.get("split") and (old["first"], old["last"]) == (k["first"], k["last"]) and (old["ml"] == k["ml"] or not same):
                if old["ml"] == k["ml"]:
                    return old["split"]
                cut = [(dt.datetime.strptime(x["at"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC), x["steps"]) for x in old["split"]]
                return boxes(k["ml"], cut, [x["share"] for x in old["split"]])
    return None


def morning(x):
    """The report morning a piece of a split falls on: 5 am Mountain standard time closes it (a whole day or a night ends on the next date)."""
    at = dt.datetime.strptime(x["at"], "%Y-%m-%dT%H:%MZ") - dt.timedelta(hours=7)
    return (at.date() + dt.timedelta(1)).isoformat()


def by_morning(k):
    """{report morning: inches} of one of our numbers, whole inches (halves if the total has one) that add up to it. A storm under way gives only what its "rest" row
    says is still to come, or without one what left() does; a morning missing from the reports then gives nothing: {}. The same sums as the page's table of the
    next 15 mornings."""
    k = k.get("rest") or k
    part, got = k.get("left"), {}
    if part and part["gap"] or k["ml"] is None:
        return {}
    boxes = (part["split"] if part else k.get("split")) or []
    total = sum(x["in"] for x in boxes) if part else k["ml"]
    if not boxes:
        return {}
    day = dt.date.fromisoformat(k["first"])
    while day.isoformat() <= k["last"]:
        got[day.isoformat()] = 0
        day += dt.timedelta(1)
    for x in boxes:
        if morning(x) in got:
            got[morning(x)] += x["in"]
    unit = 1 if total == int(total) else 0.5
    out = {d: int(v / unit) * unit for d, v in got.items()}
    short = round((total - sum(out.values())) / unit)
    for d in sorted(got, key=lambda d: (out[d] - got[d], d))[:max(0, short)]:
        out[d] += unit
    return out


def left(k, reported):
    """What is still to come of one of our numbers. reported: [{"d": morning, "in": inches or None}] at its stake. None while no morning of the storm
    is reported, with no number of ours, or where a row of ours says what is left ("rest"). Else {"got": reported so far, "gap": a morning is missing before a later one, "over": every morning is in,
    "in": our total less got, "split": the pieces to come, never more than "in" nor than the split had them, or None, "dry": the split had nothing on those pieces}. "split" is also
    None when too little is left to place. On a gap "in" and "split" are None and "over" is False."""
    got = {x["d"]: x["in"] for x in reported if x["in"] is not None and k["first"] <= x["d"] <= k["last"]}
    if not got or k["ml"] is None or k.get("rest"):
        return None
    last = max(got)
    day = dt.date.fromisoformat
    gap = len(got) < (day(last) - day(k["first"])).days + 1
    out = {"got": sum(got.values()), "gap": gap, "over": not gap and last >= k["last"], "in": None, "split": None, "dry": False}
    if gap:
        return out
    out["in"] = max(0, int((k["ml"] - out["got"]) * 2 + 0.5) / 2)
    ahead = [x for x in k.get("split") or [] if morning(x) > last]
    share, had = sum(x["share"] for x in ahead), sum(x["in"] for x in ahead)
    out["dry"] = bool(k.get("split")) and not had
    amounts = [x["in"] for x in ahead] if had <= out["in"] else share and rounded(out["in"], [x["share"] / share for x in ahead])
    if share and amounts and sum(amounts):
        out["split"] = [{**x, "in": a, "share": round(x["share"] / share, 3)} for x, a in zip(ahead, amounts)]
    return out


def add(calls, sites, today, now, updates, keep=False):
    """Puts "split" (or None) on every number of ours, and on its "rest". keep: the newest update's own split first, while our total stands (the app, and a save with no new words)."""
    for c, v in calls.items():
        for k in (y for x in v for y in (x, x.get("rest")) if y):
            begun = now >= pieces(dt.date.fromisoformat(k["first"]), dt.date.fromisoformat(k["last"]), today)[0][0]
            k["split"] = (kept(k, c, updates[:1], same=True) if keep else None) or fresh(k, sites.get(c) or {}, today) or (kept(k, c, updates) if begun else None)


def main():
    import app_data as ad
    import save_update as su
    now = dt.datetime.now(UTC)
    root = su.ROOT
    try:
        page = su.live_page()
    except (OSError, ValueError) as e:
        print(f"The live page can't be read ({type(e).__name__}). No split; write no day-by-day amounts.")
        return 0
    if now - ad.when(page["made"]) > dt.timedelta(hours=su.PAGE_HOURS):
        print(f"The live page is from {page['made']}: too old. No split; write no day-by-day amounts.")
        return 0
    today = now.astimezone(ad.MT).date()
    calls = ad.our_calls(root, today)[1]
    add(calls, page["sites"], today, now, su.load(root, KEPT))
    fell = ad.fell(root, today)
    for c, v in calls.items():
        for k in v:
            k["left"] = left(k, fell[c]["days"])
    print("\n".join(lines(calls)))
    return 0


def lines(calls):
    out = []
    for c, v in calls.items():
        for k in v:
            r = k.get("rest") or k
            said = ", ".join(f"{x['label']} {x['in']:g}\"" for x in r["split"] if x["in"]) if r["split"] else "no split (the models don't cover it, or have no snow)"
            if r is not k:
                out.append(f"{c} {k['first']} to {k['last']}, under way, {k['ml']:g}\" called before it began. Still to come, {r['first']} to {r['last']}, {r['ml']:g}\": {said}")
                continue
            out.append(f"{c} {k['first']} to {k['last']}, {k['ml']:g}\": {said}")
            if k.get("left"):
                out.append(f"  under way, what the app shows: {under_way(k['left'])}")
    return out


def under_way(x):
    if x["gap"]:
        return f"{x['got']:g}\" reported, but a morning is missing, so what is left isn't known"
    said = ", ".join(f"{y['label']} {y['in']:g}\"" for y in x["split"] or [] if y["in"])
    return f"{x['got']:g}\" reported, {x['in']:g}\" of our total not yet" + (f"; the split has on mornings not yet reported: {said}" if said else "; the split puts none of it on mornings not yet reported" if x["dry"] else "")


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    sys.exit(main())
