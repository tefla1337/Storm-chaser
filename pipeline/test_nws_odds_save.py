#!/usr/bin/env python3
"""Tests for nws_odds_save.py. No network. Run: python3 pipeline/test_nws_odds_save.py"""
import csv
import datetime as dt
import gzip
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import nws_odds_save as no  # noqa: E402

FIX = HERE / "fixtures" / "nws_odds"                                 # as served Dec 30 2026, about 07:15Z
PEAK, ALTA, CANYON = ((FIX / f).read_bytes() for f in ("riw_Rendezvous_Mountain.json", "slc_alta.json", "MtnWx.json"))
STAMP = dt.datetime(2026, 12, 29, 21, 35, 5)                         # Last-Modified of both Alta files
PLACE = "Rendezvous_Mountain"


def when(text):
    return dt.datetime.strptime(text, "%Y-%m-%d %H:%M")


made, row = no.parse(PEAK, None, PLACE)
assert made == when("2026-12-30 06:41") and row[:3] == [43.596, -110.869, "2026123000"]
assert row[3:] == "0 0 0.3 0.5 1 1.6 4.9 5.3 0 0 0 0 0.14 0.18 0.43 0.58".split()
canyon = (when("2026-12-29 21:35"), json.loads(CANYON)["cottonwood"])
made, row = no.parse(ALTA, STAMP, "alta", canyon)
assert made == when("2026-12-29 21:35") and row[:3] == ["", "", "2026123000"]              # FirstPeriod PM: 5 pm MST on Dec 29
assert row[3:] == "0 0 0.9 1.3 0 0 0.9 3.1 0 0 0 0.03 0 0 0.08 0.34".split() and len(no.RUNS) == 3 + len(row)
assert no.parse(ALTA, STAMP, "alta")[1][2] == "" and no.parse(ALTA, STAMP, "alta", (when("2026-12-29 20:30"), canyon[1]))[1][2] == ""
for at, period, start in (("2026-12-30 10:30", "AM", "2026-12-30 12:00"), ("2026-12-30 03:30", "AM", "2026-12-30 12:00"),
                          ("2026-12-30 21:30", "PM", "2026-12-31 00:00"), ("2026-12-31 01:10", "PM", "2026-12-31 00:00"), ("2026-12-31 14:00", "AM", "2026-12-31 12:00")):
    assert no.canyon_start(when(at), (when(at), {"FirstPeriod": period})) == when(start), at


def fails(change, body=PEAK, stamp=None, place=PLACE):
    page = json.loads(body)
    change(page.get("data_v3") or page["data_v2"])
    try:
        no.parse(json.dumps(page).encode(), stamp, place)
    except no.PageError:
        return True
    return False


assert not fails(lambda d: None) and fails(lambda d: None, place="Teton_Village") and fails(lambda d: None, ALTA)          # Alta's with no time on it
assert fails(lambda d: d.pop("swe")) and fails(lambda d: d["metadata"].pop("forecast")) and fails(lambda d: d["snowamount"][0].pop("1"))
for odd in (None, "MM", float("nan"), -1, 200):
    assert fails(lambda d: d["snowamount"][0]["1"].update({"75": odd})), odd
assert not fails(lambda d: d["snowamount"][0]["1"].update({"75": "1.2"}))
assert fails(lambda d: d["metadata"]["forecast"].update(forecast_start="2026-12-29T17:00:00")) and fails(
    lambda d: d["metadata"]["forecast"].update(forecast_start="2026-12-27T17:00:00-07:00"))
for body in (b"", b"<html>moved</html>", b"[]", b"{}", b'{"data_v3": null}'):
    try:
        no.parse(body, STAMP, PLACE)
        raise SystemExit(f"read {body}")
    except no.PageError:
        pass


class Site:
    """weather.gov: every peak's forecast made at `made`, Alta's two files stamped `alta` and `canyon`; bad: {site or CANYON: what it answers instead}."""
    def __init__(self, made, alta=STAMP, canyon=STAMP, **bad):
        self.made, self.alta, self.canyon, self.bad, self.asked = made, alta, canyon, bad, []

    def __call__(self, path):
        self.asked.append(path)
        site = "CANYON" if path == no.CANYON else next(s for s, (office, place) in no.SITES.items() if path == f"{office}/snow/js/{place}.json")
        got = self.bad.get(site)
        if isinstance(got, Exception):
            raise got
        if site in ("ALTA", "CANYON"):
            return got or (ALTA if site == "ALTA" else CANYON), self.alta if site == "ALTA" else self.canyon
        page = json.loads(PEAK)
        page["data_v3"]["metadata"]["location"]["name"] = no.SITES[site][1]
        page["data_v3"]["metadata"]["forecast"].update(generation_time=f"{self.made:%Y-%m-%dT%H:%M:%S}.728249+00:00", forecast_start=f"{self.made:%Y-%m-%d}T00:00:00+00:00")
        return got or json.dumps(page).encode(), None


