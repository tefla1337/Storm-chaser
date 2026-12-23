"""Does the University of Utah's Little Cottonwood wind forecast beat ours on top of Alta? (Aybars, Dec 23 2026: "I wonder if Jim steenurbgh (sp) has anything on the Utah wind component")

His group corrects HRRR by machine learning at Mt Baldy (AMB) and posts it as text, kept back at least to November: home.chpc.utah.edu/~steenburgh/ml/hrrrlccforecast_YYYYMMDDHH.txt.
RULE, written and pushed before any of it is set beside a reading. Same runs, leads (12 to 33), December test hours and readings as research/summit_test.py. His mph is used as posted: it is already
corrected, so no November factor. Compared at AMB on hours all three have: HRRR times its November factor; the mean of HRRR and NBM, each times its own; his.
  Passes if his average miss is at least 10% under both, and it is lower than each in at least 90% of 1,000 redraws of whole days.
  Printed, deciding nothing: hours of 25+ mph called 25+ and the average lean in them, false calls of 25+, direction within 45 degrees at 10 mph or more, and the same table for November.
One station, one half-December; a pass says use it at Alta and test it further, not that it holds at Snowbird, where he posts no forecast.
Run: python3 research/utah_wind_product.py <summit-wind checkout> <cache folder of summit_test.py>
"""
import concurrent.futures as cf
import pathlib
import re
import statistics as st
import sys
import urllib.error
import urllib.request

import summit_test as t

URL = "https://home.chpc.utah.edu/~steenburgh/ml/hrrrlccforecast_{:%Y%m%d%H}.txt"
POINT = {p: k * 22.5 for k, p in enumerate("N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split())}
ROW = re.compile(r"^\s*(\d+)\s+\d\d [AP]M \w{3} \w{3} \d\d \d{4}\s+([NESW]+)(\d+)G(\d+)", re.M)


def posted(cache):
    """{hour: (mph, direction)} at Mt Baldy, from the runs and leads of summit_test; a run not on the server is left out and counted."""
    def one(run):
        path = cache / f"utah-{run:%m%d%H}.txt"
        if not path.exists():
            try:
                with urllib.request.urlopen(urllib.request.Request(URL.format(run), headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
                    path.write_bytes(r.read())
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
                return run, None
        text = path.read_text()
        assert f"{run:%HZ %d-%b-%Y}".upper() in text.upper(), run
        return run, {int(f): (float(v), POINT[d]) for f, d, v, _ in ROW.findall(text)}
    with cf.ThreadPoolExecutor(4) as pool:
        got = dict(pool.map(one, t.RUNS))
    print("runs not on the server:", [f"{r:%b %d}" for r, x in got.items() if x is None])
    return {r + f * t.H: x[f] for r, x in got.items() if x for f in t.LEADS if f in x}


def main(folder, cache):
    obs, fc, nbm, his = t.measured(folder)["AMB"], t.forecasts(cache), t.others(cache)["nbm"], posted(cache)
    have = [h for h in sorted(obs) if (h, "AMB") in fc and (h, "AMB") in nbm and h in his]
    old = [h for h in have if h < t.CUT]
    k, n = (sum(obs[h][0] for h in old) / sum(x[h, "AMB"][0] for h in old) for x in (fc, nbm))
    est = {"hrrr": lambda h: k * fc[h, "AMB"][0], "hrrr+nbm": lambda h: (k * fc[h, "AMB"][0] + n * nbm[h, "AMB"][0]) / 2, "utah": lambda h: his[h][0]}
    for name, hours in (("November (our factors learned here)", old), ("December, the test", [h for h in have if h >= t.CUT])):
        rows = [(h, {m: abs(e(h) - obs[h][0]) for m, e in est.items()}) for h in hours]
        miss = {m: st.mean(r[1][m] for r in rows) for m in est}
        print(name, len(rows), "hours")
        for m, e in est.items():
            strong = [h for h in hours if obs[h][0] >= 25]
            print(f"   {m:9} miss {miss[m]:.1f}; lean {st.mean(e(h) - obs[h][0] for h in hours):+.1f}; 25+ mph: called {sum(e(h) >= 25 for h in strong)} of {len(strong)}, "
                  f"lean there {st.mean(e(h) - obs[h][0] for h in strong):+.1f}, false {sum(e(h) >= 25 > obs[h][0] for h in hours)}")
        way = [h for h in hours if obs[h][0] >= 10 and obs[h][1] is not None]
        print(f"   direction within 45, of {len(way)}: hrrr {sum(t.near(fc[h, 'AMB'][1], obs[h][1]) for h in way)}, utah {sum(t.near(his[h][1], obs[h][1]) for h in way)}")
    share = {m: t.redraws(rows, lambda d, m=m: st.mean(r[1]["utah"] for r in d) < st.mean(r[1][m] for r in d)) for m in ("hrrr", "hrrr+nbm")}
    good = all(miss["utah"] <= 0.9 * miss[m] and share[m] >= 0.9 for m in share)
    print("utah lower in", {m: f"{v:.0%} of redraws" for m, v in share.items()}, "PASSES" if good else "fails")


if __name__ == "__main__":
    main(*map(pathlib.Path, sys.argv[1:3]))
