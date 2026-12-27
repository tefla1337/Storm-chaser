#!/usr/bin/env python3
"""Tests for early_ens.py and what reads its files: following a run as it is posted, saving it in two parts, the job's own steps, trend.md and Alta's and Jackson's line. Invented data, no network."""
import contextlib
import datetime as dt
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import early_ens as ee  # noqa: E402
import fam_total as ft  # noqa: E402
import fetch_flow as ff  # noqa: E402
from test_direct_ens import fields  # noqa: E402

RUN = dt.datetime(2026, 12, 27, 12, tzinfo=ee.UTC)
CFG = json.loads((HERE / "flow.json").read_text())
FLOW = next(iter(ee.de.FLOW))


class Clock:
    """A made-up clock and source: hour h is up `first` + h / 6 minutes after the run's 7th hour."""
    def __init__(self, at=8.1, last=360, broken=()):
        self.t, self.last, self.broken, self.asked, self.read = RUN + dt.timedelta(hours=at), last, dict(broken), [], []

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += dt.timedelta(seconds=s)

    def posted(self, run, h):
        self.asked.append((run, h))
        return run == RUN and h <= self.last and self.t >= RUN + dt.timedelta(hours=7, minutes=h / 4)       # hour 360: 8.5 h

    def ecmwf(self, run, hours):
        h, = hours
        self.read.append(h)
        if self.broken.get(h, 0):
            self.broken[h] -= 1
            raise ValueError("fields missing")
        return fields(51, (h,))

    def main(self, *args):
        with mock.patch.object(ee, "posted", self.posted), mock.patch.object(ee.de, "ecmwf", self.ecmwf), contextlib.redirect_stdout(io.StringIO()):
            return ee.main([str(a) for a in args], self.now, self.sleep)


