#!/usr/bin/env python3
"""Which resorts are owed a number of ours: NBM, the NWS or an ensemble family shows 3"+ for a storm there (Aybars, Dec 24 2026).

  python3 pipeline/owed.py [--targhee]
Run by both updates before the rows are written (pipeline/SCAN.md, Write step 4, "Owed a number"). Prints each storm that is owed a
number, the source and its total, whether a row of ours already holds it, and what could not be read; writes the same to live/owed.json, which
brief_check.py holds against the rows. It names what must be forecast, never how much: a source's total is no hint of ours, and 0" is
an answer. --flow DIR and --runs DIR read checkouts instead of origin; --main DIR is the repo whose rows are read and live/owed.json written.

Definition (the one home; Dec 24 2026, fixed before it was run on any real day but for the 0.5", which review changed the same day):
- Resorts: the seven scored resorts. Grand Targhee only with --targhee, once a Jackson trip is planned (ROADMAP.md); no family is read there.
- Mornings: report mornings from tomorrow (MT) to 7 days from today, where the NWS grid ends. A storm across an edge counts by its mornings
  inside. One farther out is owed nothing yet, but still gets a row whenever we give an amount for it (Write step 4).
- Storm: in one source, a run of consecutive report mornings with 0.5"+ each. A drier morning ends it; so does one that was not read. Not the 1"
  of flow_claims.py and research/PLAN.md, which marks a wet day: 2.8", 0.5", 1.5" is one storm to a skier, and at 1" it was never owed. Not any
  snow at all: on Dec 21 to 23 that tied two storms and the trace between them into one of a week. Chosen on forecasts
  alone, never on what fell.
- A wet spell the 0.5" breaks up (every morning 0.1"+, 3.0"+ in all, no owed storm there in any source) is printed, for the forecaster to judge.
- Owed: that run adds up to 3.0"+ in any ONE source. Four sources, each on its own, never added or averaged: NBM, the NWS, the European and the
  American mean of the Utah Snow Ensemble. All amounts to 0.1", as printed.
- Read as elsewhere: NBM = the newest stored fetch's ski mornings (24 h to 6 am MT); NWS = nws_rows.pick(), morning by morning; families =
  fam_total.py's reading of the newest saved run that gives a figure. Where the lines hide each other fam_total.py gives a range. A run's
  mornings are then drawn on the one line that is visible, as the app draws them (kept inside the range), and its total is that range: owed
  when the low end is 3"+, "can't tell" when only the high end is.
- Not read, always named and never taken as 0": a morning with no figure, NBM older than NBM_MAX_H, an NWS grid past flow.json's stale_hours, a chart
  fam_total.py calls STALE. "Can't tell" only when it could matter: give each unread morning the most any other source has for it; a run through one of them
  that then reaches 3.0"+ can't be ruled out. Nor can one that does so on what the source itself last had there, if that was in a storm of 3"+ (the
  live/owed.json this run replaces, handed on while the source stays unread). Nor can a morning no source was read for.
- Held by our rows: together, our `system` rows for the site hold the source's wettest morning (either, on a tie) and at least half of its
  total. The sources start and end one storm a morning apart, so all its mornings is too much to ask; the wettest one alone would let a
  one-day row pass for a storm of three or more.
- Which rows: those issued today, and an older one whose first report is in (that storm is falling, and the app keeps showing that number until its
  last report). Of two that share a morning the later one counts. An older row for a storm still ahead doesn't: rows are repeated daily.
"""
import argparse
import datetime as dt
import json
import pathlib
import sys
import tempfile
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import band_score as bs  # noqa: E402
import fam_total as ft  # noqa: E402
import nws_rows as nr  # noqa: E402
import score_forecasts as sf  # noqa: E402
from brief_visual import NAMES  # noqa: E402

SITES = tuple(ft.uf.SITES)      # the seven scored resorts
TARGHEE = "GTFM"
OWED_IN, WET_IN, SPELL_IN, DAYS = 3.0, 0.5, 0.1, 7
NBM_MAX_H = 12                  # SCAN.md "Data gaps": an input older than this is named as a gap
SOURCES = 2 + len(ft.NAMES)
NEVER_READ = "no family chart is read there"


def label(d):
    return f"{d:%a} {d.month}/{d.day}"


def span(a, b):
    return label(a) if a == b else f"{label(a)} to {label(b)}"


