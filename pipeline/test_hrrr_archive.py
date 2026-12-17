#!/usr/bin/env python3
"""Checks for hrrr_archive_fetch.py. Real NOAA .idx files (pipeline/fixtures/hrrr/) for record selection;
synthetic buckets and a fake decoder for everything else. No network, no pygrib, no pytest needed.
Run from anywhere: python3 pipeline/test_hrrr_archive.py   (exits 1 on the first failure)"""
import argparse
import contextlib
import csv
import datetime as dt
import io
import json
import math
import os
import pathlib
import subprocess
import sys
import tempfile
import types
import urllib.error

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blend_archive_fetch as bf  # noqa: E402
import hrrr_archive_fetch as h  # noqa: E402
from blend_archive_fetch import Client  # noqa: E402

FIX = HERE / "fixtures" / "hrrr"
UTC = dt.timezone.utc
POINTS = [{"code": "A", "kind": "snotel", "name": "a", "lat": 40.0, "lon": -111.0, "elev_m": 2500},
          {"code": "B", "kind": "resort", "name": "b", "lat": 43.0, "lon": -110.0, "elev_m": 3000}]


def real(name):
    return h.parse_idx((FIX / name).read_text())


# ---------------------------------------------------------------- record selection on real .idx files
def test_select_real_idx():
    run = dt.datetime(2020, 12, 15, 0)
    found, missing = h.select_records(real("hrrr_20201215_00z_f32.idx"), run, 32)
    assert missing == {} and set(found) == {"apcp", "asnow"}
    assert len(found["apcp"]) == 1 and found["apcp"][0]["n"] == 84 and found["apcp"][0]["offset"] == 65652707
    assert found["apcp"][0]["end"] == 66702790  # the next record (85, WEASD 0-32) starts at 66702791
    assert found["asnow"][0]["n"] == 65 and found["asnow"][0]["ftime"] == "0-32 hour acc fcst"
    # the hourly total 31-32 is never taken; another lead finds nothing in this file
    assert all(r["ftime"] != "31-32 hour acc fcst" for rs in found.values() for r in rs)
    f2, m2 = h.select_records(real("hrrr_20201215_00z_f32.idx"), run, 31)
    assert f2 == {} and set(m2) == {"apcp", "asnow"}
    # a file whose records name another run
    f3, m3 = h.select_records(real("hrrr_20201215_00z_f32.idx"), dt.datetime(2020, 12, 15, 12), 32)
    assert f3 == {} and "not 2020121512" in m3["apcp"]
    # 2025-26, 12z, f48: the period is written in days
    found, missing = h.select_records(real("hrrr_20260115_12z_f48.idx"), dt.datetime(2026, 1, 15, 12), 48)
    assert missing == {} and found["apcp"][0]["ftime"] == "0-2 day acc fcst" and found["apcp"][0]["n"] == 84
    assert found["asnow"][0]["n"] == 65
    # RRFS retrospective (prslev, ~1000 records), f24 written as a day
    found, missing = h.select_records(real("rrfs_retro_20240115_00z_f24.idx"), dt.datetime(2024, 1, 15, 0), 24)
    assert missing == {} and found["apcp"][0]["n"] == 763 and found["asnow"][0]["n"] == 704
    # RRFS operational (2dfld)
    found, missing = h.select_records(real("rrfs_ops_20261115_12z_f44.idx"), dt.datetime(2026, 11, 15, 12), 44)
    assert missing == {} and found["apcp"][0]["n"] == 98 and found["asnow"][0]["n"] == 36
    assert found["apcp"][0]["end"] is not None
    # terrain record
    for f, n in (("hrrr_20201215_00z_f32.idx", 63), ("rrfs_retro_20240115_00z_f24.idx", None),
                 ("rrfs_ops_20261115_12z_f44.idx", None)):
        r = h.find_hgt(real(f))
        assert r["var"] == "HGT" and r["level"] == "surface" and (n is None or r["n"] == n)


def test_file_paths_and_runs():
    run = dt.datetime(2021, 1, 15, 12)
    assert h.file_path("hrrr", run, 8) == "hrrr.20210115/conus/hrrr.t12z.wrfsfcf08.grib2"
    assert h.file_path("rrfs_retro", run, 8) == "retro_output_final/winter/rrfs.20210115/12/rrfs.t12z.prslev.f008.conus.grib2"
    assert h.file_path("rrfs_ops", run, 44) == "rrfs.20210115/12/rrfs.t12z.2dfld.3km.f044.conus.grib2"
    runs = h.season_runs("hrrr", "2020-21")
    assert runs[0] == dt.datetime(2020, 12, 2, 12) and runs[-1] == dt.datetime(2021, 4, 30, 12)
    assert len(runs) == 2 * 150 - 1
    assert len(h.season_runs("hrrr", "2023-24")) == 2 * 182  # leap year
    r = h.season_runs("rrfs_retro", "2023-24")
    assert r[0] == dt.datetime(2024, 1, 8, 0) and r[-1] == dt.datetime(2024, 2, 8, 12) and len(r) == 64
    r = h.season_runs("rrfs_ops", "2026-27", today=dt.date(2026, 10, 5))
    assert r[0] == dt.datetime(2026, 10, 1) and r[-1] == dt.datetime(2026, 10, 3, 12)
    assert h.parse_days("2024-01-30/2024-02-02") == {dt.date(2024, 1, 30), dt.date(2024, 1, 31),
                                                    dt.date(2024, 2, 1), dt.date(2024, 2, 2)}
    assert h.season_runs("hrrr", "2023-24", h.parse_days("2024-01-15")) == [dt.datetime(2024, 1, 15, 0),
                                                                             dt.datetime(2024, 1, 15, 12)]
    assert h.label("rrfs_ops", "2026-27") == "ops-2026-27" and h.label("hrrr", "2022-23") == "2022-23"


# ---------------------------------------------------------------- header checks
def good_header(run, lead, var):
    return {"analDate": run, "stepUnits": 1, "startStep": 0, "endStep": lead, "discipline": 0,
            "parameterCategory": 1, "parameterNumber": 8 if var == "apcp" else 29, "typeOfFirstFixedSurface": 1,
            "productDefinitionTemplateNumber": 8, "units": "kg m**-2" if var == "apcp" else "unknown"}


