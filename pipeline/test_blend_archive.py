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


DUP_BASE = 30000  # offset of the second copy of the 24 h block in a duplicated file


def qmd_idx(stamp, lead, with24=True, dup=False):
    """A qmd .idx; dup=True lists the whole 24 h block a second time (as the files of 2023-01-17 to 02-02 do)."""
    lines = [f"1:0:d={stamp}:APCP:surface:{lead - 6}-{lead} hour acc fcst:"]
    if with24:
        ft = f"{lead // 24 - 1}-{lead // 24} day acc fcst" if lead % 24 == 0 else f"{lead - 24}-{lead} hour acc fcst"
        for k, base in enumerate((0, DUP_BASE) if dup else (0,)):
            n = 2 + 102 * k
            lines.append(f"{n}:{base + 100}:d={stamp}:APCP:surface:{ft}:prob >0.254:prob fcst 255/255")
            lines += [f"{n + 1 + p}:{base + 200 + 100 * p}:d={stamp}:APCP:surface:{ft}:{p}% level" for p in range(1, 100)]
            lines.append(f"{n + 101}:{base + 20000}:d={stamp}:APCP:surface:{ft}:")
    return "\n".join(lines) + "\n"


class FakeBucket:
    """Serves .idx text and dummy GRIB bytes; cycles in `missing` answer 404."""

    def __init__(self, missing=(), product="core", no_grib=(), no_block=(), dup=None):
        self.missing, self.product, self.calls = set(missing), product, []
        self.no_grib, self.no_block = set(no_grib), set(no_block)  # (cycle, lead) pairs
        # dup (qmd): None, or how the second copy of each 24 h record compares with the first:
        # "equal" (same bytes), "differ_id" (differs, fails the header check), "differ_none" (differs, passes)
        self.dup = dup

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
            with24 = (lead <= 90 or (lead + int(cyc)) % 12 == 0) and (cyc, lead) not in self.no_block
            return qmd_idx(stamp, lead, with24=with24, dup=bool(self.dup)).encode()
        if (cyc, lead) in self.no_grib:
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        if self.dup:  # a message naming its record, the same bytes for both copies unless they are to differ
            start = int(req.get_header("Range").split("=")[1].split("-")[0])
            copy = "B" if start >= DUP_BASE and self.dup != "equal" else "A"
            off = start % DUP_BASE
            label = "bare" if off == 20000 else f"p{(off - 200) // 100}"
            return f"{lead}|{label}|{copy}|{self.dup}".encode()
        return f"{lead}|{req.get_header('Range')}".encode()


def fake_decoder(msg, run, start_h, end_h, pct, grid):
    grid.points = {s["code"]: {"km": 1.0} for s in grid.sites}
    parts = msg.decode().split("|")
    lead = int(parts[0])
    assert lead == end_h
    extra = 0.0
    if len(parts) == 4:  # a message from a duplicated file: lead|label|copy|mode
        label, copy, mode = parts[1:]
        assert label == (f"p{pct}" if pct is not None else "bare"), (label, pct)
        if copy == "B" and mode == "differ_id":
            raise ValueError("percentile 0 != 50")  # what decode() raises for a copy whose header is not the record
        extra = 0.001 if copy == "B" else 0.0
    return {s["code"]: float(end_h) + (pct or 0) / 100 + extra for s in grid.sites}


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


