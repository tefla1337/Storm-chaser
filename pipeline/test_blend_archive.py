#!/usr/bin/env python3
"""Checks for blend_archive_fetch.py on synthetic inputs. No network, no pygrib, no pytest needed.
Run from anywhere: python3 pipeline/test_blend_archive.py   (exits 1 on the first failure)"""
import datetime as dt
import pathlib
import sys
import tempfile
import urllib.error

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blend_archive_fetch as b  # noqa: E402

SITES = [{"code": "AAA", "lat": 40.0, "lon": -111.0}, {"code": "BBB", "lat": 43.0, "lon": -110.0}]
DAY = dt.date(2024, 2, 15)


def core_idx(stamp, lead):
    return "\n".join([
        f"1:0:d={stamp}:TMP:2 m above ground:{lead} hour fcst:",
        f"2:1000:d={stamp}:APCP:surface:{lead - 1}-{lead} hour acc fcst:",
        f"3:2500:d={stamp}:APCP:surface:{lead - 6}-{lead} hour acc fcst:prob >0.254:prob fcst 255/255",
        f"4:4000:d={stamp}:APCP:surface:{lead - 6}-{lead} hour acc fcst:",
        f"5:7000:d={stamp}:ASNOW:surface:{lead - 6}-{lead} hour acc fcst:",
    ]) + "\n"


def qmd_idx(stamp, lead, with24=True):
    lines = [f"1:0:d={stamp}:APCP:surface:{lead - 6}-{lead} hour acc fcst:"]
    if with24:
        ft = f"{lead // 24 - 1}-{lead // 24} day acc fcst" if lead % 24 == 0 else f"{lead - 24}-{lead} hour acc fcst"
        lines.append(f"2:100:d={stamp}:APCP:surface:{ft}:prob >0.254:prob fcst 255/255")
        lines += [f"{3 + p}:{200 + 100 * p}:d={stamp}:APCP:surface:{ft}:{p}% level" for p in range(1, 100)]
        lines.append(f"103:20000:d={stamp}:APCP:surface:{ft}:")
    return "\n".join(lines) + "\n"


class FakeBucket:
    """Serves .idx text and dummy GRIB bytes; cycles in `missing` answer 404."""

    def __init__(self, missing=(), product="core"):
        self.missing, self.product, self.calls = set(missing), product, []

    def __call__(self, req):
        url = req.full_url
        self.calls.append(url)
        cyc = url.split("/")[-3]
        if cyc in self.missing:
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        stamp = url.split("blend.")[1][:8] + cyc
        lead = int(url.split(".f")[-1][:3])
        if url.endswith(".idx"):
            if self.product == "core":
                return core_idx(stamp, lead).encode()
            return qmd_idx(stamp, lead, with24=(lead <= 90 or lead % 12 == 6)).encode()
        return f"{lead}|{req.get_header('Range')}".encode()


def fake_decoder(msg, run, start_h, end_h, pct, grid):
    grid.points = {s["code"]: {"km": 1.0} for s in grid.sites}
    lead = int(msg.decode().split("|")[0])
    assert lead == end_h
    return {s["code"]: float(end_h) + (pct or 0) / 100 for s in grid.sites}


def test_idx_parsing():
    recs = b.parse_idx(core_idx("2024021507", 11))
    assert [r["offset"] for r in recs] == [0, 1000, 2500, 4000, 7000]
    assert recs[3]["end"] == 6999 and recs[-1]["end"] is None
    assert recs[2]["extra"] == "prob >0.254:prob fcst 255/255" and recs[3]["extra"] == ""
    assert b.acc_hours("5-11 hour acc fcst") == (5, 11)
    assert b.acc_hours("1-2 day acc fcst") == (24, 48)
    assert b.acc_hours("11 hour fcst") is None
    w = b.wanted_records("core", recs, 11)
    assert list(w) == ["apcp_6h"] and w["apcp_6h"]["offset"] == 4000 and w["apcp_6h"]["end"] == 6999
    q = b.wanted_records("qmd", b.parse_idx(qmd_idx("2024021506", 30)), 30)
    assert q["p10"]["ftime"] == "6-30 hour acc fcst" and q["p10"]["extra"] == "10% level"
    assert q["p90"]["end"] == q["p90"]["offset"] + 99 and q["bare"]["end"] is None
    q24 = b.wanted_records("qmd", b.parse_idx(qmd_idx("2024021506", 48)), 48)
    assert q24["bare"]["ftime"] == "1-2 day acc fcst"
    assert b.wanted_records("qmd", b.parse_idx(qmd_idx("2024021506", 96, with24=False)), 96) == {}