def test_header_checks():
    run = dt.datetime(2024, 1, 15, 0)
    for var in ("apcp", "asnow"):
        h.check_header(good_header(run, 32, var), run, 32, var)
    bad = [("analDate", dt.datetime(2024, 1, 14, 12)), ("endStep", 31), ("startStep", 31), ("stepUnits", 0),
           ("parameterNumber", 29), ("typeOfFirstFixedSurface", 103), ("productDefinitionTemplateNumber", 11),
           ("units", "kg m-2 s-1")]
    for k, v in bad:
        hd = good_header(run, 32, "apcp")
        hd[k] = v
        try:
            h.check_header(hd, run, 32, "apcp")
        except ValueError:
            continue
        raise AssertionError(f"header with {k}={v} passed")
    hd = good_header(run, 32, "asnow")
    hd["parameterNumber"] = 8
    try:
        h.check_header(hd, run, 32, "asnow")
        raise AssertionError("APCP message accepted as ASNOW")
    except ValueError:
        pass


# ---------------------------------------------------------------- nearest cell, distance, terrain
def synthetic_grid():
    import numpy as np
    la = np.round(39.0 + 0.02 * np.arange(251), 6)  # 39.00 .. 44.00
    lo = np.round(-112.0 + 0.02 * np.arange(351), 6)  # -112.00 .. -105.00
    lats, lons = np.meshgrid(la, lo, indexing="ij")
    return lats, lons + 360.0  # longitudes 0..360 as some GRIB decoders give them


def test_nearest_cells():
    lats, lons = synthetic_grid()
    cells = h.nearest_cells(lats, lons, POINTS + [{"code": "C", "lat": 40.016, "lon": -110.986}])
    a = cells["A"]
    assert (a["lat"], a["lon"], a["km"]) == (40.0, -111.0, 0.0), a
    c = cells["C"]
    assert abs(c["lat"] - 40.02) < 1e-6 and abs(c["lon"] - (-110.98)) < 1e-6, c
    assert abs(c["km"] - h.haversine_km(40.016, -110.986, 40.02, -110.98)) < 0.002
    # every other cell is farther
    best = min((h.haversine_km(40.016, -110.986, float(la), float(lo) - 360)
                for la, lo in zip(lats.ravel()[::7], lons.ravel()[::7])))
    assert c["km"] <= best + 1e-6
    # the 3x3 block round the nearest cell: nine cells, (0, 0) the nearest, each km from the point itself
    blk = {(b["dj"], b["di"]): b for b in c["block"]}
    assert len(c["block"]) == 9 and blk[(0, 0)]["j"] == c["j"] and blk[(0, 0)]["km"] == c["km"]
    for (dj, di), b in blk.items():
        assert (b["j"], b["i"]) == (c["j"] + dj, c["i"] + di)
        assert abs(b["km"] - h.haversine_km(40.016, -110.986, b["lat"], b["lon"])) < 0.002, b
        assert (dj, di) == (0, 0) or b["km"] > c["km"]
    edge = h.nearest_cells(lats, lons, [{"code": "E", "lat": 39.0, "lon": -112.0}])["E"]
    assert len(edge["block"]) == 4 and {(b["dj"], b["di"]) for b in edge["block"]} == {(0, 0), (0, 1), (1, 0), (1, 1)}
    g = h.Grid(POINTS)
    hd = {"Nx": lats.shape[1], "Ny": lats.shape[0], "latitudeOfFirstGridPointInDegrees": 39.0,
          "longitudeOfFirstGridPointInDegrees": 248.0}
    g.check(hd, lambda: (lats, lons))
    g.check(dict(hd), lambda: (_ for _ in ()).throw(AssertionError("relocated")))  # same grid: no relocation
    try:
        g.check(dict(hd, Nx=5), lambda: (lats, lons))
        raise AssertionError("grid change not caught")
    except h.GridChanged:
        pass


# ---------------------------------------------------------------- fake bucket and decoder
REC = 1000  # synthetic record size; record k starts at 1000 * k


def fake_idx(run, lead, drop=(), dup=None, stamp=None):
    s = stamp or f"{run:%Y%m%d%H}"
    per = f"0-{lead // 24} day" if lead % 24 == 0 else f"0-{lead} hour"
    lines = [("HGT", "surface", f"{lead} hour fcst"), ("ASNOW", "surface", f"{per} acc fcst"),
             ("APCP", "surface", f"{lead - 1}-{lead} hour acc fcst"), ("APCP", "surface", f"{per} acc fcst"),
             ("WEASD", "surface", f"{per} acc fcst")]
    out = []
    for name, lev, ft in lines:
        if name.lower() in drop:
            continue
        out.append((name, lev, ft))
        if dup and name.lower() == dup and ft.startswith("0-"):
            out.append((name, lev, ft))
    return "\n".join(f"{k + 1}:{REC * k}:d={s}:{n}:{lv}:{ft}:" for k, (n, lv, ft) in enumerate(out)) + "\n"


class FakeBucket:
    """Serves synthetic .idx files and messages 'kind|var|lead|copy|mode'. missing: leads whose files 404;
    no_grib: leads whose GRIB 404s (the .idx is there); drop: {lead: vars without a record}; dup: (var, mode)
    lists that var twice, mode equal | differ_bad (2nd copy fails the header) | differ_ok."""

    def __init__(self, missing=(), no_grib=(), drop=None, dup=None, bad_header=(), stamp=None):
        self.missing, self.no_grib, self.drop = set(missing), set(no_grib), drop or {}
        self.dup, self.bad_header, self.stamp, self.calls = dup, set(bad_header), stamp, []

    def __call__(self, req):
        url = req.full_url
        self.calls.append(url)
        name = url.rsplit("/", 1)[1]
        lead = int(name.split(".grib2")[0].split("f")[-1])
        cyc = int(name.split(".t")[1][:2])
        day = url.split("hrrr.")[1][:8]
        run = dt.datetime(int(day[:4]), int(day[4:6]), int(day[6:8]), cyc)
        if lead in self.missing:
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        dupvar = self.dup[0] if self.dup else None
        idx = fake_idx(run, lead, self.drop.get(lead, ()), dupvar, self.stamp)
        if url.endswith(".idx"):
            return idx.encode()
        if lead in self.no_grib:
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        start = int(req.get_header("Range").split("=")[1].split("-")[0])
        recs = h.parse_idx(idx)
        r = [x for x in recs if x["offset"] == start][0]
        first = [x for x in recs if x["var"] == r["var"] and x["ftime"] == r["ftime"]][0]
        copy = 0 if r is first else 1
        mode = self.dup[1] if self.dup and r["var"].lower() == dupvar else "single"
        if mode == "equal":
            copy = 0  # byte-identical copies
        bad = "bad" if (lead, r["var"].lower()) in self.bad_header else ""
        return f"{r['var']}|{lead}|{copy}|{mode}|{bad}".encode()


