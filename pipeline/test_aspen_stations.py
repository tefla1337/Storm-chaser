#!/usr/bin/env python3
"""Tests for aspen_stations.py (run: python3 pipeline/test_aspen_stations.py). Real pages in pipeline/fixtures/aspen/."""
import csv
import datetime as dt
import gzip
import http.server
import os
import pathlib
import subprocess
import sys
import tempfile
import threading

sys.path.insert(0, os.path.dirname(__file__))
import aspen_stations as A

UTC = dt.timezone.utc
FIX = pathlib.Path(__file__).parent / "fixtures" / "aspen"
T0 = dt.datetime(2026, 12, 16, 16, 34, tzinfo=UTC)


def fx(page, stamp="20261216T1634Z"):
    return (FIX / f"{page}-{stamp}.html").read_text()


def rows(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def cell(cells, date, time, group, column):
    [v] = [c[5] for c in cells if c[:4] == (date, time, group, column)]
    return v


# ---- parser on the real pages
for page, ngroups, ncols in (("snowmass", 7, 49), ("highlands", 7, 38)):
    cells, refreshed = A.parse(page, fx(page))
    hours = sorted({c[:2] for c in cells})
    assert len(hours) == 25 and hours[0] == ("12/15", "09:00") and hours[-1] == ("12/16", "09:00"), hours
    assert len(cells) == 25 * ncols
    assert len({c[2] for c in cells}) == ngroups
    assert refreshed == "2026-12-16 09:05"

sm, _ = A.parse("snowmass", fx("snowmass"))
assert cell(sm, "12/15", "09:00", "Timbline", "Tot Snow") == "29"           # value as printed
assert cell(sm, "12/15", "09:00", "Timbline", "Baro") == "30.21"
assert cell(sm, "12/15", "11:00", "Timbline Snow", "HN 1hr") == "-0.1"      # sign kept, nothing derived
assert cell(sm, "12/15", "09:00", "Burn", "Wind") == ""                      # "-" is missing, not zero
assert [c for c in sm if c[2] == "Timbline" and c[3] == "Tot Snow"][0][4] == "in"   # unit kept
filled24 = sorted({c[:2] for c in sm if c[2] == "Timbline Snow" and c[3] == "HN 24hr" and c[5] != ""})
assert filled24 == [("12/16", "06:00")], filled24                           # 24 h block on the 06:00 row only
filled12 = sorted({c[:2] for c in sm if c[2] == "Timbline Snow" and c[3] == "HN 12hr" and c[5] != ""})
assert filled12 == [("12/15", "18:00"), ("12/16", "06:00")], filled12
assert cell(sm, "12/16", "06:00", "Timbline Snow", "Dens 24hr") == "9"
hl, _ = A.parse("highlands", fx("highlands"))
filled7 = sorted({c[:2] for c in hl if c[2] == "N.Woods 7am" and c[5] != ""})
assert filled7 == [("12/16", "07:00")], filled7                             # 7 am group on the 07:00 row only
assert cell(hl, "12/16", "07:00", "N.Woods 7am", "7am HN") == "3.69"
assert cell(hl, "12/16", "07:00", "Cloud 9 7am", "7am HN") == ""

# ---- layout changes fail loudly
html = fx("snowmass")
bad = {
    "column gone": html.replace('<th>Albedo</th>', '', 1),
    "column renamed": html.replace('<th>Albedo</th>', '<th>Albedo2</th>', 1),
    "unit changed": html.replace('Baro<span class="units">inHg</span>', 'Baro<span class="units">hPa</span>', 1),
    "group gone": html.replace('<th colspan="6">ElkCamp</th>', '', 1),
    "group added": html.replace('<th colspan="9">Timbline Snow</th>', '<th colspan="9">Timbline Snow</th><th>X</th>', 1),
    "second table": html.replace("</table>", "</table><table><tr><td>1</td></tr></table>", 1),
    "no table": html.replace("<table>", "<div>").replace("</table>", "</div>"),
    "short row": html.replace("<td>30.21</td>", "", 1),
    "date format": html.replace("<td>12/15</td>", "<td>2026-12-15</td>", 1),
}
for why, h in bad.items():
    try:
        A.parse("snowmass", h)
    except A.LayoutError:
        continue
    raise AssertionError(f"layout change not caught: {why}")

# ---- year from the fetch time, turn of the year
assert A.resolve_year("12/16", T0) == 2026
assert A.resolve_year("12/31", dt.datetime(2027, 1, 1, 5, tzinfo=UTC)) == 2026
assert A.resolve_year("01/01", dt.datetime(2026, 12, 31, 23, tzinfo=UTC)) == 2027
assert A.resolve_year("02/29", dt.datetime(2028, 3, 1, tzinfo=UTC)) == 2028

with tempfile.TemporaryDirectory() as t:
    root = pathlib.Path(t) / "aspen"
    turned = fx("snowmass").replace("<td>12/15</td>", "<td>12/31</td>").replace("<td>12/16</td>", "<td>01/01</td>")
    c, _ = A.parse("snowmass", turned)
    A.merge(root, "snowmass", c, dt.datetime(2027, 1, 1, 16, 34, tzinfo=UTC))
    dec, jan = rows(root / "snowmass-2026-12.csv"), rows(root / "snowmass-2027-01.csv")
    assert {r["year"] for r in dec} == {"2026"} and {r["date"] for r in dec} == {"12/31"}
    assert {r["year"] for r in jan} == {"2027"} and {r["date"] for r in jan} == {"01/01"}
    assert A.gaps(root, "snowmass") == []                                    # no false gap across the year

# ---- merge: re-read, revised value, filled value, dropped hour, gaps
with tempfile.TemporaryDirectory() as t:
    root = pathlib.Path(t) / "aspen"
    n, gap = A.merge(root, "snowmass", sm, T0)
    assert n["new"] == len(sm) and gap == []
    f = root / "snowmass-2026-12.csv"
    first = rows(f)
    assert len(first) == len(sm)
    r0 = first[0]
    assert r0["tz"] == "unstated" and r0["year"] == "2026" and r0["fetched_utc"] == "2026-12-16T16:34Z"
    assert r0["date"] == "12/15" and r0["time"] == "09:00"                     # printed clock, not converted
    assert next(r for r in first if r["group"] == "Burn" and r["column"] == "Wind")["value"] == ""
    n, _ = A.merge(root, "snowmass", sm, T0 + dt.timedelta(hours=1))
    assert n["new"] == 0 and n["same"] == len(sm) and not (root / "revised.csv").exists()
    assert rows(f) == first                                                  # a re-read changes nothing

    T1 = T0 + dt.timedelta(hours=2)
    changed = [c if c[:4] != ("12/15", "09:00", "Timbline", "Baro") else c[:5] + ("30.99",) for c in sm]
    changed = [c if c[:4] != ("12/15", "09:00", "Burn", "Wind") else c[:5] + ("7",) for c in changed]
    n, _ = A.merge(root, "snowmass", changed, T1)
    assert n["changed"] == 1 and n["filled"] == 1, n
    now = {(r["date"], r["time"], r["group"], r["column"]): r for r in rows(f)}
    assert now[("12/15", "09:00", "Timbline", "Baro")]["value"] == "30.21"     # first value kept
    assert now[("12/15", "09:00", "Burn", "Wind")]["value"] == "7"             # missing takes the later value
    rev = rows(root / "revised.csv")
    assert [(r["column"], r["stored_value"], r["page_value"], r["kind"]) for r in rev] == \
        [("Baro", "30.21", "30.99", "changed"), ("Wind", "", "7", "filled")], rev
    A.merge(root, "snowmass", changed, T1 + dt.timedelta(hours=1))
    assert len(rows(root / "revised.csv")) == 2                               # each difference written once

    later = [c for c in sm if c[:2] != ("12/15", "09:00")]                    # the page has moved on
    A.merge(root, "snowmass", later, T1)
    assert len(rows(f)) == len(sm)                                            # the stored hour is kept
    assert ("12/15", "09:00", "Timbline", "Tot Snow") in {(r["date"], r["time"], r["group"], r["column"]) for r in rows(f)}

# ---- a real re-read an hour later: one new hour, the hour gone from the page is kept, nothing revised
for page, ncols in (("snowmass", 49), ("highlands", 38)):
    with tempfile.TemporaryDirectory() as t:
        root = pathlib.Path(t) / "aspen"
        c1, _ = A.parse(page, fx(page))
        c2, _ = A.parse(page, fx(page, "20261216T1706Z"))
        assert ("12/15", "09:00") not in {c[:2] for c in c2}
        A.merge(root, page, c1, T0)
        n, gap = A.merge(root, page, c2, dt.datetime(2026, 12, 16, 17, 6, tzinfo=UTC))
        assert n == {"new": ncols, "filled": 0, "changed": 0, "same": 24 * ncols} and gap == [], n
        assert len(rows(root / f"{page}-2026-12.csv")) == 26 * ncols

with tempfile.TemporaryDirectory() as t:
    root = pathlib.Path(t) / "aspen"
    holed = [c for c in sm if c[:2] != ("12/16", "02:00")]
    _, gap = A.merge(root, "snowmass", holed, T0)
    assert gap == [dt.datetime(2026, 12, 16, 2, 0)], gap
    _, gap = A.merge(root, "snowmass", sm, T0)                                # a later read fills it
    assert gap == []

# ---- apply: one page's layout change keeps the other; raw kept; log; prune; throttle
with tempfile.TemporaryDirectory() as t:
    root = pathlib.Path(t) / "aspen"
    old = root / "raw" / "snowmass-20261201T0000Z.html.gz"
    old.parent.mkdir(parents=True)
    old.write_bytes(b"x")
    keep = root / "raw" / "snowmass-20261212T0000Z.html.gz"
    keep.write_bytes(b"x")
    res = {"snowmass": {"fetched": T0, "html": bad["column gone"], "last_modified": "", "error": None},
           "highlands": {"fetched": T0, "html": fx("highlands"), "last_modified": "Wed, 16 Dec 2026 16:05:24 GMT",
                         "error": None}}
    failed = A.apply(root, res, T0)
    assert failed == ["snowmass"]
    assert not list(root.glob("snowmass-*.csv"))                              # nothing stored for the bad page
    assert len(rows(root / "highlands-2026-12.csv")) == len(hl)               # the other page saved
    log = rows(root / "log.csv")
    assert [(r["page"], r["status"]) for r in log] == [("snowmass", "failed"), ("highlands", "ok")], log
    assert "layout changed" in log[0]["detail"]
    assert "refreshed=2026-12-16 09:05" in log[1]["detail"] and "16:05:24 GMT" in log[1]["detail"]
    raw = root / "raw" / "snowmass-20261216T1634Z.html.gz"
    assert gzip.decompress(raw.read_bytes()).decode() == bad["column gone"]    # raw kept to repair from
    assert not old.exists() and keep.exists()                                 # 7-day pruning
    assert (root / "README.md").read_text().startswith("# Aspen station pages")
    assert "Nothing here is scored" in (root / "README.md").read_text()

    # throttle: snowmass has never saved ok, so a run is due
    assert A.due(root, T0 + dt.timedelta(hours=1), 5)
    res2 = {p: {"fetched": T0, "html": fx(p), "last_modified": "", "error": None} for p in A.PAGES}
    assert A.apply(root, res2, T0) == []
    assert not A.due(root, T0 + dt.timedelta(hours=4, minutes=59), 5)
    assert A.due(root, T0 + dt.timedelta(hours=5), 5)
    fail = {"highlands": {"fetched": T0 + dt.timedelta(hours=1), "html": None, "error": "fetch: HTTP 403"}}
    assert A.apply(root, fail, T0) == ["highlands"]
    assert not A.due(root, T0 + dt.timedelta(hours=2), 5)                     # a failure does not reset the clock
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost"

# ---- fetch: no redirect following, block and challenge pages refused
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/redirect":
            self.send_response(302)
            self.send_header("Location", "/login")
            self.end_headers()
        else:
            body = b"<html>Please complete the CAPTCHA</html>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(body)

    def log_message(self, *a):
        pass


srv = http.server.HTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}"
for path, want in (("/redirect", "HTTP 302"), ("/page", "unexpected address")):
    try:
        A.fetch(base + path)
    except A.FetchError as e:
        assert want in str(e), e
    else:
        raise AssertionError(path)
