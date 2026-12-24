"""Is HRRR's wind better read on the highest ground near a mountain than at the mountain's own grid cell? (Aybars, Dec 23 2026: "And what could be going on at highlands")

LOOKED AT FIRST, at Highlands only (`look`, a description): HRRR at Highlands' own cell, 1,450 ft under the peak, against HRRR at Snowmass's cell. The review of PR 186 then tried the 81 cells
around Highlands and found higher ones did better. So Highlands is used up; the other six mountains have not been looked at this way.

RULE, written and pushed before any wind at the higher cells is read for those six. Stations, runs, leads, readings, learning month and test hours as test 1 of research/summit_test.py.
The high cell is the HRRR cell with the highest model ground within 6 miles of the station (HIGH below, from HRRR's own surface height field). Each cell has its own factor, learned in November.
  Speed passes if, averaged over the six stations, the high cell's December miss is at least 5% under the own cell's, no more than one station is over 10% worse, and it is lower in at least 90%
  of 1,000 redraws of whole days. Direction passes if the high cell is within 45 degrees in at least as many hours in total (10 mph or more), and at no station in over 5 points fewer of its hours.
  Printed: each station, Highlands apart, and hours of 25+ mph called 25+.
A pass would be a reason to move the maps' reading point, after a check on new days Jan 25.
Run: python3 research/high_cell.py <summit-wind checkout> <cache folder of summit_test.py>
"""
HIGH = {  # station: (latitude, longitude, HRRR's ground there in ft; at the station's own cell; the station's height)
    "STORM": (40.4968, -106.6689, 10252, 9757, 10531), "AMB": (40.5274, -111.6798, 10028, 9986, 11066), "HDP": (40.5274, -111.6798, 10028, 9986, 11000),
    "JHS": (43.6733, -110.8133, 9876, 8921, 10328), "CAALP": (39.1169, -106.9804, 12229, 10794, 11970), "CALVP": (39.6377, -105.8186, 12801, 11373, 11890),
    "CAHPK": (39.1169, -106.9804, 12229, 10942, 12392)}
import concurrent.futures as cf
import json
import pathlib
import statistics as st
import sys

import summit_test as t

SPOT = {s: {"lat": x[0], "lon": x[1]} for s, x in HIGH.items()}


def high(cache):
    """{(hour, station): (mph, direction)} at the high cells."""
    def one(job):
        run, f = job
        path = cache / f"high-{run:%m%d}-{f}.json"
        if not path.exists():
            path.write_text(json.dumps(t.al.read(run, f, SPOT, {x: (f"{x.upper()}GRD", "80 m above ground") for x in "uv"})))
        return run + f * t.H, json.loads(path.read_text())
    with cf.ThreadPoolExecutor(8) as pool:
        got = list(pool.map(one, [(r, f) for r in t.RUNS for f in t.LEADS]))
    return {(h, s): t.wind(x["u"][s], x["v"][s], p["lon"]) for h, x in got if x for s, p in SPOT.items()}


def look(obs, fc):
    """Highlands' station against HRRR at its own cell and at Snowmass's: the look that came first."""
    have = [h for h in sorted(obs) if (h, "CAHPK") in fc and (h, "CAALP") in fc]
    way = [h for h in have if obs[h][0] >= 10 and obs[h][1] is not None]
    print("LOOK, Highlands Peak's station")
    for cell in ("CAHPK", "CAALP"):
        k = sum(obs[h][0] for h in have if h < t.CUT) / sum(fc[h, cell][0] for h in have if h < t.CUT)
        good = [h for h in way if t.near(fc[h, cell][1], obs[h][1])]
        print(f"   HRRR at {cell}'s cell: factor {k:.2f}, December miss {st.mean(abs(k * fc[h, cell][0] - obs[h][0]) for h in have if h >= t.CUT):.1f}; direction "
              + ", ".join(f"{n} {sum(f(h) for h in good)} of {sum(f(h) for h in way)}" for n, f in (("November", lambda h: h < t.CUT), ("December", lambda h: h >= t.CUT))))
    for name, east in (("NNW through SE", True), ("the rest", False)):
        some = [h for h in way if (fc[h, "CAHPK"][1] >= 337 or fc[h, "CAHPK"][1] < 157) == east]
        print(f"   own cell's wind from {name}: {len(some)} hours, direction right in {sum(t.near(fc[h, 'CAHPK'][1], obs[h][1]) for h in some)}, "
              f"HRRR {st.mean(fc[h, 'CAHPK'][0] for h in some):.0f} mph, station {st.mean(obs[h][0] for h in some):.0f}")