def fake_decoder(msg, run, lead, var, grid):
    kind, mlead, copy, mode, bad = msg.decode().split("|")
    assert kind == h.VARS[var][0] and int(mlead) == lead
    if bad or (copy == "1" and mode == "differ_bad"):
        raise ValueError("header check failed (fake)")
    if not grid.cells:
        grid.cells = {p["code"]: {"j": 1, "i": 2, "lat": p["lat"] + 0.01, "lon": p["lon"], "km": 1.11,
                                  "block": [{"dj": dj, "di": di, "j": 1 + dj, "i": 2 + di, "lat": p["lat"] + 0.01 + 0.03 * dj,
                                             "lon": p["lon"] + 0.03 * di, "km": 1.11 if (dj, di) == (0, 0) else 3.0}
                                            for dj, di in h.BLOCK]}
                      for p in grid.points}
        grid.key = (3, 3, 0.0, 0.0)
    extra = 0.001 if (copy == "1" and mode == "differ_ok") else 0.0
    base = lead * (1.0 if var == "apcp" else 0.01)  # run totals that grow with lead (mm, m)
    off = 0.1 if var == "apcp" else 0.0001  # neighbour (dj, di) adds (3 dj + di) x 0.1 mm
    return {p["code"]: {(dj, di): base + k + extra + off * (3 * dj + di) for dj, di in h.BLOCK}
            for k, p in enumerate(grid.points)}


def fake_hgt(msg, grid):
    assert msg.decode().startswith("HGT|")
    return {p["code"]: {(dj, di): 2600.0 + 100 * k + 10 * (3 * dj + di) for dj, di in h.BLOCK}
            for k, p in enumerate(grid.points)}


def client(bucket):
    return Client(threads=2, retries=1, opener=bucket)


RUN0 = dt.datetime(2024, 1, 15, 0)


def test_fetch_ok_and_values():
    g = h.Grid(POINTS)
    status, detail, rows, hgt, block = h.fetch_run(client(FakeBucket()), "hrrr", RUN0, g, fake_decoder,
                                            want_hgt=True, hgt_decoder=fake_hgt)
    assert status == "ok" and detail == "", (status, detail)
    assert len(rows) == len(h.HOURS[0]) * len(POINTS)
    r = [x for x in rows if x[1] == "B" and x[2] == "32"][0]
    assert r == ["2024011500", "B", "32", "2024-01-16T08Z", "33.00", "1320.0"], r  # 32+1 mm; (0.32+1) m -> mm
    assert {c: v[(0, 0)] for c, v in hgt["values"].items()} == {"A": 2600.0, "B": 2700.0}
    assert hgt["file"].endswith("wrfsfcf08.grib2")
    # the 3x3 block: nine rows per point and lead; (0, 0) equals the nearest-cell row, neighbours differ
    assert len(block) == 9 * len(rows)
    b32 = {(x[3], x[4]): x[5:] for x in block if x[1] == "B" and x[2] == "32"}
    assert len(b32) == 9 and b32[("0", "0")] == r[4:], b32
    assert b32[("1", "1")] == ["33.40", "1320.4"] and b32[("-1", "0")] == ["32.70", "1319.7"], b32
    rows12 = h.fetch_run(client(FakeBucket()), "hrrr", dt.datetime(2024, 1, 15, 12), h.Grid(POINTS), fake_decoder)[2]
    assert sorted({int(x[2]) for x in rows12}) == list(h.HOURS[12])


def test_missing_file_record_grib():
    st, det, rows, _, _ = h.fetch_run(client(FakeBucket(missing={8})), "hrrr", RUN0, h.Grid(POINTS), fake_decoder)
    assert st == "partial" and "f08 file missing" in det and not [x for x in rows if x[2] == "8"]
    assert len(rows) == (len(h.HOURS[0]) - 1) * len(POINTS)
    st, det, rows, _, _ = h.fetch_run(client(FakeBucket(drop={32: ("asnow",)})), "hrrr", RUN0, h.Grid(POINTS),
                                   fake_decoder)
    assert st == "partial" and "f32 asnow: no ASNOW 0-32 h record" in det, det
    r32 = [x for x in rows if x[2] == "32"]
    assert r32 and all(x[5] == "" and x[4] != "" for x in r32)  # empty, never zero
    st, det, rows, _, _ = h.fetch_run(client(FakeBucket(no_grib={24})), "hrrr", RUN0, h.Grid(POINTS), fake_decoder)
    assert st == "partial" and "f24 apcp: GRIB file missing" in det and not [x for x in rows if x[2] == "24"]
    st, det, rows, _, _ = h.fetch_run(client(FakeBucket(missing=set(h.HOURS[0]))), "hrrr", RUN0, h.Grid(POINTS),
                                   fake_decoder)
    assert st == "gap" and rows == [] and det.count("file missing") == len(h.HOURS[0])
    st, det, rows, _, _ = h.fetch_run(client(FakeBucket(stamp="2024011412")), "hrrr", RUN0, h.Grid(POINTS),
                                   fake_decoder)
    assert st == "gap" and "names run 2024011412" in det
    st, det, rows, _, _ = h.fetch_run(client(FakeBucket(bad_header={(11, "apcp")})), "hrrr", RUN0, h.Grid(POINTS),
                                   fake_decoder)
    assert st == "partial" and "f11 apcp: header check failed" in det
    assert all(x[4] == "" and x[5] != "" for x in rows if x[2] == "11")


def test_duplicates():
    st, det, rows, _, _ = h.fetch_run(client(FakeBucket(dup=("apcp", "equal"))), "hrrr", RUN0, h.Grid(POINTS),
                                   fake_decoder)
    assert st == "ok" and "rule=identical" in det and "f08 apcp" in det, det
    st, det, rows, _, _ = h.fetch_run(client(FakeBucket(dup=("asnow", "differ_bad"))), "hrrr", RUN0,
                                   h.Grid(POINTS), fake_decoder)
    assert st == "ok" and "rule=header" in det, det
    st, det, rows, _, _ = h.fetch_run(client(FakeBucket(dup=("apcp", "differ_ok"))), "hrrr", RUN0, h.Grid(POINTS),
                                   fake_decoder)
    assert st == "partial" and "duplicate records unresolved" in det
    assert all(x[4] == "" for x in rows), "an unresolved duplicate must leave the cell empty"


