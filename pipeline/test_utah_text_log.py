#!/usr/bin/env python3
"""Tests for the posting-time rows in publish-times.csv: fetch_utah_text.py's text rows, fetch_plumes.py's per-site rows (run: python3 pipeline/test_utah_text_log.py)."""
import contextlib, datetime as dt, email.message, io, json, os, pathlib, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_plumes
import fetch_utah_text as fu

HEADER = "product,run,first_last_modified,first_fetched,sites_at_first_seen"
now = dt.datetime.now(dt.timezone.utc)
RUN = (now - dt.timedelta(hours=24)).replace(hour=0, minute=0, second=0, microsecond=0)
RC = RUN.strftime("%Y%m%d%H")


def page(run):
    """A whole Alta page for one run: six tables, two steps."""
    steps = [run + dt.timedelta(hours=h) for h in (6, 12)]
    head = "".join(f"<th>{t.astimezone(fu.MT):%I %p %a %d %b %Y}</th>" for t in steps)
    body = "".join(f"<tr><td>{r}</td><td>0.1</td><td>0.2</td></tr>" for r in fu.ROWS)
    return (f"Guidance for Alta-Collins [x] Initialized {run:%H%M} UTC {run.day} {run:%b %Y}"
            + f"<table><tr><th></th>{head}</tr>{body}</table>" * len(fu.TABLES))


class Resp(io.BytesIO):
    status = 200

    def __init__(self, text, last_modified):
        super().__init__(text.encode())
        self.headers = email.message.Message()
        if last_modified:
            self.headers["Last-Modified"] = last_modified


def check(root, run, last_modified):
    """One run of the script on a faked site (the lake page fails to parse). Returns what it printed."""
    def urlopen(req, timeout=None, context=None):
        return Resp(page(run) if req.full_url == fu.ALTA_URL else "none", last_modified)
    real, fu.urllib.request.urlopen, sys.argv = fu.urllib.request.urlopen, urlopen, ["x", str(root)]
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            fu.main()
    finally:
        fu.urllib.request.urlopen = real
    return out.getvalue()


def rows(root):
    return (root / "publish-times.csv").read_text().splitlines()


