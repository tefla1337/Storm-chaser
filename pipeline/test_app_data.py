"""Tests for app_data.py and the page's scripts: python3 pipeline/test_app_data.py   (no network)"""
import contextlib
import datetime as dt
import io
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_data as ad  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
NOW = dt.datetime(2026, 12, 22, 15, tzinfo=dt.timezone.utc)
BRIEF = """# Dec 22

**Lead line one.
Still the lead.** Not bold.

## The big picture
Trough.

## Colorado: Tue
Morning words.

## Jackson
Cold.

---
_footer_

## Afternoon update (5:17 pm)
**Winter Park holds.**
- **Colorado, Tue:**
  - Winter Park 9"
    more
  - Copper 6"
- **Utah (verification only):** Alta held.
- **Jackson, Fri:** up.
"""


class NoGit:
    def newest(self, *a, **k):
        raise OSError("no branch")

    ls = read = newest


def temp_main(**files):
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "live" / "briefs").mkdir(parents=True)
    for name, text in files.items():
        (d / "live" / (name + ".csv")).write_text(text, encoding="utf-8")
    return d


def test_brief_is_split_at_its_own_headings():
    d = temp_main()
    (d / "live/briefs/2026-12-21.md").write_text("old", encoding="utf-8")
    (d / "live/briefs/2026-12-22.md").write_text(BRIEF, encoding="utf-8")
    b = ad.brief(d)
    assert (b["day"], b["issued"]) == ("2026-12-22", None)
    assert (b["lead"], b["pmLead"], b["picture"]) == ("**Lead line one. Still the lead.**", "**Winter Park holds.**", "Trough.")
    co = b["regions"]["colorado"]
    assert co["am"] == "Morning words." and "footer" not in b["regions"]["wyoming"]["am"]
    assert co["pm"] == '**Colorado, Tue:**\n- Winter Park 9"\n  more\n- Copper 6"'
    assert b["regions"]["utah"] == {"am": "", "pm": "**Utah (verification only):** Alta held."}


def test_newest_decision_per_window_and_none_past():
    head = "issued,time,writer,region,kind,tier,call,site,alt_sites,ski_from,ski_to,best_day,conf\n"
    d = temp_main(decisions="# note\n" + head
                  + "2026-12-20,am,x,Colorado,call,3,WATCH,CABTP,,2026-12-22,2026-12-22,,low\n"
                  + "2026-12-21,am,x,Colorado,call,3,GO,CABTP,SMASS STORM,2026-12-22,2026-12-22,2026-12-22,medium\n"
                  + "2026-12-19,am,x,Jackson,call,2,GO,JHRV,,2026-12-20,2026-12-21,,low\n"
                  + "2026-12-21,am,x,Jackson,skied,2,GO,JHRV,,2026-12-25,2026-12-26,,low\n")
    got = ad.decisions(d, NOW.date())
    assert list(got) == ["colorado"] and len(got["colorado"]) == 1
    assert got["colorado"][0]["call"] == "GO" and got["colorado"][0]["alt"] == ["SMASS", "STORM"]


def test_experts_keep_the_newest_post_of_48_hours():
    head = "read_utc,issued_utc,author,region,url,summary\n"
    d = temp_main(experts=head
                  + "2026-12-19T00:00Z,2026-12-19T00:00Z,Old,utah,https://a,too old\n"
                  + "2026-12-21T17:00Z,2026-12-21T12:00Z,Evan,utah,https://b,first\n"
                  + "2026-12-22T14:00Z,2026-12-22T12:00Z,Evan,utah,https://c,second\n"
                  + "2026-12-22T14:00Z,2026-12-22T12:00Z,Evan,utah,https://c,same post\n"
                  + "2026-12-22T16:00Z,,Evan,utah,https://d,after now\n"
                  + "2026-12-22T14:00Z,,WPC,national,https://e,big\n")
    got = ad.experts(d, NOW)
    assert [(x["who"], x["says"]) for x in got["utah"]] == [("Evan", ["second", "same post"])]
    assert got["big"][0]["exact"] is False and got["big"][0]["posted"] == "2026-12-22T14:00Z"


def test_a_morning_with_a_missing_end_is_left_out():
    t = [ad.iso(dt.datetime(2026, 12, 22, 0, tzinfo=ad.UTC) + dt.timedelta(hours=12 * k)) for k in range(8)]
    j = {"times": t, "gefs": [0, 1, 2, 4.04, 5, None, 7, 8], "ecmwf": [0, 1, 1, 1, 1, 0.9]}
    assert ad.fam_mornings(j) == {"2026-12-23": {"gefs": 3.0, "ecmwf": 0}, "2026-12-24": {"ecmwf": 0}}


def test_missing_models_are_named_and_the_real_log_still_reads():
    data = ad.build(ROOT, NoGit(), dt.datetime.now(ad.UTC), pathlib.Path(tempfile.mkdtemp()))
    named = [p["what"] for p in data["problems"]]
    assert not set(named) & set(ad.OURS), named
    assert {"rarity", "NBM by resort", "NWS grid", "Ensembles", "snow map, Utah"} <= set(named)
    assert data["brief"]["lead"] and data["brief"]["picture"] and all(s["fell"]["stake"] and s["mornings"] == [] for s in data["sites"].values())
    json.dumps(data)


def test_no_page_without_our_own_files():
    out = pathlib.Path(tempfile.mkdtemp())
    (out / "app.json").write_text("last good")
    real, ad.Git = ad.Git, NoGit
    try:
        with contextlib.redirect_stderr(io.StringIO()) as err:
            assert ad.main(["--out", str(out), "--main", str(temp_main())]) == 1
    finally:
        ad.Git = real
    assert "::error::brief" in err.getvalue() and (out / "app.json").read_text() == "last good"


def test_page_scripts_parse_and_generated_data_stays_out_of_main():
    if shutil.which("node"):
        for f in ("app.js", "maps.js"):
            subprocess.run(["node", "--check", str(ROOT / "app" / f)], check=True)
    if (ROOT / ".git").exists():
        assert not subprocess.run(["git", "-C", str(ROOT), "ls-files", "app/data"], capture_output=True, text=True).stdout


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