# ---------------------------------------------------------------- windows
def test_windows():
    S = dt.date(2024, 1, 15)
    assert h.obs_end(S, "snotel") == dt.datetime(2024, 1, 16, 8, tzinfo=UTC)
    assert h.obs_end(S, "collins") == dt.datetime(2024, 1, 16, 11, tzinfo=UTC)
    assert h.obs_end(S, "resort") == dt.datetime(2024, 1, 15, 12, tzinfo=UTC)
    assert h.obs_end(dt.date(2024, 3, 9), "resort").hour == 12 and h.obs_end(dt.date(2024, 3, 10), "resort").hour == 11
    assert h.obs_end(dt.date(2024, 11, 2), "resort").hour == 11 and h.obs_end(dt.date(2024, 11, 3), "resort").hour == 12
    want = {  # (clock, kind): (run, start, end), for day S
        ("snotel", "short"): (dt.datetime(2024, 1, 15, 0), 8, 32),
        ("snotel", "long"): (dt.datetime(2024, 1, 14, 12), 20, 44),
        ("collins", "short"): (dt.datetime(2024, 1, 15, 0), 11, 35),
        ("collins", "long"): (dt.datetime(2024, 1, 14, 12), 23, 47),
        ("resort", "short"): (dt.datetime(2024, 1, 14, 0), 12, 36),
        ("resort", "long"): (dt.datetime(2024, 1, 13, 12), 24, 48),
    }
    for (clock, kind), w in want.items():
        e = h.obs_end(S, clock)
        got = h.forecast_window(e, kind)
        assert got == w, (clock, kind, got)
        run, a, b = got
        assert b - a == 24 and run + dt.timedelta(hours=b) == e.replace(tzinfo=None)
    # every window on every day of a season, both clocks, is buildable from the stored leads alone
    d = dt.date(2023, 11, 1)
    while d <= dt.date(2024, 4, 30):
        for clock in ("snotel", "collins", "resort"):
            for kind in ("short", "long"):
                run, a, b = h.forecast_window(h.obs_end(d, clock), kind)
                assert b in h.HOURS[run.hour] and (a == 0 or a in h.HOURS[run.hour]), (d, clock, kind)
        d += dt.timedelta(days=1)
    try:
        h.forecast_window(dt.datetime(2024, 1, 16, 6, tzinfo=UTC), "short")
        raise AssertionError("a 06Z window was accepted")
    except ValueError:
        pass


def test_first24_window():
    """first24 = the 12z run of the day before E, f00 to f(12 + hE): from stored hours on every day of a
    season, standard and daylight time; wholly inside the run's first 24 h; a full 24 h only at the resort
    clock in standard time (23 h at Collins and the resort clock in daylight time, 20 h at SNOTEL)."""
    M = dt.date(2024, 1, 15)
    assert h.forecast_window(h.obs_end(M, "resort"), "first24") == (dt.datetime(2024, 1, 14, 12), 0, 24)
    assert h.forecast_window(h.obs_end(dt.date(2024, 3, 20), "resort"), "first24") == (dt.datetime(2024, 3, 19, 12), 0, 23)
    assert h.forecast_window(h.obs_end(M, "snotel"), "first24") == (dt.datetime(2024, 1, 15, 12), 0, 20)
    assert h.forecast_window(h.obs_end(M, "collins"), "first24") == (dt.datetime(2024, 1, 15, 12), 0, 23)
    seen = {}
    for season in (2023, 2024):  # Nov 1 to Apr 30, both changeovers, a leap day
        d = dt.date(season, 11, 1)
        while d <= dt.date(season + 1, 4, 30):
            for clock in ("snotel", "collins", "resort"):
                e = h.obs_end(d, clock)
                run, a, b = h.forecast_window(e, "first24")
                assert run.hour == 12 and a == 0 and b in h.HOURS[12] and b <= 24, (d, clock, b)
                assert run + dt.timedelta(hours=b) == e.replace(tzinfo=None)
                seen.setdefault((clock, h.is_mdt(d)), set()).add(b)
                s_run = h.forecast_window(e, "short")[0]
                l_run = h.forecast_window(e, "long")[0]
                assert run - s_run == dt.timedelta(hours=12) and s_run - l_run == dt.timedelta(hours=12)
            d += dt.timedelta(days=1)
    assert seen == {("snotel", False): {20}, ("snotel", True): {20}, ("collins", False): {23}, ("collins", True): {23},
                    ("resort", False): {24}, ("resort", True): {23}}, seen
    # inside-24 counts in the header: short 24 - hE, long 12 - hE
    for clock, he in (("snotel", 8), ("collins", 11), ("resort", 12)):
        _, a, b = h.forecast_window(h.obs_end(M, clock), "short")
        assert max(0, min(b, 24) - a) == 24 - he
        _, a, b = h.forecast_window(h.obs_end(M, clock), "long")
        assert max(0, min(b, 24) - a) == 12 - he


def test_window_arithmetic():
    _, _, rows, _, _ = h.fetch_run(client(FakeBucket()), "hrrr", RUN0, h.Grid(POINTS), fake_decoder)
    _, _, rows12, _, _ = h.fetch_run(client(FakeBucket()), "hrrr", dt.datetime(2024, 1, 14, 12), h.Grid(POINTS),
                                  fake_decoder)
    text = ",".join(h.COLUMNS) + "\n" + "\n".join(",".join(r) for r in rows + rows12) + "\n"
    T = h.load_totals(text)
    # fake run totals are lead + k mm (k = point index), so any 24 h window is 24 mm at every point
    for clock in ("snotel", "collins"):
        for kind in ("short", "long"):
            run, a, b = h.forecast_window(h.obs_end(dt.date(2024, 1, 15), clock), kind)
            for p in ("A", "B"):
                assert abs(h.window_total(T, f"{run:%Y%m%d%H}", p, "apcp", a, b) - 24.0) < 1e-9
                assert abs(h.window_total(T, f"{run:%Y%m%d%H}", p, "asnow", a, b) - 240.0) < 1e-6
    # resort clock (12Z) from the stored 12z run of Jan 14: leads 24 to 48 = Jan 15 12Z to Jan 16 12Z
    assert abs(h.window_total(T, "2024011412", "B", "apcp", 24, 48) - 24.0) < 1e-9
    assert abs(h.window_total(T, "2024011500", "A", "apcp", 0, 24) - 24.0) < 1e-9  # T(0) = 0
    assert h.window_total(T, "2024011500", "A", "apcp", 9, 33) is None  # not stored -> no window
    T[("2024011500", "A", 32)]["apcp"] = ""
    assert h.window_total(T, "2024011500", "A", "apcp", 8, 32) is None  # a gap -> no window, never zero
    T[("2024011500", "A", 32)]["apcp"] = "7.95"  # f08 holds 8.00: a fall within the packing tolerance
    assert h.window_total(T, "2024011500", "A", "apcp", 8, 32) == 0.0
    T[("2024011500", "A", 32)]["asnow"] = str(float(T[("2024011500", "A", 8)]["asnow"]) - 0.4)
    assert h.window_total(T, "2024011500", "A", "asnow", 8, 32) == 0.0
    T[("2024011500", "A", 32)]["asnow"] = str(float(T[("2024011500", "A", 8)]["asnow"]) - 0.6)
    try:
        h.window_total(T, "2024011500", "A", "asnow", 8, 32)
        raise AssertionError("a model snow total falling past the tolerance was accepted")
    except ValueError:
        pass
    T[("2024011500", "A", 32)]["apcp"] = "7.85"
    try:
        h.window_total(T, "2024011500", "A", "apcp", 8, 32)
        raise AssertionError("a falling run total was accepted")
    except ValueError:
        pass


