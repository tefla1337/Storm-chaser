#!/usr/bin/env python3
"""Checks for rrfs_save.py. No network. Part A uses real .idx files and a real bucket listing (fixtures) with a
fake bucket and a stub decoder; part B reads real Utah plume pictures (fixtures: the originals with the
four lower panels blanked to keep them small; the reader uses only the top two). Needs numpy, Pillow and
tesseract. Run from anywhere: python3 pipeline/test_rrfs_save.py   (exits 1 on the first failure)

Expected picture values were read independently of the reader: gridline rows and axis ranges taken by eye
from each picture, the colour runs in the column 3 px inside the right frame located by hand (Dec 15 2026).
"""
import copy
import csv
import datetime as dt
import pathlib
import sys
import tempfile
import urllib.error

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rrfs_save as r  # noqa: E402

FIX = HERE / "fixtures" / "rrfs"
RUN = dt.datetime(2026, 12, 15, 18)


def check(cond, what):
    if not cond:
        print("FAIL:", what)
        sys.exit(1)


# ======================================================================= part A
# --- stored leads cover every 24 h window ending 06/07/11/12Z inside a run
for cyc in r.CYCLES:
    leads = set(r.stored_leads(cyc)) | {0}
    check(60 in leads and len(leads) - 1 <= 18, f"{cyc}z leads {sorted(leads)}")
    for e in range(24, 61):
        if (cyc + e) % 24 in r.CLOCK_HOURS:
            check(e in leads and e - 24 in leads, f"{cyc}z window ending f{e:03d} not buildable")
check(r.stored_leads(18) == [12, 13, 14, 17, 18, 19, 36, 37, 38, 41, 42, 43, 60], "18z leads")

# --- line width for clipped columns (no picture needed): own, else borrowed, else legend; a width more than a
# pixel over the legend sample, own or borrowed, is a steep column and the legend sample replaces it. The borrowed
# widths are the final review of PR 24's cuts of two real charts: 23 px and 14 px against a 9 px legend.
check(r.line_width(9.0, 30.0, 9.0) == (9.0, ""), "own width within a pixel of the legend is kept")
check(r.line_width(10.0, None, 9.0) == (10.0, ""), "own width exactly a pixel over the legend is kept")
check(r.line_width(34.0, 9.0, 9.0) == (9.0, "line width from the legend"), "steep own width: legend")
check(r.line_width(None, 23.0, 9.0) == (9.0, "line width from the legend"), "steep borrowed width (23 px): legend")
check(r.line_width(None, 14.0, 9.0) == (9.0, "line width from the legend"), "steep borrowed width (14 px): legend")
check(r.line_width(None, 8.0, 9.0) == (8.0, ""), "plausible borrowed width is kept")
check(r.line_width(None, 23.0, None) == (23.0, ""), "no legend sample: the borrowed width is all there is")
check(r.line_width(None, None, 9.0) == (9.0, "line width from the legend"), "dry chart: legend")
check(r.line_width(None, None, None) == (None, ""), "no width anywhere")
check(r.stored_leads(6) == [1, 2, 5, 6, 7, 24, 25, 26, 29, 30, 31, 48, 49, 50, 53, 54, 55, 60], "06z leads (08Z, 13Z)")

# --- record selection from real .idx files (control and member layouts differ)
ctl = r.parse_idx((FIX / "control_2026121518_f036.idx").read_text())
mem = r.parse_idx((FIX / "m003_2026121518_f036.idx").read_text())
check(len(ctl) > 300 and len(mem) < 60, "fixture .idx sizes (control ~314 records, member 56)")
sel = r.select_records(ctl, RUN, "control", 36)
check(sel["apcp"]["ftime"] == "0-36 hour acc fcst" and sel["apcp"]["n"] == 98, "control APCP run total, not 35-36 h")
check(sel["asnow"]["n"] == 36 and sel["apcp"]["end"] == ctl[98]["offset"] - 1, "control ASNOW record and byte range")
sel = r.select_records(mem, RUN, "m003", 36)
check(sel["apcp"]["extra"] == "ENS=+3" and sel["apcp"]["n"] == 26 and sel["asnow"]["n"] == 15, "member records")
for bad, why in ((lambda: r.select_records(mem, RUN, "m002", 36), "member label"),
                 (lambda: r.select_records(ctl, RUN, "control", 35), "wrong lead"),
                 (lambda: r.select_records(ctl, RUN - dt.timedelta(hours=6), "control", 36), "wrong run"),
                 (lambda: r.select_records([x for x in mem if x["var"] != "ASNOW"], RUN, "m003", 36), "no ASNOW")):
    try:
        bad()
        check(False, f"select_records accepted {why}")
    except ValueError:
        pass
check(r.select_records(mem, RUN, "m003", 36) and r.member_number("m003") == 3, "member number")

# --- GRIB header checks
good_ctl = {"analDate": RUN, "stepUnits": 1, "startStep": 0, "endStep": 36, "discipline": 0, "parameterCategory": 1,
            "parameterNumber": 8, "typeOfFirstFixedSurface": "sfc", "productDefinitionTemplateNumber": 8,
            "perturbationNumber": None}
check(r.check_header(good_ctl, RUN, "control", 36, "apcp") == "kg m-2", "control APCP header")
good_mem = dict(good_ctl, productDefinitionTemplateNumber=11, perturbationNumber=3, parameterNumber=29)
check(r.check_header(good_mem, RUN, "m003", 36, "asnow") == "m", "member ASNOW header (units from the table)")
for h, m, var, why in ((dict(good_ctl, endStep=35), "control", "apcp", "period"),
                       (dict(good_ctl, startStep=35), "control", "apcp", "hourly total, not run total"),
                       (dict(good_ctl, analDate=RUN - dt.timedelta(hours=6)), "control", "apcp", "run"),
                       (dict(good_ctl, stepUnits=0), "control", "apcp", "step units"),
                       (good_ctl, "control", "asnow", "parameter"),
                       (dict(good_ctl, perturbationNumber=1), "control", "apcp", "control with member number"),
                       (dict(good_mem, perturbationNumber=2), "m003", "asnow", "member number"),
                       (dict(good_mem, productDefinitionTemplateNumber=8), "m003", "asnow", "template")):
    try:
        r.check_header(h, RUN, m, 36, var)
        check(False, f"check_header accepted a wrong {why}")
    except ValueError:
        pass


class FakeBucket:
    """Serves the listing, synthetic .idx text in the real layouts, and dummy GRIB bytes. `missing` holds
    paths (or path prefixes) that answer 404; `drop` holds (member, lead, var) records left out of the .idx."""

    def __init__(self, members, missing=(), drop=(), listing=None):
        self.members, self.missing, self.drop, self.calls = members, set(missing), set(drop), []
        self.listing = listing

    def idx(self, member, lead, stamp):
        ens = "" if member == "control" else f"ENS=+{int(member[1:])}"
        lines = []
        for n, (var, ft) in enumerate((("ASNOW", f"0-{lead} hour acc fcst"), ("TMP", f"{lead} hour fcst"),
                                       ("APCP", f"{lead - 1}-{lead} hour acc fcst"),
                                       ("APCP", f"0-{lead} hour acc fcst")), 1):
            if lead == 1 and ft == "0-1 hour acc fcst" and var == "APCP" and n == 3:
                continue
            v = {"ASNOW": "asnow", "APCP": "apcp"}.get(var)
            if (member, lead, v) in self.drop and ft.startswith("0-"):
                continue
            lines.append(f"{n}:{n * 1000}:d={stamp}:{var}:surface:{ft}:{ens}")
        return "\n".join(lines) + "\n"

    def __call__(self, req):
        url = req.full_url
        self.calls.append(url)
        path = url.split(".amazonaws.com/", 1)[1]
        if path.startswith("?list-type"):
            if self.listing is not None:
                return self.listing.encode()
            body = "".join(f"<Prefix>rrfsens.20261215/18/{m}/</Prefix>" for m in self.members if m != "control")
            return f"<Prefix>rrfsens.20261215/18/</Prefix>{body}".encode()
        if any(path == p or (p.endswith("/") and path.startswith(p)) for p in self.missing):
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        member = "control" if path.startswith("rrfs.") else path.split("/")[2]
        lead = int(path.split(".f")[-1][:3])
        if path.endswith(".idx"):
            return self.idx(member, lead, path.split("/")[0].split(".")[1] + path.split("/")[1]).encode()
        rng = req.get_header("Range")
        var = "asnow" if rng.startswith("bytes=1000-") else "apcp"
        return f"{member}|{lead}|{var}".encode()


def stub_decoder(msg, run, member, lead, var, grid):
    """Run totals that grow with lead: apcp 0.1 mm/h per member number + 1, asnow 2 mm/h (in metres)."""
    m, h, v = msg.decode().split("|")
    assert (m, int(h), v) == (member, lead, var), (msg, member, lead, var)
    k = r.member_number(member) + 1
    val = 0.1 * k * lead if var == "apcp" else 0.002 * k * lead
    for s in grid.sites:
        grid.points.setdefault(s["code"], {"lat": s["lat"], "lon": s["lon"], "km": 0.0, "ij": (0, 0)})
    return {s["code"]: val for s in grid.sites}