# ------------------------------------------------------------------ the sources: {morning: inches, or the reason there is none}
def read_nbm(snaps, site, mornings, now):
    got = [(s, d) for s, d in snaps if nr.fetched_by(s, now) and (d.get("sites") or {}).get(site)]
    if not got:
        return dict.fromkeys(mornings, "no stored run")
    _, data = max(got, key=lambda x: x[0])
    run = nr.fn.parse_time(data.get("run") or data["fetched"])
    age = (now - run).total_seconds() / 3600
    if age > NBM_MAX_H:
        return dict.fromkeys(mornings, f"run is {age:.0f} h old")
    days = {x["morning"]: x["snow_in"] for x in data["sites"][site]["days"]}
    return {m: "no figure" if days.get(m.isoformat()) is None else round(days[m.isoformat()], 1) for m in mornings}


def read_nws(snaps, site, mornings, now):
    out = {}
    for m in mornings:
        try:
            out[m] = round(sum(nr.pick(snaps, site, m, m, now)[2]), 1)
        except ValueError as e:
            out[m] = str(e)
    return out


def family_run(runs, site, mornings, now):
    """(the newest saved run with a figure for any of these mornings, {morning: fam_total.read_run() or its reason}); (None, reasons)."""
    saved = sorted((p.stem for p in (runs / "utah" / f"{ft.uf.SITES[site]}-fam").glob("*.json")), reverse=True)
    saved = [r for r in saved if ft.run_time(r) <= now]
    if saved and (now - ft.run_time(saved[0])).total_seconds() / 3600 > ft.STALE_H:
        return None, dict.fromkeys(mornings, f"newest run, {saved[0]}, is STALE")
    why = dict.fromkeys(mornings, "no saved run")
    for run in saved:
        if (now - ft.run_time(run)).total_seconds() / 3600 > ft.STALE_H:
            break
        got = {}
        for m in mornings:
            try:
                got[m] = ft.read_run(runs, site, run, ends(m, m))
            except ValueError as e:
                got[m] = str(e)
        if any(isinstance(x, dict) for x in got.values()):
            return run, got
        why = got if why[mornings[0]] == "no saved run" else why
    return None, why


def ends(a, b):
    return nr.needed(a, b)[::4] + [nr.needed(b, b)[-1] + dt.timedelta(hours=6)]


def drawn(got, f, m):
    """Family f's inches for morning m, off the visible line and kept inside fam_total.read_run()'s range."""
    j, (low, high) = got["j"], got[f]["total"]
    line = [0.0 if t == ft.run_time(j["run"]) else j[f][j["times"].index(f"{t:%Y-%m-%dT%H:%MZ}")] for t in ends(m, m)]
    return round((low + high) / 2 if None in line else min(high, max(low, line[1] - line[0])), 1)


def families(runs, site, mornings, now):
    """{family name: ({morning: value or reason}, total(a, b))}. A span's total is read at its two ends, so a hidden line widens it once."""
    run, got = family_run(runs, site, mornings, now)
    out = {}
    for f, name in ft.NAMES.items():
        vals = {m: x if isinstance(x, str) else x[f].get("why") or drawn(x, f, m) for m, x in got.items()}
        out[name] = vals, lambda a, b, f=f: tuple(round(v, 1) for v in ft.read_run(runs, site, run, ends(a, b))[f]["total"])
    return out


# ------------------------------------------------------------------ the definition
def storms(vals, total=None, least=WET_IN):
    """[{first, last, total (low, high), days {morning: inches}}] of the runs of mornings at `least` or more whose total can reach OWED_IN."""
    wet, out = sorted(m for m, v in vals.items() if not isinstance(v, str) and v >= least), []
    while wet:
        n = next((k for k in range(1, len(wet)) if wet[k] - wet[k - 1] > dt.timedelta(1)), len(wet))
        run, wet = wet[:n], wet[n:]
        t = total(run[0], run[-1]) if total else (round(sum(vals[m] for m in run), 1),) * 2
        if t[1] >= OWED_IN:
            out.append({"first": run[0], "last": run[-1], "total": t, "days": {m: vals[m] for m in run}})
    return out


def our_mornings(log, site, today):
    """The report mornings our standing rows for the site hold (header, "Which rows"). log: forecasts.csv rows in file order."""
    held = []
    for r in reversed(sorted(log, key=lambda r: (r.get("issued") or "").strip())):
        if sf.source_of(r) != "system" or r["site"].strip() != site or sf.num(r.get("snow_ml")) is None or not r["issued"].strip() <= today.isoformat():
            continue
        w = sf.snow_window(r)[:2]
        if (r["issued"].strip() == today.isoformat() or w[0] <= today) and not any(sf.share_morning(w, h) for h in held):
            held.append(w)
    return {a + dt.timedelta(k) for a, b in held for k in range((b - a).days + 1)}


