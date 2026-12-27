#!/usr/bin/env python3
"""The ten past storms that looked most like the one Alta has coming, and how they turned out, for the words of an open trip. Once a day; moves no number and no call.
The match, its test and its limits: research/past_storms.py, research/PLAN.md section 60, research/backtest.md "Do past storms that looked like this one".

Usage (FLOW is a checkout of the flow branch, DATA one of research-data with past-storms/, storm-ski/ and rendezvous-bowl/):
    similar_storms.py due FLOW         exit 0 if a run still has to be matched, 1 if today's is stored
    similar_storms.py run FLOW DATA    matches the newest 00z run once and writes latest/similar.md (.github/workflows/flow.yml)

  runs/similar/<D>00.json   one run's list, for the four report mornings D+4 to D+7; kept 8 days here and for good on runs-<season> (keep_runs.yml)
  latest/similar.md         every stored list whose last morning is still ahead, newest first

Thirty members of the American ensemble (GEFS), 00z, from NOAA's public archive, about a minute. Reading a run needs pygrib, numpy and requests; the page does not.
"""
import datetime as dt
import json
import pathlib
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
D1, KEEP_DAYS = dt.timedelta(1), 8
# How many good ski days of four the ten averaged, and what that said about the storm in the test: two or more good days came 21% of the time under 1,
# 33 and 52% in between, 72% at 2 or more, against about 42% for the size alone. The test took its ten from five members; `like` takes the ten that came
# up most in six sets of five, so the word rests on the test but was not itself tested.
WORSE, BETTER, KNOWN = 1, 2, 8


def verdict(good):
    """What the ten say about how it may ski, from their good days (None: a day without a record)."""
    g = [x for x in good if x is not None]
    if len(g) < KNOWN:
        return None
    return "worse" if statistics.mean(g) < WORSE else "better" if statistics.mean(g) >= BETTER else "ordinary"


def short(res):
    """What the page needs of past_storms.py `like`'s answer."""
    p = res["places"]["CLN"]
    ten = [{"first": m["mornings"][0], "snow": m["snow"], "good": [None if d is None else d.get("good") for d in m["days"]]} for m in p["matches"]]
    size, good = [s["total"] for s in p["same_size"]], [s["good"] for s in p["same_size"] if s["good"] is not None]
    return {"run": res["run"], "place": "CLN", "mornings": res["mornings"], "model_in": p["look"]["size"], "counts": p["tested"] and len(ten) == 10, "storms": ten,
            "same_size": {"storms": len(size), "middle": round(statistics.median(size), 1) if size else None, "good": round(statistics.mean(good), 2) if good else None}}


def whole(good):
    return None if None in good else sum(good)


def day(s, fmt="{:%a %-m/%-d}"):
    return fmt.format(dt.date.fromisoformat(s))


def part(r):
    head = [f"## Reports {day(r['mornings'][0])} to {day(r['mornings'][-1])}, from the {day(r['run'], '00z {:%-m/%-d}')} run", ""]
    if not r["counts"]:
        return [*head, f"Doesn't count: the run has {r['model_in']:.1f}\" at Alta, and only storms of 8\" or more in the model were tested. Not for an update.", ""]
    good = [whole(s["good"]) for s in r["storms"]]
    known, v, z = [g for g in good if g is not None], verdict(good), r["same_size"]
    return [*head,
            f"Counts: the run has {r['model_in']:.1f}\" at Alta (the model's own snow, never ours). "
            + (f"The ten averaged {statistics.mean(known):.1f} good ski days of four, all {z['storms']} past storms this size {z['good']:.1f}: **{v}**." if v else "Too few of the ten have a full record of how they skied: no word on that."), "",
            "| First morning | Inches by morning (* a good ski day, ? not known) | Total | Good ski days |", "|---|---|---|---|",
            *(f"| {day(s['first'], '{:%b %-d, %Y}')} | {', '.join(f'{x:g}' + ('*' if g else '?' if g is None else '') for x, g in zip(s['snow'], s['good']))} | {sum(s['snow']):g}\" | {'?' if g is None else g} |"
              for s, g in sorted(zip(r["storms"], good), key=lambda q: -sum(q[0]["snow"]))), "",
            "Good ski days by morning, of the ten: " + ", ".join(f"{day(m)} {sum(bool(s['good'][k]) for s in r['storms'])}" for k, m in enumerate(r["mornings"])) + f". Middle total of all {z['storms']} storms this size: {z['middle']:g}\".", ""]


def page(lists, today):
    head = ["# Past storms like the one ahead, Alta (generated)", "",
            "For each run, the ten storms since 2004 whose forecast looked most like it four days out, and what Alta reported. How to use it: `pipeline/SCAN.md`, \"Past storms like it\". It says how a storm may ski, never how many inches to forecast.", ""]
    live = [r for r in lists if r["mornings"][-1] >= str(today)]
    return "\n".join(head + ([x for r in live for x in part(r)] or ["MISSING: no list for mornings still ahead.", ""]))


def path(flow, d):
    return flow / f"runs/similar/{d:%Y%m%d}00.json"


def match(data, d):
    """past_storms.py `like` for the run of d, or None if the run is not all up."""
    sys.path.insert(0, str(ROOT / "research"))
    import past_storms as ps
    if ps.get(ps.OPS + f"/gefs.{d:%Y%m%d}/00/atmos/pgrb2ap5/gep29.t00z.pgrb2a.0p50.f180.idx") is None:
        return None
    out = data / f"like-{d}.json"
    ps.like(data / "past-storms", data, d, out)
    return json.loads(out.read_text())


def run(flow, data, today, matcher=match):
    """Store the newest 00z run's list if it isn't yet, and write the page (fetch_flow.py clears latest/, so on every check)."""
    for d in (today, today - D1):
        if path(flow, d).exists():
            break
        try:
            res = matcher(data, d)
            if res is None:
                continue
            text = json.dumps(short(res), separators=(",", ":"), allow_nan=False)
        except Exception as e:                          # noqa: BLE001  the archive is someone else's: say so, try again next check
            print(f"::warning::similar_storms: {d}: {type(e).__name__}: {e}"[:300])
            continue
        path(flow, d).parent.mkdir(parents=True, exist_ok=True)
        tmp = path(flow, d).with_suffix(".tmp")         # renamed when whole: a cut-off write must not pass for a stored run
        tmp.write_text(text)
        tmp.replace(path(flow, d))
        break
    for f in (flow / "runs/similar").glob("*.json"):
        if f.stem < f"{today - KEEP_DAYS * D1:%Y%m%d}00":
            f.unlink()
    lists = [json.loads(f.read_text()) for f in sorted((flow / "runs/similar").glob("*.json"), reverse=True)]
    (flow / "latest").mkdir(exist_ok=True)
    (flow / "latest/similar.md").write_text(page(lists, today))
    return lists


if __name__ == "__main__":
    a, now = sys.argv[1:], dt.datetime.now(dt.timezone.utc).date()
    if len(a) == 2 and a[0] == "due":
        sys.exit(path(pathlib.Path(a[1]), now).exists())
    if len(a) != 3 or a[0] != "run":
        sys.exit(__doc__)
    q = run(pathlib.Path(a[1]), pathlib.Path(a[2]), now)
    print("similar_storms: " + (f"newest list from 00z of {q[0]['run']}" if q else "no list"))
