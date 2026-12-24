#!/usr/bin/env python3
"""Tests the expert log's checker (preflight.experts; rules: pipeline/SCAN.md "Expert log") on good and bad rows. No network.
Run from anywhere: python3 pipeline/test_experts_log.py   (exits 1 on the first failure)

It does not read live/experts.csv: preflight.py does, for the run that wrote it."""
import csv
import io
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from preflight import COLUMNS, experts, post_key  # noqa: E402

COLUMNS = COLUMNS["experts"]
MAIN = pathlib.Path(tempfile.mkdtemp())
(MAIN / "live").mkdir()


def problems(text):
    (MAIN / "live" / "experts.csv").write_text(text, encoding="utf-8")
    return experts(MAIN)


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
expect(HEAD + row(source="nws", ref=""), "experts-branch path")
expect(HEAD + row(quote="one") + row(quote="two"), "second quote")

# review round 1 (PR 60). A corrected product keeps its suffix in ref; the IEM link's time may differ from it
PIH = dict(source="nws", author="NWS Pocatello", region="jackson", issued_utc="2026-12-11T00:49Z",
           url="https://mesonet.agron.iastate.edu/wx/afos/p.php?pil=AFDPIH&e=202612110046")
expect(HEAD + row(ref="nws/AFDPIH/2026-12/AFDPIH_202612110049Z_CCA.txt", **PIH))
expect(HEAD + row(ref="nws/AFDPIH/2026-12/AFDPIH_202612110049Z_cca.txt", **PIH), "experts-branch path")
expect(HEAD + row(ref="nws/AFDPIH/2026-11/AFDPIH_202612110049Z.txt", **PIH), "experts-branch path")
# WPC and CPC rows need the archive path too
WPC = dict(source="wpc", author="WPC", region="national")
expect(HEAD + row(ref="nws/PMDEPD/2026-12/PMDEPD_202612161859Z.txt", **WPC))
expect(HEAD + row(ref="", **WPC), "experts-branch path")
expect(HEAD + row(source="cpc", author="CPC", region="national", ref="PMDMRD 2026-12-16"), "experts-branch path")
expect(HEAD + row(ref=""), "post id")
# one key per post. Two of Jim's posts (blank ref) are two posts: a quote from each passes
JIM = dict(source="steenburgh", author="Jim Steenburgh", ref="")
A, B = "https://wasatchweatherweenies.blogspot.com/2026/12/a.html", "https://wasatchweatherweenies.blogspot.com/2026/12/b.html"
assert post_key(dict(JIM, url=A)) != post_key(dict(JIM, url=B))
expect(HEAD + row(url=A, quote="one", **JIM) + row(url=B, quote="two", **JIM))
expect(HEAD + row(url=A, quote="one", **JIM) + row(url=A, quote="two", **JIM), "second quote")
# two of Seth's posts showing the same stamp are still two posts
SETH = dict(source="linden", author="Seth Linden", region="colorado", ref="Dec 16")
expect(HEAD + row(url="https://sethsweather.com/weather-report/a", quote="one", **SETH)
       + row(url="https://sethsweather.com/weather-report/b", quote="two", **SETH))
# one OpenSnow post is one post whether or not issued_utc was filled on every row
expect(HEAD + row(quote="one") + row(quote="two", issued_utc="2026-12-17T14:45Z"), "second quote")

print("experts log: all checks passed")
