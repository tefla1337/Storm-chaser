#!/usr/bin/env python3
"""The Weather Service's written peak forecasts of past winters, cut down to our mountains (Dec 30 2026). Forecasts only: no snow report is read here.

  nws_peak_text.py pull RAW [SINCE]     the offices' "avalanche weather guidance" from Iowa State's archive into RAW, two weeks a file (about 1.4 GB, 40 minutes); a file
                                        already there is not asked for again, except the newest
  nws_peak_text.py cut RAW OUT          one table an office, OUT/<BOU|RIW|SLC>.csv.gz, and what couldn't be read on the screen

WHAT IT IS. Products AVGBOU, AVGRIW and AVGSLC: the forecasters' own grids printed at named peaks, two to four times a day, for the next 48 hours; Riverton goes on to
day 5 to 7. Archive (public, no key): https://mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py . From Nov 23 2020 at Denver (two peaks at first, most from 2021), and
from the fall of 2021 at Riverton (Rendezvous; Teton Village since 2024) and Salt Lake. LOW AND HIGH END snow, for 12 hours (for 6 at Denver from Oct 21 2023 to Jan 24 2024, on and off, and at Riverton from Nov 15 to Dec 1 2023), are printed at Riverton since Nov 2022 and at Denver from Oct 19 2022 to
Oct 9 2025. Salt Lake printed them in a handful of products in Nov and Dec 2025, so for Alta the odds start with pipeline/nws_odds_save.py, Dec 30 2026.
No product says which shares "low end" and "high end" are.
  THEIR FIRST WEEKS DON'T BELONG TO THE FORECAST BESIDE THEM: leave out ranges issued before Dec 15 2022 at Denver and Dec 1 2022 at Riverton, and those of
  Oct 1 to Dec 10 2023 at both. Share of periods, 6 or 12 hours as printed (forecast or high end 1" or more), whose forecast sits over 0.5" outside its own range, as printed:
  Denver 29% before Dec 15 2022, 7% in that fall of 2023, 3 to 4% otherwise; Riverton 28%, 20%, under 1%. The rest are forecasters' numbers the range didn't follow.

COLUMNS  office, peak (as PEAKS), elev_ft (as printed; Berthoud Pass was 12,477 and later 11,749, Alta 8,900 and since 2024-25 9,800: the points moved), issued_utc, end_local (the end of the period, the
hour as printed), end_utc, hours (6 or 12), then inches: snow, snow_low, snow_high, water, water_low, water_high. Empty = not printed. A period of 0.0 is kept; June to September is left out.
The 6 and 12 hour rows cover the same snow, so never add them together. For 12 hours take the 12 hour row and, where it has no
snow or water of its own, add the two 6 hour ones: Denver prints 6 hour rows only since the fall of 2025, and from Dec 2023 to Jan 2024 had ranges with no 12 hour snow. HOURS: in winter the columns were printed 06 and 18 until mid-December 2022 (Salt Lake: late January 2023), and
05 and 17 since, which is the grids' own 12z and 00z. Which hour the older ones really end on isn't settled: treat them as an hour uncertain.
"""
import csv
import datetime as dt
import gzip
import pathlib
import re
import sys
import time
import urllib.request
from zoneinfo import ZoneInfo

URL = "https://mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?pil=AVG{}&limit=9999&fmt=text&order=asc&sdate={}&edate={}"
FIRST = {"BOU": dt.date(2020, 11, 15), "RIW": dt.date(2021, 2, 15), "SLC": dt.date(2021, 10, 15)}
STEP = dt.timedelta(days=14)
LOCAL, UTC = ZoneInfo("America/Denver"), dt.timezone.utc
PEAKS = {
    "BOU": ["MT. WERNER", "RABBIT EARS PASS", "BERTHOUD PASS", "EISENHOWER TUNNEL", "LOVELAND PASS", "VAIL PASS", "FREMONT PASS", "BRECKENRIDGE PEAK 8", "SNOWMASS"],
    "RIW": ["RENDEZVOUS MOUNTAIN", "TETON VILLAGE"],
    "SLC": ["ALTA", "LCC - ALTA/SNOWBIRD"],
}
SUMMER = (6, 7, 8, 9)      # left out of the tables
FIELDS = ["snow", "snow_low", "snow_high", "water", "water_low", "water_high"]
COLUMNS = ["office", "peak", "elev_ft", "issued_utc", "end_local", "end_utc", "hours"] + FIELDS
ROW = re.compile(r"(?i)^ ?(?:(6|12) hour|(low|high) end) (qpf|snow)\b(.*)$")
VALUE = re.compile(r"\d+\.\d+|MM|T\b")


