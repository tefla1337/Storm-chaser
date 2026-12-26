"""Tests for day_split.py: python3 pipeline/test_day_split.py   (no network)"""
import datetime as dt
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import day_split as ds  # noqa: E402

TODAY = dt.date(2026, 12, 24)
NOW = dt.datetime(2026, 12, 24, 19, tzinfo=ds.UTC)


def site(start, nbm, nws=None):
    t0 = dt.datetime.fromisoformat(start).replace(tzinfo=ds.UTC)
    return {"nbm6": {"from": ds.iso(t0), "in": nbm}, "steps": [{"t": ds.iso(t0 + i * ds.H6), "snow": x} for i, x in enumerate(nws or [])]}


def num(first, last, ml, **kw):
    return {"first": first, "last": last, "ml": ml, **kw}


def said(split):
    return split and [(x["label"], x["in"]) for x in split]


def test_steamboat_dec_24():
    """The real steps of 17z NBM and the 11:31 am NWS grid: two bursts, and the second one falls on Sunday, not Monday."""
    s = site("2026-12-25T12:00", [0, 0, 0.5, 1.7, 0.3, 0, 0, 0.1, 1.6, 2.0, 0.3, 0.1], [0, 0, 1.4, 2.1, 0.8, 0, 0, 0.2, 1.7, 0.6, 0, 0])
    got = ds.fresh(num("2026-12-26", "2026-12-28", 6), s, TODAY)
    assert said(got) == [("Fri day", 0), ("Fri night", 2.5), ("Sat day", 0.5), ("Sat night", 0), ("Sun day", 3), ("Sun night", 0)]
    assert got[1]["at"] == "2026-12-26T00:00Z"


def test_far_or_long_storms_get_whole_days():
    s = site("2026-12-25T12:00", [1] * 40)
    assert said(ds.fresh(num("2026-12-31", "2027-01-01", 10), s, TODAY)) == [("Wed + night", 5), ("Thu + night", 5)]
    assert {x["steps"] for x in ds.fresh(num("2026-12-26", "2026-12-30", 10), s, TODAY)} == {4}
    assert {x["steps"] for x in ds.fresh(num("2026-12-26", "2026-12-29", 8), s, TODAY)} == {2}
    assert {x["steps"] for x in ds.fresh(num("2026-12-29", "2026-12-29", 8), s, TODAY)} == {2}, "4 days out"
    assert {x["steps"] for x in ds.fresh(num("2026-12-30", "2026-12-30", 8), s, TODAY)} == {4}, "5 days out"


def test_the_pieces_always_add_to_our_total():
    for total in (0.5, 1, 1.5, 6, 9.5, 10, 10.5, 25):
        for sh in ([1], [0.5, 0.5], [0.34, 0.33, 0.33], [0.05] * 20, [0.9, 0.04, 0.06]):
            got = ds.rounded(total, sh)
            assert got is None or sum(got) == total and all(x >= 0 for x in got)
    assert ds.rounded(10, [0.43, 0.57]) == [4, 6] and ds.rounded(9, [0.43, 0.57]) == [4, 5]
    assert ds.rounded(0, [1]) is None and ds.rounded(1.3, [1]) is None
    assert ds.rounded(1, [0.1] * 10) is None, "nothing big enough to place"


def test_a_model_counts_only_with_the_whole_window_and_snow_in_it():
    k, nbm = num("2026-12-26", "2026-12-26", 4), [0, 0, 1, 1]
    one = lambda nws: said(ds.fresh(k, site("2026-12-25T12:00", nbm, nws), TODAY))  # noqa: E731
    assert one([1, 1, 0, 0]) == [("Fri day", 2), ("Fri night", 2)]
    for nws in ([1, 1, 0], [1, 1, 0, None], [0, 0, 0, 0], None):
        assert one(nws) == [("Fri day", 0), ("Fri night", 4)], nws
    assert ds.fresh(k, site("2026-12-25T12:00", [0, 0, 0, 0]), TODAY) is None and ds.fresh(k, {}, TODAY) is None


def test_the_page_shows_the_updates_own_split_until_the_next():
    k = lambda ml: num("2026-12-26", "2026-12-26", ml)  # noqa: E731
    was = {**k(4), "split": ds.fresh(k(4), site("2026-12-25T12:00", [0, 0, 1, 1]), TODAY)}
    new = {"STORM": site("2026-12-25T12:00", [1, 1, 0, 0])}

    def run(ml, now, keep):
        calls = {"STORM": [k(ml)]}
        ds.add(calls, new, TODAY, now, [{"calls": {"STORM": [was]}}], keep=keep)
        return [x[1] for x in said(calls["STORM"][0]["split"])]
    assert run(4, NOW, True) == [0, 4], "the page: the kept one"
    assert run(4, NOW, False) == [4, 0], "a new update: the newest models"
    assert run(6, NOW, True) == [6, 0], "a number logged since the update"
    new["STORM"] = site("2026-12-26T00:00", [1, 1])         # its first hours are gone from the models
    during = dt.datetime(2026, 12, 26, 13, tzinfo=ds.UTC)
    assert run(4, during, False) == [0, 4] and run(6, during, False) == [0, 6] and run(6, during, True) == [0, 6], "under way: its last shares"


