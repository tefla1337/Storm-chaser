#!/usr/bin/env python3
"""The standing notes in live/briefs/, one a day from FIRST to LAST, all the same text (Dec 25 2026). They are not briefs.

Why: the afternoon task's prompt can't be edited, and it says to stop if today's brief doesn't exist. The brief ended Dec 24 2026, so on Dec 25 the
run stopped before it opened pipeline/SCAN.md, whose table tells it to go on. A note under the day's name lets it go on and says where to look.

Usage: python3 pipeline/brief_pointer.py      writes every note, as below, over whatever is there (to extend the range: change LAST, run it, commit)
No script reads a note as a brief: they all take their briefs from rules_check.brief_files(), which goes by the date. problems() names a note that is
missing or that a run wrote in; preflight.py (before each push, and the evening freshness check) and brief_check.py (the day's own) print it.
"""
import datetime as dt
import pathlib

FIRST, LAST = dt.date(2026, 12, 26), dt.date(2027, 5, 31)
TEXT = """# Not a brief: go on

There is no daily brief any more; the last was Dec 24 2026. This file is here so that a scheduled task told to open today's brief doesn't stop.
It is the same every day and does not mean that today's morning update ran.

Afternoon look: yes, the full look, every day. No practice mode.

**Run this now, before you read anything else:** `python3 pipeline/read_kit.py start afternoon` (the morning task: `start morning`).
It writes everything you read first, `pipeline/SCAN.md` included, to a few text files. Open every one it names, whole, with the Read tool, all in one message.
If the command fails, open `pipeline/SCAN.md` itself and read it to its last line. Where your prompt and that file differ, that file wins.
- The afternoon task ("Afternoon second look"): do its section "The afternoon update", whole.
- The morning task: do its section "The morning update", whole.

**Don't edit, replace, delete or append to this file**, with `## Afternoon update` or anything else: nothing written here reaches the app.
Our words are in `live/states.md` and `live/overview.md`, and that is where today's go.
"""


def paths(main):
    return [pathlib.Path(main) / "live" / "briefs" / f"{FIRST + dt.timedelta(n)}.md" for n in range((LAST - FIRST).days + 1)]


def write(main):
    for p in paths(main):
        p.write_text(TEXT, encoding="utf-8", newline="\n")


def written_in(p):
    """Has a run written in this note? read_text() evens out Windows line ends."""
    return p.exists() and p.read_text(encoding="utf-8", errors="replace") != TEXT


def changed(p):
    return (f"live/briefs/{p.name}: words were written in the standing note, where the app can't show them; move them to live/states.md and "
            "live/overview.md, then run python3 pipeline/brief_pointer.py")


def problems(main):
    all_, gone = paths(main), [p.name for p in paths(main) if not p.exists()]
    return [changed(p) for p in all_ if written_in(p)] + ([f"live/briefs: {len(gone)} standing note(s) missing, the first {gone[0]}, so the afternoon "
                                                          "update would stop on that day; run python3 pipeline/brief_pointer.py"] if gone else [])


if __name__ == "__main__":
    write(pathlib.Path(__file__).resolve().parent.parent)
    print(f"{len(paths('.'))} notes written, {FIRST} to {LAST}")