LM = "Mon, 21 Dec 2026 16:06:21 GMT"
LATER = "Mon, 21 Dec 2026 19:30:00 GMT"
with tempfile.TemporaryDirectory() as tmp:
    # new run: one row in the file's own columns, after the rows already there, under a product that is not a picture's
    a = pathlib.Path(tmp, "a")
    a.mkdir()
    pictures = [HEADER, f"ens,{RC},2026-12-21T15:42Z,2026-12-21T16:11+00:00,9"]
    (a / "publish-times.csv").write_text("\n".join(pictures) + "\n")
    check(a, RUN, LM)
    got = rows(a)
    assert got[:2] == pictures and len(got) == 3, got
    product, run, posted, fetched, sites = got[2].split(",")
    assert (product, run, posted, sites) == ("alta-text", RC, "2026-12-21T16:06Z", "1"), got[2]
    assert product not in fetch_plumes.PRODUCTS
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d\+00:00", fetched), fetched
    assert abs((dt.datetime.fromisoformat(fetched) - now).total_seconds()) < 300, fetched

    # same run again, re-posted with a later Last-Modified: the first row stands, also when the run file is gone
    check(a, RUN, LATER)
    assert rows(a) == got, rows(a)
    (a / "text" / "alta" / f"{RC}.json").unlink()
    check(a, RUN, LATER)
    assert rows(a) == got, rows(a)

    # a run archived before the log had it gets no row (its first fetch time is not known)
    (a / "publish-times.csv").write_text("\n".join(pictures) + "\n")
    check(a, RUN, LATER)
    assert rows(a) == pictures, rows(a)

    # missing or unreadable header: blank cell, fetch time kept, header line written when the file is new
    for i, lm in enumerate((None, "yesterday")):
        b = pathlib.Path(tmp, f"b{i}")
        check(b, RUN, lm)
        got = rows(b)
        assert got[0] == HEADER and len(got) == 2, got
        assert re.fullmatch(rf"alta-text,{RC},,\d{{4}}-\d\d-\d\dT\d\d:\d\d\+00:00,1", got[1]), got

    # unwritable log (a folder in its place): said aloud, and the run and its page are saved as usual, not as failed
    c = pathlib.Path(tmp, "c")
    (c / "publish-times.csv").mkdir(parents=True)
    out = check(c, RUN, LM)
    assert "::warning::Alta text: posting time" in out and "Alta text: failed" not in out, out
    assert json.loads((c / "text" / "alta" / f"{RC}.json").read_text())["run"] == RC
    assert "The fetch at" not in (c / "latest" / "alta.md").read_text()

    # pruning old run files leaves their rows alone
    d = pathlib.Path(tmp, "d")
    old = RUN - dt.timedelta(days=fu.KEEP_DAYS + 5)
    check(d, old, LM)
    assert not (d / "text" / "alta" / f"{old:%Y%m%d%H}.json").exists()
    check(d, RUN, LM)
    assert [r.split(",")[1] for r in rows(d)[1:]] == [f"{old:%Y%m%d%H}", RC], rows(d)

    # fetch_plumes.py, the file's other writer and only reader, keeps these rows and adds no picture for them
    cfg = pathlib.Path(tmp, "cfg.json")
    cfg.write_text(json.dumps({"ensemble_sites": [], "rrfs_sites": []}))
    before = rows(d)
    sys.argv = ["x", str(cfg), str(d)]
    with contextlib.redirect_stdout(io.StringIO()):
        fetch_plumes.main()
    assert rows(d) == before, rows(d)

    # fetch_plumes.py logs each site's own times: two of three sites first, the third an hour later
    p = pathlib.Path(tmp, "p")
    p.mkdir()
    cfg.write_text(json.dumps({"ensemble_sites": ["AAA", "BBB", "CCC"], "rrfs_sites": []}))
    prun = next(r for r in fetch_plumes.candidate_runs(now, (0, 12)) if now - r >= dt.timedelta(hours=10)).strftime("%Y%m%d%H")
    site_lm = {"AAA": "Mon, 21 Dec 2026 16:24:25 GMT", "BBB": "not a date"}
    real = fetch_plumes.fetch
    fetch_plumes.fetch = lambda url: next(((b"x", v) for c, v in site_lm.items() if f"_{c}{prun}" in url), (None, None))

    def plumes_check():
        sys.argv = ["x", str(cfg), str(p)]
        with contextlib.redirect_stdout(io.StringIO()):
            fetch_plumes.main()
        return [r.split(",") for r in rows(p)]
    got = plumes_check()
    assert ",".join(got[0]) == HEADER and [r[0] for r in got[1:]] == ["ens", "ens-AAA", "ens-BBB"], got
    assert got[1][2] == got[2][2] == "2026-12-21T16:24Z" and got[1][4] == "2" and got[3][2] == "", got
    assert all(len(r) == 5 and r[4] == "1" and abs((dt.datetime.fromisoformat(r[3]) - now).total_seconds()) < 300
               for r in got[2:]), got
    site_lm["CCC"] = "Mon, 21 Dec 2026 17:30:00 GMT"
    later = plumes_check()
    assert later[:4] == got and [r[:3] for r in later[4:]] == [["ens-CCC", prun, "2026-12-21T17:30Z"]], later
    assert plumes_check() == later, "a check with nothing new must log nothing"
    # pictures archived before the site rows began: their Last-Modified is known, their arrival is not
    m = json.loads((p / "manifest.json").read_text())
    for e in m["products"]["ens"]["runs"][prun].values():
        del e["arrived"]
    (p / "manifest.json").write_text(json.dumps(m))
    (p / "publish-times.csv").write_text("\n".join([HEADER, ",".join(got[1])]) + "\n")
    assert [r[2:] for r in plumes_check()[2:]] == [["2026-12-21T16:24Z", "", "1"], ["", "", "1"], ["2026-12-21T17:30Z", "", "1"]]
    fetch_plumes.fetch = real

    # the log lost after sites arrived at two checks (a real check at a faked clock): the rebuilt "ens" row is the first
    # check's own again, so neither it nor a late site's own row can show the late site up by 10:00 MT (17Z)
    import score_forecasts as sf
    real_dt, clock = fetch_plumes.dt, [None]

    class Clock(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return clock[0]
    fetch_plumes.dt = type("dt", (), {**vars(dt), "datetime": Clock})
    codes = ["CLN", "JHRV", "GTFM", "STORM", "KSBS", "CABTP", "SCEC2", "CO070", "SMASS"]
    cfg.write_text(json.dumps({"ensemble_sites": codes, "rrfs_sites": []}))
    issue, q = dt.datetime(2026, 12, 21, 17, tzinfo=dt.timezone.utc), 0
    for first in (["CLN"], codes[:1] + codes[2:]):          # one site early; all but Jackson early
        p, q = pathlib.Path(tmp, f"q{q}"), q + 1
        p.mkdir()

        def at(h, m, up):
            clock[0] = dt.datetime(2026, 12, 21, h, m, tzinfo=dt.timezone.utc)
            fetch_plumes.fetch = lambda url: next(((b"x", up[c]) for c in up if f"_{c}2026122100" in url), (None, None))
            return plumes_check()
        up = {c: "Mon, 21 Dec 2026 15:00:00 GMT" for c in first}
        wrote = next(r for r in at(15, 11, up) if r[0] == "ens")
        at(18, 11, {**{c: "Mon, 21 Dec 2026 17:50:00 GMT" for c in codes}, **up})
        (p / "publish-times.csv").unlink()
        back = at(19, 11, {})
        assert [r for r in back if r[0] == "ens"] == [wrote] and wrote[4] == str(len(first)), back
        assert len(back) == 11, back                        # header, "ens", nine sites
        (p / "nob.csv").write_text("run,latest_utc,pictures_utc\n")
        say = lambda c: sf.utah_unposted("2026122100", issue, sf.load_posts(p / "publish-times.csv", p / "nob.csv", c))   # noqa: E731
        assert say("CLN") is None and say("JHRV") == sf.UTAH_LATE, (say("CLN"), say("JHRV"))
        (p / "publish-times.csv").write_text("\n".join(",".join(r) for r in back if r[0] != "ens-JHRV") + "\n")
        assert say("JHRV") == sf.UTAH_UNSHOWN, "no site row: the rebuilt 'ens' row proves nothing for a site that came later"
    fetch_plumes.dt, fetch_plumes.fetch = real_dt, real

print("ok")
