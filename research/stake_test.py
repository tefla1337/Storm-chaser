#!/usr/bin/env python3
"""Can Claude read a resort's snow stake off its webcam well enough for the 3:40 am check? (Aybars, Dec 23 2026: "You could view the ski
areas snow stake and estimate visually".) RULE FIXED Dec 23 2026, committed before any frame of a blind morning, or any report, was opened.

Cams     Snowmass and Aspen Highlands (Cloud Nine), from the player's daily one-frame-a-minute video. Read only: frames go to a scratch folder and are
         deleted; no image is committed or kept.
Mornings every one with a report in live/reported.csv when this was written: Dec 12 to 23 2026, 12 per cam, snowy and dry alike. NOT BLIND, listed apart
         and never counted: Dec 12, 16, 22, 23 (seen while scouting the cams). So at most 8 blind mornings per cam.
Frames   3:40 am (the one judged); the evening before about 4:30 pm, after the wipe, for what the board starts from. For description only: about 5:00 am.
         A missing minute: the nearest frame within 20 minutes, else unreadable.
Reading  the snow surface against the stake's own printed numbers, where it meets the stake: most likely to 0.5", with a low and a high. If the board
         was not at 0 after the wipe, the difference. Dark, iced over, out of view, or numbers that can't be made out: unreadable, no guess.
         All readings are written in READ below and committed before live/reported.csv is opened; none is changed after.
Scale    learned on the Dec 21 and 22 frames, which do not count, and fixed before a blind one was opened: the board marked 24 HOUR TOTAL; the top edge of
         each numbered bar is its number (that puts the empty board at 0); read the level of the top of the snow in its middle, not a peak at the back or
         the rounded front corners. In the 1920x1080 frame 0" is at row 978 at Snowmass and 925 at Highlands, and an inch is 27.4 rows. The blind frames
         are cropped to the board with lines every 2" from those numbers, and shuffled, so the date is not known while reading.
Report   snow_24h, kind reported, last row of the morning. It differs from the cam in ways that are not reading errors: whether it is 24 h or since 4 pm
         is unconfirmed (snow before 4 pm was wiped off the board); it is posted after 7 am, so it can hold snow that fell after 3:40; and the Highlands
         number comes from Northwoods in the Bowl, not Cloud Nine, so that cam is judged by itself. None of this is corrected for: the question is
         whether the 3:40 reading says what the report will.
Right    within 1" of the report when it is under 5"; within 20% of it (never tighter than 1") from 5" up.
Verdict  per cam, on blind readable mornings only:
           FAIL  fewer than 80% right, over all mornings or over the snowy ones (report 1"+);
           THIN  80% or more on both, but fewer than 10 readable, or fewer than 3 snowy ones;
           PASS  otherwise. With at most 8 blind mornings a cam cannot PASS alone; both together (16) can, if neither is a FAIL by itself.
         Unreadable mornings are counted apart; more than a third unreadable is said beside the verdict.
Use      PASS: a range in the message. THIN: the same, called experimental. FAIL: only a link to the cam.
Fallback if fewer than 3 snowy blind mornings are readable: the 3:40 reading beside the resort's own hourly sensor ("New Snow" since 4 pm, branch obs,
         aspen/, from Dec 16; Mid Alt for Snowmass, N.Woods for Highlands), same marks. Description only: it cannot lift THIN to PASS.

RESULT (Dec 23 2026; everything above was written before it). Snowmass THIN: 6 of 6 right, but all six were dry. Highlands FAIL: 5 of 6; its one snowy
morning, Dec 15, was read 0 and reported 3 (in the Bowl). Both together FAIL. Dec 12 to 14 have no `reported` row (kind history), so they are not counted.
Not blind, not counted (read, report): Snowmass Dec 16 1, 2; Dec 22 6, 7; Dec 23 0.5, 1. Highlands 1, 3; 6.5, 8; 0, 1.
Fallback, "New Snow" 4 pm to 4 am: Dec 17 to 21 0 to 0.1" at both, read 0. Dec 22: Mid Alt 5.4, read 6; N.Woods 6.3, read 6.5. Dec 23: 0.4 and 0.2, read 0.5 and 0.
So the picture can be read; whether it says what the REPORT will is not shown, and on all six not-blind mornings with a report the reading was the lower one.
Departures: the player's robots.txt names ClaudeBot, Claude-Web and anthropic-ai as not allowed. That was read only after the frames, so none was
fetched since, and don't rerun this on that site without its owner's yes. All frames were deleted.
"""
import csv
import pathlib
import sys

