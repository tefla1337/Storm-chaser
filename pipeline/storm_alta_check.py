#!/usr/bin/env python3
"""Does the estimated daytime snow change the winner? Storm nights at the Alta-Collins stake, scored twice (research/PLAN.md
section 10, "Storm nights", "A check on D at Alta"; a description, never a reading).

  python3 pipeline/storm_alta_check.py DATA OUT --board CLN_1999_2023_complete_v2.csv 20250409_CLN_2023_2024_complete_Wasserstein.csv

DATA is a research-data checkout. The two board files are public (not committed; CC BY-NC): M. L. Wasserstein and W. J.
Steenburgh, Alta-Collins Snow and Liquid Precipitation Equivalent Observations 2000-2023 (doi 10.7278/S50d-nsy5-8bje,
hive.utah.edu/records/280qy-4ee96) and 2023-2024 (hive.utah.edu/records/6hdjr-stw17).

A board row's time is the START of its 12 h, local standard time. The Collins daily row S (11Z S to 11Z S+1) is therefore the 04
row of S plus the 16 row of S, and the 16 row of S (23Z S to 11Z S+1) is the night the 00z runs of S+1 forecast from 00Z on.
Way 1: O_H, O_N and their average, each plus NBM's 18z f06 hour (23Z to 00Z, on the board, in no 00z run), against the 16 row.
Way 2: the storm-nights totals with D against the 24 h row, as hrrr_score.py scores them, on the same nights and blocks."""
import argparse
import csv
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hrrr_score as hs  # noqa: E402

STAKE = "Alta-Collins (stake) snow"
SEASONS = (2022, 2023)                     # the board ends Apr 2024, the same-time pull starts Nov 2022


def load_board(paths):
    """{(ISO date, "04" or "16"): inches} by the row's start; the same row twice with two values stops the run."""
    out = {}
    for p in paths:
        with open(p, encoding="utf-8-sig", newline="") as f:
            rd = csv.reader(f)
            head = next(rd)
            if head[:2] != ["Time (LST)", "12 hr Snow (in.)"]:
                sys.exit(f"{p}: unexpected header {head}")
            for row in rd:
                if not row or not row[0].strip() or row[1].strip() == "":
                    continue
                day, hour = row[0].split()
                key, v = (day, hour.zfill(2)), float(row[1])
                if out.setdefault(key, v) != v:
                    sys.exit(f"{p}: {row[0]} twice with different values")
    return out


def night_rows(rows, board, hour):
    """(rows for way 1, the same nights for way 2). hour(day): inches in the 23Z to 00Z hour, the same for all members."""
    one, two = [], []
    for r in rows:
        b, h = board.get((r["day"].isoformat(), "16")), hour(r["day"])
        if r["season"] in SEASONS and b is not None and h is not None:
            one.append(dict(r, obs=b, H=r["OH"] + h, N=r["ON"] + h, X=r["OX"] + h))
            two.append(r)
    return one, two


def lead(t):
    return "even" if t["va"] == t["vb"] else "a" if t["va"] > t["vb"] else "b"


def lines(storm, board, hour):
    out = ["# Storm nights at the Alta-Collins stake: does the estimated daytime snow change the winner?", "",
           "A description (2022-23 and 2023-24 only; under the three-season rule). Way 1 needs no daytime estimate: the board's own 4 pm "
           "to 4 am snow. Way 2 is the storm-nights test: D plus the overnight number against the 24 h row. Same nights, same blocks. "
           "Board: Wasserstein and Steenburgh, University of Utah (CC BY-NC).", "",
           "| cut | pair | cell | nights | way 1: block votes, nights closer | way 2: block votes, nights closer | same side |", "|---|---|---|---|---|---|---|"]
    errs = ["", "| cut | cell | nights | mean on the 4 am board | overnight forecast: mean, mean error, median miss | mean error of D against the board's day |",
            "|---|---|---|---|---|---|"]
    for lab, cut in hs.STORM_CUTS:
        for cell, clab in (("scored", "rule's cell"), ("nearest", "nearest cell")):
            every = hs.storm_rows(storm["recs"], "storm", {STAKE}, cell)
            bmap = hs.storm_blocks(every)
            one, two = night_rows(hs.storm_cut(every, cut), board, hour)
            for p in hs.NBM_PAIRS:
                t = [hs.stats_on([dict(r, a=r[p[0]], b=r[p[1]]) for r in q], bmap) for q in (one, two)]
                nm = [hs.STORM_SHOW[m][0] for m in p]
                out.append(f"| {lab} | {nm[0]} / {nm[1]} | {clab} | {len(one)} | " + " | ".join(f"{x['va']}/{x['vb']}, {x['a']}/{x['b']}" for x in t)
                           + f" | {'yes' if lead(t[0]) == lead(t[1]) else 'no'} |")
            if len(one) >= hs.STORM_MIN_VALUES:
                mem = "; ".join(f"{n} {statistics.fmean(r[m] for r in one):.1f}, {statistics.fmean(r[m] - r['obs'] for r in one):+.1f}, "
                                f"{statistics.median(abs(r[m] - r['obs']) for r in one):.1f}" for m, n in zip("HNX", ("HRRR", "NBM", "average")))
                # the report less the night on the board is the board's own day; D misses the first hour and has the last
                day = statistics.fmean(r["D"] - (s["obs"] - r2["obs"]) for r, s, r2 in zip(two, two, one))
                errs.append(f"| {lab} | {clab} | {len(one)} | {statistics.fmean(r['obs'] for r in one):.1f} | {mem} | {day:+.1f} |")
            else:
                errs.append(f"| {lab} | {clab} | {len(one)} | – | – | – |")
    return "\n".join(out + errs) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data")
    ap.add_argument("out")
    ap.add_argument("--board", nargs="+", required=True)
    a = ap.parse_args(argv)
    root = pathlib.Path(a.data)
    storm = hs.load_everything(root, [], nbm=True, same=True, storm=True)["storm"]
    point = hs.STAKE[0]
    store = hs.same_load(root, {point})

    def hour(day):
        v = hs.same_sum(store, point, hs.dt.datetime(day.year, day.month, day.day, 18), 5, 6)[0]
        return v
    text = lines(storm, load_board(a.board), hour)
    pathlib.Path(a.out).mkdir(parents=True, exist_ok=True)
    (pathlib.Path(a.out) / "nbm-storm-alta.md").write_text(text, encoding="utf-8")
    return text


if __name__ == "__main__":
    main()