def test_a_storm_partly_on_the_ground_boxes_only_what_is_left():
    """Jackson's Dec 25-27 call as the app held it on the evening of Dec 25: 10", 2" of it on that morning's report."""
    at = ["2026-12-24T12:00Z", "2026-12-25T00:00Z", "2026-12-25T12:00Z", "2026-12-26T00:00Z", "2026-12-26T12:00Z", "2026-12-27T00:00Z"]
    split = [{"at": a, "steps": 2, "label": a, "in": x, "share": s} for a, x, s in zip(at, [0, 0, 4, 2, 0, 4], [0, 0, .4, .2, 0, .4])]
    k = {**num("2026-12-25", "2026-12-27", 10), "split": split}
    day = lambda d, x: {"d": d, "in": x}  # noqa: E731
    got = ds.left(k, [day("2026-12-24", 0), day("2026-12-25", 2)])
    assert (got["got"], got["in"], got["gap"], got["over"]) == (2, 8, False, False)
    assert [(x["at"], x["in"]) for x in got["split"]] == list(zip(at[2:], [3.5, 1.5, 0, 3]))
    assert k["split"] == split, "the split itself is kept for the next update"
    assert ds.left(k, [day("2026-12-24", 0)]) is None and ds.left(k, [day("2026-12-25", None)]) is None
    assert ds.left(k, [day("2026-12-25", 0)])["in"] == 10
    over = ds.left(k, [day("2026-12-25", 2), day("2026-12-26", 9)])
    assert (over["in"], over["split"]) == (0, None)
    done = ds.left(k, [day("2026-12-25", 2), day("2026-12-26", 3), day("2026-12-27", 4)])
    assert done["over"] and done["got"] == 9
    for reports in ([day("2026-12-26", 3)], [day("2026-12-26", 3), day("2026-12-27", 1)]):     # Dec 25's report is missing
        hole = ds.left(k, reports)
        assert hole["gap"] and not hole["over"] and hole["in"] is None and hole["split"] is None
    short = ds.left({**k, "split": [{**x, "in": i, "share": i / 10} for x, i in zip(split, [1, 8, 1, 0, 0, 0])]}, [day("2026-12-25", 4)])
    assert short["in"] == 6 and [x["in"] for x in short["split"]] == [1, 0, 0, 0], "a short start is not moved onto the days ahead"
    assert not short["dry"]
    little = ds.left({**k, "split": [{**x, "in": i, "share": i / 10} for x, i in zip(split, [0, 0, 2, 2, 2, 2])]}, [day("2026-12-25", 9.5)])
    assert little["in"] == 0.5 and little["split"] is None and not little["dry"], "too little left to place is not an empty split"
    assert ds.left({**k, "ml": None}, [day("2026-12-25", 2)]) is None
    dry = ds.left({**k, "split": [{**x, "in": 0, "share": 0} for x in split]}, [day("2026-12-25", 2)])
    assert dry["in"] == 8 and dry["split"] is None and dry["dry"]
    assert ds.left({**k, "split": None}, [day("2026-12-25", 2)])["in"] == 8
    assert ds.lines({"JHRV": [{**k, "left": got}]})[1].startswith('  under way, what the app shows: 2" reported, 8" of our total not yet; the split has on mornings not yet reported: ')


def test_each_morning_gets_its_part_and_they_add_up():
    box = lambda at, x: {"at": f"{at}Z", "steps": 2, "in": x, "share": 0}
    b = [box("2026-12-26T12:00", 1.5), box("2026-12-27T00:00", 2), box("2026-12-27T12:00", 3), box("2026-12-28T00:00", 2.5)]
    assert ds.by_morning(num("2026-12-27", "2026-12-28", 9, split=b)) == {"2026-12-27": 4, "2026-12-28": 5}
    assert ds.by_morning(num("2026-12-27", "2026-12-28", 8.5, split=b[1:] + [box("2026-12-26T12:00", 1)])) == {"2026-12-27": 3, "2026-12-28": 5.5}
    under = {"got": 4, "gap": False, "split": b[2:]}
    assert ds.by_morning(num("2026-12-27", "2026-12-28", 9, split=b, left=under)) == {"2026-12-27": 0, "2026-12-28": 5.5}
    assert ds.by_morning(num("2026-12-27", "2026-12-28", 9, split=b, left={**under, "gap": True})) == ds.by_morning(num("2026-12-27", "2026-12-28", 9, split=None)) == {}
    # a row of ours for the mornings left of a falling storm (PLAN section 52) wins over the total called before it began
    assert ds.by_morning(num("2026-12-27", "2026-12-28", 9, split=b, rest=num("2026-12-28", "2026-12-28", 10, split=[box("2026-12-27T12:00", 6), box("2026-12-28T00:00", 4)]))) == {"2026-12-28": 10}


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
