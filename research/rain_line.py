#!/usr/bin/env python3
"""Does RRFS place the rain/snow line better than HRRR? Rules: research/PLAN.md section 92. One-off.

Usage:
    rain_line.py stations DIR          airports and balloon sites -> DIR/stations.csv
    rain_line.py obs DIR               airport reports and balloons -> DIR/airports.csv.gz, DIR/balloons.csv
    rain_line.py pull DIR              both models at those places -> DIR/runs/<model>-<run>.npz (skips runs already there)
    rain_line.py counts DIR            how much there is of each; sets no forecast beside a report
    rain_line.py score DIR --reviewed  the one scoring run -> DIR/result.md

Needs numpy, pandas, requests; pull also pygrib. No key. Reads no water or snow amount and touches no live forecast.
A run's file: fz (highest freezing level, m), snow and rain (the model's own flags, 0 or 1), each [lead, place]; blank where NOAA has no file.
"""
import datetime as dt
import io
import pathlib
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

IEM = "https://mesonet.agron.iastate.edu"
STATES = ("WA", "OR", "CA", "ID", "NV", "UT", "AZ", "MT", "WY", "CO", "NM")
PACIFIC = ("WA", "OR", "CA")
OURS = ("UT", "WY", "CO")
# NOAA's balloon list (IGRA): id: (lat, lon, ground m, state)
BALLOONS = {"KSLC": (40.7722, -111.9552, 1289, "UT"), "KGJT": (39.12, -108.525, 1474, "CO"), "KDNR": (39.7675, -104.8694, 1611, "CO"),
            "KRIW": (43.0647, -108.4766, 1699, "WY"), "KBOI": (43.5672, -116.2113, 873, "ID"), "KOTX": (47.6806, -117.6266, 729, "WA"),
            "KTFX": (47.4614, -111.3847, 1132, "MT"), "KLKN": (40.86, -115.7422, 1593, "NV"), "KREV": (39.5681, -119.7966, 1518, "NV"),
            "KVEF": (36.0471, -115.1846, 697, "NV"), "KFGZ": (35.23, -111.8216, 2179, "AZ"), "KTUS": (32.2278, -110.9558, 751, "AZ"),
            "KABQ": (35.0378, -106.6219, 1619, "NM"), "KMFR": (42.3769, -122.8822, 398, "OR"), "KSLE": (44.9092, -123.0083, 62, "OR"),
            "KUIL": (47.9339, -124.5602, 57, "WA"), "KOAK": (37.7444, -122.2236, 3, "CA"), "KVBG": (34.75, -120.5666, 121, "CA"),
            "KNKX": (32.8333, -117.1166, 134, "CA")}
STRETCH = {"fall": (dt.date(2026, 10, 1), dt.date(2026, 12, 27)), "2024": (dt.date(2024, 1, 9), dt.date(2024, 2, 8))}
LEADS = tuple(range(12, 49, 3))
NIGHT, LATER = tuple(range(12, 34, 3)), tuple(range(36, 49, 3))
DROP, DROPS = 200, (0, 200, 400)                              # m, snow level under the freezing level
FT = 3.28084
BLOCK, DRAWS = 3, 10000


def runs(stretch=None):
    out = []
    for k, (a, b) in STRETCH.items():
        if stretch in (None, k):
            out += [a + dt.timedelta(days=i) for i in range((b - a).days + 1)]
    return out


# ---------- what fell ----------
def kind(codes):
    """'rain', 'snow', 'other' (mixed, freezing, pellets, unknown) or '' (nothing falling here) for one report's weather codes, as '-SN BR'."""
    seen = set()
    for w in str(codes).split():
        w = w.lstrip("+-")
        if w.startswith("VC") or w[:2] in ("BL", "DR"):      # nearby, or blown off the ground
            continue
        if w.startswith("FZ") and w != "FZFG" or re.search("PL|IC|GR|GS|UP", w):
            seen.add("other")
        if "RA" in w or "DZ" in w:
            seen.add("rain")
        if "SN" in w or "SG" in w:
            seen.add("snow")
    return "" if not seen else seen.pop() if len(seen) == 1 else "other"


