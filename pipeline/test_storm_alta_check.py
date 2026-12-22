#!/usr/bin/env python3
"""storm_alta_check.py on fixtures: the night is the 16 row of the same day (rows are labelled by their start), the 23Z hour goes to
every member, both ways hold the same nights, small groups print no means. Then every measured night (PLAN section 10, "Measured
nights at Alta"; `--all-nights`), on made-up boards and forecasts."""
import datetime as dt
import itertools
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

# ---------------------------------------------------------------- every measured night (--all-nights)
P, CELLS = hs.STAKE[0], {"scored": (1, 0), "nearest": (0, 0)}


def fake(oh, on, hour=0.0, step=dt.timedelta(1)):
    """(T, store) as hrrr_score loads them. oh, on: {night S: inches}: HRRR's 00z total to f11 and NBM's eleven 1 h periods of S+1;
    f12 holds 9" more in both, so a night that reads past 11Z shows. hour: NBM's 18z f06 of S."""
    T, vals = {}, {}
    for s, v in oh.items():
        run = dt.datetime.combine(s + step, dt.time(0))
        for c in CELLS.values():
            T[hs.run_key(run), hs.pkey(P, c), 11] = {"asnow": str(v * hs.MM)}
            T[hs.run_key(run), hs.pkey(P, c), 12] = {"asnow": str((v + 9) * hs.MM)}
        vals["18", s] = {(P, h): (hour if h == 6 else 7.0) / 39.3701 for h in range(1, 7)}
    for s, v in on.items():
        vals["00", s + step] = {(P, h): (v / 11 if h < 12 else 9.0) / 39.3701 for h in range(1, 25)}
    return T, {"vals": vals, "named": {}}


def near(a, b):
    return abs(a - b) < 1e-9


days = [D(2022, 11, 1), D(2023, 1, 5), D(2023, 1, 6), D(2023, 1, 7), D(2023, 1, 8), D(2023, 1, 9), D(2024, 4, 29), D(2021, 1, 5), D(2024, 11, 5)]
T, store = fake(dict.fromkeys(days, 4.0), dict.fromkeys(days, 8.0), 0.5)
brd = {(d.isoformat(), h): v for d in days for h, v in (("04", 1.0), ("16", 5.0))}
del brd["2023-01-06", "16"]                                        # no 16 row (its 04 row is there)
del T["2023010800", hs.pkey(P, (1, 0)), 11]                        # no O_H for the night of Jan 7, at the rule's cell only
del store["vals"]["00", D(2023, 1, 9)][P, 5]                       # no O_N for the night of Jan 8
del store["vals"]["18", D(2023, 1, 9)][P, 6]                       # no 23Z hour for the night of Jan 9
every, gone = ac.all_nights(T, store, CELLS, brd)
r = every["scored"][0]
check([x["day"] for x in every["scored"]] == [D(2022, 11, 1), D(2023, 1, 5), D(2024, 4, 29)],
      "Nov 1 to Apr 30 of the two winters only; a night missing any one piece is no row, so it drops from every member")
check([x["day"] for x in every["nearest"]] == [D(2022, 11, 1), D(2023, 1, 5), D(2023, 1, 7), D(2024, 4, 29)], "each cell keeps its own nights")
check(r["obs"] == 5.0, "the 16 row of the night is read, not the 04 row")
check(all(near(r[k], v) for k, v in dict(OH=4, ON=8, OX=6, H=4.5, N=8.5, X=6.5).items()), "00Z to 11Z of the next day's 00z runs; the 23Z hour goes to all three")
check(sum(gone["scored"].values()) == 181 + 182 - 3 and gone["scored"]["no HRRR overnight number"] == 1 == gone["scored"]["no NBM 23Z hour"]
      and gone["scored"]["no NBM overnight number"] == 1, "every other night is counted by its first missing piece")

# the storm nights are the existing page's, and must be among all nights with the same values
storm, _ = recs(20, 4.0)
sd = [D(2022, 12, 1) + dt.timedelta(2 * i) for i in range(20)]
qd = [d + dt.timedelta(1) for d in sd]
T, store = fake(dict.fromkeys(sd + qd, 4.0), dict.fromkeys(sd + qd, 8.0), 0.5)
brd = {(d.isoformat(), "16"): 4.0 for d in sd + qd}
every, gone = ac.all_nights(T, store, CELLS, brd)
kinds = ac.night_kinds(storm, every, brd, lambda d: 0.5)
old, _ = ac.night_rows(hs.storm_rows(storm["recs"], "storm", {ac.STAKE}, "scored"), brd, lambda d: 0.5)
check(kinds["scored"]["storm"][0] == old and len(old) == 20, "storm-night rows equal the existing page's")
check([r["day"] for r in kinds["scored"]["other"][0]] == qd, "the other nights are all the rest")
bad = {c: [dict(r, N=r["N"] + 1) for r in rows] for c, rows in every.items()}
for x, what in ((bad, "with other values"), ({c: rows[1:] for c, rows in every.items()}, "not among all nights")):
    try:
        ac.night_kinds(storm, x, brd, lambda d: 0.5)
        check(False, f"a storm night {what} stops the run")
    except SystemExit:
        check(True, f"a storm night {what} stops the run")


