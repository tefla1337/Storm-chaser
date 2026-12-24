"""python3 pipeline/test_new_runs.py: which jobs new_runs.py starts, and how often. No network."""
import contextlib
import datetime as dt
import io
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import new_runs as nr  # noqa: E402

A, B = "2026-12-24T00:00Z", "2026-12-24T12:00Z"
NOW = dt.datetime(2026, 12, 24, 18, 30, tzinfo=dt.timezone.utc)


def page(**k):
    return {"made": "2026-12-24T18:20Z", **{x: B for x in ("track", "full", "total", "flow", "snow", "light", "page rrfs", "page ens", "rrfs", "utah", "read")},
            "ens": {n: B for n in nr.ENSEMBLES.values()}, "kept": {}} | k


NEW = {k: B for k in ("track", "upper", "flow", "snow", "light", "rrfs", "utah")} | {f"ens {n}": B for n in nr.ENSEMBLES.values()}


def test_nothing_new_starts_nothing():
    assert nr.due(page(), NEW) == []
    assert nr.due(page(), {}) == []                                     # no source answered
    assert nr.due(page(snow="2026-12-24T18:00Z"), NEW) == []            # the page is ahead of what a source says


def test_each_source_starts_its_own_job():
    jobs = lambda h: [w[:2] for w in nr.due(h, NEW)]
    assert jobs(page(track=A, full=A, total=A)) == [("app", "track"), ("app", "total"), ("app", "full")]
    assert nr.due(page(track=A, full=A, total=A), NEW | {"upper": A}) == [("app", "track", B)]       # just in, no upper air yet
    assert jobs(page(full=None)) == [("app", "full")]                   # and then it has
    assert jobs(page(light=A)) == [("flow", "light")]
    assert jobs(page(ens=page()["ens"] | {"American": A})) == [("flow", "ens American")]
    assert jobs(page(ens={})) == [("flow", f"ens {n}") for n in nr.ENSEMBLES.values()]


def test_a_utah_picture_goes_through_its_three_jobs():
    old = {"utah": A, "read": A, "page ens": A}
    assert nr.due(page(**old), NEW) == [("plumes", "utah", B)]
    assert nr.due(page(**old | {"utah": B}), NEW) == [("keep_runs", "utah", B)]
    held = old | {"utah": B, "read": B}
    assert nr.due(page(**held, kept={"ens": "2026-12-24T18:10:00Z"}), NEW) == []       # the page was made after that, and couldn't use it
    assert nr.due(page(**held, kept={"ens": "2026-12-24T18:25:00Z"}), NEW) == [("app", "utah", B)]
    assert nr.due(page(**{"page rrfs": A}, kept={"rrfs": "2026-12-24T18:25:00Z"}), NEW) == [("app", "rrfs", B)]


def test_a_run_is_asked_for_twice_at_most():
    asked, w, at = {}, [("app", "track", B), ("app", "total", B), ("flow", "light", B)], lambda m: NOW + dt.timedelta(minutes=m)
    assert nr.pick(w, asked, at(0)) == {"app": [f"track {B}", f"total {B}"], "flow": [f"light {B}"]}       # one start a job
    assert nr.pick(w, asked, at(4)) == {}
    assert nr.pick(w + [("app", "snow", B)], asked, at(8)) == {"app": [f"snow {B}"]}
    assert list(nr.pick(w, asked, at(30))) == ["app", "flow"]
    assert nr.pick(w, asked, at(90)) == {}


def test_utah_is_asked_only_for_runs_newer_than_ours():
    asked, was = [], nr.utah_posted
    nr.utah_posted = lambda p, r: asked.append(f"{r:%d%H}") or f"{r:%d%H}" != "2412"
    try:
        now = dt.datetime(2026, 12, 24, 17, 30, tzinfo=dt.timezone.utc)
        assert nr.utah_newest("rrfs", now, "2026-12-24T00:00Z") == "2026-12-24T06:00Z" and asked == ["2412", "2406"]
        assert nr.utah_newest("rrfs", now, "2026-12-24T06:00Z") == "2026-12-24T06:00Z"
        asked.clear()
        assert nr.utah_newest("ens", now, "2026-12-24T00:00Z") == "2026-12-24T00:00Z" and asked == []       # 12z can't be up yet
    finally:
        nr.utah_posted = was


def test_a_source_that_fails_is_left_out():
    real = nr.am.newest_single, nr.am.newest_flow, nr.am.newest_snow, nr.al.newest, nr.utah_newest, nr.ff.model_run
    boom = lambda *a, **k: 1 / 0
    try:
        nr.am.newest_single = nr.am.newest_flow = nr.am.newest_snow = nr.al.newest = nr.utah_newest = boom
        nr.ff.model_run = lambda k: NOW if k == "ncep_gefs05" else None
        with contextlib.redirect_stdout(io.StringIO()) as said:
            assert nr.posted(NOW, page()) == {"ens American": "2026-12-24T18:30Z"}
        assert "track: ZeroDivisionError" in said.getvalue() and "ens European: OSError" in said.getvalue()
    finally:
        nr.am.newest_single, nr.am.newest_flow, nr.am.newest_snow, nr.al.newest, nr.utah_newest, nr.ff.model_run = real


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