def test_incomplete_days():
    """A 24 h block absent at an expected lead is logged as partial; a GRIB missing behind a good .idx
    falls back; a short day stored without a log line is fetched again."""
    grid = b.Grid(SITES)
    assert len(b.expected_leads("qmd", "06")) == 18 and len(b.expected_leads("qmd", "00")) == 19
    assert 96 not in b.expected_leads("qmd", "06") and 96 in b.expected_leads("qmd", "00")
    c = b.Client(threads=2, retries=1, opener=FakeBucket(product="qmd", no_block={("06", 48)}))
    status, cyc, note, rows = b.fetch_day(c, DAY, "qmd", grid, decoder=fake_decoder)
    assert status == "partial" and cyc == "06" and len(rows) == 17 * 2, (status, len(rows))
    assert note == "06z has no 24 h period at f048", note
    c = b.Client(threads=2, retries=1, opener=FakeBucket(product="qmd", missing={"06"}))
    status, cyc, note, rows = b.fetch_day(c, DAY, "qmd", grid, decoder=fake_decoder)
    assert status == "fallback" and cyc == "00" and len(rows) == 19 * 2, (status, len(rows))
    c = b.Client(threads=2, retries=1, opener=FakeBucket(no_grib={("07", 35)}))
    status, cyc, note, rows = b.fetch_day(c, DAY, "core", grid, decoder=fake_decoder)
    assert status == "fallback" and cyc == "01" and len(rows) == 43 * 2, (status, cyc)
    assert note == "07z GRIB missing f035", note
    c = b.Client(threads=2, retries=1, opener=FakeBucket(no_grib={("07", 35), ("01", 11)}))
    status, cyc, note, rows = b.fetch_day(c, DAY, "core", grid, decoder=fake_decoder)
    assert status == "gap" and rows == [] and note == "07z GRIB missing f035; 01z GRIB missing f011", note
    with tempfile.TemporaryDirectory() as d:
        s = b.Store(d, "qmd", "2023-24")
        full = [["2024-02-15", "06", "AAA", str(h)] for h in b.expected_leads("qmd", "06")]
        s.add(DAY, "ok", "06", "", full)
        on = lambda date, rows: [[date, *r[1:]] for r in rows]  # the file is read back by each row's date
        s.add(dt.date(2024, 2, 16), "ok", "06", "", on("2024-02-16", [r for r in full if r[3] != "48"]))  # short, unlogged
        s.add(dt.date(2024, 2, 17), "partial", "06", "06z has no 24 h period at f048", on("2024-02-17", full[:5]))
        s.write()
        assert b.Store(d, "qmd", "2023-24").done() == {"2024-02-15", "2024-02-17"}
        s = b.Store(d, "qmd", "2023-24")  # the short day is refetched and is now a gap: its old rows go
        s.add(dt.date(2024, 2, 16), "gap", "", "06z missing; 00z missing", [])
        s.write()
        s = b.Store(d, "qmd", "2023-24")
        assert "2024-02-16" not in s.rows and s.logrows["2024-02-16"]["status"] == "gap"
        assert s.done() == {"2024-02-15", "2024-02-16", "2024-02-17"} and s.stats["run_days_stored"] == 2


