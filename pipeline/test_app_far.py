"""python3 pipeline/test_app_far.py: the word for the mornings past the end of NBM, with invented ensembles. No network."""
import datetime as dt
import json
import pathlib
import sys
import tempfile

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / "research")]
import app_far as af  # noqa: E402
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402

RUN = dt.datetime(2026, 12, 24, 0, tzinfo=am.UTC)
NOW = RUN + dt.timedelta(hours=9)
RUN_ID = "2026-12-24T00:00Z"


def answer(run, members=51, wet=(300, 324)):
    """An ensemble's hours from the day before the run: every member dry but for `wet`, run hours in which half of them get 1 mm an hour (as test_app_radar.py's)."""
    zero, n = run.replace(hour=0) - dt.timedelta(days=1), 408
    got = {"time": [f"{zero + dt.timedelta(hours=i):%Y-%m-%dT%H:%M}" for i in range(n)], "precipitation": np.zeros((members, n))}
    got["precipitation"][: members // 2, 24 + run.hour + wet[0] + 1:24 + run.hour + wet[1] + 1] = 1
    for p, t, z in ((700, -8, 3050), (600, -15, 4250), (500, -25, 5600), (400, -36, 7200)):
        got |= {f"temperature_{p}hPa": np.full((members, n), float(t)), f"wind_speed_{p}hPa": np.full((members, n), 10.0), f"geopotential_height_{p}hPa": np.full((members, n), float(z))}
    return got


def usual(times=1., day=30):
    """What both ensembles usually show on Dec 24 (30 days after Nov 24), at `times`."""
    return {n: {c: {m: v[day] * times for m, v in by.items()} for c, by in places.items()} for n, places in af.USUAL.items()}


def plain(x):
    """A place's word without what Colorado's box adds."""
    return {k: x[k] for k in ("word", "of", "to")}


def test_what_the_mornings_bring_on_average():
    assert all(len(v) == 13 for v in af.MORNING.values())
    on = lambda c, *d: round(af.average(c, dt.date(*d), dt.date(*d)), 3)  # noqa: E731
    assert (on("STORM", 2026, 12, 1), on("STORM", 2027, 1, 20), on("SMASS", 2027, 3, 31)) == (1.91, 2.49, 1.83)     # the table's own dates
    assert on("STORM", 2027, 1, 15) == 2.38 and on("CABTP", 2027, 4, 6) == 1.77                                     # between two of them, and past the last
    got = af.words(RUN_ID, usual(.7))
    assert got["STORM"]["2027-01-04"]["avg"] == round(sum(on("STORM", 2027, 1, d) for d in (4, 5, 6, 7)), 1) == 9.1 and got["STORM"]["2027-01-03"]["avg"] == 11.3        # what is usual, whatever the run says
    assert [[x["avg"] for x in got[c].values()] for c in ar.PLACES] == [[14.5, 11.8], [12.7, 10.3]], "Alta's and Jackson's average, in the chart's inches: moves with ar.WATER and far_usual.json only"


def test_from_the_10th_or_11th_report_to_the_14th():
    fell = np.zeros((2, 360))
    fell[0, 24 * 9 + 11] = 1                                                     # the last hour of the 9th morning
    fell[0, 24 * 9 + 12] = 2                                                     # the first of the 10th
    fell[1, 24 * 10 + 12] = 4                                                    # the first of the 11th
    fell[1, 24 * 14 + 11] = 8                                                    # the last of the 14th
    fell[1, 24 * 14 + 12] = 16                                                   # past it
    assert af.left(fell) == {"10": 7, "11": 6, "12": 4, "13": 4}


def test_the_word_and_its_share():
    assert set(af.USUAL) == set(af.MODELS.values()) and all(set(v) == set(af.MORNING) | set(ar.PLACES) and all(len(x) == 120 and min(x) > 0 for by in v.values() for x in by.values()) for v in af.USUAL.values())
    for times, word in ((1, "about usual"), (1.25, "snowier"), (1.24, "about usual"), (.75, "quieter"), (.76, "about usual")):
        got = af.words(RUN_ID, usual(times + 1e-9 * (times > 1)))
        assert set(got) == set(af.MORNING) | set(ar.PLACES) and list(got["STORM"]) == ["2027-01-03", "2027-01-04"] and all(plain(x) == {"word": word, "of": times, "to": "2027-01-07"} for by in got.values() for x in by.values()), (times, got)
    both = {"European": usual(1.6)["European"], "American": usual(.8)["American"]}
    assert plain(af.words(RUN_ID, both)["SMASS"]["2027-01-03"]) == {"word": "about usual", "of": 1.2, "to": "2027-01-07"}                    # the two weigh alike


def test_what_colorados_box_says():
    for times, said in ((.5, "Very quiet"), (.51, "Quiet"), (.75, "Quiet"), (.76, "Around average"), (1.24, "Around average"), (1.26, "Active"), (1.49, "Active"), (1.51, "Very active")):
        assert {af.words(RUN_ID, usual(times))[c]["2027-01-04"]["say"] for c in af.MORNING} == {said}, times
    for a, b in ((.7, .7), (1.6, 1.2), (.5, 1.5), (1, 1), (.8, 1.2)):                                           # v2 drops the first sentence where it shows the inches: it must end at the first full stop and stand alone
        first = af.words(RUN_ID, {"European": usual(a)["European"], "American": usual(b)["American"]})["STORM"]["2027-01-04"]["why"][0].split(".")[0]
        assert "ensembles" in first or "the European has" in first, first
    x = af.words(RUN_ID, usual(.7))["STORM"]["2027-01-04"]
    assert x["by"] == {"European": .7, "American": .7} and len(x["why"]) == 2 and x["why"][0] == "Both ensembles are below what they usually show this far out: each has about three quarters of its usual snow."
    assert set(af.words(RUN_ID, usual(.7))["CLN"]["2027-01-04"]) == {"word", "of", "to", "avg"}                                                                                      # Alta and Jackson keep their inches
    split = {"European": usual(1.6)["European"], "American": usual(.6)["American"]}
    x = af.words(RUN_ID, split)["SMASS"]["2027-01-03"]
    assert x["say"] == "Around average" and x["why"][0] == "The two ensembles disagree this far out: the European has about half again its usual snow, the American about two thirds. The word is the middle of the two."
    x = af.words(RUN_ID, {"European": usual()["European"], "American": usual(1.2)["American"]})["SMASS"]["2027-01-03"]
    assert x["why"][0] == "This far out, the European has about its usual snow, the American about a quarter more."
    assert af.words(RUN_ID, usual(.8))["SMASS"]["2027-01-03"]["why"][0].startswith("Both ensembles are a little below what they usually show")                                    # still around average
    assert af.words(RUN_ID, usual())["SMASS"]["2027-01-03"]["why"][0] == "Both ensembles are close to what they usually show this far out."
    assert all(not af.short(af.share(v / 100)).endswith((" of", " than", "about", " its", " snow")) for v in range(0, 400))


def test_early_or_late():
    for more, end in ((1, "."), (1.3, ". The snow leans early, toward January 4 and 5."), (.7, ". The snow leans late, toward January 6 and 7.")):
        by = usual()
        for v in by.values():                                                    # the 11th and 12th morning at `more` times their usual, the 13th and 14th at what is left of 2
            x = v["STORM"]
            x["11"], x["13"] = more * (x["11"] - x["13"]) + (2 - more) * x["13"], (2 - more) * x["13"]
        assert af.words(RUN_ID, by)["STORM"]["2027-01-04"]["why"][0].split("this far out")[1].split("usual")[-1].endswith(end) and ("leans" in af.words(RUN_ID, by)["STORM"]["2027-01-04"]["why"][0]) == (more != 1), more
    old = {n: {c: {m: x for m, x in v.items() if m in ("10", "11")} for c, v in p.items()} for n, p in usual().items()}
    assert "leans" not in af.words(RUN_ID, old)["STORM"]["2027-01-04"]["why"][0]                                                                                              # a run held from before the late part was kept
    assert af.days(dt.date(2027, 1, 31), dt.date(2027, 2, 1)) == "January 31 and February 1" and af.days(dt.date(2027, 1, 5), dt.date(2027, 1, 7)) == "January 5 to 7"


def test_early_or_late_at_alta_and_jackson():
    """The page's own fields there, beside the inches: which part, and its days; Colorado has them in what its tap opens."""
    for more, want in ((1, None), (1.19, None), (1.21, ("early", "The snow leans early, toward January 4 and 5.")), (.79, ("late", "The snow leans late, toward January 6 and 7."))):
        by = usual()
        for v in by.values():                                                    # early at `more` times its usual, late at what is left of 2: 0.4 apart at 1.2
            for c in ("CLN", "STORM"):
                x = v[c]
                x["11"], x["13"] = more * (x["11"] - x["13"]) + (2 - more) * x["13"], (2 - more) * x["13"]
        got = af.words(RUN_ID, by)
        x = got["CLN"]["2027-01-04"]
        assert (want is None and "lean" not in x and "leans" not in x) or (x["lean"], x["leans"]) == want, (more, x)
        assert "why" not in x and "lean" not in got["STORM"]["2027-01-04"] and "lean" not in got["JHRV"]["2027-01-04"] and "lean" not in got["CLN"]["2027-01-03"]       # from the 10th on it is another split
    old = {n: {c: {m: x for m, x in v.items() if m in ("10", "11")} for c, v in p.items()} for n, p in usual(2).items()}
    assert "lean" not in af.words(RUN_ID, old)["CLN"]["2027-01-04"]


def test_the_run_before():
    tail = lambda now, was: af.words(RUN_ID, usual(now), usual(was, 29))["CO070"]["2027-01-04"]["why"][0].split("The run a day earlier ")[1]  # noqa: E731
    assert tail(.7, .7) == "also said quiet for all but the last of these days." and tail(.7, .4) == "said very quiet for all but the last of these days."      # it ends on the 6th, the word on the 7th
    assert tail(.7, 1) == "said around average for all but the last of these days, so the word has changed."
    assert "earlier" not in af.words(RUN_ID, usual(.7))["CO070"]["2027-01-04"]["why"][0]
    assert "earlier" not in af.words("2026-11-24T00:00Z", usual(day=0), usual(day=0))["CO070"]["2026-12-05"]["why"][0]                                                         # no usual the day before the first


def heights(eu=5, ai=5, low=146, clear=True, days=range(1, 16)):
    """compare.json: the same pattern on every day at 5 pm (00z)."""
    return {"days": [{"t": am.iso(RUN + dt.timedelta(days=k)), "west": [eu, ai], "low": [low, low], "clear": clear} for k in days]}


def test_the_pattern():
    at, dip = (dt.date(2027, 1, 4), dt.date(2027, 1, 7)), "The trough, the dip in the jet stream that carries storms, "
    p = lambda now="quiet", **k: af.pattern(heights(**k), now, at)  # noqa: E731
    assert p() == dip + "sits about 1,100 miles off the West Coast. Pressure over the West is about usual. The European AI ensemble has nearly the same pressure over the West."
    for x, w in ((128.4, "about 200 miles off the West Coast"), (125, "near the West Coast"), (112, "over the West, upstream of Colorado"), (105, "over the Rockies"), (99, "east of Colorado, already past it")):
        assert {p(w_, low=x) for w_ in ("quiet", "around average", "very active")} == {dip + f"sits {w}. Pressure over the West is about usual. The European AI ensemble has nearly the same pressure over the West."}      # where it is, whatever the word
    assert p(low=None, eu=40, ai=40).startswith("No clear trough") and "there is higher than usual" in p(low=None, eu=40, ai=40) and "Pressure over the West is lower than usual." in p(eu=-30, ai=-30)
    assert p(ai=-50).endswith("brings lower pressure into the West, a sign against \"quiet\".") and p("very active", ai=-50).endswith(", which fits \"active\".") and p("around average", ai=-50).endswith(", which leans toward more snow.")
    assert p(ai=50).endswith("keeps higher pressure over the West, which fits \"quiet\".") and p("around average", ai=50).endswith(", which leans toward less snow.") and p(ai=-50, clear=False).endswith("ensemble is not clearly different there.")
    for days, w in (((160, 140, 120, 104), "is about 1,800 miles off the West Coast at first and over the Rockies by the end."), ((118, 112, 104, 98), "is over the West at first and east of Colorado by the end."),
                    ((105, 160, 160, 105), "is anywhere from about 1,800 miles off the West Coast to over the Rockies over these days."), ((146, 140, 139, 144), "sits about 900 miles off the West Coast."), ((118, None, None, 118), "No clear")):
        j = heights()
        for d, x in zip(j["days"][10:14], days):                                                                 # the stretch's four days, at 5 pm on Jan 3 to 6
            d["low"] = [x, x]
        assert (w if w == "No clear" else dip + w) in af.pattern(j, "quiet", at), (days, af.pattern(j, "quiet", at))
    assert p(days=range(1, 14)) and p(days=range(1, 13)) is None                                                  # a run that ends a day short still tells; two days short doesn't
    one = heights()
    one["days"][9]["west"] = [900, 900]                                                                          # 5 pm on Jan 2 is in the report of the 3rd, before the stretch
    assert af.pattern(one, "quiet", at) == p()
    noon = {"days": [d | {"t": d["t"].replace("T00", "T12"), "west": [900, 900] if d["t"] < "2027-01-04" or d["t"] > "2027-01-08" else d["west"]} for d in heights()["days"]]}
    assert af.pattern(noon, "quiet", at) == p()                                                                  # a 12z run's days end with the report, at 5 am
    for bad in ({}, {"days": None}, [], {"days": [{}] * 15}, {"days": [d | {"west": [None, None]} for d in heights()["days"]]}, {"days": [{k: v for k, v in d.items() if k != "clear"} for d in heights()["days"]]}):
        assert af.pattern(bad, "quiet", at) is None and len(af.words(RUN_ID, usual(.7), None, bad)["STORM"]["2027-01-04"]["why"]) == 2 and len(af.words(RUN_ID, usual(.7), None, bad)) == 7
    x = af.words(RUN_ID, usual(.7), None, heights())["STORM"]["2027-01-04"]["why"]
    assert len(x) == 3 and x[1] == p()


def test_the_details_are_the_tested_ones():
    import far_detail as fd
    assert (fd.MUCH, fd.LEAN) == (af.MUCH, af.LEAN) and [(a[0], a[1] + 1, b[0], b[-1]) for a, b in fd.SPANS.values()] == [(m, m + 2, m + 2, af.LAST) for m in af.FIRST]
    assert set(af.FELL) == {af.say(v / 100) for v in range(0, 300)} and set(af.BEAT) == {v.split()[-1] for v in af.FELL}
    assert af.meant("quiet") == 'In six past winters the five Colorado mountains got about two thirds of their usual snow after "quiet" this far out. Counting all quiet runs together, it beat the usual about 1 time in 6.'
    assert "no test of its own" in af.meant("very active") and not any("no test" in af.meant(w) for w in af.FELL if w != "very active")


def test_no_word_outside_the_tested_dates():
    assert af.words("2026-11-23T00:00Z", usual()) == {} and af.words("2027-03-24T00:00Z", usual()) == {} and af.words("2026-08-01T00:00Z", usual()) == {}
    assert af.words("2026-11-24T00:00Z", usual(day=0))["STORM"]["2026-12-04"]["of"] == 1 and af.words("2027-03-23T00:00Z", usual(day=119))["STORM"]["2027-04-02"]["of"] == 1


def test_it_is_the_tested_word():
    import far_words as fw
    assert (fw.SNOWIER, fw.QUIETER, tuple(fw.FAR)) == (af.SNOWIER, af.QUIETER, tuple(range(10, 15))) and set(fw.HOME) == set(af.MORNING)
    assert all(af.word(x) == fw.word(x) for x in (0, .75, .7501, 1, 1.2499, 1.25, 3))
    plain, water = ar.snow(answer(RUN), RUN, "STORM", "European", 1)
    ground = am.STAKE["STORM"] * .3048
    at = lambda h: np.interp(h, (3050, 4250, 5600, 7200), (265.15, 258.15, 248.15, 237.15))  # noqa: E731
    assert abs(plain[0].sum() / water[0].sum() - (am.UTAH[0] + sum(a * b for a, b in zip(am.UTAH[1:], (at(ground + 400), at(ground + 2400), 10, 10))))) < .01     # Utah's ratio, no trim and no bend
    assert abs(water[0].sum() - 24 / 25.4) < 1e-6                                                                                                                # and no factor
    assert np.allclose(ar.snow(answer(RUN), RUN, "CLN", "European")[0], ar.snow(answer(RUN), RUN, "CLN", "European", ar.WATER["CLN"]["European"])[0])             # Alta is as it was


def radar(times=1., runs=(RUN_ID,), day=30):
    """radar.json with these runs, every member at `times` what its ensemble usually shows on Dec 24, all of mornings 11 to 14 in the 12th's third quarter, the 10th's in its last; and 9" before and 7" after, which must not count."""
    def member(name, c):
        ten, rest = (af.USUAL[name][c][m][day] * times * ar.WATER[c][name] * 10 for m in ("10", "11"))
        fell = np.zeros(61)
        fell[38], fell[42], fell[48], fell[59] = 90, ten - rest, rest, 70                                          # hour 228 ends the 9th morning, 252 the 10th, 276 to 300 is the 12th, 348 ends the 14th
        return fell.cumsum().tolist()
    return {"raised": ar.WATER, "runs": {n: {r: {c: [member(n, c)] * ar.MEMBERS[n] for c in ar.PLACES} for r in runs} for n in af.MODELS.values()}}


def test_alta_and_jackson_from_the_chart():
    with tempfile.TemporaryDirectory() as t:
        site = pathlib.Path(t)
        (site / "data").mkdir()
        put = lambda j: (site / "data" / "radar.json").write_text(json.dumps(j))  # noqa: E731
        for times, word in ((1, "about usual"), (1.3, "snowier"), (.7, "quieter")):
            put(radar(times))
            run, by = af.chart(site, NOW)
            assert run == RUN_ID and {c: {d: plain(x) for d, x in v.items()} for c, v in af.words(run, by).items()} == {c: {d: {"word": word, "of": times, "to": "2027-01-07"} for d in ("2027-01-03", "2027-01-04")} for c in ar.PLACES}, (times, af.words(run, by))
        x = radar(1)
        for by in x["runs"].values():
            for held in by[RUN_ID].values():
                for m in held:
                    m[52:] = [v + 300 for v in m[52:]]                                                             # 30" more on the 13th, in the late part of both words
        put(x)
        assert all([(w["lean"], w["leans"].split("toward ")[1]) for w in af.words(*af.chart(site, NOW))[c].values()] == [("late", "January 5 to 7."), ("late", "January 6 and 7.")] for c in ar.PLACES)
        x, fell = radar(1), np.zeros(61)
        fell[[46, 47, 50, 51, 58, 59]] = 1, 2, 4, 8, 16, 32                                                         # the last and first six hours either side of the 11th, the 12th and the 14th morning's end
        for by in x["runs"].values():
            by[RUN_ID] = {c: [fell.cumsum().tolist()] for c in ar.PLACES}
        put(x)
        got = af.chart(site, NOW)[1]["American"]["CLN"]
        assert {m: round(v * 10 * ar.WATER["CLN"]["American"]) for m, v in got.items()} == {"10": 31, "11": 31, "12": 30, "13": 24}
        twice = radar(1)
        for c in ar.PLACES:                                                                                         # another water factor moves the inches, not the word
            twice["raised"] = twice["raised"] | {c: {n: 2 * v for n, v in ar.WATER[c].items()}}
            for n in af.MODELS.values():
                twice["runs"][n][RUN_ID][c] = [[2 * x for x in m] for m in twice["runs"][n][RUN_ID][c]]
        put(twice)
        assert af.words(*af.chart(site, NOW))["CLN"]["2027-01-03"]["of"] == 1
        noon, next_day = "2026-12-24T12:00Z", "2026-12-25T00:00Z"
        put(radar(1, (RUN_ID, noon)))
        assert af.chart(site, NOW + dt.timedelta(hours=12))[0] == RUN_ID                                            # a 12z run gets no word
        j = radar(1, (RUN_ID, next_day))
        del j["runs"]["American"][next_day]
        put(j)
        assert af.chart(site, NOW + dt.timedelta(days=1))[0] == RUN_ID                                              # nor a run one ensemble has alone
        assert af.chart(site, RUN + dt.timedelta(days=2, hours=1)) == (None, {})                                    # nor one over two days old
    assert ar.TRIM == {"CLN": .9, "JHRV": 1}, "far_usual.json was made with this much off: make Alta's and Jackson's usual again (research/far_utah_wyoming.py usual)"


def run_far(site, newest, fail=(), now=NOW):
    ask = []

    def read(model, place):
        ask.append(model)
        if model in fail:
            raise OSError("down")
        return answer(newest[model], ar.MEMBERS[af.MODELS[model]])
    was, ar.newest, ar.read = (ar.newest, ar.read), newest.get, read
    try:
        bad = af.far(site, now)
    finally:
        ar.newest, ar.read = was
    return bad, json.loads((site / "data" / "far-words.json").read_text()), ask


def test_what_it_keeps():
    eu, us = af.MODELS
    next_day = RUN + dt.timedelta(days=1)
    with tempfile.TemporaryDirectory() as t:
        site = pathlib.Path(t)
        (site / "data").mkdir()
        bad, j, ask = run_far(site, {eu: RUN, us: RUN - dt.timedelta(hours=6)})
        assert len(bad) == 1 and bad[0].startswith("Alta and Jackson, from radar.json: ") and j["chart"] is None     # no chart: said, and Colorado goes on
        (site / "data" / "radar.json").write_text(json.dumps(radar(1.3)))
        bad, j, ask = run_far(site, {eu: RUN - dt.timedelta(hours=6), us: RUN - dt.timedelta(hours=6)})
        assert not bad and ask == [] and j["run"] is None and j["chart"] == RUN_ID and set(j["places"]) == set(ar.PLACES)     # Alta and Jackson don't wait for Colorado's reads
        bad, j, ask = run_far(site, {eu: RUN, us: RUN - dt.timedelta(hours=6)})
        assert not bad and ask == [] and j["run"] is None and set(j["places"]) == set(ar.PLACES)                               # one ensemble alone says nothing; an 18z is never read
        bad, j, ask = run_far(site, {eu: RUN + dt.timedelta(hours=6), us: RUN})
        assert not bad and set(ask) == {us} and j["run"] == RUN_ID and j["last"] == "2027-01-07" and j["places"]["STORM"]["2027-01-03"]["word"] in ("snowier", "about usual", "quieter") and j["places"]["CLN"]["2027-01-03"]["word"] == "snowier"
        assert run_far(site, {eu: RUN, us: RUN})[2] == []                                                            # held: nothing is asked again
        was, ar.newest = ar.newest, lambda model: (_ for _ in ()).throw(SystemExit(json.loads((site / "data" / "far-words.json").read_text())["made"]))
        try:
            af.far(site, NOW + dt.timedelta(minutes=30))
            raise AssertionError("the read should have been cut off")
        except SystemExit as e:
            assert str(e) == am.iso(NOW + dt.timedelta(minutes=30))                                                  # cut off in its reads, it has already written what was at hand
        finally:
            ar.newest = was
        bad, j, _ = run_far(site, {eu: next_day, us: next_day}, fail=(us,), now=next_day + dt.timedelta(hours=9))
        assert len(bad) == 1 and bad[0].startswith("American: ") and j["run"] == RUN_ID                              # the last run both have
        bad, j, _ = run_far(site, {eu: RUN, us: RUN}, now=RUN + dt.timedelta(days=2, hours=1))
        assert j["run"] is None and j["places"] == {} and j["last"] is None                                          # and none when that is over two days old
        (site / "data" / "compare.json").write_text(json.dumps(heights()))
        bad, j, _ = run_far(site, {eu: next_day, us: next_day}, now=RUN + dt.timedelta(days=2, hours=1))
        why = j["places"]["STORM"]["2027-01-05"]["why"]
        assert j["run"] == am.iso(next_day) and RUN_ID in j["held"]["European"] and "The run a day earlier said " in why[0] and why[1].startswith("The trough")     # the run before is still set beside it, and the pattern read


if __name__ == "__main__":
    for name, t in list(globals().items()):
        if name.startswith("test_"):
            t()
            print("ok", name)
