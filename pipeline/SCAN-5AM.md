# The 5 am check

A short scheduled run on Aybars's PC at 5:07 MT, every day; it does nothing unless a GO or WATCH covers today. The two written updates: `pipeline/SCAN.md`. Reasons and the evidence behind the times: `pipeline/SCAN-NOTES.md`, "5 am check" (not part of the run's read).

## Gate, before anything else
Started after 6:30 am (a late catch-up by the app): stop, `5 am check started too late.` Otherwise, for each region, find the newest `call` row in `live/decisions.csv` (by `issued`, then `time`) whose `ski_from`..`ski_to` holds today; a newer `Decision log row:` line in the [project memory](SCAN.md#always) counts as one (the 10 am update copies it). None of them GO or WATCH: stop. No other read, no commit; the final message is `No check today.` and nothing more.

## Steps
Done by about 5:20, for the resorts that row names (`site`, `alt_sites`). **For Colorado also Copper, Winter Park and A-Basin, named or not:** they share the drive, and the better one may be one the evening didn't name.
1. Dispatch `flow` once. Read the region's section of `live/states.md`, `### Next ski day` first.
2. **New snow so far**, from each resort's own page ([snow reports](SCAN.md#resort-snow-reports), [since close](SCAN.md#snow-since-the-lifts-closed), [stakes](SCAN.md#the-named-stakes)). Usually out by 5:10: Copper every day; Snowbird, Steamboat and Winter Park about 3 mornings in 8; A-Basin 1 in 8, most by 5:40; Jackson's stakes: look; Alta, Targhee, Snowmass and Aspen Highlands: no.
   - Check the page's date and time. **Not out: say "not out at 5:12"** with the link, and give the overnight hours from step 3 as the models' forecast, not as snow that fell. Never an older morning's number, never an estimate.
   - Look once more at the end if a missing report could change the pick. Don't wait past 5:20.
   - Copper and Steamboat may print the snow since the close. The others: "since the close: not published".
   - Don't write to `live/reported.csv`: the 10 am update does.
3. **Hours still to come:** `flow` `latest/hours.md`, current ski day: to first chair, to noon, after noon, each model's run and age. The dispatch usually publishes in 2 to 5 minutes; not there yet: use the page that is, with its age.
4. **Avalanche:** `python3 pipeline/avalanche.py <codes>`. Utah's and Bridger-Teton's new forecasts come out around 7 am: if the line is last night's or "unavailable", say so.
5. **Roads:** the official source ([roads](SCAN.md#at-watch-or-higher)), time checked. Unreadable: "route status unavailable", with the link.
6. **Pick:** it stands unless something new outweighs it: a report, a road or lift closure, clearly more open terrain (from the resorts' own pages), or snow timing. Name the thing and its number. A model update alone is not enough. A lift on hold for avalanche work is not a reason ([card](../playbook/chase-rules.md#avalanche-holds-on-a-storm-morning-tier-3)).
7. **Log it, every time the check runs:** one [`call` row](SCAN.md#write-step-3-open-calls-and-the-decision-log) for each region checked, `writer` ending `/5am`, "kept" included (first word of the note: `kept`, `switched` or `cancelled`; a cancelled day is a SKIP). **`ski_from` = `ski_to` = today**, even when the call covers more days: a longer row would stand in the app as the call for the days after. `best_day` is today if it was already, else blank. No snow number: never a forecast, timing or expert row.
8. **Write it in two places.** Change no heading's date, or the app drops the section.
   - `live/states.md`: `### 5 am check (Wed 12/23)`, first under the state, 4 to 8 lines: the pick, whether it changed and why; new snow; hours to come; avalanche; roads.
   - `live/overview.md`: one sentence first under `## Overall (…)`, starting `**Wednesday 5:15 am:**`. It may name the call.
9. `python3 pipeline/save_update.py`, then the [pre-push check](SCAN.md#write-step-7-check-save-then-commit) (its item 4; fix each line it names and run both again; one you can't fix: push all the same). One commit with the row, both word files and the `live/updates/` file it named (`5 am check YYYY-MM-DD`), push; [refused](SCAN.md#late-missed-twice-or-refused). The message is step 8's lines, pick first, and the app's link (`https://tefla1337.github.io/Storm-chaser/`).

## What needs his PC
No step needs a signed-in page: OpenSnow, WeatherBell and Facebook aren't read. Step 2 needs the PC's browser, since the resorts' pages build themselves on screen.

| Without | The check still does | And says |
|---|---|---|
| The browser, or one resort's page | Copper's public feed (`pipeline/obs.json`), steps 3 to 9 | "Couldn't read <resort>'s report at 5:12", with its link. The pick changes only on something it did read |
| Project memory | All of it, on the calls in `live/decisions.csv` | "Calls made in a chat last night may be missing" |
| GitHub (no push) | All of it, as the message | First line: "Not saved to GitHub" |
