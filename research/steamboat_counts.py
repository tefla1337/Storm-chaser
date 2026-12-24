#!/usr/bin/env python3
"""Counts behind research/PLAN.md section 19: how many past Steamboat mornings and storms its two tests would have. Counts only.
  python3 research/steamboat_counts.py RESEARCH_DATA_CHECKOUT RESORT_CSV
Reads NBM's snowfall, the 700 mb wind and WHETHER the resort reported a morning. A report's amount is never kept or printed.
Rows, storms and wind are pipeline/flow_claims.py's (section 12). The checkout needs blend/asnow and backtest/l0_700; Steamboat's 2022-23 wind is not on
research-data, so it is fetched into the checkout (Open-Meteo, as pipeline/backtest_fetch.py does)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "pipeline"))
import backtest_fetch as bf  # noqa: E402
import backtest_score as bs  # noqa: E402
import flow_claims as fc  # noqa: E402
import formula_fit as ff  # noqa: E402
import replay as rp  # noqa: E402

SEASONS, NW, CLOCK = (2022, 2023, 2024, 2025), (280, 340), "05:00"
SITE = {"code": "STORM", "lat": 40.455, "lon": -106.744}


def main(rd, resort):
    rd, log = pathlib.Path(rd), []
    for y in SEASONS:
        bf.fetch_l0(SITE, y, rd / "backtest", log)
    if log:
        raise SystemExit("wind missing:\n" + "\n".join(log))
    nbm = ff.load_asnow(rd, [bs.season_label(y)[:7] for y in SEASONS])
    wind = bs.load_l0(rd / "backtest", "STORM")
    reported = {day for (name, day), v in rp.read_resort([resort]).items() if name == "Steamboat" and v is not None}

    def n_of(_, m):
        v = ff.n_value(nbm, "STORM", m - fc.D1, 1, CLOCK)[0]
        return v["n_in"] if v and v["n_exact"] else None

    fc.CLOCK, fc.POINT = {"STORM": CLOCK}, {}
    rows = fc.build_rows(n_of, lambda s, m: bs.summarize_700(wind, fc.report_hours(s, m)), lambda s, m: m in reported, seasons=SEASONS)

    def show(rs):
        return f"{len(rs)} days / {fc.n_storms(rs)} storms"

    print("Test 1, reported mornings, by winter then all")
    for cut in (1, 3, 6):
        for name, want in (("280 to 340", True), ("other", False)):
            use = [r for r in rows if r["n"] >= cut and r["R"] and r["wind"] and fc.in_dir(r["wind"]["wd"], NW) == want]
            print(f'  NBM {cut}"+, {name}:', "; ".join(show([r for r in use if r["season"] == y]) for y in SEASONS), "| all", show(use))
    print("Test 2, 2024-25, forecast alone")
    for cut in (1, 3, 6):
        use = [r for r in rows if r["season"] == 2024 and r["n"] >= cut]
        print(f'  NBM {cut}"+:', show(use), "| with a mid-mountain report:", show([r for r in use if r["R"]]))


if __name__ == "__main__":
    main(*sys.argv[1:])