with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp) / "nws-odds"

    def held():
        return [(r["run_utc"], r["site"]) for r in csv.DictReader((root / "runs.csv").open())]

    def canyons():
        return [json.loads(line) for line in (root / "cottonwoods.jsonl").read_text().splitlines()]

    now, first = when("2026-12-30 07:20"), Site(when("2026-12-30 06:41"))
    assert no.save(tmp, now, first) == (9, []) and len(first.asked) == 10
    assert held() == [("202612292135" if s == "ALTA" else "202612300641", s) for s in no.SITES]
    assert gzip.decompress((root / "202612" / "202612292135_ALTA.json.gz").read_bytes()) == ALTA
    assert [c["made_utc"] for c in canyons()] == ["202612292135"] and canyons()[0]["forecast"]["StormTotals"]["StormTotalSnow"] == "8-18"
    # the same forecasts an hour later: nothing new
    before = (root / "runs.csv").read_text()
    assert no.save(tmp, now + dt.timedelta(hours=1), Site(when("2026-12-30 06:41"))) == (0, []) and (root / "runs.csv").read_text() == before and len(canyons()) == 1
    # a newer one, with one place unreadable and one not answering: the rest are saved, the odd file is kept, and only those two are missing after it
    newer, stamp = when("2026-12-30 18:41"), when("2026-12-30 21:35")
    done, wrong = no.save(tmp, when("2026-12-30 19:20"), Site(newer, WERNER=b"<html>moved</html>", LCC=OSError("timed out")))
    assert done == 6 and [w.split(":")[0] for w in wrong] == ["LCC", "WERNER"] and (root / "unread" / "WERNER.txt").read_bytes() == b"<html>moved</html>"
    assert no.save(tmp, when("2026-12-30 20:20"), Site(newer)) == (2, [])
    # Alta's file newer than the canyon forecast that says when it starts: not saved until that is up, or WAIT_H is over
    done, wrong = no.save(tmp, when("2026-12-30 21:40"), Site(newer, alta=stamp))
    assert done == 0 and len(wrong) == 1 and "waiting" in wrong[0]
    done, wrong = no.save(tmp, when("2026-12-30 22:20"), Site(newer, alta=stamp, canyon=stamp, CANYON=OSError("refused")))
    assert done == 0 and len(wrong) == 2
    assert no.save(tmp, when("2026-12-30 23:20"), Site(newer, alta=stamp, canyon=stamp)) == (1, []) and len(canyons()) == 2
    later = when("2026-12-31 10:35")
    assert no.save(tmp, when("2026-12-31 13:34"), Site(newer, alta=later, canyon=stamp))[0] == 0
    assert no.save(tmp, when("2026-12-31 13:36"), Site(newer, alta=later, canyon=stamp)) == (1, [])
    rows = {(r["run_utc"], r["site"]): r for r in csv.DictReader((root / "runs.csv").open())}
    assert rows["202612302135", "ALTA"]["start_utc"] == "2026123100" and rows["202612311035", "ALTA"]["start_utc"] == ""
    assert len(held()) == len(set(held())) == 9 + 8 + 2 and rows["202612301841", "WERNER"]["snow2_95"] == "5.3"
    # Alta's file stamped again with nothing new in it is not a new forecast
    assert no.save(tmp, when("2026-12-31 13:50"), Site(newer, alta=when("2026-12-31 10:40"), canyon=stamp))[0] == 0
    assert no.save(tmp, when("2026-12-31 13:55"), Site(newer, alta=when("2026-12-31 10:40"), canyon=when("2026-12-31 10:40")))[0] == 1       # now with its start
    # a canyon file we can't read is kept, and holds up nothing but Alta's own
    done, wrong = no.save(tmp, when("2026-12-31 19:20"), Site(when("2026-12-31 18:41"), alta=when("2026-12-31 18:50"), CANYON=b"{}"))
    assert done == 8 and len(wrong) == 2 and (root / "unread" / "CANYON.txt").read_bytes() == b"{}"
    # over after its last day
    last = Site(when("2027-04-30 18:41"))
    assert no.save(tmp, when("2027-04-30 23:59"), last)[0] and not no.save(tmp, when("2027-05-01 00:10"), Site(when("2027-05-01 00:05")))[0]
print("ok")