def main(folder, cache):
    obs, fc = t.measured(folder), t.forecasts(cache)
    look(obs["CAHPK"], fc)
    up, rows, table = high(cache), [], {}
    print("TEST, own cell against high cell")
    for s in HIGH:
        have = [h for h in sorted(obs[s]) if (h, s) in fc and (h, s) in up]
        old, new = [h for h in have if h < t.CUT], [h for h in have if h >= t.CUT]
        k = [sum(obs[s][h][0] for h in old) / sum(x[h, s][0] for h in old) for x in (fc, up)]
        miss = [[abs(k[i] * x[h, s][0] - obs[s][h][0]) for h in new] for i, x in enumerate((fc, up))]
        way = [h for h in new if obs[s][h][0] >= 10 and obs[s][h][1] is not None]
        right = [sum(t.near(x[h, s][1], obs[s][h][1]) for h in way) for x in (fc, up)]
        strong = [h for h in new if obs[s][h][0] >= 25]
        call = [sum(k[i] * x[h, s][0] >= 25 for h in strong) for i, x in enumerate((fc, up))]
        false = [sum(k[i] * x[h, s][0] >= 25 > obs[s][h][0] for h in new) for i, x in enumerate((fc, up))]
        mean = st.mean(obs[s][h][0] for h in old)
        print(f"   {s:6} {len(new)} hours; factor {k[0]:.2f}, {k[1]:.2f}; miss {st.mean(miss[0]):.1f}, {st.mean(miss[1]):.1f} (November mean {st.mean(abs(mean - obs[s][h][0]) for h in new):.1f}); "
              f"direction of {len(way)}: {right[0]}, {right[1]}; 25+ of {len(strong)}: {call[0]}, {call[1]}; false {false[0]}, {false[1]}")
        if s != "CAHPK":
            table[s] = st.mean(miss[0]), st.mean(miss[1]), right, len(way)
            rows += [(h, s, a, b) for h, a, b in zip(new, *miss)]

    def score(data, i):
        return st.mean(st.mean(m) for s in table if (m := [r[i] for r in data if r[1] == s]))
    a, b = score(rows, 2), score(rows, 3)
    share, worse = t.redraws(rows, lambda d: score(d, 3) < score(d, 2)), [s for s, x in table.items() if x[1] > 1.1 * x[0]]
    print(f"   six stations: {a:.2f}, {b:.2f} ({b / a - 1:+.0%}); over 10% worse at {worse}; lower in {share:.0%} -> speed", "PASSES" if b <= 0.95 * a and len(worse) <= 1 and share >= 0.9 else "fails")
    own, top = (sum(x[2][i] for x in table.values()) for i in (0, 1))
    print(f"   direction {own}, {top} -> direction", "PASSES" if top >= own and all((x[2][0] - x[2][1]) / x[3] <= 0.05 for x in table.values()) else "fails")


if __name__ == "__main__":
    main(*map(pathlib.Path, sys.argv[1:3]))


# RESULT (run once, Dec 23 2026; rule 0c6be9c, code 8a92041). December, own cell then high cell: average miss over the six stations 6.75, 6.20 mph (-8%); over 10% worse only at Loveland Pass; lower in
#   100% of redraws: speed PASSES. Direction 469, 472 of 516 hours, at no station over 5 points down: PASSES.
#   Miss, mph: Steamboat 4.1, 3.6; Alta 9.1, 8.1; Snowbird 12.7, 10.1; Jackson 6.4, 6.8; Snowmass 4.5, 3.8; Loveland Pass 3.7, 4.7. Printed only: hours of 25+ mph called 25+ at Alta 9, 21 of 40, at
#   Snowbird 14, 36 of 55; false calls 16, 20 and 14, 12.
# Highlands (descriptions; the reviewer had already seen a cell like it): miss 8.7, 4.9; direction 38, 48 of 62. The first look, at Snowmass's cell: 7.3; 50 of 62, and 113 against 71 of 120 in November.
# Not all of it is height: Snowmass's own cell is lower than Highlands' and still did better, and in Utah the high cell is only 42 ft higher but stands elsewhere. Where a cell stands matters too.
# From the review, after the result: without Snowbird the gain is 2.7%, under the bar. A radius of 4 or 5 miles passes too; 3 fails direction, 7 fails speed and 8 fails both. So 6 miles is a
#   choice that works here, not a law. The cell used for Highlands and Snowmass is one the first review had seen at Highlands.
# When the measured wind had turned 45 degrees or more within six hours (every third hour looked at, all months, six stations), direction was right in 199 of 263 hours at the own cell and 193 at
#   the high one, against 964 and 974 of 1,051 in steady wind: a front costs accuracy but most hours still hold.
# Limits: one fall and one half-December; Alta and Snowbird share one high cell, so they are not two separate checks. Picking the better cell mountain by mountain would be choosing after the result.