# ---------------------------------------------------------------- resume and files
def args(tmp, points, days, **kw):
    a = dict(source="hrrr", season="2023-24", days=days, data=tmp, points=points, threads=2, batch_runs=50,
             max_minutes=10, run_id="t", publish=False)
    return argparse.Namespace(**{**a, **kw})


def test_resume_and_points_file():
    with tempfile.TemporaryDirectory() as tmp:
        pts = pathlib.Path(tmp) / "points.json"
        pts.write_text(json.dumps({"points": POINTS}))
        b1 = FakeBucket(missing={8})
        store = h.cmd_fetch(args(tmp, pts, "2024-01-15/2024-01-16"), client(b1), fake_decoder, fake_hgt)
        assert len(store.rows) == 4 and len(b1.calls) > 0
        assert store.logrows["2024011500"]["status"] == "partial"
        pf = (pathlib.Path(tmp) / "hrrr" / "points-2023-24.csv").read_text().splitlines()
        assert pf[0].startswith("# hrrr nearest cells and 3x3 blocks; grid=")
        hdr = pf[1].split(",")
        assert hdr == h.POINT_COLUMNS and len(pf) == 2 + 9 * len(POINTS)
        prow = {(r["point"], r["dj"], r["di"]): r for r in (dict(zip(hdr, x.split(","))) for x in pf[2:])}
        a = prow[("A", "0", "0")]
        assert a["km"] == "1.110" and a["model_hgt_m"] == "2600.0" and a["cell_j"] == "1" and a["cell_i"] == "2"
        assert a["hgt_minus_elev_m"] == "100.0"  # 2600 model - 2500 point
        assert prow[("B", "0", "0")]["hgt_minus_elev_m"] == "-300.0"  # 2700 - 3000
        n = prow[("A", "1", "-1")]
        assert (n["cell_j"], n["cell_i"], n["km"], n["model_hgt_m"]) == ("2", "1", "3.000", "2620.0"), n
        assert (pathlib.Path(tmp) / "hrrr" / "2023-24-block.csv").exists()
        # rerun: nothing is fetched again, the partial run included (its gap is final)
        b2 = FakeBucket()
        store2 = h.cmd_fetch(args(tmp, pts, "2024-01-15/2024-01-16"), client(b2), fake_decoder, fake_hgt)
        assert b2.calls == [] and len(store2.rows) == 4
        # a wider range fetches only the new runs, and does not re-read the terrain
        b3 = FakeBucket(missing=set(h.HOURS[0]) | set(h.HOURS[12]))
        store3 = h.cmd_fetch(args(tmp, pts, "2024-01-15/2024-01-17"), client(b3), fake_decoder, fake_hgt)
        assert {u.split("/")[-1][:12] for u in b3.calls} == {"hrrr.t00z.wr", "hrrr.t12z.wr"}
        assert all("20240117" in u for u in b3.calls)
        assert store3.logrows["2024011700"]["status"] == "gap" and "2024011700" not in store3.rows
        b4 = FakeBucket()
        h.cmd_fetch(args(tmp, pts, "2024-01-15/2024-01-17"), client(b4), fake_decoder, fake_hgt)
        assert b4.calls == [], "a logged gap must not be fetched again"
        # the CSV round-trips into window totals
        T = h.load_totals((pathlib.Path(tmp) / "hrrr" / "2023-24.csv").read_text())
        assert abs(h.window_total(T, "2024011512", "B", "apcp", 20, 44) - 24.0) < 1e-9
        assert h.window_total(T, "2024011500", "B", "apcp", 8, 32) is None  # f08 was missing
        # a resumed fetch reads the cells back from the points file, block included
        _, cells, have, own = h.read_points_file(pathlib.Path(tmp) / "hrrr" / "points-2023-24.csv")
        assert have and len(cells["A"]["block"]) == 9 and (cells["A"]["j"], cells["A"]["i"]) == (1, 2)
        assert own["B"] == (43.0, -110.0, 3000.0)
        # a points file for other points stops the fetch
        pts.write_text(json.dumps({"points": POINTS[:1]}))
        try:
            h.cmd_fetch(args(tmp, pts, "2024-01-18"), client(FakeBucket()), fake_decoder, fake_hgt)
            raise AssertionError("points change not caught")
        except SystemExit:
            pass


def test_18z_cycles():
    """18z runs (Dec 17 2026): leads 6+hE and 30+hE for every clock end hour, hrrr only, their own label."""
    assert h.HOURS[18] == (14, 17, 18, 38, 41, 42) and h.HOURS[0] == (8, 11, 12, 24, 32, 35, 36, 48)
    for he in (8, 11, 12):
        assert 6 + he in h.HOURS[18] and 30 + he in h.HOURS[18]
    assert h.CYCLES == (0, 12) and h.parse_cycles("", "hrrr") == (0, 12) and h.parse_cycles("00,12", "rrfs_ops") == (0, 12)
    assert h.parse_cycles("18", "hrrr") == (18,)
    for spec, src in (("18", "rrfs_retro"), ("18", "rrfs_ops"), ("06", "hrrr"), ("0,12,18", "hrrr"), ("12", "hrrr")):
        try:
            h.parse_cycles(spec, src)
            raise AssertionError(f"cycles {spec} accepted for {src}")
        except ValueError:
            pass
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            h.main(["fetch", "--source", "rrfs_retro", "--season", "2023-24", "--cycles", "18", "--data", "x",
                    "--points", "y"])
            raise AssertionError("--cycles 18 accepted for rrfs_retro")
        except SystemExit as e:
            assert e.code == 2
    r = h.season_runs("hrrr", "2020-21", cycles=(18,))
    assert r[0] == dt.datetime(2020, 12, 2, 18) and r[-1] == dt.datetime(2021, 4, 30, 18) and len(r) == 150
    assert len(h.season_runs("hrrr", "2023-24", cycles=(18,))) == 182
    assert h.season_runs("hrrr", "2023-24", h.parse_days("2024-01-15"), cycles=(18,)) == [dt.datetime(2024, 1, 15, 18)]
    assert h.season_runs("hrrr", "2020-21") == h.season_runs("hrrr", "2020-21", cycles=(0, 12))  # default unchanged
    assert h.label("hrrr", "2023-24", (18,)) == "2023-24-18z" and h.label("hrrr", "2023-24", (0, 12)) == "2023-24"
    assert h.file_path("hrrr", dt.datetime(2024, 1, 15, 18), 42) == "hrrr.20240115/conus/hrrr.t18z.wrfsfcf42.grib2"
    # no window is defined on an 18z run (a scorer definition, reviewed before any 18z value is read)
    for clock in ("snotel", "collins", "resort"):
        for kind in ("short", "long", "first24"):
            for d in (dt.date(2024, 1, 15), dt.date(2024, 4, 1)):
                assert h.forecast_window(h.obs_end(d, clock), kind)[0].hour in (0, 12)


