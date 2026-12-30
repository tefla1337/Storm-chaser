#!/usr/bin/env python3
"""Tests for utah_snow_save.py. No network. Run: python3 pipeline/test_utah_snow_save.py"""
import csv
import datetime as dt
import gzip
import http.client
import itertools
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import utah_snow_save as us  # noqa: E402

FIX = HERE / "fixtures" / "utah_snow"
PAGE = (FIX / "JHRV-2026122900.html").read_text()                  # as served Dec 30 2026, without its picture and styles
TEXTS = {n: (FIX / f"{n}-2026122912.txt").read_bytes() for n in us.TEXT_HOURS}      # the first 30 lines of each, and the last
RUN, JACKSON = dt.datetime(2026, 12, 29), us.SITES["JHRV"]

rows = us.parse(PAGE, RUN, JACKSON)
assert len(rows) == 48 and rows[0] == ["1", "0.00", "0.00", "<SFC", "15.3", "0.0", "0.0"]
assert rows[34] == ["35", "T", "T", "<SFC", "12.9", "T", "T"] and rows[47] == ["48", "0.07", "0.63", "<SFC", "13.1", "0.9", "8.1"]
assert list(us.SITES) == ["CLN", "JHRV", "STORM", "CABTP", "SCEC2", "CO070", "SMASS"]
assert us.SITES["CABTP"]["lat"] == 39.87293                          # the resort, not the pass


def fails(text, run=RUN, point=JACKSON):
    try:
        us.parse(text, run, point)
    except us.PageError:
        return True
    return False


line = next(x for x in re.findall(r"<tr>.*?</tr>", PAGE) if "08:00 Wed 30" in x)
assert fails("") and fails("<html>moved</html>") and fails(PAGE, RUN + dt.timedelta(hours=12)) and fails(PAGE, point=us.SITES["CLN"])
assert fails(PAGE.replace(line, "")) and fails(PAGE.replace("08:00 Wed 30", "08:30 Wed 30")) and fails(PAGE.replace("(MST)</th>", "(PST)</th>"))
assert fails(PAGE.replace("Hourly LPE (in)", "Hourly LPE (mm)")) and fails(PAGE.replace("<th scope=\"col\">SLR</th>", ""))
for old, new in (("0.02", "-0.02"), ("12.5", "nan"), ("12.5", ""), ("&lt;SFC", "low")):
    assert old in line and fails(PAGE.replace(line, line.replace(old, new, 1))), (old, new)
for old, new in (("12.5", "0.0"), ("&lt;SFC", "1250"), ("12.5", "9")):
    assert not fails(PAGE.replace(line, line.replace(old, new, 1))), (old, new)


def page(run, point, zone=7):
    """The sample as another run's page at another point."""
    out = PAGE.replace("00:00 Tue 29 Dec 2026</div>", f"{run:%H:%M %a %d %b %Y}</div>", 1)
    out = re.sub(r"(Location:</strong>).*?(</div>)", rf"\g<1> {point['lon']} W, {point['lat']} N\2", out)
    lead = iter(range(1, 49))
    return re.sub(r"<tr><td>[^<]*", lambda m: f"<tr><td>{run + dt.timedelta(hours=next(lead) - zone):%H:%M %a %d %b %Y}", out)


assert us.parse(page(RUN, JACKSON), RUN, JACKSON) == rows
march = dt.datetime(2027, 3, 20, 12)
assert us.parse(page(march, JACKSON, 6).replace("(MST)</th>", "(MDT)</th>"), march, JACKSON) == rows
assert fails(page(march, JACKSON, 6), march)                         # stamps an hour off their zone's name


def when(text):
    return dt.datetime.strptime(text, "%Y-%m-%d %H:%M")


class Tool:
    """The point tool: runs in `up` are there; bad: {site: what it answers instead}."""
    def __init__(self, *up, **bad):
        self.up, self.bad, self.asked = up, bad, []

    def __call__(self, url):
        run, lon, lat = re.fullmatch(r"https://weather\.utah\.edu/scripts/hrrrqsfts\.cgi\?inittime=(\d{10})&plon=(-[\d.]+)&plat=([\d.]+)", url).groups()
        site = next(s for s, p in us.SITES.items() if (str(p["lon"]), str(p["lat"])) == (lon, lat))
        self.asked.append((run, site))
        got = self.bad.get(site)
        if isinstance(got, Exception):
            raise got
        if run not in self.up:
            raise us.NotUp(url)
        return (got or page(dt.datetime.strptime(run, "%Y%m%d%H"), us.SITES[site])).encode()


