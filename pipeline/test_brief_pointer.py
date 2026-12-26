#!/usr/bin/env python3
"""Tests for the standing notes in live/briefs/ (brief_pointer.py) and for the rule that no script takes one for a brief (rules_check.brief_files).
Run: python3 pipeline/test_brief_pointer.py   (no network, no pytest)"""
import datetime as dt
import pathlib
import re
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app_data as ad  # noqa: E402
import brief_pointer as bp  # noqa: E402
import preflight as pf  # noqa: E402
import rules_check as rc  # noqa: E402
from scan_text import scan_text  # noqa: E402

DAY = HERE / "fixtures" / "day"     # live/ as saved on Dec 23 2026 (test_preflight.py)


def test_the_note_answers_the_prompt():
    assert "Afternoon look: yes" in bp.TEXT and "pipeline/SCAN.md" in bp.TEXT and "\n## " not in bp.TEXT
    scan = scan_text()
    assert "\n## The afternoon update" in scan and "\n**Morning** (" in scan, "the note sends the run to these two by name"
    assert not re.search(r"\b(GO|WATCH|SKIP)\b|Moved the call", bp.TEXT)


def test_every_day_of_the_range_and_nothing_before_it():
    with tempfile.TemporaryDirectory() as t:
        (pathlib.Path(t) / "live/briefs").mkdir(parents=True)
        assert len(bp.problems(t)) == 1 and "missing, the first 2026-12-26.md" in bp.problems(t)[0]
        bp.write(t)
        names = sorted(p.name for p in pathlib.Path(t).glob("live/briefs/*"))
        assert (names[0], names[-1], len(names)) == ("2026-12-26.md", "2027-05-31.md", 157) and bp.problems(t) == []
        assert rc.NO_BRIEF_FROM <= f"{bp.FIRST}" and rc.brief_files(t) == [], "no note is a brief"
        p = bp.paths(t)[3]
        p.write_bytes(bp.TEXT.replace("\n", "\r\n").encode())
        assert bp.problems(t) == [], "a Windows checkout"
        p.write_text(bp.TEXT + "\n## Afternoon update\nx\n", encoding="utf-8")
        assert len(bp.problems(t)) == 1 and p.name in bp.problems(t)[0]


def test_no_reader_changes_when_the_notes_are_there():
    now = dt.datetime(2026, 12, 27, 18, tzinfo=dt.timezone.utc)
    with tempfile.TemporaryDirectory() as t:
        main = pathlib.Path(t) / "main"
        shutil.copytree(DAY, main)

        def read():
            return (ad.brief(main), ad.written_day(main, now.date()), pf.brief_done(main), pf.radar(main), rc.moved_the_call(str(main), dt.date(2026, 12, 29)),
                    ad.build(main, pf.NoBranches(), now, pathlib.Path(t), online=False), ad.su.snapshot(main, now, None))
        before = read()
        assert before[0]["day"] == "2026-12-23"
        bp.write(main)
        assert read() == before
        with bp.paths(main)[1].open("a", encoding="utf-8") as fh:
            fh.write("\n## Afternoon update\n**Lead.**\n\nMoved the call: NBM.\n")
        assert read() == before, "nor when a run wrote in one"


def test_no_script_lists_the_folder_for_itself():
    """A new reader must ask rules_check.brief_files()."""
    for p in sorted(HERE.glob("*.py")):
        if not p.name.startswith("test_") and p.name != "rules_check.py":
            text = p.read_text(encoding="utf-8")
            assert not re.search(r"briefs[^\n]*\?\?\.md|briefs[^\n]*glob\([^\n)]*\.md|listdir\([^\n]*briefs", text), p.name


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