SITES = [{"code": "AAA", "lat": 40.0, "lon": -111.0}, {"code": "BBB", "lat": 43.0, "lon": -110.0}]
listing = (FIX / "list_rrfsens_2026121518.xml").read_text()
fb = FakeBucket([], listing=listing)
cl = r.Client(threads=2, base=r.BUCKET, opener=fb, retries=1)
check(r.list_members(cl, RUN) == ["m001", "m002", "m003", "m004", "m005"], "members from the real listing")

# --- a full run, then a missing member file, a missing file, a missing record; member count not assumed
EXP = ["m001", "m002", "m003", "m004", "m005"]
seven = ["control", "m001", "m002", "m003", "m004", "m005", "m006"]
NL = len(r.stored_leads(18))
fb = FakeBucket(seven)
cl = r.Client(threads=2, base=r.BUCKET, opener=fb, retries=1)
rows, gaps, listed = r.fetch_run(cl, RUN, r.Grid(SITES), EXP, stub_decoder)
check(not gaps and listed == seven[1:], f"full run, a listed member beyond the config is fetched: {gaps}")
check(len(rows) == 7 * NL * 2 * 2, f"rows: 7 members x {NL} leads x 2 vars x 2 sites, got {len(rows)}")
row = [x for x in rows if x["member"] == "m002" and x["lead_h"] == "60" and x["var"] == "apcp" and x["site"] == "AAA"][0]
check(row["value_in"] == f"{0.1 * 3 * 60 / 25.4:.4f}" and row["file_units"] == "kg m-2"
      and row["valid_utc"] == "2026-12-18T06Z", "apcp row in inches and file units")
row = [x for x in rows if x["member"] == "control" and x["lead_h"] == "12" and x["var"] == "asnow"][0]
check(row["value_in"] == f"{0.002 * 12 / 0.0254:.4f}" and row["file_units"] == "m", "asnow row")

fb = FakeBucket(seven, missing={r.file_path(RUN, "m002", 36), r.file_path(RUN, "control", 60) + ".idx",
                                "rrfsens.20261215/18/m004/"}, drop={("m001", 13, "asnow")})
cl = r.Client(threads=2, base=r.BUCKET, opener=fb, retries=1)
rows, gaps, listed = r.fetch_run(cl, RUN, r.Grid(SITES), EXP, stub_decoder)
check("control f060: file missing" in gaps, f"missing file logged: {gaps}")
check(sum(g.startswith("m004 ") and "file missing" in g for g in gaps) == NL, "listed member with no files: every file logged")
check(any(g.startswith("m002 f036 apcp: GRIB missing") for g in gaps), "GRIB missing behind a good .idx")
check(any(g.startswith("m001 f013") and "no ASNOW" in g for g in gaps), "missing record logged")
check(not any(x["member"] == "m004" for x in rows), "no rows (no zeros) for a missing member")
check(not any(x["member"] == "control" and x["lead_h"] == "60" for x in rows), "no row for a missing file")
check(not any(x["member"] == "m001" and x["lead_h"] == "13" and x["var"] == "asnow" for x in rows)
      and any(x["member"] == "m001" and x["lead_h"] == "13" and x["var"] == "apcp" for x in rows),
      "a missing record costs only its own variable")

# --- review round 2: a value masked at one site only; the retry must fetch that record again
MASK = {("m001", 36, "apcp", "BBB")}


def masking_decoder(msg, run, member, lead, var, grid):
    out = stub_decoder(msg, run, member, lead, var, grid)
    return {c: (None if (member, lead, var, c) in MASK else v) for c, v in out.items()}


with tempfile.TemporaryDirectory() as t:
    store = r.Store(t)
    fb = FakeBucket(["control", "m001"])
    cl = r.Client(threads=2, base=r.BUCKET, opener=fb, retries=1)
    grid = r.Grid(SITES)
    check(r.do_part_a(store, cl, grid, RUN, RUN + dt.timedelta(hours=5), ["m001"], masking_decoder) == "waiting"
          and [x["detail"] for x in store.log("2026121518") if x["status"] == "pending"] == ["m001 f036 apcp BBB: masked"],
          "a one-site gap is pending")
    n = len(fb.calls)
    check(r.do_part_a(store, cl, grid, RUN, RUN + dt.timedelta(hours=6), ["m001"], masking_decoder) == "waiting",
          "still masked: still pending, not done")
    check(sum(r.file_path(RUN, "m001", 36) in u and not u.endswith(".idx") for u in fb.calls[n:]) == 1,
          "the record with the one-site gap is fetched again")
    MASK.clear()
    check(r.do_part_a(store, cl, grid, RUN, RUN + dt.timedelta(hours=7), ["m001"], masking_decoder) == "done",
          "the site's value arrives on a later check")
    rows = store.rows("2026121518")
    keys = [(x["site"], x["member"], x["lead_h"], x["var"]) for x in rows]
    check(len(keys) == len(set(keys)) == 2 * NL * 2 * 2 and ("BBB", "m001", "36", "apcp") in keys
          and not any(x["status"] in ("gap", "pending") for x in store.log("2026121518")), "complete, no duplicates")
    # the same, never unmasked: a gap line names the site once the run is final
    MASK.add(("m001", 36, "apcp", "BBB"))
    st2 = r.Store(f"{t}/b")
    r.do_part_a(st2, cl, grid, RUN, RUN + dt.timedelta(hours=5), ["m001"], masking_decoder)
    check(r.do_part_a(st2, cl, grid, RUN, RUN + dt.timedelta(hours=49), ["m001"], masking_decoder) == "done"
          and [x["detail"] for x in st2.log("2026121518") if x["status"] == "gap"] == ["m001 f036 apcp BBB: masked"],
          "a one-site gap stays a gap when final")
    MASK.clear()
    # reopen (dispatch input): a done run with a gap is retried once and comes out complete
    check(r.do_part_a(st2, cl, grid, RUN, RUN + dt.timedelta(hours=200), ["m001"], masking_decoder) == "skipped",
          "a done run is not retried without reopen")
    check(r.do_part_a(st2, cl, grid, RUN, RUN + dt.timedelta(hours=200), ["m001"], masking_decoder, reopen=True)
          == "done" and not any(x["status"] == "gap" for x in st2.log("2026121518"))
          and len(st2.rows("2026121518")) == 2 * NL * 2 * 2, "reopen repairs the gap")
    # first seen at 20 h, 60 h and 100 h (one missing file): 20 h waits, 60 h and 100 h store it as a gap
    for age, want in ((20, "waiting"), (60, "done"), (100, "done")):
        st3 = r.Store(f"{t}/age{age}")
        fb3 = FakeBucket(["control", "m001"], missing={r.file_path(RUN, "m001", 60) + ".idx"})
        cl3 = r.Client(threads=2, base=r.BUCKET, opener=fb3, retries=1)
        check(r.do_part_a(st3, cl3, grid, RUN, RUN + dt.timedelta(hours=age), ["m001"], stub_decoder) == want
              and len(st3.rows("2026121518")) == (2 * NL - 1) * 2 * 2, f"first seen at {age} h")
        check(RUN in r.due_runs(RUN + dt.timedelta(hours=age)), f"a run {age} h old is still in the automatic look-back")

# --- the reviewer's case: two member folders absent from NOAA's listing, the rest complete
fb = FakeBucket(["control", "m001", "m002", "m005"])
cl = r.Client(threads=2, base=r.BUCKET, opener=fb, retries=1)
rows, gaps, listed = r.fetch_run(cl, RUN, r.Grid(SITES), EXP, stub_decoder)
check(gaps == ["m003: member folder not listed", "m004: member folder not listed"], f"unlisted members are gaps: {gaps}")
with tempfile.TemporaryDirectory() as t:
    store = r.Store(t)
    grid = r.Grid(SITES)
    check(r.do_part_a(store, cl, grid, RUN, RUN + dt.timedelta(hours=5), EXP, stub_decoder) == "waiting",
          "a run short of members is not done at 5 h")
    log = store.log("2026121518")
    check([x["detail"] for x in log if x["status"] == "pending"] == gaps and not store.a_done("2026121518"),
          f"pending lines name the missing members: {log}")
    fb.members = ["control"] + EXP  # NOAA posts the two late members
    n = len(fb.calls)
    check(r.do_part_a(store, cl, grid, RUN, RUN + dt.timedelta(hours=9), EXP, stub_decoder) == "done",
          "late members are fetched on a later check")
    got = {u.split(".amazonaws.com/")[1].split("/")[2] for u in fb.calls[n:] if "rrfsens." in u and "list-type" not in u}
    check(got == {"m003", "m004"}, f"the retry fetches only what was missing: {got}")
    check(len(store.rows("2026121518")) == 6 * NL * 2 * 2 and not any(x["status"] in ("gap", "pending")
          for x in store.log("2026121518")), "complete after the retry, no gap left")
    done = [x["detail"] for x in store.log("2026121518") if x["status"] == "done"][0]
    check("fetches=2" in done and len([x for x in store.log("2026121518") if x["status"] == "fetch"]) == 2,
          f"downloads summed over attempts: {done}")