def on_the_hour(a):
    """Reports [station, valid, wxcodes, tmpc] -> one a station and whole hour, the nearest from 20 minutes before to 10 after: [station, hour, kind, tmpc]."""
    a = a.copy()
    a["valid"] = pd.to_datetime(a.valid)
    a["hour"] = (a.valid + pd.Timedelta(minutes=20)).dt.floor("h")
    a["off"] = (a.valid - a.hour).dt.total_seconds().abs() / 60
    a = a[(a.valid - a.hour).dt.total_seconds() <= 600]
    a = a.sort_values(["station", "hour", "off", "valid"], kind="stable").drop_duplicates(["station", "hour"])
    a["kind"] = [kind(w) if isinstance(w, str) else "" for w in a.wxcodes]
    return a[["station", "hour", "kind", "tmpc"]].reset_index(drop=True)


def slips(h):
    """[bool] snow at 5 C or warmer, rain at -2 C or colder."""
    return ((h.kind == "snow") & (h.tmpc >= 5)) | ((h.kind == "rain") & (h.tmpc <= -2))


def crossing(height, temp):
    """The highest height where a balloon's temperature passes 0 C going up. nan if it never does (frozen from the ground up, or a balloon that stopped short)."""
    ok = np.isfinite(height) & np.isfinite(temp)
    z, t = np.asarray(height, float)[ok], np.asarray(temp, float)[ok]
    o = np.argsort(z, kind="stable")
    z, t = z[o], t[o]
    i = np.flatnonzero((t[:-1] > 0) & (t[1:] <= 0))
    if not len(i):
        return np.nan
    i = i[-1]
    return z[i] + (z[i + 1] - z[i]) * t[i] / (t[i] - t[i + 1])


# ---------- pulling ----------
def fetch(url, params=None, headers=None, tries=5):
    import requests
    for k in range(tries):
        try:
            r = requests.get(url, params=params, headers=headers, timeout=120)
            if r.status_code == 404:
                return None
            if r.status_code in (200, 206):
                return r
        except requests.RequestException:
            pass
        time.sleep(2 ** k)
    raise RuntimeError(f"no answer: {url}")


def stations(d):
    rows = []
    for s in STATES:
        for f in fetch(f"{IEM}/geojson/network/{s}_ASOS.geojson").json()["features"]:
            p = f["properties"]
            if p["elevation"] is not None:
                rows.append(("airport", f["id"], s, f["geometry"]["coordinates"][1], f["geometry"]["coordinates"][0], p["elevation"]))
    rows += [("balloon", k, v[3], v[0], v[1], v[2]) for k, v in BALLOONS.items()]
    st = pd.DataFrame(rows, columns=["type", "id", "state", "lat", "lon", "elev"])
    st.to_csv(d / "stations.csv", index=False)
    print(st.groupby(["type", "state"]).size().to_string())


def obs(d):
    air, bal = [], []
    for a, b in STRETCH.values():
        z = b + dt.timedelta(days=4)
        for s in STATES:
            t = fetch(f"{IEM}/cgi-bin/request/asos.py", dict(network=f"{s}_ASOS", data=["wxcodes", "tmpc"], year1=a.year, month1=a.month, day1=a.day, year2=z.year, month2=z.month,
                      day2=z.day, tz="UTC", format="onlycomma", latlon="no", elev="no", missing="empty", report_type=[3, 4])).text
            h = on_the_hour(pd.read_csv(io.StringIO(t)))
            air.append(h[(h.kind != "")])
            print(s, a, len(h), "hours,", len(air[-1]), "with something falling", flush=True)
            time.sleep(1)
        for k in BALLOONS:
            t = fetch(f"{IEM}/cgi-bin/request/raob.py", dict(station=k, sts=f"{a}T00:00Z", ets=f"{z}T13:00Z")).text
            r = pd.read_csv(io.StringIO(t), na_values="M")
            r["time"] = pd.to_datetime(r.validUTC)
            for when, g in r.groupby("time"):
                if when.hour in (0, 12):
                    bal.append((k, when, crossing(g.height_m.values, g.tmpc.values)))
            time.sleep(1)
    pd.concat(air).to_csv(d / "airports.csv.gz", index=False)
    pd.DataFrame(bal, columns=["station", "hour", "fz"]).to_csv(d / "balloons.csv", index=False)


def url(model, run, lead):
    if model == "hrrr":
        return f"https://noaa-hrrr-bdp-pds.s3.amazonaws.com/hrrr.{run:%Y%m%d}/conus/hrrr.t00z.wrfsfcf{lead:02d}.grib2"
    if run.year == 2024:
        return f"https://noaa-rrfs-pds.s3.amazonaws.com/retro_output_final/winter/rrfs.{run:%Y%m%d}/00/rrfs.t00z.prslev.f{lead:03d}.conus.grib2"
    return f"https://noaa-rrfs-ops-pds.s3.amazonaws.com/rrfs.{run:%Y%m%d}/00/rrfs.t00z.2dfld.3km.f{lead:03d}.conus.grib2"


