"""Asked after PLAN section 64's reading, descriptions only: python3 after_colorado.py REPO DATA. Each check alone at each mountain, and what the readers made of the days the checks call heavy."""
import csv
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, sys.argv[1] + "/research")
import colorado_days as c  # noqa: E402

data, g = pathlib.Path(sys.argv[2]), np.random.default_rng(6401)
at = c.fresh_days(data)[1]
key = {r["id"]: (r["place"], dt.date.fromisoformat(r["day"])) for r in csv.DictReader(open(data / "storm-ski/colorado_words_key.csv"))}
rate = {r["id"]: float(r["rating"]) for r in csv.DictReader(open(data / "storm-ski/colorado_ratings.csv")) if r["rating"] not in ("", "-")}
place, day = np.array([key[i][0] for i in rate]), [key[i][1] for i in rate]
score, winter, q = np.array(list(rate.values())), np.array([c.ski.winter(d) for d in day]), [at[p].day(d) for p, d in zip(place, day)]
for name in ("good", *c.ski.CHECKS[1:]):
    k = np.array([bool(x[name]) for x in q])
    for p in c.GAUGE:
        i = place == p
        share, lo, hi = c.above(place[i], k[i], score[i], winter[i], g)
        print(f"{name}, {c.GAUGE[p][1]}: {share:.0%} (90% {lo:.0%} to {hi:.0%}), {k[i].sum()} against {(~k[i]).sum()}; average rating {score[i][k[i]].mean():.2f} and {score[i][~k[i]].mean() if (~k[i]).any() else np.nan:.2f}")
heavy = np.array([x["Light"] is False for x in q])
print(f"called heavy by the 700 mb line: {heavy.sum()} days, rated 1 to 5: {[int((score[heavy] == s).sum()) for s in range(1, 6)]}; not heavy {(~heavy).sum()}: {[int((score[~heavy] == s).sum()) for s in range(1, 6)]}")
every = {p: [at[p].day(d) for m, d in c.fresh_days(data)[0] if m == p] for p in c.GAUGE}
for p, x in every.items():
    kt = np.array([v["kt"] for v in x])
    print(f"wind at 700 mb on all {len(x)} fresh days, {c.GAUGE[p][1]}: middle {np.median(kt):.0f} kt, nine in ten under {np.percentile(kt, 90):.0f}; the calm check says no on {sum(not v['Calm'] for v in x)} of them, light on {np.mean([v['Light'] for v in x]):.0%}, stays cold on {np.mean([v['Stays cold'] for v in x]):.0%}")
a = c.ski.Place(data / "storm-ski", "CLN")
x = [v for d in a.snow if c.ski.season(d) and c.ski.winter(d) in c.WINTERS and (v := c.ski.checks(a.snow, a.model, d, True)) and v["Fresh"] and v["good"] is not None]
print(f"the same at Alta, {len(x)}: middle {np.median([v['kt'] for v in x]):.0f} kt, nine in ten under {np.percentile([v['kt'] for v in x], 90):.0f}; calm {np.mean([v['Calm'] for v in x]):.0%}, light {np.mean([v['Light'] for v in x]):.0%}, stays cold {np.mean([v['Stays cold'] for v in x]):.0%}")