class Odd(Exception):
    """A table that doesn't read as we know it."""


def pull(raw, since=None):
    raw.mkdir(parents=True, exist_ok=True)
    today = dt.datetime.now(UTC).date()
    for office, day in FIRST.items():
        while day <= today:
            path = raw / f"{office}_{day}.txt"
            if day + STEP >= (since or day) and (not path.exists() or day + STEP > today):
                with urllib.request.urlopen(URL.format(office, day, day + STEP), timeout=180) as r:
                    path.write_bytes(r.read())
                time.sleep(1)
            day += STEP


def columns(dates, hours, issued):
    """[(the character each time column ends on, its local time)] from the date line and the hour line under it."""
    ends = [(m.end(), int(m[0])) for m in re.finditer(r"\b\d\d\b", hours[hours.index(")") + 1:])]
    shift = hours.index(")") + 1
    ends = [(e + shift, h) for e, h in ends]
    if len(ends) < 4:
        raise Odd("no hours")
    day, offs = 0, []
    for i, (_, h) in enumerate(ends):
        day += i > 0 and h <= ends[i - 1][1]
        offs.append(day)
    firsts = set()
    for m in re.finditer(r"(?i)\b(mon|tue|wed|thu|fri|sat|sun)[a-z]* +(\d\d)/(\d\d)(?:/(\d\d))?", dates):
        mid = (m.start() + m.end()) / 2
        off = offs[min(range(len(ends)), key=lambda i: abs(ends[i][0] - 1 - mid))]
        days = []
        for y in ([2000 + int(m[4])] if m[4] else [issued.year - 1, issued.year, issued.year + 1]):
            try:
                days.append(dt.date(y, int(m[2]), int(m[3])))
            except ValueError:
                pass
        if not days:
            raise Odd(f"date {m[0]}")
        date = min(days, key=lambda d: abs(d - issued.date()))
        if f"{date:%a}".lower() != m[1].lower():
            raise Odd(f"{m[0]} is a {date:%a}")
        firsts.add(date - dt.timedelta(days=off))
    if len(firsts) != 1:
        raise Odd(f"dates don't line up: {dates.strip()}")
    first = firsts.pop()
    return [(e, dt.datetime.combine(first + dt.timedelta(days=o), dt.time(h))) for (e, h), o in zip(ends, offs)]