def test_duplicate_records():
    """A 24 h record the .idx lists more than once: identical copies are used and logged (rule=identical);
    differing copies with exactly one passing the header checks use that one (rule=header); differing copies
    with nothing to tell them apart make the day a logged gap. core still refuses any duplicate."""
    recs = b.parse_idx(qmd_idx("2023011706", 48, dup=True))
    try:
        b.apcp_periods(recs, 48, 24)
        raise AssertionError("a duplicate must be refused without keep_dups")
    except ValueError as e:
        assert "duplicate APCP record" in str(e)
    w = b.wanted_records("qmd", recs, 48)
    assert w["p50"]["offset"] == 5200 and [d["offset"] for d in w["p50"]["dups"]] == [DUP_BASE + 5200]
    assert w["bare"]["n"] == 103 and [d["n"] for d in w["bare"]["dups"]] == [205]
    assert "dups" not in b.wanted_records("qmd", b.parse_idx(qmd_idx("2024021506", 48)), 48)["p50"]
    core_dup = core_idx("2024021507", 11) + "6:9000:d=2024021507:APCP:surface:5-11 hour acc fcst:\n"
    try:
        b.wanted_records("core", b.parse_idx(core_dup), 11)
        raise AssertionError("core must refuse a duplicate")
    except ValueError:
        pass

    def bad(m):
        raise ValueError("no")
    assert b.resolve_duplicates([b"x", b"x", b"x"], bad) == (0, "identical")  # identical: no header check needed
    assert b.resolve_duplicates([b"x", b"y"], lambda m: m == b"x" or bad(m)) == (0, "header")
    assert b.resolve_duplicates([b"x", b"y"], lambda m: m == b"y" or bad(m)) == (1, "header")
    for chk in (lambda m: None, bad):  # both pass, or neither passes
        try:
            b.resolve_duplicates([b"x", b"y"], chk)
            raise AssertionError("differing copies with no single header match must be refused")
        except b.Unresolved:
            pass

    grid = b.Grid(SITES)
    day = dt.date(2023, 1, 17)
    plain = b.fetch_day(b.Client(threads=2, retries=1, opener=FakeBucket(product="qmd")), day, "qmd", grid,
                        decoder=fake_decoder)
    bucket = FakeBucket(product="qmd", dup="equal")
    status, cyc, note, rows = b.fetch_day(b.Client(threads=2, retries=1, opener=bucket), day, "qmd", grid,
                                          decoder=fake_decoder)
    assert status == "ok" and cyc == "06" and rows == plain[3] and len(rows) == 18 * 2, (status, len(rows))
    assert note == "duplicate 24 h records rule=identical (byte-identical copies, first used) at 18 leads f024-f162", note
    assert sum(not u.endswith(".idx") for u in bucket.calls) == 18 * 4 * 2  # every copy is read
    status, cyc, note, rows = b.fetch_day(b.Client(threads=2, retries=1, opener=FakeBucket(product="qmd", dup="differ_id")),
                                          day, "qmd", grid, decoder=fake_decoder)
    assert status == "ok" and rows == plain[3], status  # copy A, the one passing the checks
    assert "rule=header" in note and "18 leads f024-f162" in note, note
    status, cyc, note, rows = b.fetch_day(b.Client(threads=2, retries=1, opener=FakeBucket(product="qmd", dup="differ_none")),
                                          day, "qmd", grid, decoder=fake_decoder)
    assert status == "gap" and cyc == "06" and rows == [], status
    assert note.startswith("06z unresolved duplicate 24 h records, day not stored: f024 bare (records 103, 205): "
                           "2 copies differ and 2 pass the header checks;"), note
    assert note.endswith("(+69 more)"), note
    with tempfile.TemporaryDirectory() as d:  # the rule applied is in the season log, and the day counts as done
        s = b.Store(d, "qmd", "2022-23")
        full = [["2023-01-17", "06", "AAA", str(h)] for h in b.expected_leads("qmd", "06")]
        s.add(day, "ok", "06", "duplicate 24 h records rule=identical (x)", full)
        s.add(dt.date(2023, 1, 18), "gap", "06", "06z unresolved duplicate 24 h records", [])
        s.add(dt.date(2023, 1, 19), "ok", "06", "", [["2023-01-19", *r[1:]] for r in full])
        s.write()
        s = b.Store(d, "qmd", "2022-23")
        assert s.logrows["2023-01-17"]["status"] == "ok" and "rule=identical" in s.logrows["2023-01-17"]["detail"]
        assert "2023-01-19" not in s.logrows and s.stats["gap_days"] == 1
        assert s.done() == {"2023-01-17", "2023-01-18", "2023-01-19"}


def test_lead_windows():
    assert b.window_end_hour(7, 3) == 240 and b.run_holds(7, 3)
    assert b.window_end_hour(5, 7) == 288 and not b.run_holds(5, 7)
    assert b.lead_windows() == [(3, 3), (3, 7), (5, 3), (7, 3)]


def test_rerun_skips_stored():
    with tempfile.TemporaryDirectory() as d:
        s = b.Store(d, "core", "2023-24")
        s.add(DAY, "ok", "07", "", [["2024-02-15", "07", "AAA", str(h), "x", "y", "1.00", "1.00"]
                                    for h in b.expected_leads("core", "07")])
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
    print("all checks passed")
