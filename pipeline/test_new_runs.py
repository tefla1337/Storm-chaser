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


KINDS = ("light", *nr.ENSEMBLES.values())


def page(**k):
    return {"kept": "2026-12-24T17:20Z", "full": True, "rrfs fetched": "2026-12-24T17:11Z", "utah fetched": "2026-12-24T17:11Z", "rrfs saved": "2026-12-24T17:13Z",
            "utah saved": "2026-12-24T17:19Z", **{x: B for x in ("track", "total", "short", "flow", "snow", "page rrfs", "page utah", "rrfs", "utah", "read", *KINDS)},
            **{f"page {n}": B for n in KINDS}} | k


NEW = {k: B for k in ("track", "upper", "short", "flow", "snow", "rrfs", "utah", *KINDS)}


def test_nothing_new_or_nothing_known_starts_nothing():
    assert nr.due(page(), NEW) == []
    assert nr.due(page(), {}) == []                                     # no source answered
    assert nr.due({}, NEW) == []                                        # GitHub didn't
    assert nr.due(page(snow="2026-12-24T18:00Z"), NEW) == []            # the page is ahead of what a source says
    for k in page():                                                    # any one part missing, with everything old: no crash
        nr.due({x: v for x, v in page(**{y: A for y in NEW}, **{"page rrfs": A, "page utah": A}).items() if x != k}, NEW)
        assert nr.due({x: v for x, v in page().items() if x != k}, NEW) == []


def test_the_european_run_comes_in_two_steps():
    old = page(track=A, total=A)
    assert nr.due(old, NEW | {"upper": A}) == [("app", "track", B)]     # just in, no upper air yet
    first = page(full=False, total=A)
    assert nr.due(first, NEW | {"upper": A}) == []                      # shown so, and still none
    assert [w[:2] for w in nr.due(first, NEW)] == [("app", "track's upper air"), ("app", "total")]


def test_a_06z_or_18z_run_starts_the_page_until_both_its_maps_are_there():
    new = NEW | {"short": "2026-12-24T18:00Z"}
    assert nr.due(page(), new) == [("app", "short", "2026-12-24T18:00Z")]
    assert nr.due(page(short="2026-12-24T18:00Z"), new) == []
    was, lists = nr.stored, {}
    nr.stored = lambda branch, path: {"track": [B], "total": [B], **lists} if path.endswith("runs.json") else 1 / 0
    try:
        for lists, held in (({}, ""), ({"short": {"track": [B], "total": []}}, ""), ({"short": {"track": [B, A], "total": [A]}}, A), ({"short": {"track": [B], "total": [B]}}, B)):
            with contextlib.redirect_stdout(io.StringIO()):
                assert nr.holds()["short"] == held
    finally:
        nr.stored = was


def test_flow_first_and_then_the_page():
    for n in KINDS:
        assert nr.due(page(**{n: A, f"page {n}": A}), NEW) == [("flow", n, B)]
        assert nr.due(page(**{f"page {n}": A}), NEW) == [("app", n, B)]


def test_our_own_early_read_of_the_european():
    late = {"European": A, "page European": A, "European AI": A, "page European AI": A, "page early": "", "flow early": ""}
    held = lambda run, whole, **k: page(**late | {"early": run, "early whole": whole} | k)  # noqa: E731
    up, none = NEW | {"European": A, "European AI": A, "early": B}, NEW | {"European": A, "European AI": A, "early": ""}
    assert nr.due(held(A, A), up) == [("early_ens", "early European", B)]
    assert nr.due(held(A, A), none) == []                                                                  # nothing being posted
    assert nr.due(held("", ""), up) == [("early_ens", "early European", B)]                                # the first run ever: no branch
    assert nr.due(held(A, A, European=B, **{"page European": B}), up | {"European": B}) == []               # Open-Meteo has it already
    ten = held(B, "")
    assert nr.due(ten, up) == [("early_ens", "early European", B), ("flow", "early European", B)]          # the job is still going, or has to go again
    assert nr.due(ten | {"flow early": B, "early whole": B}, none) == []                                   # the others aren't on the page: their build brings it
    both = ten | {"flow early": B, "early whole": B, "European AI": B, "page European AI": B, "page American": B}
    assert nr.due(both, none) == [("app", "early European", B)]
    assert nr.due(both | {"page early": B}, none) == []
    assert nr.due(both | {"page early": B}, up) == []                                                      # still on the source's shelf, and we have it whole
    assert nr.due(both | {"early whole": ""}, none) == []                                                  # day 10 only: no chart
    assert nr.due({k: v for k, v in held(A, A).items() if not k.startswith("early")}, up) == []            # the branch couldn't be read
    was, code = nr.stored, 404

    def stored(branch, path):
        if branch == "early" and code:
            raise nr.urllib.error.HTTPError(path, code, "", None, None)
        return {"early": {"run": "2026122412", "hours": hours}, "flow": {"latest_runs": {}, "early": "2026122412"}}[branch]
    nr.stored = stored
    try:
        for code, hours, want in ((404, 0, ("", "")), (0, 240, (B, "")), (0, 360, (B, B)), (500, 0, (None, None))):
            with contextlib.redirect_stdout(io.StringIO()):
                got = nr.holds()
            assert (got.get("early"), got.get("early whole"), got["flow early"]) == (*want, B)
    finally:
        nr.stored = was


