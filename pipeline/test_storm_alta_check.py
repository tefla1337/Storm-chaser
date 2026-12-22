#!/usr/bin/env python3
"""storm_alta_check.py on fixtures: the night is the 16 row of the same day (rows are labelled by their start), the 23Z hour goes to
every member, both ways hold the same nights, small groups print no means."""
import datetime as dt
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hrrr_score as hs  # noqa: E402
import storm_alta_check as ac  # noqa: E402


def check(cond, what):
    print(f"{'ok   ' if cond else 'FAIL:'} {what}")
    if not cond:
        sys.exit(1)


D = dt.date
tmp = pathlib.Path(tempfile.mkdtemp())
f = tmp / "b.csv"
f.write_text("Time (LST),12 hr Snow (in.),12 hr LPE (in.)\n2023-01-05 04,2.0,0.1\n2023-01-05 16,5.0,0.4\n2023-01-06 04,9.0,0.4\n2023-01-06 16,,\n", encoding="utf-8")
b = ac.load_board([f, f])
check(b == {("2023-01-05", "04"): 2.0, ("2023-01-05", "16"): 5.0, ("2023-01-06", "04"): 9.0}, "rows by their start; a blank is missing, not 0")


def row(day, oh, on, d=3.0, obs=7.0):
    return {"site": ac.STAKE, "day": day, "season": hs.bs.season_of(day), "end_h": 11, "step": None, "obs": obs, "OH": oh, "ON": on, "OX": (oh + on) / 2,
            "DH": d, "DN": d, "D": d, "H": d + oh, "N": d + on, "X": d + (oh + on) / 2}


one, two = ac.night_rows([row(D(2023, 1, 5), 4.0, 8.0), row(D(2023, 1, 6), 4.0, 8.0), row(D(2025, 1, 5), 4.0, 8.0)], b, lambda d: 0.5)
check(len(one) == len(two) == 1 and one[0]["obs"] == 5.0, "the night of S is the 16 row of S, not the 04 row of the next morning; no row, no night; two seasons only")
check((one[0]["H"], one[0]["N"], one[0]["X"]) == (4.5, 8.5, 6.5), "the 23Z hour is added to all three members alike")
check((two[0]["H"], two[0]["obs"]) == (7.0, 7.0), "way 2 keeps D and the 24 h row")
check(ac.night_rows([row(D(2023, 1, 5), 4.0, 8.0)], b, lambda d: None) == ([], []), "no 23Z hour, no night in either way")


def recs(n, night_snow):
    out, brd = [], {}
    for i in range(n):
        day = D(2022, 12, 1) + dt.timedelta(2 * i)
        brd[day.isoformat(), "16"] = night_snow
        for cell in ("scored", "nearest"):
            no = dict.fromkeys(hs.NBM_H)
            out.append({"series": ac.STAKE, "kind": "collins", "cell": cell, "day": day, "season": 2022, "end_h": 11, "obs": 7.0, "why_obs": None,
                        "H": dict(no, W3=4.0), "N": dict(no, W3=8.0), "why_H": dict(no), "why_N": dict(no), "D": {"DH": 3.0, "DN": 3.0}, "why_D": None,
                        "night": "storm", "aft": True, "quiet": {"quiet day": False}, "step": None})
    return {"recs": out}, brd


t = ac.lines(*recs(20, 4.0), lambda d: 0.0)
ln = [x for x in t.split("\n") if x.startswith("| either says 3\"+ overnight | H / N | rule's")]
check(ln == ["| either says 3\"+ overnight | H / N | rule's cell | 20 | 20/0, 20/0 | 20/0, 20/0 | yes |"], "both ways agree when the board and D agree")
t = ac.lines(*recs(20, 9.0), lambda d: 0.0)
ln = [x for x in t.split("\n") if x.startswith("| either says 3\"+ overnight | H / N | rule's")]
check(ln[0].endswith("| 0/20, 0/20 | 20/0, 20/0 | no |"), "and the line says no when D flips the winner")
check("| 20 | 9.0 | HRRR 4.0, -5.0, 5.0; NBM 8.0, -1.0, 1.0; average 6.0, -3.0, 3.0 | +5.0 |" in t, "means and D's error against the board's own day (7 - 9 = -2; D 3)")
t = ac.lines(*recs(19, 4.0), lambda d: 0.0)
check("| 19 | – | – | – |" in t and "HRRR 4" not in t, "19 nights: no means")
print("all passed")