srv.shutdown()
for body, why in (("<html>captcha</html>", "captcha"), ("<html>Incapsula incident ID</html>", "incident")):
    try:
        A.vet(200, A.PAGES["snowmass"], "text/html", body)
    except A.FetchError:
        pass
    else:
        raise AssertionError(why)
A.vet(200, A.PAGES["snowmass"], "text/html; charset=utf-8", fx("snowmass"))    # the real page passes

# ---- publish beside other writers of obs
def g(*a, cwd=None):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    remote, seed, mine, other = t / "remote.git", t / "seed", t / "mine", t / "other"
    g("init", "-q", "--bare", "-b", "obs", str(remote))
    g("init", "-q", "-b", "obs", str(seed))
    for d in (seed,):
        g("config", "user.email", "t@t", cwd=d); g("config", "user.name", "t", cwd=d)
    (seed / "latest").mkdir()
    (seed / "latest" / "obs.md").write_text("snotel\n")
    (seed / "README.md").write_text("obs readme\n")
    g("add", "-A", cwd=seed); g("commit", "-q", "-m", "obs", cwd=seed)
    g("push", "-q", str(remote), "obs", cwd=seed)
    g("clone", "-q", "--depth", "1", "-b", "obs", f"file://{remote}", str(mine))
    g("config", "user.email", "t@t", cwd=mine); g("config", "user.name", "t", cwd=mine)

    # obs.yml publishes after our checkout: a new root commit, force-pushed
    (seed / "latest" / "obs.md").write_text("snotel 2\n")
    g("add", "-A", cwd=seed); g("commit", "-q", "--amend", "-m", "obs 2", cwd=seed)
    g("push", "-q", "--force", str(remote), "obs", cwd=seed)

    # and another writer pushes between our fetch and our push once: the first push is rejected
    real_apply, calls = A.apply, []

    def racing_apply(root, results, now):
        calls.append(1)
        if len(calls) == 1:
            (seed / "latest" / "scorecard.md").write_text("scores\n")
            g("add", "-A", cwd=seed); g("commit", "-q", "-m", "obs 3", cwd=seed)
            g("push", "-q", str(remote), "obs", cwd=seed)
        return real_apply(root, results, now)

    A.apply = racing_apply
    A.time.sleep = lambda s: None
    res = {p: {"fetched": T0, "html": fx(p), "last_modified": "", "error": None} for p in A.PAGES}
    assert A.publish(mine, "obs", res, T0) == []
    A.apply = real_apply
    assert len(calls) == 2                                                    # retried after the rejection
    g("clone", "-q", "-b", "obs", f"file://{remote}", str(other))
    assert (other / "latest" / "obs.md").read_text() == "snotel 2\n"           # other writers' files intact
    assert (other / "latest" / "scorecard.md").read_text() == "scores\n"
    assert (other / "README.md").read_text() == "obs readme\n"
    changed = g("diff", "--name-only", "HEAD~1", "HEAD", cwd=other).split()
    assert changed and all(p.startswith("aspen/") for p in changed), changed   # only aspen/ written
    assert len(rows(other / "aspen" / "snowmass-2026-12.csv")) == len(sm)
    log = rows(other / "aspen" / "log.csv")
    assert [r["status"] for r in log] == ["ok", "ok"]                         # logged once despite the retry
    assert A.publish(mine, "obs", res, T0) == [] and g("rev-parse", "HEAD", cwd=mine) == g("rev-parse", "origin/obs", cwd=mine)

# ---- obs.yml force-pushes obs from its own checkout, so it and this lane must share one concurrency group
def concurrency_group(name):
    text = (pathlib.Path(__file__).parent.parent / ".github" / "workflows" / name).read_text(encoding="utf-8")
    lines = text.splitlines()
    i = lines.index("concurrency:")                                            # top-level block, not a job's
    [group] = [ln.split(":", 1)[1].strip() for ln in lines[i + 1:i + 3] if ln.strip().startswith("group:")]
    return group

assert concurrency_group("obs.yml") == concurrency_group("aspen_stations.yml") == "obs"

print("aspen_stations: all tests pass")