class Reading(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.d, self.state = pathlib.Path(d.name, "early"), pathlib.Path(d.name, "state")
        self.d.mkdir()
        self.file = self.d / "european/2026122712.json"

    def test_day_10_first_then_day_15_without_reading_anything_twice(self):
        c = Clock()
        self.assertEqual(c.main(self.d, "--to", 240, "--state", self.state), 0)
        a = json.loads(self.file.read_text())
        self.assertEqual((a["hours"], len(a["cells"]["STORM"]), len(a["cells"]["STORM"][0]), a["saved"]), (240, 51, 41, "2026-12-27T20:06Z"))
        self.assertEqual(json.loads((self.d / "manifest.json").read_text()), {"run": "2026122712", "hours": 240, "saved": a["saved"]})
        self.assertIsNone(ee.ar.at_hand(a))                              # not for the 15-day chart
        self.assertEqual(c.main(self.d, "--to", 360, "--state", self.state), 0)
        b = json.loads(self.file.read_text())
        self.assertEqual((b["hours"], c.read), (360, list(range(0, 361, 6))))
        self.assertGreaterEqual(c.t, RUN + dt.timedelta(hours=8.5))      # it waited for the last ones
        self.assertEqual([m[:41] for m in b["sum"]["CLN"]], a["sum"]["CLN"])
        run, total, water = ee.ar.at_hand(b)
        self.assertEqual((run, len(total["CLN"]), len(water["JHRV"])), ("2026-12-27T12:00Z", 51, 61))
        self.assertEqual((ee.ar.WATER["CLN"]["European"], b["cells"]["CLN"][1][1]), (b["raised"]["CLN"], 508))      # member 2: 5.08 mm each 6 h
        self.assertEqual(b["water"]["CLN"][1], round(26 * 10 * ee.ar.WATER["CLN"]["European"]))                       # the average member's .1" times 26, raised, in hundredths
        self.state.unlink()
        self.assertEqual(Clock(8.4).main(self.d, "--to", 240, "--state", self.state), 3)      # all in: a second start reads nothing

    def test_nothing_is_read_before_a_run_is_there_or_once_it_is_old(self):
        for at in (.1, 7.4, 9.6, 11.9):
            c = Clock(at)
            self.assertEqual((c.main(self.d, "--to", 240, "--state", self.state), c.asked, list(self.d.iterdir())), (3, [], []), at)
        self.assertEqual(Clock(8, last=114).main(self.d, "--to", 240, "--state", self.state), 3)

    def test_a_step_that_fails_is_tried_again_and_then_the_run_is_left(self):
        c = Clock(broken={12: 2})
        self.assertEqual(c.main(self.d, "--to", 240, "--state", self.state), 0)
        self.assertEqual(c.read[:6], [0, 6, 12, 12, 12, 18])
        with self.assertRaises(ValueError):
            Clock(broken={246: 3}).main(self.d, "--to", 360, "--state", self.state)
        self.assertEqual(json.loads(self.file.read_text())["hours"], 240)                     # what was published before stands
        self.state.unlink()
        with self.assertRaises(TimeoutError):
            Clock(last=300).main(self.d, "--to", 360, "--state", self.state)
        self.assertEqual(json.loads((self.d / "manifest.json").read_text())["hours"], 240)

    def test_a_hole_in_the_run_is_never_saved(self):
        c = Clock()
        whole = c.ecmwf
        for lost in (("tp", None, 7, 30), ("t", "700", 50, 30), ("gh", "600", 0, 30)):
            c.ecmwf = lambda run, hours: {k: v for k, v in whole(run, hours).items() if k != lost}  # noqa: B023
            with self.assertRaises(KeyError):
                c.main(self.d, "--to", 240, "--state", self.state)
        c.ecmwf = lambda run, hours: {k: v | ({FLOW: 0.} if k == ("tp", None, 7, 36) else {}) for k, v in whole(run, hours).items()}
        with self.assertRaises(ValueError):                              # a flow cell's water going back to nothing
            c.main(self.d, "--to", 240, "--state", self.state)
        self.assertEqual(list(self.d.iterdir()), [])

    def test_five_runs_are_kept(self):
        (self.d / "european").mkdir()
        for r in ("2026122500", "2026122512", "2026122600", "2026122612", "2026122700"):
            (self.d / f"european/{r}.json").write_text("{}")
        Clock().main(self.d, "--to", 240, "--state", self.state)
        self.assertEqual([p.stem for p in sorted((self.d / "european").iterdir())], ["2026122512", "2026122600", "2026122612", "2026122700", "2026122712"])

    def test_the_job_s_own_steps(self):
        """The workflow's shell against a scratch remote: two commits' worth published, a broken second part leaves the first, nothing to read ends green."""
        text = (HERE.parent / ".github/workflows/early_ens.yml").read_text()
        shell = re.sub(r"^          ", "", text.split("        shell: bash {0}\n        run: |\n")[1], flags=re.M)
        self.assertIn("cancel-in-progress: false", text)
        t = self.d.parent
        subprocess.run(["git", "init", "-q", "--bare", str(t / "remote")], check=True)
        stub = t / "main/pipeline"
        stub.mkdir(parents=True)
        for codes, want, hours in (([0, 1], 1, 240), ([0, 0], 0, 360), ([3], 0, None), ([1], 1, None)):
            (stub / "early_ens.py").write_text(f"import json, sys, pathlib\nto = int(sys.argv[3])\ncode = {codes}[to // 120 - 2]\n"
                                               "if not code: pathlib.Path('early/manifest.json').write_text(json.dumps({'run': '2026122712', 'hours': to}))\nsys.exit(code)\n")
            subprocess.run(["git", "-C", str(t / "remote"), "update-ref", "-d", "refs/heads/early"], check=False)
            (self.d / "manifest.json").unlink(missing_ok=True)
            r = subprocess.run(["bash", "-c", shell], cwd=t, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(t), "RUNNER_TEMP": str(t), "REPO": str(t / "remote")})
            self.assertEqual(r.returncode, want, r.stderr)
            shown = subprocess.run(["git", "-C", str(t / "remote"), "show", "early:manifest.json"], capture_output=True, text=True)
            self.assertEqual(json.loads(shown.stdout)["hours"] if hours else shown.returncode != 0, hours or True)
        self.assertEqual((self.d / ".git").exists(), True)