def test_cycle_choice():
    c = b.Client(threads=2, retries=1, opener=FakeBucket())
    cyc, idx, note = b.choose_cycle(c, DAY, "core")
    assert cyc == "07" and note == "" and len(idx) == 43
    bucket = FakeBucket(missing={"07"})
    c = b.Client(threads=2, retries=1, opener=bucket)
    cyc, idx, note = b.choose_cycle(c, DAY, "core")
    assert cyc == "01" and note == "07z missing", (cyc, note)
    assert sum("/07/" in u for u in bucket.calls) == 1  # a missing cycle costs one request
    c = b.Client(threads=2, retries=1, opener=FakeBucket(missing={"07", "01"}))
    assert b.choose_cycle(c, DAY, "core")[0] is None
    grid = b.Grid(SITES)
    status, cyc, note, rows = b.fetch_day(b.Client(threads=2, retries=1, opener=FakeBucket(missing={"07"})),
                                          DAY, "core", grid, decoder=fake_decoder)
    assert status == "fallback" and cyc == "01" and len(rows) == 43 * 2
    assert rows[0] == ["2024-02-15", "01", "AAA", "11", "2024-02-15T06Z", "2024-02-15T12Z", "11.00", "1.00"]
    status, cyc, note, rows = b.fetch_day(b.Client(threads=2, retries=1, opener=FakeBucket(product="qmd")),
                                          DAY, "qmd", grid, decoder=fake_decoder)
    assert status == "ok" and cyc == "06" and len(rows) == 18 * 2
    assert rows[0][4:11] == ["2024-02-15T06Z", "2024-02-16T06Z", "24.10", "24.50", "24.90", "24.00", "1.00"]
    assert rows[-1][3:6] == ["162", "2024-02-21T00Z", "2024-02-22T00Z"]


def test_lead_windows():
    assert b.window_end_hour(7, 3) == 240 and b.run_holds(7, 3)
    assert b.window_end_hour(5, 7) == 288 and not b.run_holds(5, 7)
    assert b.lead_windows() == [(3, 3), (3, 7), (5, 3), (7, 3)]


def test_rerun_skips_stored():
    with tempfile.TemporaryDirectory() as d:
        s = b.Store(d, "core", "2023-24")
        s.add(DAY, "ok", "07", "", [["2024-02-15", "07", "AAA", "11", "x", "y", "1.00", "1.00"]])
        s.add(dt.date(2024, 2, 16), "gap", "", "07z missing; 01z missing", [])
        s.write()
        s2 = b.Store(d, "core", "2023-24")
        assert s2.done() == {"2024-02-15", "2024-02-16"}
        flow = pathlib.Path(d) / "flow.json"
        flow.write_text('{"sites": []}')
        calls = []
        orig = b.fetch_day
        b.fetch_day = lambda client, day, *a, **k: calls.append(day) or ("ok", "07", "", [])
        try:
            b.main(["fetch", "--product", "core", "--season", "2023-24", "--months", "2024-02",
                    "--data", d, "--sites", str(flow)])
        finally:
            b.fetch_day = orig
        assert len(calls) == 27 and DAY not in calls and dt.date(2024, 2, 16) not in calls
        assert b.Store(d, "core", "2023-24").rows["2024-02-15"][0][6] == "1.00"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
