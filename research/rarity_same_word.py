#!/usr/bin/env python3
"""Does "rare" mean the same in our two rarity tables? (TODO.md, "Open from PR 50's review")

  python3 research/rarity_same_word.py        needs origin/climo and origin/research-data fetched; prints the table, writes nothing

An update takes HOW rare a storm is from the resorts' reports (`research-data` rarity/resort_windows.json: storms of 6"+ in six
winters) and WHAT KIND from the long gauge records (`climo` latest/climo.json: every storm, 16 to 48 winters). Both call the
top 25, 10 and 3% of their own storms notable, rare and very rare. If one list holds more storms a winter, its "rare" comes round more often.

Rules, fixed before any pair was worked out (Claude, Dec 26 2026; Alta's, A-Basin's, Highlands', Snowmass's and part of Copper's counts and
several gauges' rates had been seen on the pages themselves, not set side by side):
- Meaning of a word = how many storms a winter reach its mark. Resorts: the count at or above the cut, "all complete seasons", over the
  seasons, divided by the share of windows not skipped for gaps. Gauges: the page's own `per_season`.
- Pairs (PAIRS): each resort with its climo site, 3- and 7-day windows (climo has no 5-day), on the measures an update uses: light snow at
  Alta, cold new snow elsewhere, and new water. A-Basin has two gauges, both shown, their mean used. Aspen's gauge serves both Aspen resorts.
- Reading, per word and window: the median over resorts of resort rate / gauge rate. From 2/3 to 3/2: "about the same". Outside it: "not the
  same", and RARITY.md §6 then gives each word's own rate in words. The ski measure decides; water is printed beside it.
- Beside it, no vote: at how many resorts the two rates differ by more than chance (exact binomial on the raw counts, seasons times usable share as
  exposure, 5% two-sided). Resorts share storms, so they are not ten separate answers.
- It compares how OFTEN each word is used, not whether one storm gets the same word in both: that needs the daily rows.
"""
import json
import math
import pathlib
import statistics
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAIRS = {"Alta": ["alta-collins"], "Snowbird": ["766:UT:SNTL"], "Jackson Hole": ["689:WY:SNTL"], "Grand Targhee": ["1082:WY:SNTL"],
         "Steamboat": ["825:CO:SNTL"], "Winter Park": ["335:CO:SNTL"], "Arapahoe Basin": ["505:CO:SNTL", "602:CO:SNTL"],
         "Copper Mountain": ["415:CO:SNTL"], "Aspen Snowmass": ["542:CO:SNTL"], "Aspen Highlands": ["542:CO:SNTL"]}
WORDS = ("notable", "rare", "very rare")


def load(ref):
    return json.loads(subprocess.run(["git", "-C", str(ROOT), "show", f"origin/{ref}"], capture_output=True, check=True).stdout)


def chance(k, a, m, b):
    """Two-sided exact p that k events in exposure a and m in exposure b have one rate."""
    n, q = k + m, a / (a + b)
    ps = [math.comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(n + 1)]
    return min(1.0, sum(p for p in ps if p <= ps[k] * (1 + 1e-9)))


def compare(resorts, targets):
    """{(window, measure, word): [(resort, storms a winter at the resort, at the gauge, p)]}"""
    out = {}
    for name, gauges in PAIRS.items():
        for win in ("3-day", "7-day"):
            r = resorts[name][win]["all"]
            seasons = len(r["seasons"]) * (1 - r["skipped_for_gaps"] / r["windows_considered"])
            for kind in ("ski", "water"):
                key = "water" if kind == "water" else "light" if name == "Alta" else "cold_snow"
                g = [targets[t][f"{key}_{win[0]}d"] for t in gauges]
                for w in WORDS:
                    rate = statistics.mean(x["per_season"][w] for x in g)
                    p = min(chance(r["at_or_above"][w], seasons, round(x["per_season"][w] * x["seasons"]), x["seasons"]) for x in g)
                    out.setdefault((win, kind, w), []).append((name, r["at_or_above"][w] / seasons, rate, p))
    return out


def main():
    got = compare(load("research-data:rarity/resort_windows.json")["resorts"], load("climo:latest/climo.json")["targets"])
    for (win, kind, w), rows in got.items():
        ratio = statistics.median(a / b for _, a, b, _ in rows)
        word = "about the same" if 2 / 3 <= ratio <= 3 / 2 else "NOT THE SAME"
        print(f"{win} {kind:5} {w:9} median ratio {ratio:.2f} {word if kind == 'ski' else '(' + word + ')'}; a winter: resorts "
              f"{statistics.median(r[1] for r in rows):.1f}, gauges {statistics.median(r[2] for r in rows):.1f}; "
              f"beyond chance at {sum(r[3] < .05 for r in rows)} of {len(rows)}")
        if kind == "ski":
            print("    " + "; ".join(f"{n} {a:.1f}/{b:.1f}" for n, a, b, _ in rows))


if __name__ == "__main__":
    main()