# --- a member that never appears: pending at 5 h and 30 h, a final gap at the first check after 48 h
with tempfile.TemporaryDirectory() as t:
    store = r.Store(t)
    cl = r.Client(threads=2, base=r.BUCKET, opener=FakeBucket(["control", "m001"]), retries=1)
    grid = r.Grid(SITES)
    for age, want in ((5, "waiting"), (30, "waiting"), (49, "done")):
        check(r.do_part_a(store, cl, grid, RUN, RUN + dt.timedelta(hours=age), ["m001", "m002"], stub_decoder) == want,
              f"never-listed member at {age} h")
    check([x["detail"] for x in store.log("2026121518") if x["status"] == "gap"] == ["m002: member folder not listed"]
          and not any(x["member"] == "m002" for x in store.rows("2026121518")), "never-listed member: gap, no rows")

# --- store, resume, waiting, final gaps
with tempfile.TemporaryDirectory() as t:
    store = r.Store(t)
    fb = FakeBucket(["control", "m001", "m002"], missing={r.file_path(RUN, "m001", 42) + ".idx"})
    cl = r.Client(threads=2, base=r.BUCKET, opener=fb, retries=1)
    grid = r.Grid(SITES)
    exp2 = ["m001", "m002"]
    check(r.do_part_a(store, cl, grid, RUN, RUN + dt.timedelta(hours=6), exp2, stub_decoder) == "waiting",
          "young incomplete run waits")
    check(len(store.rows("2026121518")) == (3 * NL - 1) * 2 * 2, "what arrived is stored while waiting")
    n = len(fb.calls)
    check(r.do_part_a(store, cl, grid, RUN, RUN + dt.timedelta(hours=20), exp2, stub_decoder) == "waiting",
          "still open at 20 h (gaps are final only at 48 h)")
    check([u for u in fb.calls[n:] if "list-type" not in u and not u.endswith(r.file_path(RUN, "control", 12) + ".idx")]
          == [f"{r.BUCKET}/{r.file_path(RUN, 'm001', 42)}.idx"], "a retry asks only for the missing file")
    check(r.do_part_a(store, cl, grid, RUN, RUN + dt.timedelta(hours=49), exp2, stub_decoder) == "done",
          "past 48 h the run is stored with its gaps")
    log = list(csv.DictReader(open(pathlib.Path(t) / "rrfs" / "20261215-log.csv")))
    check([x["status"] for x in log].count("gap") == 1 and not any(x["status"] == "pending" for x in log)
          and any(x["status"] == "gap" and "m001 f042: file missing" in x["detail"] for x in log)
          and [x for x in log if x["status"] == "members"][0]["detail"].startswith("n=2 "), f"log {log}")
    n = len(fb.calls)
    store2 = r.Store(t)  # a fresh process reads the files back
    check(r.do_part_a(store2, cl, grid, RUN, RUN + dt.timedelta(hours=50), exp2, stub_decoder) == "skipped"
          and len(fb.calls) == n, "resume: a done run is not fetched again (no requests)")
    stored = store2.rows("2026121518")
    check(len(stored) == (3 * NL - 1) * 2 * 2, f"stored rows {len(stored)}")
    # cycle not posted at all
    run2 = RUN + dt.timedelta(hours=6)
    fb2 = FakeBucket(["control"], missing={"rrfs.20261216/00/"}, listing="")
    cl2 = r.Client(threads=2, base=r.BUCKET, opener=fb2, retries=1)
    check(r.do_part_a(store2, cl2, grid, run2, run2 + dt.timedelta(hours=5), exp2, stub_decoder) == "waiting", "unposted")
    check(r.do_part_a(store2, cl2, grid, run2, run2 + dt.timedelta(hours=30), exp2, stub_decoder) == "waiting",
          "posted late is still caught up to 48 h")
    check(r.do_part_a(store2, cl2, grid, run2, run2 + dt.timedelta(hours=48), exp2, stub_decoder) == "done", "never posted")
    check(any("cycle missing" in x["detail"] for x in store2.log("2026121600")), "missing cycle logged")
    # due runs: scheduled window (4-54 h) and a backfill range
    due = r.due_runs(dt.datetime(2026, 12, 16, 3))
    check(due[0] == dt.datetime(2026, 12, 6, 6) and due[-1] == dt.datetime(2026, 12, 15, 18) and len(due) == 39,
          f"automatic look-back is 4 h to 10 days: {due[0]} .. {due[-1]}")
    due = r.due_runs(dt.datetime(2026, 12, 16, 3), dt.date(2026, 10, 1), dt.date(2026, 10, 2))
    check(len(due) == 8 and due[0] == dt.datetime(2026, 10, 1), "backfill range")

    # --- window sums from stored hours
    w = r.window_total(stored, "2026121518", "AAA", "control", "apcp", dt.datetime(2026, 12, 17, 6))
    check(abs(w - (0.1 * 36 - 0.1 * 12) / 25.4) < 2e-4, f"window 06z Dec 17 = T(36) - T(12): {w}")
    w = r.window_total(stored, "2026121518", "AAA", "control", "asnow", dt.datetime(2026, 12, 16, 18))
    check(w is None, "18z window: not a stored clock hour")
    w = r.window_total(stored, "2026121518", "AAA", "m002", "asnow", dt.datetime(2026, 12, 17, 12))
    check(abs(w - 3 * 0.002 * 24 / 0.0254) < 2e-4, "window 12z Dec 17 = T(42) - T(18)")
    w = r.window_total(stored, "2026121518", "AAA", "control", "apcp", dt.datetime(2026, 12, 17, 8))
    check(abs(w - (0.1 * 38 - 0.1 * 14) / 25.4) < 2e-4, "SNOTEL day window ending 08Z = T(38) - T(14)")
    w = r.window_total(stored, "2026121518", "AAA", "m002", "apcp", dt.datetime(2026, 12, 17, 13))
    check(abs(w - 3 * 0.1 * 24 / 25.4) < 2e-4, "6 am MST report morning ending 13Z = T(43) - T(19)")
    check(r.window_total(stored, "2026121518", "AAA", "m001", "apcp", dt.datetime(2026, 12, 17, 12)) is None,
          "window needing a missing value (m001 f042) is not built")
    check(r.window_total(stored, "2026121518", "AAA", "control", "apcp", dt.datetime(2026, 12, 16, 6)) is None,
          "window starting before the run")
    zero_start = [{"run_utc": "2026121506", "site": "AAA", "part": "A", "member": "control", "var": "apcp",
                   "lead_h": "24", "value_in": "0.4000"}]
    check(abs(r.window_total(zero_start, "2026121506", "AAA", "control", "apcp", dt.datetime(2026, 12, 16, 6)) - 0.4)
          < 1e-9, "window from the run start uses T(0) = 0")
    neg = [dict(zero_start[0], lead_h="30", value_in="0.3000"), dict(zero_start[0], lead_h="6", value_in="0.3200")]
    try:
        r.window_total(neg, "2026121506", "AAA", "control", "apcp", dt.datetime(2026, 12, 16, 12))
        check(False, "negative window accepted")
    except ValueError:
        pass