NOT_BLIND = ("2026-12-12", "2026-12-16", "2026-12-22", "2026-12-23")
# (cam, morning): (low, most likely, high) at 3:40 am, inches. Written before live/reported.csv was opened; the blind ones before their dates were known.
READ = {
    ("snowmass", "2026-12-12"): (6.5, 7.5, 8.5),
    ("snowmass", "2026-12-13"): (0, 0, 0.5),
    ("snowmass", "2026-12-14"): (0, 0, 0.5),
    ("snowmass", "2026-12-15"): (0, 0, 0.5),
    ("snowmass", "2026-12-16"): (0.5, 1, 1.5),
    ("snowmass", "2026-12-17"): (0, 0, 0),
    ("snowmass", "2026-12-18"): (0, 0, 0),
    ("snowmass", "2026-12-19"): (0, 0, 0),
    ("snowmass", "2026-12-20"): (0, 0, 0),
    ("snowmass", "2026-12-21"): (0, 0, 0),
    ("snowmass", "2026-12-22"): (5, 6, 6.5),
    ("snowmass", "2026-12-23"): (0, 0.5, 0.5),
    ("aspenhighlands", "2026-12-12"): (4, 4.5, 5.5),
    ("aspenhighlands", "2026-12-13"): (0.5, 1, 1.5),
    ("aspenhighlands", "2026-12-14"): (0, 0, 0.5),
    ("aspenhighlands", "2026-12-15"): (0, 0, 0.5),
    ("aspenhighlands", "2026-12-16"): (0.5, 1, 1.5),
    ("aspenhighlands", "2026-12-17"): (0, 0, 0),
    ("aspenhighlands", "2026-12-18"): (0, 0, 0),
    ("aspenhighlands", "2026-12-19"): (0, 0, 0),
    ("aspenhighlands", "2026-12-20"): (0, 0, 0),
    ("aspenhighlands", "2026-12-21"): (0, 0, 0),
    ("aspenhighlands", "2026-12-22"): (5.5, 6.5, 7),
    ("aspenhighlands", "2026-12-23"): (0, 0, 0.5),
}


def right(read, report):
    return abs(read - report) <= (1 if report < 5 else max(1, 0.2 * report))


def verdict(pairs):
    """pairs: [(read, report)] of blind, readable mornings."""
    snowy = [p for p in pairs if p[1] >= 1]
    if any(x and sum(right(*p) for p in x) / len(x) < 0.8 for x in (pairs, snowy)):
        return "FAIL"
    return "THIN" if len(pairs) < 10 or len(snowy) < 3 else "PASS"


def main():
    path = pathlib.Path(__file__).resolve().parent.parent / "live" / "reported.csv"
    rows = csv.DictReader(x for x in path.read_text(encoding="utf-8").splitlines() if not x.startswith("#"))
    rep = {(r["resort"], r["morning"]): float(r["snow_24h"]) for r in rows if r["kind"] == "reported" and r["snow_24h"]}
    blind = {}
    for (cam, day), (low, best, high) in READ.items():
        got = rep.get((cam, day))
        seen = day in NOT_BLIND
        if got is not None and not seen:
            blind.setdefault(cam, []).append((best, got))
        print(f"{cam:15} {day}  read {low}-{high}, {best}  report {got}  {'' if got is None else 'right' if right(best, got) else 'WRONG'}{'  (not blind)' if seen else ''}")
    for cam, p in blind.items():
        print(cam, verdict(p), f"{sum(right(*x) for x in p)} of {len(p)}")
    both = sum(blind.values(), [])
    each = [verdict(p) for p in blind.values()]
    print("both", "FAIL" if "FAIL" in each else verdict(both), f"{sum(right(*x) for x in both)} of {len(both)}, snowy {sum(x[1] >= 1 for x in both)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
