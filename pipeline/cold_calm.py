#!/usr/bin/env python3
"""The "cold and calm" flag for Alta, made once a day from today's model run the way it was tested on past winters. On trial: logged, moves no number.
The test and its limits: research/backtest.md, "Which past storms skied best"; rules: research/PLAN.md section 34, "The lead's one test".

Usage:
    cold_calm.py run <flow checkout>      reads the newest 00z run once, writes latest/cold_calm.md (run by .github/workflows/flow.yml)

  runs/coldcalm/<D>00.json   one row a ski day, before and after the usual error; kept 7 days here and for good on runs-<season> (keep_runs.yml)
  latest/cold_calm.md        the same days in plain words

Model: the American ensemble's control run (GEFS), 00z, from NOAA's public archive: 700 mb temperature and wind and 6-hour water at Alta, between
the four grid points round it. A run counts once its last file is up, about 4:55 UTC. Reading a run needs pygrib and numpy; the page does not.
For ski day D, 2 to 7 days after the run's date (hours are UTC: 00z is 5 pm the day before and 12z 5 am, Mountain standard time):
  Cold  the water of the 48 hours to 12z of D falls at -7.5 C or colder, on average by water, each 6 hours read at its middle
  Calm  the wind at 00z and 12z of D and 00z of D+1 averages under 20 kt
both with the model's usual error for that far out taken out first. Under 0.1" of water in those 48 hours: no snow forecast, no flag.
"""
import datetime as dt
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import blend_archive_fetch as baf  # noqa: E402

BUCKET, FILE = "https://noaa-gefs-pds.s3.amazonaws.com", "gefs.{:%Y%m%d}/00/atmos/pgrb2ap5/gec00.t00z.pgrb2a.0p50.f{:03d}"
ALTA, KT, D1 = (40.5763, -111.6383), 1.94384, dt.timedelta(1)
COLD, CALM, SNOW_IN = -7.5, 20, 0.1
DAYS, TESTED, KEEP_DAYS = range(2, 8), (4, 5), 7
FIELDS = {"t": ("TMP", "700 mb"), "u": ("UGRD", "700 mb"), "v": ("VGRD", "700 mb"), "p": ("APCP", "surface")}
WINDS = range(48, 193, 12)
NEED = {"t": (*range(12, 49, 6), *range(60, 181, 12)), "u": WINDS, "v": WINDS, "p": range(18, 181, 6)}          # hours of the run; no others are used
# The model's usual error at Alta by day of the run, 1 to 10: (C, kt), the model less Salt Lake City's balloon at 700 mb, 00z and 12z, Nov 15 to Apr 15,
# all winters 2004-05 to 2025-26 but 2019-20, for which there are no runs. To redo it: research/storm_ski.py's `Ahead(Place(WORK, "CLN")).off[day - 1, 2019]`
# with WORK research-data's storm-ski/: it leaves out only the winter asked for, so 2019 leaves out none.
USUAL = ((0.07, -3.80), (0.00, -4.00), (-0.07, -4.24), (-0.22, -4.18), (-0.28, -4.57), (-0.25, -4.53), (-0.18, -4.81), (-0.24, -4.63), (-0.39, -4.75), (-0.35, -4.83))


# ---------- reading ----------
def alta(msg):
    """The value at Alta from one GRIB message: the four grid points round it, weighted by distance, as research/storm_ski.py `at`."""
    import pygrib
    g = pygrib.fromstring(msg)
    v, dx = g.values, g["iDirectionIncrementInDegrees"]
    y, x = (g["latitudeOfFirstGridPointInDegrees"] - ALTA[0]) / dx, (ALTA[1] % 360 - g["longitudeOfFirstGridPointInDegrees"]) / dx
    i, j = int(y), int(x)
    a, b = y - i, x - j
    return float((1 - a) * ((1 - b) * v[i, j] + b * v[i, j + 1]) + a * ((1 - b) * v[i + 1, j] + b * v[i + 1, j + 1]))


def read(day, client=None, value=alta):
    """{"t" (C), "u", "v" (m/s) or "p" (mm in 6 h): {hour: value}} of day's 00z run, whole, or None if it is not all up yet."""
    client = client or baf.Client(threads=8, base=BUCKET)

    def one(h):
        recs = {(r["var"], r["level"], r["ftime"]): r for r in baf.parse_idx(client.get(FILE.format(day, h) + ".idx").decode())}
        want = [(k, recs[(*FIELDS[k], f"{h - 6}-{h} hour acc fcst" if k == "p" else f"{h} hour fcst")]) for k in NEED if h in NEED[k]]
        return h, [(k, client.get(FILE.format(day, h), r["offset"], r["end"])) for k, r in want]
    try:
        client.get(FILE.format(day, max(WINDS)) + ".idx")
        got = list(client.pool.map(one, sorted({h for hours in NEED.values() for h in hours})))
    except baf.NotFound:
        return None
    out = {k: {} for k in NEED}
    for h, msgs in got:
        for k, m in msgs:
            out[k][h] = round(value(m) - (273.15 if k == "t" else 0), 2)          # two decimals, as the test's file
    return out