# ======================================================================= part B
LL = {"STORM": (40.455, -106.744), "JHRV": (43.595, -110.87), "CLN": (40.577, -111.638)}
# run, code, water axis top, snow axis top, (water mean f060, water visible ends), (snow mean f060, snow ends),
# hidden water, hidden snow. Values read independently (see the docstring).
CASES = [
    ("2026121518", "STORM", 3.0, 10.0, (0.275, [0.498, 0.127]), (4.406, [7.935, 4.108, 4.024, 3.789, 2.009]), 4, 1),
    ("2026121418", "STORM", 3.0, 12.0, (0.416, [0.589, 0.329, 0.299]),
     (6.918, [9.536, 8.020, 7.707, 6.141, 5.377, 4.696]), 3, 0),
    ("2026121406", "JHRV", 3.0, 14.0, (0.471, [0.697, 0.550, 0.363, 0.326]),
     (7.296, [11.126, 8.389, 7.001, 6.521, 5.592, 5.105]), 2, 0),
    ("2026121506", "CLN", 3.0, 10.0, (0.217, []), (4.276, [5.305, 4.880, 3.831, 3.689]), 6, 2),
]
part_a = list(csv.DictReader(open(FIX / "partA_apcp.csv")))
readings = {}
for run_s, code, wtop, stop, (wm, wends), (sm, sends), hid_w, hid_s in CASES:
    run = dt.datetime.strptime(run_s, "%Y%m%d%H")
    rd = r.read_plume(FIX / f"{run_s}_{code}.png", run, code, LL[code])
    readings[(run_s, code)] = rd
    check(rd["title"]["members"] == 6 and rd["title"]["run"] == run, f"{run_s} {code} title")
    pw, ps = rd["panels"]["apcp"], rd["panels"]["snow_utah"]
    check(max(pw["y_labels"]) == wtop and max(ps["y_labels"]) == stop and min(ps["y_labels"]) == 0,
          f"{run_s} {code} axis ranges read from the labels: {pw['y_labels']} {ps['y_labels']}")
    check(pw["first_h"] == 0 and pw["last_h"] == 60 and not pw["missing"] and not ps["missing"],
          f"{run_s} {code} time axis 0-60 h, mean found every hour")
    for p, mean, ends, hid, top in ((pw, wm, wends, hid_w, wtop), (ps, sm, sends, hid_s, stop)):
        px = top / 497  # one pixel on this axis
        check(abs(p["mean"][60][1] - mean) <= px, f"{run_s} {code} mean f060 {p['mean'][60][1]:.3f} vs {mean}")
        got = [v for _, v in p["ends"]]
        check(len(got) == len(ends) and all(abs(g - e) <= 1.0 * px for g, e in zip(got, ends)),
              f"{run_s} {code} visible ends {got} vs {ends}")
        check(6 - len(got) == hid, f"{run_s} {code} hidden members {6 - len(got)} vs {hid}")
    check(rd["panels"]["apcp"]["mean"][0][2] == "clipped", "a mean on the zero line is marked clipped")
    ok, why = r.self_check(rd, part_a, run_s, code)
    check(ok, f"{run_s} {code} self-check should pass against NOAA: {why}")
    # the reading at an hour part A stored matches NOAA's mean of six to well under a pixel or two
rows = r.plume_rows(readings[("2026121518", "STORM")], RUN, "STORM", LL["STORM"], True, "")
hidden = [x for x in rows if x["member"].startswith("hidden")]
check(len(hidden) == 5 and all(x["value_in"] == "" and x["status"] == "not_recoverable" for x in hidden),
      "hidden members: rows with no value, not recoverable")
check(len([x for x in rows if x["member"] == "mean"]) == 2 * 61 and all(x["status"] == "verified" for x in rows
      if not x["member"].startswith("hidden")), "61 hourly means per panel, verified")
check(sorted(x["member"] for x in hidden if x["var"] == "apcp") == ["hidden1", "hidden2", "hidden3", "hidden4"],
      "hidden rows numbered, so row keys are unique")
check(abs(float([x for x in rows if x["member"] == "mean" and x["var"] == "snow_utah" and x["lead_h"] == "60"][0]
          ["value_in"]) - 4.406) < 0.03, "snow mean row")

# --- a dry chart (06z Dec 16, Alta): the mean lies on the zero line in both panels at every hour. Values read
# independently from the pixels: water line fill rows 612-616 under a dark edge at 609-611, legend sample 9 px,
# so the centre is row 616, ~0.005" (one pixel 0.006"); snow fill 610-616, ~0.06" (one pixel 0.02"); one snow
# member visible at the end, rows 603-604, ~0.27". NOAA's mean of the six at f060: 0.0033" water.
DRY = dt.datetime(2026, 12, 16, 6)
rd = r.read_plume(FIX / "2026121606_CLN.png", DRY, "CLN", LL["CLN"])
pw, ps = rd["panels"]["apcp"], rd["panels"]["snow_utah"]
check(not pw["missing"] and not ps["missing"] and pw["dry"] and ps["dry"], "dry chart: every hour read in both panels")
check(all(0 <= v <= 0.006 + 1e-9 and "line width from the legend" in n for _, v, n in pw["mean"].values()),
      f"dry water mean on the zero line: {pw['mean'][60]}")
check(abs(ps["mean"][60][1] - 0.060) <= 10 / 497 and abs(ps["ends"][0][1] - 0.274) <= 10 / 497 and len(ps["ends"]) == 1
      and pw["ends"] == [], f"dry snow mean and the one visible member: {ps['mean'][60]} {ps['ends']}")
ok, why = r.self_check(rd, part_a, "2026121606", "CLN")
check(ok, f"dry chart verified against NOAA's near-zero mean: {why}")
rows = r.plume_rows(rd, DRY, "CLN", LL["CLN"], ok, why)
check(sum(x["member"].startswith("hidden") for x in rows if x["var"] == "apcp") == 6, "all six water members hidden")
# the same picture against a wet run's NOAA numbers must fail (STORM 18z Dec 15 relabelled as this run and point)
wet = [dict(x, run_utc="2026121606", site="CLN", point_lat=f"{rd['title']['lat']:.4f}", point_lon=f"{rd['title']['lon']:.4f}")
       for x in part_a if x["run_utc"] == "2026121518" and x["site"] == "STORM"]
ok, why = r.self_check(rd, wet, "2026121606", "CLN")
check(not ok and "mean water" in why, f"a line on the zero line cannot pass a wet run: {why}")
with tempfile.TemporaryDirectory() as t:
    from PIL import Image as _I
    import numpy as _np
    # no legend sample: the dry hours cannot be placed and stay missing (not assumed zero)
    a = _np.asarray(_I.open(FIX / "2026121606_CLN.png").convert("RGB")).copy()
    leg = r.find_legend(a.astype(int), r.find_frames(a.astype(int))[0])
    a[leg[1] + 1:leg[3], leg[0] + 1:leg[2]] = 255
    _I.fromarray(a).save(f"{t}/noleg.png")
    nl = r.read_plume(f"{t}/noleg.png", DRY, "CLN", LL["CLN"])
    ok, why = r.self_check(nl, part_a, "2026121606", "CLN")
    check(len(nl["panels"]["apcp"]["missing"]) == 61 and not ok and "only 0 hours" in why,
          f"no width anywhere: hours missing, unverified: {why}")
    # a wet chart whose mean line has been erased: nothing to compare, so it fails
    a = _np.asarray(_I.open(FIX / "2026121518_STORM.png").convert("RGB")).copy()
    f0 = r.find_frames(a.astype(int))[0]
    al, rs = r.tint(a.astype(float), (128, 0, 0))
    sub = a[f0[1] + 50:f0[3], f0[0] + 1:f0[2]]
    sub[(al[f0[1] + 50:f0[3], f0[0] + 1:f0[2]] > 0.3)] = 255
    sub[sub.sum(axis=2) < 120] = 255
    _I.fromarray(a).save(f"{t}/noline.png")
    nw = r.read_plume(f"{t}/noline.png", RUN, "STORM", LL["STORM"])
    ok, why = r.self_check(nw, part_a, "2026121518", "STORM")
    check(len(nw["panels"]["apcp"]["missing"]) > 50 and not ok, f"wet chart with its mean line erased fails: {why}")

    # --- re-read: a chart stored unverified is read again only with the flag, and only while its picture exists
    st = r.Store(t)
    st.put("2026121606", "A", None, [x for x in part_a if x["run_utc"] == "2026121606"], [("*", "done", "test")])
    st.put("2026121606", "B", "CLN", [], [("CLN", "unverified", "only 0 hours comparable with part A")])
    pl = pathlib.Path(t) / "plumes"
    (pl / "rrfs" / "2026121606").mkdir(parents=True)
    (pl / "rrfs" / "2026121606" / "CLN.png").write_bytes((FIX / "2026121606_CLN.png").read_bytes())
    later = DRY + dt.timedelta(hours=10)
    check(r.do_part_b(st, pl, DRY, "CLN", LL["CLN"], later) == "skipped", "no re-read without the flag")
    check(r.do_part_b(st, pl, DRY, "CLN", LL["CLN"], later, reread=True) == "done"
          and [x["status"] for x in st.log("2026121606") if x["part"] == "B"] == ["verified"]
          and "dry chart" in st.log("2026121606")[-1]["detail"], "re-read stores the new reading, labelled dry")
    check(len([x for x in st.rows("2026121606") if x["part"] == "B"]) == len(rows), "re-read replaces the unit whole")
    check(r.do_part_b(st, pl, DRY, "CLN", LL["CLN"], later, reread=True) == "skipped", "a verified chart is not re-read")
    st.put("2026121606", "B", "CLN", [], [("CLN", "refused", "time axis: 0 readable tick labels")])
    check(r.unread_charts(st, [("2026121606", "CLN")]) == ["2026121606 CLN refused: time axis: 0 readable tick labels"],
          "a refused chart is named in the save's warning")
    check(r.do_part_b(st, pl, DRY, "CLN", LL["CLN"], later) == "skipped"
          and r.do_part_b(st, pl, DRY, "CLN", LL["CLN"], later, reread=True) == "done"
          and [x["status"] for x in st.log("2026121606") if x["part"] == "B"] == ["verified"]
          and r.unread_charts(st, [("2026121606", "CLN")]) == [], "a refused chart is re-read with the flag")
    (pl / "rrfs" / "2026121606" / "CLN.png").unlink()
    st.put("2026121606", "B", "CLN", [], [("CLN", "unverified", "x")])
    check(r.do_part_b(st, pl, DRY, "CLN", LL["CLN"], later, reread=True) == "absent", "no picture: history kept")

