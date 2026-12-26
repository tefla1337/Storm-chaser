import datetime as dt

import storms as st

DAY = dt.date(2026, 12, 26)
k = lambda a, b, ml: {"first": a, "last": b, "ml": ml}  # noqa: E731
CALLS = {"CLN": [k("2026-12-31", "2027-01-01", 9), k("2027-01-02", "2027-01-03", 16)], "JHRV": [k("2026-12-31", "2027-01-01", 11), k("2027-01-02", "2027-01-03", 6)],
         "STORM": [k("2026-12-31", "2027-01-01", 1), k("2027-01-02", "2027-01-04", 12)], "GTFM": []}
WORDS = """
### 12/31 – 1/1 · Jackson, Alta, Steamboat · New Year's Eve storm
Mild and dense.

**How sure.** Not very.

**What would change it.** The Sierra.

### 1/2 – 1/3 · Alta, Steamboat, Jackson · January 2 storm
The colder one.
"""


def test_storms_are_our_numbers_that_share_mornings():
    got = st.group(CALLS)
    assert [(s["first"], s["last"], s["from"], s["to"], s["sites"], s["most"]) for s in got] == [
        ("2026-12-31", "2027-01-01", "2026-12-31", "2027-01-01", ["JHRV", "CLN", "STORM"], 11),
        ("2027-01-02", "2027-01-03", "2027-01-02", "2027-01-04", ["CLN", "STORM", "JHRV"], 16)]
    assert st.group({}) == [] and st.group({"CLN": [k("2026-12-27", "2026-12-27", None)]})[0]["most"] == 0


def test_overlapping_windows_do_not_chain_into_one_storm():
    got = st.group({"CLN": [k("2027-01-02", "2027-01-03", 16)], "STORM": [k("2027-01-03", "2027-01-05", 5)], "JHRV": [k("2027-01-05", "2027-01-06", 8)]})
    assert [(s["first"], s["sites"]) for s in got] == [("2027-01-02", ["CLN", "STORM"]), ("2027-01-05", ["JHRV"])]      # one morning with each: the earlier


def test_words_find_their_storm_by_date():
    got, odd = st.build(CALLS, WORDS, DAY)
    assert not odd and [s["name"] for s in got] == ["New Year's Eve storm", "January 2 storm"]
    assert (got[0]["say"], got[0]["sure"], got[0]["change"]) == ("Mild and dense.", "Not very.", "The Sierra.") and "sure" not in got[1]
    moved, odd = st.build({"CLN": [k("2027-01-01", "2027-01-02", 9)]}, WORDS.partition("### 1/2")[0], DAY)
    assert not odd and moved[0]["name"] == "New Year's Eve storm"           # the window slid a day
    assert st.build(CALLS, None, DAY)[0] == st.group(CALLS) and st.build(CALLS, "", DAY)[1] == []


def test_words_that_match_nothing_are_named():
    got, odd = st.build(CALLS, "### 1/9 – 1/10 · Alta · Later storm\nWords.\n### New Year\nWords.\n### 2/30 · Alta · None\nx\n", DAY)
    assert odd == ["Storms, Later storm", "Storms, New Year", "Storms, 2/30 · Alta · None"] and not any("name" in s for s in got)
    assert st.build(CALLS, "### 12/20 – 12/21 · Alta · Old storm\nWords.\n", DAY)[1] == []      # through already: old, not lost


def test_leap_day_only_in_its_years():
    assert st.near(2, 29, dt.date(2028, 2, 25)) == dt.date(2028, 2, 29)
    assert st.build(CALLS, "### 2/29 · Alta · Leap\nx\n", dt.date(2026, 12, 26))[1]              # 2027 has none: named, no crash


def test_the_printed_heading_reads_back():
    names = {"CLN": "Alta", "JHRV": "Jackson", "STORM": "Steamboat"}
    heads = [st.heading(s, names) for s in st.group(CALLS)]
    assert heads == ["### 12/31 – 1/1 · Jackson, Alta, Steamboat · ", "### 1/2 – 1/3 · Alta, Steamboat, Jackson · "]
    assert st.heading(st.group({"JHRV": [k("2026-12-27", "2026-12-27", 3)]})[0], names) == "### 12/27 · Jackson · "
    got, odd = st.build(CALLS, "\n".join(h + f"Storm {i}\nWords." for i, h in enumerate(heads)), DAY)
    assert not odd and [s["name"] for s in got] == ["Storm 0", "Storm 1"]