def holds(ours, storm):
    """True if our mornings hold the storm (header, "Held by our rows")."""
    days = storm["days"]
    top = max(days.values())
    return any(days[m] == top for m in ours & set(days)) and 2 * sum(v for m, v in days.items() if m in ours) >= sum(days.values())


def unsure(name, src, was=None):
    """The storms source `name` might hold in its unread mornings (header, "Not read"), each with the reason they were not read.
    was, {morning: inches}: go by what the source itself last had there, not by the other sources."""
    vals = src[name][0]
    most = {m: max((x[m] for x, _ in src.values() if not isinstance(x[m], str)), default=0) if was is None else was.get(m, 0) for m, v in vals.items() if isinstance(v, str)}
    return [{**s, "why": next(vals[m] for m in s["days"] if m in most)} for s in storms({**vals, **most}) if set(s["days"]) & set(most)]


def spells(src, owed_days):
    """The wet spells no owed storm of the site touches (header, "A wet spell")."""
    return [{"source": n, **s} for n, (vals, total) in src.items() for s in storms(vals, total, SPELL_IN) if s["total"][0] >= OWED_IN and not owed_days & set(s["days"])]


def find(nbm, nws, runs, now, targhee=False, last=None):
    """{"made", "from", "to", "storms", "unsure", "spells", "unread"}. nbm, nws: (stem, data) lists; runs: a runs-<season> checkout, or the reason there is none.
    last: the find() of the run before, or None."""
    today = now.astimezone(sf.MT).date()
    mornings = [today + dt.timedelta(k) for k in range(1, DAYS + 1)]
    out = {"made": now, "from": mornings[0], "to": mornings[-1], "storms": [], "unsure": [], "spells": [], "unread": []}
    for site in SITES + (TARGHEE,) * targhee:
        src = {"NBM": (read_nbm(nbm, site, mornings, now), None), "NWS": (read_nws(nws, site, mornings, now), None)}
        if site == TARGHEE:
            src.update({n: (dict.fromkeys(mornings, NEVER_READ), None) for n in ft.NAMES.values()})
        elif isinstance(runs, str):
            src.update({n: (dict.fromkeys(mornings, runs), None) for n in ft.NAMES.values()})
        else:
            src.update(families(runs, site, mornings, now))
        for name, (vals, total) in src.items():
            out["storms"] += [{"site": site, "source": name, **s} for s in storms(vals, total)]
            out["unsure"] += [{"site": site, "source": name, **s} for s in unsure(name, src)]
            was = {m: v for s in (last["storms"] + [u for u in last["unsure"] if u.get("own")] if last else []) if (s["site"], s["source"]) == (site, name) for m, v in s["days"].items()}
            out["unsure"] += [{"site": site, "source": name, "own": True, **s} for s in unsure(name, src, was)]
            why = {}
            for m, v in vals.items():
                if isinstance(v, str):
                    why.setdefault(v, []).append(m)
            out["unread"] += [{"site": site, "source": name, "why": w, "mornings": ms} for w, ms in why.items()]
        taken = {m for s in out["storms"] if s["site"] == site and s["total"][0] >= OWED_IN for m in s["days"]}
        out["spells"] += [{"site": site, **s} for s in spells(src, taken)]
    return out


