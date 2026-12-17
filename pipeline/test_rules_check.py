#!/usr/bin/env python3
"""Tests for rules_check.py (run: python3 pipeline/test_rules_check.py). No network.

One test per rule in pipeline/REVIEW.md "Monthly rules run". Fixtures: pipeline/fixtures/rules/ (a small main
checkout in main/, cells.csv, two scorecards, a replay/ folder). Tests that change a file copy main/ first.
"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules_check as rc

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures", "rules")
MAIN = os.path.join(FIX, "main")
REPO = os.path.dirname(HERE)
TESTS = []


def test(f):
    TESTS.append(f)
    return f


def run(main=MAIN, today="2026-12-17", cells=None, scorecard=None, replay=None, previous=None):
    out = tempfile.mkdtemp()
    argv = ["--main", main, "--out", out, "--offline", "--today", today]
    for flag, v in (("--cells", cells), ("--scorecard", scorecard), ("--replay-dir", replay),
                    ("--previous", previous)):
        if v:
            argv += [flag, v]
    with contextlib.redirect_stdout(io.StringIO()):
        assert rc.cli(argv) == 0
    r = json.load(open(os.path.join(out, "candidates.json"), encoding="utf-8"))
    r["_md"] = open(os.path.join(out, "candidates.md"), encoding="utf-8").read()
    return r


def copy_main():
    d = tempfile.mkdtemp()
    shutil.copytree(MAIN, os.path.join(d, "main"))
    return os.path.join(d, "main")


def edit(path, old, new):
    s = open(path, encoding="utf-8").read()
    assert old in s, old
    open(path, "w", encoding="utf-8").write(s.replace(old, new))


def card(status, evidence, stated=None):
    body = f"**Rule:** x.  **Status:** {status}\n**Evidence:** {evidence}"
    raw, st, by_eye = rc.status_of(body)
    return {"body": body, "stated": stated or st, "tags": rc.parse_tags(body)}


def cand(r, key):
    return [c for c in r["candidates"] if c["key"] == key]


EV = rc.Evidence(MAIN)


# ---------------------------------------------------------------- ladder
@test
def ladder_trusted_needs_4_for_2_seasons_and_against_under_a_quarter():
    two_seasons = "`[case:4 utah-2019-01-10, utah-2020-01-10, utah-2021-01-10, jackson-2021-01-10]`"
    assert rc.ladder(card("observed", two_seasons), EV)[0]["earned"] == "trusted"
    one_season = "`[case:4 utah-2021-11-01, utah-2021-12-01, utah-2022-01-10, utah-2022-02-10]`"
    lad = rc.ladder(card("observed", one_season), EV)[0]
    assert lad["seasons"] == ["2021-22"] and lad["earned"] == "working"     # one season can't make trusted
    # 4 for, 1 against: 4 x 1 is not under 4 -> not trusted; against > 0 -> not working
    four_one = two_seasons + " `[contradicted: 1 utah-2023-01-10]`"
    assert rc.ladder(card("working", four_one), EV)[0]["earned"] == "observed"
    five_one = ("`[case:5 utah-2019-01-10, utah-2020-01-10, utah-2021-01-10, jackson-2021-01-10, utah-2022-01-10]` "
                "`[contradicted: 1 utah-2023-01-10]`")
    assert rc.ladder(card("working", five_one), EV)[0]["earned"] == "trusted"
    # 4 ids in one season (2021-22 twice is still one): two 2021-22 ids + one 2020-21 = 2 seasons
    assert rc.ladder(card("working", "`[case:4 utah-2021-01-10, jackson-2021-01-10, utah-2022-01-10, utah-2022-02-10]`"), EV)[0]["seasons"] == ["2020-21", "2021-22"]


@test
def ladder_working_observed_and_own_level():
    assert rc.ladder(card("prior", "`[case:2 utah-2019-01-10, utah-2020-01-10]`"), EV)[0]["earned"] == "working"
    assert rc.ladder(card("prior", "`[case:2 utah-2019-01-10, utah-2020-01-10]` `[contradicted: 1 utah-2021-01-10]`"), EV)[0]["earned"] == "observed"
    assert rc.ladder(card("prior", "`[case:1 utah-2019-01-10]`"), EV)[0]["earned"] == "observed"
    assert rc.ladder(card("expert", "`[expert: someone]`"), EV)[0]["earned"] == "expert"
    assert rc.ladder(card("working", "`[yours]`"), EV)[0]["earned"] == "yours"
    assert rc.ladder(card("working", "`[expert: x]`"), EV)[0]["earned"] == "expert"
    assert rc.ladder(card("working", "nothing"), EV)[0]["earned"] == "prior"


@test
def ladder_counts_distinct_ids_across_tags():
    c = card("working", "`[case:2 utah-2019-01-10, utah-2020-01-10]` prose `[case:1 utah-2019-01-10]` `[case:1 utah-2021-01-10]`")
    lad, errs = rc.ladder(c, EV)
    assert lad["for"] == ["utah-2019-01-10", "utah-2020-01-10", "utah-2021-01-10"] and errs == []


@test
def candidates_promote_demote_rewrite():
    r = run()
    p1 = cand(r, "promote:patterns#P1")
    assert p1 and p1[0]["to"] == "trusted" and p1[0]["fingerprint"] == "for4-against0-seasons3"
    assert cand(r, "demote:patterns#P3")[0]["to"] == "observed"
    assert cand(r, "rewrite-or-demote:patterns#P4") and cand(r, "demote:patterns#P4")
    # P2 earned what it states: no candidate, listed as tried with what it lacks
    assert not [c for c in r["candidates"] if c.get("card") == "patterns#P2"]
    t = [x for x in r["tried_not_passing"] if x["card"] == "patterns#P2"][0]
    assert "needs 2 more case(s)" in t["lacks"] and "needs 1 more season(s)" in t["lacks"]
    # the three-level cards: Card B (trusted, 5 for, 1 against, 4 seasons) earns trusted -> no candidate
    assert not [c for c in r["candidates"] if c.get("card") == "model-trust#utah/card-b"]


@test
def demote_is_held_at_working_by_a_passing_cell():
    no_cells = run()
    assert cand(no_cells, "demote:model-trust#utah/card-c")
    with_cells = run(cells=os.path.join(FIX, "cells.csv"))
    assert not cand(with_cells, "demote:model-trust#utah/card-c")


@test
def cited_cell_that_stops_passing_is_a_demote():
    d = tempfile.mkdtemp()
    bad = os.path.join(d, "cells.csv")
    rows = open(os.path.join(FIX, "cells.csv"), encoding="utf-8").read().replace("cellA,abc1234,paired block vote,pooled,0.6,38,10,1,yes,",
                                                                                "cellA,abc1234,paired block vote,pooled,0.6,38,10,1,no,")
    open(bad, "w", encoding="utf-8").write(rows)
    r = run(cells=bad)
    assert [c for c in r["candidates"] if c["key"].startswith("demote-cell:model-trust#utah/card-c#cellA")]
    assert cand(r, "demote:model-trust#utah/card-c")


@test
def an_against_blocks_promotion_but_does_not_demote():
    r = run()
    # P7: working, for 2, against 1. Earned is observed (the against blocks working), but working's entry bar is
    # not its exit: no demote, and no rewrite-or-demote (against 1 < for 2).
    assert not [c for c in r["candidates"] if c.get("card") == "patterns#P7"]
    # P10: trusted, for 4 from 2 seasons, against 1: fails 4 x against < for -> demote, to working (for >= 2)
    d = cand(r, "demote:patterns#P10")
    assert d and d[0]["to"] == "working" and d[0]["earned"] == "observed"
    lad = rc.ladder(card("working", "`[case:2 utah-2019-01-10, utah-2020-01-10]` **Against:** `[contradicted: 1 utah-2021-01-10]`"), EV)[0]
    assert (lad["earned"], lad["held"]) == ("observed", "working")
    assert rc.ladder(card("working", "`[case:1 utah-2019-01-10]`"), EV)[0]["held"] == "observed"


@test
def only_evidence_field_case_tags_count():
    fs = rc.fields("**Rule:** a `[case:1 x-2020-01-01]`  **Evidence:** b\nc **Do:** d")
    assert [n for n, _ in fs] == ["Rule", "Evidence", "Do"] and fs[1][1].strip() == "b\nc"
    r = run()
    # P9: Evidence holds utah-2019-01-10; the Do field's utah-2020-01-10 is context -> for 1, no promotion
    assert not [c for c in r["candidates"] if c.get("card") == "patterns#P9"]
    t = [x for x in r["tried_not_passing"] if x["card"] == "patterns#P9"][0]
    assert t["for"] == ["utah-2019-01-10"]
    # P8: case tags only in a Note -> by eye with that reason, not a promote
    b = [x for x in r["by_eye"] if x["card"] == "patterns#P8"][0]
    assert "only outside **Evidence:**" in b["why"]
    assert not [c for c in r["candidates"] + r["tried_not_passing"] if c.get("card") == "patterns#P8"]
    # [contradicted:] counts from Against or Evidence, not from other fields
    c = card("working", "`[case:2 utah-2019-01-10, utah-2020-01-10]` **Note:** `[contradicted: 1 utah-2021-01-10]`")
    assert rc.ladder(c, EV)[0]["against"] == []
    c = card("working", "`[case:2 utah-2019-01-10, utah-2020-01-10]` `[contradicted: 1 utah-2021-01-10]`")
    assert rc.ladder(c, EV)[0]["against"] == ["utah-2021-01-10"]


# ---------------------------------------------------------------- moved the call, cost cap
@test
def moved_the_call_tally_per_month():
    r = run()
    months = {m["month"]: m for m in r["moved_the_call"]["months"]}
    assert set(months) == {"2026-11", "2026-12"}
    nov, dec = months["2026-11"], months["2026-12"]
    assert (nov["briefs"], nov["nothing_moved"], nov["inputs"]) == (1, 1, {})
    assert dec["briefs"] == 3 and dec["no_line"] == 1 and dec["nothing_moved"] == 0
    # one count per brief; aliases case-insensitive; "SomeoneNew" and a bare "ensemble" are not counted;
    # the Blend on a line other than "Moved the call" is not read
    assert dec["inputs"] == {"NBM": 2, "NWS": 1, "GEM/Canadian": 1, "Evan": 1, "OpenSnow": 1, "resort report": 1}
    assert "2026-12 (3 brief(s)): NBM 2" in r["_md"] and "never a candidate" in r["_md"]
    assert not [c for c in r["candidates"] + r["tried_not_passing"] if "moved" in c["key"]]
    assert rc.moved_inputs("Utah ensemble + ENS, HRRR, NWS Riverton, Jim, Steamboat held") == \
        ["Utah ensemble", "HRRR", "NWS", "ECMWF", "Jim"]
    assert rc.moved_inputs("Steamboat; Samuel; Alana; Evans; Blender; TENS; SuperBlend") == []


@test
def action_needed_flag_and_first_line():
    r = run()
    assert r["action_needed"] is True and "passing candidate" in r["action_reason"]
    assert r["_md"].splitlines()[2].startswith("Action needed: yes (")
    def quiet(evidence, live=None, jackson=False, todo=False):
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "playbook"))
        shutil.copytree(os.path.join(MAIN, "cases", "utah"), os.path.join(d, "cases", "utah"))
        if jackson:      # its lesson CONFIRMS patterns#P1, which a quiet P1 does not cite
            shutil.copytree(os.path.join(MAIN, "cases", "jackson"), os.path.join(d, "cases", "jackson"))
        open(os.path.join(d, "playbook", "patterns.md"), "w", encoding="utf-8").write(
            f"## P1 — Quiet\n**Rule:** x.  **Status:** prior\n**Evidence:** {evidence}\n")
        if todo:
            shutil.copy(os.path.join(MAIN, "TODO.md"), os.path.join(d, "TODO.md"))
        if live:
            os.makedirs(os.path.join(d, "live"))
            shutil.copy(os.path.join(MAIN, "live", live), os.path.join(d, "live", live))
        return run(main=d)
    r = quiet("`[yours]`")
    assert r["action_needed"] is False and r["tried_not_passing"]          # a tried candidate is not action
    assert r["_md"].splitlines()[2].startswith("Action needed: no (")
    assert quiet("`[case:1 utah-2099-01-01]`")["action_reason"] == "1 tag error(s)"
    assert quiet("`[case:1 utah-2019-01-10]`")["action_reason"] == "1 passing candidate(s)"
    assert quiet("`[yours]`", jackson=True)["action_reason"] == "1 case lesson(s) in the queue"
    assert quiet("`[yours]`", todo=True)["action_reason"] == "1 due later check(s)"
    assert "open live lesson" in quiet("`[yours]`", live="utah-2026-10-01.md")["action_reason"]


@test
def monthly_action_needed_set_on_or_after_the_8th_then_carried_over():
    def prev(month, needed):
        f = os.path.join(tempfile.mkdtemp(), "candidates.json")
        json.dump({"action_needed": needed, "monthly_month": month, "monthly_action_needed": needed}, open(f, "w"))
        return f
    assert run()["action_needed"] is True                                   # the repo's evidence needs action
    # first run of a month before the 8th does not set it (keeps last month's)
    r = run(today="2027-02-07", previous=prev("2027-01", False))
    assert (r["monthly_month"], r["monthly_action_needed"]) == ("2027-01", False)
    r = run(today="2027-02-07")
    assert r["monthly_month"] is None and r["monthly_action_needed"] is None
    # first run on/after the 8th sets it from this run (no file, last month's, or an unreadable one)
    for p in (None, prev("2027-01", False), os.path.join(tempfile.mkdtemp(), "missing.json")):
        r = run(today="2027-02-08", previous=p)
        assert (r["monthly_month"], r["monthly_action_needed"]) == ("2027-02", True)
    # a later push run in the same month carries it over, though its own action_needed differs
    r = run(today="2027-02-20", previous=prev("2027-02", False))
    assert r["action_needed"] is True and (r["monthly_month"], r["monthly_action_needed"]) == ("2027-02", False)


# ---------------------------------------------------------------- tag errors, by eye
@test
def tag_errors():
    r = run()
    errs = [e["error"] for e in r["tag_errors"] if e["card"] == "patterns#P5"]
    assert any("N is 3 but 2 ids" in e for e in errs)
    assert any("utah-2099-01-01" in e and "no such" in e for e in errs)
    assert any("utah-2026-12-20" in e and "not verified" in e for e in errs)
    assert any("utah-2024-01-10" in e and "both for and against" in e for e in errs)
    assert len(errs) == 4
    # a tag error is not a rule change
    assert not [c for c in r["candidates"] if c.get("card") == "patterns#P5"]


@test
def by_eye_statuses():
    assert rc.status_of("**Status:** working at Alta, prior elsewhere")[2] == "two statuses"
    assert rc.status_of("**Status:** working at Alta")[2] == "a qualifier outside parentheses"
    assert rc.status_of("**Status:** trusted (3 seasons)")[1:] == ("trusted", None)
    assert rc.status_of("**Status:** prior (trial; Aybars signed off Dec 14 2026;\nreweigh Jan 3)  **Evidence:** x")[1:] == ("prior", None)
    assert rc.status_of("**Status:** working  **Evidence:** `[case:1 a-2020-01-01]`")[1:] == ("working", None)
    assert rc.status_of("**Status:** maybe")[2] == "no ladder word in the status"
    r = run()
    assert [x["card"] for x in r["by_eye"]] == ["model-trust#utah/card-a", "patterns#P8"]
    assert not [c for c in r["candidates"] + r["tried_not_passing"] if c.get("card") == "model-trust#utah/card-a"]


# ---------------------------------------------------------------- backtest, season by season
def season_rows(seasons, pooled_sd=30, met="yes"):
    rows = [{"cell": "c", "season": s, "site_days": str(sd), "blocks": str(b), "sign": str(sign),
             "nbm_patch_unchanged": nbm} for s, sd, b, sign, nbm in seasons]
    rows.append({"cell": "c", "season": "pooled", "site_days": str(pooled_sd), "blocks": "9", "sign": "1",
                 "pooled_met": met, "nbm_patch_unchanged": ""})
    return rows


OK3 = [("2022-23", 10, 3, 1, ""), ("2023-24", 10, 3, 1, ""), ("2024-25", 10, 3, 1, "")]


@test
def season_counts_at_10_site_days_and_3_blocks():
    assert rc.cell_test(season_rows(OK3))[0]
    assert not rc.cell_test(season_rows([("2022-23", 9, 3, 1, "")] + OK3[1:]))[0]
    assert not rc.cell_test(season_rows([("2022-23", 10, 2, 1, "")] + OK3[1:]))[0]
    assert "needs 1 more season" in rc.cell_test(season_rows(OK3[:2]))[1]


@test
def pooled_needs_20_site_days_and_its_own_test():
    assert rc.cell_test(season_rows(OK3, pooled_sd=20))[0]
    assert not rc.cell_test(season_rows(OK3, pooled_sd=19))[0]
    assert not rc.cell_test(season_rows(OK3, met="no"))[0]


@test
def seasons_against():
    neg = lambda n, k: [(f"20{10 + i}-{11 + i}", 10, 3, -1 if i < k else 1, "") for i in range(n)]
    assert not rc.cell_test(season_rows(neg(3, 1)))[0]       # 3 counting: none may point the other way
    assert not rc.cell_test(season_rows(neg(4, 1)))[0]       # 4 counting: none
    assert rc.cell_test(season_rows(neg(5, 1)))[0]           # 5+ counting: at most one
    assert not rc.cell_test(season_rows(neg(5, 2)))[0]
    assert rc.cell_test(season_rows(neg(4, 0)))[0]


@test
def nbm_seasons_before_2022_23():
    pre = [("2021-22", 10, 3, 1, "no"), ("2022-23", 10, 3, 1, "no"), ("2023-24", 10, 3, 1, "no")]
    assert not rc.cell_test(season_rows(pre))[0]                       # 2021-22 does not count
    assert rc.cell_test(season_rows([("2021-22", 10, 3, 1, "yes")] + pre[1:]))[0]   # patch shown not to matter
    assert rc.cell_test(season_rows([("2021-22", 10, 3, 1, "")] + pre[1:]))[0]      # not an NBM cell


@test
def event_cells_refused():
    rows = season_rows(OK3)
    rows[0]["unit"] = "events"
    ok, why, _ = rc.cell_test(rows)
    assert not ok and why.startswith("refused")
    r = run(cells=os.path.join(FIX, "cells.csv"))
    c = [x for x in r["backtest"]["cells"] if x["cell"] == "cellC"][0]
    assert not c["passes"] and c["why"].startswith("refused")
    assert not cand(r, "new-card:cellC")


@test
def uncited_passing_cell_is_a_new_card_at_most_working():
    r = run(cells=os.path.join(FIX, "cells.csv"))
    c = cand(r, "new-card:cellB")
    assert c and c[0]["to"] == "working"
    assert not cand(r, "new-card:cellA")      # cited by Card C
    assert "No cells.csv yet" in run()["_md"]


@test
def live_recheck_at_20_rows():
    sc = os.path.join(FIX, "scorecard_slices.md")
    r = run(cells=os.path.join(FIX, "cells.csv"), scorecard=sc)
    assert cand(r, "drop-to-description:model-trust#utah/card-c#cellA")
    d = tempfile.mkdtemp()
    sc19 = os.path.join(d, "scorecard.md")
    open(sc19, "w", encoding="utf-8").write(open(sc, encoding="utf-8").read().replace('6"+ | 20 |', '6"+ | 19 |'))
    r = run(cells=os.path.join(FIX, "cells.csv"), scorecard=sc19)
    assert not cand(r, "drop-to-description:model-trust#utah/card-c#cellA")
    assert "19 rows (recheck at 20)" in r["_md"]


# ---------------------------------------------------------------- slices and replay
@test
def slices_first_reading_and_absent_table():
    r = run(scorecard=os.path.join(FIX, "scorecard_slices.md"))
    assert r["slices"]["first_reading_due"] == ['Snow: forecast or reported 1"+']
    r = run(scorecard=os.path.join(FIX, "scorecard_noslices.md"))
    assert r["slices"]["table"].startswith("absent") and "PR 51 not merged" in r["_md"]
    assert "Scorecard not there yet" in run()["_md"]


@test
def replay_counted_never_a_candidate():
    r = run(replay=os.path.join(FIX, "replay"))
    assert r["replay"]["count"] == 1 and not [c for c in r["candidates"] if "replay" in c["key"]]


# ---------------------------------------------------------------- lesson queue
@test
def case_lessons_queue_and_unresolved():
    q = run()["lesson_queue"]
    got = {(x["case"], x["card"]) for x in q["case_lessons"]}
    assert got == {("jackson-2021-01-10", "patterns#P2"), ("jackson-2021-01-10", "model-trust#utah/card-b")}
    assert [x["anchor"] for x in q["unresolved_anchors"]] == ["model-trust#No such card"]
    assert [x["target"] for x in q["file_targets"]] == ["forecasters/someone"]


@test
def live_lessons_markers_and_60_days():
    r = run(today="2026-12-02")          # storm ended 2026-10-03: 60 days, not over
    items = r["lesson_queue"]["live_lessons_open"]
    assert [x["item"][:5] for x in items if x["log"] == "utah-2026-10-01"] == ["P1 +1", "Card "]
    assert len(r["lesson_queue"]["live_lessons_closed"]) == 2      # [filed: …] and [no change: a; b] kept whole
    assert r["top"]["lessons_open_over_60_days"] == []
    r = run(today="2026-12-03")
    assert len(r["top"]["lessons_open_over_60_days"]) == 2 and "OPEN 61 days" in r["_md"]
    # an unverified log's lessons are not read
    assert not [x for x in items if x["log"] == "utah-2026-12-20"]


@test
def later_checks_due_by_date_or_three_logs():
    r = run(today="2026-12-17")
    due = {x["card"] for x in r["top"]["later_checks_due"]}
    assert due == {"P1 — Promote me"}
    m = copy_main()
    for n in (2, 3):
        shutil.copy(os.path.join(m, "live", "utah-2026-12-01.md"), os.path.join(m, "live", f"utah-2026-12-0{n}.md"))
    r = run(main=m, today="2026-12-17")
    b = [x for x in r["later_checks"] if x["card"] == "Card B"][0]
    assert b["due"] and [l["total"] for l in b["logs"]] == ["hit", "hit", "hit"]


# ---------------------------------------------------------------- declined, size limits
@test
def declined_fingerprint_skip_and_unskip():
    m = copy_main()
    with open(os.path.join(m, "DECISIONS.md"), "a", encoding="utf-8") as f:
        f.write("- P1 promotion declined: too few storms. rules-declined: promote:patterns#P1 @ for4-against0-seasons3\n")
    r = run(main=m)
    assert not cand(r, "promote:patterns#P1") and [x["key"] for x in r["declined_skipped"]] == ["promote:patterns#P1"]
    edit(os.path.join(m, "playbook", "patterns.md"), "[case:4 utah-2019-01-10, utah-2020-01-10, utah-2021-01-10, jackson-2021-01-10]",
         "[case:5 utah-2019-01-10, utah-2020-01-10, utah-2021-01-10, jackson-2021-01-10, utah-2023-01-10]")
    r = run(main=m)
    c = cand(r, "promote:patterns#P1")
    assert c and c[0]["fingerprint"] == "for5-against0-seasons4" and "declined before" in c[0]["note"]
    assert r["declined_skipped"] == []


@test
def size_limits():
    r = run()
    what = {x["what"]: x["lines"] for x in r["size_limits"]}
    assert what == {'playbook/patterns.md "P6 — Long card"': 16}
    m = copy_main()
    edit(os.path.join(m, "playbook", "patterns.md"), "14\n15\n", "14\n")                       # 15 lines: within
    edit(os.path.join(m, "playbook", "model-trust.md"), "**Reviewed:** 2026-12-01", "\nline 4\nline 5")  # Card B: 5 lines
    with open(os.path.join(m, "playbook", "decide.md"), "a", encoding="utf-8") as f:
        f.write("x\n" * 60)                                                                     # 61 lines
    with open(os.path.join(m, "playbook", "big.md"), "w", encoding="utf-8") as f:
        f.write("x\n" * 301)
    what = {x["what"]: x["lines"] for x in run(main=m)["size_limits"]}
    assert what == {'playbook/model-trust.md "Card B (Utah)"': 5, "playbook/decide.md (one page)": 61, "playbook/big.md": 301}


@test
def outputs_name_commits_and_keys():
    r = run()
    assert set(r["read"]) == {"main", "scorecard", "cells", "replay"} and "Read at:" in r["_md"]
    assert all(c.get("key") and c.get("fingerprint") for c in r["candidates"])
    keys = [c["key"] for c in r["candidates"]]
    assert len(keys) == len(set(keys))


@test
def real_repo_tree_exits_0():
    out = tempfile.mkdtemp()
    p = subprocess.run([sys.executable, os.path.join(HERE, "rules_check.py"), "--main", REPO, "--out", out, "--offline",
                        "--scorecard", os.path.join(out, "absent.md"), "--cells", os.path.join(out, "absent.csv")],
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    r = json.load(open(os.path.join(out, "candidates.json"), encoding="utf-8"))
    # the Little Cottonwood card earns trusted (8 for, 1 against): no candidate for it
    assert not [c for c in r["candidates"] if "cold-nw-flow-little-cottonwood" in (c.get("card") or "")]
    # "Warm SW flow / AR (Wasatch)": working, for 4, against 1 -> no demote now (an against does not demote)
    assert not [c for c in r["candidates"] if c.get("card") == "model-trust#wasatch/warm-sw-flow-ar"]
    # P4's case tags sit in its Note, not Evidence: by eye, not a promote
    assert [x for x in r["by_eye"] if x["card"] == "patterns#P4" and "Evidence" in x["why"]]
    assert not [c for c in r["candidates"] if c.get("card") == "patterns#P4"]
    assert isinstance(r["action_needed"], bool) and r["moved_the_call"]["months"]


if __name__ == "__main__":
    failed = []
    for t in TESTS:
        try:
            t()
        except AssertionError as e:
            failed.append(t.__name__)
            print(f"FAIL {t.__name__}: {e}")
    if failed:
        print(f"rules_check: {len(failed)} of {len(TESTS)} tests failed")
        sys.exit(1)
    print(f"rules_check: all {len(TESTS)} tests passed")