WANT = {"fz": ("HGT", "highest tropospheric freezing level", (0, 3, 5)), "snow": ("CSNOW", "surface", (0, 1, 36)), "rain": ("CRAIN", "surface", (0, 1, 33))}


def one_file(model, run, lead, at):
    """{fz, snow, rain: [place]} from one file, or None if NOAA has none. Headers are checked: field, run time, hour, grid."""
    import pygrib
    u = url(model, run, lead)
    idx = fetch(u + ".idx")
    if idx is None:
        return None
    lines = idx.text.splitlines()
    off = [int(x.split(":")[1]) for x in lines]
    out = {}
    for k, (var, level, code) in WANT.items():
        hit = [i for i, x in enumerate(lines) if x.split(":")[3:6] == [var, level, f"{lead} hour fcst"]]
        if not hit:
            return None
        i = hit[0]
        r = fetch(u, headers={"Range": f"bytes={off[i]}-{off[i + 1] - 1 if i + 1 < len(off) else ''}"})
        if r is None:
            return None
        m = pygrib.fromstring(r.content)
        got = (m["discipline"], m["parameterCategory"], m["parameterNumber"])
        if got != code or m.analDate != dt.datetime(run.year, run.month, run.day) or m.forecastTime != lead or m.values.shape != (1059, 1799):
            raise ValueError(f"{u}: not the record asked for: {got} {m.analDate} {m.forecastTime} {m.values.shape}")
        if at.get("rc") is None:
            at["rc"] = nearest(at["lat"], at["lon"], *m.latlons())
        out[k] = np.ma.filled(np.ma.asarray(m.values, float), np.nan)[at["rc"]]
    return out


def nearest(lat, lon, glat, glon):
    """(row, column) of the nearest cell to each place; stops if one is over 3 km off."""
    r, c = [], []
    for a, b in zip(lat, lon):
        km = 6371 * np.radians(np.hypot(glat - a, (glon - b) * np.cos(np.radians(a))))
        i = np.unravel_index(km.argmin(), km.shape)
        if km[i] > 3:
            raise ValueError(f"{a}, {b}: {km[i]:.1f} km from its cell")
        r.append(i[0]), c.append(i[1])
    return np.array(r), np.array(c)


def pull(d):
    st = pd.read_csv(d / "stations.csv")
    (d / "runs").mkdir(exist_ok=True)
    at = {"lat": st.lat.values, "lon": st.lon.values}
    jobs = [(m, r) for r in runs() for m in ("hrrr", "rrfs") if not (d / f"runs/{m}-{r}.npz").exists()]
    if jobs:
        one_file("hrrr", dt.date(2024, 1, 15), 12, at)       # works out the cells once
    t0 = time.time()

    def job(j):
        got = [one_file(*j, lead, at) for lead in LEADS]
        blank = np.full(len(st), np.nan)
        np.savez_compressed(d / f"runs/{j[0]}-{j[1]}.npz", id=np.array(st.id.astype(str).tolist()), **{k: np.array([g[k] if g else blank for g in got], "float32") for k in WANT})
        return j, sum(g is None for g in got)
    with ThreadPoolExecutor(10) as ex:
        for n, (j, gone) in enumerate(ex.map(job, jobs), 1):
            if gone or n % 20 == 0:
                print(f"{n}/{len(jobs)} {j[0]} {j[1]}: {gone} files missing, {time.time() - t0:.0f} s", flush=True)


# ---------- setting them side by side ----------
def load(d):
    """(stations, {(model, run): file}, airport hours, balloons)."""
    st = pd.read_csv(d / "stations.csv")
    air = pd.read_csv(d / "airports.csv.gz", parse_dates=["hour"], dtype={"station": str})
    bal = pd.read_csv(d / "balloons.csv", parse_dates=["hour"])
    got = {}
    for r in runs():
        for m in ("hrrr", "rrfs"):
            p = d / f"runs/{m}-{r}.npz"
            if p.exists():
                z = np.load(p)
                if list(z["id"]) != list(st.id.astype(str)):
                    raise ValueError(f"{p}: other places than stations.csv")
                got[m, r] = {k: z[k] for k in WANT}
    return st, got, air, bal


