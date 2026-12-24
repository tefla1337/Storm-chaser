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
"""