# the two-winter rule
def nights(n, obs, h, n_, y=2022, gap=2):
    """n rows, one block each at gap 2; obs, h, n_: numbers or functions of the row's index."""
    g = lambda v, i: float(v(i) if callable(v) else v)  # noqa: E731
    out = []
    for i in range(n):
        a, b = g(h, i), g(n_, i)
        out.append({"site": ac.STAKE, "day": D(y, 11, 1) + dt.timedelta(gap * i), "season": y, "step": None, "obs": g(obs, i),
                    "OH": a, "ON": b, "OX": (a + b) / 2, "H": a, "N": b, "X": (a + b) / 2})
    return out


def test(rows, pair=("H", "N")):
    return ac.two_winters(rows, pair, hs.nbm_blocks(rows))


both = nights(15, 4, 4, 8) + nights(15, 4, 4, 8, 2023)
check(test(both)["win"] == "H" and test(both, ("X", "N"))["win"] == "X", "both winters on one side: a pass")
t = hs.nbm_test(both, ("H", "N"), hs.nbm_blocks(both), False)
check(hs.SEASONS_COUNT == 3 and (t["win"], t["why"]) == (None, "under three seasons count"), "the same rows pass nowhere else: three seasons still")
x = nights(30, 4, 4, 8) + nights(9, 4, 4, 8, 2023)
check(test(x)["why"] == "a winter does not count", "9 nights in a winter: it does not count, no pass")
x = nights(40, 4, 4, 8) + nights(15, lambda i: 4 if i < 7 else 8, 4, 8, 2023)
check(test(x)["all4"]["p"] < 0.05 and test(x)["why"] == "a winter votes the other way", "a winter the other way blocks a pass")
check(test(nights(9, 4, 4, 8) + nights(10, 4, 4, 8, 2023))["why"] == "under 20 nights", "19 nights: no pass")
check(test(nights(15, 4, 4, 8, gap=1) + nights(15, 4, 4, 8, 2023))["why"] == "under 20 non-tied blocks", "nights in a row are one storm")
check(test(nights(15, lambda i: 4 + 4 * (i % 2), 4, 8) + nights(15, lambda i: 4 + 4 * (i % 2), 4, 8, 2023))["why"] == "P not under 0.05", "an even split is no pass")

# the interval resamples blocks, not nights
x = [r for k in range(4) for r in [dict(r, day=r["day"] + dt.timedelta(20 * k), obs=4.0, H=4.0 + (1 if k % 2 else -1)) for r in nights(10, 4, 4, 4, gap=1)]]
check(ac.interval(x, "H", hs.nbm_blocks(x)) == (-1.0, 1.0), "four storms of ten nights: the interval is as wide as four storms, not forty nights")
check(ac.interval(x, "H", hs.nbm_blocks(x)) == ac.interval(x, "H", hs.nbm_blocks(x)), "fixed seed: the same interval twice")
x = nights(1, 0, 9, 9) + [dict(r, day=r["day"] + dt.timedelta(20)) for r in nights(9, 4, 4, 4, gap=1)]
check(ac.interval(x, "H", hs.nbm_blocks(x)) == (0.0, 9.0), "a draw is the pooled mean over its nights, so a long storm weighs more")


# low or high
def leans(rows, near_=None):
    return {m: v[0] for m, v in ac.leans([ac.lean_cell(q, hs.nbm_blocks(q)) for q in (rows, rows if near_ is None else near_)]).items()}