class Readers(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.d = pathlib.Path(d.name)
        (self.d / "european").mkdir()

    def save(self, run, hours=240, **change):
        got = fields(51, range(0, hours + 1, 6), rain=.254)
        j = ee.content(run, list(range(0, hours + 1, 6)), got, run + dt.timedelta(hours=8.25)) | change
        (self.d / f"european/{run:%Y%m%d%H}.json").write_text(json.dumps(j))
        (self.d / "manifest.json").write_text(json.dumps({k: j[k] for k in ("run", "hours", "saved")}))
        return j

    def test_the_trend_s_days_are_worked_out_as_every_run_s(self):
        self.save(RUN)
        r = ff.early_run(self.d, CFG)
        day = r["sites"]["CO070"]["days"]["2026-12-28"]
        self.assertEqual((day["hours"], day["n_valid"], day["n_members"]), (24, 51, 51))
        self.assertAlmostEqual(day["water_in"][1], 26 * .04, 2)          # member 26: .254 mm x 26 each 6 h
        self.assertEqual(r["sites"]["CO070"]["days"]["2027-01-06"]["hours"], 5)                # day 10 ends at 5 am: not a day the trend counts
        self.assertIn("our own early read from ECMWF's files, saved 1:15 pm MT", ff.run_desc(r))
        j = json.loads((self.d / "european/2026122712.json").read_text())
        j["cells"]["CO070"][4].pop()
        (self.d / "european/2026122712.json").write_text(json.dumps(j))
        with self.assertRaises(ValueError):                              # a member that stops short is not a dry one
            ff.early_run(self.d, CFG)

    def test_the_flow_pages_take_it_only_for_the_trend_and_only_while_it_is_the_newest(self):
        self.save(RUN)
        root, mine = self.d / "flow", CFG["models"][0]["id"]
        old = ff.early_run(self.d, CFG)["sites"]
        for s in old.values():
            s["steps"] = [{"valid": "2026-12-27T18:00Z", "dir": 270, "agree": .9, "wind": [10, 20, 30], "temp": [-9, -8, -7], "wet": .5, "wet_n": 51, "n": 51, "z700": 3000}]
        (root / "runs" / mine).mkdir(parents=True)
        page = lambda name: (root / "latest" / name).read_text()  # noqa: E731

        def flow(stored, *early):
            for f in (root / "runs" / mine).iterdir():
                f.unlink()
            (root / f"runs/{mine}/{stored}.json").write_text(json.dumps({"model": mine, "run": stored, "sites": old}))
            real = dt.datetime
            with mock.patch.object(ff, "model_meta", lambda k: (None, None)), mock.patch.object(sys, "argv", ["x", str(HERE / "flow.json"), str(root), *early]), \
                    mock.patch.object(ff.dt, "datetime", type("At", (real,), {"now": classmethod(lambda cls, tz=None: RUN + dt.timedelta(hours=9))})), contextlib.redirect_stdout(io.StringIO()) as said:
                ff.main()
            m = json.loads((root / "manifest.json").read_text())
            return m["early"], m["latest_runs"][mine], "own early read" in page("trend.md"), "early" in page("summary.md") + page("CLN.md"), "::warning::" in said.getvalue()
        self.assertEqual(flow("2026122706"), (None, "2026122706", False, False, False))
        self.assertEqual(flow("2026122706", str(self.d)), ("2026122712", "2026122706", True, False, False))
        self.assertEqual(sorted(p.stem for p in (root / "runs" / mine).iterdir()), ["2026122706"])               # never in runs/, so never in the archive
        self.assertEqual(flow("2026122712", str(self.d)), (None, "2026122712", False, False, False))             # Open-Meteo's copy is in
        (self.d / "manifest.json").write_text("{")
        self.assertEqual(flow("2026122706", str(self.d)), (None, "2026122706", False, False, True))              # broken: the page as it was, and said

    def test_one_line_of_information_and_no_start(self):
        ends = [RUN + dt.timedelta(days=d) for d in (5, 6, 7)]
        utah = RUN - dt.timedelta(hours=12)
        self.assertIsNone(ft.own_read(self.d, "CLN", ends, utah))        # no branch
        now = self.save(RUN)
        self.assertIsNone(ft.own_read(self.d, "CLN", ends, utah))        # nothing to set it beside
        was = self.save(utah)
        self.save(RUN)
        said = ft.own_read(self.d, "CLN", ends, utah)
        self.assertTrue(said.startswith("INFORMATION, NOT A START: our own early read of the 12z Sun 12/27 European ensemble averages ") and "no change." in said and "correction" not in said, said)
        for a, b, hit in ((3, 4, True), (3.5, 4.5, False), (2, 3, False)):                  # hour 84, where Alta's correction ends, is day 3.5 of the new run and day 3 of the old
            for site in ("CLN", "JHRV"):
                said = ft.own_read(self.d, site, [RUN + dt.timedelta(days=x) for x in (a, b)], utah)
                self.assertEqual("correction by temperature" in said, hit and site == "CLN", (a, b, site))
        more = {c: [[2 * x for x in m] for m in now["sum"][c]] for c in now["sum"]}
        self.save(RUN, sum=more)
        said = ft.own_read(self.d, "JHRV", ends, utah)
        a, b, by = map(float, re.search(r'averages ([\d.]+)" for these mornings, against ([\d.]+)" in the run 12 hours before: up ([\d.]+)", 100%', said).groups())
        self.assertTrue(abs(a - 2 * b) <= .1 and abs(by - (a - b)) < .01)
        i = lambda t, r: int((t - r).total_seconds() // 21600)  # noqa: E731
        self.assertAlmostEqual(b, sum(m[i(ends[-1], utah)] - m[i(ends[0], utah)] for m in was["sum"]["JHRV"]) / 510, 1)
        self.assertIsNone(ft.own_read(self.d, "JHRV", ends, RUN))        # Utah has that run too
        self.assertIsNone(ft.own_read(self.d, "STORM", ends, utah))
        self.assertIsNone(ft.own_read(self.d, "JHRV", [ends[0], RUN + dt.timedelta(hours=246)], utah))                        # past its end: no line, not a small number
        self.assertIsNone(ft.own_read(self.d, "JHRV", [RUN - dt.timedelta(hours=6), ends[-1]], utah))
        self.save(RUN, raised={"CLN": 1, "JHRV": 1})
        self.assertIsNone(ft.own_read(self.d, "JHRV", ends, utah))       # a changed factor is no change of the model

    def test_fam_total_prints_the_line_and_goes_on_without_it(self):
        import test_fam_total as tf
        utah = "2026122200"
        with tempfile.TemporaryDirectory() as t:
            f = pathlib.Path(t, "utah/jhrv-fam", f"{utah}.json")
            f.parent.mkdir(parents=True)
            f.write_text(json.dumps(tf.saved(utah)))
            args = pathlib.Path(t), "JHRV", dt.date(2026, 12, 24), dt.date(2026, 12, 25), tf.NOW + dt.timedelta(hours=4)
            before = ft.report(*args)
            self.assertEqual(ft.report(*args, self.d), before)
            for r in (dt.datetime(2026, 12, 22, 0, tzinfo=ee.UTC), dt.datetime(2026, 12, 22, 12, tzinfo=ee.UTC)):
                self.save(r)
            after = ft.report(*args, self.d)
            new = [x for x in after if x not in before]
            self.assertTrue(len(new) == 1 and "INFORMATION, NOT A START" in new[0] and [x for x in after if x != new[0]] == before, new)


if __name__ == "__main__":
    unittest.main()