with tempfile.TemporaryDirectory() as tmp:
    tmp, waits = pathlib.Path(tmp), []

    def go(tool, at):
        return us.save_points(tmp, when(at), get=tool, pause=waits.append), tool.asked

    all_up = [f"202612{d}{h}" for d in (27, 28, 29, 30, 31) for h in ("00", "06", "12", "18")]
    RUNS5 = ["2026122800", "2026122812", "2026122900", "2026122912", "2026123000"]
    # the first check goes mountain by mountain, oldest run first, one page at a time, and stops at its limit
    got, asked = go(Tool(*all_up[4:]), "2026-12-30 05:30")
    assert got == (21, 21, []) and waits == [us.PAUSE_S] * 20
    assert asked[:6] == [(r, "CO070") for r in RUNS5] + [(RUNS5[0], "SMASS")]
    # the next takes the rest, then nothing is asked until the 12z run can be up
    assert go(Tool(*all_up[4:]), "2026-12-30 06:30")[0] == (14, 14, [])
    assert go(Tool(*all_up[4:]), "2026-12-30 09:30") == ((0, 0, []), []) and go(Tool(*all_up[4:]), "2026-12-30 14:59")[1] == []
    # one question while that run isn't there, whatever the mountain
    assert go(Tool(*all_up[4:14]), "2026-12-30 15:00") == ((0, 1, []), [("2026123012", "JHRV")])
    # one page that can't be read and one that can't be fetched, not in a row: the rest are saved, the odd page is kept without its picture
    odd = '<html><img src="data:image/png;base64,AAAA">moved</html>'
    (done, n, wrong), _ = go(Tool(*all_up[4:], JHRV=odd, CABTP=OSError("timed out")), "2026-12-30 16:00")
    assert (done, n) == (5, 7) and {w.split(":")[0] for w in wrong} == {"2026123012 JHRV", "2026123012 CABTP"}
    assert (tmp / "utah-snow/unread/JHRV.html").read_text() == '<html><img src="">moved</html>' and not (tmp / "utah-snow/2026123012/JHRV.csv").exists()
    # only those two are asked for again
    assert go(Tool(*all_up[4:]), "2026-12-30 17:00") == ((2, 2, []), [("2026123012", "CABTP"), ("2026123012", "JHRV")])
    # the server down: two tries, no more
    (done, n, wrong), _ = go(Tool(**{s: OSError("refused") for s in us.SITES}), "2026-12-31 04:00")
    assert (done, n, len(wrong)) == (0, 2, 2)
    # a run the tool has dropped costs one question and doesn't hold up the newer one
    got, asked = go(Tool("2026123112"), "2026-12-31 16:00")
    assert got == (7, 8, []) and [r for r, _ in asked].count("2026123100") == 1
    held = [(r["run_utc"], r["site"]) for r in csv.DictReader((tmp / "utah-snow/runs.csv").open())]
    assert len(held) == len(set(held)) == 49 and (tmp / "utah-snow/runs.csv").read_text().count("run_utc") == 1
    saved = list(csv.DictReader((tmp / "utah-snow/2026122900/STORM.csv").open()))
    assert len(saved) == 48 and saved[47]["snow_sum_in"] == "8.1" and list(saved[0]) == us.ROWS
    # over after its last day
    assert go(Tool(), "2027-04-30 23:59")[1] and not go(Tool(), "2027-05-01 04:00")[1]


# four days of hourly checks, runs up 3 h after they start and dropped 53 h after: up to three mountains dead or unreadable never cost the others a run,
# and the number of pages stays small
real, us.parse = us.parse, lambda text, run, point: [["1"] * len(us.ROWS)] if text else real("", run, point)
for n in (0, 1, 2, 3, 7):
    for out in itertools.combinations(us.SITES, n):
        for answer in ((b"", OSError("refused")) if n else (b"",)):
            with tempfile.TemporaryDirectory() as tmp:
                pages, now = 0, None

                def get(url):
                    run, lon = re.search(r"inittime=(\d{10})&plon=(-[\d.]+)", url).groups()
                    if not 3 <= (now - dt.datetime.strptime(run, "%Y%m%d%H")).total_seconds() / 3600 <= 53:
                        raise us.NotUp(url)
                    if next(s for s, p in us.SITES.items() if str(p["lon"]) == lon) not in out:
                        return b"page"
                    if isinstance(answer, OSError):
                        raise answer
                    return answer

                for h in range(96):
                    now = when("2027-01-10 00:20") + dt.timedelta(hours=h)
                    pages += us.save_points(tmp, now, get=get, pause=lambda s: None)[1]
                log = pathlib.Path(tmp) / "utah-snow" / "runs.csv"
                got = [(r["run_utc"], r["site"]) for r in csv.DictReader(log.open())] if log.exists() else []
                # but for the first, about to be dropped when this starts
                want = {f"{when('2027-01-08 12:00') + dt.timedelta(hours=12 * k):%Y%m%d%H}" for k in range(11)}
                assert len(got) == len(set(got)) and all({r for r, x in got if x == s} >= want for s in us.SITES if s not in out), (out, answer, got)
                assert pages <= 12 * 7 + 96 * min(n, 3) + 96, (out, pages)
                if n == 7:
                    assert pages <= 96 * 3, pages