def test_18z_stored_apart():
    """An 18z pull writes only its own <season>-18z files; the season's 00z/12z files stay byte-identical, and
    neither pull re-fetches or reads the other's runs."""
    with tempfile.TemporaryDirectory() as tmp:
        pts = pathlib.Path(tmp) / "points.json"
        pts.write_text(json.dumps({"points": POINTS}))
        days = "2024-01-15/2024-01-16"
        h.cmd_fetch(args(tmp, pts, days), client(FakeBucket()), fake_decoder, fake_hgt)
        d = pathlib.Path(tmp) / "hrrr"
        before = {p.name: p.read_bytes() for p in d.iterdir()}
        assert set(before) == {"2023-24.csv", "2023-24-block.csv", "2023-24-log.csv", "2023-24-stats.json",
                               "points-2023-24.csv"}
        b = FakeBucket(missing={41})
        store = h.cmd_fetch(args(tmp, pts, days, cycles="18"), client(b), fake_decoder, fake_hgt)
        assert store.label == "2023-24-18z" and sorted(store.rows) == ["2024011518", "2024011618"]
        assert all(".t18z." in u for u in b.calls)
        assert {int(u.split("wrfsfcf")[1][:2]) for u in b.calls} == set(h.HOURS[18])
        assert {p.name: p.read_bytes() for p in d.iterdir() if p.name in before} == before
        assert set(p.name for p in d.iterdir()) - set(before) == {
            "2023-24-18z.csv", "2023-24-18z-block.csv", "2023-24-18z-log.csv", "2023-24-18z-stats.json",
            "points-2023-24-18z.csv"}
        rows = list(csv.DictReader(io.StringIO((d / "2023-24-18z.csv").read_text())))
        assert {r["lead_h"] for r in rows} == {"14", "17", "18", "38", "42"}  # f41 missing: a logged gap, no zero
        r = [x for x in rows if x["run_utc"] == "2024011518" and x["point"] == "B" and x["lead_h"] == "14"][0]
        assert r["valid_utc"] == "2024-01-16T08Z" and r["apcp_mm"] == "15.00", r
        assert store.logrows["2024011518"]["status"] == "partial" and "f41 file missing" in store.logrows["2024011518"]["detail"]
        # 18z cells agree with the season's own points file (same grid, same cells and terrain)
        assert h.read_points_file(d / "points-2023-24-18z.csv")[1] == h.read_points_file(d / "points-2023-24.csv")[1]
        # reruns of either fetch nothing; a wider 00z/12z range fetches no 18z file
        b2, b3 = FakeBucket(), FakeBucket()
        h.cmd_fetch(args(tmp, pts, days, cycles="18"), client(b2), fake_decoder, fake_hgt)
        h.cmd_fetch(args(tmp, pts, days), client(b3), fake_decoder, fake_hgt)
        assert b2.calls == [] and b3.calls == []
        b4 = FakeBucket()
        h.cmd_fetch(args(tmp, pts, "2024-01-15/2024-01-17"), client(b4), fake_decoder, fake_hgt)
        assert b4.calls and not any(".t18z." in u for u in b4.calls)


