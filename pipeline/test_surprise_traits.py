#!/usr/bin/env python3
"""Tests for research/surprise_traits.py: python3 pipeline/test_surprise_traits.py (invented data, no network)."""
import datetime as dt
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import surprise_traits as st  # noqa: E402

DAY = dt.date(2023, 1, 1)


def row(i, number=.5, place="Winter Park", winter="2022-23", **t):
    return st.Row(place, winter, DAY + dt.timedelta(days=i), number, dict.fromkeys(st.TRAITS) | t)


def season(n=240, seed=1):
    rng = np.random.default_rng(seed)
    return [row(2 * i, float(rng.uniform(0, 6)), p, sorted(st.sa.WINTERS)[i % 4], **{t: float(rng.normal()) for t in st.TRAITS}) for p in st.PLACES for i in range(n)]


def test_order_by_hand():
    x, big, cell = np.array([1., 2, 3, 2, 9]), np.array([0, 0, 0, 1, 1], bool), np.array([1, 1, 1, 1, 2])
    assert st.order(x, big, cell) == .5                                             # 1 below, 1 level, 1 above; the lone one in the other size has no pair
    assert st.order(np.array([1., 2, 3, 4]), np.array([0, 0, 0, 1], bool), np.ones(4)) == 1
    assert st.order(x, np.array([0, 0, 0, 0, 1], bool), cell) is None


def test_a_storm_counts_once():
    rows = [row(i) for i in (0, 1, 2, 5)] + [row(1, place="Steamboat")]
    keep, big = st.firsts(rows, np.array([1, 1, 0, 1, 1], bool))
    assert [(r.place, (r.day - DAY).days) for r in keep] == [("Winter Park", 0), ("Winter Park", 2), ("Winter Park", 5), ("Steamboat", 1)]
    assert big.tolist() == [True, False, True, True]


def test_sizes():
    assert [st.size(row(0, n)) for n in (0, .1, .99, 1, 2.9, 3, 5.9)] == [0, 1, 2, 3, 4, 5, 5]
    assert st.size(row(0, 4, "Steamboat")) == 6 and len(set(st.cells([row(0), row(0, place="Steamboat")]))) == 2


def test_a_true_trait_is_found_and_the_size_of_the_number_is_not_one():
    rows = season()
    x = np.array([r.traits["wind"] for r in rows])
    big = np.zeros(len(rows), bool)
    big[np.argsort(-x + np.random.default_rng(2).normal(size=len(x)) * .5)[:35]] = True
    got = st.test(rows, big, n=400)
    assert st.word(got["both", "wind"]) == "Stands out" and got["both", "wind"][0] > .8
    # surprises picked by the number alone, with a trait that follows it: the sizes take most of that out
    rng = np.random.default_rng(3)
    rows = [r._replace(traits=r.traits | {"near": r.number + rng.normal() * 3}) for r in rows]
    n = np.array([r.number for r in rows])
    big = np.zeros(len(rows), bool)
    big[rng.choice(len(rows), 35, replace=False, p=n ** 2 / (n ** 2).sum())] = True
    plain = st.order(np.array([r.traits["near"] for r in rows]), big, np.ones(len(rows)))
    assert st.test(rows, big, n=200)["both", "near"][0] < plain


def test_words():
    four = lambda *v: dict(zip(st.sa.WINTERS, v))  # noqa: E731
    assert st.word((.7, .001, .01, four(.7, .8, .6, .4))) == "Stands out"
    assert st.word((.7, .001, .2, four(.7, .8, .6, .4))) == "Lead"
    assert st.word((.7, .001, .01, four(.7, .8, .4, .4))) == "Not shown"
    assert st.word((.3, .001, .01, dict(zip("ab", (.2, .3))))) == "Not shown"
    assert st.word((.3, .2, .9, four(.2, .3, .3, .3))) == "Not shown"
    assert [st.backs((.7,), x) for x in ((.7, .04), (.3, .04), (.7, .3))] == ["holds", "goes the other way", "can't tell"]


def test_a_winter_is_compared_with_itself():
    # the trait differs between winters only; inside each, surprises and the rest are alike
    rows = [row(4 * i + k, winter=w, wind=float(k)) for k, w in enumerate(st.sa.WINTERS) for i in range(40)]
    big = np.array([r.traits["wind"] == 3 and i % 40 < 6 or i % 40 < 2 for i, r in enumerate(rows)])
    got = st.test(rows, big, names=("wind",), n=200)["both", "wind"]
    assert set(got[3].values()) == {.5} and st.word(got) == "Not shown" and got[0] > .5


def test_both_needs_each_mountain():
    g = lambda s: (s, .001, .01, dict.fromkeys(st.sa.WINTERS, s))  # noqa: E731
    assert st.words({("Winter Park", "wind"): g(.8), ("Steamboat", "wind"): g(.4), ("both", "wind"): g(.7)})["both", "wind"] == "Not shown"
    assert st.words({("Winter Park", "wind"): g(.8), ("Steamboat", "wind"): g(.6), ("both", "wind"): g(.7)})["both", "wind"] == "Stands out"


def test_use():
    rows = [row(2 * i, 2.5, wind=float(i)) for i in range(30)] + [row(100, 1., wind=99.)]
    big = np.array([i in (25, 26, 27, 28, 29, 1, 2) for i in range(31)])
    u = st.usable(rows, big, "wind", .9)
    assert u.round(6).tolist() == [10, 5, 1, 20, 2]
    assert st.worth("Stands out", u, None) and st.worth("Stands out", u, "can't tell")
    assert not st.worth("Lead", u, None) and not st.worth("Stands out", u, "goes the other way")
    assert not st.worth("Stands out", [10, 4, 1, 20, 2], None) and not st.worth("Stands out", [30, 6, 1, 20, 2], None) and not st.worth("Stands out", [10, 5, 3, 20, 2], None)
    # bigger numbers alone: every flagged evening is of the big size, where the rest do as well
    rows = [row(2 * i, 5. if i >= 10 else 2.5, wind=float(i)) for i in range(30)]
    big = np.array([i >= 10 and i % 2 == 0 for i in range(30)])
    u = st.usable(rows, big, "wind", .9)
    assert u.round(6).tolist() == [10, 5, 5, 20, 5] and not st.worth("Stands out", u, None)


def test_pairs_use_an_evening_once():
    rows = [row(0, 5.), row(2, 4.), row(4, 4.1), row(6, 1.), row(8, 4., "Steamboat")]
    got = st.pairs(rows, np.array([1, 1, 0, 0, 0], bool))
    assert [(a.number, b.number) for a, b in got] == [(5., 4.1), (4., 1.)]


def test_read_needs_review():
    p = pathlib.Path(__file__).resolve()
    text = (ROOT / "research/surprise_traits.py").read_text()
    assert text.index('"--reviewed" not in sys.argv') < text.index("rows, big = flags(rows, have)\n    print(")
    assert subprocess.run([sys.executable, str(ROOT / "research/surprise_traits.py")], capture_output=True, cwd=p.parent).returncode


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