# --- dates from the 20th on, and the logo (Dec 22 2026). Alta 18z Dec 21: tesseract read its labels as "50-Dec",
# "52-Dec", so every chart was refused; and the grey "Y" of the logo reaches the last columns of the water panel, where it
# passed as a member ending at 2.644". Values taken by hand from the pixels 3 px inside the right frame: water axis 0" at
# row 617, 3.0" at row 120, lines at rows 431.7, 469.6, 493.4, 526.4 and the mean centred on 481.3; snow axis 0" at row 617,
# 17.5" at row 207, lines at 222, 307.7, 348.6, 414.3 and the mean centred on 323.7 (two more touch the mean's edges).
D21 = dt.datetime(2026, 12, 21, 18)
rd = r.read_plume(FIX / "2026122118_CLN.png", D21, "CLN", LL["CLN"])
pw, ps = rd["panels"]["apcp"], rd["panels"]["snow_utah"]
check((pw["first_h"], pw["last_h"], ps["last_h"]) == (0, 60, 60), f"Dec 21-24 labels read: {pw['last_h']} {ps['last_h']}")
for p, mean, ends in ((pw, 481.3, [431.7, 469.6, 493.4, 526.4]), (ps, 323.7, [222.0, 307.7, 348.6, 414.3])):
    got = [px for px, _ in p["ends"]]
    check(len(got) == len(ends) and all(abs(g - e) <= 1 for g, e in zip(got, ends)), f"Dec 21 ends {got} vs {ends}")
    check(abs(p["mean"][60][0] - mean) <= 1, f"Dec 21 mean row {p['mean'][60][0]} vs {mean}")
ok, why = r.self_check(rd, part_a, "2026122118", "CLN")
check(ok, f"Dec 21 Alta verifies against NOAA: {why}")
with tempfile.TemporaryDirectory() as t:
    from PIL import Image as _I
    import numpy as _np
    # an unread first or last label refuses the chart: it must not pass as a shorter one (Dec 17-19 2026)
    base = _np.asarray(_I.open(FIX / "2026122118_CLN.png").convert("RGB"))
    f0 = r.find_frames(base.astype(int))[0]
    for x, what in ((f0[2], "last"), (f0[0], "first")):
        a = base.copy()
        a[f0[3] + 26:f0[3] + 49, x - 14:x + 10] = 255   # part of the date rubbed out; the hour stays
        _I.fromarray(a).save(f"{t}/cut.png")
        try:
            r.read_plume(f"{t}/cut.png", D21, "CLN", LL["CLN"])
            check(False, f"a chart with its {what} date label unread was accepted")
        except r.Refused as e:
            check("first or last label" in str(e), f"{what} label unread: {e}")

# --- dates the season has not reached yet (review of PR 112): letters that hang below the line ("Jan", "May", "Apr") were
# cut off. Drawn labels (matplotlib, the chart's font and size, digits on row 48 as on the real charts), one 85x60 tile each.
from PIL import Image as _Im  # noqa: E402
drawn = _Im.open(FIX / "date_labels_drawn.png").convert("RGB")
for i, want in enumerate("01-Jan 05-Jan 11-Jan 20-Jan 31-Jan 05-Feb 22-Feb 04-Apr 13-Apr 27-Apr 05-May 21-May 05-Nov".split()):
    got = r.read_date_label(drawn.crop((0, 60 * i, 85, 60 * i + 60)), 42, 0, dt.datetime(2027, r.MONTHS[want[3:]], 1))
    check(got == want, f"drawn date label {want} read as {got!r}")

# --- review of PR 24: a run ending as heavy snow starts. A real Alta chart (06z Dec 15) with the snow panel
# blanked from 2 h into its rise, so the only clear columns are steep: they measure 30-42 px, not the line's 9.
CUT = dt.datetime(2026, 12, 15, 6)
rd = r.read_plume(FIX / "2026121506_CLN_snowcut.png", CUT, "CLN", LL["CLN"])
ps = rd["panels"]["snow_utah"]
check(not ps["below_zero"] and min(v for _, v, _ in ps["mean"].values()) > -10 / 497
      and "line width from the legend" in ps["mean"][0][2], f"steep-only panel uses the legend width: {ps['mean'][0]}")
# without a legend sample the steep width is all there is: the on-axis hours read below zero, are not stored,
# and the chart fails
with tempfile.TemporaryDirectory() as t:
    from PIL import Image as _I
    import numpy as _np
    a = _np.asarray(_I.open(FIX / "2026121506_CLN_snowcut.png").convert("RGB")).copy()
    f1 = r.find_frames(a.astype(int))[1]
    leg = r.find_legend(a.astype(int), f1)
    a[leg[1] + 1:leg[3], leg[0] + 1:leg[2]] = 255
    _I.fromarray(a).save(f"{t}/cutnoleg.png")
    rd2 = r.read_plume(f"{t}/cutnoleg.png", CUT, "CLN", LL["CLN"])
    p2 = rd2["panels"]["snow_utah"]
    check(len(p2["below_zero"]) >= 10 and not any(h in p2["mean"] for h in p2["below_zero"])
          and all(v >= -10 / 497 for _, v, _ in p2["mean"].values()), f"below-zero hours not stored: {p2['below_zero']}")
    ok, why = r.self_check(rd2, [dict(x, run_utc="2026121506") for x in part_a if x["run_utc"] == "2026121506"],
                           "2026121506", "CLN")
    check(not ok and "below zero" in why, f"a chart with a below-zero mean fails: {why}")

# --- self-check failing
rd = readings[("2026121518", "STORM")]
mine = [x for x in part_a if x["run_utc"] == "2026121518" and x["site"] == "STORM"]
ok, why = r.self_check(rd, [x for x in mine if x["member"] != "control"], "2026121518", "STORM")
check(not ok and "5 members" in why, f"member count differs: {why}")
shifted = [dict(x, value_in=f"{float(x['value_in']) + (0.12 if x['member'] == 'm004' else 0):.4f}") for x in mine]
ok, why = r.self_check(rd, shifted, "2026121518", "STORM")
check(not ok and "mean water" in why, f"a member set that is not the picture's fails: {why}")
ok, why = r.self_check(rd, [], "2026121518", "STORM")
check(not ok and "no data" in why, "no part A data")
moved = [dict(x, point_lat="40.4900") for x in mine]
ok, why = r.self_check(rd, moved, "2026121518", "STORM")
check(not ok and "grid point" in why, f"different grid point: {why}")
plume = mine + [dict(x, site="STORM-plume") for x in shifted]
ok, why = r.self_check(rd, plume, "2026121518", "STORM")
check(not ok, "the -plume point is used when present")
rows = r.plume_rows(rd, RUN, "STORM", LL["STORM"], False, why)
check(all(x["status"] == "unverified" and why in x["note"] for x in rows if x["member"].startswith(("mean", "vis"))),
      "unverified rows carry the reason")