def stretch_of(run):
    return next(k for k, (a, b) in STRETCH.items() if a <= run <= b)


def block_of(run):
    """The 3-day block a run is in, counted from its stretch's first day."""
    k = stretch_of(run)
    return (run - STRETCH[k][0]).days // BLOCK


def table(st, got, truth, kinds):
    """One row per truth hour, run and lead where both models have a freezing level: truth's columns, run, lead, stretch, block, place's state and elev, and <model>_<field>."""
    sub = st[st.type == kinds].reset_index().rename(columns={"index": "col", "id": "station"})
    truth = truth.merge(sub[["station", "state", "elev", "lat", "lon", "col"]], on="station")
    have = [r for r in runs() if ("hrrr", r) in got and ("rrfs", r) in got]
    first = pd.DatetimeIndex(have)
    out = []
    for li, lead in enumerate(LEADS):
        k = first.get_indexer(truth.hour - pd.Timedelta(hours=lead))           # which run is this many hours before; -1 if none
        g = truth[k >= 0].copy()
        k = k[k >= 0]
        g["run"], g["lead"] = [have[i] for i in k], lead
        g["stretch"], g["block"] = [stretch_of(r) for r in g.run], [block_of(r) for r in g.run]
        for m in ("hrrr", "rrfs"):
            for f in WANT:
                v = np.array([got[m, r][f][li] for r in have], float)          # [run, place]
                g[f"{m}_{f}"] = v[k, g.col.values]
        out.append(g[np.isfinite(g.hrrr_fz) & np.isfinite(g.rrfs_fz)])
    return pd.concat(out, ignore_index=True)


def says_snow(fz, elev, drop):
    return elev > fz - drop


def share(t, a, b, seed=92):
    """RRFS's share of the disagreements. a, b [bool]: HRRR right, RRFS right. (share, low, high, disagreements, blocks with one)."""
    odd = (a != b).values if hasattr(a != b, "values") else a != b
    if not odd.any():
        return np.nan, np.nan, np.nan, 0, 0
    g = pd.DataFrame({"b": t.block.values[odd], "win": np.asarray(b)[odd]}).groupby("b").win.agg(["sum", "size"])
    every = max(t.block.nunique(), 1)                          # blocks with reports but no disagreement are drawn too
    win, n = np.zeros(every), np.zeros(every)
    win[:len(g)], n[:len(g)] = g["sum"], g["size"]
    i = np.random.default_rng(seed).integers(0, every, (DRAWS, every))
    w, k = win[i].sum(1), n[i].sum(1)
    lo, hi = np.percentile(w[k > 0] / k[k > 0], [2.5, 97.5])
    return win.sum() / n.sum(), lo, hi, int(n.sum()), len(g)


def feet(t, seed=92):
    """HRRR's average miss less RRFS's, feet, and its 95% range; above 0 favors RRFS."""
    x = (np.abs(t.hrrr_fz - t.fz) - np.abs(t.rrfs_fz - t.fz)) * FT
    g = pd.DataFrame({"b": t.block.values, "x": x.values}).groupby("b").x.agg(["sum", "size"])
    if not len(g):
        return np.nan, np.nan, np.nan
    i = np.random.default_rng(seed).integers(0, len(g), (DRAWS, len(g)))
    s = g["sum"].values[i].sum(1) / g["size"].values[i].sum(1)
    return x.mean(), *np.percentile(s, [2.5, 97.5])


def rights(t, drop=DROP):
    fell = (t.kind == "snow").values
    return tuple(says_snow(t[f"{m}_fz"].values, t.elev.values, drop) == fell for m in ("hrrr", "rrfs"))


def near_reports(bal, st, air, km=100):
    """[bool] did an airport within 100 km report anything falling (rain, snow, a mix, freezing, unknown) within the hour before or after the balloon's hour?"""
    ap = st[st.type == "airport"].set_index("id")
    wet = {}
    for s, h in zip(air.station, air.hour):
        wet.setdefault(h, set()).add(s)
    close = {}
    for r in st[st.type == "balloon"].itertuples():
        away = 6371 * np.radians(np.hypot(ap.lat - r.lat, (ap.lon - r.lon) * np.cos(np.radians(r.lat))))
        close[r.id] = set(ap.index[away <= km])
    hr = pd.Timedelta(hours=1)
    return np.array([any(close[s] & wet.get(h + k * hr, set()) for k in (-1, 0, 1)) for s, h in zip(bal.station, bal.hour)], bool)