def test_utah_pictures_go_through_three_jobs():
    old = {"utah": A, "read": A, "page utah": A}
    assert nr.due(page(**old), NEW) == [("plumes", "utah", B)]
    assert nr.due(page(**old | {"utah": B}), NEW) == [("keep_runs", "utah", B)]
    held = old | {"utah": B, "read": B}
    assert nr.due(page(**held), NEW) == []                              # the page had that save, and couldn't use it
    assert nr.due(page(**held | {"utah saved": "2026-12-24T18:25Z"}), NEW) == [("app", "utah", B)]
    old = {"rrfs": A, "page rrfs": A}
    assert nr.due(page(**old), NEW) == [("plumes", "rrfs", B)]
    held = {"page rrfs": A, "rrfs fetched": "2026-12-24T18:22Z"}
    assert nr.due(page(**held), NEW) == [("rrfs_save", "rrfs", B)]
    assert nr.due(page(**held | {"rrfs saved": "2026-12-24T18:25Z"}), NEW) == [("app", "rrfs", B)]
    assert nr.due(page(**held | {"rrfs saved": "2026-12-24T18:25Z", "kept": "2026-12-24T18:25Z"}), NEW) == []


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
    real = nr.am.newest_single, nr.am.newest_flow, nr.am.newest_snow, nr.al.newest, nr.utah_newest, nr.ff.model_run, nr.ee.newest
    boom = lambda *a, **k: 1 / 0
    try:
        nr.am.newest_single = nr.am.newest_flow = nr.am.newest_snow = nr.al.newest = nr.utah_newest = nr.ee.newest = boom
        nr.ff.model_run = lambda k: NOW if k == "ncep_gefs05" else None
        with contextlib.redirect_stdout(io.StringIO()) as said:
            assert nr.posted(NOW, page()) == {"American": "2026-12-24T18:30Z"}
        assert "track: ZeroDivisionError" in said.getvalue() and "European: OSError" in said.getvalue()
    finally:
        nr.am.newest_single, nr.am.newest_flow, nr.am.newest_snow, nr.al.newest, nr.utah_newest, nr.ff.model_run, nr.ee.newest = real


def test_a_job_already_going_is_not_started_again():
    real, state, asked = (nr.api, nr.holds, nr.posted), {}, []

    def api(path, data=None, raw=False):
        asked.append(path)
        return {"workflow_runs": [{"status": "completed", "event": "push"}, {"status": "in_progress", "event": "pull_request"}, *state.get(path.split("/")[2], [])]}
    nr.api, nr.holds, nr.posted = api, lambda: page(track=A, light=A), lambda now, have: NEW
    try:
        def look():
            with contextlib.redirect_stdout(io.StringIO()) as said:
                nr.main(["--once"])
            return said.getvalue()
        assert "would start app: track" in look() and "would start flow: light" in look()
        state["app.yml"] = [{"status": "queued", "event": "workflow_run"}]
        assert "start app" not in look() and "would start flow: light" in look()
        assert not any("dispatches" in x for x in asked)
    finally:
        nr.api, nr.holds, nr.posted = real


def test_a_job_that_can_t_be_started_leaves_the_others_their_start():
    """A disabled workflow answers a dispatch with 422."""
    real, sent = (nr.api, nr.holds, nr.posted, nr.due, nr.time.sleep), []

    def api(path, data=None, raw=False):
        if data is None:
            return {"workflow_runs": []}
        sent.append(path.split("/")[2])
        if "early_ens" in path:
            raise nr.urllib.error.HTTPError(path, 422, "Unprocessable Entity", None, None)

    class Stop(Exception):
        pass

    def sleep(s):
        raise Stop
    nr.api, nr.holds, nr.posted, nr.time.sleep = api, dict, lambda now, have: {}, sleep
    nr.due = lambda have, new: [("early_ens", "early European", B), ("plumes", "utah", B), ("app", "track", B)]
    try:
        with contextlib.redirect_stdout(io.StringIO()) as said:
            try:
                nr.main([])                                             # one look; it ends there when the hour's watch is nearly over
            except Stop:
                pass
        assert sent == ["early_ens.yml", "plumes.yml", "app.yml"], sent
        assert "::warning::early_ens couldn't be started: HTTPError: HTTP Error 422" in said.getvalue()
    finally:
        nr.api, nr.holds, nr.posted, nr.due, nr.time.sleep = real


def test_the_early_read_is_started_twice_a_run_at_most_whatever_the_watch():
    real, now, runs = nr.api, dt.datetime(2026, 12, 24, 21, 20, tzinfo=dt.timezone.utc), []      # 2:20 pm MT, the third watch of the 12z's window
    nr.api = lambda path, data=None, raw=False: {"workflow_runs": [{"status": "completed", "event": "workflow_dispatch", "created_at": t} for t in runs]}
    try:
        for runs, held in ((["2026-12-24T09:20:00Z", "2026-12-24T08:06:00Z"], False), (["2026-12-24T20:06:00Z", "2026-12-24T09:20:00Z", "2026-12-24T08:06:00Z"], False),        # the 00z's don't count
                           (["2026-12-24T20:40:00Z", "2026-12-24T20:06:00Z"], True)):
            assert nr.under_way("early_ens", now) == held and not nr.under_way("flow", now)
    finally:
        nr.api = real


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