# ---------- the flag ----------
def between(at, h):
    a, b = max(x for x in at if x <= h), min(x for x in at if x >= h)
    return at[a] if a == b else at[a] + (at[b] - at[a]) * (h - a) / (b - a)


def row(day, n, x, usual=USUAL):
    """The ski day n days after the run's date, as research/storm_ski.py `cold_calm` works it out."""
    sixes, winds = range(24 * n - 30, 24 * n + 13, 6), range(24 * n, 24 * n + 25, 12)
    fell = [x["p"][h] for h in sixes]
    snow = sum(fell) / 25.4 >= SNOW_IN
    t = t_raw = None                                    # no water, so no temperature it falls at
    if sum(fell):
        t_raw, off = (sum(w * v for w, v in zip(fell, vals)) / sum(fell) for vals in ([between(x["t"], h - 3) for h in sixes], [usual[(h - 1) // 24][0] for h in sixes]))
        t = t_raw - off
    kt_raw = sum(KT * math.hypot(x["u"][h], x["v"][h]) for h in winds) / 3
    kt = kt_raw - sum(usual[(h - 1) // 24][1] for h in winds) / 3
    cold, calm = (t <= COLD, kt < CALM) if snow else (None, None)
    r = {"temp_raw_c": t_raw, "temp_c": t, "wind_raw_kt": kt_raw, "wind_kt": kt}
    return {"ski_day": str(day + n * D1), "days_out": n, "water_in": round(sum(fell) / 25.4, 2), **{k: v if v is None else round(v, 2) for k, v in r.items()},
            "cold": cold, "calm": calm, "cold_calm": cold and calm if snow else None}


def page(rec):
    head = ["# Cold and calm at Alta (generated)", ""]
    if rec is None:
        return "\n".join(head + ["MISSING: neither today's nor yesterday's 00z run could be read.", ""])
    say = {True: "yes", False: "no", None: "-"}
    rows = [(dt.date.fromisoformat(r["ski_day"]), r) for r in rec["rows"]]
    return "\n".join(head + [
        f"Run: {dt.date.fromisoformat(rec['run']):00z %-m/%-d}, the American ensemble's control run. An older date than today's means today's isn't in yet. On trial: not for an update unless `pipeline/SCAN.md` says so.", "",
        "| Ski day | Days out | Water, 48 h to that morning | Cold | Calm | Cold and calm |", "|---|---|---|---|---|---|",
        *(f"| {d:%a %-m/%-d} | {r['days_out']}, {'the tested lead' if r['days_out'] in TESTED else 'beside'} | {r['water_in']:.2f}\" | {say[r['cold']]} | {say[r['calm']]} | "
          f"{'no snow forecast' if r['cold_calm'] is None else say[r['cold_calm']]} |" for d, r in rows), "",
        "What it means: if it snows, a day called cold and calm rode better than a powder day not called so in 57% of pairs, the same in 27% and worse in 17%, Alta only, 13 past winters. A no says little: most other powder days rode well too.", ""])


def run(flow, today, reader=read):
    """Store the newest 00z run if it isn't yet, and write the page (fetch_flow.py clears latest/, so on every check)."""
    folder, rec = flow / "runs/coldcalm", None
    for day in (today, today - D1):
        path = folder / f"{day:%Y%m%d}00.json"
        if path.exists():
            rec = json.loads(path.read_text())
            break
        try:
            x = reader(day)
            if x is None:
                continue
            new = {"run": str(day), "model": "GEFS control 00z", "place": "CLN", "rows": [row(day, n, x) for n in DAYS]}
            text = json.dumps(new, separators=(",", ":"), allow_nan=False)
        except Exception as e:                          # noqa: BLE001  the archive is someone else's: say so, try again next check
            print(f"::warning::cold_calm: {day}: {type(e).__name__}: {e}"[:300])
            continue
        folder.mkdir(parents=True, exist_ok=True)
        tmp, rec = path.with_suffix(".tmp"), new        # renamed when whole: a cut-off write must not pass for a stored run
        tmp.write_text(text)
        tmp.replace(path)
        break
    for f in folder.glob("*.json"):
        if f.stem < f"{today - KEEP_DAYS * D1:%Y%m%d}00":
            f.unlink()
    (flow / "latest").mkdir(exist_ok=True)
    (flow / "latest/cold_calm.md").write_text(page(rec))
    return rec


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "run":
        sys.exit(__doc__)
    r = run(pathlib.Path(sys.argv[2]), dt.datetime.now(dt.timezone.utc).date())
    print("cold_calm: " + (f"00z of {r['run']}" if r else "no run read"))