def test_eve_leads():
    """Eve leads (Dec 17 2026): each earlier run's total at 18Z of M-1, hrrr 00z/12z only, their own label."""
    assert h.LEAD_SETS["eve"] == {0: (18,), 12: (6, 30)}
    for he in (11, 12):   # the earlier runs' leads at 18Z of M-1 for a resort morning M ending at hE
        m = dt.datetime(2024, 1, 15, he)
        for kind in ("short", "long", "first24"):
            run = h.forecast_window(m.replace(tzinfo=UTC), kind)[0]
            lead = int((dt.datetime(2024, 1, 14, 18) - run).total_seconds() // 3600)
            assert lead in h.LEAD_SETS["eve"][run.hour], (kind, lead)
    for c in (0, 12):     # disjoint from the stored leads, so a loader can merge the two files without a clash
        assert not set(h.LEAD_SETS["eve"][c]) & set(h.HOURS[c])
    assert h.parse_leads("", "rrfs_ops") == "" and h.parse_leads("eve", "hrrr") == "eve"
    for spec, src, cyc in (("eve", "rrfs_retro", h.CYCLES), ("eve", "rrfs_ops", h.CYCLES), ("eve", "hrrr", (18,)),
                           ("all", "hrrr", h.CYCLES)):
        try:
            h.parse_leads(spec, src, cyc)
            raise AssertionError(f"leads {spec} accepted for {src} {cyc}")
        except ValueError:
            pass
    with contextlib.redirect_stderr(io.StringIO()):
        for extra in (["--source", "rrfs_ops", "--leads", "eve"], ["--source", "hrrr", "--leads", "eve", "--cycles", "18"]):
            try:
                h.main(["fetch", "--season", "2023-24", "--data", "x", "--points", "y"] + extra)
                raise AssertionError(f"accepted {extra}")
            except SystemExit as e:
                assert e.code == 2
    assert h.label("hrrr", "2023-24", h.CYCLES, "eve") == "2023-24-eve" and h.label("hrrr", "2023-24") == "2023-24"
    assert h.run_leads(dt.datetime(2024, 1, 15, 12), "eve") == (6, 30) and h.run_leads(RUN0) == h.HOURS[0]


def test_eve_stored_apart():
    """An eve pull reads only the eve leads and writes only <season>-eve files; the season's files stay
    byte-identical and keep their runs; reruns fetch nothing."""
    with tempfile.TemporaryDirectory() as tmp:
        pts = pathlib.Path(tmp) / "points.json"
        pts.write_text(json.dumps({"points": POINTS}))
        days = "2024-01-15/2024-01-16"
        h.cmd_fetch(args(tmp, pts, days), client(FakeBucket()), fake_decoder, fake_hgt)
        d = pathlib.Path(tmp) / "hrrr"
        before = {p.name: p.read_bytes() for p in d.iterdir()}
        b = FakeBucket()
        store = h.cmd_fetch(args(tmp, pts, days, leads="eve"), client(b), fake_decoder, fake_hgt)
        assert store.label == "2023-24-eve" and sorted(store.rows) == ["2024011500", "2024011512", "2024011600",
                                                                       "2024011612"]
        assert {(u.split(".t")[1][:2], int(u.split("wrfsfcf")[1][:2])) for u in b.calls} == {("00", 18), ("12", 6),
                                                                                             ("12", 30)}
        assert {p.name: p.read_bytes() for p in d.iterdir() if p.name in before} == before
        assert set(p.name for p in d.iterdir()) - set(before) == {
            "2023-24-eve.csv", "2023-24-eve-block.csv", "2023-24-eve-log.csv", "2023-24-eve-stats.json",
            "points-2023-24-eve.csv"}
        rows = list(csv.DictReader(io.StringIO((d / "2023-24-eve.csv").read_text())))
        assert {(r["run_utc"][-2:], r["lead_h"]) for r in rows} == {("00", "18"), ("12", "6"), ("12", "30")}
        assert all(r["valid_utc"].endswith("T18Z") for r in rows if r["lead_h"] in ("18", "6", "30"))
        b2, b3 = FakeBucket(), FakeBucket()
        h.cmd_fetch(args(tmp, pts, days, leads="eve"), client(b2), fake_decoder, fake_hgt)
        h.cmd_fetch(args(tmp, pts, days), client(b3), fake_decoder, fake_hgt)
        assert b2.calls == [] and b3.calls == []


def test_grid_change_not_stored():
    with tempfile.TemporaryDirectory() as tmp:
        pts = pathlib.Path(tmp) / "points.json"
        pts.write_text(json.dumps({"points": POINTS}))
        h.cmd_fetch(args(tmp, pts, "2024-01-15"), client(FakeBucket()), fake_decoder, fake_hgt)

        def moved(msg, run, lead, var, grid):
            raise h.GridChanged("grid moved")
        try:
            h.cmd_fetch(args(tmp, pts, "2024-01-15/2024-01-16"), client(FakeBucket()), moved, fake_hgt)
            raise AssertionError("a run lost to a grid change must end the job non-zero")
        except SystemExit as e:
            assert "2 runs unfinished" in str(e), e
        store = h.Store(tmp, "hrrr", "2023-24")
        assert "2024011600" not in store.rows and store.logrows["2024011600"]["status"] == "unfinished"
        assert "GridChanged" in store.logrows["2024011600"]["detail"]


def test_points_file_repo():
    """research/hrrr_points.json: every backtest SNOTEL gauge, the Collins stake, ten resorts, each sourced."""
    pts = json.loads((HERE.parent / "research" / "hrrr_points.json").read_text())["points"]
    codes = [p["code"] for p in pts]
    assert len(codes) == len(set(codes)) == 23
    obs = json.loads((HERE / "obs.json").read_text())
    triplets = {s["triplet"] for site in obs["sites"] for s in site["stations"]}
    assert {p["code"] for p in pts if p["kind"] == "snotel"} == triplets
    assert [p["code"] for p in pts if p["kind"] == "stake"] == ["CLN-STAKE"]
    resorts = [p for p in pts if p["kind"] == "resort"]
    assert len(resorts) == 11 and len({p["name"].split(" (")[0] for p in resorts}) == 10
    assert all(p.get("point_src") and p.get("elev_src") for p in resorts)
    # Snowmass at both points (DECISIONS.md, Dec 16): flow.json's site point and the Utah plume's point
    flow = {s["code"]: s for s in json.loads((HERE / "flow.json").read_text())["sites"]}
    plume = json.loads((HERE / "plumes.json").read_text())["rrfs_plume_points"]["SMASS"]
    by = {p["code"]: p for p in pts}
    assert [by["R-SNOWMASS"]["lat"], by["R-SNOWMASS"]["lon"]] == [flow["SMASS"]["lat"], flow["SMASS"]["lon"]]
    assert [by["R-SNOWMASS-PLUME"]["lat"], by["R-SNOWMASS-PLUME"]["lon"]] == plume
    for p in resorts:
        if p["point_src"].startswith("pipeline/plumes.json"):
            assert p["code"] == "R-SNOWMASS-PLUME"
        elif not p["point_src"].startswith("pipeline/flow.json"):
            assert p["point_src"].startswith("OSM way") and p["summit_ft"] > p["base_ft"] and p["summit_base_src"]
    for p in pts:
        assert 38 < p["lat"] < 45 and -112 < p["lon"] < -105 and 2000 < p["elev_m"] < 4000, p


@contextlib.contextmanager
def no_sleep():
    """Client retries and publish back off with time.sleep; tests do not wait."""
    real = bf.time
    bf.time = types.SimpleNamespace(sleep=lambda *_: None, time=real.time)
    try:
        yield
    finally:
        bf.time = real


def test_moved_point_stops():
    """A point whose coordinates or height change under the same code is not read at its old cell: the fetch
    stops naming it, against this label's points file and any other label's in the same directory."""
    with tempfile.TemporaryDirectory() as tmp:
        pts = pathlib.Path(tmp) / "points.json"
        pts.write_text(json.dumps({"points": POINTS}))
        h.cmd_fetch(args(tmp, pts, "2024-01-15"), client(FakeBucket()), fake_decoder, fake_hgt)
        for field, val in (("lat", 43.01), ("lon", -110.02), ("elev_m", 3050)):
            moved = [dict(p) for p in POINTS]
            moved[1][field] = val
            pts.write_text(json.dumps({"points": moved}))
            for days, season in (("2024-01-16", "2023-24"), ("2023-01-16", "2022-23")):  # same label, another label
                b = FakeBucket()
                try:
                    h.cmd_fetch(args(tmp, pts, days, season=season), client(b), fake_decoder, fake_hgt)
                    raise AssertionError(f"{field} change of B not caught ({season})")
                except SystemExit as e:
                    assert "B in points-2023-24.csv" in str(e) and "A in" not in str(e), e
                assert b.calls == [], "nothing may be fetched for a moved point"
        pts.write_text(json.dumps({"points": POINTS}))  # restored: resumes
        h.cmd_fetch(args(tmp, pts, "2024-01-16"), client(FakeBucket()), fake_decoder, fake_hgt)


class FlakyBucket(FakeBucket):
    """A FakeBucket whose requests for the given runs (YYYYMMDDHH) fail with a network error."""

    def __init__(self, fail_runs=(), **kw):
        super().__init__(**kw)
        self.fail_runs = set(fail_runs)

    def __call__(self, req):
        url = req.full_url
        name = url.rsplit("/", 1)[1]
        stamp = url.split("hrrr.")[1][:8] + name.split(".t")[1][:2]
        if stamp in self.fail_runs:
            self.calls.append(url)
            raise urllib.error.URLError("connection reset (fake)")
        return super().__call__(req)


def test_unfinished_runs_logged():
    with tempfile.TemporaryDirectory() as tmp, no_sleep():
        pts = pathlib.Path(tmp) / "points.json"
        pts.write_text(json.dumps({"points": POINTS}))
        summary = pathlib.Path(tmp) / "summary.md"
        os.environ["GITHUB_STEP_SUMMARY"] = str(summary)
        try:
            # 2 of 8 runs lost to network errors: logged unfinished, counted, the job exits non-zero
            bad = {"2024011600", "2024011712"}
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                try:
                    h.cmd_fetch(args(tmp, pts, "2024-01-15/2024-01-18"), client(FlakyBucket(bad)), fake_decoder,
                                fake_hgt)
                    raise AssertionError("runs lost to network errors must end the job non-zero")
                except SystemExit as e:
                    assert "2 runs unfinished" in str(e), e
            st = h.Store(tmp, "hrrr", "2023-24")
            assert len(st.rows) == 6 and bad.isdisjoint(st.rows)
            assert {k for k, r in st.logrows.items() if r["status"] == "unfinished"} == bad
            assert all("URLError" in st.logrows[k]["detail"] or "connection reset" in st.logrows[k]["detail"] for k in bad)
            assert json.loads(st.stats_path.read_text())["unfinished_runs"] == 2
            assert "left 2 unfinished (2 lost to errors or a stop, 0 cut by the time budget)" in summary.read_text()
            assert not bad & st.done(), "an unfinished run is not settled"
            # a rerun fetches exactly those two, clears them, exits 0
            b = FakeBucket()
            st = h.cmd_fetch(args(tmp, pts, "2024-01-15/2024-01-18"), client(b), fake_decoder, fake_hgt)
            assert {u.split("hrrr.")[1][:8] + u.rsplit("/", 1)[1].split(".t")[1][:2] for u in b.calls} == bad
            assert len(st.rows) == 8 and not [r for r in st.logrows.values() if r["status"] == "unfinished"]
            # the time budget: runs not reached are logged unfinished, warned about, and the job exits 0
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                st = h.cmd_fetch(args(tmp, pts, "2024-01-19/2024-01-20", max_minutes=0), client(FakeBucket()),
                                 fake_decoder, fake_hgt)
            unf = {k: r for k, r in st.logrows.items() if r["status"] == "unfinished"}
            assert len(unf) == 4 and all(r["detail"].startswith("time budget") for r in unf.values())
            assert "::warning::time budget reached: 4 runs unfinished" in out.getvalue()
            # five failures in a row stop the job; the runs after them are logged as not reached
            fail = {f"202401{d}{c}" for d in (21, 22, 23) for c in ("00", "12")}
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    h.cmd_fetch(args(tmp, pts, "2024-01-21/2024-01-24"), client(FlakyBucket(fail)), fake_decoder,
                                fake_hgt)
                    raise AssertionError("a stopped job must exit non-zero")
                except SystemExit as e:
                    assert "stopped after 5 runs failed in a row" in str(e), e
            st = h.Store(tmp, "hrrr", "2023-24")
            for k in ("2024012312", "2024012400", "2024012412"):
                assert st.logrows[k]["status"] == "unfinished" and st.logrows[k]["detail"].startswith("not reached"), k
        finally:
            os.environ.pop("GITHUB_STEP_SUMMARY", None)


def git(cwd, *a):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout


def test_parallel_seasons_publish():
    """Two season jobs check out research-data before either publishes, then both publish (the full pull,
    two at a time, in any order): both succeed with the repo's own publish, and nothing is shared between them."""
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    old = {k: os.environ.get(k) for k in env}
    os.environ.update(env)
    try:
        with tempfile.TemporaryDirectory() as tmp, no_sleep():
            t = pathlib.Path(tmp)
            git(tmp, "init", "-q", "--bare", "remote.git")
            git(tmp, "init", "-q", "seed")
            (t / "seed" / "README.md").write_text("research data\n")
            git(t / "seed", "add", "README.md")
            git(t / "seed", "commit", "-q", "-m", "seed")
            git(t / "seed", "push", "-q", str(t / "remote.git"), "HEAD:research-data")
            for job in ("j1", "j2"):
                git(tmp, "clone", "-q", "-b", "research-data", str(t / "remote.git"), job)
            pts = t / "points.json"
            pts.write_text(json.dumps({"points": POINTS}))
            jobs = (("j1", "2022-23", "2023-01-15/2023-01-16"), ("j2", "2023-24", "2024-01-15/2024-01-16"))
            for job, season, days in jobs:
                a = args(str(t / job), pts, days, season=season, publish=True, batch_runs=1)
                with contextlib.redirect_stdout(io.StringIO()):
                    h.cmd_fetch(a, client(FakeBucket()), fake_decoder, fake_hgt)
            git(tmp, "clone", "-q", "-b", "research-data", str(t / "remote.git"), "check")
            files = sorted(p.name for p in (t / "check" / "hrrr").iterdir())
            assert files == ["2022-23-block.csv", "2022-23-log.csv", "2022-23-stats.json", "2022-23.csv",
                             "2023-24-block.csv", "2023-24-log.csv", "2023-24-stats.json", "2023-24.csv",
                             "points-2022-23.csv", "points-2023-24.csv"], files
            for season in ("2022-23", "2023-24"):
                st = h.Store(t / "check", "hrrr", season)
                assert len(st.rows) == 4 and len(st.block) == 4
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for t in tests:
        try:
            t()
        except Exception as e:
            print(f"FAIL {t.__name__}: {type(e).__name__}: {e}")
            raise SystemExit(1)
        print(f"ok   {t.__name__}")
    print("all checks passed")


if __name__ == "__main__":
    main()