def label(main, others):
    """(label, model favored, which of the others are not on its side). main: share()'s answer this fall; others: {name: (value, the value that favors neither)}."""
    s, lo, hi, n, blocks = main
    if n < 200 or blocks < 20:
        return "Too few", "", []
    if lo <= .5 <= hi:
        return "Can't tell", "", []
    side = 1 if s > .5 else -1
    off = [k + ("" if np.isfinite(v) else " (no data)") for k, (v, mid) in others.items() if not (v - mid) * side > 0]
    return ("Leans" if off else "Better"), ("RRFS" if side > 0 else "HRRR"), off


def pct(x):
    return "none" if not np.isfinite(x) else f"{100 * x:.0f}%"


def result(st, got, air, bal):
    """The whole result page."""
    p = []
    fell = air[air.kind.isin(["rain", "snow"])]
    keep = fell[~slips(fell)]
    t = table(st, got, keep, "airport")
    night, later = t[t.lead.isin(NIGHT)], t[t.lead.isin(LATER)]
    p.append(f"Airport hours with something falling: {len(air):,}; rain alone or snow alone {len(fell):,}, less {len(fell) - len(keep):,} sensor slips. Mixed, freezing, pellets or unknown: {len(air) - len(fell):,}.")
    for k in STRETCH:
        whole = [r for r in runs(k) if all((m, r) in got and np.isfinite(got[m, r]["fz"]).any(1)[:len(NIGHT)].all() for m in ("hrrr", "rrfs"))]
        p.append(f"Runs with every night-before hour from both, {k}: {len(whole)} of {len(runs(k))}.")

    def row(name, q, drop=DROP):
        a, b = rights(q, drop)
        s = share(q, a, b)
        p.append(f"| {name} | {len(q):,} | {pct(a.mean() if len(a) else np.nan)} | {pct(b.mean() if len(b) else np.nan)} | {s[3]:,} in {s[4]} | {pct(s[0])} | {pct(s[1])} to {pct(s[2])} |")
        return s
    head = ["", "| Hours | How many | HRRR right | RRFS right | They disagree (blocks) | RRFS's share | 95% range |", "|---|---|---|---|---|---|---|"]
    fall, early = night[night.stretch == "fall"], night[night.stretch == "2024"]
    p += ["", "## 1. Rain or snow, the night before"] + head
    main = row("**This fall**", fall)
    others = {f"{k} m": (row(f"This fall, snow level {k} m under", fall, k)[0], .5) for k in DROPS if k != DROP}
    others["interior"] = (row("This fall, interior", fall[~fall.state.isin(PACIFIC)])[0], .5)
    row("This fall, Pacific states", fall[fall.state.isin(PACIFIC)])
    row("This fall, UT WY CO", fall[fall.state.isin(OURS)])
    others["early 2024"] = (row("**Early 2024**", early)[0], .5)
    row("Early 2024, interior", early[~early.state.isin(PACIFIC)])
    row("Early 2024, UT WY CO", early[early.state.isin(OURS)])
    for s in STATES:
        row(f"This fall, {s}", fall[fall.state == s])
    p += ["", "Two days out"] + head
    row("This fall", later[later.stretch == "fall"]), row("Early 2024", later[later.stretch == "2024"])
    p += ["", "Which way they miss", "", "| | HRRR: rain fell, said snow | HRRR: snow fell, said rain | RRFS: rain fell, said snow | RRFS: snow fell, said rain |", "|---|---|---|---|---|"]
    for name, q in (("This fall", fall), ("Early 2024", early), ("This fall, interior", fall[~fall.state.isin(PACIFIC)])):
        a, b = rights(q)
        r = (q.kind == "rain").values
        p.append(f"| {name} | {(~a & r).sum():,} | {(~a & ~r).sum():,} | {(~b & r).sum():,} | {(~b & ~r).sum():,} |")

    b = bal[np.isfinite(bal.fz)]
    b = b[near_reports(b, st, air)]
    f = table(st, got, b, "balloon")
    f = f[f.fz > f.elev]                                      # picked by the balloon alone: picking or cutting off by a model's own level favors the colder one
    p += ["", "## 2. Freezing level against balloons, feet, when something was falling nearby", "",
          "| Balloons | How many | HRRR's average miss | RRFS's | RRFS closer by | 95% range | HRRR's lean | RRFS's lean |", "|---|---|---|---|---|---|---|---|"]

    def ft(name, q):
        g = feet(q)
        if len(q):
            e = [(q[f"{m}_fz"] - q.fz) * FT for m in ("hrrr", "rrfs")]
            p.append(f"| {name} | {len(q):,} | {e[0].abs().mean():.0f} | {e[1].abs().mean():.0f} | {g[0]:+.0f} | {g[1]:+.0f} to {g[2]:+.0f} | {e[0].mean():+.0f} | {e[1].mean():+.0f} |")
        else:
            p.append(f"| {name} | 0 | | | | | | |")
        return g
    first = f[f.lead.isin((12, 24))]
    others["freezing level"] = (ft("**This fall**", first[first.stretch == "fall"])[0], 0)
    ft("This fall, UT WY CO", first[(first.stretch == "fall") & first.state.isin(OURS)])
    ft("Early 2024", first[first.stretch == "2024"])
    second = f[f.lead.isin((36, 48))]
    ft("This fall, hours 36 and 48", second[second.stretch == "fall"]), ft("Early 2024, hours 36 and 48", second[second.stretch == "2024"])
    for k in BALLOONS:
        ft(f"This fall, {k}", first[(first.stretch == "fall") & (first.station == k)])

    p += ["", "## 3. Each model's own rain or snow flag, the night before"] + head
    dropped = {}
    for name, q in (("This fall", fall), ("Early 2024", early), ("This fall, interior", fall[~fall.state.isin(PACIFIC)])):
        both = np.logical_and.reduce([(q[f"{m}_snow"] > .5).values != (q[f"{m}_rain"] > .5).values for m in ("hrrr", "rrfs")])
        dropped[name] = int((~both).sum())
        q = q[both]
        a, c = (((q[f"{m}_snow"] > .5) == (q.kind == "snow")).values for m in ("hrrr", "rrfs"))
        s = share(q, a, c)
        p.append(f"| {name} | {len(q):,} | {pct(a.mean())} | {pct(c.mean())} | {s[3]:,} in {s[4]} | {pct(s[0])} | {pct(s[1])} to {pct(s[2])} |")
    p.append("\nHours dropped because one or both had no single flag (not split by model): " + ", ".join(f"{k} {v:,}" for k, v in dropped.items()) + ".")
    name, who, off = label(main, others)
    p.insert(0, f"**{name}{': ' + who if who else ''}**" + (f" (not on its side: {', '.join(off)})" if off else "") + "\n")
    return "\n".join(p) + "\n"