# --- refusals
from PIL import Image  # noqa: E402
with tempfile.TemporaryDirectory() as t:
    im = Image.open(FIX / "2026121518_STORM.png")
    im.crop((0, 0, im.width, 700)).save(f"{t}/top.png")
    for path, run, code, ll, why in ((f"{t}/top.png", RUN, "STORM", LL["STORM"], "layout"),
                                     (FIX / "2026121518_STORM.png", RUN, "CLN", LL["CLN"], "km from"),
                                     (FIX / "2026121518_STORM.png", RUN - dt.timedelta(hours=6), "STORM",
                                      LL["STORM"], "does not match")):
        try:
            r.read_plume(path, run, code, ll)
            check(False, f"refusal expected ({why})")
        except r.Refused as e:
            check(why in str(e), f"refused for the wrong reason: {e}")
    # swap the two top panels: the titles no longer match the expected layout
    a = Image.open(FIX / "2026121518_STORM.png").convert("RGB")
    left, right = a.crop((0, 85, 992, 680)), a.crop((992, 85, 1984, 680))
    a.paste(right, (0, 85))
    a.paste(left, (992, 85))
    a.save(f"{t}/swap.png")
    try:
        r.read_plume(f"{t}/swap.png", RUN, "STORM", LL["STORM"])
        check(False, "swapped panels accepted")
    except r.Refused as e:
        check("panel title" in str(e), f"swapped panels refused for the wrong reason: {e}")

    # --- a damaged picture is refused with a logged reason, not an exception
    good = (FIX / "2026121518_STORM.png").read_bytes()
    for name, data in (("empty", b""), ("truncated", good[:len(good) // 3]),
                       ("html", b"<html><body>502 Bad Gateway</body></html>")):
        st = r.Store(f"{t}/{name}")
        d = pathlib.Path(t) / name / "plumes" / "rrfs" / "2026121518"
        d.mkdir(parents=True)
        (d / "STORM.png").write_bytes(data)
        st.put("2026121518", "A", None, copy.deepcopy(mine), [("*", "done", "test")])
        res = r.do_part_b(st, pathlib.Path(t) / name / "plumes", RUN, "STORM", LL["STORM"], RUN + dt.timedelta(hours=8))
        lines = [x for x in st.log("2026121518") if x["part"] == "B"]
        check(res == "done" and len(lines) == 1 and lines[0]["status"] == "refused"
              and "not a readable picture" in lines[0]["detail"], f"{name} picture: {lines}")
        check(not (pathlib.Path(t) / name / "rrfs" / "png").exists(), f"{name} picture: no shrunk copy")

    # --- a picture that never arrived gets an `absent` line once none can arrive (96 h); one that arrives is read
    st = r.Store(f"{t}/absent")
    pl = pathlib.Path(t) / "absent" / "plumes"
    (pl / "rrfs" / "2026121518").mkdir(parents=True)
    (pl / "rrfs" / "2026121518" / "STORM.png").write_bytes(good)
    st.put("2026121518", "A", None, copy.deepcopy(mine), [("*", "done", "test")])
    check(r.log_absent(st, pl, RUN, ["STORM", "CLN"], RUN + dt.timedelta(hours=50)) == [], "not before 96 h")
    check(r.log_absent(st, pl, RUN, ["STORM", "CLN"], RUN + dt.timedelta(hours=97)) == ["CLN"], "absent CLN only")
    check(not st.b_done("2026121518", "CLN") and st.b_absent("2026121518", "CLN")
          and "96 h" in st.log("2026121518")[-1]["detail"], "absent logged, and not counted as read")
    check(r.log_absent(st, pl, RUN, ["CLN"], RUN + dt.timedelta(hours=98)) == [], "absent logged once")
    (pl / "rrfs" / "2026121518" / "CLN.png").write_bytes(good)  # it turns up after all (e.g. a restored branch)
    st2 = r.Store(f"{t}/absent")
    res = r.do_part_b(st2, pl, RUN, "CLN", LL["STORM"], RUN + dt.timedelta(hours=99))
    lines = [x for x in st2.log("2026121518") if x["part"] == "B" and x["site"] == "CLN"]
    # (the STORM picture stands in under CLN's name, so the check has no part A for CLN: unverified, but read)
    check(res == "done" and [x["status"] for x in lines] == ["unverified"], f"a picture after `absent` is read: {lines}")
    check(r.log_absent(r.Store(f"{t}/x"), pathlib.Path(t) / "noplumes", RUN, ["CLN"], RUN + dt.timedelta(hours=100))
          == [], "no plumes checkout: nothing logged")
    # a picture arriving at 50 h is read like any other
    st3 = r.Store(f"{t}/late")
    pl3 = pathlib.Path(t) / "late" / "plumes"
    check(r.log_absent(st3, pl3, RUN, ["STORM"], RUN + dt.timedelta(hours=49)) == [], "nothing at 49 h")
    (pl3 / "rrfs" / "2026121518").mkdir(parents=True)
    (pl3 / "rrfs" / "2026121518" / "STORM.png").write_bytes(good)
    st3.put("2026121518", "A", None, copy.deepcopy(mine), [("*", "done", "test")])
    check(r.do_part_b(st3, pl3, RUN, "STORM", LL["STORM"], RUN + dt.timedelta(hours=50)) == "done"
          and st3.b_done("2026121518", "STORM"), "picture arriving at 50 h is read")

    # --- part B through the store: done once, shrunk 18z picture kept, never read back
    store = r.Store(t)
    store.put("2026121518", "A", None, copy.deepcopy(mine), [("*", "done", "test")])
    plumes = pathlib.Path(t) / "plumes" / "rrfs" / "2026121518"
    plumes.mkdir(parents=True)
    (plumes / "STORM.png").write_bytes((FIX / "2026121518_STORM.png").read_bytes())
    st = r.do_part_b(store, pathlib.Path(t) / "plumes", RUN, "STORM", LL["STORM"], RUN + dt.timedelta(hours=8))
    check(st == "done" and store.log("2026121518")[-1]["status"] == "verified", f"part B via store: {st}")
    png = pathlib.Path(t) / "rrfs" / "png" / "2026121518" / "STORM.png"
    check(png.exists() and Image.open(png).mode == "P" and len(Image.open(png).getcolors()) <= 64
          and Image.open(png).size == (1984, 1962), "shrunk 18z picture: 64-colour palette, full size")
    check(r.do_part_b(store, pathlib.Path(t) / "plumes", RUN, "STORM", LL["STORM"], RUN + dt.timedelta(hours=9))
          == "skipped", "part B not read twice")
    check(r.do_part_b(store, pathlib.Path(t) / "plumes", RUN, "CLN", LL["CLN"], RUN) == "absent", "absent picture")
    check(sorted(p.name for p in (pathlib.Path(t) / "rrfs").iterdir()) == ["20261215-log.csv", "20261215.csv", "png"],
          "writes only under rrfs/")

# ======================================================================= concurrent publishes
# Two jobs (say a backfill dispatch and the automatic run) start from the same commit of the branch and write
# overlapping units of one day file; keep_runs.yml has committed meanwhile. Both publish.
import subprocess  # noqa: E402


def sh(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout


with tempfile.TemporaryDirectory() as t:
    T = pathlib.Path(t)
    sh("git", "init", "-q", "--bare", "-b", "runs-x", str(T / "remote.git"))
    seed = T / "seed"
    sh("git", "clone", "-q", str(T / "remote.git"), str(seed))
    for d in (seed,):
        sh("git", "config", "user.name", "t", cwd=d)
        sh("git", "config", "user.email", "t@t", cwd=d)
    (seed / "runs").mkdir()
    (seed / "runs" / "a.json").write_text("{}")
    (seed / "README.md").write_text("keep_runs")
    sh("git", "checkout", "-q", "-b", "runs-x", cwd=seed)
    sh("git", "add", "-A", cwd=seed)
    sh("git", "commit", "-q", "-m", "seed", cwd=seed)
    sh("git", "push", "-q", "origin", "runs-x", cwd=seed)
    jobs = {}
    for name in ("one", "two"):
        sh("git", "clone", "-q", "--branch", "runs-x", str(T / "remote.git"), str(T / name))
        sh("git", "config", "user.name", name, cwd=T / name)
        sh("git", "config", "user.email", f"{name}@t", cwd=T / name)
        jobs[name] = r.Store(T / name)
    run2 = RUN + dt.timedelta(hours=6)
    grid = r.Grid(SITES)
    # job one: run 18z complete (done), run 00z with a missing file (pending)
    cl = r.Client(threads=2, base=r.BUCKET, opener=FakeBucket(["control", "m001"]), retries=1)
    r.do_part_a(jobs["one"], cl, grid, RUN, RUN + dt.timedelta(hours=8), ["m001"], stub_decoder)
    fb_p = FakeBucket(["control", "m001"], missing={r.file_path(run2, "m001", 60) + ".idx"})
    r.do_part_a(jobs["one"], r.Client(threads=2, base=r.BUCKET, opener=fb_p, retries=1), grid, run2,
                run2 + dt.timedelta(hours=8), ["m001"], stub_decoder)
    run3 = run2 + dt.timedelta(hours=6)  # only job one has this run (same day file as 00z)
    r.do_part_a(jobs["one"], cl, grid, run3, run3 + dt.timedelta(hours=8), ["m001"], stub_decoder)
    # job two: the same 18z run (same result) and 00z complete (done), so the 00z unit differs between the jobs
    cl = r.Client(threads=2, base=r.BUCKET, opener=FakeBucket(["control", "m001"]), retries=1)
    r.do_part_a(jobs["two"], cl, grid, RUN, RUN + dt.timedelta(hours=8), ["m001"], stub_decoder)
    r.do_part_a(jobs["two"], cl, grid, run2, run2 + dt.timedelta(hours=8), ["m001"], stub_decoder)
    # keep_runs commits in between
    (seed / "runs" / "b.json").write_text("{}")
    sh("git", "add", "-A", cwd=seed)
    sh("git", "commit", "-q", "-m", "keep_runs", cwd=seed)
    sh("git", "push", "-q", "origin", "runs-x", cwd=seed)
    check(r.publish(T / "two", "runs-x", "two") is True, "first publish")
    check(r.publish(T / "one", "runs-x", "one") is True, "second publish, after a conflict, merges by unit")
    final = T / "final"
    sh("git", "clone", "-q", "--branch", "runs-x", str(T / "remote.git"), str(final))
    check((final / "runs" / "a.json").exists() and (final / "runs" / "b.json").exists()
          and (final / "README.md").read_text() == "keep_runs", "keep_runs's files are untouched")
    check(r.rrfs_consistent(final / "rrfs"), "no duplicate rows and no unit in two states")
    fs = r.Store(final)
    for ru, job in (("2026121518", "two"), ("2026121600", "two"), ("2026121606", "one")):
        check(fs.a_done(ru) and not any(x["status"] == "pending" for x in fs.log(ru)), f"{ru}: the more final unit wins")
        check(len(fs.rows(ru)) == len(jobs[job].rows(ru)) == 2 * len(r.stored_leads(int(ru[8:]))) * 2 * 2,
              f"{ru}: rows complete")
    log = sh("git", "log", "--format=%s", cwd=final)
    check(log.splitlines()[0] == "one (merged 1 units after a concurrent publish)", f"the second job merged: {log.splitlines()[:3]}")
    # and the other order: the job with the less final unit publishes last and must not overwrite
    check(r.publish(T / "two", "runs-x", "two again") is False, "nothing new to publish")

    # review round 3, error 1: a repaired run (more rows, two gap lines) must not be replaced by a stale
    # clone's older copy (fewer rows, one gap line) that the stale job never wrote
    sh("git", "clone", "-q", "--branch", "runs-x", str(T / "remote.git"), str(T / "stale"))
    sh("git", "config", "user.name", "stale", cwd=T / "stale")
    sh("git", "config", "user.email", "s@t", cwd=T / "stale")
    stale = r.Store(T / "stale")
    sh("git", "clone", "-q", "--branch", "runs-x", str(T / "remote.git"), str(T / "fix"))
    sh("git", "config", "user.name", "fix", cwd=T / "fix")
    sh("git", "config", "user.email", "f@t", cwd=T / "fix")
    fix = r.Store(T / "fix")
    # the branch first gets a final run with a gap (m001 not listed: only the control's rows)
    sh("git", "clone", "-q", "--branch", "runs-x", str(T / "remote.git"), str(T / "base"))
    sh("git", "config", "user.name", "base", cwd=T / "base")
    sh("git", "config", "user.email", "b@t", cwd=T / "base")
    base = r.Store(T / "base")
    run4 = RUN + dt.timedelta(hours=18)  # 12z Dec 16: the same day file as the 00z and 06z runs above
    m004 = FakeBucket(["control"])
    r.do_part_a(base, r.Client(threads=2, base=r.BUCKET, opener=m004, retries=1), grid, run4,
                run4 + dt.timedelta(hours=60), ["m001"], stub_decoder)
    check(r.publish(T / "base", "runs-x", "gap run", touched=base.touched) is True, "published the run with a gap")
    sh("git", "pull", "-q", cwd=T / "stale")  # the stale job's tree now holds that one-gap copy
    sh("git", "pull", "-q", cwd=T / "fix")
    fix = r.Store(T / "fix")
    m004.members = ["control", "m001"]  # m001 posted late, still without two files
    m004.missing = {r.file_path(run4, "m001", 60) + ".idx", r.file_path(run4, "m001", 49) + ".idx"}
    r.do_part_a(fix, r.Client(threads=2, base=r.BUCKET, opener=m004, retries=1), grid, run4,
                run4 + dt.timedelta(hours=70), ["m001"], stub_decoder, reopen=True)
    ru4 = f"{run4:%Y%m%d%H}"
    n_fixed = len(fix.rows(ru4))
    check(n_fixed > len(base.rows(ru4)) and
          [x["status"] for x in fix.log(ru4)].count("gap") == 2, "the reopen repaired most of the run (two gaps left)")
    check(r.publish(T / "fix", "runs-x", "repaired", touched=fix.touched) is True, "repaired run published")
    # the stale job writes a different run of the same day file and publishes: a conflict
    run5 = RUN + dt.timedelta(hours=24)  # 18z Dec 16, also that day file and not on the branch yet
    r.do_part_a(stale, r.Client(threads=2, base=r.BUCKET, opener=FakeBucket(["control", "m001"]), retries=1), grid,
                run5, run5 + dt.timedelta(hours=8), ["m001"], stub_decoder)
    check(r.publish(T / "stale", "runs-x", "stale", touched=stale.touched) is True, "stale job published")
    chk = T / "chk"
    sh("git", "clone", "-q", "--branch", "runs-x", str(T / "remote.git"), str(chk))
    cs = r.Store(chk)
    check(len(cs.rows(ru4)) == n_fixed and [x["status"] for x in cs.log(ru4)].count("gap") == 2,
          f"the repaired run survives a stale job's publish: {len(cs.rows(ru4))} rows vs {n_fixed}")
    check(cs.a_done(f"{run5:%Y%m%d%H}") and r.rrfs_consistent(chk / "rrfs"), "the stale job's own run is in")

# --- merge ranks without git: rows first for part A; verified over unverified for part B; only touched units
with tempfile.TemporaryDirectory() as t:
    T = pathlib.Path(t)

    def arow(m, h, part="A", site="AAA", member=None):
        return {"run_utc": "2026121506", "site": site, "part": part, "member": member or m, "var": "apcp",
                "lead_h": str(h), "valid_utc": "", "value_in": "0.1", "file_value": "", "file_units": "",
                "point_lat": "", "point_lon": "", "point_km": "", "status": "ok", "note": ""}
    for only in (None, set()):  # rank alone, and the touched-units limit alone, each keep the published unit
        pub, old_ = r.Store(T / f"pub{only}"), r.Store(T / f"old{only}")
        pub.put("2026121506", "A", None, [arow(m, h) for m in ("control", "m004") for h in (1, 2, 5)],
                [("*", "gap", "m004 f060: file missing"), ("*", "gap", "m004 f055: file missing"), ("*", "done", "")])
        old_.put("2026121506", "A", None, [arow("control", h) for h in (1, 2, 5)],
                 [("*", "gap", "m004: member folder not listed"), ("*", "done", "")])
        r.merge_rrfs(T / f"old{only}" / "rrfs", T / f"pub{only}" / "rrfs", only)
        check(len(r.Store(T / f"pub{only}").rows("2026121506")) == 6, f"published unit kept (only={only})")
    pub, mine_ = r.Store(T / "pb"), r.Store(T / "mb")
    pub.put("2026121506", "B", "AAA", [arow("x", 60, "B", member="mean")], [("AAA", "unverified", "part A has no data")])
    mine_.put("2026121506", "B", "AAA", [arow("x", 60, "B", member="mean")], [("AAA", "verified", "ok")])
    r.merge_rrfs(T / "mb" / "rrfs", T / "pb" / "rrfs", mine_.touched)
    check([x["status"] for x in r.Store(T / "pb").log("2026121506")] == ["verified"], "verified beats unverified")
    r.merge_rrfs(T / "pb" / "rrfs", T / "mb" / "rrfs")
    pub2 = r.Store(T / "p2")
    pub2.put("2026121506", "B", "AAA", [arow("x", 60, "B", member="mean")], [("AAA", "verified", "ok")])
    old2 = r.Store(T / "o2")
    old2.put("2026121506", "B", "AAA", [], [("AAA", "absent", "none")])
    r.merge_rrfs(T / "o2" / "rrfs", T / "p2" / "rrfs", old2.touched)
    check([x["status"] for x in r.Store(T / "p2").log("2026121506")] == ["verified"], "absent never beats a reading")

# ======================================================================= resort points (header, RESORT POINTS)
import contextlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402

flow = {x["code"]: x for x in json.loads((HERE / "flow.json").read_text())["sites"]}
cfg = json.loads((HERE / "plumes.json").read_text())
pts = {x["code"]: (x["lat"], x["lon"]) for x in r.save_sites(cfg["rrfs_sites"], flow, cfg["rrfs_plume_points"])}
check({c for c in pts if c.endswith("-resort")} == {"CO070-resort", "SCEC2-resort", "CABTP-resort"}
      and all(pts[f"{c}-resort"] == (flow[c]["fcst_point"]["lat"], flow[c]["fcst_point"]["lon"])
              and pts[c] == (flow[c]["lat"], flow[c]["lon"]) for c in ("CO070", "SCEC2", "CABTP"))
      and "SMASS-plume" in pts and len(pts) == len(cfg["rrfs_sites"]) + 4, f"saved points from flow.json: {sorted(pts)}")
check(not any(c.endswith("-resort") for c in (x["code"] for x in r.save_sites(["AAA"], {"AAA": SITES[0]}, {}))),
      "a site without a fcst_point has no resort point")

WITH = SITES + [{"code": "AAA-resort", "lat": 40.1, "lon": -111.0}]
RU, FULL = "2026121518", 2 * NL * 2   # rows a site: 2 members x leads x 2 variables


def client(fb):
    return r.Client(threads=2, base=r.BUCKET, opener=fb, retries=1)


def old_run(where, fb=None, hours=60):
    """The 18z run as stored before the resort point existed."""
    st = r.Store(where)
    r.do_part_a(st, client(fb or FakeBucket(["control", "m001"])), r.Grid(SITES), RUN, RUN + dt.timedelta(hours=hours), ["m001"],
                stub_decoder)
    return st


def texts(where):
    return [(pathlib.Path(where) / "rrfs" / n).read_text().splitlines() for n in ("20261215.csv", "20261215-log.csv")]


def kept(before, after):
    """Every stored line still there, unchanged and in order."""
    return [[x for x in b if x in set(a)] for a, b in zip(before, after)] == before


with tempfile.TemporaryDirectory() as t:
    st = old_run(t)
    before = texts(t)
    fb = FakeBucket(["control", "m001"])
    check(r.do_part_a(st, client(fb), r.Grid(WITH), RUN, RUN + dt.timedelta(hours=70), ["m001"], stub_decoder) == "skipped"
          and r.do_part_a(st, client(fb), r.Grid(WITH), RUN, RUN + dt.timedelta(hours=70), ["m001"], stub_decoder, reopen=True)
          == "skipped" and not fb.calls and texts(t) == before, "a done run without the resort point is not fetched again by itself")
    # a file missing during the fill, and stored values that no longer match the file
    fb = FakeBucket(["control", "m001"], missing={r.file_path(RUN, "m001", 42) + ".idx"})
    changed = lambda *x: {c: v + (c == "AAA") for c, v in stub_decoder(*x).items()}  # noqa: E731
    check(r.do_fill(st, "A", client(fb), r.Grid(WITH), RUN, changed) == "partial", "a fill with a file missing is partial")
    part = texts(t)
    fill = [x for x in part[1] if ",fill," in x]
    check(kept(before, part) and len(part[0]) == len(before[0]) + FULL - 2 and len(part[1]) == len(before[1]) + 1,
          "a partial fill adds rows and one line; every stored row and log line stays")
    check(f"{FULL - 2} rows added at AAA-resort" in fill[0] and "still missing: 2 rows at AAA-resort (m001 f042: file missing)" in fill[0]
          and f"{FULL - 2} stored values differ" in fill[0], f"the fill line says what happened: {fill}")
    check(not any("list-type" in u for u in fb.calls) and r.Store(t).a_done(RU), "a fill lists no members; the run stays done")
    fb = FakeBucket(["control", "m001"])
    check(r.do_fill(r.Store(t), "A", client(fb), r.Grid(WITH), RUN, stub_decoder) == "filled"
          and len(fb.calls) == 3 and all(r.file_path(RUN, "m001", 42) in u for u in fb.calls), "a rerun fetches only what is missing")
    full = texts(t)
    check(kept(part, full) and len(full[0]) == len(before[0]) + FULL and r.rrfs_consistent(pathlib.Path(t) / "rrfs"),
          "then the run is complete and consistent")
    n = len(fb.calls)
    check(r.do_fill(r.Store(t), "A", client(fb), r.Grid(WITH), RUN, stub_decoder) == "skipped" and len(fb.calls) == n
          and texts(t) == full, "a run that lacks nothing costs no request")

with tempfile.TemporaryDirectory() as t:   # a network error part-way stores nothing
    st = old_run(t)
    before = texts(t)

    class Down(FakeBucket):
        def __call__(self, req):
            if ".f042." in req.full_url and not req.full_url.endswith(".idx"):
                self.calls.append(req.full_url)
                raise RuntimeError("down")
            return super().__call__(req)
    try:
        r.do_fill(st, "A", client(Down(["control", "m001"])), r.Grid(WITH), RUN, stub_decoder)
        check(False, "a network error must stop the fill")
    except RuntimeError:
        pass
    check(texts(t) == before and not r.Store(t).root.joinpath("README.md").exists(), "a fill cut off by the network changes no file")

with tempfile.TemporaryDirectory() as t:   # a done run with a gap: reopen retries the gap only; the fill leaves gaps alone
    gone = {r.file_path(RUN, "m001", 42) + ".idx"}
    st = old_run(t, FakeBucket(["control", "m001"], missing=gone))
    fb = FakeBucket(["control", "m001"], missing=gone)
    check(r.do_fill(st, "A", client(fb), r.Grid(WITH), RUN, stub_decoder) == "filled" and not any(".f042." in u and "m001" in u for u in fb.calls),
          "a record no site holds is a gap: the fill does not ask for it")
    check([x["status"] for x in st.log(RU)].count("gap") == 1 and [x["status"] for x in st.log(RU)].count("members") == 1,
          "the gap and members lines stay after a fill")
    fb = FakeBucket(["control", "m001"])
    r.do_part_a(st, client(fb), r.Grid(WITH), RUN, RUN + dt.timedelta(hours=90), ["m001"], stub_decoder, reopen=True)
    check(len(st.rows(RU)) == 3 * FULL and any(x["status"] == "fill" for x in st.log(RU)), "reopen after a fill: complete, fill line kept")
with tempfile.TemporaryDirectory() as t:
    st = old_run(t, FakeBucket(["control", "m001"], missing=gone))
    fb = FakeBucket(["control", "m001"])
    check(r.do_part_a(st, client(fb), r.Grid(WITH), RUN, RUN + dt.timedelta(hours=90), ["m001"], stub_decoder, reopen=True) == "done"
          and sum(not u.endswith(".idx") and "list-type" not in u for u in fb.calls) == 2,
          "reopen_gaps on a run without the resort point fetches the gap's two records, not the whole run")

with tempfile.TemporaryDirectory() as t:   # pending when the resort point is added
    st = old_run(t, FakeBucket(["control", "m001"], missing=gone), hours=6)
    before = texts(t)[0]
    check(not st.a_done(RU) and r.do_fill(st, "A", client(FakeBucket([])), r.Grid(WITH), RUN, stub_decoder) == "skipped",
          "a pending run is not the fill's: the next check does it")
    check(r.do_part_a(st, client(FakeBucket(["control", "m001"])), r.Grid(WITH), RUN, RUN + dt.timedelta(hours=9), ["m001"], stub_decoder)
          == "done" and len(st.rows(RU)) == 3 * FULL and [x for x in texts(t)[0] if x in set(before)] == before,
          "a run pending at the change ends done with the resort's rows, its stored rows unchanged")

with tempfile.TemporaryDirectory() as t:   # a filled unit in a merge, either way round
    T = pathlib.Path(t)
    for name in ("plain", "filled"):
        old_run(T / name)
    st = r.Store(T / "filled")
    r.do_fill(st, "A", client(FakeBucket(["control", "m001"], missing=gone)), r.Grid(WITH), RUN, stub_decoder)
    want = texts(T / "filled")
    r.merge_rrfs(T / "plain" / "rrfs", T / "filled" / "rrfs", {(RU, "A", "*")})
    check(texts(T / "filled") == want, "an unfilled copy never replaces a published fill")
    r.merge_rrfs(T / "filled" / "rrfs", T / "plain" / "rrfs", st.touched)
    check(texts(T / "plain") == want and r.rrfs_consistent(T / "plain" / "rrfs"), "a partial fill survives a merge, rows and lines")

# --- the flag: refused without --from; only it runs the fill, for parts A and H; the workflow passes it
with tempfile.TemporaryDirectory() as t:
    base = ["run", "--out", t, "--sites", str(HERE / "flow.json"), "--plumes-cfg", str(HERE / "plumes.json"), "--now", "2026122218"]
    seen, real = [], (r.do_part_a, r.do_part_h, r.do_fill)
    r.do_part_a = r.do_part_h = lambda *a, **k: "skipped"
    r.do_fill = lambda st, part, cl, grid, run: seen.append((f"{run:%d%H}", part, "CO070-resort" in {
        x["code"] for x in (grid.sites if part == "A" else grid.points)})) or "skipped"
    dated = base + ["--from", "2026-12-20", "--to", "2026-12-20"]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
        try:
            r.main(base + ["--from", "", "--fill-points"])
            code = 0
        except SystemExit as e:
            code = e.code
        r.main(base)
        r.main(dated)
        unasked = list(seen)
        r.main(dated + ["--fill-points"])
    check(code == 2 and "needs --from" in err.getvalue() and not unasked,
          "--fill-points without --from is refused, and nothing is filled without the flag")
    r.do_part_a, r.do_part_h, r.do_fill = real
    check(sorted(seen) == [("2000", "A", True), ("2006", "A", True), ("2006", "H", True), ("2012", "A", True), ("2012", "H", True),
                           ("2018", "A", True), ("2018", "H", True)], f"the flag fills parts A and H of the range: {seen}")
yml = (HERE.parent / ".github" / "workflows" / "rrfs_save.yml").read_text()
check("      fill_points:\n" in yml and "${{ inputs.fill_points && '--fill-points' || '' }}" in yml, "the workflow has the input")

print("rrfs_save: all checks passed")
