"""Tests for short_read.py: python3 pipeline/test_short_read.py   (no network; the single run's pictures need pillow, as the script does)"""
import datetime as dt
import io
import json
import pathlib
import subprocess
import sys
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import short_read as sr  # noqa: E402

UTC, TODAY = dt.timezone.utc, dt.date(2026, 12, 26)
T = lambda h: dt.datetime(2026, 12, 26, h, tzinfo=UTC)  # noqa: E731
DAYS = [f"2026-12-{d}" for d in range(26, 32)]
K = {"first": "2026-12-28", "last": "2026-12-29", "ml": 12.0, "lo": 5.0, "hi": 20.0}
BASE = {"at": "2026-12-26T15:30Z", "models": {"CLN": [{"d": d, "nbm": 6.0, "ecmwf": 6.0, "gefs": 6.0} for d in DAYS]}}


def runs(*waters):
    """An ensemble's runs, one every 6 h from 00z, each with this much water a day."""
    return [(T(6 * n + 5), f"20261226{6 * n:02d}", {"CLN": dict.fromkeys(DAYS, w)}) for n, w in enumerate(waters)]


def said(nbm=6.0, gefs=(.5, .5, .5), ecmwf=(.5,), k=K, **more):
    return sr.card("CLN", k, more.pop("base", BASE), {"ecmwf": runs(*ecmwf), "gefs": runs(*gefs)}, {"CLN": dict.fromkeys(DAYS, nbm)}, TODAY, **more)


def test_one_new_run_is_one_vote_of_three():
    line, look = said()
    assert look is False and line == '  Alta 2026-12-28..2026-12-29: ours 12" (5-20). Average 12.0" -> 12.0" (NBM 12.0 -> 12.0, European 12.0 -> 12.0, American 12.0 -> 12.0): stands', line
    line, look = said(gefs=(.5, .5, 0.05))                            # the American lost nine tenths: 10.8" of its 12", 3.6" of the average, under a third
    assert look is False and 'Average 12.0" -> 8.4"' in line, line
    assert said(gefs=(.5, .5, 0))[1] is True, 'all of it: 4" of 12" is a third'
    assert said(gefs=(.5, .5, 1.75))[1] is True and said(gefs=(.5, .5, .95))[1] is False, 'up by 5" or a third too'
    assert said(gefs=(.5, .1, .1))[1] is False, "the run in by the last update is what it is set against, not the one before"


def test_the_bar():
    for was, now, want in ((12, 8, True), (12, 8.1, False), (3, 1, True), (3, 1.1, False), (20, 25, True), (20, 24.9, False), (1, 2.9, False)):
        assert sr.moved(was, now) is want, (was, now)


def test_what_cannot_be_compared_is_by_eye():
    none = {**BASE, "models": {"CLN": [{"d": d, "nbm": 6.0} for d in DAYS]}}
    line, look = said(base=none)
    assert look is None and "BY EYE: only NBM 12.0 -> 12.0 can be compared" in line, line
    assert said(k={**K, "last": "2027-01-02"})[1] is None                      # beyond what any run holds
    line, look = said(gefs=(.01, .01, .3))
    assert look is None and 'BY EYE: American was dry and now has 0.6" of water' in line, line           # no share to take, so never "stands"
    assert "European 12.0 -> 12.0" in said(ecmwf=(.01, .01))[0], "dry then and now: it hasn't moved"


def test_only_the_mornings_still_ahead_count():
    falling = {**K, "first": "2026-12-25", "last": "2026-12-27"}
    assert '2026-12-27..2026-12-27: ours 12" (5-20). Average 6.0"' in said(k=falling)[0]
    assert 'ours 3"' in said(k={**falling, "rest": {**falling, "ml": 3.0}})[0], "what is left of a falling storm is the number that counts"


def test_utahs_charts_take_the_place_of_the_water():
    line, look = said(charts={"ecmwf": (12.0, 4.0), "gefs": (12.0, 5.0)})
    assert look is True and "European 12.0 -> 4.0, American 12.0 -> 5.0" in line


def test_the_danger_of_one_run():
    a, b = ({"CLN": {d: w for d in DAYS}} for w in (.4, .19))
    assert sr.danger(b, a, "CLN", DAYS[2:3])[2] and not sr.danger(a, a, "CLN", DAYS[2:3])[2] and not sr.danger(b, a, "CLN", ["2027-01-20"])[2]
    small = {"CLN": {d: .1 for d in DAYS}}
    assert not sr.danger({"CLN": dict.fromkeys(DAYS, 0)}, small, "CLN", DAYS[2:4])[2], 'under 0.3" there was nothing to lose'


def test_which_single_run_against_which():
    have = {"track": ["2026-12-26T12:00Z", "2026-12-26T00:00Z", "2026-12-25T12:00Z"], "short": {"track": ["2026-12-26T18:00Z", "2026-12-26T06:00Z"]}}
    assert sr.pair(have, False) == ("2026-12-26T12:00Z", "2026-12-26T00:00Z") and sr.pair(have, True) == ("2026-12-26T18:00Z", "2026-12-26T12:00Z")


class Branch:
    """The site branch with one run, 1.0" of water in every 6 h at every resort."""

    def read(self, branch, path):
        frames = [{"h": h, "img": f"track/x-{h:03d}.webp"} for h in range(6, 61, 3)]
        return json.dumps({"run": "2026-12-26T00:00Z", "w": -152, "n": 57, "step": 0.1, "frames": frames})