def counts(d):
    st, got, air, bal = load(d)
    fell = air[air.kind.isin(["rain", "snow"])]
    print("reports by kind:\n" + air.kind.value_counts().to_string(), "\nslips", int(slips(fell).sum()))
    print("airports that report rain or snow:", fell.station.nunique(), "\nballoons:", len(bal), "with a freezing level", int(np.isfinite(bal.fz).sum()))
    for k in STRETCH:
        for m in ("hrrr", "rrfs"):
            z = [got[m, r]["fz"] for r in runs(k) if (m, r) in got]
            print(k, m, len(z), "runs of", len(runs(k)), "; files missing", sum(int(np.isnan(x).all(1).sum()) for x in z), "; blanks elsewhere", sum(int(np.isnan(x[~np.isnan(x).all(1)]).sum()) for x in z))
        r = [r for r in runs(k) if ("hrrr", r) in got and ("rrfs", r) in got]
        t = table(st, got, fell[~slips(fell)], "airport")
        t = t[(t.stretch == k) & t.lead.isin(NIGHT)]
        print(k, "paired runs", len(r), "; rain or snow hours the night before:", len(t), t.kind.value_counts().to_dict(), "; in UT WY CO", int(t.state.isin(OURS).sum()))


def main(argv):
    cmd, d = argv[0], pathlib.Path(argv[1])
    d.mkdir(parents=True, exist_ok=True)
    if cmd in ("stations", "obs", "pull", "counts"):
        {"stations": stations, "obs": obs, "pull": pull, "counts": counts}[cmd](d)
    elif cmd == "score":
        if "--reviewed" not in argv:
            raise SystemExit("the rules and this scorer are reviewed first (PLAN section 92); then add --reviewed")
        text = result(*load(d))
        (d / "result.md").write_text(text)
        print(text)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
