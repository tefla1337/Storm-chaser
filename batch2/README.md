# Blind replay, batch 2 inputs (research/PLAN.md §7 "Batch 2")

Written by `pipeline/replay.py` before any batch 2 forecast was made; the formula was frozen first (`formula/`, 90379ed).

- `eligible.csv`, `eligible_counts.csv`: committed on their own (29d0638) before the draw.
- `picks.csv`, `strata_shares.csv`: the draw (64da468), seed 20261220, B01..B60; a rerun was byte-identical.
- `packets/<id>.md`, `.json`: the forecaster's packet (replay-v2); `packets/<id>.block.json`: §8's machine-readable
  block for `formula-rows`, never given to the forecaster. `manifest.json`: sha256 of all three per packet and what
  each lacks. Built at main ff8cb02 (PR 82's year-range scrub), on Windows with UTF-8 and LF forced for text files
  (no pipeline code changed), so the bytes match a Linux build; a rebuild from the same cache was byte-identical.
  No packet holds a year (`replay.leaks`).
Forecasters get only their packet, the playbook copy and `replay.py cases` output; never this branch.

## Forecasts (frozen before any leak session, formula row or score)
`forecasts.csv`: 60 replays, 320 rows, the forecaster's rows as written plus `method` (`pb-33247b4+claude-fable-5-2`:
playbook and cases copied from main 33247b4) and `inputs` (`replay-v2`). `forecasts/<id>-brief.md` and
`<id>-files_read.txt` are each session's own files. Run Dec 20 2026 (UTC evening) in a cloud container, one fresh
claude-fable-5-2 session per replay, brief `briefs/FORECASTER.txt` with FOLDER and ID filled in and nothing added.
Each folder held only the packet's `.md` and `.json`, `playbook/` and the `replay.py cases` copy; manifest sha256 was
checked first (all 180 files match). No `private/` file, no research-data checkout and no SNOTEL or stakes cache was on
the machine. Every files_read list stays inside its own folder (plus its brief file).
Things a reader should know: (1) a clone of main and a checkout of this branch (other packets, `formula/`, batch 1
scores) were on the same disk outside the session folders, whose parent paths were random; no session lists a read
there. (2) B52's session was cut by a usage limit after it had written all three files and before its final message;
its files are kept as written (its brief is 318 words, over the 300 asked) and it was not rerun. (3) Several sessions
report that the harness saved a truncated tool output under /root/.claude (their own packet or playbook text); none
opened it. (4) Briefs name playbook case ids, which carry years; rows carry none.

## Leak check (after the forecasts were frozen at 0dc4344, before any formula row or score)
`leak.csv`: the filled form, one row per replay, in `leak-form`'s columns; `leak/<id>.csv` is each session's own file.
60 separate claude-fable-5-2 sessions, Dec 21 2026 (UTC), brief `briefs/LEAK.txt` with PACKET and OUTFILE filled in
and nothing added; each session's folder held only its packet's `.md`. `replay.read_leak2` joins all 60. Form counts
(no outcome read): recall = character 40, nothing 20, amount 0; season guess equals the replay's season on 58.
Clues the sessions named that the scrub did not remove (for the next packet build, not acted on here): "Feb 29" left
in a SNOTEL table (B17, B54) and a 700 hPa table (B51) of packets whose D-2..D+7 holds no Feb 29; an unmasked "Sun"
(B08); holiday names and product names ("Cold Weather Advisory", "Key Messages" format, ECMWF AIFS, RRFS).