# on the two fallback crons alone, with two mountains out, the others still lose nothing
with tempfile.TemporaryDirectory() as tmp:
    out, answer = ("SCEC2", "CO070"), OSError("refused")
    for h in range(0, 24 * 7, 12):
        now = when("2027-01-10 06:47") + dt.timedelta(hours=h)
        us.save_points(tmp, now, get=get, pause=lambda s: None)
    got = {(r["run_utc"], r["site"]) for r in csv.DictReader((pathlib.Path(tmp) / "utah-snow" / "runs.csv").open())}
    want = {f"{when('2027-01-10 00:00') + dt.timedelta(hours=12 * k):%Y%m%d%H}" for k in range(9)}
    assert all((r, s) in got for r in want for s in us.SITES if s not in out), sorted(got)
us.parse = real


# an answer cut off part way is a warning like any other, not a crash
class Cut:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        raise http.client.IncompleteRead(b"<html>", 200000)


opened, us.urllib.request.urlopen = us.urllib.request.urlopen, lambda *a, **k: Cut()
with tempfile.TemporaryDirectory() as tmp:
    done, asked, wrong = us.save_points(tmp, when("2026-12-30 07:30"), pause=lambda s: None)
    assert (done, asked) == (0, 2) and "cut off" in wrong[0]
    assert us.save_texts(tmp, when("2026-12-30 07:30"), pause=lambda s: None)[:2] == (0, 2)
us.urllib.request.urlopen = opened


def text(url, up=None):
    name, run = re.fullmatch(r"https://home\.chpc\.utah\.edu/~steenburgh/ml/(\w+)forecast_(\d{10})\.txt", url).groups()
    if up and (name, run) not in up:
        raise us.NotUp(url)
    start = dt.datetime.strptime(run, "%Y%m%d%H")
    return re.sub(rb"12Z 29-dec-2026", f"{start:%HZ %d-%b-%Y}".encode(), TEXTS[name], flags=re.I)


with tempfile.TemporaryDirectory() as tmp:
    at = when("2026-12-30 05:30")
    done, asked, wrong = us.save_texts(tmp, at, get=text, pause=lambda s: None)
    files = sorted(p.name for p in pathlib.Path(tmp).rglob("*.txt.gz"))
    assert (done, asked, wrong) == (23, 23, []) and files[0] == "gfslcc_2026122706.txt.gz" and files[-1] == "hrrrlcc_2026123000.txt.gz"
    kept = pathlib.Path(tmp) / "utah-snow/text/202612/hrrrlcc_2026122912.txt.gz"
    assert gzip.decompress(kept.read_bytes()).upper() == TEXTS["hrrrlcc"].upper()
    # nothing twice, whether the file is here or only named on the branch
    assert us.save_texts(tmp, at, get=text, pause=lambda s: None) == (0, 0, [])
with tempfile.TemporaryDirectory() as tmp:
    assert us.save_texts(tmp, at, have=set(files), get=text, pause=lambda s: None) == (0, 0, [])
    # a gap at the source is no error; a file that names another run is; two failures in a row end it
    assert us.save_texts(tmp, at, get=lambda u: text(u, {("gfslcc", "2026122900")}), pause=lambda s: None) == (1, 23, [])
    done, asked, wrong = us.save_texts(tmp, at, get=lambda u: TEXTS["hrrrlcc"], pause=lambda s: None)
    assert (done, asked, len(wrong)) == (0, 2, 2) and "doesn't name its run" in wrong[0]
    # a file still being written is left for the next check
    done, asked, wrong = us.save_texts(tmp, at, get=lambda u: text(u).rstrip().rsplit(b"\n", 1)[0], pause=lambda s: None)
    assert (done, asked) == (0, 2) and "stops before its last hour" in wrong[0]
print("test_utah_snow_save: ok")
