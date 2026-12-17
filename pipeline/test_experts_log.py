#!/usr/bin/env python3
"""Checks live/experts.csv, the expert log (rules: pipeline/SCAN.md "Expert log"). No network.
Run from anywhere: python3 pipeline/test_experts_log.py   (exits 1 on the first failure)

First the checker itself is tested on good and bad rows, then it runs on the real file."""
import csv
import io
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
COLUMNS = ("issued_utc,read_utc,scan,source,author,region,url,ref,summary,quote,site,stake,window_from,"
           "window_to,window_stated,snow_lo,snow_hi,snow_ml,water_lo,water_hi,snow_level_ft,timing,"
           "confidence,note").split(",")
SOURCES = {"nws", "wpc", "cpc", "steenburgh", "linden", "horner", "opensnow"}
REGIONS = {"utah", "jackson", "colorado", "national"}
SITES = {"CLN", "JHRV", "GTFM", "STORM", "CABTP", "SCEC2", "CO070", "SMASS"}
UTC = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\dZ$")
LOCAL = re.compile(r"^\d{4}-\d\d-\d\d(T\d\d:\d\d)?$")
NUM = re.compile(r"^\d+(\.\d+)?$")
LEVEL = re.compile(r"^\d+(-\d+)?$")
NUMBERS = ("snow_lo", "snow_hi", "snow_ml", "water_lo", "water_hi")


def problems(text):
    """Every rule break in an experts.csv text, as 'line N: why' strings."""
    out = []
    lines = [(n, l) for n, l in enumerate(text.splitlines(keepends=True), 1) if not l.startswith("#")]
    rows = list(csv.reader(io.StringIO("".join(l for _, l in lines))))
    if not rows or rows[0] != COLUMNS:
        return ["header is not the documented column list"]
    quotes = {}
    for (n, _), r in zip(lines[1:], rows[1:]):
        if len(r) != len(COLUMNS):
            out.append(f"line {n}: {len(r)} fields, want {len(COLUMNS)} (write rows with the csv module)")
            continue
        d = dict(zip(COLUMNS, r))
        bad = lambda why: out.append(f"line {n}: {why}")  # noqa: E731
        if d["source"] not in SOURCES: bad(f"source {d['source']!r}")
        if d["region"] not in REGIONS: bad(f"region {d['region']!r}")
        if d["scan"] not in ("morning", "afternoon"): bad(f"scan {d['scan']!r}")
        if not UTC.match(d["read_utc"]): bad("read_utc not YYYY-MM-DDTHH:MMZ")
        if d["issued_utc"] and not UTC.match(d["issued_utc"]): bad("issued_utc not YYYY-MM-DDTHH:MMZ")
        if not d["url"]: bad("no url")
        if not d["summary"] or len(d["summary"]) > 300: bad("summary missing or over 300 characters")
        if len(d["quote"].split()) > 25: bad("quote over 25 words")
        if d["site"] and d["site"] not in SITES: bad(f"site {d['site']!r}")
        for k in ("window_from", "window_to"):
            if d[k] and not LOCAL.match(d[k]): bad(f"{k} not a local ISO date or date-time")
        for k in NUMBERS:
            if d[k] and not NUM.match(d[k]): bad(f"{k} {d[k]!r} is not a number of inches")
        if d["snow_level_ft"] and not LEVEL.match(d["snow_level_ft"]): bad("snow_level_ft not N or lo-hi")
        if d["source"] == "nws" and not d["ref"].startswith("nws/"): bad("nws row without its experts-branch ref")
        if d["quote"]:
            post = (d["source"], d["url"], d["ref"], d["issued_utc"])
            if post in quotes and d["source"] not in ("nws", "wpc", "cpc"):
                bad(f"second quote from one post (first on line {quotes[post]})")
            quotes.setdefault(post, n)
    return out


HEAD = "# comment, with a comma\n" + ",".join(COLUMNS) + "\n"


def row(**kw):
    d = dict.fromkeys(COLUMNS, "")
    d.update(read_utc="2026-12-17T17:05Z", scan="morning", source="opensnow", author="Evan Thayer",
             region="utah", url="https://opensnow.com/dailysnow/utah/post/1", ref="1",
             summary="Cold storm Monday night, best Tuesday, upper Cottonwoods favored, says it could still shift.")
    d.update(kw)
    s = io.StringIO()
    csv.writer(s, lineterminator="\n").writerow([d[c] for c in COLUMNS])
    return s.getvalue()


def expect(text, *fragments):
    got = problems(text)
    for f in fragments:
        assert any(f in p for p in got), (f, got)
    if not fragments:
        assert got == [], got


# good rows pass: a numbers row with commas and quotes, a blank-number row, an NWS row
expect(HEAD + row(stake="Alta", site="CLN", window_from="2026-12-21", window_to="2026-12-23",
                  window_stated="Mon night into Wed", snow_lo="10", snow_hi="16", quote='"could be, as always" a big one')
       + row(ref="2", url="https://opensnow.com/dailysnow/utah/post/2")
       + row(source="nws", author="NWS Grand Junction", region="colorado", issued_utc="2026-12-16T23:18Z",
             url="https://mesonet.agron.iastate.edu/wx/afos/p.php?pil=AFDGJT&e=202612162318",
             ref="nws/AFDGJT/2026-12/AFDGJT_202612162318Z.txt", stake="mountains", snow_lo="4", snow_hi="6",
             snow_level_ft="6500-7000", window_from="2026-12-21T17:00"))
# a row typed by hand with an unquoted comma is caught
expect(HEAD + row().replace("night, best", "night\",\" best"), "fields")
expect(HEAD + row()[:-1] + ",extra\n", "fields")
# wrong header, bad enums and formats, converted numbers, long text, a second quote from one paid post
expect("# c\nissued,site\n", "header")
expect(HEAD + row(source="evan", region="tetons", scan="evening"), "source", "region", "scan")
expect(HEAD + row(read_utc="2026-12-17 10:05", issued_utc="12/16/26 9:45pm"), "read_utc", "issued_utc")
expect(HEAD + row(snow_lo="8\"", snow_hi="a foot", water_lo="~0.5"), "snow_lo", "snow_hi", "water_lo")
expect(HEAD + row(snow_level_ft="6,500 ft"), "snow_level_ft")
expect(HEAD + row(summary="x" * 301), "summary")
expect(HEAD + row(summary=""), "summary")
expect(HEAD + row(quote=" ".join(["w"] * 26)), "quote over 25")
expect(HEAD + row(site="Alta"), "site")
expect(HEAD + row(window_from="Monday"), "window_from")
expect(HEAD + row(url=""), "no url")
expect(HEAD + row(source="nws", ref=""), "experts-branch ref")
expect(HEAD + row(quote="one") + row(quote="two"), "second quote")

# the real file
real = (ROOT / "live/experts.csv").read_text()
got = problems(real)
if got:
    print("live/experts.csv:\n  " + "\n  ".join(got))
    sys.exit(1)
print("experts log: all checks passed")