# ------------------------------------------------------------------ in and out
def dump(found):
    """live/owed.json's text: a line per storm and per gap, so a day's change reads as one."""
    def plain(x):
        if isinstance(x, dict):
            return {str(k): plain(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [plain(v) for v in x]
        return x if isinstance(x, str) else round(x, 2) if isinstance(x, (int, float)) else x.isoformat()
    lines = [f'"{k}": {json.dumps(plain(found[k]))}' for k in ("made", "from", "to")]
    lines += [f'"{k}": [' + ",".join("\n  " + json.dumps(plain(x)) for x in found[k]) + "]" for k in ("storms", "unsure", "spells", "unread")]
    return "{" + ",\n".join(lines) + "}\n"


def load(path):
    j, day = json.loads(path.read_text(encoding="utf-8")), dt.date.fromisoformat
    dated = lambda k: [{**s, "first": day(s["first"]), "last": day(s["last"]), "days": {day(m): v for m, v in s["days"].items()}} for s in j[k]]  # noqa: E731
    return {"made": nr.fn.parse_time(j["made"]), "from": day(j["from"]), "to": day(j["to"]),
            **{k: dated(k) for k in ("storms", "unsure", "spells")},
            "unread": [{**u, "mornings": [day(m) for m in u["mornings"]]} for u in j["unread"]]}


def text(s):
    low, high = s["total"]
    return f'{s["source"]} {low:.1f}{f" to {high:.1f}" if low != high else ""}" {span(s["first"], s["last"])}'


def owed(found, log):
    """({site: [storms with no number of ours]}, {site: [those that are held]}, [what can't be settled, as text])."""
    today = found["from"] - dt.timedelta(1)
    due, done, open_ = {}, {}, []
    ours = {s: our_mornings(log, s, today) for s in SITES + (TARGHEE,)}
    for s in found["storms"]:
        held = holds(ours[s["site"]], s)
        if s["total"][0] >= OWED_IN:
            (done if held else due).setdefault(s["site"], []).append(s)
        elif not held:
            open_.append(f"{NAMES[s['site']]}, can't tell: {text(s)}")
    open_ += [f"{NAMES[s['site']]}, can't tell: {s['source']} {span(s['first'], s['last'])} ({s['why']})" for s in found["unsure"] if not holds(ours[s["site"]], s)]
    open_ = list(dict.fromkeys(open_))
    count, blind = Counter((u["site"], m) for u in found["unread"] for m in u["mornings"]), {}
    for (site, m), n in sorted(count.items()):
        if n == SOURCES and m not in ours[site]:
            blind.setdefault(site, []).append(m)
    same = {}
    for site, ms in blind.items():
        same.setdefault(tuple(ms), []).append(NAMES[site])
    return due, done, open_ + [f"{', '.join(names)}, can't tell: no source read for {dates(ms)}" for ms, names in same.items()]


def dates(ms):
    return ", ".join(map(label, ms)) if len(ms) < DAYS else "any morning"


def not_read(found):
    """Every gap as text, resorts with the same one together."""
    gaps = {}
    for u in found["unread"]:
        gaps.setdefault((u["source"], u["why"], tuple(u["mornings"])), []).append(NAMES[u["site"]])
    return [f"{source}, {', '.join(names)}: {dates(ms)} ({why})" for (source, why, ms), names in gaps.items()]


def report(found, log):
    due, done, open_ = owed(found, log)
    out = [f'Owed a number of ours: 3"+ over one storm in any one source, report mornings {span(found["from"], found["to"])}']
    for title, group in (("OWED, no row yet:", due), ("Held by a row of ours:", done)):
        out += [title] * bool(group) + [f"  {NAMES[site]} ({site}): " + "; ".join(map(text, xs)) for site, xs in group.items()]
    out += ["UNKNOWN, not under 3\":"] * bool(open_) + ["  " + x for x in open_]
    seen = [f"{NAMES[s['site']]}: {text(s)}" for s in found["spells"]]
    for title, xs in (('Not owed, for you to judge: 3"+ in a wet spell broken by a morning under 0.5":', seen), ('Not read (named as a gap, no row asked for it):', not_read(found))):
        out += [title] * bool(xs) + ["  " + x for x in xs]
    return "\n".join(out + ["Nothing is owed."] * (not due and not done and not open_))


def main(argv=None, now=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--targhee", action="store_true", help="Grand Targhee too: a Jackson trip is planned")
    ap.add_argument("--flow", type=pathlib.Path, help="a flow checkout instead of origin")
    ap.add_argument("--runs", type=pathlib.Path, help="a runs-<season> checkout instead of origin")
    ap.add_argument("--main", type=pathlib.Path, default=HERE.parent)
    a = ap.parse_args(argv)
    now = now or dt.datetime.now(dt.timezone.utc)
    nbm, nws = ((nr.js.snaps_from_dir(a.flow, now.date(), lane) if a.flow else nr.js.snaps_from_origin(now.date(), lane)) for lane in ("nbm", "nws"))
    with tempfile.TemporaryDirectory() as tmp:
        runs = a.runs or pathlib.Path(tmp)
        try:
            if not a.runs:
                ft.fetch("*", now.astimezone(ft.MST).date(), runs)
        except ValueError as e:
            runs = str(e)
        path = a.main / "live" / "owed.json"
        try:
            last = load(path) if path.exists() else None
        except (ValueError, KeyError, TypeError) as e:
            last = print(f"the last live/owed.json can't be read, so an unread source's last storm isn't known: {e!r}")
        found = find(nbm, nws, runs, now, a.targhee, last)
    path.write_text(dump(found), encoding="utf-8")
    print(report(found, bs.read_forecasts(a.main)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