wob = lambda i: (-1.5, 0.0, 1.5)[i % 3]  # noqa: E731
low = nights(18, lambda i: 6 + wob(i), 4, 6) + nights(18, lambda i: 6 + wob(i), 4, 6, 2023)
zero = nights(18, lambda i: 6 + wob(i), 6, 6) + nights(18, lambda i: 6 + wob(i), 6, 6, 2023)
high = nights(18, lambda i: 4 + wob(i), 6, 7) + nights(18, lambda i: 4 + wob(i), 6, 7, 2023)
check(leans(low) == {"H": "low", "N": None, "X": "low"}, "a planted low lean is found, and NBM's planted zero is not called")
check(leans(zero) == {"H": None, "N": None, "X": None}, "a planted zero is not called")
check(leans(high) == {"H": "high", "N": "high", "X": "high"}, "a planted high lean is found")
check(leans(low, zero) == {"H": None, "N": None, "X": None}, "one cell alone is no lean")
check(leans(low[:18] + zero[18:])["H"] is None, "both winters must have the sign")
x = [dict(r, OH=r["OH"] if i % 6 else 3.0, H=9.0 if i % 6 == 0 else 2.0, ON=6.0) for i, r in enumerate(low)]
x = [dict(r, OH=3.0 if r["H"] == 9.0 else 2.0) for r in x]
c = ac.lean_cell(x, hs.nbm_blocks(x))["H"]
check(c["hi"] < 0 < c["own"][1] and leans(x)["H"] is None, "low overall but not on the nights it says 3\"+ itself: not called")
x = [dict(r, OH=6.0, ON=1.0, N=1.0, X=3.5, obs=4.0) for r in high]
c = ac.lean_cell(x, hs.nbm_blocks(x))
check(c["H"]["lo"] > 0 and c["H"]["other"] == (0, None) and leans(x)["H"] is None, "high only on nights it picked itself: not called")
x = [dict(r, H=6.0, N=4.0, X=5.0, obs=4.0 + 0.1 * wob(i)) for i, r in enumerate(high)]
check(leans(x) == {"H": "high", "N": None, "X": None}, "the average is high only if both are")
check(leans(nights(20, 6, 4, 6))["H"] is None and leans(nights(20, 6, 1, 1))["H"] is None, "a winter with no cut night, or no cut night at all: no lean")

# one outcome for every combination
seen = {}
for h, xn, xh, lean in itertools.product(("H", "N", None), ("X", "N", None), ("X", "H", None), itertools.product(("low", "high", None), repeat=3)):
    k, m = ac.outcome(h, xn, xh, dict(zip("HNX", lean)))
    want = 1 if h == "H" or xn == "X" else 2 if "N" in (h, xn) else 3 if any(lean) else 4
    who = None if want != 1 else "X" if xn == "X" and not (h == "H" and xh == "H") else "H"
    check_one = (k, m) == (want, who) and k in ac.OUTCOMES
    seen[k] = seen.get(k, 0) + 1
    if not check_one:
        check(False, f"outcome of {h, xn, xh, lean}: {k, m}")
check(set(seen) == {1, 2, 3, 4} and sum(seen.values()) == 3 ** 6, "one outcome for every combination; if both pass the average joins, unless HRRR leads it at both cells")
check([round(ac.chance(36, p), 2) for p in (0.6, 0.65, 0.7)] == [0.16, 0.36, 0.61] and ac.chance(19, 0.99) == 0.0,
      "the chance of a pass at 36 storms is the plan's 1 in 6, 1 in 3, 3 in 5; none under 20")


# the whole page, on made-up snow
def page(obs, oh, on, n=30):
    ds = [D(y, 11, 20) + dt.timedelta(2 * i) for y in (2022, 2023) for i in range(n)]
    g = lambda v: {d: float(v(i % n) if callable(v) else v) for i, d in enumerate(ds)}  # noqa: E731
    T, store = fake(g(oh), g(on))
    brd = {(d.isoformat(), "16"): v for d, v in g(obs).items()}
    brd.update({(d.isoformat(), "04"): 30.0 for d in ds})
    every, gone = ac.all_nights(T, store, CELLS, brd)
    return ac.night_lines(every, gone, ac.night_kinds({"recs": []}, every, brd, lambda d: 0.0))


coin = lambda i: (4.0, 8.0)[i % 2]  # noqa: E731
for what, args, want in (
        ("a planted winner", (6, 4, 8), "**1. Nearer than NBM: the average.**"),
        ("a planted HRRR, which the average follows past NBM", (4, 4, 8), "**1. Nearer than NBM: HRRR.**"),
        ("a planted \"NBM nearer\"", (8, 4, 8), "**2. NBM nearer.**"),
        ("a planted low lean", (lambda i: (9.0, 7.0)[i % 2], coin, lambda i: 12.0 - coin(i)), "**3. No winner, but a lean.**"),
        ("a planted zero", (lambda i: (4.0, 8.0, 8.0, 4.0)[i % 4], coin, lambda i: 12.0 - coin(i)), "**4. Neither.**")):
    t = page(*args)
    check(want in t and sum(t.count(f"**{k}. ") for k in ac.OUTCOMES) == 1, f"the page on {what}: {want}")
    if "HRRR.**" in want:
        check("Hidden by the first match: average nearer than NBM; " in t, "and the other pass is named as hidden")
    check(all(x in t for x in ("What more winters would add", "Hidden by the first match", "seen in two winters at Alta", "second look", "CC BY-NC")),
          "and it prints the leans, what the first match hides, more winters and the limits")
print("all passed")