def table(lines, issued):
    """{(end, hours): {field: inches}} from one peak's lines."""
    out, cols, dates, hours = {}, None, None, None
    for line in lines:
        low = line.lower()
        if low.startswith("date"):
            dates, cols = line, None
        elif low.startswith("time (l"):
            if dates is None:
                raise Odd("hours with no date")
            cols, hours = columns(dates, line, issued), None
        elif m := ROW.match(line):
            if m[1]:
                hours = int(m[1])
            if cols is None or hours is None:
                raise Odd(f"no hours over: {line.strip()[:40]}")
            field = {"qpf": "water", "snow": "snow"}[m[3].lower()] + (f"_{m[2].lower()}" if m[2] else "")
            got = []
            for v in VALUE.finditer(line, m.start(4)):
                at = [t for e, t in cols if abs(e - v.end()) <= 1]
                if len(at) != 1:
                    raise Odd(f"a number under no hour: {line.strip()[:40]}")
                got.append((at[0], v[0]))
            # a low or high end every 12 hours is for 12 hours, also where only a 6 hour row stands over it (Denver, winter of 2023-24)
            gaps = {(b[0] - a[0]) // dt.timedelta(hours=1) for a, b in zip(got, got[1:])}
            span = 12 if m[2] and gaps and min(gaps) >= 12 else hours
            for end, v in got:
                if v != "MM":
                    out.setdefault((end, span), {})[field] = "0.0" if v == "T" else v
            if re.sub(r"[\s\d.MT]", "", line[m.start(4):]):
                raise Odd(f"odd marks: {line.strip()[:60]}")
    return out


def issue_time(text):
    """From the line such as '1145 PM MST TUE DEC 29 2026', in UTC. Some of 2024's say GMT beside a local clock (sent 231743 UTC, "1043 AM GMT")."""
    m = re.search(r"(?im)^ *(\d{1,2})(\d\d) (AM|PM) (MST|MDT|GMT) \w{3} (\w{3}) +(\d{1,2}) (\d{4})", text)
    if not m:
        raise Odd("no issue time")
    local = dt.datetime.strptime(f"{m[1]}:{m[2]} {m[3].upper()} {m[5].title()} {m[6]} {m[7]}", "%I:%M %p %b %d %Y")
    zone = {"MST": 7, "MDT": 6}.get(m[4].upper())
    return local.replace(tzinfo=LOCAL).astimezone(UTC) if zone is None else (local + dt.timedelta(hours=zone)).replace(tzinfo=UTC)


def peaks(text, office):
    """(peak, elevation, its lines) for each of ours in one product."""
    parts = re.split(r"(?m)^\.\.\.(.+?)\.\.\. *$", text)
    for head, body in zip(parts[1::2], parts[2::2]):
        name = re.split(r"\s*\(", head)[0].strip().upper()
        if name in PEAKS[office]:
            feet = re.search(r"(\d{1,2},?\d{3}) *FT", head.upper())
            yield name, feet[1].replace(",", "") if feet else "", body.splitlines()


def read(text, office):
    """The rows of one product, and what was wrong."""
    try:
        issued = issue_time(text)
    except Odd as e:
        return [], [str(e)]
    rows, wrong = [], []
    for name, feet, lines in peaks(text, office):
        try:
            got = table(lines, issued.astimezone(LOCAL))
        except Odd as e:
            wrong.append(f"{name}: {e}")
            continue
        for (end, hours), values in sorted(got.items()):
            if end.month in SUMMER:
                continue
            rows.append([office, name, feet, f"{issued:%Y-%m-%dT%H:%MZ}", f"{end:%Y-%m-%d %H}", f"{end.replace(tzinfo=LOCAL).astimezone(UTC):%Y-%m-%d %H}", hours]
                        + [values.get(f, "") for f in FIELDS])
    return rows, wrong


def cut(raw, out):
    out.mkdir(parents=True, exist_ok=True)
    for office in PEAKS:
        seen, rows, odd, products = set(), [], {}, 0
        for path in sorted(raw.glob(f"{office}_*.txt")):
            for text in re.split(r"\x01", path.read_text("utf-8", "replace").replace("\r", ""))[1:]:
                if text in seen or f"AVG{office}" not in text:
                    continue
                seen.add(text)
                products += 1
                got, wrong = read(text, office)
                rows += got
                for w in wrong:
                    odd.setdefault(re.sub(r"\d", "#", w)[:90], []).append(path.stem)
        rows.sort(key=lambda r: (r[1], r[3], r[4], r[6]))
        with gzip.GzipFile(out / f"{office}.csv.gz", "wb", mtime=0) as z:
            z.write(("\n".join(",".join(map(str, r)) for r in [COLUMNS] + rows) + "\n").encode())
        print(f"{office}: {products} products, {len(rows)} rows, {len({(r[1], r[3]) for r in rows})} peak forecasts")
        for w, where in sorted(odd.items(), key=lambda x: -len(x[1])):
            print(f"  {len(where)} x {w} ({where[0]} to {where[-1]})")


if __name__ == "__main__":
    if sys.argv[1:2] == ["pull"] and len(sys.argv) in (3, 4):
        pull(pathlib.Path(sys.argv[2]), dt.date.fromisoformat(sys.argv[3]) if sys.argv[3:] else None)
    elif sys.argv[1:2] == ["cut"] and len(sys.argv) == 4:
        cut(pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]))
    else:
        raise SystemExit(__doc__)