def test_the_single_runs_water_comes_off_the_pictures():
    try:
        from PIL import Image
    except ImportError:
        return
    buf = io.BytesIO()
    Image.new("RGB", (601, 321), (50, 0, 0)).save(buf, "PNG")                                    # 50: (50 / 100) squared, a quarter inch
    with mock.patch.object(sr.subprocess, "run", return_value=mock.Mock(stdout=buf.getvalue())) as git:
        got = sr.single(Branch(), "2026-12-26T00:00Z")
    assert got["CLN"] == {"2026-12-27": 1.0, "2026-12-28": 1.0} and set(got) == set(sr.SITES), got["CLN"]       # the 26th's morning is half a day, so out; hours 9, 15... are no 6 h step
    assert git.call_count == 10


def test_the_page():
    """Every part of it, from saved pieces: what each of the four prints, and the last line."""
    ens = {"gefs": runs(.5, .5, .02), "ecmwf": runs(.5, .5)}
    calls = {"utah": [{"call": "WATCH", "site": "CLN", "from": "2026-12-28", "to": "2026-12-29", "tier": "1"}, {"call": "SKIP", "site": "CLN", "from": "2026-12-30", "to": "2026-12-30", "tier": "3"}]}
    water = lambda git, run: {c: dict.fromkeys(DAYS, .5 if "T00" in run else .1) for c in sr.SITES}  # noqa: E731
    git = mock.Mock(read=lambda b, p: json.dumps({"track": ["2026-12-26T12:00Z", "2026-12-26T00:00Z"], "short": {"track": ["2026-12-26T18:00Z"]}}))

    def page(what, nbm=6.0, single=water, now=T(19)):
        with mock.patch.object(sr.su, "load", return_value=[{**BASE, "runs": {}}]), mock.patch.object(sr, "flow_runs", lambda g, k: ens["gefs" if "gefs" in k else "ecmwf"]), \
             mock.patch.object(sr, "nbm", lambda g: {"CLN": dict.fromkeys(DAYS, nbm)}), mock.patch.object(sr, "single", single), mock.patch.object(sr, "utah", lambda *a: ([], {})), \
             mock.patch.object(sr.ad, "our_calls", return_value=(None, {"CLN": [K, {**K, "first": "2026-12-25", "last": "2026-12-26"}]}, [])), mock.patch.object(sr.ad, "decisions", return_value=calls):
            return sr.report(what, git, now)
    noon = page("noon")
    assert noon[0].startswith("EUROPEAN SINGLE RUN, 2026-12-26T12:00Z against 2026-12-26T00:00Z") and "  CLN   all 2.5>0.5: Sun 12/27 0.50>0.10" in noon[1]
    assert any(x.startswith("AMERICAN ENSEMBLE, 12z Sat 12/26 (saved 10:00 AM) against 06z Sat 12/26") for x in noon)
    assert any("(European 06z Sat 12/26, now 06z Sat 12/26, American 06z Sat 12/26, now 12z Sat 12/26):" in x for x in noon), "which runs then and now"
    assert sum("ours 12" in x for x in noon) == 1, "a storm that is over isn't looked at"
    assert "WATCH Utah (Alta) 2026-12-28..2026-12-29, tier 1. Single run, water on its mornings: 1.00 -> 0.20: DANGER" in "\n".join(noon) and not any("SKIP" in x for x in noon)
    assert noon[-2] == f"A row, if one is due: method {sr.bc.current_method()}, writer <model>/short@12:00"
    assert noon[-1] == "DANGER: WATCH Utah 2026-12-28..2026-12-29.", noon[-1]
    assert "LOOK AT: Alta 2026-12-28..2026-12-29." in page("noon", nbm=4.0)[-1]
    utah = page("utah")
    assert utah[:2] == ["UTAH'S CHARTS:", "  none newer than those our numbers had"] and utah[-1] == "NOTHING REACHES THE BAR: no number and no call moves."
    night = page("night")
    assert not any("AMERICAN" in x for x in night) and "DANGER" in night[-1]

    def down(*a):
        raise subprocess.CalledProcessError(128, "git")
    broken = page("night", single=down)
    assert "EUROPEAN SINGLE RUN: couldn't be read (CalledProcessError" in broken[0] and broken[-1].startswith("NOTHING"), "the ensembles still count"
    late = page("noon", now=T(22))
    assert "2026-12-26T12:00Z, not a new one" in late[0] and "DANGER" not in late[-1], "a run already read says nothing new"


def test_the_steps_name_the_commands_that_exist():
    """SCAN-SHORT.md: the four names, in the script's words, and short enough to be read whole."""
    text = (pathlib.Path(__file__).resolve().parent / "SCAN-SHORT.md").read_text(encoding="utf-8")
    assert len(text.splitlines()) <= 100 and all(f"| `{x}` |" in text for x in ("noon", "utah", "evening", "night"))
    scan = (pathlib.Path(__file__).resolve().parent / "SCAN.md").read_text(encoding="utf-8")
    for title in ("Write step 4: forecast log", "Single-morning number", "Draft call and live trips", "At WATCH or higher", "Write step 3: open calls and the decision log", "The afternoon update", "Method version"):
        assert title in text and f" {title}\n" in scan, title


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
