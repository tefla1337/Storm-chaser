#!/usr/bin/env python3
"""Score every logged forecast: snow against the resort's own report (the primary score, Dec 14 2026),
and water against SNOTEL (the diagnostic behind it), each against the NBM the forecaster saw at issue time.

Run by .github/workflows/obs.yml after fetch_obs.py. No Claude usage.
Usage: score_forecasts.py <main_checkout> <obs_archive_dir> <flow_checkout_or_empty>

Inputs
  <main>/live/forecasts.csv       one row per site per storm window, appended by the daily brief
                                  (pipeline/SCAN.md, "Forecast log"). Water in inches; window in
                                  calendar days MT (midnight to midnight). SNOTEL's daily water runs
                                  midnight to midnight PST, so the observed day starts and ends 1 h later
                                  than this window in standard time and 2 h later in daylight time
                                  (checked Dec 15 2026; research-data, clocks/CLOCKS.md). Not corrected.
  <main>/live/briefs/<issued>.inputs.json   issue-time record (pipeline/issue_record.py): the issue
                                  instant, the NBM snapshot the brief read, and each site's SNOTEL stations
  <obs>/daily/*.json              SNOTEL snapshots from fetch_obs.py (daily_water, daily_depth)
  <flow>/runs/nbm/*.json          NBM by site per fetch (kept 7 days on the flow branch)

  <main>/live/reported.csv        resort-reported 24 h snow per report morning, appended by the scan
  <main>/pipeline/obs.json        "reports": each site's primary resort and what its number measures

Outputs (into the obs archive, so they ride the obs branch)
  scores/snow_ledger.csv          APPEND-ONLY, like ledger.csv, for the snow score: one row the first time a
                                  forecast's report mornings are all in, a new revision only if a report
                                  is later corrected. Key (Dec 22 2026): issued|site|start|end|source|
                                  snow_from|snow_to. Entries from before have no mornings in the key; they
                                  are read with their own snow_from and snow_to columns, never rewritten.
  scores/nbm_snow_frozen.json     NBM snow for the same report mornings (its ski mornings: 24 h to 6 am MT,
                                  at the NBM's own snow ratio and grid-cell elevation), from the snapshot
                                  named in the issue record, frozen the first time it can be read. Same key as
                                  the snow ledger; an older entry matches on its own from and to.
  scores/scored_snow.csv          latest snow scores.
  scores/*_day*                   the same three snow files for "Single-morning calls" (below), written once such a row exists.
  scores/ledger.csv               APPEND-ONLY. One row the first time a forecast is scored, with the
                                  per-station daily water it used; a new row (revision + 1) only if the
                                  observations or the station set later change. Never pruned, so a
                                  score survives the 30-day snapshot window (audit F-02, Dec 13 2026).
  scores/nbm_frozen.json          NBM baseline per forecast row, frozen the first time it can be computed:
                                  {value, method, snapshot}. method "matched" = the snapshot named in
                                  the issue record, summed over the forecast's calendar
                                  days MT; "shifted" = older snapshots with ski
                                  mornings only (06-06 MT, six hours late); "legacy" = frozen before
                                  Dec 13 2026's change (audit F-08).
  scores/scored.csv               latest scores. A stored match with no confirming issue ID is "unverified".
  latest/scorecard.md             summary: range hit rate, width, interval score, error vs NBM (matched
                                  windows only), bias, by confidence, lead and site; unscorable rows with
                                  the reason; storms that fell with no forecast logged

Scored population: only rows the brief logs (SCAN rule: from Dec 17 2026 every site amount the brief gives;
before that, most likely water >= 0.15" or the site at WATCH, plus from Dec 16 the three home mountains).
Every metric is conditional on that rule (audit F-09). Station set: the stations named in the issue
record, else every station mapped to the site; a day missing at any of them makes the row unscorable,
never a mean of fewer stations (audit F-08). Caveats: SNOTEL sites sit lower and more sheltered than the
resorts; water is the clean measure, depth change is rough (settling). Ski quality and wind are not scored.

Rows that can't be read (Dec 22 2026). One bad row never stops the scorecard and is never dropped without a line:
  - A blank site, an issued, start or end that is not a date, or start after end: listed unscorable, nothing scored.
  - A system or blind row whose water_ml, water_lo or water_hi is blank or not a finite number of 0 or more: no water
    score, ledger entry or frozen NBM water; listed unscorable with the field. Its snow is scored as usual.
  - A snow number logged but no usable snow_ml: listed under "Snow unscorable". No snow field at all: a water-only row.
  - A same-day revision with either fault is listed too, marked, and stays out of the unscorable count.
  - snow_ml fine but the range or mornings not (half a range, low above high, a field that doesn't parse): treated as
    before (shown, not counted, for our rows) and named in the log check at the top of the snow section.

Forecast point (Aybars, Dec 21 2026). The NBM and NWS lanes read Copper, A-Basin and Winter Park at the resort
(`fcst_point` in pipeline/flow.json); until that change they read them at the plume site, 6 to 8 km off. Those are two
series, never one: a stored run names each site's `point` (none = the plume site), and a value whose point is not the
site's fcst_point is at the "old point" (old_point()). No old value is rebuilt or dropped here.
  Gauge check (Aybars, Dec 21 2026: "keep the gauge at least for a parallel verification point"). NBM runs stored since then
    also hold those three sites read at the plume site (`gauge_check`, fetch_nbm.py). NBM WATER beside a row, and the
    Blend rows of the same-day pairing, use that read (the pairing's RRFS and HRRR are read there too); NBM SNOW beside a report always
    uses the resort read. A `gauge_check` that is null or has a gap gives no value: the resort read never stands in. A run
    with no `gauge_check` key is scored on its only read, as before. The point is frozen with the value, and a water cell
    prints these pairs in a third part, "at the plume site (gauge check)". Resort-read water is scored beside it on the
    same station days (source blend-resort, its own ledger keys): "NBM water at two points", a description, no test. The
    plume site is not the nearer point to every gauge (Copper's is nearer the resort), so that table prints the distances.
    Each read is graded only at the gauges near it ("Water by gauge" below).
  NBM beside a row (snow, water, experts, Utah family means): the point is frozen with the value (`point` in
    nbm_frozen.json and nbm_snow_frozen.json, `nbm_point` in utah_fam_ledger.csv). An "NBM" cell compares on the current
    point only; pairs at the old point follow in the same cell, apart, after "at the old NBM point". The newest-10
    tables mark the value.
  nws rows: the point is in the note (nws_rows.py). Old-point rows still count (they are what the
    lane gave that day); their number is printed, they have their own line, and no site line holds both points. "Every
    row" and the slices pool sites, and there both points too.
  Blend water, same-day baseline: `point` in blend_day_ledger.csv is the site code at the plume site, "<site> at <lat>
    <lon>" at a fcst_point (a gauge_check read is at the plume site: the site code). Only plume-site rows enter the pairing: RRFS and HRRR are still read there, and the pairing takes
    the RRFS point's distance to the gauge.

Method and writer (Aybars, Dec 17 2026; definitions and the version log: pipeline/SCAN.md "Method version").
Each forecasts.csv row from Dec 17 2026 carries `method` (m1, m2, ...: the forecasting method version) and
`writer` (<model>/<run>, run one of WRITER_RUNS, with "@HH:MM" from the two-update days on: "Standing forecast"; blind only on source blind). The scorer copies both onto the
water and snow ledgers (appended columns, blank on older rows) and the scored files, and the snow section
prints counted rows by method version (system rows) and by writer (system and blind). A blank label prints as
"before versioning" on a row issued before M1_START and "unlabelled" from it; one that breaks the format as
"<value> (malformed)". A pw_* field that is not a number (labels shifted left by missing empty pw commas) is
named at the top of the snow section, so the slip can't pass as blank labels. Statistics print from VERSION_THIN
rows a group; under that, counts only. A group is a description, never a finding: versions also differ in
season stage and storms.

Same-day revisions (Dec 22 2026). Fixed before any such row could be graded; no real pair was scored to choose it.
  Key: same issued date, site, source, start, end, snow_from and snow_to. One row with a key, the COUNTED row, counts everywhere
    our rows are counted: water, snow, plot water, confidence, lead, site and version tables, slices, storm counts,
    waiting and unscorable, and band_score.py's live grade.
  Which one (Dec 26 2026, before any overnight or morning row existed): the last row whose writer's run is `morning`, if there is one, else the
    first row in the file, as before. So for one window the number graded is made when it was before the overnight update (about 4:35 am) began: about 10 am, after
    the forecasters' posts and the resorts' reports. Not where the morning changed the window: then both rows count ("Limit" below). The lead shifts by the 5 hours between the two at most. A morning update that moved nothing logs no
    row: the overnight row stays the counted one. From STANDING_START the morning's rows end /mid, not /morning, so there it is the first row again
    ("Standing forecast" says what still reads this).
  Why never an afternoon's or a chat's row after it: a revision exists only when something moved, so letting it replace the
    morning row would mix ~24 h and ~12 h leads selectively inside one lead slice.
  Every other row with the key, the overnight one a morning row replaced included, is a "same-day revision": in none of those counts (scored.csv and
    scored_snow.csv mark it same_day_revision; the newest-10 tables say "revision"). A counted row with a missing number is not replaced by
    another: that call simply has no score. Blind rows: the same rule, but no table.
  Shown on their own, system snow rows only: one pair per key, the counted row against the LAST revision logged after it, both with a
    snow range and scored on the same verified report; absolute errors compared (revision closer, counted closer, tie, mean
    change = revision minus counted, below 0 = the revision was closer). An overnight row that a morning one replaced is in no pair. Independent
    storms as in "Slices" below (a pair whose counted row is under 3" both ways is in none). Under SLICE_THIN pairs: pairs and storms only. A description at
    any count, never a finding: the look revises only when something moved, so the pairs are not a sample of all days.
  Expert and model pairs: an expert or model row is paired with our counted row for the day, site and report mornings (the same choice, whatever
    its start and end: "Pairing" below), for the same reason: a morning expert number is not held against an afternoon number of ours
    that saw later data. A definition, set without looking at how any pair scores. Limits, once there are three updates:
    - Where the morning update logged a row, ours and the posts it read are of the same hour, as before. Where it moved nothing, the pair is with our
      overnight number: we had read the post and kept ours, but the forecaster had up to 5 hours more of data. The same for a post first read in the afternoon.
    - `nws` rows are made once a day, by the overnight update, and pair with the same counted row: the morning's where there is one. There up to
      5 hours more of data is on our side. The rule is one for every source; a pair needs a row of ours that counts.
  Not changed, since each takes one row and counts nothing twice: a storm's final call and system_day_calls (the
    night-before pairing) use the LATEST row. One tie-break did change, in the storm's snow final call: of rows issued the
    same day for the same mornings, the later line now wins for every row. Before, only rows sharing a ledger key did
    that; two with other start..end days went to the earlier line. No real row was in that class on Dec 22. A revision
    that is the final call is counted in that line only: its "counted" stays False in scored_snow.csv.
  Water final call (Aybars, Dec 22 2026: DECISIONS.md; no real row had blank water that day): the latest row issued before
    the storm's first day that covers all of it AND has all three water numbers usable ("Rows that can't be read"), so a
    later snow-only row leaves the last water number standing. No such row = no water final call. A usable row whose days
    can't be scored stays the final call: no earlier row steps in. Storms are still grouped on every logged row, so a
    snow-only row with a longer window still leaves the storm without one. The snow final call never needed this: only
    rows with their own snow range and mornings are grouped for it.
  Expert and model rows keep their own rule ("Expert and outside-model rows"): the first scorable row with a key is
    scored, a repeat is listed unscorable. Shadow rows: one per issue day, the first.
  Limit: a revision that also changes the window or the report mornings has a different key and stays a separate,
    counted row, so that storm day still counts twice in our tallies: an afternoon's always did, and a morning's now does too, beside an overnight
    row made before the day's posts and reports.

Standing forecast (Dec 23 2026; DECISIONS.md Dec 23: the app's words, numbers and calls are written each morning and afternoon; from Dec 26 three times a
day: overnight about 5 am MT, morning about 10 am, afternoon about 2 pm; short ones between: "Short updates"). Which of our snow numbers is graded once there is more than one update a day. Off: STANDING_START is None, and nothing here changes a number until it is set. Written, shortened and
revised after review, all before any real row was scored under it. It replaces the evening edition (PR 164), which was never turned on.
  The rule: take a site's report mornings in order. For each one no graded row covers yet, grade the newest row that starts on it and was logged by
    7:00 pm MT the evening before. A graded row covers all its mornings.
    - Kept: no new row means the number was kept, so a missed update needs no rule: the older forecast is graded and its age printed.
    - Dropped: a storm the app stopped showing (left out, merged or moved, with no row for its first morning) is still graded on its old number, and
      flagged: the update saved nearest before that 7:00 pm (live/updates/), if saved after the row, no longer shows it.
    - Late: a row logged after 7:00 pm the evening before its own first morning is not graded and replaces nothing.
    - Moved or resized: only a row that starts on the same morning replaces a number. A storm that moves needs a row for each morning it leaves (0" is
      a forecast), or the old number is graded and a new row that shares a morning with it is not. A storm that grows after its first
      cutoff needs its own row for the added mornings, or they get no grade: a total can't be split.
    - Nothing drops silently: scores/standing_rows.csv has every row of ours from the start on, graded or with the reason it isn't, each flag, and each
      report morning we gave a number for that got no grade. The scorecard lists the newest of each kind and the full count.
    - It is the newest number, not the best row: one with half a range replaces the row before it, and is then listed, not counted.
    - A snow row's mornings are snow_from..snow_to. Water: the same rule and cutoff, on rows with all three water numbers. Single-morning rows
      (system-day): the same rule among themselves. Blind rows count as before.
    - Why 7:00 pm (Claude's choice, for Aybars to accept before the start is set): the afternoon update logs about 2 pm, the last short one before it about 6:30, an hour later in daylight time, and may run late. About 14 of the
      24 h behind a 5 am report are over by then.
  Logging: `writer` is <model>/<run>@HH:MM, run = am (overnight), mid (morning), pm (afternoon) or chat, HH:MM the MT clock from `date`, taken once, before save_update.py runs. No time is
    read as 23:59 of the issue day, never earlier than it was; file order breaks ties.
    - The day's first update logs every number it shows, changed or not: the app shows only the newest issue day's numbers for storms ahead.
      Later that day only what moved.
    - A typed time is checked, not trusted: the first update saved in live/updates/ within the hour after it (named by code) must show that number. If
      it doesn't, the graded row is flagged on the scorecard, and stays graded.
    - In live/forecasts.csv an am, mid or pm row dated before the start, or any 5am row (that check gives no snow numbers), is a slip: listed, not scored.
  Did the second update help? The day's first (overnight) number against the graded one, only where the overnight and the afternoon update ran on time the day
    before: am by 7:00 am, pm by 3:30 pm. An update ran when it logged a row or, having moved nothing, saved words of that day (am 4 to 9 am, mid 9 am to 1:15 pm, pm
    from 1:15 pm; an early check saves the evening's words, so words of the day before, and is never one). Storms where one was late or missing are counted
    apart, and so are those with no fair pair: new, given other mornings, or changed by a chat.
    A morning (mid) row is a standing number like any other: it replaces the overnight one and is graded unless the afternoon replaces it. It is not in this
    pair: where it is the graded one, the storm has no fair pair.
    Under STANDING_PAIRS (20) pairs: counts only; from it a description, never a finding.
  Longer leads: the rule above is always lead 1. The slices' "lead 2-3" and "lead 4-7" are the same rule at 7:00 pm three and five evenings before a row's
    first morning (the COMMIT and WATCH stages). Each has its own storms, is never added to another line, and keeps a storm that was later dropped.
  NBM beside it: the newest run the system had fetched by the cutoff, at most NBM_MAX_AGE_H (12) old, frozen from an hour after it. Not the run our row was
    made from: leaving a number alone was a choice made with newer runs up. If this leans, it leans against us. issue_record.py still runs once a
    day, with the first update, for a water row's stations, expert and model rows, "Moved away from NBM", and the record of the runs used.
  Start: STANDING_START = the MT day of the first graded 7 pm cutoff, to be Jan 4 2027, set on Aybars's yes on Jan 3. Not Jan 3: that day's rows still end
    /scan, /morning and /afternoon with no time, so they read as after its cutoff. Rows issued before the start keep the old rules and their own tables, never added to
    these. They have no clock, and most of their outcomes were known when this was written.
    A storm that begins by the start day covers its later mornings here too: a newer row for only those is graded in neither set of tables.
    One still standing at a graded cutoff is graded here too. A storm whose first morning is after the start day has no final call in the old tables.
  First reading: taken on these slices, counted from the start; its questions, their order, 30 rows and 30 storms, and the Apr 30 2027 fallback stay. One row
    a storm and site is few, so it will likely be read on Apr 30, as a description.
  Elsewhere: band_score.py grades the likely band and 6"+ odds on the same rows, as their own pool. Expert and model rows still pair with our first row
    of the same issue day, site and mornings (the counted one of "Same-day revisions"); their tables are split at the start too. The same-day pairing (RRFS, HRRR, Blend, ours) counts our
    rows from the start on only.
  Decision log: not changed by this. The graded call is the last one before the region's cutoff (5:00 am in Colorado), whoever made it. A /5am row is
    never graded, whatever its clock says; the call's line shows that check (kept, switched, cancelled, or a changed word) against the graded call, even
    if a chat's ungraded row came between them. Only where the graded call came after the check is it against the call that stood
    when it ran ("Early check, before this call"). So it logs a `call` row every time it runs.
    Whether that cutoff should be 7:00 pm too is open for Aybars.
  Missed update: check_freshness.py and the page's note read the date in live/overview.md's "## Overall" heading. The overnight one is due by 7 am MT, the
    morning one ("(date, morning)") by 1 pm, the afternoon one ("(date, afternoon)") by 4 pm (8 pm before PM_EARLY_FROM). The scorecard lists each one missed, or later than 7:00 am,
    11:30 am or 3:30 pm.

What is left of a storm (Dec 26 2026). While a storm falls and mornings of its call are left, the morning and afternoon updates log an ordinary system row for those alone
(the overnight one has no reports yet, so yesterday's row stands):
snow_from = the first morning not yet reported, snow_to = the call's last. The app shows it as what is still to come (app_data.rests()). It never takes the
place of the call made before the storm:
  - Final call: only a row issued before the storm's first morning that covers all of it can be one, so the call stays. If the storm grew and the later row
    runs past the call's last morning, that row is left out of the grouping, also when it starts on the call's own first morning. Without that it would widen
    the storm and leave it with no final call at all. Rows issued from REST_FROM only, so no final call already printed changed.
    Water windows go the same way, unless the call's water days start on its issue day: then it is no final call for water with or without a later row.
  - Standing forecast: it shares its mornings with the graded call, so it is listed as that and not graded. The mornings a storm gained still need a row of
    their own. Only where the call was logged after its cutoff, and so has no grade, is the later row graded, on its own mornings.
  - Rows issued before STANDING_START also count one by one under "every row", the call and each later row on its own mornings, as they always have.

Short updates (Dec 26 2026; Aybars: DECISIONS.md, "seven app updates a day"; pipeline/SCAN-SHORT.md). Four a day, about 12:20, 4:35, 6:20 and 11:30 pm MT, each on one new
run. Fixed before any such row existed. `writer` ends /short@HH:MM, before the start and from it: with four a day, the clock says which.
  - Until the start: a short row counts only where that day has no other row of ours for the site and source that shares a morning with it (counted_rows(), not_counted()).
    So wherever a main update logged that day, the row that counts is the one it was without short updates; on a day none did, the short one counts. It can still be a storm's final call and be a pair's last revision, as an afternoon's can: those take the
    latest row.
  - From the start it is a standing number like any other: the newest row logged by 7:00 pm, so the ones of 12:20, 4:35 and 6:20 can be graded, and that of 11:30 pm counts for
    mornings from the day after next on. "Did the second update help?" has no fair pair where a short update's row is the graded one, and "Moved away from NBM" leaves them out.
  - Logged from NIGHT (9 pm) on, one never counts for the next day: too_late(). Of the 24 h behind that report most are over, and he has decided. Its snow row is listed, not scored; its call
    still holds the window's later days, but for the next day the call before it stays the graded one, the one the early check reads, and the pick that stood overnight.
  - It is no update that can be missed: no hour in UPDATE_DUE, and its saved file never says that an update of SLOTS ran.

Moved away from NBM (Aybars, Dec 22 2026: DECISIONS.md; fixed before any real row was split by it). Does moving our most
likely off the NBM's land closer to the report? Snow only.
  Rows: the snow table's "Us vs NBM" pairs on "every row", nothing else: counted system rows (own range and mornings, every
    morning a verified report, a call's counted row of "Same-day revisions"; never blind, expert, model or shadow rows) with a frozen NBM
    snow value. Every issue date, so not the Slices' population. The issue record is made once a day, with the first update: a counted morning row is
    set against an NBM up to 5 hours older than itself, which leans for us.
    After the standing forecast starts, still these rows by issue date, not the graded ones, and the NBM of that day's issue record, not the 7 pm one.
    From then on only rows of the day's first update count: the record was made for that one.
  Moved: |snow_ml - NBM| is 1" or more AND 20% or more of the NBM's value; else stayed. The two numbers are compared
    as stored (ours as logged, the NBM's to 0.1") and the difference is not rounded: 0.95" is not 1". With an NBM of 0
    the 20% part always holds, so 1" alone decides. Up = ours above the NBM's.
  Closer, farther, tied: our absolute error against the NBM's, moved rows only, each to 0.1" as in the snow table's
    column; equal = tied.
  Old-point rows ("Forecast point" above) are counted on their own line, never in another, and never get a share.
  Still on the average (Dec 24 2026, before any `three-way` row was logged). From method m12 our number for the next report starts, at five
    sites, from the average of three models ("Three-model start" below), not from the NBM. A row that never left that start is not a move by us.
    - Which rows: current-point rows of method START_METHOD (m12) or later, for the next report alone (snow_from = snow_to = the day after issue,
      so lead 1), with an average standing. Methods compare by the number after the m (m9 is before m12); a blank or malformed label is before it. Alta has more: below.
    - The average standing: from the last three_way.py run logged above our row in the file, for the same issue day, site and morning. File order,
      since a run is logged before the rows that start from it: an afternoon average can't be the start of a morning row. No run above it, or that run
      logged NBM alone: none stands. A page with nothing at 3"+ logs none, so this also holds rows that did start from an average nobody can now read.
      Known limit: an afternoon run that logs no row (archive not read, or after 9 pm) leaves the morning's average standing for a row of ours first
      logged that evening. The log can't tell it from an evening whose newest model run was already logged, when the morning's average is still right.
    - Alta, issued to Apr 30 2027 from method m27 (Aybars, Dec 30 2026): its start has the Weather Service in as a fourth voice, and the three-way row's note says it
      (`start=`). There that number is the average standing. The row's own amount stays the average of three, which "Three-model start" grades as before.
      The report after it has a start of its own there (`after=`, NBM averaged with the Weather Service): a row for that morning alone is held against it the same way,
      and a row of several mornings beginning there is numbered with the others below. No `after=` standing: that morning is counted against the NBM, as anywhere.
    - Left it: Moved's own two-part test with the average in the NBM's place. Then the row is counted against the NBM like any other, moved or stayed.
    - Never left it: in no line of the table, neither moved nor stayed, and never graded here ("Three-model start" grades the average). Counted under
      the table, with how many of them were far enough from the NBM to have counted as moved.
    - No average standing: counted as before. So is a row of several mornings that begins with the next report: the average covers only its first,
      so its total can't be split. Both are numbered under the table, since a move there may be the average's.
  Leads: the Slices' lead groups on every current-point row (not only 3"+ rows), counts only at any size.
  Under MOVED_THIN moved current-point rows: counts only, no rate. From it, closer, farther and tied as shares of the
    moved rows (ties stay in the total). A description at any count: rows of one storm are not independent.

Snow score (Aybars, Dec 14 2026: the number he is given and skis on). Observed = the site's primary
entry in obs.json "reports": the resort's headline, or the stake he named (Jackson = Rendezvous Bowl,
Steamboat = the summit stake). A "compare" entry (Raymer, Steamboat mid-mountain) is shown beside it and
flagged when the two are far apart; it is never scored. Observed is the reported 24 h, summed over the report mornings snow_from..snow_to. A row counts toward hit rates only
with its own snow range and explicit mornings ("ranged"), and only when every morning is kind "reported" on window "report" (read that
morning as the resort's report, on the stake's own 24 h). History-panel fills, other accumulation windows
(a rolling 24 h read at 10 am for a 5 am stake) and earlier rows (snow_ml only, shown as "legacy" on the
mornings start+1..end+1) are displayed and never counted. A morning marked "estimated" is OpenSnow's
model: the row waits, then becomes unscorable; if a report a score rested on is later corrected to an
estimate, an invalidation is appended to the ledger and the row drops out until a valid report restores
it. Plot water (Dec 14 2026): for a scored stake marked `"water": true` in obs.json (the avalanche-center
plot at Jackson; preliminary automated estimates), the scorer records `swe_24h` for the same mornings, the
observed density, and scores pw_ml / pw_lo-pw_hi against it, counted only on rows whose snow call counts.
It reports the signed water error, the range result and the called and observed snow-to-water ratios where
defined. It names no cause: a water call inside its range does not show the ratio was at fault. Every
amount must be finite and nonnegative. A snow miss also carries a note on how the SNOTEL water call for
the same row did, kept separate; that too is a description (different place, calendar days). Per-storm rates use only a final call issued before the
storm's first morning that covers all of it. Stakes differ by resort, so compare a site with itself.

Slices (Dec 17 2026; TODO.md research-month item B, from the Dec 17 accuracy audit in IMPROVE.md). Written before
any slice was computed on real rows. They split the counted system snow rows (own range, own mornings, every
morning a verified report; blind rows never) so that the days that matter are not averaged in with dry days.
  Population: rows issued on or after SLICE_FROM (2026-12-17), the first brief date under "log every forecast
    amount" (pipeline/SCAN.md Write step 4; PR 45 merged 20:20 MT Dec 16, after that day's last brief). Earlier
    rows were logged only when the most likely water was 0.15"+ or the site was at WATCH (from Dec 16 also the
    three home mountains): a population chosen by the forecast, which leaves out exactly the low calls that
    became big days. They are EXCLUDED from every slice, not kept as a separate slice: they are few, and a
    separate table would invite a reading of a population the rule no longer produces. The scorecard prints how
    many rows that leaves out; they stay in the all-rows, confidence and site tables.
  6"+ slice ("forecast or reported 6"+"): a row is in it if its forecast most-likely snow (snow_ml) OR the
    reported snow at the scored stake (obs.json "reports", primary entry) is 6" or more, both summed over the
    row's own report mornings snow_from..snow_to. 6" is ROADMAP §1's Tier 3 bar ("worth the drive at 6"+
    reported"). The forecast number is snow_ml, not the top of the range: snow_ml is the number the brief gives
    as "most likely" and the one a drive decision rests on; snow_hi is the ~90th percentile, and slicing on it
    would pull in calls that said 6" was a one-in-ten outcome (mostly low calls, the dry-hits-by-default
    problem again). Membership is printed as both / forecast only / reported only (forecast only = we said
    6"+ and it didn't come; reported only = it came and we didn't say 6"+).
    A row with several report mornings is sliced on its total, so a 6"+ two-morning row need not be one 6"
    morning; the forecast exists only as that total, and both sides are compared on the same mornings.
  3"+ slice ("forecast or reported 3"+"): the same rule at 3" (Aybars, Dec 17; it replaced a 1"+ slice before any
    slice was read). It is the "snow day" population, and 3" is also what makes a storm morning (below).
  12"+ slice ("forecast or reported 12"+"; Aybars, Dec 17): the same rule at 12", DESCRIPTION ONLY. It prints rows,
    independent storms and the membership split (both / forecast only / reported only), never a statistic, a
    status, "reading size" or a finding, and it has no reading question: a season has too few live 12"+ rows to
    grade, and the Tier 3 drive bar stays 6" (ROADMAP §1). It sits inside the 6"+ and 3"+ slices.
  Lead slices: lead = the MT calendar date of the row's first report morning (snow_from) minus the MT date the
    row was issued (the brief date in forecasts.csv), in days; the clock time of issue is not used, so a 10 am
    brief and a 7:50 pm chat issue the same day have the same lead (about 19 h and 9 h before a 5 am report).
    This is the lead the scorer already stored on every snow row ("lead"). Slices: lead 1 (exactly 1), lead 2-3,
    lead 4-7. Lead 0 or 8+ is in no lead slice (counted on the scorecard). Lead slices are taken INSIDE the 3"+
    slice: with every forecast logged, rows under 3" both ways mostly hit by default and would set every lead's rate.
    A multi-morning row's lead is to its first morning only.
  Independent storms: per region (SLICE_REGION, = backtest_score.REGION: Utah, Jackson, Colorado), a storm is a
    run of consecutive report mornings on which at least one 3"+ row (above) of the population falls; a
    morning with no such row ends the run. The storm threshold is the 3"+ slice's, for every slice (6"+ and 12"+
    rows are 3"+ rows, so they are always in a storm). A row belongs to the storm holding its first morning (a
    3"+ row's mornings are all in one storm). Rows under 3" both ways belong to none. Each slice counts the distinct
    storms among its own rows: one storm called at lead 1 and lead 3 is one storm in each lead slice, never
    two in one. Same idea as research/PLAN.md §6's storm blocks and question 4's independent events.
  Status column: under SLICE_THIN (20, ROADMAP §3's thin line) rows a slice prints counts only; from 20 rows it
    prints statistics marked "description"; at READING_ROWS (30) rows and READING_STORMS (30) storms it is
    marked "reading size". The 12"+ slice always prints "description only (never graded)" and counts only. No
    status makes a result a finding, and under the first reading's rule below nothing in it does yet.
First reading (Dec 17 2026; the dated next action is in TODO.md item B; from STANDING_START, the standing
forecasts' slices: "Standing forecast"). Fixed before any real slice was read.
  Date: at the first monthly playbook review (about the 10th of the month) after the 6"+ slice reaches reading
    size (30+ rows and 30+ independent storms); if it has not by Apr 30 2027 (season's end), on that date, as a
    description. The Jan 10 2027 review reads the slice counts (rows, storms) only, no rate or error.
  Early looks (Dec 26 2026; Aybars, DECISIONS.md), fixed before either look: on Wed Feb 10 and Wed Mar 10 2027 our own record is
    looked at, as a DESCRIPTION only.
    What: the slice table and membership lines as the scorecard prints them, each line on its own: our miss (mean abs err), over or under
      (bias), and how often the range held, with rows and independent storms beside every number. Under SLICE_THIN rows: counts only, as
      ever. The decision log: counts only. Experts, outside models and single-morning calls wait for the first reading.
    Nothing changes because of a look: no forecast rule, no range, no grade, whatever it shows; no change that lands that month may give it as
      a reason. The looks are extra peeks at the rows the first reading is made on, so they make that reading a little less clean, and
      acting on them would make it worse. A mistake one turns up (code or data wrong, not a better idea) is still fixed.
    The first reading keeps its date, minimum and questions. If it falls due on Feb 10 or Mar 10, it takes that look's place.
  Questions, read in this order, each on its own slice; leads are never pooled:
    1. 6"+: does the range hold on the days he'd drive for? Range hit rate, shown beside the stated ~80%.
    2. 6"+: which way do the misses go? Mean bias (forecast minus reported), the over and under counts, and
       forecast-only against reported-only counts (said 6"+ and it didn't come, against came and we didn't say so).
    3. 6"+: are we closer than the NBM's snow on the same rows (paired rows only)?
    4. 3"+ by lead (1, 2-3, 4-7): range hit and bias in each lead slice, each on its own.
    5. 3"+: the same as 1 on any 3"+ day, as context for whether 6"+ days behave differently.
    The 12"+ slice is never read: it is described (rows, storms, membership) at every reading.
  Minimum: a slice is read (questions 1-5) only at 30+ rows AND 30+ independent storms; under that it is
    described (counts, and statistics from 20 rows) and no statement is made. Question 3 takes its minimum on
    pairs: 30+ rows with an NBM pair in 30+ storms holding one. About 30-40 storms put roughly ±12-15 points
    around an 80% hit rate (IMPROVE.md, Dec 17 audit).
  Finding vs description (ROADMAP §3's words; revised Dec 17 after review on PR 51, before any slice was read):
    Questions 1 to 5 are all DESCRIPTIONS at any count, stated with rows and storms; no test is defined for
    them, so the first reading states no finding. Selection: a slice takes a row on forecast OR reported, so a call whose top of range is under the
    threshold is in only when the report beat it (a miss and an under-forecast by construction), and a
    forecast-only row is an over-forecast the same way. Selection can therefore change a slice's coverage (it
    drops no row when every most-likely call clears the threshold), and part of the over/under split is set by
    membership. Clustering: rows of one storm are not
    independent, and a storm-majority vote is no fix (rows that hit 80% independently give a three-row storm a
    hit majority 89.6% of the time), so no vote rate is held against 80%. A difference between two leads is
    never stated beyond the two descriptions: no direct comparison is defined. A test that handles selection
    and clustering is a later, reviewed change, made before the rates it would read.
    Question 3 is described by storm votes. Each storm casts one vote, the majority of its paired rows in the slice: closer
    than the NBM, or farther. A row whose two absolute errors are equal is tied and has no vote, so the same
    forecast as the NBM's can never count against us; a storm split evenly, or all ties, is tied and dropped.
    The votes are stated as counts (closer, farther, tied) with no test against half, in either direction. The
    vote shows how often we are closer, not by how much (mean absolute errors are described beside it). Rows
    enter on our forecast, never on the NBM's, and that can tilt the vote either way: against us in the
    forecast-only and reported-only rows, and for us when two equally skilled forecasts straddle the threshold
    (5" falls; we say 6" and the NBM 3", we win by an inch; swap the calls and the row is in no 6"+ slice).
    A test for question 3 waits for the same selection-aware change as the rates.
Backtest beside the live card (Dec 17 2026; Aybars: count the blind backtests beside the live rows). Fixed before
any backtest slice was computed. The same slices on six seasons of the backtest, built by hand with
`pipeline/blend_score.py beside` from research-data and published there as BESIDE_PATH; the scorecard prints a
link under its Slices table and reads nothing from it (the obs run fetches nothing more). Every table there is
labelled by source: "live: our forecasts" is this scorecard; "backtest: the Blend (model only, not our call)" is
that file. The backtest graded the MODEL, not our briefs: the briefs lean on the Blend but add judgment, other
models and their own ranges; and the archive is Blend v4.0 to v4.3 (2020-21 to 2025-26), not the v5.x the briefs
read now (blend_score.py, "No column includes v5.x"). Read the two together as "our calls" beside "the Blend's own
range on the same kinds of days", never as one population.
  Rows: one per site (or gauge), report morning and lead. The Blend's range is its p10-p90 (an 80% range, as the
    brief's lo-hi, ~P10-P90), its most likely the p50: the 24 h water of the 06z run's percentile files
    (blend_score.qmd_period). A 24 h observation is filed under the morning it ends on: the Alta-Collins row S
    and the SNOTEL day S are morning S+1; a resort report morning M is the period ending 12Z on M.
  Lead: as here, report morning minus issue date, the run's date standing for the issue date (the 06z run is out
    about 1 am MT that day). So the backtest's lead = blend_score's lead + 1: lead 1 is the run of the window's
    first day (about 5 h before an Alta or resort window starts, where the brief issues about 5 h after with the
    12z run: the backtest's run is about 6 h staler at every lead). Leads 1-7 only (blend_score's 0-6); its lead
    7 (here 8) is in no slice. Leads 1-7 are REQUESTED, not guaranteed: a lead has no row where no Blend period ends
    within blend_score.MAX_OFFSET_H of the window (the published range test has none at blend_score lead 6, here 7:
    research-data blend/score/results/q2_range.md), and the amount bars leave different counts at each lead. So the
    6"+, 12"+ and 3"+ pooled slices are "available rows of leads 1-7", each row counted once: not equal weight per
    lead, and not the live mix. beside.md prints the rows at every requested lead (zeros included) and the matched
    period's offset from the window's end at each lead: the offset changes between leads (SNOTEL: -2 h at
    blend_score leads 1-2, +4 h at 3-5 in that file), so a lead comparison also compares different hours. A lead
    slice's name is the leads asked for, not the leads present.
  Amounts: the archive holds the Blend's water, not its snow. So a water amount enters a slice at BESIDE_SLR (12)
    inches of snow per inch of water: 6" is 0.50" of water (the backtest's top forecast-bin edge,
    backtest_score.FC_BINS), 3" is 0.25" (0.3"+ at a single gauge read in 0.1" steps), 12" is 1.00". 12 is a
    round figure among the Collins ratios already published (research/backtest.md, ratio table); not fitted, not checked at any other
    site. It only decides which days are in a slice: every statistic stays in water inches. Membership, storms
    and lead slices then go through the same functions as the live slices (in_amount_slice, storm_ids,
    lead_slice), on the water times BESIDE_SLR.
  Tables, never pooled with each other:
    (a) Alta-Collins stake water: the plot the live card scores Alta on (obs.json), the only resort stake with
        water. Every statistic of the live slice table but the NBM column (this IS the Blend), plus range hit
        by season (ROADMAP §3's season-by-season check reads seasons; this column only shows them).
    (b) SNOTEL gauges co-located with their Blend grid point (blend_score.CO_LOCATED_KM, the per-gauge pairing
        rule; two gauges under one site averaged, blend_score.qmd_site_days). Mismatched gauges are left out and
        counted: they measure a place kilometres from the forecast (research/backtest.md, "Per gauge"). Water at a
        gauge, not at a resort (DECISIONS.md, Dec 16).
    (c) Alta-Collins snow, 6"+ and 12"+ membership (the live "slice membership" lines): the stake's full daily
        record gives the reported side in snow; the forecast side is the Blend's p50 at 0.50"+ (6"+) or 1.00"+
        (12"+) water. Both / forecast only / reported only: 6"+ pooled and per lead slice, 12"+ pooled.
    (d) Resort-reported 6"+ mornings (research-data stakes/resort_days_6in.csv) at the seven other resorts that
        are a live site's scored stake (STAKE_SITE in blend_score.py; Alta is (c), Snowbird and Aspen Highlands
        are no site's scored stake). The file holds only 6"+ days, so only the reported side exists: on those
        mornings, how often the Blend's p50 was 0.50"+ ("both") and how often its p90 was (the range reached it);
        likewise at 1.00" on the reported 12"+ mornings among them (pooled over leads; a Blend-only 12" call
        on a 6-11.9" morning is not counted, as forecast-only days are not).
        Forecast-only days cannot be counted (a day absent from the file may be under 6", unreported or an
        estimate), so this table shows misses, never false alarms. Storms here are runs of 6"+ mornings, so a
        light morning inside a storm splits it (the storm count is an upper bound). Whether OpenSnow's history for
        Jackson Hole and Steamboat is the plot the live card scores (Rendezvous Bowl, the summit stake) is not
        checked; resort mornings are taken at 5 am MST (12Z) whatever the resort's report time.
  Status: the live thresholds (SLICE_THIN, READING_ROWS, READING_STORMS). The 12"+ slice is ungraded, as live: here
    it has the same columns as the others (statistics from SLICE_THIN rows) but its status is always "description
    only (never graded)", never reading size, whatever its count. No backtest row is a finding here: a
    backtest finding is made on a research/ findings page under ROADMAP §3.
  Left out on purpose: the Rendezvous Bowl archive (no stated clock; 1 of 3 plot-days matched the 5 am sheet,
    research-data rendezvous-bowl/README.md), the raw global models and the HRRR (not what the brief leans on),
    the private full resort set (never published), and question 4's 3- and 7-day totals (not a slice's window).

RRFS rows (Dec 16 2026; Aybars, DECISIONS.md Dec 15). Optional 4th argument: a checkout of runs-<season> holding
rrfs/ (pipeline/rrfs_save.py; its header has the stored row format). Without it nothing below runs and every
output is what it was. The scorer builds the rows itself; nobody types them, and none goes in forecasts.csv.
  Sources, each scored apart:
    rrfs        mean over the control and every member the save's log lists for that run ("members" line) of
                NOAA's water (apcp), against SNOTEL water for one station day.
    rrfs-model  the same mean of the model's own snowfall (asnow), against the resort's report for one morning.
    rrfs-utah   the Utah plume's own mean snow line (part B, member "mean", var snow_utah), same morning.
  A missing member, lead or reading gives no row and a note, never a mean of fewer members. A row has no range
  (the ensemble mean only); error = RRFS minus observed.
  Points: rrfs and rrfs-model read the site's own point (<CODE>), rrfs-utah the picture's point (part B <CODE>,
  which is the plume's; for Snowmass that is rrfs_plume_points in plumes.json). Snowmass is open until Aybars
  decides (DECISIONS.md Dec 16): RRFS_POINT below holds the default and nothing else.
  Windows (both ends must be stored values of the same run; the 24 h total is T(E) - T(S) of run totals):
    station day D: SNOTEL's day is midnight to midnight PST all year, D 08Z to D+1 08Z (research-data
      clocks/CLOCKS.md). The save stores 08Z: an exact match. The system's water rows are logged in calendar
      days MT (07Z in winter) and that 1 h is not corrected for them (above); RRFS rows are matched to the
      observation instead, so the two sources sit 1 h apart (2 h in daylight time) and are not on identical windows.
    report morning M: from the stake's report time (obs.json "reports", primary entry, report_mt) on M-1 to
      the same clock on M. report_mt is an MT wall clock ("05:00": 12Z in standard time, 11Z in daylight time),
      or a standard-time clock all year when it ends in " MST" (Alta's "04:00 MST" = 11Z all year: the
      University of Utah Alta-Collins readme times the observations in LST; obs.json's note). A stake with no
      report_mt (Targhee unstated, Snowmass unconfirmed, Winter Park since Dec 16; Copper has 05:00 from Aybars, Dec 16)
      gets no row and says so. A time off the whole hour or off 06/07/08/11/12/13Z is never moved to the
      nearest stored hour.
  Which run (UTC; runs every 6 h, 60 h long; written Dec 16 before anything was scored):
    R covers [S, E] iff R <= S and R + 60 h >= E.  posted(R) = R + 5 h.
    Water (station day D), two labels:
      night-before: the latest covering R with R + 5 h <= 20:00 MT on D-1.
      morning-of:   the latest covering R with R + 5 h <= 06:00 MT on D.
    Snow (report morning M), one label, latest-covering: the latest R <= S (no posting cutoff). Any later run
    starts inside the window, so a night-before and a morning-of label would name this same run.
    The 5 h: the plumes branch's publish-times.csv logs the Utah site's Last-Modified for 8 RRFS runs (Dec 14-16),
    4.97-5.02 h after the run starts; NOAA's files ~3.5 h (rrfs_save.py header). The later one keeps all three
    sources on the same run, one Aybars could have seen. Why 20:00 and 06:00: runs post at about 16:00 (18z), 22:00 (00z), 04:00 (06z) and 10:00 MST
    (12z), so each cutoff sits 2-4 h from a posting time and a delay off by an hour or two does not change the
    run. Worked out in MST: station day D (S = D 08Z, E = D+1 08Z; covering runs 00z D-1 .. 06z D):
    night-before = 18z D-1 (posts 16:00 MST D-1), morning-of = 06z D (posts 04:00 MST D); daylight time moves
    each posting an hour later on the clock and changes neither. Report morning M at 05:00 MST (S = M-1 12Z):
    12z M-1, on screen from about 10:00 MST M-1. In daylight time 05:00 MDT is S = M-1 11Z, so the run is 06z
    M-1, on screen from about 05:00 MDT M-1. Alta (04:00 MST all year, S = M-1 11Z): 06z M-1, from about
    04:00 MST (05:00 MDT). None of these is the 20:00 look the night before.
    The chosen run is never replaced by an older one when the save lacks it: no row, a note.
  Unverified pictures: rrfs-utah uses only charts the save marked `verified` (its self-check against NOAA's
  members). Charts `unverified` or `refused` are left out and counted, with NOAA's water mean on those
  chart-days against the kept ones, so a wet-chart bias shows; `absent` (no picture) is counted apart. No value
  is made up for an unread chart.
  Coverage: RRFS rows are never forecast rows, so they never cover a storm in the "no forecast logged" list
  (that list counts source "system" only; test_rrfs_score.py checks it).
  Scored population: every station day (rrfs) and every report morning with a report (rrfs-model, rrfs-utah),
  dry ones too, so it differs from the system's logged rows; the water table also shows wet days (either side
  >= WET_DAY). A cell under RRFS_THIN rows prints n and no statistic (ROADMAP §3's thin line); n is printed
  with its distinct days.
  Pairing (PR 25 review): every site line gives the distance from the saved model point to the gauge(s) or
  stake it is scored against, labelled with blend_score.py's cuts (RRFS_CO_LOCATED_KM, RRFS_WIDER_KM). Pooled
  statistics use co-located pairs only; other sites print n and no statistic. Gauge positions: obs.json (AWDB);
  stake positions: only the Alta-Collins plot (flow.json's CLN point, as blend_score.gauge_meta); every other
  stake prints "distance not measured" and is not co-located. A site mean over two gauges is co-located only
  if both are.
  Outputs: scores/rrfs_ledger.csv (append-only, like ledger.csv: SNOTEL snapshots age out after 30 days, the
  ledger keeps the score; a snow row whose stake loses its report_mt is invalidated), scores/scored_rrfs.csv
  (latest), and the scorecard's RRFS subsection, in its own table (single days, not storm windows).

HRRR rows and a same-day baseline (Dec 16 2026, build approved by Aybars that day; TODO research-month item 2).
Written before any HRRR or Blend value was scored. Same optional 4th argument; nothing here changes an RRFS row.
  Sources:
    hrrr        HRRR's water (APCP) against SNOTEL water for one station day; night-before and morning-of.
    hrrr-model  HRRR's own snowfall (ASNOW) against the resort's report for one morning; latest-covering.
    blend       the Blend's water (the NBM lane's snapshots), for the same station days; water only.
    blend-resort  the same at the resort, where the snapshot holds both reads ("Forecast point", gauge check); in no
                pairing set, only in "NBM water at two points".
  HRRR: read from the RRFS save's part H (rrfs_save.py header, PART H; the same rrfs/*.csv files) and built by
  build_rrfs_rows itself, so the windows, the run each label picks (posting rule and cutoffs included), the
  stored-hour rule, the point (<CODE>) and the no-row rules are the RRFS rows' exactly: the HRRR row for a site,
  day and label uses the same cycle as the RRFS row. HRRR's files are on NOAA sooner (the 18z f38 and 06z f29 files
  1.4-1.6 h after the start: S3 Last-Modified, Dec 14-16 2026), so each HRRR run was out by the RRFS cutoff too;
  the same run keeps the two at one issue time. A missing lead gives no row and a note, never another run.
  Blend: snapshot = the newest runs/nbm/<YYYYMMDDHHMM>.json on runs-<season> (keep_runs.py copies the flow lane's)
  whose fetch time (the file name, UTC) is at or before the label's cutoff (20:00 MT the day before, 06:00 MT the
  day: the RRFS cutoffs; a fetch time is when the system had it, so no posting delay is added). The name holds
  minutes only, so a snapshot named in the cutoff's own minute is checked by its full `fetched` time. Value = the sum
  of that snapshot's hourly water at the site (sites.<CODE>.hourly_water; an hour's value is the hour ending at
  it, fetch_nbm.py) over the hours ending D 09Z .. D+1 08Z, i.e. SNOTEL's day; all 24 must be there. A snapshot
  with no hourly water (the lane kept none before 2026-12-13 23:57Z), a missing hour or a missing site gives no
  row and a note; an older snapshot is never used instead, and a score ledgered from an older one before this
  one was archived is invalidated (restored if the row can be built again). Point: Open-Meteo at the site's own coordinates
  (flow.json), the coordinates RRFS and HRRR are read nearest to; the Blend's cell is not stored. No Blend snow:
  the lane keeps snow only as 24 h to 06:00 MT, not a report clock (05:00 MT, 04:00 MST).
  Missing data, in short: a member with no row for a site-day is missing for that site-day; nothing is filled in.
  Ledgers: scores/hrrr_ledger.csv (hrrr, hrrr-model) and scores/blend_day_ledger.csv (blend, blend-resort), append-only, the
  RRFS ledger's columns and rules; scores/scored_hrrr.csv and scores/scored_blend_day.csv hold the latest. None of
  these rows is a logged forecast: they never cover a storm in the "no forecast logged" list.
  Tables: HRRR gets its own table beside RRFS, laid out like it (co-located pairs only, HRRR's own point-to-gauge
  distances; under RRFS_THIN rows, n only), with per-site lines.
  Same-day pairing (the baseline: "does RRFS deserve its night-before weight"). For each set below, a site-day
  (and label) enters only if every member of the set has a scored row for it, so a day missing one member is
  dropped from the whole set. Every member's error is taken against one observation, the RRFS row's (the HRRR and
  Blend rows read the same stations' same day). Pooled over the site-days whose RRFS pair is co-located, i.e. the
  RRFS table's own population; snow on counted reports only. Sets (PAIR_SETS):
    water, night-before:     rrfs + hrrr;  rrfs + hrrr + blend;  rrfs + hrrr + blend + system
    water, morning-of:       rrfs + hrrr;  rrfs + hrrr + blend
    snow, latest-covering:   rrfs-model + hrrr-model
  system = the system's own call in live/forecasts.csv (source system) for a single station day: water_ml of the
  latest-issued row with start = end = D and issued before D (two rows issued the same date: the later line, an
  evening revision). Its window is the calendar day MT, 1 h off SNOTEL's day (uncorrected, as in its own table),
  and it was issued at a brief or an evening revision, not at the 18z run's posting: night-before only. No system
  snow member: a call for one report morning issued the day before is issued ~5 h into that morning's window
  (05:00 to 05:00), which no run in the pairing is; issued two days ahead, there are almost no rows.

RRFS and HRRR at the resort (Dec 22 2026, Aybars; written before any value at these points was read). The save also holds
Copper, A-Basin and Winter Park at the resort, site <CODE>-resort (rrfs_save.py header, RESORT POINTS).
  Sources rrfs-resort, rrfs-model-resort, hrrr-resort, hrrr-model-resort: the rows of rrfs, rrfs-model, hrrr and hrrr-model
  built by the same code (windows, run choice, member rule, clocks, no-row rules) from <CODE>-resort instead of <CODE>. Own
  keys in the same two ledgers. Nothing switches over: no other row, table, pairing set or count reads them, and the Utah
  plume's rows (rrfs-utah) stay at the picture's point. A run saved before the point was added gives no row.
  Runs before 2026-12-11 00z (RESORT_FIRST_RUN; the run's start, not the day it is scored on) are saved but never
  scored here: they are read once, on their own page (research/PLAN.md §18).
  "RRFS and HRRR at two points" on the scorecard: only site-days where both points have a scored row from the same run and
  label; water by label, snow on counted reports; never pooled over sites; RRFS_THIN applies. A parallel check, not a test.
  The nearer point differs by gauge, so distances are printed. Which point a later review leans on is settled by geography,
  not by these scores: snow at the resort, where the report is made (as NBM snow since Dec 21); water in the pairing stays
  at the plume site. A stake with no report_mt (Winter Park) gets water rows only.
  "With snow or rain" (Dec 23 2026; fixed before any grade here was read): how many of a line's days it actually fell, from
  the observation alone, never a forecast. Snow: mornings the resort reported RESORT_SNOW_DAY or more (reports are whole
  inches), one count for a pair's two lines. Water: station days with observed water >= WET_DAY, at the line's own gauges (next).
  Printed under RRFS_THIN too; no score, ledger, pooling or threshold reads it.
  Water by gauge (Dec 25 2026; written before any error it changes was computed or read; same idea as research/PLAN.md §18). In
  both two-point tables, this one and "NBM water at two points", each line's water is graded only against the site's gauges
  within RRFS_CO_LOCATED_KM (2.5 km) of the point THAT line was read at, never a mean that includes a farther one. Two or more
  that near: their mean. None: the distances, the number of rows and no statistic at any count, and "With snow or rain" counts
  the mean of the site's gauges, as before. The two lines of a site can then have different gauges (A-Basin: Loveland Basin at the plume
  site, Grizzly Peak at the resort), so they are not a comparison of the two points.
    - The gauge's own day comes from the row's stored reading (obs_detail). A row without a reading for every near gauge is left
      out of that line, never filled.
    - Printing only: no ledger, scored file, run choice, pair of days or snow row changes, and the ledgers' obs stays the site mean.
    - Not changed: every table that reads the plume site alone (RRFS, HRRR, the same-day pairing, our own calls). There a site of
      two gauges still needs both within the distance, so A-Basin stays out of the pooled numbers.
  Observer in town (Dec 25 2026; written before any forecast was set against it; Winter Park only, whose resort point has no gauge
  near). WINTER PARK, NWS co-op 059175 (position and height: obs.json "town_observer"), reads 24 h of water once a morning, about 8 am MST. It is
  as near as a gauge has to be, but some 1,200 ft below the resort's stake, where less falls: it can show which model follows
  the ups and downs, never whether an amount is right. So a small table of its own under the two-point one, with no error and no bias.
    - Forecast: RRFS's member mean and HRRR's water (member_mean) at CABTP-resort, one row a morning M, from M-1 13Z to M 13Z (6 am MST), run =
      the latest covering, as the snow rows (12z M-1; the only HRRR run saved to 13Z). 13Z is the stored hour nearest the
      reading: 15Z (8 am MST) isn't saved. A reading at 8 am MST then shares 22 of its 24 h with the forecast, one at 7 am 23. No other hour is made up,
      and the station-day rows (to 1 am MST, 7 h off) are not used. Runs from RESORT_FIRST_RUN, so mornings from Dec 12 2026.
    - Reading: the day's value filed under M. T = 0. Dropped, never filled: M (missing), any other letter on the number (A = several
      days in one), no hour, an hour outside 6 to 9 am. A morning counts only with the reading and both models, so the two lines share their days.
    - Printed at RRFS_THIN mornings, else counts only: the rank correlation (Spearman, ties at their mean rank; ranks because one big
      day would decide the plain one) and the mornings of 0.1"+ (WET_DAY) as both / forecast only / town only. Forecast only is not a false
      alarm by itself: more falls higher up. How many mornings town had 0.1"+ prints at any count.
    - Weak: at 20 mornings a true correlation of 0.7 comes out anywhere from about 0.4 to 0.9 (Fisher's z, 95%), and dry mornings are most of the
      ties. A description: in no pooled number, pairing set, count, ledger or declared reading (research/PLAN.md §11 and §18, the Jan 3
      review), and no model wins on it.
    - NBM is left out: its resort read starts Dec 22, so its days would differ from these two's.

Utah Snow Ensemble rows (Dec 17 2026; Aybars: score the University of Utah Snow Ensemble plumes, Alta first). Written
before any of these rows was built or scored on real data. Same optional 4th argument (runs-<season>); without
utah/alta/ there nothing below runs and every other output is what it was. The scorer builds the rows; nobody types
them, none goes in forecasts.csv, and none is a logged forecast (they never cover a storm in "no forecast logged").
  Source "utah-ens", printed "model: Utah Snow Ensemble". The ensemble's own numbers for Alta: the University of
    Utah's text page (fetch_utah_text.py: 82 members, 51 ECMWF + 31 GEFS, downscaled to its 800 m grid point nearest
    Alta-Collins), kept per run on runs-<season> utah/alta/<YYYYMMDDHH>.json by keep_runs.py (append-only: the first
    copy of a run is kept, never replaced). Table snow_total: cumulative snow since the run started, inches, at the
    ensemble's own snow-to-liquid ratio, every 6 h (00/06/12/18Z), as the page's pooled percentiles over all 82
    members (Min, P10, P25, P50, P75, P90, Max; how the page interpolates them is not stated). Only Alta: the other
    eight plume sites exist only as pictures, which show the two families' means and 6-hourly 5th/25th/50th/75th/
    95th percentiles, not these statistics.
  Site and stake: CLN, scored against the same report as the system's Alta rows: obs.json "reports" primary entry
    (alta, the Collins study plot), read by snow_obs for that one morning; counted only when the morning is kind
    "reported" on window "report" (verified_report), as every other snow row.
  Most likely, and no range (revised Dec 18 on ChatGPT's review): most likely = dP50, the cumulative P50 at E minus
    at S (at S = the run's start, 0): a proxy for the median of the members' 24 h amounts, not that median (exact
    only when S is the run's start; members wet before S need not be the ones wet after: 41 members 0 -> 20" and 41
    at 10 -> 10" give dP10 = dP50 = dP90 = 10" while no member gained 10"). dP10 and dP90 are kept in the ledger
    (lo, hi) as recorded, not as a range: they are no 80% interval and can cross (the Dec 12 00z run for Dec 16:
    0.7 / 1.4 / 0.0"). No range hit, width or interval score is computed or printed for these rows until member
    increments or direct daily quantiles are stored. A row needs dP50 at S and E, >= 0 (each member's total only
    grows); crossed outer differences never drop it. Else no row: a note, never a repaired value.
  Window (the 24 h boundary): the stake's report window, from its report time (obs.json report_mt) on M-1 to the same
    clock on M (report_window, the RRFS rows' own function). The ensemble is stored every 6 h only, so each end is
    moved to the nearest stored step (00/06/12/18Z) if that is at most UTAH_MAX_SHIFT_H (2 h) away; otherwise no row.
    Alta's report time is 04:00 MST all year (11Z), so the ensemble's window is 12Z M-1 to 12Z M (05:00 MST to
    05:00 MST, 06:00 MDT in daylight time): it starts and ends 1 h after the stake's, all season. Not corrected
    (the 6 h steps hold no hourly split); the 1 h is printed with the table.
  Which run (UTC; the ensemble runs at 00z and 12z and its text covers 240 h). A row's issue time is the morning
    scan's clock, UTAH_ISSUE (10:00 MT), on the issue date M - L, for lead L = 1..7 (the PR 51 leads; nothing else
    is built). The run named by (M, L) is the latest R on the 12 h grid with R + UTAH_POST_H (16 h) <= 10:00 MT on M - L:
    always the 00z run of UTC date M - L (in MST 00z + 16 h = 09:00, in MDT 10:00; the 12z of the day before is older,
    and the 12z of M - L posts that evening). So 12z runs are kept but never scored here. Lead is then exactly the
    system's lead (report morning's MT date minus the issue date). Lead 1: the 00z run of M - 1, posted about 04:00-
    09:25 MST that morning, from 1 h before to 4.4 h after the window began at 05:00 MST (the system's lead-1 brief
    is ~6 h in).
    The 16 h only names the run; it does not say the run was up (posting check, next). If the run is not in the
    archive (the page skipped it, or our fetch missed it), no row and a note: never an older run in its place.
  Posting check (Dec 22 2026; replaces "assumed to post with the pictures", which was wrong: the Dec 18 12z text was
    still absent 93 min after its picture's Last-Modified). Written with the posting times known, but before any value,
    error or score of these rows was looked at for it. A pair (M, L) counts only if its run is shown to have been
    posted by the issue instant (10:00 MT on M - L). Only times decide it, never a forecast value or a report:
      - The run has an "alta-text" row in the plumes branch's publish-times.csv (5th argument; the run's first row):
        shown if either logged time is at or before the instant: the page's Last-Modified ("posted" means this time, the
        page's own, which can be earlier than our fetch), or our first fetch (which proves it whatever the Last-Modified
        says, and stands alone when that is blank). Both are logged to the minute (seconds cut), so
        "at or before" is to the minute. A Last-Modified before the run's own start is ignored.
        Not shown by either: "posted late" if there is a usable Last-Modified, else "not shown" (first fetched later;
        it may have been up before).
      - No row (the 16 runs kept from before the log): shown if its bound in pipeline/utah_post_bounds.csv, the latest
        it can have posted, is at or before the instant; else "not shown" (never "late": the bound proves no lateness).
      - Neither: "not shown".
    A pair not shown is dropped: no row, and the card counts it by reason. A ledger row already written for such a
    pair gets an invalidation (below), and is restored if the log later shows the run in time.
    Log or bounds file missing or unreadable: the pairs that leaves undecided are "posting log unreadable": left out
    of this run's counts and scored file, with the reason on the card, but the ledger is not touched (a failed
    checkout says nothing about the run, and would invalidate and restore every row).
    Log readable but without the run of a row already scored (rows lost, or only the header left), and no bound for it:
    the same: withheld and counted on the card, the ledger not touched. Only a time on file can invalidate a row.
    Daylight time (from Mar 14 2027): the instant stays 10:00 MT, now 16Z, 16 h after 00z, not 17. A 00z run posted
    16 to 17 h after its start counts in MST and is dropped as late in MDT, so fewer pairs count from then on, and
    the ones lost are the late-posting runs.
  NBM beside it: the snapshot rule of the system's rows, at the same issue time. Snapshot = the newest runs/nbm/
    <YYYYMMDDHHMM>.json on runs-<season> fetched at or before 10:00 MT on M - L and on that MT date (else no pair: an
    older snapshot would be a longer lead), in the cutoff's own minute decided by its full `fetched` time
    (_fetched_after). Value = that snapshot's ski-morning snow for M (sites.CLN.days, morning M: 24 h to 06:00 MT,
    at the Blend's own ratio and grid-cell height), the same NBM snow the system's rows are compared with. Its 24 h
    ends 2 h after the stake's in MST (1 h in MDT): approximate, as on the system's rows. The pair is "closer" on
    absolute error; ties have no winner (snow_stats).
  Grades (PR 51's slices, the same functions): in_amount_slice on the median (as snow_ml) or the report, at 6"+, 3"+
    and 12"+ (12"+ description only, never graded); lead slices 1, 2-3, 4-7 inside 3"+; independent storms by
    storm_ids over these rows; status by SLICE_THIN, READING_ROWS and READING_STORMS. One row per morning and lead, so
    a morning appears once at each lead it has a run for: a pooled slice is "available rows of leads 1-7", each row
    once, not equal weight per lead. Population: every report morning with a counted report and a built row, dry
    ones too (not the system's logged rows, and not limited to SLICE_FROM, which is about the system's logging
    rule); only the slices print statistics, so dry rows that hit by default set no rate. No reading question is
    defined for these rows: every line is a description, never a finding, whatever its status.
  Ledger: scores/utah_ens_ledger.csv, append-only with the RRFS ledger's revision rules (a changed forecast, NBM or
    report appends a revision; a report corrected away, the stake's report_mt withdrawn, or a run that fails the
    posting check appends an invalidation); scores/scored_utah_ens.csv holds the latest.

Utah Snow Ensemble family means (Dec 18 2026; Aybars: grade the GEFS and ECMWF family means read from the plume
images, Alta first; the same day, all seven sites of utah_fam_read.SITES: Alta, Jackson Hole's Rendezvous Bowl and
the five Colorado plume sites). Written before any of these rows was built or scored on real data. Same optional
4th argument; without runs-<season> utah/<name>-fam/ nothing below runs. Model rows, built by the scorer, as the
pooled rows above.
  Sources "utah-ens-gefs-mean" and "utah-ens-ecmwf-mean", printed "model: Utah Snow Ensemble, GEFS mean (read from
    image)" and "model: Utah Snow Ensemble, ECMWF mean (read from image)", every line labelled "pixel reading,
    unverified". Input: utah/<name>-fam/<run>.json, the thick "GEFS Mean" and "ENS Mean" lines of the run's plume
    for that site (Accumulated Snow panel) read by pixel at every 6 h step by utah_fam_read.py (its header: how, the overlap rule,
    clipped and hidden lines, refusals). Each family's mean over its own members (31 GEFS, 51 ECMWF ENS) of the
    cumulative snow since the run started, at the ensemble's own snow-to-liquid ratio.
  Plausibility (utah_fam_read.plausible, before any row): at Alta a step's value is used only if the same run's
    text file (utah/alta/<run>.json, whose own "run" must equal the picture's: another run's Min-Max at the same
    valid times is never used) has the pooled Min and Max there and the value lies within them +- 2.5 px of the
    chart's snow axis. The other six sites have no text page (utah_fam_read header): the WEAKER check, the value
    within the chart's own axis range +- 2.5 px. At every site it must not fall below an earlier step of the same
    family by more than that. A step that fails has no value and a row needing it is not built (a note with the
    reason). Nothing checks a value against a reference: the rows stay "pixel reading, unverified".
  Site and clock: each site against its own primary stake and report morning, as the system's rows and the pooled
    rows (obs.json "reports", report_mt), the window from that site's own report time (utah_window); a stake with
    no stated report time (no report_mt) gets no row, a note, as for the RRFS rows. For a 05:00 MT stake both ends
    are 12Z in MST (exact) and 11Z moved to 12Z in MDT (+1 h).
  Most likely = the family mean at E minus at S (0 at the run's start). The mean of the members' 24 h amounts IS the
    change of their mean (a mean is linear), so this is that family's mean 24 h amount, exactly, not a proxy as the
    pooled dP50 is. Kept as read when slightly negative within the tolerance (a dry window read half a pixel apart);
    never repaired. No range: lo and hi are not recorded, no range grade.
  Overlap: where either end's step is flagged "overlap" (the two thick lines within about a line width; both
    families got the visible line's value), the row carries flag "overlap" and is scored like the others; the card
    counts them. Such a row's two families are not independent readings.
  Everything else is the pooled rows' rule, by the same functions: window and the 2 h move to a stored step; the run
    (00z of M - L, missing run = no row, never an older one; a refused picture = no row, its reason as the note);
    the NBM pair (the same snapshot's value for that site); counted only on a verified report; PR 51's
    grades, all seven sites pooled in each slice as the system's own slices are (3"+, 6"+, 12"+ description only, leads 1,
    2-3, 4-7 inside 3"+; slices on the mean or the report); every line a description, never a finding.
  Posting check (Dec 22 2026; proposed by Claude, confirmed by Aybars at the merge of PR 141; written with the posting times known,
    before any value or score of these rows was looked at for it): the pooled rows' rule at the same instant, with the same
    reasons, withholding, invalidation and restore, on the time of that SITE's picture. The sites' pictures post up to
    ~6 min apart, Jackson's last (plumes manifest, runs Dec 16-22), so one site's time is no proof for another. The
    site's own row decides alone when it has a usable time; the other two are read only when it is missing or has none.
    Shown if one of these is at or before the instant:
      - the site's own row in publish-times.csv, product "ens-<CODE>" (fetch_plumes.py, from this change on): its
        Last-Modified, or the clock when its picture had arrived (blank for pictures fetched before this change);
      - the run's "ens" row, only if it saw all UTAH_PICS_ALL (9) sites at first sight: its first_fetched +
        UTAH_CHECK_MAX. first_fetched is the clock at the START of that check, before any picture was asked for, so alone
        it proves nothing to the minute; the job is killed after 15 min, so by then the pictures of that check were in.
        The row counts only that check's sites, also when rebuilt after a lost log, so 9 means no site came at a later
        check. Its first_last_modified is the earliest site's and is not used;
      - pictures_utc in pipeline/utah_post_bounds.csv: a time by which all seven
        sites' pictures were up, for the 00z runs from before the site rows (that file's header says from what).
    "Posted late" needs the site's own Last-Modified; an "ens" row or a bound after the instant is "not shown". A scored
    row whose run has neither a site row with a time nor a bound is withheld, never invalidated, whatever the "ens" row says.
    At Alta the Min-Max plausibility check may use text posted after the instant: it can drop a value, never change one.
    Which mornings: the pooled rows need the TEXT page's time, these the picture's, and the text can post later (Dec 18
    12z: over 93 min) or be bounded only loosely, so the two do not cover the same mornings. Compare them only on
    the (morning, lead) pairs both have.
  Ledger: scores/utah_fam_ledger.csv (both sources; the pooled ledger's columns plus "flag"), the same append-only
    revision and invalidation rules; scores/scored_utah_fam.csv holds the latest.

Expert and outside-model rows (Aybars, Dec 17 2026: "Yes, and yes"; what each row holds: pipeline/SCAN.md Write
step 4, "Expert rows"). Rows in live/forecasts.csv whose source is one of EXPERT_SOURCES (opensnow, nws,
steenburgh, linden) or MODEL_SOURCES (opensnow-model) are snow-only:
  - Water is never read or scored for them (blank or not), so they write nothing to ledger.csv, nbm_frozen.json or
    scored.csv. System and blind rows need all three water numbers for a water score.
  - Snow is scored exactly as a system row is: same report source and stake, same error (forecast minus reported),
    same range hit, width and interval score, same report-morning and "verified report" rules, same snow ledger.
    What differs is what may be missing: a row needs snow_ml or at least one bound. Both bounds given: range hit,
    width and interval score as for system rows. One bound given ("6+" = lo only, "up to 6" = hi only): no range
    hit, width or interval score; the scorecard counts whether that one end held (reported >= lo, or <= hi).
    snow_ml blank: no error, bias or pairing for that row. A row counts once its report mornings are explicit and
    every morning is a verified report (the system rule without the "both bounds" part).
  - Start (EXPERT_START, 2026-12-18, the day this scoring merged): an expert or model row issued before it is
    listed unscorable ("before expert scoring began"), so rows backfilled later, with outcomes known, never count.
    One exception, and only this one (Aybars, Dec 21 2026, asked for the old rows to be fixed, for "a background of
    training data to train on that is reliable"; that the fixed rows also count here is Claude's proposal): the as-of rebuild of the text-period nws rows issued Dec 18-21 2026 (REBUILT_DAYS) by pipeline/nws_rows.py --rebuild.
    Such a row counts because nobody chose a number in it: the rule was fixed before any nws row was scored, it reads only
    grids fetched by the brief's recorded issue instant, and it covers every one of those rows or says why not. It was
    appended before the last report morning of any of their windows. Its note says REBUILT, when and as of what instant.
    A rebuilt row issued on any other day is listed unscorable. No other source has a rebuild: a value typed or
    recovered later never counts.
  - Lead: an expert or model row counts only if its first report morning is after its issue day (snow_from >=
    issued + 1); one on or before the issue day is listed unscorable (that morning's report is already out when
    the row is written). System rows have no such check in code, but their written rule allows no same-day window
    (live/forecasts.csv header, "start >= issued + 1"; SCAN.md Write step 4, "starting tomorrow or later"), so
    there is no same-day exception to mirror. (A system row with lead 0 would count in "every row" and in no lead
    slice; the real log has none, Dec 18.)
  - An opensnow-model row counts only when its note starts with HALF_DAYS, the tag pipeline/opensnow_row.py writes (what
    the number is and why: that script's header). Rows without it hold the page's 5-day total, which covers other hours
    than the mornings they name: listed unscorable, whatever their issue date, and they take no ledger key.
  - An nws row counts only when its note starts with GRID_STEPS, the tag pipeline/nws_rows.py writes (what the number is
    and why: that script's header). Rows without it (issued Dec 18-21 2026) add up text periods, which count some 6 h
    steps twice: listed unscorable the same way. PR 105 chose not to rebuild them; Aybars's Dec 21 decision above
    supersedes that: the rebuilt rows stand beside them, and the originals stay uncounted.
    Reading rule (fixed Dec 21 2026, before any nws row was scored): a row whose note says "issued inside its first
    step" (nws_rows.IN_STEP) may read low. The first reading quotes all counted nws rows together and shows the split
    by that mark beside it, read from the notes, as a description only; no row is ever dropped because of it.
    Rebuilt rows are read the same way: the nws block says how many of its rows were rebuilt and gives them and the rows
    made on their issue day a line each under "every row"; the slices take both.
  - Both bounds given with snow_lo above snow_hi: listed unscorable (for system rows the same input is shown, not
    counted).
  - Ledger key: issued|site|start|end|source and the report mornings, as for every row. An expert or model row must
    set start..end = snow_from..snow_to (SCAN.md), so one source, site, mornings and issue day is one key. A row that
    breaks this, has no explicit mornings or repeats an earlier row's key is listed unscorable with the reason (the
    first row with a key is the one scored).
  - A source outside KNOWN_SOURCES (system, blind and the sources above; blank = system), e.g. a mistyped
    "OpenSnow", is never guessed into ours or an expert's: it is listed unscorable in the water and snow sections
    and every other row keeps scoring. test_forecast_labels.py's real-log check fails on one.
  - Labels (method, writer) are optional on these rows: blank prints nothing; a given label is checked as usual.
  - Pairing: each expert or model row is paired with the system row with the same issued, site and report
    mornings (several: the last a `morning` update logged, else the first in file order; "Same-day revisions" above has why and the
    limits). The pair counts only when both rows count and both have snow_ml; no other row stands in for that one.
    It is not an independent comparison: our same-day brief has usually read the expert's post before it issues
    (SCAN.md Write step 4, "Feedback"), so "we're closer" compares a call made after seeing theirs. The scorecard
    says so.
    NBM snow for the row is the one the system row would get (same issue record, same mornings).
  - Each source gets its own block (experts) or a block in "Outside models beside NBM" (opensnow-model), with the
    system snow block's every-row and site lines (not storms or confidence), and then the Slices above, built by
    the same functions as ours (slice_population, slice_sets, storm_ids, slice_status, membership_lines) on that
    source's own counted rows: rows issued from SLICE_FROM; forecast or reported 6"+, 12"+ (never graded) and
    3"+; lead 1, 2-3 and 4-7 inside 3"+; independent storms from that source's own 3"+ rows, per region. The forecast
    side of membership is snow_ml, as ours: a row with no snow_ml (one-sided) enters a slice on its report only.
    Statistics are the block's own cells (range hit on rows with both ends, one end held, error on rows with a
    most likely, the pair with our row, NBM), each naming its n when it uses fewer than the slice's rows. The
    table's first column is "Source slice", so rules_check.parse_slices (first table headed "Slice | Rows |
    Independent storms | Status") never reads a source's table as ours.
  - Reading rule: ours, unchanged ("Slices" status column and "First reading" above). Same SLICE_THIN,
    READING_ROWS and READING_STORMS; a source's slice is read only at our first reading (set by our 6"+ slice; a
    source at reading size does not bring it forward), as a description, and a statistic only where its own n
    meets the minimum. The scorecard's expert section says so.
  - They are never in a system tally, the blind block, the storms and final calls, the slices, the version lines,
    the latest scores table, the waiting and unscorable lists for our rows, or the "no forecast logged" list
    (source system only, as for blind rows).

Jackson Hole headline shadow (Aybars, Dec 21 2026, "I pick this one, agree with rec": research/backtest.md, "Big-day
under-call", step 2, proposal 2; DECISIONS.md). **Closed Dec 26 2026 (Aybars), unread, too few cases by April (needs 20, about 15
likely).** No new rows; the old ones are still listed and counted, and no value is printed. The rest is as it stood.
Written before any shadow row existed. It tests S1's Jackson scale live
and is never a call: it changes no number, range or odds in a brief and no system row, and adopts no rule card.
  Row: source SHADOW_SOURCE ("shadow-jh155"), site JHRV, at most one per issue day D, written only by code
    (pipeline/jackson_shadow.py --write, run by the morning scan, SCAN.md Write step 1; it writes only for today's MT
    date). issued D; start = snow_from = D+2, end = snow_to = D+3; snow_ml = S below; note "nbm06z=<N> run=<YYYYMMDDHH>
    snapshot=<stem>"; every other field blank.
  N, raw NBM: the 06z NBM run of UTC date D (D = the brief's MT date; the run starts 23:00 MST on D-1), its snow for the
    ski mornings D+2 and D+3 at JHRV added and rounded to 0.1". Read from the flow lane's stored fetches (runs/nbm/
    <YYYYMMDDHHMM>.json, fetch_nbm.py): the earliest whose "run" is D 06:00Z and which holds both mornings at JHRV.
    None stored: no row, and the command says so. Never another run in its place (05z, 07z, 00z).
    Where it differs from the archive N of research/PLAN.md §8 and §9 (formula_fit.py's rows):
      run: the same cycle; the archive read NOAA's GRIB (ASNOW, deterministic), live is Open-Meteo's NBM `snowfall`
        (how Open-Meteo derives it is not checked), labelled with Open-Meteo's meta.json run time read just before
        the fetch, so a run landing mid-fetch would be mislabelled (not seen; not checked);
      point: the archive used the NBM grid point nearest flow.json's JHRV coordinates (43.595, -110.87); live is
        Open-Meteo at the same coordinates, whose cell choice is its own (not checked to be the same cell);
      periods and clock: the archive tiles the headline's 24 h to 5 am MT exactly in standard time (6 h periods to
        12Z; daylight-time rows offset); live mornings are fetch_nbm's 24 h to 06:00 MT, one hour after the report
        all season;
      version: the archive's counting seasons are NBM v4.1 to v4.3; live is v5.x.
  Qualifies: SHADOW_LO (6.0) <= N < SHADOW_HI (12.0), S1's B6 band. Otherwise no row.
  S, the shadow number: shadow_number(N) = SHADOW_SCALE (1.55, S1's full-set s) x N, rounded to 0.001 only to drop
    float noise (N is in tenths). None outside the band: no ramp under 6", nothing at 12"+, no other lead.
  R, truth: the resort headline (obs.json "reports", JHRV's "jacksonhole" entry: SHADOW_STAKE), not the Rendezvous
    Bowl the system's Jackson rows score; live/reported.csv, both mornings summed; counted only when both are kind
    reported on window report (verified_report). History fills and estimates never count.
  Not counted, listed with the reason: issued before SHADOW_START; site not JHRV; mornings not D+2..D+3 or start..end
    not equal to them; the note's N missing or outside the band, or snow_ml not shadow_number(N); a second row for the
    same issue day (the first is kept). Mornings not all in: waiting for SNOW_GRACE days, then listed with the reason.
  Kept apart: main() takes these rows out before anything else reads the log, so they get no water score, no snow
    ledger, no NBM freeze and no place in any system tally, slice, version line, storm or "no forecast logged" list.
    Nothing is ledgered: N, S and R all live on main, and the block is recomputed every run.
  Units (PLAN §8's storm blocks, as nearly as the live rows allow): rows whose report mornings overlap or touch
    (issue days at most two apart, chained) are one unit. §8 reads its blocks off N 1"+ on every day; the lane logs N
    only on qualifying days, so a §8 block holding two qualifying rows three or more issue days apart is two units
    here: more units than §8 would count, so an interval narrower than §8's.
  T = the mean over units of each unit's mean of |R - S| - |R - N|, in inches; below 0 = the shadow was closer
    (formula_fit.t_stat's T with S for N'). 90% interval: band_score.boot over the units (10,000 resamples, seed
    20261221, nearest rank), as §9.
  Printed: counted rows, units, waiting and not-counted rows with reasons. Under SHADOW_ROWS (20) counted rows: counts
    only, no T and no error. From 20: T, its interval, and the word the reading rule would give.
  Reading rule (fixed Dec 21 2026 before any row; the bar Aybars agreed, "adopted only if it holds on about 20 live
    cases"): no value is read before 20 counted rows. It is read once, at the first monthly playbook review (about
    the 10th) with 20+ counted rows: T at or below 0, reported with its interval, "holds" and supports proposing the
    card (research/backtest.md, step 2, proposal 1) to Aybars; T above 0 closes the shadow (rows stop). The Jan 10 2027
    review reads counts only. (A description on Apr 30 2027, whatever the count, went with the closing.)

Three-model start (Aybars, Dec 23 2026: DECISIONS.md). Fixed Dec 24 2026, before any such row existed. Which was closer to the
resort's report, the plain average of NBM, HRRR and the Utah RRFS chart that tomorrow morning's number starts from, or NBM alone?
It grades the two model numbers, never our call. pipeline/three_way.py writes the rows and defines them.
  Rows: sources START_SOURCES, one report morning each, the day after the issue day. main() takes them out before anything else reads
    the log, as it does shadow rows: no ledger, no place in any other count. Recomputed every run from what is on main.
  One pair per site and morning, from the last run logged (the day's latest update that logged one): the average and NBM off that
    same run. It counts when a member said START_IN (3") or more, note's `top`, and the morning is a verified report. A last run
    without an average gives no pair and is counted apart; an earlier run's average never stands in.
  Closer = the smaller absolute error, unrounded. A storm is a run of consecutive mornings in one region with a 3"+ last run, with or
    without an average; it casts one vote, the majority of its untied pairs, and an even split casts none (the backtest's own votes).
  Printed: every storm's vote and the newest pairs from the first one on, since showing each storm is what they asked for; the typical (median)
    miss from SLICE_THIN pairs.
  Read once, at the first monthly review with START_VOTES (20) storms that cast a vote, else on Apr 30 2027. The average closer in more
    storms than NBM: it stays the start. Otherwise, a tie included: back to NBM. Nothing is read before.
  It is not research/PLAN.md section 11's test and changes nothing there: that one's pairs are other pairs, on its own page.

Single-morning calls (Aybars, Dec 21 2026, "All six"). Fixed before any such row existed. When a day trip's GO or WATCH names
one best ski day D (pipeline/SCAN.md Write step 4 has when a row is due), the call for the resort's report on morning D
alone: the number the 6" grade below reads. Source DAY_SOURCE ("system-day"), a separate source because morning D sits
inside our `system` window: counting both would count one storm twice.
  Row: start = end = snow_from = snow_to = D, 1 to DAY_MAX_LEAD (3) days after issue; snow_ml, snow_lo and snow_hi set by
    judgment as any amount; water blank; method and writer as ours. A row that breaks this is listed, not scored.
  Scored by score_snow, exactly as a system snow row: stake, verified report, range hit, width, interval score, error,
    NBM snow, waiting and grace. One row of a day counts, by the same rule ("Same-day revisions").
  Kept apart: main() takes these rows out before anything else reads the log, and they keep their own files (scores/
    snow_day_ledger.csv, nbm_snow_day_frozen.json, scored_snow_day.csv). So they are in no water score, system tally, slice,
    storm, final call, version line, expert pair, same-day pairing or "no forecast logged" list. band_score.py grades
    `system` rows only; its --issued prints these too, marked.
  Printed: one block, one table line for every counted row, with the slices' storms (runs of 3"+ mornings among these rows)
    and status: under SLICE_THIN rows counts only. Read when our first reading is ("First reading"), as a description.

Decision log (Dec 21 2026; TODO.md research-month item D, ROADMAP.md §6 step 1). Fixed before any row was written.
Rows start the day this design merged (DLOG_START, PR 97); rows issued earlier are shown as not counted. Graded by
decision_section below, printed as the scorecard's last section. It grades
what Aybars decides, not the amounts: each GO / WATCH / SKIP, what he did, and whether it was worth it. It changes no
definition above and no forecasts.csv row.
  Call row (kind call), written at the call, before the ski day, by the session that makes it (SCAN.md Write step 3):
    one per region and call, the first time a brief or chat states GO, WATCH or SKIP for a region with a ski day or
    window, and again at every change of call, tier, site, best day or window, or a named alternative added or
    dropped on purpose (Dec 22 2026: a rule for when to write; no grade changes). An unchanged repeat writes nothing.
    A row holds its days until a newer row for the region covers them; days a moved or shrunk window drops get, in
    the same commit, a row with their current call (SKIP unless the brief says otherwise), so none is left orphaned.
    Only those three words make a row ("no trip", "verification only" do not). Columns: issued (MT date) and time
    (HH:MM MT); region (Utah, Jackson, Colorado as SLICE_REGION); site (the obs code of the pick, named first; blank
    only on a region-wide SKIP); alt_sites (other codes named, space-separated; graded too, below); ski_from..ski_to
    (the ski days the call covers); best_day (the day it says to ski; blank allowed at WATCH and SKIP); call; conf;
    tier (1, 2, 3); method and writer (SCAN.md "Method version"). Calls issued before DLOG_START are not backfilled.
  Answer row (kind did), appended when his answer arrives (SCAN.md Write step 3), same columns: issued and time =
    when logged; region; ski_from = ski_to = the day; did (skied | not); where (obs code, or the resort's name if not
    a scored site); worth (1-5, his own number, blank if not skied); note; the rest blank. One per day asked about or
    skied. No answer = no row. Asked-about days: a GO's best_day; a WATCH's best_day, or every day of its window
    when blank. Asks start in the first brief after the day (after he could have skied it); the dated briefs in
    live/briefs/ (through Dec 24 2026) and the saved updates are the record of asks. An asked-about day with no answer row 7 days after it is "missing": counted,
    never guessed or filled from a later brief's guess. The check-in also names a "missed day" (below) and his answer
    gets a row; with none, that day is "unknown" there, never "missing" here.
  Final call for a day D: the last call row for that region with D in ski_from..ski_to, issued before the region's
    cutoff on D: the earliest report_mt among the region's scored stakes (obs.json "reports"; 05:00 MT where none;
    Utah 04:00 MST, Jackson 05:00). Later rows are shown, never graded. Each call is graded only on the days it is
    final for, once per day and resort: a GO only on its best_day (ski_from when blank), and not at all when a newer
    row holds that day; a SKIP or WATCH on each day of its window it is final for.
  The 6" grade (outcome; ROADMAP §1, Dec 17: worth the drive at 6"+ reported), one per named resort: every scored
    site the final call names (site and each alt_sites code) is graded, whether he went or not (Dec 21).
    Primary grade: the report morning D at that resort's scored stake (obs.json "reports", primary entry), his
    "snow on the morning report" (Dec 21). The stake's number is its 24 h to the report, so it also holds any snow
    from lift hours on D-1. Where the source also states the snow since the lifts closed (live/reported.csv,
    snow_since_close; Dec 21) it is printed beside the 24 h in the lines that name the stake, as a description: it
    is in no grade, count or definition here; one larger than its 24 h is
    treated as unreadable and not shown. Counted only when verified_report (kind reported,
    window report), waiting SNOW_GRACE days, then unscorable, as for snow rows.
    Secondary grade, "with in-day snow" (Dec 21): the same test on morning D plus morning D+1 at the same stake (the
    snow of ski day D lands in D+1's report), both verified_report, else waiting / unscorable as above. D+1's report
    also holds the evening and night after D, so this is an upper bound on the snow of ski day D, and is read as
    one: no in-day number is kept, and a stake's snow_since_close is never subtracted from it. Printed beside the
    primary, never in place of it.
    Headline grade ("weighed more", Dec 21; no numeric weights): one per final call. Where an answer row says he
    skied one of the named resorts (where = its code) on the day graded, that resort's grade is the headline and is
    listed first; otherwise the first-named resort's (site). A region-wide SKIP's one grade is its headline. Every
    named resort's grade is listed under the headline. Headline grades (one per call) and all-resorts grades (one
    per named resort) are two separate counts, never pooled into one.
    Per resort and graded day, primary and secondary alike: GO: right if the day made 6"+, wrong if verified
    under 6". SKIP: wrong if the day made 6"+ (region-wide SKIP: at any of the region's scored sites); right only
    when every report it needs is verified under 6"; otherwise waiting, then unscorable after SNOW_GRACE.
    WATCH as the final call: not graded right or wrong; printed per graded day as made / not made / waiting /
    unscorable on the same tests ("unresolved WATCH").
    Tier 3: this is the grade. Tiers 1-2: printed as "6" floor met / not met" only, never right or wrong: their bar is
    relative (ROADMAP §1) and is judged in the live/ file's "Chase call: right / wrong" and by his worth.
  Worth (his experience) is not the grade (the outcome) and the two are never combined: worth sees crowds, wind,
    base, roads and the drive; the grade sees one stake's report. Worth 4-5 = "worth it", 3 = "even", 1-2 = "not".
  Days without a call: an answer row with did = skied and no final call for that region and day is "skied, no
    call": its 6" grade at where (scored sites only) and its worth are printed in their own group, never in a call's.
    A 6"+ verified Colorado morning at any Colorado scored site with no Colorado GO or WATCH final call for that day
    is a "missed day" (counted per day, not per site; Colorado only: one-day Utah or Jackson trips are not flagged,
    Dec 16), split into "skied anyway" (a did = skied row that day), "not skied" (a did = not row; the only missed
    opportunity) and "unknown" (no answer row; counted separately, never guessed).
  Units: a run of consecutive ski days in one region is one unit (a day with no final call or answer ends it), as
    the slices count storms; every count prints rows and units.
  Counting choices: of two call rows with one issue time, the later in the file wins (an unreadable row holds no day, so
    the older call stands); of two answers for one region and day, the last wins and the first is shown. An answer in
    any region answers an asked-about or missed day ("skied" beats "not"). Missed days with no final call or answer
    chain into units only with each other. A day before DLOG_START answered from that date on is "skied, no call".
    Skied with no worth number is counted apart ("no number"). Worth is grouped for Tier 3 (and skied, no call) only;
    Tiers 1-2 worth is listed call by call.
  Reading rule (the scorecard's, "Slices" and "First reading" above): groups are tier 3 GO, tier 3 SKIP, final WATCH,
    skied-no-call, missed days, worth by call. Under SLICE_THIN (20) rows a group prints counts only; from 20,
    shares as a description; reading size at READING_ROWS and READING_STORMS (30 rows, 30 units). The Jan 10 2027
    review and the two early looks ("Early looks" above) read counts only. First read at the scorecard's first reading (the first monthly review after the 6"+
    slice reaches reading size; else Apr 30 2027 as a description), in this order: (1) tier 3 GO, share that made
    6"+; (2) tier 3 SKIP, share wrong; (3) missed days, count per state; (4) worth by call, and GO made / not made
    against worth 4-5; (5) answers asked and missing. Every 6" line gives the headline count and the all-resorts
    count apart, never pooled, and the primary grade first with "with in-day snow" beside it, never in its place.
    Tiers 1-2 are listed call by call, never as a rate. Every statement is a DESCRIPTION (ROADMAP §3) at any count:
    calls choose their own days, days of one storm are not independent, and missing answers need not be missing at
    random. No test is defined; one is a later, reviewed change made before the rates it would read.
  Spot-check of live/reported.csv (1 in 10; written to live/reported_check.csv, append only). Drawn: a row with
    kind reported, captured = morning, morning >= DLOG_START, where int(sha256("reported-check-v1|<morning>|
    <resort>").hexdigest()[:8], 16) % 10 == 0 (reproducible; on the 104 such rows on main
    Dec 21, 90 of them before DLOG_START, it draws 8, one of them on Dec 21; `score_forecasts.py --spot-check` prints
    a day's draw). Checked the
    same morning by the scan that wrote it (SCAN.md Write step 3), on a second page, a different page from the one
    the row was read from that shows the same stake, morning and 24 h window (the resort's own report; the avalanche
    center's plot for Rendezvous Bowl). With no such page (Steamboat summit: only the Daily Message gives it, and
    OpenSnow shows mid-mountain) the draw is "unavailable", counted apart and out of the mismatch denominator. Mismatch: the two 24 h numbers differ by 1" or more after both
    are rounded to whole inches (cm x 0.3937), or the page shows no report, or another morning's, where the row says
    reported. "Unreadable" (page down, no number) is counted apart like "unavailable", never as a match. Base and % open are not
    checked. A mismatch corrects nothing by itself: it goes to IMPROVE.md that day with both values, and any
    correction follows reported.csv's own rule. Read at each monthly review as counts (checked, mismatches,
    unreadable, unavailable); a mismatch share is stated from 20 checks, as a description.

The morning pick (Aybars, Dec 23 2026: "why wouldnt we grade a resort that changed?"). Did a change of resort on the ski morning find
more snow than the pick that stood overnight? Its own table under the decision log. It changes no grade, count or call above.
  Written Dec 23 with one day's outcome already known: Dec 22 (Winter Park the evening before, Copper that morning; 6" and 7" reported)
    is what prompted it. That day, and any before PICK_FROM (2026-12-24), is printed and is in no count.
  One boundary: PICK_START, 3:00 am MT on the day (Dec 24 2026, before any /5am row existed; it was the region's cutoff). The early check
    (writer /5am, a code name) runs about 4 am, so its row and a chat's answer to it both fall on the morning side.
  Standing call = the last `call` row for the region that covers the day and is stamped (`issued`, `time`) before PICK_START, whoever
    wrote it, a /5am row never. Standing pick = its first-named resort.
  Day: a day whose standing call is Tier 3 and is a GO or a WATCH for that day, or a SKIP. A GO or WATCH is
    for its best_day alone, or for every day of its window when that is blank (a WATCH only).
  Morning pick = the first-named resort of the last `call` row for the region that covers the day, is Tier 3, has a `writer`
    ending /5am or /chat, and is stamped that same day from PICK_START to before
    PICK_BY (09:00 MT, first chair as in live/timing.csv: later he has seen the hill). No other writer's row is ever one, nor a /5am
    row stamped before PICK_START. A row with no readable time is listed as unreadable ("Decision log") and is on neither side.
  Not always the graded call: that is still the last one, /5am rows aside, before the region's cutoff (05:00 MT in Colorado). A row logged
    from 3:00 to the cutoff is graded; here a chat's is a morning pick, and the call that stood overnight stays the standing one.
  A morning row whose best_day is another day is not a pick for today: it is "put off to another day", whichever resort it names.
  Three kinds: "kept" (the same resort, or SKIP both times): counted, nothing to compare. A chat that keeps the pick logs no row, so
    this counts mostly /5am rows and is never the bottom of a rate. "Skip or put off": a GO or WATCH turned SKIP, a SKIP turned GO
    or WATCH, or any morning row put off to another day. One resort at most is for today: listed with its report, counted apart,
    never compared (staying home is not 0"). "Switched": two resorts, both for today, compared.
  Difference = the morning pick's reported 24 h minus the standing pick's, each at its scored stake (the 6" grade's number), both
    verified reports of that morning. That 24 h includes snow from the day before's lift hours, already skied when he chooses; the
    snow since the lifts closed is printed beside it (below). Either one missing or estimated: not compared and
    said so (waiting for SNOW_GRACE days, then no report).
  Gained = +PICK_GAIN (2") or more, lost = -2" or less, else neither. Why 2": reports are whole inches, so each can be off by half an
    inch and 1" can be rounding alone; 2" cannot. It does not mean 2" is worth a drive, and two resorts' stakes differ in height and wind.
  Beside it, never in the difference: snow since the lifts closed (the resort's own number in live/reported.csv; else to_report, 4 pm
    to 5 am, of the newest live/timing.csv row from before that day, marked "our forecast"; else "not given"), and his answer row.
  Minimum: SLICE_THIN (20) compared switches, ROADMAP §3's thin line; until then counts only, no share. One winter may not get there.
    From 20 a description still, at any count: he switches only on mornings that look worth it, and days of one storm are not independent.
    The totals pool two kinds of switch: the early check's, made about 4 am before most resorts report, and a later chat's, made with the reports
    partly out (so more snow at the new pick is expected, and says little about forecasting).
"""
import csv
import datetime as dt
import hashlib
import json
import math
import re
import pathlib
import statistics as st
import sys
from zoneinfo import ZoneInfo

MT = ZoneInfo("America/Denver")
SCORER = "2026-12-14e"
MIN_STORM = 0.5      # inches of water (site mean) in a run of wet days = a storm worth forecasting
WET_DAY = 0.1        # a day counts as wet at this much water
ALPHA = 0.2          # lo-hi is logged as ~P10-P90, a central 80% interval
FIELDS = ["issued", "site", "start", "end", "water_ml", "water_lo", "water_hi", "snow_ml",
          "conf", "source", "note"]
SNOW_FIELDS = ["snow_lo", "snow_hi", "snow_from", "snow_to"]
SNOW_LEDGER = ["key", "revision", "recorded_utc", "scorer", "issued", "site", "resort", "snow_from", "snow_to",
               "window", "source", "obs_snow", "daily", "provenance", "nbm_snow", "nbm_snapshot", "reason",
               "obs_pw", "pw_daily",   # plot water (Dec 14 2026): appended at the end, blank on older rows
               "method", "writer"]     # forecast labels (Dec 17 2026): appended at the end, blank on older rows
SNOW_GRACE = 3       # days after the last report morning before a missing report makes a row unscorable
LEDGER = ["key", "revision", "recorded_utc", "scorer", "issued", "site", "start", "end", "source",
          "obs_water", "stations", "daily", "snapshots", "nbm", "nbm_method", "nbm_snapshot", "reason",
          "method", "writer"]   # forecast labels (Dec 17 2026): appended at the end, blank on older rows
VERSION_FIELDS = ["method", "writer"]   # forecasts.csv's last two columns (header, "Method and writer")
# Expert and outside-model rows (Dec 17 2026; header, "Expert and outside-model rows"): snow only, never ours.
EXPERT_SOURCES = ("opensnow", "nws", "steenburgh", "linden")
MODEL_SOURCES = ("opensnow-model",)
MODEL_LEAN = ("Built from the page's printed whole-inch ranges (their midpoints, summed), so it leans high: not OpenSnow's exact "
              "forecast.")   # printed in the opensnow-model block; why: pipeline/opensnow_row.py header
HALF_DAYS = "half-days"   # an opensnow-model row's note starts with this, or it never counts (header)
GRID_STEPS = "grid-steps"   # the same for an nws row (header)
REBUILT = "rebuilt"         # in an nws row's note when nws_rows.py --rebuild made it after its issue day (header)
REBUILT_DAYS = (dt.date(2026, 12, 18), dt.date(2026, 12, 21))   # the only issue days such a row may have
COMPARE_SOURCES = EXPERT_SOURCES + MODEL_SOURCES
DAY_SOURCE = "system-day"   # our call for one report morning (header, "Single-morning calls"): its own block, never "system"
DAY_MAX_LEAD = 3
START_SOURCES = ("three-way", "nbm-alone")   # header, "Three-model start"
START_SITES = ("CLN", "JHRV", "STORM", "SCEC2", "CO070")
START_IN, START_VOTES = 3.0, 20
START_METHOD = 12     # from m12 the next report's number starts from the average (header, "Still on the average")
START_NOTE_RE = re.compile(r"^run=(\d{10}) top=([0-9.]+) ")
KNOWN_SOURCES = ("system", "blind") + COMPARE_SOURCES + ("shadow-jh155", DAY_SOURCE) + START_SOURCES   # else listed unscorable (header)
EXPERT_START = dt.date(2026, 12, 18)   # expert and model rows count from this issue date (PR 64's merge day; header)
SOURCE_NAMES = {"opensnow": "OpenSnow Daily Snow author", "nws": "NWS point forecast",
                "steenburgh": "Jim Steenburgh (Alta-Collins)", "linden": "Seth Linden",
                "opensnow-model": "OpenSnow per-resort model (snow-summary)"}
# Jackson Hole headline shadow (Dec 21 2026; header, "Jackson Hole headline shadow"): its own block, never ours.
SHADOW_SOURCE = "shadow-jh155"
SHADOW_SITE, SHADOW_STAKE = "JHRV", "jacksonhole"
SHADOW_SCALE, SHADOW_LO, SHADOW_HI = 1.55, 6.0, 12.0
SHADOW_RUN_HOUR = 6                      # UTC cycle of the issue date; never another
SHADOW_MORNINGS = (2, 3)                 # report mornings D+2 and D+3
SHADOW_START = dt.date(2026, 12, 22)     # rows issued from the day after the decision count
SHADOW_ROWS = 20                         # no value under it (the reading rule)
SHADOW_SEED, SHADOW_BOOT = 20261221, 10000
# Decision log (header, "Decision log"): what he decided, never an amount.
REST_FROM = dt.date(2026, 12, 26)         # rows issued from here that outlast the storm they fell in don't widen it (header, "What is left of a storm")
STANDING_START = None                    # MT day of the first graded 7 pm cutoff, or None: off (header, "Standing forecast")
SLOTS = {"am": "overnight", "mid": "morning", "pm": "afternoon"}   # a day's updates and the names shown, in their order, which is also their order as text
LABEL = r"(, morning|, afternoon|, evening)?"                          # what follows the date in a section's heading; none: the overnight one's
UPDATE_RUNS = (*SLOTS, "5am")            # writer runs of the updates and the early check
FIVE_RUN = "5am"
GRADED = "7 pm"
SERIES = {GRADED: (1, dt.time(19)), "7 am": (1, dt.time(7)),                                   # days before a row's first morning, MT clock
          "lead 2-3": (3, dt.time(19)), "lead 4-7": (5, dt.time(19))}                            # two more, named as their lead slices
STANDING_PAIRS = 20                      # no error is printed under it
STANDING_LIST = 20                       # lines of one kind on the scorecard; standing_rows.csv has them all
NBM_MAX_AGE_H = 12                       # an NBM fetched longer before the cutoff is no baseline: the lane was down
UPDATE_HOURS = {"am": (dt.time(4), dt.time(9)), "mid": (dt.time(9), dt.time(13, 15)), "pm": (dt.time(13, 15), dt.time.max)}   # MT
UPDATE_BY = {"am": dt.time(7), "mid": dt.time(11, 30), "pm": dt.time(15, 30)}              # later than this is late
UPDATE_DUE = {"am": 7, "mid": 13, "pm": 16}   # MT hour by which that day's update must be in (missed-run alert; app.js oldWords). A short update has none
PM_EARLY_FROM, PM_DUE_BEFORE = dt.date(2026, 12, 28), 20      # the first day the afternoon update is asked for by 4 pm; before it, while it ran about 4:35 pm, by 8 pm (app.js too)
SHORT = "short"                          # writer run of a short update (SCAN-SHORT.md; header, "Short updates")
NIGHT = dt.time(21)                      # MT; from here a short update's row or call never counts for the next day (header, "Short updates")
DLOG_START = dt.date(2026, 12, 21)       # the day PR 97 merged; rows issued earlier are not counted
DLOG_CALLS = ("GO", "WATCH", "SKIP")
PICK_FROM = dt.date(2026, 12, 24)        # mornings from here count (header, "The morning pick"); earlier ones are only printed
PICK_GAIN, PICK_START, PICK_BY = 2.0, 3, 9   # inches; MT hours
DLOG_MISSING = 7                         # days after an asked-about day before no answer is "missing"
DLOG_CUTOFF = "05:00"                    # MT, for a region with no report_mt
DLOG_MAX_DAYS = 200                      # typo guard: a ski day further than this from its issue date is a bad date
DLOG_CHECK = ("match", "mismatch", "unreadable", "unavailable")
SHADOW_NOTE_RE = re.compile(r"(?:^|\s)nbm06z=([0-9]+(?:\.[0-9]+)?)(?:\s|$)")


def source_of(r):
    return (r.get("source") or "system").strip() or "system"


def is_rebuilt(r):
    """An nws row made after its issue day by nws_rows.py --rebuild (header, "Start")."""
    return source_of(r) == "nws" and f"; {REBUILT} " in (r.get("note") or "")


def rebuilt_day(day):
    return REBUILT_DAYS[0] <= day <= REBUILT_DAYS[1]


def is_compare(r):
    return source_of(r) in COMPARE_SOURCES


def is_shadow(r):
    return source_of(r) == SHADOW_SOURCE


def is_start(r):
    return source_of(r) in START_SOURCES


def start_in_note(r, what="start"):
    """Alta's start with the Weather Service in, off the note of a row three_way.py logged (its header, ALTA), or None. what: "after" for the report after next."""
    m = re.search(rf" {what}=(\d+\.\d+)(?= |$)", r.get("note") or "")
    return num(m[1]) if m else None


def is_day(r):
    return source_of(r) == DAY_SOURCE


def run_of(r):
    """The run in a row's writer label (<model>/<run>, or <model>/<run>@HH:MM)."""
    return (r.get("writer") or "").strip().rpartition("/")[2].partition("@")[0]


def clock(t):
    """A time as the page writes it: "4:41 pm"."""
    return t.strftime("%I:%M %p").lstrip("0").lower()


def short_slot(t, day):
    """A short update's place among the day's, as text: that of the update before it, then its clock ("mid+12:41", "pm+16:52"), so sorted text is in order of time.
    The update before it goes by standard time: the runs come an hour later on the clock in daylight time."""
    at = dt.datetime.combine(dt.date.fromisoformat(str(day)), t, MT)
    return max((u for u, (first, _) in UPDATE_HOURS.items() if (at - at.dst()).time() >= first), default="") + f"+{t:%H:%M}"


def slot(r):
    """Which of the day's updates logged a row: "am", "mid" or "pm" (SLOTS), before the start or from it; short_slot() for a short one. Any other run's row (a chat's) counts as "am"."""
    if run_of(r) == SHORT:
        return short_slot(logged_time(r) or dt.time(23, 59), r["issued"].strip())
    return {"morning": "mid", "mid": "mid", "afternoon": "pm", "pm": "pm"}.get(run_of(r), "am")


def label_slot(label):
    """The update a heading's LABEL names."""
    return "am" if not label else "mid" if label == ", morning" else "pm"


def in_updates(issued):
    """True for a row issued on or after STANDING_START (header, "Standing forecast"); False while it is unset, or for no date."""
    try:
        return STANDING_START is not None and d(str(issued or "")) >= STANDING_START
    except ValueError:
        return False


def started(now):
    return STANDING_START is not None and now.astimezone(MT).date() >= STANDING_START


def update_written(text):
    """(day ISO, slot) of the newest update live/overview.md names: `## Overall (YYYY-MM-DD)`, or `(YYYY-MM-DD, morning)`, `(YYYY-MM-DD, afternoon)` once
    a later one has rewritten it. None if there is none."""
    return max(((day, label_slot(label)) for day, label in
                re.findall(rf"^## Overall \((\d{{4}}-\d\d-\d\d){LABEL}\)\s*$", text or "", re.M)), default=None)


def update_due(now):
    """(day ISO, slot) of the newest update that should be in by now (UPDATE_DUE)."""
    t = now.astimezone(MT)
    late = [u for u, h in UPDATE_DUE.items() if t.hour >= (PM_DUE_BEFORE if u == "pm" and t.date() < PM_EARLY_FROM else h)]
    return (t.date().isoformat(), late[-1]) if late else ((t.date() - dt.timedelta(1)).isoformat(), "pm")


def too_late(run, issued, t, first):
    """True for a short update's number or call logged from NIGHT on whose first day is the next one (header, "Short updates")."""
    return run == SHORT and t >= NIGHT and first <= issued + dt.timedelta(1)


def late_row(r):
    """too_late() for a row of live/forecasts.csv, by its first report morning."""
    try:
        return run_of(r) == SHORT and too_late(SHORT, d(r["issued"]), logged_time(r) or dt.time(23, 59), snow_window(r)[0])
    except (KeyError, ValueError):
        return False


def late_call(c, day):
    """too_late() for a read decision row (dlog_row) and one of its ski days."""
    return too_late(run_of(c), c["issued"], c["at"].astimezone(MT).time(), day)


def split_slips(rows):
    """(rows to score, slips) of live/forecasts.csv: an update's row dated before the start, any 5am row (header, "Logging"), or late_row()."""
    slip = lambda r: run_of(r) == FIVE_RUN or run_of(r) in UPDATE_RUNS and not in_updates(r.get("issued")) or late_row(r)   # noqa: E731
    return [r for r in rows if not slip(r)], [r for r in rows if slip(r)]


# ---------------------------------------------------------------- the standing forecast (header)
def logged_time(r):
    m = re.search(r"@([01]\d|2[0-3]):([0-5]\d)$", (r.get("writer") or "").strip())
    return dt.time(int(m[1]), int(m[2])) if m else None


def logged_at(r):
    """When a row was logged, UTC. No time: the end of its issue day."""
    return dt.datetime.combine(d(r["issued"]), logged_time(r) or dt.time(23, 59), MT).astimezone(dt.timezone.utc)


def cutoff(first, series):
    days, clock = SERIES[series]
    return dt.datetime.combine(first - dt.timedelta(days), clock, MT).astimezone(dt.timezone.utc)


def has_snow(r):
    return any((r.get(k) or "").strip() for k in ("snow_ml", "snow_lo", "snow_hi"))


def has_water(r):
    return not not_numbers(r, ("water_ml", "water_lo", "water_hi"))


def ranged(r):
    lo, hi = num(r.get("snow_lo")), num(r.get("snow_hi"))
    return snow_window(r)[2] == "explicit" and lo is not None and hi is not None and lo <= hi


def share_morning(x, y):
    return x[0] <= y[1] and y[0] <= x[1]


def saved_updates(main_dir):
    """[(when saved, UTC, from the name the code gave it; its content)] of live/updates/ (save_update.py), oldest first."""
    out = []
    for p in sorted((main_dir / "live" / "updates").glob("????-??-??-????.json")):
        try:
            out.append((dt.datetime.strptime(p.stem, "%Y-%m-%d-%H%M").replace(tzinfo=MT).astimezone(dt.timezone.utc), json.loads(p.read_text(encoding="utf-8"))))
        except ValueError:
            continue
    return out


def update_ran(day, run, rows, saved):
    """The MT clock time one of the day's updates (SLOTS) ran, or None (header, "Did the second update help?")."""
    lo, hi = UPDATE_HOURS[run]
    times = [logged_time(r) for r in rows if run_of(r) == run and r["issued"] == day.isoformat() and logged_time(r)]
    times += [t.time() for t, u in ((t.astimezone(MT), u) for t, u in saved) if t.date() == day and u.get("written") == day.isoformat() and not u.get(SHORT)]
    return min((t for t in times if lo <= t < hi), default=None)


def on_time(ran, run):
    return ran is not None and ran <= UPDATE_BY[run]


def standing(rows, series=GRADED, usable=has_snow, source="system", why=None):
    """{row index: its cutoff} of the rows graded in one series: morning by morning, the newest row that starts on it and was logged by its cutoff,
    unless a graded row covers it. why, a dict, gains the reason of every other row of that source: {row index: text}."""
    sites, out, why = {}, {}, {} if why is None else why
    for i, r in enumerate(rows):
        if source_of(r) == source and not unreadable(r) and usable(r):
            first, last = snow_window(r)[:2]
            sites.setdefault(r["site"], {}).setdefault(first, []).append((logged_at(r), i, last))
    for by_first in sites.values():
        end = by = None   # the last morning graded so far, and the row that covers it
        for first, xs in sorted(by_first.items()):
            cut = cutoff(first, series)
            why |= {i: "logged after the cutoff" for t, i, _ in xs if t > cut}
            xs = sorted(x for x in xs if x[0] <= cut)
            if end and first <= end:
                why |= {i: f"shares a morning with a graded row, {span(rows[by])}" for _, i, _ in xs}
            elif xs:
                why |= {i: "replaced by a newer row" for _, i, _ in xs[:-1]}
                _, by, end = xs[-1]
                out[by] = cut
    return {i: cut for i, cut in out.items() if in_updates(cut.astimezone(MT).date().isoformat())}


def span(r):
    first, last, _ = snow_window(r)
    return f"{first}..{last}: {r['snow_ml']} ({r['snow_lo']}-{r['snow_hi']})"


def cutoff_snapshot(flow_dir, cut, now):
    """The issue-record shape, {"nbm": {"snapshot": stem}}, of the newest NBM fetched by the cutoff; None until an hour after it (a fetch takes a
    few minutes to be published), or if none is from the NBM_MAX_AGE_H hours before."""
    if not flow_dir or now < cut + dt.timedelta(hours=1):
        return None
    lo, hi = (t.strftime("%Y%m%d%H%M") for t in (cut - dt.timedelta(hours=NBM_MAX_AGE_H), cut))
    stem = max((p.stem for p in (flow_dir / "runs" / "nbm").glob("*.json") if lo <= p.stem <= hi), default=None)
    return stem and {"nbm": {"snapshot": stem}}


def standing_view(rows, scored, series, main_dir, flow_dir, now, frozen, water=False, source="system"):
    """The scored rows of one series, each a copy that counts on its own, with its cutoff's NBM. frozen (nbm_standing.json) gains the
    NBM of every row whose cutoff has passed, scored or not."""
    if not started(now):
        return []
    points, plumes, by_i, out = fcst_points(main_dir), plume_points(main_dir), {x["_i"]: x for x in scored}, []
    for i, cut in standing(rows, series, has_water if water else has_snow, source).items():
        r, (first, last, _) = rows[i], snow_window(rows[i])
        window = (r["start"], r["end"]) if water else (first.isoformat(), last.isoformat())
        key = "|".join(("water" if water else "snow", r["site"], *window, f"{cut:%Y%m%d%H%M}"))
        if key not in frozen:
            rec = cutoff_snapshot(flow_dir, cut, now)
            v = rec and (nbm_for(r, flow_dir, rec) if water else nbm_snow_for(r, flow_dir, rec, first, last))
            if v and not (water and v[1] != "matched"):
                frozen[key] = {"value": v[0], "snapshot": v[-1], **snapshot_point(flow_dir, v[-1], r["site"], water_read if water else lambda x: x)}
        x, nb = by_i.get(i), frozen.get(key, {})
        if x is None:
            continue
        nbm = nb.get("value")
        gauge = water and nbm is not None and r["site"] in plumes and nb.get("point") == plumes[r["site"]]
        err = None if nbm is None else round(nbm - (x["obs_water"] if water else x["obs_snow"]), 2 if water else 1)
        t = logged_time(r)
        out.append({**x, "series": series, "cutoff": cut, "counted": x.get("eligible", True), "same_day_revision": False, "lead": SERIES[series][0],
                    "logged": f"{r['issued']} " + (f"{t:%H:%M} {run_of(r)}, {(cut - logged_at(r)).total_seconds() / 3600:.0f} h old" if t else "(no time)"),
                    "nbm_err": err, "nbm_old_point": nbm is not None and not gauge and old_point(points, r["site"], nb.get("point")),
                    **({"nbm": nbm, "nbm_method": "matched", "nbm_gauge_check": gauge} if water else {"nbm_snow": nbm})})
    return out


def unknown_source(r):
    """The reason a row's source is not one the scorer knows, or None. Blank = system."""
    if source_of(r) in KNOWN_SOURCES:
        return None
    return f"unknown source {source_of(r)!r} (known: {', '.join(KNOWN_SOURCES)}); not scored"


def fcst_points(main_dir):
    """{site: "lat lon"} of the sites whose NBM and NWS forecasts moved to the resort (header, "Forecast point")."""
    try:
        sites = json.loads((main_dir / "pipeline" / "flow.json").read_text())["sites"]
    except Exception:
        return {}
    return {s["code"]: point_text({"point": s["fcst_point"]}) for s in sites if s.get("fcst_point")}


def point_text(stored):
    """The point a stored NBM or NWS site was read at, "lat lon"; "" when it names none (the plume site)."""
    p = (stored or {}).get("point")
    return f"{p['lat']} {p['lon']}" if p else ""


def old_point(points, site, text):
    """True if a value read at `text` (point_text) is from before the site's forecast point moved."""
    return site in points and (text or "") != points[site]


def nws_old_point(points, r):
    m = re.search(r"; point (\S+ \S+);", r.get("note") or "")
    return source_of(r) == "nws" and old_point(points, r["site"], m and m[1])


def plume_points(main_dir):
    """{site: "lat lon"} of the plume site of each site in fcst_points: where its gauge_check is read."""
    try:
        sites = json.loads((main_dir / "pipeline" / "flow.json").read_text())["sites"]
    except Exception:
        return {}
    return {s["code"]: point_text({"point": s}) for s in sites if s.get("fcst_point")}


def water_read(site):
    """The part of a stored NBM site that water is scored on: its gauge_check where the run has the key (null = no
    value, never the resort's), else the site itself."""
    return (site["gauge_check"] or {}) if "gauge_check" in site else site


def by_point(paired, cell):
    """An NBM cell: cell(rows at the current point), then the gauge-check (water only) and old-point rows, each apart.
    Never one mean over two of them."""
    old = [x for x in paired if x.get("nbm_old_point")]
    gauge = [x for x in paired if x.get("nbm_gauge_check")]
    new = [x for x in paired if not x.get("nbm_old_point") and not x.get("nbm_gauge_check")]
    parts = [cell(new)] if new else [] if gauge else ["no NBM pairs"]
    return "; ".join(parts + ([f"at the plume site (gauge check): {cell(gauge)}"] if gauge else [])
                     + ([f"at the old NBM point: {cell(old)}"] if old else []))


def gauge_check_lines(xs):
    """The legend for by_point's gauge-check part; nothing when no row has one."""
    g = [x for x in xs if x.get("nbm_gauge_check")]
    return ["", f"Gauge check: {len(g)} row(s) at {', '.join(sorted({x['site'] for x in g}))} are compared with NBM water read at "
            "the plume site, where RRFS and HRRR are read, not at the resort. The resort read's water is beside it under "
            "\"NBM water at two points\"; NBM snow is always the resort read."] if g else []


def old_point_lines(xs):
    """The legend for by_point's second part; nothing when no row has one."""
    old = [x for x in xs if x.get("nbm_old_point")]
    return ["", f"Old NBM point: {len(old)} row(s) at {', '.join(sorted({x['site'] for x in old}))} have an NBM value read at "
            "the plume site, 6 to 8 km from the resort, before the lane moved to the resort (`pipeline/flow.json` "
            "`fcst_point`). They are compared apart, never averaged with the rest."] if old else []


def d(s):
    return dt.date.fromisoformat(s.strip())


def key_of(r):
    """The water ledger's key; snow adds the report mornings (snow_key)."""
    return "|".join(r[k] for k in ("issued", "site", "start", "end", "source"))


def snow_key(r, first, last):
    return f"{key_of(r)}|{first}|{last}"


def snow_entry_key(e):
    """A stored snow ledger entry's snow_key. One written before the mornings were in the key gets them from its own
    columns; the file is not touched."""
    tail = f"|{e.get('snow_from') or ''}|{e.get('snow_to') or ''}"
    return e["key"] if e["key"].endswith(tail) else e["key"] + tail


def unreadable(r):
    """Why nothing on this row can be scored, or None (header, "Rows that can't be read")."""
    if not r["site"].strip():
        return "site is blank"
    for k in ("issued", "start", "end"):
        try:
            d(r[k])
        except ValueError:
            return f"{k} {r[k]!r} is not a date"
    return "start is after end" if d(r["start"]) > d(r["end"]) else None


def not_numbers(r, fields):
    """The fields that hold no usable amount, as text: 'water_ml blank, water_lo 'x' not an amount'. Empty when all do."""
    return ", ".join(f"{k} {r[k]!r} not an amount" if (r.get(k) or "").strip() else f"{k} blank"
                     for k in fields if num(r.get(k)) is None)


def revision_note(i, revs):
    return "same-day revision, not counted: " if i in revs else ""


def call_key(r):
    """What makes two rows the same call (header, "Same-day revisions"). Finer than key_of: it has the report mornings."""
    return (source_of(r),) + tuple((r.get(k) or "").strip() for k in ("issued", "site", "start", "end", "snow_from", "snow_to"))


def counted_rows(rows, key):
    """{key(row): index of the row that counts}: the last one a `morning` update logged, else the first, a `short` one only where there is no other (header,
    "Same-day revisions"). A row whose key is None is left out."""
    out = {}
    for i, r in enumerate(rows):
        k = key(r)
        if k is not None and (k not in out or run_of(r) == "morning" or run_of(rows[out[k]]) == SHORT != run_of(r)):
            out[k] = i
    return out


def same_day_revisions(rows):
    """{index of a row that doesn't count: index of the counted row with its key, before or after it}, for our rows (system, blind, system-day) only."""
    key = lambda r: call_key(r) if source_of(r) in ("system", "blind", DAY_SOURCE) else None   # noqa: E731
    counted = counted_rows(rows, key)
    return {i: counted[k] for i, k in enumerate(map(key, rows)) if k is not None and counted[k] != i}


def not_counted(rows):
    """The rows of ours that don't count: same_day_revisions(), and a `short` update's row whose window isn't in the day's other rows but shares a morning with one of
    them for the same site and source (header, "Short updates")."""
    out, at = set(same_day_revisions(rows)), lambda r: (source_of(r), r["issued"].strip(), r["site"].strip())   # noqa: E731
    held = {}
    for i, r in enumerate(rows):
        if source_of(r) in ("system", "blind", DAY_SOURCE) and run_of(r) != SHORT and not unreadable(r):
            held.setdefault(at(r), []).append(snow_window(r)[:2])
    return out | {i for i, r in enumerate(rows) if run_of(r) == SHORT and not unreadable(r) and any(share_morning(snow_window(r)[:2], w) for w in held.get(at(r), []))}


def load_obs(obs_dir):
    """Merge daily snapshots: per station, date -> water / depth (newest snapshot wins), plus which
    snapshot each water value came from."""
    water, depth, site_of, src = {}, {}, {}, {}
    for f in sorted((obs_dir / "daily").glob("*.json")):
        try:
            snap = json.loads(f.read_text())
        except Exception:
            continue
        for trip, s in snap.get("stations", {}).items():
            site_of[trip] = s.get("site")
            for k, v in (s.get("daily_water") or {}).items():
                if v is not None:
                    water.setdefault(trip, {})[k] = v
                    src.setdefault(trip, {})[k] = f.stem
            for k, v in (s.get("daily_depth") or {}).items():
                if v is not None:
                    depth.setdefault(trip, {})[k] = v
    last_day = max((max(w) for w in water.values() if w), default=None)
    return water, depth, site_of, src, (d(last_day) if last_day else None)


def site_series(site, water, site_of):
    """Mean daily water across a site's stations, on dates any station has (for the missed-storm list)."""
    trips = [t for t, s in site_of.items() if s == site]
    out = {}
    for k in {k for t in trips for k in water.get(t, {})}:
        vals = [water[t][k] for t in trips if k in water.get(t, {})]
        out[k] = sum(vals) / len(vals)
    return out


def window_obs(stations, water, src, start, end):
    """Site water for the window from a FIXED station set: (total, daily, snapshots, reason).
    Any station missing any day -> (None, ..., reason)."""
    days = [(start + dt.timedelta(n)).isoformat() for n in range((end - start).days + 1)]
    if not stations:
        return None, {}, [], "no SNOTEL station mapped to this site"
    daily, snaps = {}, set()
    for t in stations:
        for x in days:
            if x not in water.get(t, {}):
                return None, {}, [], f"no water for {t} on {x}"
            daily.setdefault(t, {})[x] = water[t][x]
            snaps.add(src[t][x])
    total = sum(sum(daily[t].values()) for t in stations) / len(stations)
    return round(total, 2), daily, sorted(snaps), None


def depth_gain(stations, depth, start, end):
    """Rough: max depth in the window minus depth the day before. Settling makes this low-biased."""
    gains = []
    for t in stations:
        dd = depth.get(t, {})
        before = dd.get((start - dt.timedelta(1)).isoformat())
        inside = [dd.get((start + dt.timedelta(n)).isoformat()) for n in range((end - start).days + 1)]
        inside = [x for x in inside if x is not None]
        if before is not None and inside:
            gains.append(max(inside) - before)
    return round(sum(gains) / len(gains), 1) if gains else None


def issue_record(main_dir, issued):
    try:
        return json.loads((main_dir / "live" / "briefs" / f"{issued}.inputs.json").read_text())
    except Exception:
        return None


def issued_snapshot(rec):
    """Only the recorded snapshot can establish which NBM run to compare."""
    nbm = rec.get("nbm") if isinstance(rec, dict) else None
    stem = nbm.get("snapshot") if isinstance(nbm, dict) else None
    return stem if isinstance(stem, str) and len(stem) == 12 and stem.isdigit() else None


def snapshot_point(flow_dir, stem, site, read=lambda x: x):
    """{"point": "lat lon"} of a site in a stored NBM run, or {} (header, "Forecast point"): frozen with its value.
    read = water_read for a water value."""
    text = point_text(read(json.loads((flow_dir / "runs" / "nbm" / f"{stem}.json").read_text())["sites"][site]))
    return {"point": text} if text else {}


def nbm_for(row, flow_dir, rec):
    """Return (value, method, snapshot) or None. Never substitute another run."""
    stem = issued_snapshot(rec)
    if not flow_dir or not stem:
        return None
    try:
        data = json.loads((flow_dir / "runs" / "nbm" / f"{stem}.json").read_text())
    except Exception:
        return None
    site = water_read(data.get("sites", {}).get(row["site"]) or {})
    start, end = d(row["start"]), d(row["end"])
    hw = site.get("hourly_water")
    if hw and hw.get("in"):
        t0 = dt.datetime.fromisoformat(hw["t0"].replace("Z", "+00:00"))
        a = dt.datetime.combine(start, dt.time(0), MT)
        b = dt.datetime.combine(end + dt.timedelta(1), dt.time(0), MT)
        vals = [v for i, v in enumerate(hw["in"]) if a < t0 + dt.timedelta(hours=i) <= b]
        # Count elapsed hours, including 23/25-hour Denver days.
        need = round((b.timestamp() - a.timestamp()) / 3600)
        if len(vals) == need and all(v is not None for v in vals):
            return round(sum(vals), 2), "matched", stem
        return None
    by_morning = {x["morning"]: x.get("water_in") for x in site.get("days") or []}
    mornings = [(start + dt.timedelta(n + 1)).isoformat() for n in range((end - start).days + 1)]
    if any(by_morning.get(m) is None for m in mornings):
        return None
    return round(sum(by_morning[m] for m in mornings), 2), "shifted", stem


def find_storms(series, since, until):
    """Runs of wet days summing to MIN_STORM or more, ending on or before `until`."""
    storms, run = [], []
    day = since
    while day <= until:
        v = series.get(day.isoformat())
        if v is not None and v >= WET_DAY:
            run.append((day, v))
        else:
            if run and sum(x[1] for x in run) >= MIN_STORM:
                storms.append((run[0][0], run[-1][0], round(sum(x[1] for x in run), 2)))
            run = []
        day += dt.timedelta(1)
    if run and sum(x[1] for x in run) >= MIN_STORM and run[-1][0] < until:
        storms.append((run[0][0], run[-1][0], round(sum(x[1] for x in run), 2)))
    return storms


def interval_score(lo, hi, obs, alpha=ALPHA):
    """Gneiting & Raftery (2007) interval score for a central (1-alpha) interval: width plus 2/alpha
    times the miss distance. Lower is better."""
    return (hi - lo) + (2 / alpha) * max(lo - obs, 0) + (2 / alpha) * max(obs - hi, 0)


def pct(n, k):
    return f"{100 * k / n:.0f}%" if n else "—"


def upgrade_header(path, fields):
    """Append-only ledgers gain columns at the end: replace only the header's text, never a row, and keep
    the file's own line endings byte for byte."""
    if not path.exists():
        return
    raw = path.read_bytes()
    head, sep, rest = raw.partition(b"\n")
    eol = b"\r" if head.endswith(b"\r") else b""
    old, want = head.rstrip(b"\r").decode(), ",".join(fields)
    if old != want and want.startswith(old):
        path.write_bytes(want.encode() + eol + sep + rest)


def read_ledger(path):
    if not path.exists():
        return []
    with path.open() as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- snow at the resort
def load_resorts(main_dir):
    """(site code -> scored slug, site code -> [slugs shown beside it], slugs whose water is scored) from
    pipeline/obs.json "reports". A slug is a resort's headline (alta) or a named stake
    (jacksonhole-rendezvous-bowl). Plot water is used only for a stake marked `"water": true`: a logged
    swe_24h alone does not opt a stake in (its hours may not match the snow report's)."""
    try:
        cfg = json.loads((main_dir / "pipeline" / "obs.json").read_text())
    except Exception:
        return {}, {}, set()
    out, beside, water = {}, {}, set()
    for code, reps in (cfg.get("reports") or {}).items():
        for r in reps:
            if r.get("water") is True and r.get("slug"):
                water.add(r["slug"])
            if r.get("primary") and r.get("slug"):
                out[code] = r["slug"]
            elif r.get("compare") and r.get("slug"):
                beside.setdefault(code, []).append(r["slug"])
    return out, beside, water


def stakes_apart(a, b):
    """Two stakes for the same mornings differ enough to say so: 4 in or more, and a third of the larger."""
    return abs(a - b) >= 4 and abs(a - b) >= max(a, b) / 3


def load_reported(main_dir):
    """(resort, morning) -> {"snow", "kind", "window", "swe", "since_close"}. Append-only file; the last row for a key wins,
    including a correction with a blank or invalid snow value: that morning then has no report (snow None).
    "since_close" = snow_since_close, None where blank or the row is older than the column: shown, never scored."""
    p = main_dir / "live" / "reported.csv"
    out = {}
    if not p.exists():
        return out
    with p.open() as f:
        for r in csv.DictReader(line for line in f if not line.startswith("#")):
            try:
                v = num(r["snow_24h"])
                day = d(r["morning"]).isoformat()
            except Exception:
                continue
            close = num(r.get("snow_since_close")) if v is not None else None
            out[(r["resort"].strip(), day)] = {"snow": v, "kind": (r.get("kind") or "").strip().lower(),
                                               "window": (r.get("window") or "").strip().lower(),
                                               "swe": num(r.get("swe_24h")) if v is not None else None,
                                               "since_close": close if close is not None and close <= v else None}
    return out


def num(x):
    """A finite, nonnegative number or None. NaN, infinities and negatives are not amounts of snow or water."""
    try:
        v = float(x)
    except Exception:
        return None
    return v if math.isfinite(v) and v >= 0 else None


def snow_window(r):
    """(first report morning, last, "explicit" | "derived"). Derived = the mornings after each water day."""
    a, b = (r.get("snow_from") or "").strip(), (r.get("snow_to") or "").strip()
    try:
        if a and b and d(a) <= d(b):
            return d(a), d(b), "explicit"
    except ValueError:
        pass
    return d(r["start"]) + dt.timedelta(1), d(r["end"]) + dt.timedelta(1), "derived"


def snow_obs(resort, reported, first, last):
    """(total, daily, provenance, reason). Every morning must be there and not an OpenSnow estimate.
    provenance: morning -> "kind/window", e.g. "reported/report"."""
    daily, prov = {}, {}
    for n in range((last - first).days + 1):
        x = (first + dt.timedelta(n)).isoformat()
        rep = reported.get((resort, x))
        if rep is None:
            return None, {}, {}, f"no {resort} report for {x}"
        if rep["snow"] is None:
            return None, {}, {}, f"{resort} {x}: latest row has no valid snow amount"
        if rep["kind"] not in ("reported", "history"):
            return None, {}, {}, f"{resort} {x} is {rep['kind'] or 'unlabelled'}, not a resort report"
        daily[x] = rep["snow"]
        prov[x] = f"{rep['kind']}/{rep['window'] or 'unstated'}"
    return round(sum(daily.values()), 1), daily, prov, None


def plot_water(resort, reported, first, last):
    """(total, daily) of the water the same stake reported for the same mornings, or (None, {}) unless
    every morning has one. Only some stakes report water (the avalanche-center plots at Jackson)."""
    daily = {}
    for n in range((last - first).days + 1):
        x = (first + dt.timedelta(n)).isoformat()
        v = (reported.get((resort, x)) or {}).get("swe")
        if v is None:
            return None, {}
        daily[x] = v
    return round(sum(daily.values()), 3), daily


def ratio(snow, water):
    return round(snow / water, 1) if snow is not None and water and water > 0 else None


def plot_water_text(x):
    """What we called and what the stake reported, with the signed error and both ratios where defined.
    Descriptive only: a water call inside its range does not show the ratio was the problem (a 3 in call
    on 0.24 in against 5 in on 0.40 in has the same 12.5:1 both times), so no cause is named."""
    if x["obs_pw"] is None:
        return "—"
    fell = f"{x['obs_pw']:g}\""
    fr = f"{x['obs_ratio']:g}:1" if x["obs_ratio"] else "ratio n/a"
    if not x["pw_ranged"]:
        return f"no call → {fell} ({fr})"
    cr = f"{x['fc_ratio']:g}:1" if x["fc_ratio"] else "ratio n/a"
    where = "in range" if x["pw_hit"] else "out of range"
    return (f"{x['pw_ml']} ({x['pw_lo']}-{x['pw_hi']}) → {fell}, error {x['pw_err']:+.2f}\", {where}; "
            f"called {cr}, fell {fr}")


def verified_report(prov):
    """Counts toward a rate only when every morning was read as the resort's report that morning, on the
    stake's own 24 h. History-panel fills and other accumulation windows are shown, never counted."""
    return bool(prov) and all(v == "reported/report" for v in prov.values())


def nbm_snow_for(row, flow_dir, rec, first, last):
    """(value, snapshot) from the issued snapshot only, every morning present, or None."""
    stem = issued_snapshot(rec)
    if not flow_dir or not stem:
        return None
    try:
        data = json.loads((flow_dir / "runs" / "nbm" / f"{stem}.json").read_text())
    except Exception:
        return None
    by_morning = {x["morning"]: x.get("snow_in") for x in (data.get("sites", {}).get(row["site"]) or {}).get("days") or []}
    mornings = [(first + dt.timedelta(n)).isoformat() for n in range((last - first).days + 1)]
    if any(by_morning.get(m) is None for m in mornings):
        return None
    return round(sum(by_morning[m] for m in mornings), 1), stem


def storms_of(xs, a, b):
    """Group rows into storms: same site and source, windows that overlap or touch. xs carry dates at a, b."""
    out = []
    for site_src in sorted({(x["site"], x.get("source") or "system") for x in xs}):
        mine = sorted((x for x in xs if (x["site"], x.get("source") or "system") == site_src), key=lambda x: x[a])
        cur, end = [], None
        for x in mine:
            if cur and x[a] > end:
                out.append(cur)
                cur, end = [], None
            cur.append(x)
            end = x[b] if end is None else max(end, x[b])
        if cur:
            out.append(cur)
    return out


def final_calls(xs, a, b, until=None):
    """(storms, final calls). A storm's final call is the last row issued before the storm's first day
    that covers the whole storm. A storm with only narrower or mid-storm updates has none and is left
    out of the final-call rate (ChatGPT review of PR 6: a Dec 14 update for Dec 15-16 must not stand in
    for a Dec 14-16 storm). A row with "usable" False still belongs to its storm but can't be the final call (header,
    "Water final call"). A row for what is left of a falling storm that also runs past its end neither widens it nor joins it to the next (header,
    "What is left of a storm"). until: leave out storms whose first day is later (header, "Standing forecast", Start)."""
    storms, finals = [], []
    same = lambda x, y: (x["site"], x.get("source") or "system") == (y["site"], y.get("source") or "system")   # noqa: E731
    grew = lambda x: d(x["issued"]) >= REST_FROM and any(same(x, y) and d(y["issued"]) < y[a] <= d(x["issued"]) and y[a] <= x[a] <= y[b] < x[b] for y in xs)   # noqa: E731
    for s in storms_of([x for x in xs if not grew(x)], a, b):
        lo, hi = min(x[a] for x in s), max(x[b] for x in s)
        whole = [x for x in s if x[a] == lo and x[b] == hi and d(x["issued"]) < lo]
        ok = [x for x in whole if x.get("usable", True)]
        last = max(ok, key=lambda x: (x["issued"], x.get("_i", 0)), default=None)   # same day: the later line
        if until is not None and lo > until:
            continue
        storms.append(s)
        finals += [last] if last else []
    return storms, finals


def water_note(w, snow_err):
    """How the SNOTEL water call on the same row did. A description, not a cause: the station is off the
    hill at several sites and its days are calendar days, not report mornings."""
    if w is None:
        return "water not scored"
    if w["hit"]:
        return "water in range"
    if (w["err"] > 0) == (snow_err > 0):
        return "water also " + ("over" if snow_err > 0 else "under") + "-forecast"
    return "water missed the other way"


def score_snow(rows, main_dir, obs_dir, flow_dir, now, water_by_i, tag=""):
    """Returns (scored, waiting, unscorable, windows). Writes the snow ledger and frozen NBM snow (tag names a separate
    set of files: "_day" for the single-morning calls).
    windows: every logged row with its own snow range and mornings, scored or not, so storms are grouped
    on what was issued, not on what happened to be scorable (ChatGPT review of PR 6)."""
    (resorts, beside, water_ok), reported = load_resorts(main_dir), load_reported(main_dir)
    today = now.astimezone(MT).date()
    frozen_p = obs_dir / "scores" / f"nbm_snow{tag}_frozen.json"
    frozen = json.loads(frozen_p.read_text()) if frozen_p.exists() else {}
    ledger_p = obs_dir / "scores" / f"snow{tag}_ledger.csv"
    upgrade_header(ledger_p, SNOW_LEDGER)
    latest = {snow_entry_key(e): e for e in read_ledger(ledger_p)}
    new_entries, scored, waiting, unscorable, windows = [], [], [], [], []
    revs, extra = same_day_revisions(rows), not_counted(rows)
    points = fcst_points(main_dir)
    seen_compare = set()   # expert and model keys already taken (the first row with a key is scored)
    for i, r in enumerate(rows):
        if is_shadow(r):   # its own block, against the headline (header, "Jackson Hole headline shadow")
            continue
        if unknown_source(r):   # never guessed into ours or an expert's block (header, "Expert and outside-model rows")
            unscorable.append((r, unknown_source(r)))
            continue
        ml = num(r.get("snow_ml"))
        resort = resorts.get(r["site"])
        compare = is_compare(r)
        lo_, hi_ = num(r.get("snow_lo")), num(r.get("snow_hi"))
        if ml is None and not (compare and (lo_ is not None or hi_ is not None)):
            if compare:
                unscorable.append((r, "no snow number (snow_ml, snow_lo or snow_hi)"))
            elif any((r.get(k) or "").strip() for k in ("snow_ml", "snow_lo", "snow_hi")):
                unscorable.append((r, f"{revision_note(i, extra)}no snow score: {not_numbers(r, ('snow_ml',))}"))
            continue
        first, last, how = snow_window(r)
        key = snow_key(r, first, last)
        if compare:   # header, "Expert and outside-model rows": explicit mornings, start..end = mornings, one key
            why = None
            if d(r["issued"]) < EXPERT_START:
                why = f"before expert scoring began (rows issued from {EXPERT_START} count)"
            elif how != "explicit":
                why = "expert and model rows need their own snow_from..snow_to"
            elif (r["start"].strip(), r["end"].strip()) != (first.isoformat(), last.isoformat()):
                why = "start..end must equal snow_from..snow_to on expert and model rows (keeps the ledger key unique)"
            elif first <= d(r["issued"]):
                why = "first report morning on or before the issue day (already reported); snow_from must be issued + 1 or later"
            elif lo_ is not None and hi_ is not None and lo_ > hi_:
                why = "snow_lo above snow_hi"
            elif source_of(r) == "opensnow-model" and not (r.get("note") or "").startswith(HALF_DAYS):
                why = "not from opensnow_row.py: a 5-day page total covers other hours than these report mornings"
            elif source_of(r) == "nws" and not (r.get("note") or "").startswith(GRID_STEPS):
                why = "not from nws_rows.py: summed text periods count some 6 h steps twice"
            elif is_rebuilt(r) and not rebuilt_day(d(r["issued"])):
                why = f"rebuilt after its issue day: only the rows issued {REBUILT_DAYS[0]} to {REBUILT_DAYS[1]} may be"
            elif key in seen_compare:
                why = "repeats an earlier row's issued, site, mornings and source; the first row is the one scored"
            if why:
                unscorable.append((r, why))
                continue
            seen_compare.add(key)
        if how == "explicit" and lo_ is not None and hi_ is not None and lo_ <= hi_:   # the same test as "ranged"
            windows.append({"_i": i, "key": key, "site": r["site"], "source": r.get("source") or "system", "issued": r["issued"],
                            "snow_from": first, "snow_to": last})
        rec = issue_record(main_dir, r["issued"])
        mornings = (first.isoformat(), last.isoformat())
        nb = next((f for f in (frozen.get(key), frozen.get(key_of(r)))   # the second: frozen under the older key
                   if f and (f.get("from"), f.get("to")) == mornings), None)
        if nb is None:
            v = nbm_snow_for(r, flow_dir, rec, first, last)
            if v is not None:
                nb = frozen[key] = {"value": v[0], "snapshot": v[1], "from": mornings[0], "to": mornings[1],
                                    **snapshot_point(flow_dir, v[1], r["site"])}
        if not resort:
            if i not in extra:
                unscorable.append((r, "no primary resort mapped to this site (pipeline/obs.json reports)"))
            continue
        obs, daily, prov, reason = (None, {}, {}, None)
        if last <= today:
            obs, daily, prov, reason = snow_obs(resort, reported, first, last)
        prev = latest.get(key)
        live = prev is not None and prev["obs_snow"] not in (None, "")   # the latest entry is a score, not an invalidation
        # NBM snow counts only while the frozen value still names the snapshot in the issue record (and, above,
        # the same mornings): checked on every read, like the water baseline.
        if nb is None or nb.get("snapshot") != issued_snapshot(rec):
            nb = {}
        base = {"key": key, "recorded_utc": now.isoformat(timespec="minutes"), "scorer": SCORER,
                "issued": r["issued"], "site": r["site"], "resort": resort,
                "snow_from": first.isoformat(), "snow_to": last.isoformat(), "window": how,
                "source": r.get("source") or "system", **labels(rows[revs.get(i, i)])}   # the counted row's, whichever of its call comes first
        daily_s = json.dumps(daily, separators=(",", ":"), sort_keys=True)
        prov_s = json.dumps(prov, separators=(",", ":"), sort_keys=True)
        pw, pw_daily = plot_water(resort, reported, first, last) if obs is not None and resort in water_ok else (None, {})
        pw_s = json.dumps(pw_daily, separators=(",", ":"), sort_keys=True) if pw is not None else ""
        if obs is not None and (not live or prev["daily"] != daily_s or prev["provenance"] != prov_s
                                or (prev.get("pw_daily") or "") != pw_s
                                or prev["resort"] != resort):
            entry = {**base, "revision": 0 if prev is None else int(prev["revision"]) + 1, "obs_snow": obs,
                     "daily": daily_s, "provenance": prov_s,
                     "nbm_snow": nb.get("value"), "nbm_snapshot": nb.get("snapshot"),
                     "obs_pw": "" if pw is None else pw, "pw_daily": pw_s,
                     "reason": "first score" if prev is None else ("restored" if not live else "report, provenance, plot water or resort changed")}
            new_entries.append(entry)
            latest[key] = prev = entry
            live = True
        elif obs is None and live and last <= today:
            # A report this score rested on is no longer eligible (corrected to an estimate, say). Keep the
            # old revisions, append an invalidation, and leave the row out until a valid report restores it.
            entry = {**base, "revision": int(prev["revision"]) + 1, "obs_snow": "", "daily": "", "provenance": "",
                     "nbm_snow": "", "nbm_snapshot": "", "obs_pw": "", "pw_daily": "", "reason": f"invalidated: {reason}"}
            new_entries.append(entry)
            latest[key] = prev = entry
            live = False
        if not live:
            if i in extra:   # the counted row is the one listed
                continue
            if last > today or (today - last).days <= SNOW_GRACE:
                waiting.append((r, resort, first, last, reason))
            else:
                unscorable.append((r, reason))
            continue
        o = float(prev["obs_snow"])
        lo, hi = num(r.get("snow_lo")), num(r.get("snow_hi"))
        ranged = how == "explicit" and lo is not None and hi is not None and lo <= hi
        verified = verified_report(json.loads(prev["provenance"] or "{}"))
        eligible = (how == "explicit" if compare else ranged) and verified   # counted, unless a same-day revision
        nbm = nb.get("value")
        hit = (lo <= o <= hi) if ranged else None
        side = None if ranged or not compare else ("lo" if lo is not None and hi is None else
                                                   "hi" if hi is not None and lo is None else None)
        held = None if side is None else (o >= lo if side == "lo" else o <= hi)
        # Water at the same stake for the same mornings (where the stake reports it), and our call for it.
        opw = num(prev.get("obs_pw"))
        pml, plo, phi = num(r.get("pw_ml")), num(r.get("pw_lo")), num(r.get("pw_hi"))
        pw_ranged = (how == "explicit" and opw is not None and None not in (pml, plo, phi) and plo <= phi)
        pw_counted = pw_ranged and ranged and verified and i not in extra   # never on a snow row that itself doesn't count
        pw_hit = (plo <= opw <= phi) if pw_ranged else None
        pw_err = round(pml - opw, 3) if pw_ranged else None
        other = []  # the stakes logged beside the scored one, for the same mornings (shown, never scored)
        for slug in beside.get(r["site"], []):
            v = snow_obs(slug, reported, first, last)[0]
            if v is not None:
                other.append(f"{slug} {v:g}{' (far apart)' if stakes_apart(o, v) else ''}")
        scored.append({
            **r, "key": key, "resort": resort, "snow_from": first, "snow_to": last, "window": how, "ranged": ranged,
            "verified": verified, "eligible": eligible, "counted": eligible and i not in extra, "same_day_revision": i in extra,
            "_i": i, "side": side, "held": held,
            "lead": (first - d(r["issued"])).days, "obs_snow": o, "revision": prev["revision"],
            "provenance": "+".join(sorted(set(json.loads(prev["provenance"] or "{}").values()))),
            "hit": hit, "err": None if ml is None else round(ml - o, 1),
            "width": round(hi - lo, 1) if ranged else None,
            "iscore": round(interval_score(lo, hi, o), 1) if ranged else None,
            "nbm_snow": nbm, "nbm_err": None if nbm is None else round(nbm - o, 1),
            "nbm_old_point": nbm is not None and old_point(points, r["site"], nb.get("point")),
            "nws_old_point": nws_old_point(points, r),
            "water": water_note(water_by_i.get(i), ml - o) if ranged and not hit and not compare else "",
            "obs_pw": opw, "obs_ratio": ratio(o, opw), "obs_density": round(100 * opw / o, 1) if opw is not None and o > 0 else None,
            "pw_ranged": pw_ranged, "pw_counted": pw_counted, "pw_hit": pw_hit, "pw_err": pw_err,
            "pw_width": round(phi - plo, 3) if pw_ranged else None, "fc_ratio": ratio(ml, pml),
            "other": "; ".join(other),
        })
    pair_rows(rows, scored)
    frozen_p.write_text(json.dumps(frozen, indent=1, sort_keys=True))
    if new_entries:
        exists = ledger_p.exists()
        with ledger_p.open("a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=SNOW_LEDGER)
            if not exists:
                w.writeheader()
            w.writerows(new_entries)
    cols = FIELDS + ["snow_lo", "snow_hi", "resort", "snow_from", "snow_to", "window", "ranged", "verified", "counted",
                     "lead", "obs_snow", "revision", "provenance", "hit", "err", "width", "iscore", "nbm_snow",
                     "nbm_err", "water", "other", "pw_ml", "pw_lo", "pw_hi", "obs_pw", "obs_density", "obs_ratio",
                     "fc_ratio", "pw_counted", "pw_hit", "pw_err"] + VERSION_FIELDS + ["same_day_revision", "nbm_old_point"]
    with (obs_dir / "scores" / f"scored_snow{tag}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(scored)
    return scored, waiting, unscorable, windows


def pair_rows(rows, scored):
    """Pair each expert or model row with the system row for the same issued day, site and report mornings (several:
    the one counted_rows() picks). x["pair_err"] = that system row's error, only when both rows count and both have one."""
    def key(r):
        try:
            return (r["issued"], r["site"], *snow_window(r)[:2]) if source_of(r) == "system" else None
        except Exception:
            return None
    ours = counted_rows(rows, key)
    by_i = {x["_i"]: x for x in scored if source_of(x) == "system"}
    for x in scored:
        if not is_compare(x):
            continue
        p = by_i.get(ours.get((x["issued"], x["site"], x["snow_from"], x["snow_to"])))
        ok = p is not None and p["counted"] and p["err"] is not None and x["counted"] and x["err"] is not None
        x["pair_err"] = p["err"] if ok else None
        x["pair_issued"] = p["issued"] if ok else None


# ---------------------------------------------------------------- slices (Dec 17 2026; rule in the header, "Slices")
SLICE_FROM = dt.date(2026, 12, 17)   # first brief issued under "log every forecast" (PR 45, merged 20:20 MT Dec 16)
SLICE_BIG = 6.0                      # ROADMAP §1 Tier 3: worth the drive at 6"+ reported at the scored stake
SLICE_WET = 3.0                      # the 3"+ slice, and a storm morning (Aybars, Dec 17; was 1")
SLICE_HUGE = 12.0                    # the 12"+ slice: description only, never graded (header, "Slices")
SLICE_LEADS = (("lead 1", 1, 1), ("lead 2-3", 2, 3), ("lead 4-7", 4, 7))
SLICE_THIN = 20                      # ROADMAP §3 thin line (as RRFS_THIN): under it a slice prints counts only
SLICE_LOOKS = ("Every slice is a description until the first reading (`TODO.md`); the looks on Feb 10 and Mar 10 2027 are "
               "descriptions too, and nothing changes because of them.")   # header, "Early looks"
READING_ROWS = 30                    # the first reading's minimum (header, "First reading")
READING_STORMS = 30
SLICE_REGION = {"CLN": "Utah", "JHRV": "Jackson", "GTFM": "Jackson", "STORM": "Colorado", "CABTP": "Colorado",
                "SCEC2": "Colorado", "CO070": "Colorado", "SMASS": "Colorado"}   # = backtest_score.REGION (mirrored; tested)


def slice_population(sysrows):
    """(rows issued on or after SLICE_FROM, rows issued before it). Only the first are sliced."""
    new = [x for x in sysrows if d(x["issued"]) >= SLICE_FROM]
    return new, [x for x in sysrows if d(x["issued"]) < SLICE_FROM]


def in_amount_slice(x, t):
    """Forecast most-likely snow (snow_ml) or reported snow at the scored stake, over the row's report mornings,
    at t inches or more."""
    ml = num(x.get("snow_ml"))
    return (ml is not None and ml >= t) or x["obs_snow"] >= t


def lead_slice(lead):
    """Name of the lead slice for a lead in days (first report morning's MT date minus the issue date), or None."""
    for name, a, b in SLICE_LEADS:
        if a <= lead <= b:
            return name
    return None


def storm_ids(rows):
    """key -> storm id for every row in the 3"+ slice. A storm is a run of consecutive report mornings in one
    region on which some 3"+ row of `rows` falls; a morning with none ends the run. Rows under 3" both ways
    belong to no storm."""
    wet = {}
    for x in rows:
        if in_amount_slice(x, SLICE_WET):
            reg = SLICE_REGION.get(x["site"], x["site"])
            for n in range((x["snow_to"] - x["snow_from"]).days + 1):
                wet.setdefault(reg, set()).add(x["snow_from"] + dt.timedelta(n))
    start = {}
    for reg, days in wet.items():
        for day in sorted(days):
            prev = day - dt.timedelta(1)
            start[(reg, day)] = start[(reg, prev)] if prev in days else day
    return {x["key"]: (SLICE_REGION.get(x["site"], x["site"]), start[(SLICE_REGION.get(x["site"], x["site"]), x["snow_from"])])
            for x in rows if in_amount_slice(x, SLICE_WET)}


def nbm_cell(xs, closer="we're closer"):
    """The 'vs NBM' cell: mean abs err on the NBM-paired rows, who is closer, ties."""
    return by_point([x for x in xs if x["nbm_err"] is not None], lambda ys: _nbm_cell(ys, closer))


def _nbm_cell(paired, closer):
    tied = sum(1 for x in paired if abs(x['err']) == abs(x['nbm_err']))   # equal errors: neither is closer
    return (f"{st.mean(abs(x['err']) for x in paired):.1f} vs NBM {st.mean(abs(x['nbm_err']) for x in paired):.1f} "
            f"(n={len(paired)}, {closer} in {sum(1 for x in paired if abs(x['err']) < abs(x['nbm_err']))}"
            + (f", tied {tied}" if tied else "") + ")")


def snow_stats(xs):
    """The snow table's statistic cells: range hit, mean width, interval score, mean abs err, bias, us vs NBM."""
    nb = nbm_cell(xs)
    return [pct(len(xs), sum(1 for x in xs if x["hit"])), f"{st.mean(x['width'] for x in xs):.1f}",
            f"{st.mean(x['iscore'] for x in xs):.1f}", f"{st.mean(abs(x['err']) for x in xs):.1f}",
            f"{st.mean(x['err'] for x in xs):+.1f}", nb]


def slice_sets(new):
    """(title, rows, graded) for each slice of a population, in scorecard order (header, "Slices"). Used for our
    rows and, the same way, for each expert and model source (header, "Expert and outside-model rows")."""
    wet = [x for x in new if in_amount_slice(x, SLICE_WET)]
    slices = [(f"Snow: forecast or reported {SLICE_BIG:g}\"+", [x for x in new if in_amount_slice(x, SLICE_BIG)], True),
              (f"Snow: forecast or reported {SLICE_HUGE:g}\"+", [x for x in new if in_amount_slice(x, SLICE_HUGE)], False),
              (f"Snow: forecast or reported {SLICE_WET:g}\"+", wet, True)]
    return slices + [(f"Snow {SLICE_WET:g}\"+: {name}", [x for x in wet if lead_slice(x["lead"]) == name], True)
                     for name, _, _ in SLICE_LEADS]


def slice_status(n, k, graded):
    """The Status column (header, "Slices"): statistics print only at "description" or "reading size"."""
    if not graded:   # the 12"+ slice: counts and membership only, whatever its size
        return "description only (never graded)"
    if n < SLICE_THIN:
        return "thin: counts only"
    return "reading size" if n >= READING_ROWS and k >= READING_STORMS else "description"


def membership_lines(new):
    """Both / forecast only / reported only for each amount slice, and the 3"+ rows in no lead slice. A row with no
    most likely (an expert's one-sided row) enters on its report only."""
    out = []
    for t in (SLICE_BIG, SLICE_HUGE, SLICE_WET):
        xs = [x for x in new if in_amount_slice(x, t)]
        ml = [x for x in xs if (num(x.get("snow_ml")) or 0) >= t]
        both = sum(1 for x in ml if x["obs_snow"] >= t)
        out.append(f"- {t:g}\"+ slice membership: both {both}, forecast only {len(ml) - both}, "
                   f"reported only {len(xs) - len(ml)}.")
    outside = sum(1 for x in new if in_amount_slice(x, SLICE_WET) and lead_slice(x["lead"]) is None)
    out.append(f"- {SLICE_WET:g}\"+ rows in no lead slice (lead 0 or 8+ days): {outside}.")
    return out


def slice_section(sysrows, far=None):
    """The scorecard's slices: counted system rows issued from SLICE_FROM. Definitions in the header. far: the standing forecasts' two longer
    leads, {lead slice: rows}, each with its own storms."""
    new, old = slice_population(sysrows)
    out = ["", "### Slices (the standing forecasts; definitions and the reading rule: `pipeline/score_forecasts.py` header, \"Standing forecast\" and \"Slices\")",
           "One forecast a storm and site. Leads 2-3 and 4-7 are what stood at 7 pm three and five evenings before, each with its own storms, "
           f"never added to another line. Under {SLICE_THIN} rows: counts only. {SLICE_LOOKS}"] if far else [
           "", f"### Slices (rows issued from {SLICE_FROM}; definitions and the reading rule: `pipeline/score_forecasts.py` header, \"Slices\")",
           f"Rows issued before {SLICE_FROM} were logged under the old rule (only most likely water 0.15\"+ or WATCH; "
           f"from Dec 16 the home mountains too) and are in no slice: {len(old)} such rows, still in the tables above. "
           f"A slice under {SLICE_THIN} rows prints counts only. {SLICE_LOOKS} The first reading reads a slice "
           f"only at {READING_ROWS}+ rows and {READING_STORMS}+ independent storms. "
           f"A slice takes rows on forecast or reported, and that selection can change its range hit against the stated ~80%. "
           f"The {SLICE_HUGE:g}\"+ slice is never graded: counts and membership only."]
    if not new:
        return out + ["", f"No counted rows issued from {SLICE_FROM} yet."]
    storms = storm_ids(new)
    out += ["", "| Slice | Rows | Independent storms | Status | Range hit | Mean width | Interval score | Mean abs err | Bias | Us vs NBM snow (approx.), mean abs err |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for title, xs, graded in slice_sets(new):
        k = len({storms[x["key"]] for x in xs})
        lead = title.rpartition(": ")[2]
        if far and lead in far:
            xs = [x for x in far[lead] if in_amount_slice(x, SLICE_WET)]
            k = len(set(storm_ids(xs).values()))
        status = slice_status(len(xs), k, graded)
        cells = snow_stats(xs) if status in ("description", "reading size") else ["—"] * 6
        out.append(f"| {title} | {len(xs)} | {k} | {status} | " + " | ".join(cells) + " |")
    return out + membership_lines(new)


BESIDE_PATH = "blend/score/results/beside.md"   # on research-data, written by blend_score.py beside (header, "Backtest beside")
BESIDE_URL = "https://github.com/tefla1337/storm-chaser/blob/research-data/" + BESIDE_PATH


def beside_lines():
    """The link to the backtest beside the live card. Reads nothing: the obs run fetches no backtest data."""
    return ["", "### Backtest beside the live card",
            f"The slices above are **live: our forecasts**. The same slices on six seasons of the backtest are in "
            f"research-data [`{BESIDE_PATH}`]({BESIDE_URL}), labelled **backtest: the Blend (model only, not our call)**: "
            "water at the Alta-Collins stake and the co-located gauges, and the 6\"+ and 12\"+ membership at the stakes. Not our "
            "briefs and not the Blend version the briefs read today; read the two side by side, never as one population. "
            "Definitions: `pipeline/score_forecasts.py` header, \"Backtest beside the live card\". "
            "If the link is missing, the backtest side has not been run yet."]


def revision_lines(scored, revs, rows):
    """Same-day revisions of our system rows, shown apart from every count (header, "Same-day revisions")."""
    after = {i: f for i, f in revs.items() if i > f and source_of(rows[i]) == "system"}   # not an overnight row that a morning one replaced
    last = {f: i for i, f in after.items()}   # counted row's index -> its last revision's index (file order)
    if not last:
        return []
    n = len(after)
    by_i = {x["_i"]: x for x in scored if x["eligible"]}
    pairs = [(by_i[f], by_i[i]) for f, i in last.items() if f in by_i and i in by_i]
    storms = storm_ids([x for x in scored if x["counted"] and source_of(x) == "system"])
    k = len({storms[a["key"]] for a, _ in pairs if in_amount_slice(a, SLICE_WET)})
    thin = len(pairs) < SLICE_THIN
    cells = ["—"] * 4
    if not thin:
        ch = [round(abs(b["err"]) - abs(a["err"]), 1) for a, b in pairs]
        cells = [str(sum(1 for c in ch if c < 0)), str(sum(1 for c in ch if c > 0)), str(sum(1 for c in ch if c == 0)),
                 f"{st.mean(ch):+.1f}"]
    return ["", "### Same-day revisions (system rows, snow)",
            f"{n} revised row(s) logged on {len(last)} call(s): same issue day, site, window and report mornings as an earlier "
            "row that counts: the last the morning update logged, else the day's first. Only a storm's final call takes the latest. Each pair "
            "= the counted row and the last revision against the same report. A description, never a finding: a call is revised "
            f"only when something moved. Under {SLICE_THIN} pairs: counts only.",
            "| Pairs | Independent storms | Status | Revision closer | Counted closer | Tie | Mean change in abs err (revision minus counted) |",
            "|---|---|---|---|---|---|---|",
            f"| {len(pairs)} | {k} | {'thin: counts only' if thin else 'description'} | " + " | ".join(cells) + " |"]


MOVED_IN, MOVED_SHARE = 1.0, 0.20   # both at once = we moved off the NBM (header, "Moved away from NBM")
MOVED_THIN = 20                     # moved rows; under it counts only (DECISIONS.md, Dec 22)


def moved_off(ml, base):
    diff = round(abs(ml - base), 6)   # 6: float noise only
    return diff >= MOVED_IN and diff >= round(MOVED_SHARE * base, 6)


def moved_off_nbm(x):
    return moved_off(num(x["snow_ml"]), x["nbm_snow"])


def mark_starts(rows):
    """Sets r["start_mark"] on our rows of START_METHOD or later at START_SITES that begin with the next report: the average standing when the
    row was logged, "none", or "long" for several mornings (header, "Still on the average"). rows: the whole log in file order."""
    last = {}   # {(issued, site, morning): (run, average or None)} of the last three_way.py run so far
    for r in rows:
        if is_start(r):
            x = start_row(r)
            if x:
                k = (r["issued"].strip(), x["site"], x["day"])
                run, avg = last.get(k, (None, None))
                own = start_in_note(r)
                last[k] = (x["run"], num(r["snow_ml"]) if own is None else own) if source_of(r) == START_SOURCES[0] else (x["run"], avg if run == x["run"] else None)
                last[(*k[:2], x["day"] + dt.timedelta(1))] = (x["run"], start_in_note(r, "after"))
            continue
        m = (r.get("method") or "").strip()
        if source_of(r) != "system" or r["site"].strip() not in START_SITES or not METHOD_RE.fullmatch(m) or int(m[1:]) < START_METHOD:
            continue
        try:
            (a, b, how), day = snow_window(r), d(r["issued"]) + dt.timedelta(1)
        except (KeyError, ValueError):   # a row no score reads
            continue
        avg = last.get((r["issued"].strip(), r["site"].strip(), a), (None, None))[1]
        if how == "explicit" and (a == day or a == day + dt.timedelta(1) and avg is not None):
            r["start_mark"] = "long" if b > a else "none" if avg is None else avg


def on_average(x):
    """True for a row that never left the three-model average it started from."""
    return isinstance(x.get("start_mark"), float) and not moved_off(num(x["snow_ml"]), x["start_mark"])


def moved_lines(sysrows, rows_in='the rows behind "Us vs NBM snow" on "every row" above (our counted rows, one a call and issue day, with '
                "an NBM snow number)"):
    """Did moving off the NBM's snow land closer? Counted system rows in, counts out (header, "Moved away from NBM")."""
    paired = [x for x in sysrows if x["nbm_err"] is not None]
    now, old = [x for x in paired if not x["nbm_old_point"]], [x for x in paired if x["nbm_old_point"]]
    new, still = [x for x in now if not on_average(x)], [x for x in now if on_average(x)]
    out = ["", "### Moved away from NBM (snow; definition: `pipeline/score_forecasts.py` header, \"Moved away from NBM\")",
           f"Rows in: {rows_in}. Moved = our most likely differs from the NBM's by {MOVED_IN:g}\" or more and by {MOVED_SHARE:.0%} or more "
           f"of the NBM's value (NBM 0: by {MOVED_IN:g}\" or more); the difference is not rounded. Up = ours is higher. Closer, farther, "
           "tied: moved rows only, our miss against the NBM's, each to 0.1\". The lead lines are a description."]
    if not paired:
        return out + ["", "No counted row with an NBM snow number yet."]

    def split(xs):
        mv = [x for x in xs if moved_off_nbm(x)]
        up = sum(1 for x in mv if num(x["snow_ml"]) > x["nbm_snow"])
        closer = sum(1 for x in mv if abs(x["err"]) < abs(x["nbm_err"]))
        farther = sum(1 for x in mv if abs(x["err"]) > abs(x["nbm_err"]))
        return len(xs), len(xs) - len(mv), len(mv), up, len(mv) - up, closer, farther, len(mv) - closer - farther
    groups = [("All, current NBM point", new)]
    groups += [(f"All, {name}", [x for x in new if lead_slice(x["lead"]) == name]) for name, _, _ in SLICE_LEADS]
    rest = [x for x in new if lead_slice(x["lead"]) is None]
    groups += ([("All, lead 0 or 8+", rest)] if rest else []) + ([("Old NBM point (apart)", old)] if old else [])
    out += ["", "| Rows in | With an NBM number | Stayed | Moved | Moved up | Moved down | Closer | Farther | Tied |",
            "|---|---|---|---|---|---|---|---|---|"]
    out += [f"| {name} | " + " | ".join(map(str, split(xs))) + " |" for name, xs in groups]
    marks = [x["start_mark"] for x in now if x.get("start_mark") is not None]
    if marks:
        had = sum(1 for m in marks if isinstance(m, float))
        out += ["", f"Our numbers for the next report (at Alta also the one after it) that start from the three-model average or, at Alta, one with the Weather Service in: {had} with an average standing, {had - len(still)} left it (in the table) and "
                f"{len(still)} never did (in no line of it: not a move by us; {sum(map(moved_off_nbm, still))} of them far enough from the NBM to have counted as moved). "
                f"Counted as before: {marks.count('none')} with no average standing, {marks.count('long')} of several mornings that begin with such a report."]
    _, _, n, _, _, closer, farther, tied = split(new)
    if n < MOVED_THIN:
        return out + ["", f"Fewer than {MOVED_THIN} moved rows at the current NBM point: counts only, no rate is given yet."]
    return out + ["", f"Of {n} moved rows: closer {closer} ({closer / n:.0%}), farther {farther} ({farther / n:.0%}), tied {tied} "
                  f"({tied / n:.0%}). A description, not a finding: rows of one storm are not independent."]


def snow_tables(scored, waiting, unscorable, windows, rows, now, views):
    """snow_section; from STANDING_START the standing forecasts' tables first, then the older rows' apart (header, "Standing forecast")."""
    if not started(now):
        return snow_section(scored, waiting, unscorable, windows, rows)
    out = []
    for new in (True, False):
        mine = lambda r: in_updates(r["issued"]) == new   # noqa: E731, B023
        L = snow_section((views[GRADED] if new else []) + [x for x in scored if mine(x) and not (new and source_of(x) == "system")],
                         [w for w in waiting if mine(w[0])], [u for u in unscorable if mine(u[0])], windows, rows, views if new else None, True)
        if not new:   # rules_check.py reads the first table headed "Slice | Rows": the standing forecasts', or none yet
            L = [x.replace("| Slice | Rows | Independent storms", "| Slice, before the two updates | Rows | Independent storms", 1) for x in L]
        out += [L[0] + (f": standing at {GRADED} the evening before, from {STANDING_START}" if new else f": every row issued before {STANDING_START}")]
        out += (["", "One forecast a storm and site: the one standing at 7:00 pm MT the evening before its first report morning, beside the newest NBM fetched by "
                 "then. Rule: `pipeline/score_forecasts.py` header, \"Standing forecast\".", ""] if new else []) + L[1:]
    first = {}   # {issue day: when its first update logged}, the one the issue record was made for
    for r in rows:
        if in_updates(r["issued"]) and run_of(r) in UPDATE_BY:
            first[r["issued"]] = min(logged_at(r), first.get(r["issued"], logged_at(r)))
    moved = moved_lines([x for x in scored if x["counted"] and source_of(x) == "system"
                         and (not in_updates(x["issued"]) or run_of(x) in UPDATE_BY and logged_at(x) == first[x["issued"]])],
                        f"our counted rows by issue date, not the graded ones above, and from {STANDING_START} only the day's first update, against "
                        "the NBM in that day's issue record, not the 7 pm one")
    return out[:-1] + moved + [""]


def snow_section(scored, waiting, unscorable, windows=(), rows=(), views=None, updates=False):
    out = ["## Snow at the resort (primary score)",
           "Observed = the reported 24 h at the stake each site is scored on (`pipeline/obs.json` \"reports\"), "
           "summed over the report mornings each call named. Range = our low-high, ~P10-P90, so ~80% should hit. "
           "Error = forecast minus reported (positive = too much). A row counts only with its own snow range and "
           "mornings, and only when every morning was read as the resort's report that morning on the stake's own "
           "24 h; history-panel fills, other accumulation windows and older rows are shown, not counted. NBM snow "
           "is an approximate comparison: the Blend's ski mornings (24 h to 6 am) at its own ratio and grid-cell "
           "height, from the snapshot the brief read. Stakes differ by resort, so compare a site with itself.", ""]
    sysrows = [x for x in scored if x["counted"] and (x.get("source") or "system") == "system"]
    if not sysrows:
        out.append("No ranged snow forecasts scored yet.")
    else:
        def block(title, xs):
            if not xs:
                return f"| {title} | 0 | — | — | — | — | — | — |"
            return f"| {title} | {len(xs)} | " + " | ".join(snow_stats(xs)) + " |"
        # Storms and their final calls come from every issued window; a final call then counts only if
        # that same row is scored and counted. An update can't be promoted because the full call lost its report.
        storms, issued_finals = final_calls([w for w in windows if w["source"] == "system" and not in_updates(w["issued"])], "snow_from", "snow_to", STANDING_START)
        by_i = {x["_i"]: x for x in scored if x["eligible"]}   # a same-day revision can be the final call
        finals = [by_i[f["_i"]] for f in issued_finals if f["_i"] in by_i]
        n_rev = sum(1 for x in finals if x["same_day_revision"])
        rev_note = f" ({n_rev} a same-day revision, counted in this line only)" if n_rev else ""
        out += ["| Slice | N | Range hit | Mean width | Interval score | Mean abs err | Bias | Us vs NBM snow (approx.), mean abs err |",
                "|---|---|---|---|---|---|---|---|",
                *([] if views else [block("Snow: storms (final call each)", finals)]), block("Snow: every storm" if views else "Snow: every row", sysrows)]
        for c in ("high", "medium", "low"):
            xs = [x for x in sysrows if x["conf"].strip().lower().startswith(c[:3])]
            if xs:
                out.append(block(f"Snow: confidence {c}", xs))
        for s in sorted({x["site"] for x in sysrows}):
            xs = [x for x in sysrows if x["site"] == s]
            out.append(block(f"Snow: {s} ({xs[0]['resort']})", xs))
        out += [] if views else ["", f"Storms: {len(storms)} (every issued row for one site whose report mornings overlap or touch is one "
                f"storm). {len(issued_finals)} have a final call: the last row issued before the storm's first morning "
                f"that covers all of it; {len(finals)} of those are scored and counted{rev_note}. A storm with only narrower or "
                "mid-storm updates, or whose final call has no verified report, is not in the final-call rate; its "
                "rows count under \"every row\" only."]
        misses = [x for x in sysrows if not x["hit"]]
        if misses:
            kinds = {}
            for x in misses:
                kinds[x["water"]] = kinds.get(x["water"], 0) + 1
            out += ["", "Snow misses, with how the SNOTEL water call on the same row did: " +
                    ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) +
                    ". A pointer, not a cause: the station is off the hill at several sites and counts calendar days."]
        blind = [x for x in scored if x["counted"] and x.get("source") == "blind"]
        if blind:
            out.append(block("Snow: blind second forecaster", blind))
        out += slice_section(sysrows, views and {k: [x for x in views[k] if x["counted"]] for k in ("lead 2-3", "lead 4-7")})
        out += beside_lines()
    pws = [x for x in scored if x["pw_counted"] and (x.get("source") or "system") == "system"]
    if pws:
        both = [x for x in pws if x["fc_ratio"] and x["obs_ratio"]]
        out += ["", "### Water at the scored plot",
                "Water the same stake reported for the same mornings as the snow, for stakes opted in under "
                "`pipeline/obs.json` \"reports\" (`water`: true). These are the avalanche center's preliminary "
                "automated station estimates. Counted only on rows whose snow call counts. The ratio column is what "
                "we called against what fell; neither it nor a range hit says why a snow call missed.",
                "| Slice | N | Range hit | Mean width | Mean abs err | Bias | Snow-to-water ratio, called vs fell |",
                "|---|---|---|---|---|---|---|"]
        for title, xs in [("Plot water: every row", pws)] + [(f"Plot water: {s}", [x for x in pws if x["site"] == s])
                                                               for s in sorted({x["site"] for x in pws})]:
            bb = [x for x in xs if x in both]
            rt = (f"{st.mean(x['fc_ratio'] for x in bb):.0f}:1 vs {st.mean(x['obs_ratio'] for x in bb):.0f}:1 (n={len(bb)})"
                  if bb else "—")
            out.append(f"| {title} | {len(xs)} | {pct(len(xs), sum(1 for x in xs if x['pw_hit']))} | "
                       f"{st.mean(x['pw_width'] for x in xs):.2f} | {st.mean(abs(x['pw_err']) for x in xs):.2f} | "
                       f"{st.mean(x['pw_err'] for x in xs):+.2f} | {rt} |")
    out += version_lines(scored)
    if not views:   # the standing forecasts have their pairs instead (standing_section)
        out += revision_lines(scored, {i: f for i, f in same_day_revisions(rows).items() if not in_updates(rows[i]["issued"])}, rows)
    ours = [x for x in scored if not is_compare(x)]   # the tables below are our rows (system and blind) only
    out += old_point_lines([x for x in scored if x["nbm_err"] is not None])
    if not updates:
        out += moved_lines(sysrows)
    compare = ([x for x in scored if is_compare(x)], [w for w in waiting if is_compare(w[0])],
               [u for u in unscorable if is_compare(u[0])])
    waiting = [w for w in waiting if not is_compare(w[0])]
    unscorable = [u for u in unscorable if not is_compare(u[0])]
    if ours:
        out += ["", "### Latest snow scores (newest 10)",
                "| Issued | Site (stake scored) | Report mornings | Ours (lo-hi) | Reported | Other stake | NBM (approx.) | In range | Plot water: ours → fell | SNOTEL water, same row |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for x in sorted(ours, key=lambda x: (x["snow_to"], x["issued"]))[-10:]:
            rng = f"{x['snow_ml']} ({x['snow_lo']}-{x['snow_hi']})" if x["ranged"] else f"{x['snow_ml']} (no range)"
            hit = "legacy" if not x["ranged"] else ("yes" if x["hit"] else "no")
            tag = "" if x["verified"] else f" ({x['provenance']}: shown, not counted)"
            pwt = plot_water_text(x)
            out.append(f"| {x.get('logged') or x['issued']}{' (revision)' if x['same_day_revision'] else ''} | {x['site']} ({x['resort']}) | {x['snow_from']}..{x['snow_to']} | {rng} | "
                       f"{x['obs_snow']:g}{tag} | {x['other'] or '—'} | {'—' if x['nbm_snow'] is None else x['nbm_snow']}{' (old point)' if x['nbm_old_point'] else ''} | {hit} | "
                       f"{pwt} | {x['water'] or '—'} |")
    late = [(r, resort, a, b, why) for r, resort, a, b, why in waiting if why]
    if late:
        out += ["", "### Waiting on a resort report"]
        out += [f"- {r['issued']} {r['site']} {a}..{b}: {why}" for r, resort, a, b, why in late]
    if unscorable:
        out += ["", "### Snow unscorable"]
        out += [f"- {r['issued']} {r['site']} {r['start']}..{r['end']}: {why}" for r, why in unscorable]
    out += compare_lines(*compare)
    return out + [""]


def _m(xs, f, fmt="{:.1f}"):
    return fmt.format(st.mean(f(x) for x in xs)) if xs else "—"


def compare_cells(xs):
    """The statistic cells for counted expert or model rows (header, "Expert and outside-model rows"). A statistic
    taken on fewer rows than xs says how many: range hit (n=), one end held (k of n), mean abs err and bias (n=)."""
    two = [x for x in xs if x["ranged"]]
    one = [x for x in xs if x["side"]]
    e = [x for x in xs if x["err"] is not None]
    pr = [x for x in e if x.get("pair_err") is not None]
    nb = [x for x in e if x["nbm_err"] is not None]
    rng = f"{pct(len(two), sum(1 for x in two if x['hit']))} (n={len(two)})" if two else "—"
    held = f"{sum(1 for x in one if x['held'])} of {len(one)}" if one else "—"
    en = f" (n={len(e)})" if e and len(e) < len(xs) else ""
    pt = (f"n={len(pr)}: {_m(pr, lambda x: abs(x['err']))} vs ours {_m(pr, lambda x: abs(x['pair_err']))}; "
          f"they're closer in {sum(1 for x in pr if abs(x['err']) < abs(x['pair_err']))}, "
          f"we're closer in {sum(1 for x in pr if abs(x['pair_err']) < abs(x['err']))}") if pr else "no pairs"
    nt = by_point(nb, lambda ys: (
        f"n={len(ys)}: {_m(ys, lambda x: abs(x['err']))} vs NBM {_m(ys, lambda x: abs(x['nbm_err']))}; "
        f"closer than NBM in {sum(1 for x in ys if abs(x['err']) < abs(x['nbm_err']))}"))
    return [rng, _m(two, lambda x: x['width']), _m(two, lambda x: x['iscore']), held,
            _m(e, lambda x: abs(x['err'])) + en, _m(e, lambda x: x['err'], '{:+.1f}') + en, pt, nt]


def compare_block(title, xs):
    """One table line for counted expert or model rows."""
    if not xs:
        return f"| {title} | 0 | — | — | — | — | — | — | — | — |"
    return f"| {title} | {len(xs)} | " + " | ".join(compare_cells(xs)) + " |"


def compare_slices(xs):
    """The system slices (slice_sets, slice_status, storm_ids, membership_lines) on one source's counted rows. The
    first column is "Source slice", not "Slice", so nothing that reads our Slices table (rules_check.parse_slices)
    can take an expert's table for ours."""
    new, old = slice_population(xs)
    out = [f"Slices: rows issued from {SLICE_FROM}; rows issued before it in no slice: {len(old)}. Same definitions, "
           f"thresholds and status as ours."]
    if not new:
        return out
    storms = storm_ids(new)
    out += ["| Source slice | Rows | Independent storms | Status | Range hit (both ends) | Mean width | Interval score | "
            "One end held | Mean abs err | Bias | Vs our row (mean abs err) | Vs NBM snow (mean abs err) |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for title, ys, graded in slice_sets(new):
        k = len({storms[x["key"]] for x in ys})
        status = slice_status(len(ys), k, graded)
        cells = compare_cells(ys) if status in ("description", "reading size") else ["—"] * 8
        out.append(f"| {title} | {len(ys)} | {k} | {status} | " + " | ".join(cells) + " |")
    return out + membership_lines(new)


def compare_lines(scored, waiting, unscorable):
    """Expert blocks (one per source) and the outside-model block beside NBM. Nothing at all until a row exists, so
    the scorecard reads as before for our own rows."""
    if not (scored or waiting or unscorable):
        return []
    out = ["", "## Experts and outside models against the same reports",
           f"Rows logged from the experts' and OpenSnow's own numbers (`pipeline/SCAN.md` Write step 4, \"Expert rows\"), "
           f"issued from {EXPERT_START} for report mornings after the issue day, "
           "scored like our snow rows: same stake, report mornings, error, range hit, width and interval score. Snow "
           "only; never in our tallies, slices, storms, version lines or the \"no forecast logged\" list. Range hit, width and "
           "interval score use rows with both ends given; \"One end held\" counts rows with one end only (\"6+\": "
           "reported >= 6; \"up to 6\": reported <= 6); error, bias and the pairs use rows with a most likely. "
           "\"Ours\" = our system row for the same issue day, site and mornings (several: the last the morning update logged, else the first), when it "
           "counts. Not an independent comparison: our same-day brief has usually read the expert's post before it "
           "issues, so \"we're closer\" compares a call made after seeing theirs. "
           "NBM = the NBM snow from the snapshot that day's brief read, same mornings (approx.). "
           "Each source's slices are ours (`pipeline/score_forecasts.py` header, \"Slices\"), taken on that source's own "
           "rows and storms, with our status rule: under "
           f"{SLICE_THIN} rows counts only, \"reading size\" at {READING_ROWS}+ rows and {READING_STORMS}+ independent "
           "storms, the 12\"+ slice never graded. Our first-reading rule applies unchanged (header, \"First reading\"): "
           "a source's slice is read only at our first reading, which our 6\"+ slice sets (a source at reading size "
           "doesn't bring it forward), only as a description, and only where the rows behind that statistic (its n) "
           "meet the same minimum. Few rows describe, they don't rank."]
    head = ["| Slice | N | Range hit (both ends) | Mean width | Interval score | One end held | Mean abs err | Bias | "
            "Vs our row (mean abs err) | Vs NBM snow (mean abs err) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for heading, sources in (("### Experts", EXPERT_SOURCES), ("### Outside models beside NBM", MODEL_SOURCES)):
        out += ["", heading]
        for src in sources:
            xs = [x for x in scored if source_of(x) == src and x["counted"]]
            w = [r for r, *_ in waiting if source_of(r) == src]
            u = [(r, why) for r, why in unscorable if source_of(r) == src]
            shown = [x for x in scored if source_of(x) == src and not x["counted"]]
            out += ["", f"**{SOURCE_NAMES[src]} (`{src}`)**: {len(xs)} counted, {len(shown)} shown not counted, "
                    f"{len(w)} waiting, {len(u)} unscorable."]
            if src == "opensnow-model":
                out += ["", MODEL_LEAN]
            if any(is_rebuilt(r) for r in xs + w):
                out += ["", f"Rebuilt by `pipeline/nws_rows.py` after their issue day, as of the brief's issue, from grids fetched by "
                        f"then: {sum(map(is_rebuilt, xs))} of the {len(xs)} counted, {sum(map(is_rebuilt, w))} of the "
                        f"{len(w)} waiting."]
            old = [x for x in xs if x["nws_old_point"]]
            if old:
                out += ["", f"Read at the old point: {len(old)} of the {len(xs)} counted (Copper, A-Basin and Winter Park read at the "
                        "plume site, 6 to 8 km from the resort, before the lane moved to the resort). They are in \"every row\" and the "
                        "slices, on their own line, and apart by site."]
            if not xs:
                continue
            out += head + [compare_block("every row", xs)]
            if old:
                out += [compare_block("read at the old point", old),
                        compare_block("every row but those", [x for x in xs if not x["nws_old_point"]])]
            if any(map(is_rebuilt, xs)):
                out += [compare_block("rebuilt as of issue", [x for x in xs if is_rebuilt(x)]),
                        compare_block("made on the issue day", [x for x in xs if not is_rebuilt(x)])]
            for site in sorted({x["site"] for x in xs}):
                for was_old in (False, True):
                    ys = [x for x in xs if x["site"] == site and x["nws_old_point"] == was_old]
                    if ys:
                        out.append(compare_block(f"{site} ({ys[0]['resort']}){', old point' if was_old else ''}", ys))
            out += [""] + compare_slices(xs)
        bad = [(r, why) for r, why in unscorable if source_of(r) in sources]
        if bad:
            out += [""] + [f"- unscorable: {source_of(r)} {r['issued']} {r['site']} "
                           f"{r.get('snow_from') or r['start']}..{r.get('snow_to') or r['end']}: {why}" for r, why in bad]
    return out


# ---------------------------------------------------------------- single-morning calls (Dec 21 2026; header)
def day_problem(r):
    """Why a system-day row is not one single-morning call, or None."""
    try:
        first, last, how = snow_window(r)
        start, end, issued = d(r["start"]), d(r["end"]), d(r["issued"])
    except (KeyError, TypeError, ValueError, AttributeError):
        return "a date that can't be read"
    if how != "explicit" or not first == last == start == end:
        return "start, end, snow_from and snow_to must all be the one report morning"
    if not 1 <= (first - issued).days <= DAY_MAX_LEAD:
        return f"the morning must be 1 to {DAY_MAX_LEAD} days after the issue day"
    lo, ml, hi = (num(r.get(k)) for k in ("snow_lo", "snow_ml", "snow_hi"))
    if None in (lo, ml, hi) or not lo <= ml <= hi:
        return "needs snow_lo <= snow_ml <= snow_hi"
    return None


def day_section(rows, main_dir, obs_dir, flow_dir, now, frozen):
    """The single-morning block: score_snow on these rows alone, in their own files."""
    bad = [(r, day_problem(r)) for r in rows if day_problem(r)]
    good = [r for r in rows if not day_problem(r)]
    scored, waiting, unscorable, _ = score_snow(good, main_dir, obs_dir, flow_dir, now, {}, tag="_day")
    shown = [x for x in scored if not x["eligible"]]

    def line(title, xs):
        k = len(set(storm_ids(xs).values()))
        cells = ["—"] * 6 if len(xs) < SLICE_THIN else snow_stats(xs)
        return f"| {title} | {len(xs)} | {k} | {slice_status(len(xs), k, True)} | " + " | ".join(cells) + " |"

    xs = [x for x in scored if x["counted"]]
    table = [line("Single morning: every row", xs)]
    if started(now):
        view = standing_view(good, scored, GRADED, main_dir, flow_dir, now, frozen, source=DAY_SOURCE)
        table = [line(f"Single morning: standing at {GRADED} the evening before", [x for x in view if x["counted"]]),
                 line(f"Single morning: issued before {STANDING_START}", [x for x in xs if not in_updates(x["issued"])])]
    L = ["### Single-morning calls (day trips)",
         f"Source `{DAY_SOURCE}`: our number for the resort's report on the one morning a day trip was called for, scored like "
         "our snow rows and kept out of every other count here: the same storm is already in our `system` row. A "
         f"description, read only when our first reading is. Under {SLICE_THIN} rows: counts only. Definitions: this script's "
         "header, \"Single-morning calls\".",
         "| Calls | Rows | Independent storms | Status | Range hit | Mean width | Interval score | Mean abs err | Bias | "
         "Us vs NBM snow (approx.), mean abs err |", "|---|---|---|---|---|---|---|---|---|---|",
         *table,
         f"Waiting: {len(waiting)}; shown, not counted (no verified report): {len(shown)}; same-day revisions, not counted: "
         f"{len(not_counted(good))}; not scored: {len(bad) + len(unscorable)}."]
    L += [f"- not scored: {r.get('issued')} {r.get('site')} {r.get('snow_from')}: {why}" for r, why in bad + unscorable]
    return L + [""]


PAIR_GROUPS = ("first update late or missing", "afternoon update late or missing", "no fair pair")


def second_update(views, rows, saved):
    """(pairs of (the first update's scored row, the graded one), {PAIR_GROUPS: storms}) (header, "Did the second update help?")."""
    early = {(x["site"], x["snow_from"]): x for x in views["7 am"] if x["counted"]}
    ours = [(r["site"], logged_at(r), snow_window(r)[:2]) for r in rows if source_of(r) == "system" and not unreadable(r) and has_snow(r)]
    pairs, out = [], dict.fromkeys(PAIR_GROUPS, 0)
    for g in views[GRADED]:
        if not g["counted"]:
            continue
        day, x = g["snow_from"] - dt.timedelta(1), early.get((g["site"], g["snow_from"]))
        late = [n for u, n in zip(("am", "pm"), PAIR_GROUPS) if not on_time(update_ran(day, u, rows, saved), u)]
        fair = (x and x["issued"] == day.isoformat() and run_of(x) == "am" and (g["_i"] == x["_i"] or run_of(g) == "pm")
                and not any(site == g["site"] and logged_at(x) < t <= g["cutoff"] and w != (x["snow_from"], x["snow_to"])
                            and share_morning(w, (x["snow_from"], x["snow_to"])) for site, t, w in ours))
        if late or not fair:
            out[late[0] if late else PAIR_GROUPS[2]] += 1
        else:
            pairs.append((x, g))
    return pairs, out


def pair_line(pairs, apart):
    moved = [(x, g) for x, g in pairs if num(x["snow_ml"]) != num(g["snow_ml"])]
    cells = ["—"] * 5
    if len(pairs) >= STANDING_PAIRS:
        e = [(abs(x["err"]), abs(g["err"])) for x, g in moved]
        cells = [f"{st.mean(abs(x['err']) for x, _ in pairs):.1f}", f"{st.mean(abs(g['err']) for _, g in pairs):.1f}",
                 *(str(sum(1 for a, b in e if f(a, b))) for f in (lambda a, b: a < b, lambda a, b: b < a, lambda a, b: a == b))]
    return (f"| {len(pairs)} | {len(pairs) - len(moved)} | {len(moved)} | {'description' if len(pairs) >= STANDING_PAIRS else 'thin: counts only'} | "
            + " | ".join(cells + [str(apart[k]) for k in PAIR_GROUPS]) + " |")


def standing_rows(rows, saved, now):
    """scores/standing_rows.csv: every row of ours issued from the start on (and any older one graded): graded, or why not, and its flags; then every
    report morning with a number and no grade (kind "morning")."""
    what = {}
    for source, usable in (("system", has_snow), (DAY_SOURCE, has_snow)):
        why = {}
        what |= dict.fromkeys(standing(rows, usable=usable, source=source, why=why), "graded") | why
    out, cuts = [], standing(rows)
    for i, r in enumerate(rows):
        if source_of(r) not in ("system", DAY_SOURCE) or not in_updates(r.get("issued")) and what.get(i) != "graded":
            continue
        text = what.get(i) or ("can't be read" if unreadable(r) else "no snow number")
        if i in what and text != "logged after the cutoff" and cutoff(snow_window(r)[0], GRADED) > now:
            text = "waiting: its cutoff has not passed"
        elif text == "graded" and not ranged(r):
            text = "graded, not counted: no range"
        flags = [f for f in (not_shown(r, saved), dropped(r, cuts[i], saved)) if f] if i in cuts and cuts[i] <= now and ranged(r) else []
        out.append({**r, "kind": "row", "what": text, "flag": "; ".join(flags)})
    return out + [{"kind": "morning", "issued": r["issued"], "writer": r.get("writer"), "source": "system", "site": s, "snow_from": m, "snow_to": m,
                   "what": f"no grade, though we gave a number; the newest was {r['issued']} {logged_time(r) or 'no time'}, {span(r)}"} for s, m, r in no_grade(rows, now)]


def no_grade(rows, now):
    """[(site, morning, the newest row that covers it)] of report mornings past their cutoff that we gave a number for and no graded row covers."""
    ours = [(r, *snow_window(r)[:2]) for r in rows if source_of(r) == "system" and not unreadable(r) and has_snow(r)]
    got = [(rows[i]["site"], *snow_window(rows[i])[:2]) for i in standing(rows)]
    newest = {}
    for r, a, b in sorted(ours, key=lambda x: logged_at(x[0])):
        newest |= {(r["site"], a + dt.timedelta(n)): r for n in range((b - a).days + 1)}
    return [(s, m, r) for (s, m), r in sorted(newest.items(), key=lambda x: x[0]) if cutoff(m, GRADED) <= now
            and in_updates(cutoff(m, GRADED).astimezone(MT).date().isoformat()) and not any(s == t and a <= m <= b for t, a, b in got)]


def shown(u, r):
    """(the numbers a saved update shows for exactly a row's mornings, the cards that share one), added mornings and what is left of a storm (app_data.our_calls) included."""
    w = tuple(x.isoformat() for x in snow_window(r)[:2])
    cards = [c for k in (u.get("calls") or {}).get(r["site"], []) for c in (k, *k.get("added", []), k.get("rest")) if c]
    return [c["ml"] for c in cards if (c["first"], c["last"]) == w], [c for c in cards if share_morning((c["first"], c["last"]), w)]


def saved_after(r, saved):
    """The first update saved within the hour after a row's typed time, or None."""
    at = logged_at(r)
    return next((x for x in saved if at <= x[0] <= at + dt.timedelta(hours=1)), None)


def not_shown(r, saved):
    """Why a graded row's typed time isn't borne out by the update saved right after it, or None (header, "Logging")."""
    if not logged_time(r):
        return None
    x = saved_after(r, saved)
    if x is None:
        return "check the typed time: no update was saved within an hour of it"
    mls = shown(x[1], r)[0]
    return None if num(r["snow_ml"]) in mls else "check the typed time: the update saved then shows " + (f"{mls[0]:g}" if mls else "no such number")


def dropped(r, cut, saved):
    """The flag of a graded row that the update saved nearest before its cutoff no longer shows, or None (header, "Dropped")."""
    x = next((x for x in reversed(saved) if x[0] <= cut), None)
    if x is None or x[0] < logged_at(r) or logged_time(r) and x is saved_after(r, saved):   # that one is not_shown()'s
        return None
    mls, near = shown(x[1], r)
    if num(r["snow_ml"]) in mls:
        return None
    first = snow_window(r)[0]
    return (f"graded on {num(r['snow_ml']) or 0:g}\", no longer shown at {GRADED}: the update saved {x[0].astimezone(MT):%Y-%m-%d %H:%M} has "
            + (", ".join(f"{c['first']}..{c['last']}: {c['ml'] or 0:g}\"" for c in near) or "nothing for these mornings")
            + f". A newer row starting {first}, logged by {GRADED} on {first - dt.timedelta(1)}, would have been graded instead, a 0\" one too")


def missed_updates(rows, saved, now):
    """[text] of each update since the start that was due and did not run, or ran late, newest first."""
    out, (day, run) = [], update_due(now)
    day = d(day)
    while day >= STANDING_START:
        ran = update_ran(day, run, rows, saved)
        if not on_time(ran, run):
            out.append(f"{day} {SLOTS[run]} ({f'late, {ran:%H:%M}' if ran else 'missed'})")
        before = [u for u in SLOTS if u < run]
        day, run = (day, before[-1]) if before else (day - dt.timedelta(1), "pm")
    return out


def standing_section(slips, views, rows, day_rows, saved, now):
    """The first update against the graded number, missed updates, what got no grade, times that don't check, and slips. [] while there is nothing."""
    out, few = [], lambda xs: xs[:STANDING_LIST] + ([f"- and {len(xs) - STANDING_LIST} more like these, {len(xs)} in all: `scores/standing_rows.csv`."] if len(xs) > STANDING_LIST else [])
    if started(now):
        table = standing_rows(rows + day_rows, saved, now)
        log, mornings = ([x for x in table if x["kind"] == k] for k in ("row", "morning"))
        flagged = sorted((x for x in log if x["flag"]), key=lambda x: snow_window(x)[0], reverse=True)
        counts = {}
        for x in log:
            k = x["what"].partition(", ")[0]
            counts[k] = counts.get(k, 0) + 1
        out += ["Did the second update help? The overnight update's number against the graded one, only where it and the afternoon update ran on time the day before. "
                f"Under {STANDING_PAIRS} pairs: counts only. A description, never a finding.", "",
                "| Pairs | Same number | Changed | Status | Overnight's mean abs err | Graded one's | Overnight closer (changed) | Graded one closer | Tie | "
                + " | ".join(f"Apart: {k}" for k in PAIR_GROUPS) + " |", "|" + "---|" * 12, pair_line(*second_update(views, rows, saved)), ""]
        late = missed_updates(rows, saved, now)
        out += [f"Updates missed or late: {len(late) or 'none'}" + (f". Newest first: {'; '.join(late)}" if late else "") + ".",
                "Our rows, each with its reason in `scores/standing_rows.csv`: " + (", ".join(f"{k} {n}" for k, n in sorted(counts.items())) or "none") + "."]
        out += few([f"- {x['site']} report {x['snow_from']}: {x['what']}." for x in sorted(mornings, key=lambda x: x["snow_from"], reverse=True)])
        out += few([f"- not graded: {x['issued']} {logged_time(x) or 'no time'} {x['site']} {span(x)}: {x['what']}." for x in reversed(log)
                    if x["what"].startswith(("logged after", "shares a"))])
        out += few([f"- flagged, still graded: {x['issued']} {x['writer']} {x['site']} {span(x)}: {x['flag']}." for x in flagged])
        out += [f"- no time in `writer`, read as 23:59: {r['issued']} {r['site']} {r['start']}..{r['end']} ({r.get('writer') or 'no writer'})."
                for r in rows if source_of(r) == "system" and in_updates(r["issued"]) and not logged_time(r)]
    out += [f"- not scored, {'the early check gives no snow number' if run_of(r) == FIVE_RUN else 'a short update after 9 pm: that report was already falling' if late_row(r) else 'an update row dated before the start'}: {r['issued']} {r['site']} {r['start']}..{r['end']} ({r['writer']})." for r in slips]
    return ["", "### Standing forecast (rule: `pipeline/score_forecasts.py` header, \"Standing forecast\")"] + out + [""] if out else []


# ---------------------------------------------------------------- method and writer (Dec 17 2026; header)
METHOD_RE = re.compile(r"m[1-9][0-9]*")
WRITER_RUNS = ("scan", "morning", "afternoon", SHORT, "chat", "blind") + UPDATE_RUNS   # SCAN.md "Method version"; the updates': header
WRITER_RE = re.compile(r"(?:[a-z]+-[0-9]+(?:\.[0-9]+)*|unknown)/(" + "|".join(WRITER_RUNS) + r")(?:@([01]\d|2[0-3]):[0-5]\d)?")
VERSION_THIN = 20   # ROADMAP §3's thin line: under it a group prints its count only
BEFORE = "before versioning"
M1_START = "2026-12-17"   # SCAN.md "Method version" log: a blank label from this issue date on is a slip, not history
UNLABELLED = "unlabelled"
PW = ("pw_ml", "pw_lo", "pw_hi")


def labels(r):
    """The row's method and writer as logged (blank on rows before Dec 17 2026, and on short rows)."""
    return {k: (r.get(k) or "").strip() for k in VERSION_FIELDS}


def label_text(r, k):
    """How a label prints: blank -> before versioning (issued before M1_START) or unlabelled (from it); off the
    format -> "<value> (malformed)". A writer whose run is blind must be on a source-blind row and the other way round."""
    v = labels(r)[k]
    if not v and is_compare(r):
        return ""   # optional on expert and model rows: nothing to print
    if not v:
        return UNLABELLED if (r.get("issued") or "").strip() >= M1_START else BEFORE
    m = (METHOD_RE if k == "method" else WRITER_RE).fullmatch(v)
    ok = m is not None and (k == "method" or (m.group(1) == "blind") == ((r.get("source") or "system") == "blind"))
    return v.partition("@")[0] if ok else f"{v} (malformed)"   # without the time: a label groups rows


def shifted_lines(rows):
    """Logged rows with a pw_* field that is not a number: most likely the labels shifted left because the three
    empty pw commas were left out. Named on the scorecard; the row is otherwise scored as it parses."""
    bad = [r for r in rows if any((r.get(k) or "").strip() and num(r.get(k)) is None for k in PW)]
    if not bad:
        return []
    return ["", f"**Log check: {len(bad)} row(s) in `live/forecasts.csv` have a pw field that is not a number "
            "(labels shifted by missing empty pw commas?); their labels are not read until the row is fixed:** "
            + "; ".join(f"{r.get('issued')} {r.get('site')} ({', '.join(k for k in PW if (r.get(k) or '').strip())})"
                        for r in bad) + "."]


def range_lines(rows):
    """Rows that keep a score but whose range or mornings can't be read whole (header, "Rows that can't be read")."""
    named = []
    for r in rows:
        if unknown_source(r) or (num(r.get("snow_ml")) is None and not is_compare(r)):   # listed unscorable, or no snow call
            continue
        given = [k for k in ("snow_ml", "snow_lo", "snow_hi") if (r.get(k) or "").strip()]
        lo, hi = num(r.get("snow_lo")), num(r.get("snow_hi"))
        why = [x for x in [not_numbers(r, given)] if x]
        if not is_compare(r):   # one bound is a normal expert row, and a reversed one is already listed
            if len(given) == 2:
                why.append("half a snow range")
            if lo is not None and hi is not None and lo > hi:
                why.append("snow_lo above snow_hi")
            if ((r.get("snow_from") or "") + (r.get("snow_to") or "")).strip() and snow_window(r)[2] != "explicit":
                why.append("snow_from..snow_to not two dates in order")
        if why:
            named.append(f"{r['issued']} {r['site']} {r['start']}..{r['end']} ({source_of(r)}): {', '.join(why)}")
    if not named:
        return []
    return ["", f"**Log check: {len(named)} row(s) in `live/forecasts.csv` have a snow range or report mornings that can't be "
            "read; one of ours is shown without a range and never counted:** " + "; ".join(named) + "."]


def version_lines(scored):
    """Counted snow rows by method version (system rows) and by writer (system and blind)."""
    counted = [x for x in scored if x["counted"] and not is_compare(x)]   # our rows only (system and blind)
    if not counted:
        return []
    out = ["", "### By method version and writer",
           "Counted rows grouped by the labels they were logged with (`pipeline/SCAN.md` \"Method version\"). "
           f"Blank labels: \"{BEFORE}\" before {M1_START}, \"{UNLABELLED}\" from it. "
           f"Under {VERSION_THIN} rows a group shows its count only. A description, not a finding: versions also "
           "differ in season stage and storms."]
    for k, title, xs in (("method", "By method version (system rows)",
                          [x for x in counted if (x.get("source") or "system") == "system"]),
                         ("writer", "By writer (system and blind rows)", counted)):
        groups = {}
        for x in xs:
            groups.setdefault(label_text(x, k), []).append(x)
        cells = []
        for name in sorted(groups, key=lambda g: (g != BEFORE, g)):
            g = groups[name]
            stats = (f", range hit {pct(len(g), sum(1 for x in g if x['hit']))}, bias {st.mean(x['err'] for x in g):+.1f}"
                     if len(g) >= VERSION_THIN else "")
            cells.append(f"{name} {len(g)}{stats}")
        out.append(f"- {title}: " + ("; ".join(cells) or "none") + ".")
    return out


# ---------------------------------------------------------------- RRFS rows (Dec 16 2026; rule in the header)
UTC = dt.timezone.utc
PST = dt.timezone(dt.timedelta(hours=-8))   # SNOTEL's day, all year
MST = dt.timezone(dt.timedelta(hours=-7))   # a report_mt ending in " MST" (Alta: LST all year)
RRFS_SCORER = "2026-12-16r1"
RRFS_SOURCES = ("rrfs", "rrfs-model", "rrfs-utah")
RRFS_LABELS = ("night-before", "morning-of")   # water only
RRFS_SNOW_LABEL = "latest-covering"           # snow: the latest run covering the whole report day
RRFS_CYCLE_H = 6
RRFS_LEAD_H = 60
RRFS_STORED_Z = (6, 7, 8, 11, 12, 13)        # rrfs_save.CLOCK_HOURS: the only hours part A keeps (plus f060)
RRFS_POST_H = 5
RRFS_EVENING = dt.time(20, 0)                # MT, the day before
RRFS_MORNING = dt.time(6, 0)                 # MT, the day itself
RRFS_THIN = 20                               # ROADMAP §3: under 20 site-days a cell is too thin to test
RESORT_SNOW_DAY = 1.0                        # inches reported: a snowy morning in the two-point block's count
RRFS_NEG_IN = 0.005                          # rrfs_save.NEG_WINDOW_IN: run totals cannot fall
RRFS_CO_LOCATED_KM = 2.5                     # = blend_score.CO_LOCATED_KM (its comment has the rule's history);
RRFS_WIDER_KM = 5.0                          # = blend_score.WIDER_KM. Mirrored, not imported: test_rrfs_score.py checks
RRFS_STAKE_AT_FLOW = ("CLN",)                # flow.json's CLN point is the Alta-Collins plot (blend_score.gauge_meta);
                                             # no other stake's position has a source in the repo
# Snowmass default until Aybars decides (DECISIONS.md Dec 16): which saved point each source reads.
RRFS_POINT = {"rrfs": "site", "rrfs-model": "site", "rrfs-utah": "plume"}
RRFS_LEDGER = ["key", "revision", "recorded_utc", "scorer", "source", "site", "day", "label", "run",
               "window_utc", "point", "members", "forecast", "obs", "obs_detail", "counted", "reason"]


def rrfs_run_id(t):
    return t.astimezone(UTC).strftime("%Y%m%d%H")


def rrfs_run_time(s):
    return dt.datetime.strptime(s, "%Y%m%d%H").replace(tzinfo=UTC)


def load_rrfs(runs_dir):
    """Read rrfs/*.csv and *-log.csv from a runs-<season> checkout.
    Returns {"a": {(run, site, member, var): {lead: inches}}, "b": {(run, site, var): {lead: inches}} (mean line),
    "members": {run: [control, m001, ...]}, "bstat": {(run, site): (status, detail)}, "points": {site: (lat, lon, km)},
    "runs": set of run ids with part A rows}."""
    st_ = {"a": {}, "b": {}, "members": {}, "bstat": {}, "points": {}, "bpoints": {}, "runs": set()}
    folder = pathlib.Path(runs_dir) / "rrfs"
    for f in sorted(folder.glob("*-log.csv")):
        with f.open() as fh:
            for r in csv.DictReader(fh):
                if r["part"] == "A" and r["status"] == "members":
                    names = (r["detail"].split(":", 1)[1].split() if ":" in r["detail"] else [])
                    st_["members"][r["run_utc"]] = ["control"] + names
                elif r["part"] == "B" and r["status"] in ("verified", "unverified", "refused", "absent"):
                    st_["bstat"][(r["run_utc"], r["site"])] = (r["status"], r["detail"])
    for f in sorted(folder.glob("*.csv")):
        if f.name.endswith("-log.csv"):
            continue
        with f.open() as fh:
            for r in csv.DictReader(fh):
                if r["part"] == "A":
                    try:
                        v = float(r["value_in"])
                    except ValueError:
                        continue
                    st_["a"].setdefault((r["run_utc"], r["site"], r["member"], r["var"]), {})[int(r["lead_h"])] = v
                    st_["runs"].add(r["run_utc"])
                    st_["points"][r["site"]] = (r["point_lat"], r["point_lon"], r["point_km"])
                elif r["part"] == "B" and r["member"] == "mean" and r["value_in"] != "":
                    st_["b"].setdefault((r["run_utc"], r["site"], r["var"]), {})[int(r["lead_h"])] = float(r["value_in"])
                    st_["bpoints"][r["site"]] = (r["point_lat"], r["point_lon"], r["point_km"])
    return st_


def report_clocks(main_dir):
    """site code -> "HH:MM" (MT wall clock) of its primary stake's report, or None where obs.json has none."""
    try:
        cfg = json.loads((main_dir / "pipeline" / "obs.json").read_text())
    except Exception:
        return {}
    return {code: next((r.get("report_mt") for r in reps if r.get("primary")), None)
            for code, reps in (cfg.get("reports") or {}).items()}


def station_day_window(day):
    """SNOTEL's day D: midnight to midnight PST, in UTC."""
    s = dt.datetime.combine(day, dt.time(0), PST).astimezone(UTC)
    return s, s + dt.timedelta(hours=24)


def report_window(morning, hhmm):
    """(S, E, reason). The stake's report clock (MT wall clock, or MST all year if it ends " MST") on morning-1
    to the same clock on morning."""
    if not hhmm:
        return None, None, "no report time for this stake in obs.json (report_mt)"
    tz = MST if hhmm.endswith(" MST") else MT
    h, m = (int(x) for x in hhmm.split()[0].split(":"))
    e = dt.datetime.combine(morning, dt.time(h, m), tz).astimezone(UTC)
    s = dt.datetime.combine(morning - dt.timedelta(1), dt.time(h, m), tz).astimezone(UTC)
    return s, e, None


def stored_hours_reason(s, e):
    """Why part A (stored only at 06/07/08/11/12/13Z) cannot give this window exactly, or None."""
    for t in (s, e):
        if t.minute or t.second or t.hour not in RRFS_STORED_Z:
            return (f"window {s:%H:%M}Z-{e:%H:%M}Z: {t:%H:%M}Z is not a stored hour (06/07/08/11/12/13Z); "
                    "not moved to the nearest one")
    return None


def pick_run(s, e, cutoff):
    """Latest run R on the 6-hourly grid with R <= s, R + 60 h >= e and R + 5 h <= cutoff; None if none."""
    latest = min(s, cutoff - dt.timedelta(hours=RRFS_POST_H)).astimezone(UTC)
    r = latest.replace(minute=0, second=0, microsecond=0)
    r -= dt.timedelta(hours=r.hour % RRFS_CYCLE_H)
    if r > latest:
        r -= dt.timedelta(hours=RRFS_CYCLE_H)
    return r if r + dt.timedelta(hours=RRFS_LEAD_H) >= e else None


def rrfs_cutoffs(day):
    """{label: posting deadline (UTC)} for an observation day."""
    return {"night-before": dt.datetime.combine(day - dt.timedelta(1), RRFS_EVENING, MT).astimezone(UTC),
            "morning-of": dt.datetime.combine(day, RRFS_MORNING, MT).astimezone(UTC)}


def _leads(run, s, e):
    rt = rrfs_run_time(run)
    return round((s - rt).total_seconds() / 3600), round((e - rt).total_seconds() / 3600)


def member_mean(store, run, site, var, s, e):
    """(mean inches, n members, reason). Every member the save's log lists for the run, or nothing."""
    names = store["members"].get(run)
    if run not in store["runs"]:
        return None, 0, f"run {run}: not in the save"
    if not names:
        return None, 0, f"run {run}: no members line in the save's log"
    sh, eh = _leads(run, s, e)
    vals = []
    for m in names:
        t = store["a"].get((run, site, m, var)) or {}
        lo, hi = (0.0 if sh == 0 else t.get(sh)), t.get(eh)
        if lo is None or hi is None:
            return None, 0, f"run {run} {site}: {m} has no stored {var} at lead {sh if lo is None else eh}"
        if hi - lo < -RRFS_NEG_IN:
            return None, 0, f"run {run} {site}: {m} {var} falls {hi - lo:.4f} over the window"
        vals.append(max(hi - lo, 0.0))
    return round(sum(vals) / len(vals), 4), len(vals), None


def utah_mean(store, run, site, s, e):
    """(inches, status, reason) from the picture's mean snow line, verified charts only. The reading at the
    window's start is used even at lead 0 (a line on the zero line is read half a line width up; differencing
    two such readings cancels that)."""
    status, detail = store["bstat"].get((run, site), (None, ""))
    if status != "verified":
        return None, status or "not read", f"run {run} {site}: chart {status or 'not read'}{': ' + detail if detail else ''}"
    t = store["b"].get((run, site, "snow_utah")) or {}
    sh, eh = _leads(run, s, e)
    lo, hi = t.get(sh), t.get(eh)
    if lo is None or hi is None:
        return None, "verified", f"run {run} {site}: no mean snow reading at hour {sh if lo is None else eh}"
    if hi - lo < -RRFS_NEG_IN:
        return None, "verified", f"run {run} {site}: mean snow falls {hi - lo:.4f} over the window"
    return round(max(hi - lo, 0.0), 4), "verified", None


def point_code(source, site, store):
    """Which saved point a source reads (RRFS_POINT). Part B has one point, the picture's; part A has <CODE>
    and, where the picture's point differs, <CODE>-plume."""
    if RRFS_POINT[source] == "plume" and source != "rrfs-utah" and any(k[1] == f"{site}-plume" for k in store["a"]):
        return f"{site}-plume"
    return site


def build_rrfs_rows(store, sites_water, sites_snow, clocks, first_day, water_last, snow_last):
    """Forecast rows {source, site, day, label, run, s, e, value, members, point} and notes [(source, site, day,
    label, reason)], plus chart-days for the left-out count {(run, site, s): (status, noaa water)}."""
    rows, notes, charts = [], [], {}
    day = first_day
    while day <= max(water_last or first_day, snow_last or first_day):
        cut = rrfs_cutoffs(day)
        if water_last and day <= water_last:
            s, e = station_day_window(day)
            for site in sites_water:
                for label in RRFS_LABELS:
                    run_t = pick_run(s, e, cut[label])
                    why = stored_hours_reason(s, e)
                    if run_t is None:
                        notes.append(("rrfs", site, day, label, "no run both covers the day and had posted by the cutoff"))
                        continue
                    if why:
                        notes.append(("rrfs", site, day, label, why))
                        continue
                    run = rrfs_run_id(run_t)
                    pc = point_code("rrfs", site, store)
                    v, n, why = member_mean(store, run, pc, "apcp", s, e)
                    if v is None:
                        notes.append(("rrfs", site, day, label, why))
                        continue
                    rows.append({"source": "rrfs", "site": site, "day": day, "label": label, "run": run,
                                 "s": s, "e": e, "value": v, "members": n, "point": pc})
        if snow_last and day <= snow_last:
            label = RRFS_SNOW_LABEL
            for site in sites_snow:
                s, e, why0 = report_window(day, clocks.get(site))
                if why0:
                    for src in ("rrfs-model", "rrfs-utah"):
                        notes.append((src, site, day, label, why0))
                    continue
                run_t = pick_run(s, e, e)   # no posting cutoff: the latest run starting at or before S
                if run_t is None:
                    for src in ("rrfs-model", "rrfs-utah"):
                        notes.append((src, site, day, label, "no run covers the morning"))
                    continue
                run = rrfs_run_id(run_t)
                why = stored_hours_reason(s, e)
                pc = point_code("rrfs-model", site, store)
                if why:
                    notes.append(("rrfs-model", site, day, label, why))
                else:
                    v, n, why = member_mean(store, run, pc, "asnow", s, e)
                    if v is None:
                        notes.append(("rrfs-model", site, day, label, why))
                    else:
                        rows.append({"source": "rrfs-model", "site": site, "day": day, "label": label, "run": run,
                                     "s": s, "e": e, "value": v, "members": n, "point": pc})
                if s.minute or e.minute:
                    notes.append(("rrfs-utah", site, day, label, f"window ends {e:%H:%M}Z, off the whole hour"))
                    continue
                v, status, why = utah_mean(store, run, site, s, e)
                # Chart-day for the left-out count: NOAA's water mean at the picture's own point, same run and hours.
                if (run, site, s) not in charts:
                    wp = f"{site}-plume" if any(k[1] == f"{site}-plume" for k in store["a"]) else site
                    w = None if stored_hours_reason(s, e) else member_mean(store, run, wp, "apcp", s, e)[0]
                    charts[(run, site, s)] = (status if v is not None or status != "verified" else "verified-unread", w)
                if v is None:
                    notes.append(("rrfs-utah", site, day, label, why))
                    continue
                rows.append({"source": "rrfs-utah", "site": site, "day": day, "label": label, "run": run,
                             "s": s, "e": e, "value": v, "members": "", "point": f"{site} (picture)"})
        day += dt.timedelta(1)
    return rows, notes, charts


RESORT = "-resort"                           # rrfs_save.RESORT: a site saved at its resort; also the sources built from it
RESORT_FIRST_RUN = "2026121100"              # no resort row from an earlier run (header, "RRFS and HRRR at the resort")
RRFS_WATER_SOURCES = ("rrfs", "rrfs" + RESORT)   # scored against SNOTEL water; the other RRFS sources against reports


def own_sites(store):
    """The site codes a save holds, without its second points (<CODE>-plume, <CODE>-resort)."""
    return {k for (_, k, _, _) in store["a"] if not k.endswith(("-plume", RESORT))}


def resort_rows(store, site_of, resorts, clocks, first_day, water_last, snow_last):
    """build_rrfs_rows on the save's <CODE>-resort values alone (header, "RRFS and HRRR at the resort"): rrfs-resort and
    rrfs-model-resort rows. None from a run before RESORT_FIRST_RUN."""
    view = {**store, "b": {}, "bstat": {}, "a": {(run, site[:-len(RESORT)], m, var): t for (run, site, m, var), t
                                                in store["a"].items() if site.endswith(RESORT)}}
    sites = sorted(own_sites(view))
    built, _, _ = build_rrfs_rows(view, [s for s in sites if s in site_of.values()], [s for s in sites if s in resorts],
                                  clocks, first_day, water_last, snow_last)
    return [{**r, "source": r["source"] + RESORT, "point": r["site"] + RESORT} for r in built if r["run"] >= RESORT_FIRST_RUN]


def score_rrfs(runs_dir, main_dir, obs_dir, water, site_of, src, last_day, now):
    """Build, observe and ledger the RRFS rows. Returns (scored, built, notes, charts, store), or None with no save."""
    store = load_rrfs(runs_dir)
    if not store["runs"]:
        return None   # no save to read (an empty or failed checkout): the scorecard shows no RRFS lines this run
    first_day = min(rrfs_run_time(r) for r in store["runs"]).astimezone(MT).date()
    today = now.astimezone(MT).date()
    saved = own_sites(store)
    sites_water = sorted(s for s in saved if any(v == s for v in site_of.values()))
    resorts = load_resorts(main_dir)[0]
    clocks = report_clocks(main_dir)
    sites_snow = sorted(s for s in saved if s in resorts)
    snow_last = today if dt.datetime.combine(today, dt.time(13), UTC) <= now else today - dt.timedelta(1)
    built, notes, charts = build_rrfs_rows(store, sites_water, sites_snow, clocks, first_day, last_day, snow_last)
    built += resort_rows(store, site_of, resorts, clocks, first_day, last_day, snow_last)
    reported = load_reported(main_dir)
    ledger_p = obs_dir / "scores" / "rrfs_ledger.csv"
    latest = {e["key"]: e for e in read_ledger(ledger_p)}
    new = []
    for r in built:
        key = "|".join([r["source"], r["site"], r["day"].isoformat(), r["label"]])
        if r["source"] in RRFS_WATER_SOURCES:
            stations = sorted(t for t, s in site_of.items() if s == r["site"])
            obs, daily, _, reason = window_obs(stations, water, src, r["day"], r["day"])
            detail, counted = json.dumps(daily, separators=(",", ":"), sort_keys=True), True
        else:
            resort = resorts[r["site"]]
            obs, daily, prov, reason = snow_obs(resort, reported, r["day"], r["day"])
            detail, counted = json.dumps(prov, separators=(",", ":"), sort_keys=True), verified_report(prov)
        prev = latest.get(key)
        live = prev is not None and prev["obs"] not in ("", None)
        base = {"key": key, "recorded_utc": now.isoformat(timespec="minutes"), "scorer": RRFS_SCORER,
                "source": r["source"], "site": r["site"], "day": r["day"].isoformat(), "label": r["label"],
                "run": r["run"], "window_utc": f"{r['s']:%Y-%m-%dT%HZ}..{r['e']:%Y-%m-%dT%HZ}", "point": r["point"],
                "members": r["members"], "forecast": r["value"]}
        if obs is not None:
            entry = {**base, "obs": obs, "obs_detail": detail, "counted": counted}
            same = live and all(str(prev[k]) == str(entry[k]) for k in ("run", "window_utc", "point", "members",
                                                                       "forecast", "obs", "obs_detail", "counted"))
            if not same:
                entry.update(revision=0 if prev is None else int(prev["revision"]) + 1,
                             reason="first score" if prev is None else ("restored" if not live else "forecast or observation changed"))
                new.append(entry)
                latest[key] = entry
        elif live and r["source"] not in RRFS_WATER_SOURCES and r["day"] <= today:
            # A report this score rested on was corrected away (reported.csv is permanent). SNOTEL snapshots age
            # out after 30 days, so a water score is kept when its observation is no longer on hand.
            entry = {**base, "revision": int(prev["revision"]) + 1, "obs": "", "obs_detail": "", "counted": "",
                     "reason": f"invalidated: {reason}"}
            new.append(entry)
            latest[key] = entry
    for key, prev in list(latest.items()):   # a stake whose report time was withdrawn keeps no scored row
        if prev["source"] not in RRFS_WATER_SOURCES and prev["obs"] not in ("", None) and prev["site"] in clocks \
                and not clocks[prev["site"]]:
            entry = {**prev, "revision": int(prev["revision"]) + 1, "recorded_utc": now.isoformat(timespec="minutes"),
                     "scorer": RRFS_SCORER, "obs": "", "obs_detail": "", "counted": "",
                     "reason": "invalidated: no report time for this stake in obs.json (report_mt)"}
            new.append(entry)
            latest[key] = entry
    if new:
        exists = ledger_p.exists()
        with ledger_p.open("a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=RRFS_LEDGER)
            if not exists:
                w.writeheader()
            w.writerows(new)
    scored = []
    for e in latest.values():
        if e["obs"] in ("", None):
            continue
        fc, ob = float(e["forecast"]), float(e["obs"])
        scored.append({**e, "forecast": fc, "obs": ob, "err": round(fc - ob, 4),
                       "counted": str(e["counted"]) == "True"})
    scored.sort(key=lambda x: (x["source"], x["day"], x["site"], x["label"]))
    with (obs_dir / "scores" / "scored_rrfs.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RRFS_LEDGER + ["err"], extrasaction="ignore")
        w.writeheader()
        w.writerows(scored)
    return scored, built, notes, charts, store, rrfs_pairs(store, main_dir, sorted(saved))


def rrfs_km(lat1, lon1, lat2, lon2):
    """Great-circle km, as blend_score.great_circle_km."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def rrfs_pairs(store, main_dir, sites):
    """{(source, site): (text, co-located?)}: the saved model point's distance to what the rows are scored against
    (gauges: obs.json lat/lon; stake: only those in RRFS_STAKE_AT_FLOW have a position)."""
    def load(name):
        try:
            return json.loads((main_dir / "pipeline" / name).read_text())
        except Exception:
            return {}
    gauges = {s["code"]: s["stations"] for s in load("obs.json").get("sites", [])}
    flow = {s["code"]: s for s in load("flow.json").get("sites", [])}
    out = {}
    for site in sites:
        for source in RRFS_SOURCES:
            p = (store["bpoints"] if source == "rrfs-utah" else store["points"]).get(
                site if source == "rrfs-utah" else point_code(source, site, store))
            if source == "rrfs":
                targets = [(g["name"], g.get("lat"), g.get("lon")) for g in gauges.get(site, [])]
            elif site in RRFS_STAKE_AT_FLOW and site in flow:
                targets = [(f"{flow[site]['name']} plot (flow.json)", flow[site]["lat"], flow[site]["lon"])]
            else:
                targets = [("stake", None, None)]
            kms = [None if p is None or la is None else rrfs_km(float(p[0]), float(p[1]), la, lo) for _, la, lo in targets]
            far = None if not kms or None in kms else max(kms)
            label = ("co-located" if far is not None and far <= RRFS_CO_LOCATED_KM + 1e-9 else
                     "mismatched; within 5 km" if far is not None and far <= RRFS_WIDER_KM + 1e-9 else
                     "mismatched" if far is not None else "not co-located")
            txt = ", ".join(f"{n} {k:.1f} km" if k is not None else f"{n}: distance not measured"
                            for (n, _, _), k in zip(targets, kms))
            out[(source, site)] = (f"model point to {txt or 'no gauge'}: {label}", label == "co-located")
    return out


def rrfs_days(xs):
    n = len({x["day"] for x in xs})
    return f"{n} day" if n == 1 else f"{n} days"


def rrfs_cell(xs, digits):
    """(N cell with distinct days, mean abs err cell, bias cell). Under RRFS_THIN rows: n only."""
    n, days = len(xs), rrfs_days(xs)
    if n < RRFS_THIN:
        return f"{n} ({days}; under {RRFS_THIN}: no statistic)", "—", "—"
    return (f"{n} ({days})", f"{st.mean(abs(x['err']) for x in xs):.{digits}f}",
            f"{st.mean(x['err'] for x in xs):+.{digits}f}")


RRFS_NAMES = {"rrfs": "RRFS NOAA water mean (rrfs)", "rrfs-model": "RRFS model snow mean (rrfs-model)",
              "rrfs-utah": "RRFS Utah plume snow mean (rrfs-utah)"}


def rrfs_table(scored, pairs):
    """The RRFS table: single days, pooled over co-located pairs only."""
    co = [x for x in scored if (pairs.get((x["source"], x["site"])) or ("", False))[1]]
    out = ["", "| RRFS, single days, co-located pairs only (not storm windows: not comparable with the System tables) "
           "| Rows (days) | Mean abs err | Bias |", "|---|---|---|---|"]
    for label in RRFS_LABELS:
        xs = [x for x in co if x["source"] == "rrfs" and x["label"] == label]
        for title, ys in ((f"{RRFS_NAMES['rrfs']}, {label} run, every station day", xs),
                          (f"{RRFS_NAMES['rrfs']}, {label} run, wet days", [x for x in xs if max(x["obs"], x["forecast"]) >= WET_DAY])):
            out.append("| {} | {} | {} | {} |".format(title, *rrfs_cell(ys, 2)))
    for srcname in ("rrfs-model", "rrfs-utah"):
        xs = [x for x in co if x["source"] == srcname and x["counted"]]
        out.append("| {}, {} run | {} | {} | {} |".format(RRFS_NAMES[srcname], RRFS_SNOW_LABEL, *rrfs_cell(xs, 1)))
    return out


def rrfs_notes(scored, built, notes, charts, store, pairs=None):
    """The RRFS subsection: how rows are made, the table, per-site n with pairing, what could not be made, the
    left-out charts, newest rows. The resort rows have their own block (resort_point_lines)."""
    pairs = pairs or {}
    scored = [x for x in scored if x["source"] in RRFS_SOURCES]
    out = ["", "### RRFS rows (built by the scorer from the RRFS save; rule in score_forecasts.py's header)",
           "RRFS rows: the ensemble mean only, so no range. The water rows are SNOTEL gauges, not the resort: the "
           "resort's reported snow is what a chase is judged on (DECISIONS.md Dec 16). Water against SNOTEL's own day "
           "(midnight to midnight PST, 08Z, an exact stored hour; the system's water rows are calendar days MT, 1 h "
           "earlier, uncorrected). Water runs: night-before = latest run covering the whole day and posted (start + 5 h) "
           "by 20:00 MT the day before; morning-of = by 06:00 MT that day. Snow against the stake's report clock "
           "(obs.json report_mt), one run per morning (latest-covering): the latest run that starts at or before the "
           "report time the morning before. For a 05:00 stake that is 12z the day before, on screen from about 10:00 "
           "MST that day (in daylight time 06z, from about 05:00 MDT); for Alta (04:00 MST all year) 06z, from about "
           "04:00 MST. It is not the run on screen at 20:00 the night before. Pairing: each site line gives the "
           f"distance from the saved model point to its gauge(s) or stake; co-located = within {RRFS_CO_LOCATED_KM:g} "
           f"km (blend_score.py's cuts; {RRFS_WIDER_KM:g} km the wider one). Only co-located pairs enter the table; a "
           "far pair is not a test of RRFS. RRFS rows never count as a forecast logged in the list below. Cells under "
           "20 rows print n only (ROADMAP §3)."]
    out += rrfs_table(scored, pairs)
    for srcname in RRFS_SOURCES:
        b = [x for x in built if x["source"] == srcname]
        sc = [x for x in scored if x["source"] == srcname]
        out.append(f"- RRFS {srcname}: rows built {len(b)}, scored {len(sc)} ({rrfs_days(sc)})" +
                   ("" if srcname == "rrfs" else f" ({sum(1 for x in sc if x['counted'])} on a counted report)") + ".")
        xs = [x for x in sc if x["counted"] or srcname == "rrfs"]
        for site in sorted({x["site"] for x in xs}):
            txt, co = pairs.get((srcname, site), ("model point to its gauge or stake: distance not measured: not co-located", False))
            parts = []
            for label in (RRFS_LABELS if srcname == "rrfs" else (RRFS_SNOW_LABEL,)):
                ys = [x for x in xs if x["site"] == site and x["label"] == label]
                n, mae, bias = rrfs_cell(ys, 2 if srcname == "rrfs" else 1)
                parts.append(f"{label} n={len(ys)} ({rrfs_days(ys)})" +
                             (f" abs err {mae} bias {bias}" if co and mae != "—" else ""))
            out.append(f"  - RRFS {srcname} {site}: " + ", ".join(parts) + f"; {txt}.")
        kinds = {}
        for nsrc, _, _, _, why in notes:
            if nsrc == srcname:
                k = why.split(": ", 1)[-1] if why.startswith("run ") else why
                k = k.split(" at lead ")[0].split(" at hour ")[0]
                k = k.split(":")[0] if k.startswith("chart ") else k
                kinds[k] = kinds.get(k, 0) + 1
        if kinds:
            out.append(f"  - RRFS {srcname}, no row (one per site, day and run label): " +
                       "; ".join(f"{v} {k}" for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])[:6]) + ".")
    groups = {}
    for (run, site, s), (status, w) in charts.items():
        g = {"verified": "kept", "unverified": "left out", "refused": "left out"}.get(status, "no picture or not read")
        groups.setdefault(g, {}).setdefault(status, []).append(w)
    def wtxt(ws):
        ws = [w for w in ws if w is not None]
        return f"NOAA water mean {st.mean(ws):.2f}\" (n={len(ws)})" if ws else "NOAA water n/a"
    line = []
    for g in ("kept", "left out", "no picture or not read"):
        allw = [w for v in groups.get(g, {}).values() for w in v]
        by = ", ".join(f"{k} {len(v)}" for k, v in sorted(groups.get(g, {}).items())) or "none"
        line.append(f"{g} {len(allw)} ({by}; {wtxt(allw)})")
    if charts:
        out.append("- RRFS rrfs-utah chart-days (one per run, site and window): " + "; ".join(line) +
                   ". A wetter mean on the left-out days would mean the verified-only score leans dry.")
    pts = store.get("points", {})
    for site in sorted({k[:-6] for k in pts if k.endswith("-plume")}):
        a, p = pts.get(site), pts.get(f"{site}-plume")
        if a and p:
            km = 2 * 6371.0 * math.asin(math.sqrt(math.sin(math.radians(float(p[0]) - float(a[0])) / 2) ** 2 +
                                                   math.cos(math.radians(float(a[0]))) * math.cos(math.radians(float(p[0]))) *
                                                   math.sin(math.radians(float(p[1]) - float(a[1])) / 2) ** 2))
            out.append(f"- RRFS points at {site}: rrfs and rrfs-model read the site's grid point {a[0]}, {a[1]}; "
                       f"rrfs-utah the picture's, whose NOAA grid point is {p[0]}, {p[1]} ({km:.1f} km apart). Which one "
                       "is scored is Aybars's call (DECISIONS.md Dec 16).")
    if scored:
        out += ["", "| RRFS row (newest 12) | Day | Run | Window (UTC) | RRFS | Observed | Error | Counted | Pairing |",
                "|---|---|---|---|---|---|---|---|---|"]
        for x in sorted(scored, key=lambda x: (x["day"], x["source"], x["site"], x["label"]))[-12:]:
            pair = (pairs.get((x["source"], x["site"])) or ("distance not measured",))[0].replace("model point to ", "")
            out.append(f"| RRFS {x['source']} {x['site']} {x['label']} | {x['day']} | {x['run']} | {x['window_utc']} | "
                       f"{x['forecast']:g} | {x['obs']:g} | {x['err']:+g} | {'yes' if x['counted'] else 'no'} | {pair} |")
    return out


# ---------------------------------------------------------------- HRRR rows and the same-day baseline (Dec 16 2026; header)
HRRR_SCORER = "2026-12-16h1"
HRRR_SOURCE = {"rrfs": "hrrr", "rrfs-model": "hrrr-model"}   # build_rrfs_rows' names -> HRRR's
WATER_DAY_SOURCES = ("rrfs", "hrrr", "hrrr" + RESORT, "blend", "blend-resort")   # scored against SNOTEL water; the rest against reports
PAIR_SETS = (("water", "night-before", ("rrfs", "hrrr")),
             ("water", "night-before", ("rrfs", "hrrr", "blend")),
             ("water", "night-before", ("rrfs", "hrrr", "blend", "system")),
             ("water", "morning-of", ("rrfs", "hrrr")),
             ("water", "morning-of", ("rrfs", "hrrr", "blend")),
             ("snow", RRFS_SNOW_LABEL, ("rrfs-model", "hrrr-model")))
NAMES = {"rrfs": "RRFS water mean", "hrrr": "HRRR water", "blend": "Blend water", "system": "System call (water_ml)",
         "rrfs-model": "RRFS model snow mean", "hrrr-model": "HRRR model snow"}


def load_hrrr(runs_dir):
    """The RRFS save's part H in load_rrfs's shape, one member named `hrrr`, so build_rrfs_rows can build from it."""
    st_ = {"a": {}, "b": {}, "members": {}, "bstat": {}, "points": {}, "bpoints": {}, "runs": set()}
    for f in sorted((pathlib.Path(runs_dir) / "rrfs").glob("*.csv")):
        if f.name.endswith("-log.csv"):
            continue
        with f.open() as fh:
            for r in csv.DictReader(fh):
                if r["part"] != "H":
                    continue
                try:
                    v = float(r["value_in"])
                except ValueError:
                    continue
                st_["a"].setdefault((r["run_utc"], r["site"], "hrrr", r["var"]), {})[int(r["lead_h"])] = v
                st_["runs"].add(r["run_utc"])
                st_["members"][r["run_utc"]] = ["hrrr"]
                st_["points"][r["site"]] = (r["point_lat"], r["point_lon"], r["point_km"])
    return st_


def _fetched_after(snapshot, cut):
    """True if the snapshot's own full `fetched` time is after cut (unreadable or absent: the file name stands)."""
    try:
        t = dt.datetime.fromisoformat(snapshot["fetched"].replace("Z", "+00:00"))
        return (t if t.tzinfo else t.replace(tzinfo=UTC)) > cut
    except Exception:
        return False


def blend_rows(runs_dir, sites, first_day, water_last, points=()):
    """Blend water rows for station days (header): (rows, notes), rows shaped like build_rrfs_rows'. Days from
    first_day (or the first snapshot's, if later) to water_last. A site in points whose snapshot has a gauge_check gives
    two: blend (read there, at the plume site) and blend-resort (header, "Forecast point")."""
    folder = pathlib.Path(runs_dir) / "runs" / "nbm"
    snaps = []
    for f in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            snaps.append((dt.datetime.strptime(f.stem, "%Y%m%d%H%M").replace(tzinfo=UTC), f))
        except ValueError:
            continue
    rows, notes, cache = [], [], {}

    def read(f):
        if f not in cache:
            try:
                cache[f] = json.loads(f.read_text())
                cache[f].get("sites")
            except Exception:
                cache[f] = None
        return cache[f]

    if not snaps or not water_last:
        return rows, notes
    day = max(first_day or dt.date.min, snaps[0][0].astimezone(MT).date())
    while day <= water_last:
        s, e = station_day_window(day)
        for label, cut in rrfs_cutoffs(day).items():
            pick = [x for x in snaps if x[0] <= cut]
            if not pick:
                notes += [("blend", site, day, label, "no Blend snapshot fetched by the cutoff") for site in sites]
                continue
            # The file name drops the seconds: in the cutoff's own minute the full fetch time decides.
            while pick and cut - pick[-1][0] < dt.timedelta(minutes=1) and _fetched_after(read(pick[-1][1]), cut):
                pick.pop()
            if not pick:
                notes += [("blend", site, day, label, "no Blend snapshot fetched by the cutoff") for site in sites]
                continue
            t, f = pick[-1]
            read(f)
            for site in sites:
                data = None if cache[f] is None else (cache[f].get("sites") or {})
                if data is None:
                    notes.append(("blend", site, day, label, f"snapshot {f.stem}: unreadable"))
                    continue
                own = data.get(site) or {}
                at = point_text(own)
                reads = [("blend", own, f"{site} at {at}" if site in points and at else site)]
                if site in points and "gauge_check" in own:
                    reads = [("blend", water_read(own), site), ("blend-resort",) + reads[0][1:]]
                for source, read_, point in reads:
                    hw = read_.get("hourly_water") or {}
                    if not hw.get("in"):
                        notes.append((source, site, day, label, f"snapshot {f.stem}: no hourly water for the site"))
                        continue
                    t0 = dt.datetime.fromisoformat(hw["t0"].replace("Z", "+00:00"))
                    vals = [v for i, v in enumerate(hw["in"]) if s < t0 + dt.timedelta(hours=i) <= e]
                    if len(vals) != 24 or any(v is None for v in vals):
                        notes.append((source, site, day, label, f"snapshot {f.stem}: {sum(v is not None for v in vals)} of 24 hours"))
                        continue
                    rows.append({"source": source, "site": site, "day": day, "label": label, "run": f.stem, "s": s, "e": e,
                                 "value": round(sum(vals), 4), "members": "", "point": point})
        day += dt.timedelta(1)
    return rows, notes


def ledger_day_rows(built, ledger_p, scored_p, water, site_of, src, main_dir, now, scorer, void=None):
    """Observe, ledger and return the latest scores of single-day rows: score_rrfs's ledger rules, for the HRRR and
    Blend rows (sources in WATER_DAY_SOURCES against SNOTEL water, the rest against the report). void = {key:
    reason}: keys whose chosen forecast source is on hand but has no usable value, so a live score from an older
    one is invalidated (a key merely absent from built keeps its score: observations and snapshots age out)."""
    today = now.astimezone(MT).date()
    resorts, clocks, reported = load_resorts(main_dir)[0], report_clocks(main_dir), load_reported(main_dir)
    latest = {e["key"]: e for e in read_ledger(ledger_p)}
    new = []
    for r in built:
        key = "|".join([r["source"], r["site"], r["day"].isoformat(), r["label"]])
        water_row = r["source"] in WATER_DAY_SOURCES
        if water_row:
            stations = sorted(t for t, s in site_of.items() if s == r["site"])
            obs, daily, _, reason = window_obs(stations, water, src, r["day"], r["day"])
            detail, counted = json.dumps(daily, separators=(",", ":"), sort_keys=True), True
        else:
            obs, daily, prov, reason = snow_obs(resorts[r["site"]], reported, r["day"], r["day"])
            detail, counted = json.dumps(prov, separators=(",", ":"), sort_keys=True), verified_report(prov)
        prev = latest.get(key)
        live = prev is not None and prev["obs"] not in ("", None)
        base = {"key": key, "recorded_utc": now.isoformat(timespec="minutes"), "scorer": scorer,
                "source": r["source"], "site": r["site"], "day": r["day"].isoformat(), "label": r["label"],
                "run": r["run"], "window_utc": f"{r['s']:%Y-%m-%dT%HZ}..{r['e']:%Y-%m-%dT%HZ}", "point": r["point"],
                "members": r["members"], "forecast": r["value"]}
        if obs is not None:
            entry = {**base, "obs": obs, "obs_detail": detail, "counted": counted}
            same = live and all(str(prev[k]) == str(entry[k]) for k in ("run", "window_utc", "point", "members",
                                                                       "forecast", "obs", "obs_detail", "counted"))
            if not same:
                entry.update(revision=0 if prev is None else int(prev["revision"]) + 1,
                             reason="first score" if prev is None else ("restored" if not live else "forecast or observation changed"))
                new.append(entry)
                latest[key] = entry
        elif live and not water_row and r["day"] <= today:
            entry = {**base, "revision": int(prev["revision"]) + 1, "obs": "", "obs_detail": "", "counted": "",
                     "reason": f"invalidated: {reason}"}
            new.append(entry)
            latest[key] = entry
    for key, reason in sorted((void or {}).items()):
        prev = latest.get(key)
        if prev is not None and prev["obs"] not in ("", None):
            entry = {**prev, "revision": int(prev["revision"]) + 1, "recorded_utc": now.isoformat(timespec="minutes"),
                     "scorer": scorer, "obs": "", "obs_detail": "", "counted": "", "reason": f"invalidated: {reason}"}
            new.append(entry)
            latest[key] = entry
    for key, prev in list(latest.items()):   # a stake whose report time was withdrawn keeps no scored row
        if prev["source"] not in WATER_DAY_SOURCES and prev["obs"] not in ("", None) and prev["site"] in clocks \
                and not clocks[prev["site"]]:
            entry = {**prev, "revision": int(prev["revision"]) + 1, "recorded_utc": now.isoformat(timespec="minutes"),
                     "scorer": scorer, "obs": "", "obs_detail": "", "counted": "",
                     "reason": "invalidated: no report time for this stake in obs.json (report_mt)"}
            new.append(entry)
            latest[key] = entry
    if new:
        exists = ledger_p.exists()
        with ledger_p.open("a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=RRFS_LEDGER)
            if not exists:
                w.writeheader()
            w.writerows(new)
    scored = []
    for e in latest.values():
        if e["obs"] in ("", None):
            continue
        fc, ob = float(e["forecast"]), float(e["obs"])
        scored.append({**e, "forecast": fc, "obs": ob, "err": round(fc - ob, 4), "counted": str(e["counted"]) == "True"})
    scored.sort(key=lambda x: (x["source"], x["day"], x["site"], x["label"]))
    with scored_p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RRFS_LEDGER + ["err"], extrasaction="ignore")
        w.writeheader()
        w.writerows(scored)
    return scored


def score_hrrr(runs_dir, main_dir, obs_dir, water, site_of, src, last_day, now):
    """Build, observe and ledger the HRRR and Blend rows. Returns a dict, or None with neither in the save."""
    store = load_hrrr(runs_dir)
    today = now.astimezone(MT).date()
    snow_last = today if dt.datetime.combine(today, dt.time(13), UTC) <= now else today - dt.timedelta(1)
    resorts, clocks = load_resorts(main_dir)[0], report_clocks(main_dir)
    try:
        plume_sites = json.loads((main_dir / "pipeline" / "plumes.json").read_text()).get("rrfs_sites") or []
    except Exception:
        plume_sites = []
    built, notes, hpairs, saved = [], [], {}, []
    if store["runs"]:
        first_day = min(rrfs_run_time(r) for r in store["runs"]).astimezone(MT).date()
        saved = sorted(own_sites(store))
        sites_water = [s for s in saved if any(v == s for v in site_of.values())]
        sites_snow = [s for s in saved if s in resorts]
        b, n, _ = build_rrfs_rows(store, sites_water, sites_snow, clocks, first_day, last_day, snow_last)
        built = [{**r, "source": HRRR_SOURCE[r["source"]]} for r in b if r["source"] in HRRR_SOURCE]
        built += [{**r, "source": HRRR_SOURCE[r["source"][:-len(RESORT)]] + RESORT}
                  for r in resort_rows(store, site_of, resorts, clocks, first_day, last_day, snow_last)]
        notes = [(HRRR_SOURCE[x[0]],) + tuple(x[1:]) for x in n if x[0] in HRRR_SOURCE]
        hpairs = {(HRRR_SOURCE[k[0]], k[1]): v for k, v in rrfs_pairs(store, main_dir, saved).items() if k[0] in HRRR_SOURCE}
    else:
        first_day = None
    sites_blend = sorted(s for s in plume_sites if any(v == s for v in site_of.values()))
    bbuilt, bnotes = blend_rows(runs_dir, sites_blend, first_day, last_day, fcst_points(main_dir))
    if not built and not bbuilt:
        return None
    sc = obs_dir / "scores"
    scored = ledger_day_rows(built, sc / "hrrr_ledger.csv", sc / "scored_hrrr.csv", water, site_of, src, main_dir,
                             now, HRRR_SCORER)
    # A chosen snapshot without a usable value ("snapshot <name>: ..." notes) supersedes any older one's score.
    void = {"|".join([n[0], n[1], n[2].isoformat(), n[3]]): n[4] for n in bnotes if n[4].startswith("snapshot ")}
    bscored = ledger_day_rows(bbuilt, sc / "blend_day_ledger.csv", sc / "scored_blend_day.csv", water, site_of, src,
                              main_dir, now, HRRR_SCORER, void)
    return {"scored": scored, "built": built, "notes": notes, "pairs": hpairs, "store": store,
            "bscored": bscored, "bbuilt": bbuilt, "bnotes": bnotes, "reads": read_points(main_dir)}


def near_gauges(p, stations):
    """(every gauge's distance as text, the gauges within RRFS_CO_LOCATED_KM) of the point p = (lat, lon) or None. A gauge
    with no position is never near (header, "Water by gauge")."""
    kms = [(g, rrfs_km(float(p[0]), float(p[1]), g["lat"], g["lon"])) for g in stations if p and g.get("lat")]
    return (", ".join(f"{g['name']} {km:.1f} km" for g, km in kms) or "not measured",
            [g["triplet"] for g, km in kms if km <= RRFS_CO_LOCATED_KM + 1e-9])


def at_gauges(xs, near):
    """The water rows xs against the mean of the gauges near alone, from the readings each row stores. A row without all of
    them is left out."""
    out = []
    for x in xs:
        got = [(json.loads(x.get("obs_detail") or "{}").get(t) or {}).get(x["day"]) for t in near]
        if got and None not in got:
            obs = round(st.mean(got), 2)
            out.append({**x, "obs": obs, "err": round(x["forecast"] - obs, 4)})
    return out


def gauge_cell(xs, near):
    """rrfs_cell for one water line: xs already at the near gauges, or with none near the count and no statistic."""
    if near:
        return rrfs_cell(xs, 2)
    return f"{len(xs)} ({rrfs_days(xs)}; no gauge within {RRFS_CO_LOCATED_KM:g} km: no statistic)", "—", "—"


def read_points(main_dir):
    """{site: ((plume text, near gauges), (resort text, near gauges))}: the name of each point a moved site's NBM is read at,
    its km to each gauge, and the gauges its water is graded at."""
    try:
        flow, obs = (json.loads((main_dir / "pipeline" / n).read_text())["sites"] for n in ("flow.json", "obs.json"))
    except Exception:
        return {}
    gauges = {s["code"]: s["stations"] for s in obs}

    def text(kind, p, site):
        km, near = near_gauges((p["lat"], p["lon"]), gauges.get(site, []))
        return f"{kind} ({p['name']}) | {km}", near
    return {s["code"]: (text("plume site", s, s["code"]), text("resort", s["fcst_point"], s["code"]))
            for s in flow if s.get("fcst_point")}


def two_point_lines(bs, reads):
    """NBM water at two points (header, "Gauge check"): station days with both reads of one snapshot, each against
    the gauges near its own point. Nothing until there is one."""
    resort = {(x["site"], x["day"], x["label"], x["run"]): x for x in bs if x["source"] == "blend-resort"}
    if not resort:
        return []
    both = [(x, resort[k]) for x in bs if x["source"] == "blend" and x["point"] == x["site"]
            for k in [(x["site"], x["day"], x["label"], x["run"])] if k in resort]
    if not both:
        return []
    out = ["", "NBM water at two points, a parallel check and not a test: the same snapshot read at the plume site (the read "
           "used above and in the pairing) and at the resort, on the same station days, each graded only at the site's "
           f"gauges within {RRFS_CO_LOCATED_KM:g} km of that point (none: no statistic). Two lines graded at different gauges don't "
           "compare the two points.", "",
           "| Site, run | Read at | Distance to its gauge(s) | Rows (days) | Mean abs err | Bias |", "|---|---|---|---|---|---|"]
    for site in sorted({p["site"] for p, _ in both}):
        for label in RRFS_LABELS:
            xs = [b for b in both if b[0]["site"] == site and b[0]["label"] == label]
            for i, (where, near) in enumerate(reads.get(site) or (("plume site | not measured", []), ("resort | not measured", []))):
                if xs:
                    ys = [b[i] for b in xs]
                    out.append("| {}, {} | {} | {} | {} | {} |".format(site, label, where, *gauge_cell(at_gauges(ys, near) if near else ys, near)))
    new = sorted((b for b in both if b[0]["label"] == "night-before"), key=lambda b: (b[0]["day"], b[0]["site"]))[-6:]
    if new:
        out += ["", "| Newest, night-before run | Site | NBM at the plume site | NBM at the resort | SNOTEL, mean of the site's gauges |", "|---|---|---|---|---|"]
        out += [f"| {p['day']} | {p['site']} | {p['forecast']:.2f} | {r['forecast']:.2f} | {p['obs']:.2f} |" for p, r in new]
    return out + [""]


def resort_point_lines(rrfs, hrrr, main_dir):
    """RRFS and HRRR at two points (header, "RRFS and HRRR at the resort"): site-days with a scored row at both points from
    one run and label. rrfs, hrrr: score_rrfs's and score_hrrr's results, or None. Nothing until there is one."""
    try:
        flow, obs = ({s["code"]: s for s in json.loads((main_dir / "pipeline" / n).read_text())["sites"]}
                     for n in ("flow.json", "obs.json"))
    except Exception:
        flow, obs = {}, {}
    body, sites = [], set()
    for model, scored, store, water, snow in ((("RRFS", rrfs[0], rrfs[4], "rrfs", "rrfs-model"),) if rrfs else ()) + (
            (("HRRR", hrrr["scored"], hrrr["store"], "hrrr", "hrrr-model"),) if hrrr else ()):
        by = {(x["source"], x["site"], x["label"], x["day"], x["run"]): x for x in scored if x["counted"]}
        for kind, src, labels, digits in (("water", water, RRFS_LABELS, 2), ("snow", snow, (RRFS_SNOW_LABEL,), 1)):
            both = [(x, by[(src + RESORT, *k[1:])]) for k, x in by.items() if k[0] == src and (src + RESORT, *k[1:]) in by]
            for site, label in sorted({(p["site"], p["label"]) for p, _ in both},
                                      key=lambda t: (t[0], labels.index(t[1]))):
                sites.add(site)
                name = flow.get(site) or {}
                for i, (code, where) in enumerate(((site, f"plume site ({name.get('name', site)})"),
                                                   (site + RESORT, f"resort ({(name.get('fcst_point') or {}).get('name', site)})"))):
                    p = store["points"].get(code)
                    far, near = near_gauges(p, (obs.get(site) or {}).get("stations", []))
                    xs = [b[i] for b in both if (b[0]["site"], b[0]["label"]) == (site, label)]
                    if kind == "snow":
                        far, floor, cell = "stake distance not measured", RESORT_SNOW_DAY, rrfs_cell(xs, digits)
                    else:   # header, "Water by gauge"
                        xs = at_gauges(xs, near) if near else xs
                        floor, cell = WET_DAY, gauge_cell(xs, near)
                    n, mae, bias = cell
                    fell = sum(1 for x in xs if x["obs"] >= floor)   # observed only
                    body.append("| {} {}, {}, {} | {} | {} | {} | {} | {} | {} |".format(model, kind, site, label, where, far,
                                                                                       n, fell, mae, bias))
    if not body:
        return []
    clocks = report_clocks(main_dir)
    no_clock = sorted(s for s in sites if not clocks.get(s))
    return ["", "### RRFS and HRRR at two points", "A parallel check and not a test: the same run read at the plume site (the read "
            "used in every table above) and at the resort, on the days both have a row. Water is graded only at the site's "
            f"gauges within {RRFS_CO_LOCATED_KM:g} km of that line's point (none: no statistic), so two lines graded at different gauges "
            "don't compare the two points; snow is graded against counted reports. Which point a later review leans on is "
            "settled by geography, not by these scores: snow at the resort, where the report is made; water in the pairing "
            "stays at the plume site. With snow or rain counts the days it fell (a reported "
            f"{RESORT_SNOW_DAY:g}\" or more for snow, {WET_DAY:g}\" of water or more at the line's gauges for water, "
            "or at the mean of the site's gauges where none is near); an average over mostly "
            "dry days says little about snow days." + (f" No snow rows at {', '.join(no_clock)}: no report time in `obs.json`." if no_clock else ""),
            "", "| Model, site, run | Read at | Distance to its gauge(s) or stake | Rows (days) | With snow or rain | "
            "Mean abs err | Bias |", "|---|---|---|---|---|---|---|"] + body


TOWN_END_H = 13                              # UTC: the saved hour nearest the observer's reading (header, "Observer in town")
TOWN_HOURS = (6, 9)                          # a reading outside 6 to 9 am is not the morning's


def town_readings(path):
    """{date ISO: inches} from fetch_obs.py's town-observer.csv, usable readings only (header, "Observer in town")."""
    out = {}
    try:
        with path.open() as f:
            for r in csv.DictReader(f):
                v, hour = r["water_in"].strip(), r["water_hour"].strip()
                if re.fullmatch(r"T|\d*\.?\d+", v) and hour.isdigit() and TOWN_HOURS[0] <= int(hour) <= TOWN_HOURS[1]:
                    out[d(r["date"]).isoformat()] = 0.0 if v == "T" else float(v)
    except (OSError, KeyError, AttributeError, ValueError):
        return out
    return out


def rank_corr(a, b):
    """Spearman's rank correlation, ties at their mean rank; None where either side never changes."""
    def ranks(v):
        s = sorted(v)
        return [s.index(x) + (s.count(x) - 1) / 2 for x in v]
    x, y = ranks(a), ranks(b)
    return None if len(set(x)) < 2 or len(set(y)) < 2 else st.correlation(x, y)


def town_pairs(stores, site, readings):
    """[(morning ISO, town water, {model: forecast})]: mornings with a reading and every model in stores {name: store}."""
    out = []
    for m in sorted(readings):
        e = dt.datetime.combine(d(m), dt.time(TOWN_END_H), UTC)
        s = e - dt.timedelta(1)
        run = rrfs_run_id(pick_run(s, e, e))
        fc = {name: member_mean(store, run, site + RESORT, "apcp", s, e)[0] for name, store in stores.items()} if run >= RESORT_FIRST_RUN else {}
        if fc and None not in fc.values():
            out.append((m, readings[m], fc))
    return out


def town_lines(rrfs, hrrr, main_dir, obs_dir):
    """RRFS and HRRR water at Winter Park against the observer in town (header, "Observer in town"). Nothing without both or a reading."""
    try:
        cfg = json.loads((main_dir / "pipeline" / "obs.json").read_text())
        town = cfg["town_observer"]
        stake = next(r["stake_ft"] for r in cfg["reports"][town["site"]] if r.get("primary"))
    except Exception:
        return []
    stores = {"RRFS": rrfs[4], "HRRR": hrrr["store"]} if rrfs and hrrr else {}
    pairs = town_pairs(stores, town["site"], town_readings(obs_dir / "latest" / "town-observer.csv")) if stores else []
    if not pairs:
        return []
    obs, n = [o for _, o, _ in pairs], len(pairs)
    out = ["", "Winter Park's water against the observer in town, a description and not a test: does the model's water go up and down with "
           f"what fell? The observer reads at {town['elev_ft']:,} ft, about {round(stake - town['elev_ft'], -2):,} ft below the resort's stake, where less "
           "falls, so this never says whether an amount is right, and no error is given. Forecast: the resort point, 6 am to 6 am MST; reading: about 8 am "
           "to 8 am. Both models on the same mornings. Weak on few storms: at 20 mornings a true correlation of 0.7 can come out "
           "anywhere from about 0.4 to 0.9. In no pooled number and no review's reading.", "",
           f"| Winter Park resort water | Observer from the model's point | Mornings | Town had {WET_DAY:g}\"+ | Rank correlation | {WET_DAY:g}\"+: both / "
           "forecast only / town only |", "|---|---|---|---|---|---|"]
    for name, store in stores.items():
        fc, p = [f[name] for _, _, f in pairs], store["points"].get(town["site"] + RESORT)
        km = f"{rrfs_km(float(p[0]), float(p[1]), town['lat'], town['lon']):.1f} km" if p else "not measured"
        count, corr, hits = f"{n} (under {RRFS_THIN}: no statistic)", "—", "—"
        if n >= RRFS_THIN:
            r = rank_corr(obs, fc)
            wet = [(o >= WET_DAY, f >= WET_DAY) for o, f in zip(obs, fc)]
            count, corr = str(n), "—" if r is None else f"{r:.2f}"
            hits = " / ".join(str(wet.count(k)) for k in ((True, True), (False, True), (True, False)))
        out.append(f"| {name} | {km} | {count} | {sum(o >= WET_DAY for o in obs)} | {corr} | {hits} |")
    return out


def system_day_calls(rows):
    """{(site, day ISO, "night-before"): water_ml} from the system's single-day rows issued before the day (header)."""
    out = {}
    for r in rows:   # file order: a later line issued the same date (an evening revision) replaces the earlier one
        if (r.get("source") or "system") != "system" or r["start"] != r["end"]:
            continue
        try:
            day, issued, ml = d(r["start"]), d(r["issued"]), float(r["water_ml"])
        except (ValueError, KeyError):
            continue
        if issued >= day or not math.isfinite(ml):
            continue
        k = (r["site"], day.isoformat(), "night-before")
        if k not in out or issued >= out[k][0]:
            out[k] = (issued, ml)
    return {k: v[1] for k, v in out.items()}


def paired(sets, scored_by_source, system_calls, rrfs_pairs_map):
    """[(kind, label, sources, {source: [{"day", "err"}]})]: every member's error on the site-days (and label) all
    members have, against the RRFS row's observation; only site-days whose RRFS pair is co-located; snow on
    counted reports only."""
    out = []
    for kind, label, sources in sets:
        base = "rrfs" if kind == "water" else "rrfs-model"
        fc = {}
        for srcname in sources:
            if srcname == "system":
                fc[srcname] = {k: v for k, v in system_calls.items() if k[2] == label}
            else:
                fc[srcname] = {(x["site"], x["day"], x["label"]): x["forecast"]
                               for x in scored_by_source.get(srcname, []) if x["label"] == label
                               and (kind == "water" or x["counted"])}
        obs = {(x["site"], x["day"], x["label"]): x["obs"] for x in scored_by_source.get(base, [])
               if x["label"] == label and (kind == "water" or x["counted"])
               and (rrfs_pairs_map.get((base, x["site"])) or ("", False))[1]}
        keys = set(obs)
        for srcname in sources:
            keys &= set(fc[srcname])
        out.append((kind, label, sources, {srcname: [{"day": k[1], "err": round(fc[srcname][k] - obs[k], 4)}
                                                     for k in sorted(keys)] for srcname in sources}))
    return out


def hrrr_notes(h, rrfs, rows):
    """The HRRR and baseline subsection: HRRR's own table, per-site lines, what could not be made, the pairing."""
    scored, pairs = h["scored"], h["pairs"]
    out = ["", "### HRRR rows and the same-day baseline (built by the scorer; rule in score_forecasts.py's header)",
           "HRRR rows are built exactly as the RRFS rows above (same windows, same run for each label, same points), "
           "from HRRR's own numbers saved beside RRFS. One deterministic run, so no range; error = HRRR minus observed. "
           "Blend water (the NBM lane's snapshot newest by the same cutoffs) is scored on the same station days. "
           "None of these rows counts as a forecast logged. The pairing table puts the members on the same site-days "
           "only: a day missing any member is dropped from that set; one observation per site-day; co-located RRFS "
           f"pairs only; cells under {RRFS_THIN} rows print n only."]
    co = [x for x in scored if (pairs.get((x["source"], x["site"])) or ("", False))[1]]
    out += ["", "| HRRR, single days, co-located pairs only (not storm windows) | Rows (days) | Mean abs err | Bias |",
            "|---|---|---|---|"]
    for label in RRFS_LABELS:
        xs = [x for x in co if x["source"] == "hrrr" and x["label"] == label]
        for title, ys in ((f"HRRR water (hrrr), {label} run, every station day", xs),
                          (f"HRRR water (hrrr), {label} run, wet days", [x for x in xs if max(x["obs"], x["forecast"]) >= WET_DAY])):
            out.append("| {} | {} | {} | {} |".format(title, *rrfs_cell(ys, 2)))
    xs = [x for x in co if x["source"] == "hrrr-model" and x["counted"]]
    out.append("| HRRR model snow (hrrr-model), {} run | {} | {} | {} |".format(RRFS_SNOW_LABEL, *rrfs_cell(xs, 1)))
    for srcname in ("hrrr", "hrrr-model"):
        b = [x for x in h["built"] if x["source"] == srcname]
        sc = [x for x in scored if x["source"] == srcname]
        out.append(f"- HRRR {srcname}: rows built {len(b)}, scored {len(sc)} ({rrfs_days(sc)})" +
                   ("" if srcname == "hrrr" else f" ({sum(1 for x in sc if x['counted'])} on a counted report)") + ".")
        xs = [x for x in sc if x["counted"] or srcname == "hrrr"]
        for site in sorted({x["site"] for x in xs}):
            txt, isco = pairs.get((srcname, site), ("model point to its gauge or stake: distance not measured: not co-located", False))
            parts = []
            for label in (RRFS_LABELS if srcname == "hrrr" else (RRFS_SNOW_LABEL,)):
                ys = [x for x in xs if x["site"] == site and x["label"] == label]
                n, mae, bias = rrfs_cell(ys, 2 if srcname == "hrrr" else 1)
                parts.append(f"{label} n={len(ys)} ({rrfs_days(ys)})" + (f" abs err {mae} bias {bias}" if isco and mae != "—" else ""))
            out.append(f"  - HRRR {srcname} {site}: " + ", ".join(parts) + f"; {txt}.")
        out += no_row_line(f"HRRR {srcname}", [x for x in h["notes"] if x[0] == srcname])
    bs = [x for x in h["bscored"] if x["source"] == "blend"]
    plume = [x for x in bs if x["point"] == x["site"]]   # header, "Forecast point"
    out.append(f"- Blend (blend): rows built {sum(1 for x in h['bbuilt'] if x['source'] == 'blend')}, scored {len(bs)} ({rrfs_days(bs)}); read at the site's own "
               "coordinates (Open-Meteo), cell not stored, so it takes the RRFS pair's co-location in the pairing."
               + (f" {len(bs) - len(plume)} of them read at the resort, not where RRFS and HRRR are: left out of the pairing."
                  if len(bs) > len(plume) else ""))
    for srcname in ("blend", "blend-resort"):
        out += no_row_line(f"Blend {srcname}", [n for n in h["bnotes"] if n[0] == srcname])
    out += two_point_lines(h["bscored"], h.get("reads") or {})
    if rrfs:
        by = {"rrfs": [x for x in rrfs[0] if x["source"] == "rrfs"],
              "rrfs-model": [x for x in rrfs[0] if x["source"] == "rrfs-model"],
              "hrrr": [x for x in scored if x["source"] == "hrrr"],
              "hrrr-model": [x for x in scored if x["source"] == "hrrr-model"], "blend": plume}
        res = paired(PAIR_SETS, by, system_day_calls(rows), rrfs[5])
        out += ["", "| Same site-days (co-located RRFS pairs; one observation per site-day) | Member | Rows (days) | "
                "Mean abs err | Bias |", "|---|---|---|---|---|"]
        for kind, label, sources, errs in res:
            setname = f"{kind}, {label}: " + " + ".join(sources)
            for srcname in sources:
                out.append("| {} | {} | {} | {} | {} |".format(setname, NAMES[srcname],
                                                             *rrfs_cell(errs[srcname], 2 if kind == "water" else 1)))
    else:
        out.append("- Same-day pairing: no RRFS rows this run, so no pairing.")
    return out


# ---------------------------------------------------------------- Utah Snow Ensemble rows (Dec 17 2026; header)
UTAH_SCORER = "2026-12-22u4"
UTAH_SOURCE = "utah-ens"
UTAH_NAME = "model: Utah Snow Ensemble"
UTAH_SITES = {"alta": "CLN"}                  # utah/<name>/ on runs-<season> -> site code (keep_runs.TEXT_SITES)
UTAH_STATS = ("P10", "P50", "P90")            # recorded only, most likely (proxy), recorded only (header)
UTAH_CYCLE_H = 12                             # 00z and 12z runs
UTAH_POST_H = 16                              # names the run for an issue time (header); not a posting time
UTAH_POSTS = "alta-text"                      # the text page's product name in plumes publish-times.csv
UTAH_PICS = "ens"                             # fetch_plumes.py's: "ens" = a run's first check, "ens-<CODE>" = one site
UTAH_PICS_ALL = 9                             # plume sites fetched when "ens" rows were the only ones (plumes.json)
UTAH_CHECK_MAX = dt.timedelta(minutes=15)     # an "ens" fetch time is the check's start; plumes.yml's job limit
UTAH_BOUNDS = pathlib.Path(__file__).resolve().parent / "utah_post_bounds.csv"
UTAH_LATE, UTAH_UNSHOWN, UTAH_UNREAD = UTAH_DROPS = (       # the posting check's reasons (header)
    "posted late", "not shown to be posted by the issue time", "posting log unreadable")
UTAH_ISSUE = dt.time(10, 0)                   # MT on the issue date: the morning scan's clock
UTAH_LEADS = tuple(range(1, 8))               # the PR 51 lead slices' days; nothing else is built
UTAH_STEP_H = 6                               # the text table's step (00/06/12/18Z)
UTAH_MAX_SHIFT_H = 2                          # an end is moved to the nearest stored step only this far
UTAH_LEDGER = ["key", "revision", "recorded_utc", "scorer", "source", "site", "day", "lead", "run", "window_utc",
               "shift_h", "forecast", "lo", "hi", "nbm", "nbm_snapshot", "obs", "obs_detail", "counted", "reason"]


def load_utah(runs_dir):
    """{site: {run id: {"t": [UTC times], "P10"|"P50"|"P90": [inches or None], "point": str}}} from
    utah/<name>/*.json (snow_total). A file that is not a whole run is skipped and counted under "bad"."""
    out, bad = {}, 0
    for name, site in UTAH_SITES.items():
        for f in sorted((pathlib.Path(runs_dir) / "utah" / name).glob("*.json")):
            try:
                j = json.loads(f.read_text())
                t = j["tables"]["snow_total"]
                times = [dt.datetime.strptime(x, "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC) for x in t["times"]]
                rec = {"t": times, "point": j.get("point") or ""}
                for k in UTAH_STATS:
                    v = t["rows"][k]
                    if len(v) != len(times):
                        raise ValueError("row length")
                    rec[k] = [None if x is None else float(x) for x in v]
                if j["run"] != f.stem:
                    raise ValueError("run name")
                rrfs_run_time(j["run"])
            except Exception:
                bad += 1
                continue
            out.setdefault(site, {})[f.stem] = rec
    return out, bad


def utah_issue(morning, lead):
    """The issue instant (UTC) of a lead-L row for report morning M: UTAH_ISSUE MT on M - L."""
    return dt.datetime.combine(morning - dt.timedelta(lead), UTAH_ISSUE, MT).astimezone(UTC)


def utah_run_for(issue):
    """Latest run R on the 12 h grid with R + UTAH_POST_H <= issue (header: always 00z of the issue date)."""
    latest = issue - dt.timedelta(hours=UTAH_POST_H)
    r = latest.replace(minute=0, second=0, microsecond=0)
    r -= dt.timedelta(hours=r.hour % UTAH_CYCLE_H)
    return r


def load_posts(log_p, bounds_p=None, site=None):
    """{"log": {run: (Last-Modified, first fetch)}, "bounds": {run: latest possible posting}, "checks": {run: end of the
    check that first saw all sites' pictures}, "problems": [str]}, times UTC or None. site: a plume code, for that site's
    picture (header, family means); None = the Alta text page. A file that is missing or can't be read is a problem,
    never an exception (header, "Posting check")."""
    def when(x):
        try:
            t = dt.datetime.fromisoformat((x or "").strip().replace("Z", "+00:00"))
            return t.astimezone(UTC) if t.tzinfo else None
        except ValueError:
            return None

    def table(p, cols):
        with open(p, newline="") as f:
            r = csv.DictReader(x for x in f if not x.startswith("#"))
            if not set(cols) <= set(r.fieldnames or []):
                raise ValueError("columns missing")
            return list(r)

    own, col = (f"{UTAH_PICS}-{site}", "pictures_utc") if site else (UTAH_POSTS, "latest_utc")
    out = {"log": {}, "bounds": {}, "checks": {}, "problems": []}
    try:
        for r in table(log_p or "", ("product", "run", "first_last_modified", "first_fetched", "sites_at_first_seen")):
            if r["product"] == own:
                out["log"].setdefault(r["run"], (when(r["first_last_modified"]), when(r["first_fetched"])))
            elif site and r["product"] == UTAH_PICS:   # its Last-Modified is one site's only: never used
                t, n = when(r["first_fetched"]), num(r["sites_at_first_seen"])
                out["checks"].setdefault(r["run"], t + UTAH_CHECK_MAX if t and n and n >= UTAH_PICS_ALL else None)
    except Exception as e:
        out["problems"].append(f"plumes publish-times.csv ({type(e).__name__})")
    try:
        out["bounds"] = {r["run"]: when(r[col]) for r in table(bounds_p or UTAH_BOUNDS, ("run", col))
                         if (r[col] or "").strip()}
    except Exception as e:
        out["problems"].append(f"utah_post_bounds.csv ({type(e).__name__})")
    return out


def utah_own_times(run, posts):
    """(Last-Modified, first fetch) of the run's own log row; one before the run's start is None, as is a missing row's."""
    lm, fetched = posts["log"].get(run, (None, None))
    return (None if lm and lm < rrfs_run_time(run) else lm), fetched


def utah_unposted(run, issue, posts):
    """None if the run is shown to have been posted by the issue instant, else one of UTAH_DROPS (header)."""
    lm, fetched = own = utah_own_times(run, posts)
    if any(t and t <= issue for t in (own if any(own) else (posts["bounds"].get(run), posts["checks"].get(run)))):
        return None
    if any(own):
        return UTAH_LATE if lm else UTAH_UNSHOWN
    return UTAH_UNREAD if posts["problems"] else UTAH_UNSHOWN


def utah_window(morning, hhmm):
    """(S, E, shift hours of E, reason): the stake's report window with each end moved to the nearest stored step."""
    s, e, why = report_window(morning, hhmm)
    if why:
        return None, None, None, why
    out = []
    for t in (s, e):
        base = t.replace(minute=0, second=0, microsecond=0)
        steps = [base - dt.timedelta(hours=base.hour % UTAH_STEP_H) + dt.timedelta(hours=k * UTAH_STEP_H)
                 for k in (0, 1)]
        best = min(steps, key=lambda x: abs((x - t).total_seconds()))
        if abs((best - t).total_seconds()) > UTAH_MAX_SHIFT_H * 3600:
            return None, None, None, (f"report time {hhmm}: {t:%H:%M}Z is more than {UTAH_MAX_SHIFT_H} h from a stored "
                                      "6 h step; not moved")
        out.append(best)
    return out[0], out[1], round((out[1] - e).total_seconds() / 3600, 2), None


def utah_value(rec, run_t, s, e):
    """({"P10", "P50", "P90"}: inches over [s, e], reason): differences of the cumulative statistics (header)."""
    if s < run_t:
        return None, "window starts before the run"
    idx = {t: i for i, t in enumerate(rec["t"])}
    if e not in idx or (s != run_t and s not in idx):
        return None, f"no stored step at {(e if e not in idx else s):%Y-%m-%dT%HZ}"
    out = {}
    for k in UTAH_STATS:
        a = 0.0 if s == run_t else rec[k][idx[s]]
        b = rec[k][idx[e]]
        if a is None or b is None:
            if k == "P50":
                return None, f"no P50 at {(s if a is None else e):%Y-%m-%dT%HZ}"
            out[k] = None            # dP10 / dP90 are recorded only; a gap there never drops the row
            continue
        out[k] = round(b - a, 1)
    if out["P50"] < 0:
        return None, "P50 falls over the window"
    return out, None                 # crossed dP10 / dP90 are kept as recorded (header)


def utah_nbm(snaps, read, site, morning, issue):
    """(snow inches, snapshot stem, reason): the newest Blend snapshot fetched by the issue instant, on its MT date."""
    pick = [x for x in snaps if x[0] <= issue and x[0].astimezone(MT).date() == issue.astimezone(MT).date()]
    while pick and issue - pick[-1][0] < dt.timedelta(minutes=1) and _fetched_after(read(pick[-1][1]) or {}, issue):
        pick.pop()
    if not pick:
        return None, None, "no Blend snapshot fetched on the issue date by the issue time"
    f = pick[-1][1]
    data = read(f)
    days = (((data or {}).get("sites") or {}).get(site) or {}).get("days") or []
    v = next((x.get("snow_in") for x in days if x.get("morning") == morning.isoformat()), None)
    v = num(v)
    if v is None:
        return None, f.stem, f"snapshot {f.stem}: no snow for morning {morning}"
    return v, f.stem, None


def build_utah_rows(store, runs_dir, clocks, snow_last, value, posts):
    """(rows, notes): one row per site, report morning and lead (header). notes: (site, morning, lead, reason).
    value(rec, run_t, s, e) -> ({"P10", "P50", "P90"[, "flag"]}, reason): utah_value or fam_value.
    posts: {site: load_posts' times}, for the posting check."""
    folder = pathlib.Path(runs_dir) / "runs" / "nbm"
    snaps = []
    for f in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            snaps.append((dt.datetime.strptime(f.stem, "%Y%m%d%H%M").replace(tzinfo=UTC), f))
        except ValueError:
            continue
    cache = {}

    def read(f):
        if f not in cache:
            try:
                cache[f] = json.loads(f.read_text())
            except Exception:
                cache[f] = None
        return cache[f]

    rows, notes = [], []
    for site, runs in sorted(store.items()):
        if not runs or not snow_last:
            continue
        first_run = min(runs)
        first = rrfs_run_time(first_run).astimezone(MT).date() + dt.timedelta(1)
        day = first
        while day <= snow_last:
            s, e, shift, why = utah_window(day, clocks.get(site))
            for lead in UTAH_LEADS:
                if why:
                    notes.append((site, day, lead, why))
                    continue
                issue = utah_issue(day, lead)
                run_t = utah_run_for(issue)
                run = rrfs_run_id(run_t)
                if run not in runs:
                    notes.append((site, day, lead, f"run {run}: " + ("before the archive's first run" if run < first_run
                                                                     else "not archived")))
                    continue
                unposted = utah_unposted(run, issue, posts[site])
                if unposted:                     # before any value is looked at (header, "Posting check")
                    notes.append((site, day, lead, f"run {run}: {unposted}"))
                    continue
                v, why2 = value(runs[run], run_t, s, e)
                if v is None:
                    notes.append((site, day, lead, f"run {run}: {why2}"))
                    continue
                nb, stem, _ = utah_nbm(snaps, read, site, day, issue)
                at = "" if nb is None else point_text(read(folder / f"{stem}.json")["sites"][site])
                rows.append({"site": site, "day": day, "lead": lead, "run": run, "s": s, "e": e, "shift": shift,
                             "lo": v["P10"], "ml": v["P50"], "hi": v["P90"], "nbm": nb, "nbm_snapshot": stem or "",
                             "nbm_point": at, "point": runs[run].get("point", ""), "flag": v.get("flag", "")})
            day += dt.timedelta(1)
    return rows, notes


def score_utah(runs_dir, main_dir, obs_dir, now, posts_path=None, bounds_path=None):
    """Build, observe and ledger the Utah Snow Ensemble rows. Returns a dict, or None with no utah/ runs.
    posts_path: plumes publish-times.csv; without it only runs with a bound can be shown posted (header)."""
    store, bad = load_utah(runs_dir)
    if not any(store.values()):
        return None
    return score_utah_stores([(UTAH_SOURCE, store, utah_value)], bad, runs_dir, main_dir, obs_dir, now,
                             "utah_ens_ledger.csv", "scored_utah_ens.csv", UTAH_LEDGER,
                             {s: load_posts(posts_path, bounds_path) for s in UTAH_SITES.values()})


def score_utah_stores(stores, bad, runs_dir, main_dir, obs_dir, now, ledger_name, scored_name, cols,
                      posts):
    """Shared by the pooled rows and the family-mean rows: stores = [(source, store, value function)]. posts: {site:
    load_posts' times} for the posting check."""
    today = now.astimezone(MT).date()
    snow_last = today if dt.datetime.combine(today, dt.time(13), UTC) <= now else today - dt.timedelta(1)
    resorts, clocks, reported = load_resorts(main_dir)[0], report_clocks(main_dir), load_reported(main_dir)
    built, notes, runs_n = [], [], {}
    for source, store, value in stores:
        store = {s: r for s, r in store.items() if s in resorts}
        b, n = build_utah_rows(store, runs_dir, clocks, snow_last, value, posts)
        built += [{**r, "source": source} for r in b]
        notes += [(*x, source) for x in n]
        runs_n[source] = {s: len(r) for s, r in store.items()}
    ledger_p, points = obs_dir / "scores" / ledger_name, fcst_points(main_dir)
    upgrade_header(ledger_p, cols)
    latest = {e["key"]: e for e in read_ledger(ledger_p)}
    new, waiting = [], {}   # waiting rows by source, so each family table counts its own
    for r in built:
        key = "|".join([r["source"], r["site"], r["day"].isoformat(), f"lead {r['lead']}"])
        obs, _, prov, reason = snow_obs(resorts[r["site"]], reported, r["day"], r["day"])
        prev = latest.get(key)
        live = prev is not None and prev["obs"] not in ("", None)
        base = {"key": key, "recorded_utc": now.isoformat(timespec="minutes"), "scorer": UTAH_SCORER,
                "source": r["source"], "site": r["site"], "day": r["day"].isoformat(), "lead": r["lead"],
                "run": r["run"], "window_utc": f"{r['s']:%Y-%m-%dT%HZ}..{r['e']:%Y-%m-%dT%HZ}", "shift_h": r["shift"],
                "forecast": r["ml"], "lo": "" if r["lo"] is None else r["lo"],
                "hi": "" if r["hi"] is None else r["hi"], "nbm": "" if r["nbm"] is None else r["nbm"],
                "nbm_snapshot": r["nbm_snapshot"]}
        if "flag" in cols:
            base["flag"] = r["flag"]
        if "nbm_point" in cols:
            base["nbm_point"] = r["nbm_point"]
        if obs is not None:
            entry = {**base, "obs": obs, "obs_detail": json.dumps(prov, separators=(",", ":"), sort_keys=True),
                     "counted": verified_report(prov)}
            same = live and all(str(prev.get(k, "")) == str(entry.get(k, "")) for k in (
                "run", "window_utc", "shift_h", "forecast", "lo", "hi", "nbm", "nbm_snapshot", "obs", "obs_detail",
                "counted", "flag"))
            if not same:
                entry.update(revision=0 if prev is None else int(prev["revision"]) + 1,
                             reason="first score" if prev is None else ("restored" if not live else "forecast, NBM or report changed"))
                new.append(entry)
                latest[key] = entry
        elif live and r["day"] <= today:
            entry = {**base, "revision": int(prev["revision"]) + 1, "obs": "", "obs_detail": "", "counted": "",
                     "reason": f"invalidated: {reason}"}
            new.append(entry)
            latest[key] = entry
        else:
            waiting[r["source"]] = waiting.get(r["source"], 0) + 1
    withheld, gone = set(), {}   # log unreadable, or it lost this run: not scored this run, ledger untouched (header)
    for key, prev in list(latest.items()):   # no scored row without a report time, or for a run not shown posted
        if prev["obs"] in ("", None):
            continue
        why = None
        if prev["site"] in clocks and not clocks[prev["site"]]:
            why = "no report time for this stake in obs.json (report_mt)"
        elif prev["site"] in posts:
            times = posts[prev["site"]]
            unposted = utah_unposted(prev["run"], utah_issue(d(prev["day"]), int(prev["lead"])), times)
            if unposted == UTAH_UNREAD:
                withheld.add(key)
            elif unposted and not any(utah_own_times(prev["run"], times)) and prev["run"] not in times["bounds"]:
                withheld.add(key)
                gone[prev["source"]] = gone.get(prev["source"], 0) + 1
            elif unposted:
                why = f"run {prev['run']} {unposted}"
        if why:
            entry = {**prev, "revision": int(prev["revision"]) + 1, "recorded_utc": now.isoformat(timespec="minutes"),
                     "scorer": UTAH_SCORER, "obs": "", "obs_detail": "", "counted": "",
                     "reason": f"invalidated: {why}"}
            new.append(entry)
            latest[key] = entry
    if new:
        exists = ledger_p.exists()
        with ledger_p.open("a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            if not exists:
                w.writeheader()
            w.writerows(new)
    scored = []
    for e in latest.values():
        if e["obs"] in ("", None) or e["key"] in withheld:
            continue
        ml, o = float(e["forecast"]), float(e["obs"])
        nb = num(e["nbm"])
        day = d(e["day"])
        # no hit / width / interval score: dP10-dP90 is not a range (header)
        scored.append({**e, "snow_ml": ml, "lo": num(e["lo"]), "hi": num(e["hi"]), "obs_snow": o, "snow_from": day,
                       "snow_to": day, "lead": int(e["lead"]), "counted": str(e["counted"]) == "True",
                       "err": round(ml - o, 1), "nbm": nb, "nbm_err": None if nb is None else round(nb - o, 1),
                       "nbm_old_point": nb is not None and old_point(points, e["site"], e.get("nbm_point"))})
    scored.sort(key=lambda x: (x["site"], x["day"], x["lead"]))
    with (obs_dir / "scores" / scored_name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols + ["err", "nbm_err"], extrasaction="ignore")
        w.writeheader()
        w.writerows(scored)
    if len(stores) == 1:
        notes = [x[:4] for x in notes]
        runs_n = runs_n[stores[0][0]]
        waiting, gone = waiting.get(stores[0][0], 0), gone.get(stores[0][0], 0)
    return {"scored": scored, "built": built, "notes": notes, "bad": bad, "waiting": waiting, "runs": runs_n,
            "gone": gone, "problems": sorted({x for p in posts.values() for x in p["problems"]})}


# ---------------------------------------------------------------- Utah Snow Ensemble family means (Dec 18 2026; header)
UTAH_FAM = {"gefs": "utah-ens-gefs-mean", "ecmwf": "utah-ens-ecmwf-mean"}     # utah_fam_read.FAMILIES -> source
UTAH_FAM_NAMES = {"utah-ens-gefs-mean": "model: Utah Snow Ensemble, GEFS mean (read from image)",
                  "utah-ens-ecmwf-mean": "model: Utah Snow Ensemble, ECMWF mean (read from image)"}
UTAH_FAM_LABEL = "pixel reading, unverified"


def load_fam(runs_dir):
    """({source: {site: {run: rec}}}, unreadable files). rec: {"t": [UTC], "P50": [inches or None after the
    plausibility check], "flag": [..], "why": [reason or ""]}, or {"refused": reason} for a refused picture."""
    from utah_fam_read import SITES, TEXT_SITES, plausible
    out, bad = {src: {} for src in UTAH_FAM.values()}, 0
    for site, name in SITES.items():
        for f in sorted((pathlib.Path(runs_dir) / "utah" / f"{name}-fam").glob("*.json")):
            try:
                j = json.loads(f.read_text())
                if j["run"] != f.stem:
                    raise ValueError("run name")
                rrfs_run_time(j["run"])
                no_text = None
                if site in TEXT_SITES:   # pooled Min-Max bounds, from the same run's text file only
                    text_p = pathlib.Path(runs_dir) / "utah" / name / f"{f.stem}.json"
                    text = json.loads(text_p.read_text()) if text_p.exists() else None
                    if text is None:
                        no_text = "no text run for the pooled Min-Max check"
                    elif text.get("run") != j["run"]:
                        no_text = "text run file names another run"   # as load_utah: another cycle's Min-Max is no check
                else:
                    text = None          # no text page: the weaker axis-range check (header)
                for fam, src in UTAH_FAM.items():
                    if j["status"] != "read":
                        rec = {"refused": j.get("reason") or "refused"}
                    else:
                        times = [dt.datetime.strptime(x, "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC) for x in j["times"]]
                        if len(j[fam]) != len(times) or len(j["flags"][fam]) != len(times):
                            raise ValueError("row length")
                        if no_text:
                            chk = {x: (None, no_text) for x in j["times"]}
                        else:
                            chk = plausible(j, text, fam)
                        rec = {"t": times, "P50": [chk[x][0] for x in j["times"]],
                               "flag": j["flags"][fam], "why": [chk[x][1] if chk[x][0] is None else "" for x in j["times"]]}
                    out[src].setdefault(site, {})[f.stem] = rec
            except Exception:
                bad += 1
                continue
    return out, bad


def fam_value(rec, run_t, s, e):
    """({"P10": None, "P50": change, "P90": None, "flag"}, reason): the family mean at E minus at S (header)."""
    if "refused" in rec:
        return None, f"picture refused: {rec['refused']}"
    if s < run_t:
        return None, "window starts before the run"
    idx = {t: i for i, t in enumerate(rec["t"])}
    if e not in idx or (s != run_t and s not in idx):
        return None, f"no stored step at {(e if e not in idx else s):%Y-%m-%dT%HZ}"
    ends = [(e, idx[e])] + ([] if s == run_t else [(s, idx[s])])
    for t, i in ends:
        if rec["P50"][i] is None:
            return None, f"no mean at {t:%Y-%m-%dT%HZ}: {rec['why'][i]}"
    a = 0.0 if s == run_t else rec["P50"][idx[s]]
    flag = "overlap" if any(rec["flag"][i] == "overlap" for _, i in ends) else ""
    return {"P10": None, "P50": round(rec["P50"][idx[e]] - a, 1), "P90": None, "flag": flag}, None


def score_utah_fam(runs_dir, main_dir, obs_dir, now, posts_path=None, bounds_path=None):
    """Build, observe and ledger the family-mean rows. Returns a dict, or None with no utah/<name>-fam/ files.
    posts_path: as score_utah's."""
    from utah_fam_read import SITES
    stores, bad = load_fam(runs_dir)
    if not any(st_ for st_ in stores.values()) and not bad:
        return None
    return score_utah_stores([(src, stores[src], fam_value) for src in UTAH_FAM.values()], bad, runs_dir, main_dir,
                             obs_dir, now, "utah_fam_ledger.csv", "scored_utah_fam.csv", UTAH_LEDGER + ["flag", "nbm_point"],
                             {s: load_posts(posts_path, bounds_path, s) for s in SITES})


def utah_post_lines(u):
    """(the card's posting-check line, u without the notes it counts)."""
    drops = {w: sum(1 for x in u["notes"] if x[3].endswith(": " + w)) for w in UTAH_DROPS}
    line = ("Dropped by the posting check (one per site, morning and lead, with or without a report): "
            + "; ".join(f"{n} {w}" for w, n in drops.items()) + "."
            + (" COULD NOT READ " + ", ".join(u["problems"]) + ": every row this leaves undecided is out of this "
               "run's counts; the ledger keeps it." if u.get("problems") else "")
            + (f" THE POSTING LOG HAS LOST ROWS: {u['gone']} rows scored before have no posting time on file for their run "
               "any more; they are out of this run's counts and the ledger keeps them." if u.get("gone") else ""))
    return [line], {**u, "notes": [x for x in u["notes"] if not x[3].endswith(tuple(": " + w for w in UTAH_DROPS))]}


def utah_section(u, fam=None):
    """The scorecard's Utah Snow Ensemble subsection: PR 51's slices on the counted rows (header). fam: a family
    source (UTAH_FAM): the same table for that family's rows, labelled as a pixel reading."""
    name, stat, label = UTAH_NAME, "median", ""
    if fam:
        name, stat, label = UTAH_FAM_NAMES[fam], "mean", f" [{UTAH_FAM_LABEL}]"
        u = {**u, "scored": [x for x in u["scored"] if x["source"] == fam],
             "notes": [x[:4] for x in u["notes"] if x[4] == fam], "runs": u["runs"].get(fam, {}),
             "waiting": u["waiting"].get(fam, 0), "gone": u["gone"].get(fam, 0)}
    xs_all = [x for x in u["scored"] if x["counted"]]
    shift = sorted({float(x["shift_h"]) for x in u["scored"]})
    if fam:
        from utah_fam_read import SITES, TEXT_SITES
        weak = ", ".join(c for c in SITES if c not in TEXT_SITES)
        out = ["", f"### {name} at seven plume sites, beside the NBM ({UTAH_FAM_LABEL}; definitions: "
                   "`pipeline/score_forecasts.py` header, \"Utah Snow Ensemble family means\")",
               "This family's mean line read by pixel from the ensemble's plume for each site (Accumulated Snow panel; "
               "`pipeline/utah_fam_read.py`). Nothing verifies the reading itself; each step is only checked for "
               "plausibility: at " + ", ".join(sorted(TEXT_SITES)) + " against the same run's pooled Min-Max; at "
               + weak + " (no pooled text page) only the WEAKER check, inside the chart's own axis range; everywhere "
               "for not falling. Most likely = the change in the "
               "family mean over the window, which is exactly that family's mean 24 h amount. No range. Rows where "
               "the two thick lines overlapped carry both families the visible line's value (flag \"overlap\"). Each "
               "site against its own stake and report morning; run and window as the pooled rows, only if that site's "
               "picture is shown to have been posted by 10:00 MT on the issue date (else the pair is dropped, never given "
               "an older run). The pooled rows need the text page's time instead, so the two can cover different mornings: "
               "compare them only on mornings and leads both have. Window ends (" +
               (", ".join(f"{h:+g} h" for h in shift) if shift else "no rows yet") + " from each stake's report-time "
               "window, uncorrected; a stake with no stated report time has no rows); NBM and slices as the pooled "
               "rows, all sites pooled in each slice. Model rows, not our "
               f"forecasts: a description, never a finding. A slice under {SLICE_THIN} rows prints counts only; the "
               f"{SLICE_HUGE:g}\"+ slice is never graded."] + old_point_lines(xs_all)
        out.append(f"Rows with an overlap step: {sum(1 for x in u['scored'] if x.get('flag') == 'overlap')} of "
                   f"{len(u['scored'])} scored ({sum(1 for x in xs_all if x.get('flag') == 'overlap')} of "
                   f"{len(xs_all)} counted). Counted by site: "
                   + (", ".join(f"{c} {sum(1 for x in xs_all if x['site'] == c)}" for c in SITES)) + ".")
        line, u = utah_post_lines(u)
        return utah_table(u, xs_all, out + line, name + label, stat, "the family mean is closer")
    out = ["", f"### {UTAH_NAME} at Alta, beside the NBM (definitions: `pipeline/score_forecasts.py` header, "
               "\"Utah Snow Ensemble rows\")",
           "The University of Utah's 82-member ensemble, its own numbers for its grid point nearest Alta-Collins: most "
           "likely = the change in the cumulative median over the window, a proxy for the median 24 h amount, not "
           "that median. No range is graded: P10-P90 changes are not an 80% interval (they can cross), so range hit, "
           "width and interval score are withheld. Scored against Alta's report (the Collins plot) for one morning, at "
           "each lead 1-7 from the 00z run of the issue date, only if that run is shown to have been posted by the issue "
           "time, 10:00 MT (else the pair is dropped, never given an older run). The ensemble's 24 h is 12Z to 12Z: "
           + (", ".join(f"{h:+g} h" for h in shift) if shift else "no rows yet")
           + " from the stake's 04:00 MST window, uncorrected. NBM: the Blend snapshot fetched by 10:00 MT that day, "
           "its 24 h to 06:00 MT (approx.). Model rows, not our forecasts: a description, never a finding. "
           f"A slice under {SLICE_THIN} rows prints counts only; the {SLICE_HUGE:g}\"+ slice is never graded."]
    line, u = utah_post_lines(u)
    return utah_table(u, xs_all, out + line, name, stat, "the ensemble is closer")


def utah_table(u, xs_all, out, name, stat, closer):
    by_lead = {L: sum(1 for x in xs_all if x["lead"] == L) for L in UTAH_LEADS}
    out.append(f"Rows counted: {len(xs_all)} (by lead 1-7: " + ", ".join(str(by_lead[L]) for L in UTAH_LEADS) + "); "
               f"scored but not counted (not a verified report): {sum(1 for x in u['scored'] if not x['counted'])}; "
               f"built, no report on file: {u['waiting']}; runs kept: "
               + (", ".join(f"{s} {n}" for s, n in sorted(u["runs"].items())) or "none")
               + (f"; unreadable run files: {u['bad']}" if u["bad"] else "") + ".")
    kinds = {}
    for _, _, _, why in u["notes"]:
        k = why.split(": ", 1)[-1] if why.startswith("run ") else why
        kinds[k] = kinds.get(k, 0) + 1
    if kinds:
        out.append("No row (one per morning and lead): " + "; ".join(f"{v} {k}" for k, v in
                                                                    sorted(kinds.items(), key=lambda kv: -kv[1])) + ".")
    if not xs_all:
        return out + ["", "No counted rows yet."]
    storms = storm_ids(xs_all)
    wet = [x for x in xs_all if in_amount_slice(x, SLICE_WET)]
    slices = [(f"{name}: {stat} or reported {SLICE_BIG:g}\"+", [x for x in xs_all if in_amount_slice(x, SLICE_BIG)], True),
              (f"{name}: {stat} or reported {SLICE_HUGE:g}\"+", [x for x in xs_all if in_amount_slice(x, SLICE_HUGE)], False),
              (f"{name}: {stat} or reported {SLICE_WET:g}\"+", wet, True)]
    slices += [(f"{name} {SLICE_WET:g}\"+: {lname}", [x for x in wet if lead_slice(x["lead"]) == lname], True)
               for lname, _, _ in SLICE_LEADS]
    out += ["", "| Slice | Rows | Independent storms | Status | Mean abs err (" + ("proxy median" if stat == "median" else "family mean") + ") | Bias | Ensemble vs NBM snow (approx.), mean abs err |",
            "|---|---|---|---|---|---|---|"]
    for title, xs, graded in slices:
        k = len({storms[x["key"]] for x in xs})
        if not graded:
            status, cells = "description only (never graded)", ["—"] * 3
        elif len(xs) < SLICE_THIN:
            status, cells = "thin: counts only", ["—"] * 3
        else:
            status = "reading size" if len(xs) >= READING_ROWS and k >= READING_STORMS else "description"
            cells = [f"{st.mean(abs(x['err']) for x in xs):.1f}", f"{st.mean(x['err'] for x in xs):+.1f}",
                     nbm_cell(xs, closer)]
        out.append(f"| {title} | {len(xs)} | {k} | {status} | " + " | ".join(cells) + " |")
    for t in (SLICE_BIG, SLICE_HUGE, SLICE_WET):
        xs = [x for x in xs_all if in_amount_slice(x, t)]
        ml = [x for x in xs if x["snow_ml"] >= t]
        both = sum(1 for x in ml if x["obs_snow"] >= t)
        out.append(f"- {t:g}\"+ slice membership: both {both}, {stat} only {len(ml) - both}, reported only {len(xs) - len(ml)}.")
    return out


def no_row_line(name, notes):
    kinds = {}
    for _, _, _, _, why in notes:
        k = why.split(": ", 1)[-1] if why.startswith(("run ", "snapshot ")) else why
        k = k.split(" at lead ")[0].split(" at hour ")[0]
        kinds[k] = kinds.get(k, 0) + 1
    if not kinds:
        return []
    return [f"  - {name}, no row (one per site, day and run label): " +
            "; ".join(f"{v} {k}" for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])[:6]) + "."]


# ---------------------------------------------------------------- Jackson Hole headline shadow (header)
def shadow_number(n):
    """S = 1.55 x N for 6.0 <= N < 12.0, else None (no ramp, nothing at 12"+). Rounded to 0.001: float noise only."""
    if n is None or not SHADOW_LO <= n < SHADOW_HI:
        return None
    return round(SHADOW_SCALE * n, 3)


def shadow_pick(snaps, issued):
    """N for issue day `issued` from stored NBM fetches [(stem, data), ...]: the earliest fetch of the 06z run of that
    UTC date holding both mornings at JHRV. Returns {"n", "mornings": [(iso, value), ...], "stem", "run"} or
    {"reason"}; never another run."""
    want = dt.datetime(issued.year, issued.month, issued.day, SHADOW_RUN_HOUR, tzinfo=dt.timezone.utc)
    mornings = [(issued + dt.timedelta(k)).isoformat() for k in SHADOW_MORNINGS]
    of_run, short = [], None
    for stem, data in sorted(snaps, key=lambda x: x[0]):
        try:
            run = dt.datetime.fromisoformat((data or {}).get("run") or "")
        except ValueError:
            continue
        if run.tzinfo is None or run != want:
            continue
        of_run.append(stem)
        days = {x.get("morning"): x.get("snow_in") for x in
                (((data.get("sites") or {}).get(SHADOW_SITE) or {}).get("days") or [])}
        vals = [days.get(m) for m in mornings]
        if any(v is None or num(v) is None for v in vals):
            short = short or f"fetch {stem} of the {want:%Y%m%d%H}z run lacks {SHADOW_SITE} snow for {' or '.join(mornings)}"
            continue
        return {"n": round(sum(float(v) for v in vals), 1), "mornings": list(zip(mornings, map(float, vals))),
                "stem": stem, "run": f"{want:%Y%m%d%H}"}
    if not of_run:
        return {"reason": f"no stored NBM fetch of the {want:%Y-%m-%d} 06z run (runs/nbm); no shadow row, never another run"}
    return {"reason": short + "; no shadow row"}


def shadow_row(issued, pick):
    """The forecasts.csv row (a dict over FIELDS, SNOW_FIELDS, pw and labels) for a qualifying pick, else None."""
    s = shadow_number(pick.get("n"))
    if s is None:
        return None
    a, b = ((issued + dt.timedelta(k)).isoformat() for k in SHADOW_MORNINGS)
    r = {k: "" for k in FIELDS + SNOW_FIELDS + list(PW) + VERSION_FIELDS}
    r.update(issued=issued.isoformat(), site=SHADOW_SITE, start=a, end=b, snow_ml=f"{s:g}", source=SHADOW_SOURCE,
             note=f"nbm06z={pick['n']:g} run={pick['run']} snapshot={pick['stem']}", snow_from=a, snow_to=b)
    return r


def shadow_line(issued, pick):
    """The brief's one labelled line under Jackson on a qualifying morning, else None."""
    s = shadow_number(pick.get("n"))
    if s is None:
        return None
    days = " + ".join(f"{dt.date.fromisoformat(m):%a %m/%d} {v:.1f}\"" for m, v in pick["mornings"])
    return (f"**Headline shadow (a scored test, not our call):** NBM's {pick['run'][8:]}z run gives Jackson Hole "
            f"{days} = {pick['n']:.1f}\" (24 h to 6 am each). Scaled by the backtest's {SHADOW_SCALE:g}: {s:.1f}\" for the "
            f"resort's headline report, not Rendezvous Bowl. Our Jackson call above is unchanged.")


def shadow_check(r, seen):
    """(N, S, first, last) for a well-formed shadow row, or the reason it is not counted."""
    try:
        issued, first, last = d(r["issued"]), d(r.get("snow_from") or ""), d(r.get("snow_to") or "")
    except ValueError:
        return "dates do not parse"
    m = SHADOW_NOTE_RE.search(r.get("note") or "")
    n = float(m.group(1)) if m else None
    ml = num(r.get("snow_ml"))
    if issued < SHADOW_START:
        return f"issued before {SHADOW_START}"
    if r["site"].strip() != SHADOW_SITE:
        return f"site {r['site']!r}, not {SHADOW_SITE}"
    if (first, last) != tuple(issued + dt.timedelta(k) for k in SHADOW_MORNINGS) or \
            (r["start"].strip(), r["end"].strip()) != (first.isoformat(), last.isoformat()):
        return "mornings must be issued+2..issued+3, with start..end equal to them"
    if shadow_number(n) is None:
        return "no nbm06z=<N> in note, or N outside 6 to under 12"
    if ml is None or abs(ml - shadow_number(n)) > 0.0005:
        return f"snow_ml is not {SHADOW_SCALE:g} x N"
    if issued in seen:
        return "a second shadow row for this issue day; the first is kept"
    seen.add(issued)
    return n, shadow_number(n), first, last


def shadow_units(xs):
    """Unit ids: rows whose report mornings overlap or touch, chained, are one unit (header, "Units")."""
    unit, end, k = {}, None, -1
    for x in sorted(xs, key=lambda x: x["first"]):
        if end is None or x["first"] > end + dt.timedelta(1):
            k, end = k + 1, x["last"]
        end = max(end, x["last"])
        unit[id(x)] = k
    return unit


def score_shadow(rows, main_dir, now):
    """{"counted", "waiting", "not_counted", "units", "t", "ci"}; T and its interval only from SHADOW_ROWS rows."""
    reported, today = load_reported(main_dir), now.astimezone(MT).date()
    counted, waiting, bad, seen = [], [], [], set()
    for r in rows:
        c = shadow_check(r, seen)
        if isinstance(c, str):
            bad.append((r, c))
            continue
        n, s, first, last = c
        obs, _, prov, why = snow_obs(SHADOW_STAKE, reported, first, last) if last <= today else (None, {}, {}, "not yet reported")
        if obs is not None and not verified_report(prov):
            obs, why = None, f"not every morning a verified report (kind reported, window report): {sorted(prov.items())}"
        if obs is None:
            (waiting if (today - last).days <= SNOW_GRACE else bad).append((r, why))
            continue
        counted.append({"issued": r["issued"], "first": first, "last": last, "n": n, "s": s, "r": obs,
                        "d": abs(obs - s) - abs(obs - n)})
    unit = shadow_units(counted)
    groups = {}
    for x in counted:
        groups.setdefault(unit[id(x)], []).append(x["d"])
    out = {"counted": counted, "waiting": waiting, "not_counted": bad, "units": len(groups), "t": None, "ci": None}
    if len(counted) >= SHADOW_ROWS:   # out of reach since it closed: no new rows
        import band_score as bsc
        mean = lambda gs: math.fsum(math.fsum(g) / len(g) for g in gs) / len(gs)  # noqa: E731
        out["t"] = mean(list(groups.values()))
        out["ci"] = bsc.boot(groups, mean, seed=SHADOW_SEED, n=SHADOW_BOOT)
    return out


def shadow_section(res, today):
    n, u = len(res["counted"]), res["units"]
    L = ["### Jackson Hole headline shadow (a test, not a call)",
         f"Source `{SHADOW_SOURCE}`: on issue days when the 06z NBM gives {SHADOW_LO:g} to under {SHADOW_HI:g}\" for "
         f"Jackson's report mornings two and three days out, {SHADOW_SCALE:g} x that, scored against the resort headline "
         f"(`{SHADOW_STAKE}`), not Rendezvous Bowl, beside raw NBM on the same row. Definitions and the reading rule: "
         "this script's header, \"Jackson Hole headline shadow\".",
         f"Counted rows: {n}; units (overlapping or touching mornings): {u}; waiting: {len(res['waiting'])}; "
         f"not counted: {len(res['not_counted'])}."]
    if res["t"] is None:
        L.append(f"Closed Dec 26 2026, unread: too few cases by April (needs {SHADOW_ROWS}). No new rows. Counts only.")
    else:
        ci = f"[{res['ci'][0]:+.2f}, {res['ci'][1]:+.2f}]" if res["ci"] else "[no interval: under two units]"
        word = (f"by the rule fixed Dec 21 2026 this reads \"{'holds' if res['t'] <= 0 else 'closes the shadow'}\", "
                f"read once at the first monthly review with {SHADOW_ROWS}+ counted rows")
        L.append(f"T = {res['t']:+.2f}\" {ci}, 90% (mean over units of |R - shadow| - |R - NBM|; below 0 = shadow "
                 f"closer): {word}.")
    L += [f"- not counted: {r['issued']} {r['site']}: {why}" for r, why in res["not_counted"]]
    return L + [""]


# ---------------------------------------------------------------- three-model start (header, "Three-model start")
def start_row(r):
    """{"site", "day", "run", "top"} of a row three_way.py logged, or None when it can't be read as one."""
    m, day = START_NOTE_RE.search(r.get("note") or ""), (r.get("snow_from") or "").strip()
    try:
        ok = m and num(m[2]) is not None and num(r["snow_ml"]) is not None and r["site"] in START_SITES
        ok = ok and day == r["start"] == r["end"] == r["snow_to"] and d(day) == d(r["issued"]) + dt.timedelta(1)
        return {"site": r["site"], "day": d(day), "run": m[1], "top": num(m[2])} if ok else None
    except (KeyError, ValueError):
        return None


def score_start(rows, main_dir, now):
    """{"pairs", "votes": {storm: +1 the average, -1 NBM, 0 even}, "waiting", "no_average", "no_report", "bad"}"""
    resorts, reported, today = load_resorts(main_dir)[0], load_reported(main_dir), now.astimezone(MT).date()
    last, bad = {}, []
    for r in rows:
        x = start_row(r)
        if not x:
            bad.append(r)
            continue
        k = (x["site"], x["day"])
        if k not in last or last[k]["run"] != x["run"]:
            last[k] = x
        last[k][source_of(r)] = num(r["snow_ml"])
    big = {k: x for k, x in last.items() if x["top"] >= START_IN and START_SOURCES[1] in x}
    wet = {(SLICE_REGION[s], day) for s, day in big}
    out = {"pairs": [], "votes": {}, "waiting": 0, "no_average": 0, "no_report": 0, "bad": bad}
    for (site, day), x in sorted(big.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        if START_SOURCES[0] not in x:
            out["no_average"] += 1
            continue
        obs, _, prov, _ = snow_obs(resorts[site], reported, day, day) if day <= today else (None, {}, {}, None)
        if obs is None or not verified_report(prov):
            out["waiting" if (today - day).days <= SNOW_GRACE else "no_report"] += 1
            continue
        first = day
        while (SLICE_REGION[site], first - dt.timedelta(1)) in wet:
            first -= dt.timedelta(1)
        gap = abs(x[START_SOURCES[1]] - obs) - abs(x[START_SOURCES[0]] - obs)
        out["pairs"].append({**x, "obs": obs, "storm": (SLICE_REGION[site], first), "closer": 0 if abs(gap) < 1e-9 else 1 if gap > 0 else -1})
    for x in out["pairs"]:
        out["votes"][x["storm"]] = out["votes"].get(x["storm"], 0) + x["closer"]
    out["votes"] = {k: (v > 0) - (v < 0) for k, v in out["votes"].items()}
    return out


def start_section(res):
    xs, votes = res["pairs"], list(res["votes"].values())
    a, b = votes.count(1), votes.count(-1)
    L = ["### Tomorrow's number: the three-model average against NBM alone (trial)",
         "The average of NBM, HRRR and the Utah RRFS chart is where the next morning's number starts at five resorts; NBM off the same run stands "
         f"beside it. Two model numbers, not our call. Mornings on which a model said {START_IN:g}\"+. Definitions: this script's header, \"Three-model start\".",
         f"**Storms: the average closer in {a}, NBM closer in {b}, even {votes.count(0)}.** Read once, at {START_VOTES} storms with a winner "
         f"({a + b} so far) or on Apr 30 2027; until then a tally, not an answer.",
         f"Mornings compared: {len(xs)}; waiting for a report: {res['waiting']}; no average (a model missing): {res['no_average']}; no usable "
         f"report: {res['no_report']}; rows that can't be read: {len(res['bad'])}."]
    if len(xs) >= SLICE_THIN:
        miss = [st.median(abs(x[k] - x["obs"]) for x in xs) for k in START_SOURCES]
        L.append(f"Typical (median) miss: the average {miss[0]:.1f}\", NBM {miss[1]:.1f}\".")
    if xs:
        L += ["", "| Report (newest 10) | Site | Run | Average | NBM alone | Reported | Closer |", "|---|---|---|---|---|---|---|"]
        L += [f"| {x['day']} | {x['site']} | {x['run'][-2:]}z | {x[START_SOURCES[0]]:.1f} | {x[START_SOURCES[1]]:.1f} | {x['obs']:g} | "
              f"{ {1: 'average', -1: 'NBM', 0: 'tie'}[x['closer']]} |" for x in xs[-10:]]
    return L + [""]


# ---------------------------------------------------------------- decision log (header, "Decision log")
def csv_rows(path):
    """A live/ csv's rows with every value a stripped string (short rows give ""); [] when there is no file."""
    if not path.exists():
        return []
    with path.open(encoding="utf-8", errors="replace") as f:
        return [{k: (v or "").strip() for k, v in r.items() if isinstance(k, str)}
                for r in csv.DictReader(line for line in f if not line.startswith("#"))]


def dlog_date(r, k):
    try:
        return d(r.get(k, ""))
    except ValueError:
        raise ValueError(f"bad date in {k}: {r.get(k, '')!r}")


def dlog_site(code, region):
    code = code.upper()
    if code not in SLICE_REGION:
        raise ValueError(f"unknown site {code!r}")
    if SLICE_REGION[code] != region:
        raise ValueError(f"site {code} is in {SLICE_REGION[code]}, not {region}")
    return code


def dlog_row(r, i):
    """One decisions.csv row, read. Raises ValueError with the reason when it cannot be."""
    out = {"i": i, "issued": dlog_date(r, "issued"), "region": r.get("region", ""), "writer": r.get("writer", "")}
    try:
        at = dt.datetime.strptime(r.get("time", ""), "%H:%M").time()
    except ValueError:
        raise ValueError(f"bad time {r.get('time', '')!r}")
    out["at"] = dt.datetime.combine(out["issued"], at, MT).astimezone(dt.timezone.utc)
    if out["region"] not in SLICE_REGION.values():
        raise ValueError(f"unknown region {out['region']!r}")
    a, b = out["from"], out["to"] = dlog_date(r, "ski_from"), dlog_date(r, "ski_to")
    if a > b:
        raise ValueError("ski_from is after ski_to")
    if max(abs((x - out["issued"]).days) for x in (a, b)) > DLOG_MAX_DAYS:
        raise ValueError(f"bad date: ski days over {DLOG_MAX_DAYS} days from the issue date")
    if r.get("kind", "") == "did":
        out.update(did=r.get("did", "").lower(), where=r.get("where", ""), worth=None)
        if out["did"] not in ("skied", "not"):
            raise ValueError(f"did is {r.get('did', '')!r}, not skied or not")
        if a != b:
            raise ValueError("an answer row covers one day (ski_from = ski_to)")
        if a > out["issued"]:
            raise ValueError("answer logged before the day")
        if out["where"].upper() in SLICE_REGION:
            out["where"] = dlog_site(out["where"], out["region"])
        w = r.get("worth", "")
        if w and (w not in ("1", "2", "3", "4", "5") or out["did"] == "not"):
            raise ValueError(f"worth {w!r} on a day not skied" if out["did"] == "not" else f"worth {w!r} is not 1-5")
        out["worth"] = int(w) if w else None
        return out
    out.update(call=r.get("call", "").upper(), tier=r.get("tier", ""))
    if out["call"] not in DLOG_CALLS:
        raise ValueError(f"unknown call {r.get('call', '')!r}")
    if out["tier"] not in ("1", "2", "3"):
        raise ValueError(f"tier {out['tier']!r} is not 1, 2 or 3")
    first = r.get("site", "")
    if not first and out["call"] != "SKIP":
        raise ValueError(f"no site on a {out['call']}")
    sites = ([first] if first else []) + r.get("alt_sites", "").split()
    sites = list(dict.fromkeys(dlog_site(x, out["region"]) for x in sites))
    out["sites"] = sites if first else []   # [] = region-wide SKIP
    out["best"] = dlog_date(r, "best_day") if r.get("best_day", "") else None
    if out["best"] and not a <= out["best"] <= b:
        raise ValueError("best_day is outside ski_from..ski_to")
    if out["call"] == "GO":
        out["best"] = out["best"] or a
    return out


def load_decisions(main_dir):
    """(calls, answers, unreadable [(row, why)], rows issued before DLOG_START)."""
    calls, answers, bad, old = [], [], [], []
    for i, r in enumerate(csv_rows(main_dir / "live" / "decisions.csv")):
        try:
            if dlog_date(r, "issued") < DLOG_START:
                old.append(r)
                continue
            if r.get("kind") not in ("call", "did"):
                raise ValueError(f"unknown kind {r.get('kind', '')!r}")
            (calls if r["kind"] == "call" else answers).append(dlog_row(r, i))
        except ValueError as e:
            bad.append((r, str(e)))
    return calls, answers, bad, old


def dlog_cutoff(region, day, clocks):
    """The earliest report_mt among the region's scored stakes on `day`, in UTC."""
    ends = [report_window(day, clocks[s])[1] for s, reg in SLICE_REGION.items() if reg == region and clocks.get(s)]
    return min(ends, default=report_window(day, DLOG_CUTOFF)[1])


def dlog_finals(calls, clocks, now):
    """({(region, day): final call} for days past their cutoff, [(call, days it came too late for)],
    [GO rows whose best_day a newer row holds])."""
    finals, late, today = {}, {}, now.astimezone(MT).date()

    def last_for(region, day):
        cut = dlog_cutoff(region, day, clocks)
        cover = [c for c in calls if c["region"] == region and c["from"] <= day <= c["to"]]
        ok = [c for c in cover if c["at"] < cut and run_of(c) != FIVE_RUN and not late_call(c, day)]   # the early check, whatever its clock says: header
        return max(ok, key=lambda c: (c["at"], c["i"]), default=None), [c for c in cover if c not in ok], cut

    for region, day in sorted({(c["region"], c["from"] + dt.timedelta(n)) for c in calls
                               for n in range((min(c["to"], today) - c["from"]).days + 1)}):
        c, after, cut = last_for(region, day)
        if cut > now:
            continue
        if c:
            finals[(region, day)] = c
        for x in after:
            if c and run_of(x) == FIVE_RUN and x["issued"] == day:   # printed on the call's own line
                continue
            late.setdefault(x["i"], (x, []))[1].append(day)
    gone = []
    for c in calls:
        if c["call"] == "GO":
            holder, after, _ = last_for(c["region"], c["best"])
            if holder is not c and c not in after:
                gone.append(c)
    return finals, list(late.values()), gone


def dlog_state(site, day, extra, resorts, reported, today):
    """(made | under | waiting | unscorable, inches) at the site's scored stake: morning `day` alone (extra 0, the
    primary grade) or plus the next morning (extra 1, "with in-day snow")."""
    last = day + dt.timedelta(extra)
    obs = None
    if site in resorts and last <= today:
        obs, _, prov, _ = snow_obs(resorts[site], reported, day, last)
        if obs is not None and not verified_report(prov):
            obs = None
    if obs is None:
        return ("waiting" if (today - last).days <= SNOW_GRACE else "unscorable"), None
    return ("made" if obs >= SLICE_BIG else "under"), obs


def dlog_region_state(region, day, extra, resorts, reported, today):
    """A region-wide SKIP's one test: made at any scored site; under only when every site is verified under."""
    xs = [dlog_state(s, day, extra, resorts, reported, today) for s, reg in SLICE_REGION.items() if reg == region]
    states = [s for s, _ in xs]
    state = next((s for s in ("made", "waiting", "unscorable") if s in states), "under")
    return state, max((v for _, v in xs if v is not None), default=None) if state in ("made", "under") else None


def dlog_words(c):
    """(word when 6"+ was made, word when verified under)."""
    if c["tier"] != "3":   # relative bar: never right or wrong (header)
        return "6\" floor met", "6\" floor not met"
    return {"GO": ("right", "wrong"), "SKIP": ("wrong", "right"), "WATCH": ("made", "not made")}[c["call"]]


def dlog_units(days, extra=()):
    """(region, day) -> unit: consecutive days in one region that have a final call or an answer. `extra` days outside
    that set (missed days nobody called or answered) chain only with each other."""
    unit = {}
    for group in (set(days), set(extra) - set(days)):
        for reg, day in sorted(group):
            prev = (reg, day - dt.timedelta(1))
            unit[(reg, day)] = unit[prev] if prev in group else (reg, day)
    return unit


def dlog_n(keys, unit):
    return f"{len(keys)} ({len({unit[k] for k in keys})})"


def dlog_cell(parts, unit, rest=()):
    """"n (units) [status] name n (units), ...": shares only from SLICE_THIN rows. parts / rest: (name, keys); rest
    (waiting, unscorable) is counted apart and never in a share."""
    keys = [k for _, ks in parts for k in ks]
    rest = "".join(f"; {name} {dlog_n(ks, unit)}" for name, ks in rest if ks)
    if not keys:
        return "0" + rest
    status = slice_status(len(keys), len({unit[k] for k in keys}), True)
    share = (lambda ks: "") if len(keys) < SLICE_THIN else (lambda ks: f" = {pct(len(keys), len(ks))}")  # noqa: E731
    return f"{dlog_n(keys, unit)} [{status}] " + ", ".join(f"{name} {dlog_n(ks, unit)}{share(ks)}" for name, ks in parts) + rest


def dlog_grade_cell(items, words, unit):
    """items: ((region, day), state)."""
    of = lambda *s: [k for k, x in items if x in s]  # noqa: E731
    parts = [(words[0], of("made")), (words[1], of("under"))]
    if words[0] == "wrong":
        parts.reverse()
    return dlog_cell(parts, unit, [(s, of(s)) for s in ("waiting", "unscorable")])


def worth_word(w):
    return "no number" if w is None else "worth it" if w >= 4 else "even" if w == 3 else "not worth it"


def score_decisions(main_dir, now):
    """Everything decision_section prints, or None when live/decisions.csv has no rows."""
    calls, answers, bad, old = load_decisions(main_dir)
    if not (calls or answers or bad or old):
        return None
    today = now.astimezone(MT).date()
    (resorts, _, _), reported = load_resorts(main_dir), load_reported(main_dir)
    clocks = report_clocks(main_dir)
    finals, late, gone = dlog_finals(calls, clocks, now)
    said, replaced = {}, []   # (region, day) -> his answer; the last row wins, as in live/reported.csv
    for a in sorted(answers, key=lambda a: (a["at"], a["i"])):
        k = (a["region"], a["from"])
        if k in said:
            replaced.append(said[k])
        said[k] = a

    def both(f, *where):
        return [f(*where, extra, resorts, reported, today) for extra in (0, 1)]

    days, asked = [], []
    for (region, day), c in sorted(finals.items()):
        a = said.get((region, day))
        five = [x for x in calls if run_of(x) == FIVE_RUN and x["region"] == region and x["issued"] == day and x["from"] <= day <= x["to"]]
        x = {"key": (region, day), "c": c, "answer": a, "grades": [], "five": five[-1] if five else None}   # grades: (site or None, primary, in-day)
        x["stood"] = overnight(calls, region, day, five[-1]["at"]) if five and c["at"] > five[-1]["at"] else c   # what the check is shown against: dlog_five
        if c["call"] != "GO" or day == c["best"]:
            x["grades"] = [(s, *both(dlog_state, s, day)) for s in c["sites"]] or \
                          [(None, *both(dlog_region_state, region, day))]
            if a and a["did"] == "skied":   # the resort he skied gives the headline grade
                x["grades"].sort(key=lambda g: g[0] != a["where"])
        days.append(x)
        if c["call"] != "SKIP" and day == (c["best"] or day):
            asked.append((x, any(d_ == day for _, d_ in said)))
    nocall = [{"key": k, "answer": a, "grade": both(dlog_state, a["where"], k[1]) if a["where"] in SLICE_REGION else None}
              for k, a in sorted(said.items()) if a["did"] == "skied" and k not in finals]
    missed = []
    for n in range((today - DLOG_START).days + 1):
        day = DLOG_START + dt.timedelta(n)
        made = [(s, v) for s, reg in SLICE_REGION.items() if reg == "Colorado"
                for st_, v in [dlog_state(s, day, 0, resorts, reported, today)] if st_ == "made"]
        c = finals.get(("Colorado", day))
        if made and not (c and c["call"] in ("GO", "WATCH")):
            did = {a["did"] for (_, d_), a in said.items() if d_ == day}
            missed.append({"key": ("Colorado", day), "made": made,
                           "state": "skied anyway" if "skied" in did else "not skied" if did else "unknown"})
    since = {(s, day): rep["since_close"] for (slug, day), rep in reported.items() for s in resorts
             if resorts[s] == slug and rep["since_close"] is not None}
    return {"since": since, "picks": morning_picks(days, calls, lambda s, day: dlog_state(s, day, 0, resorts, reported, today)),
            "calls": calls, "days": days, "late": late, "gone": gone, "nocall": nocall, "missed": missed, "bad": bad,
            "old": old, "replaced": replaced, "today": today,
            "asked": {"answered": [x["key"] for x, ok in asked if ok],
                      "waiting": [x["key"] for x, ok in asked if not ok and 0 < (today - x["key"][1]).days < DLOG_MISSING],
                      "missing": [x["key"] for x, ok in asked if not ok and (today - x["key"][1]).days >= DLOG_MISSING]},
            "unit": dlog_units(set(finals) | set(said), [m["key"] for m in missed])}


def overnight(calls, region, day, before):
    """The last call covering the day logged before an instant, /5am rows aside; None if none."""
    return max((c for c in calls if c["region"] == region and c["from"] <= day <= c["to"] and c["at"] < before and run_of(c) != FIVE_RUN
                and not late_call(c, day)),
               key=lambda c: (c["at"], c["i"]), default=None)


def morning_picks(days, calls, state):
    """One dict per Tier 3 day with a morning call beside the one that stood overnight (header, "The morning pick"): x = the day, c = the
    standing call (not always the graded x["c"]), m = the morning's row, kind = kept | skip or put off | switched, reps = [(site, state,
    inches), or None with no resort for that day] of the standing pick and the morning's, diff in inches."""
    out = []
    for x in days:
        region, day = x["key"]
        start, end = (dt.datetime.combine(day, dt.time(h), MT) for h in (PICK_START, PICK_BY))
        c = overnight(calls, region, day, start)
        if c is None or c["tier"] != "3" or c["call"] != "SKIP" and c["best"] not in (None, day):
            continue
        m = max((m for m in calls if m["region"] == region and m["tier"] == "3" and m["from"] <= day <= m["to"]
                 and run_of(m) in (FIVE_RUN, "chat") and start <= m["at"] < end), key=lambda m: (m["at"], m["i"]), default=None)
        if m is None:
            continue
        skips = [k["call"] == "SKIP" for k in (c, m)]
        put_off = not skips[1] and m["best"] not in (None, day)
        kind = "skip or put off" if put_off or skips[0] != skips[1] else "kept" if skips[0] or c["sites"][0] == m["sites"][0] else "switched"
        reps = [(k["sites"][0], *state(k["sites"][0], day)) if k["sites"] and k["call"] != "SKIP" and not (k is m and put_off) else None
                for k in (c, m)]
        diff = round(reps[1][2] - reps[0][2], 1) if kind == "switched" and None not in (reps[0][2], reps[1][2]) else None
        out.append({"x": x, "c": c, "m": m, "kind": kind, "reps": reps, "diff": diff})
    return out


def pick_word(p):
    if p["diff"] is None:
        return "waiting" if any(r and r[1] == "waiting" for r in p["reps"]) else "no report"
    return "gained" if p["diff"] >= PICK_GAIN else "lost" if p["diff"] <= -PICK_GAIN else "neither"


def pick_section(r, main_dir):
    """The morning pick against the pick that stood overnight; [] while no day has both."""
    if not r["picks"]:
        return []
    ours = {}   # (site, day) -> our forecast of the snow from 4 pm to 5 am, from the newest split made before that day
    for t in csv_rows(main_dir / "live" / "timing.csv"):
        if t.get("issued", "") < t.get("ski_day", "") and num(t.get("to_report")) is not None:
            ours[(t.get("site"), t["ski_day"])] = num(t["to_report"])

    def two(p, f):
        return " → ".join("none that day" if rep is None else f(rep) for rep in p["reps"])

    def since(site, day):
        v, o = r["since"].get((site, day)), ours.get((site, day))
        return f'{v:g}"' if v is not None else f'{o:g}" (our forecast)' if o is not None else "not given"

    out = ["", "### The morning pick against the pick that stood overnight",
           "Did changing resort on the ski morning find more snow? Reported 24 h at each pick's scored stake; it includes snow from the day "
           "before's lift hours, so the snow since the lifts closed is beside it. A description that changes no "
           f"grade above. The standing pick is from the last call before {PICK_START}:00 am. The call graded above can be a later one, up to the "
           "region's cutoff (5:00 am in Colorado). Definitions: this script's header, \"The morning pick\".", "",
           "| Day | Standing pick → morning pick | Reported 24 h | Of it, since the lifts closed | Difference | What he did |", "|---|---|---|---|---|---|"]
    for p in r["picks"]:
        c, m, (_, day) = p["c"], p["m"], p["x"]["key"]
        if p["kind"] == "kept":
            continue
        name = lambda k: f"{k['call']} {k['sites'][0] if k['sites'] else 'region-wide'}{'' if k['call'] == 'SKIP' or k['best'] in (None, day) else ', put off to ' + str(k['best'])} ({k['at'].astimezone(MT):%b %-d %H:%M}, {run_of(k) or 'no writer'})"   # noqa: E731
        word = pick_word(p)
        diff = "not compared, not two resorts that day" if p["kind"] == "skip or put off" else f"not compared, {word}" if p["diff"] is None else f'{p["diff"]:+g}": {word}'
        out.append(f"| {day}{'' if day >= PICK_FROM else ' (known before the rule: in no count)'} | {name(c)} → {name(m)} | "
                   + two(p, lambda rep: f"{rep[0]} " + (rep[1] if rep[2] is None else f'{rep[2]:g}"')) + " | "
                   + two(p, lambda rep: since(rep[0], day.isoformat())) + f" | {diff} | {dlog_answer_text(p['x']['answer']).strip() or 'no answer logged'} |")
    count = [p for p in r["picks"] if p["x"]["key"][1] >= PICK_FROM]
    of = lambda kind, *words: [p["x"]["key"] for p in count if p["kind"] == kind and (not words or pick_word(p) in words)]   # noqa: E731
    g = f'{PICK_GAIN:g}"+'
    out += ["", f"- Switches from {PICK_FROM} on, rows (units): " + dlog_cell(
        [(f"gained {g}", of("switched", "gained")), (f"lost {g}", of("switched", "lost")), ("neither", of("switched", "neither"))], r["unit"],
        [("waiting for a report, not compared", of("switched", "waiting")), ("a report missing, not compared", of("switched", "no report"))])
        + f". No share before {SLICE_THIN} compared.",
        f"- Mornings the pick was kept: {dlog_n(of('kept'), r['unit'])}. "
        f"GO or WATCH turned SKIP, SKIP turned GO or WATCH, or put off to another day: {dlog_n(of('skip or put off'), r['unit'])}."]
    return out


def dlog_call_text(c):
    best = f", best day {c['best']}" if c["best"] else ""
    return (f"{c['region']} {c['call']} {' '.join(c['sites']) or 'region-wide'}, {c['from']}..{c['to']}{best}, tier {c['tier']}, "
            f"issued {c['at'].astimezone(MT):%Y-%m-%d %H:%M}")


def dlog_answer_text(a):
    if not a:
        return ""
    if a["did"] == "not":
        return " Not skied."
    return f" Skied {a['where'] or '(where not given)'}, worth {a['worth'] or '—'} ({worth_word(a['worth'])})."


def dlog_since(since, site, day):
    """The stake's own since-lifts-closed snow, beside its 24 h: a description, never graded (header)."""
    v = since.get((site, day.isoformat()))
    return "" if v is None else f" ({v:g}\" since lifts closed)"


def dlog_five(x):
    """The early check against the graded call, or against the call that stood when it ran where the graded one came after it; never graded
    itself (header, "Standing forecast")."""
    c, five, stood = x["c"], x["five"], x["stood"]
    if not five:
        due = STANDING_START is not None and x["key"][1] > STANDING_START and c["call"] != "SKIP"
        return " Early check: none logged." if due else ""
    name = " Early check" if c is stood else " Early check, before this call"
    if stood is None:
        return f"{name}: {five['call']} {' '.join(five['sites'][:1]) or 'region-wide'}, no call stood."
    if five["call"] == "SKIP" and stood["call"] != "SKIP":
        return f"{name}: cancelled."
    moved = [f"switched to {five['sites'][0]}"] if five["sites"] and five["sites"][:1] != stood["sites"][:1] else []
    moved += [f"{stood['call']} to {five['call']}"] if five["call"] != stood["call"] else []
    return f"{name}: {', '.join(moved) or 'kept'}."


def dlog_day_line(x, since):
    c, (region, day) = x["c"], x["key"]
    word = dict(zip(("made", "under"), dlog_words(c)))
    show = lambda g, more="": ("" if g[1] is None else f"{g[1]:g}\"{more}: ") + word.get(g[0], g[0])  # noqa: E731
    cells = [f"{s or 'any scored site'} {show(p, dlog_since(since, s, day))} (with in-day snow: {show(q)})" for s, p, q in x["grades"]]
    if cells:
        cells[0] = "headline " + cells[0]
    return (f"- {day} {region} {c['call']}, tier {c['tier']} (issued {c['at'].astimezone(MT):%Y-%m-%d %H:%M}): "
            + ("; ".join(cells) or "not the GO's best day, not graded") + "." + dlog_five(x) + dlog_answer_text(x["answer"]))


def dlog_group_rows(title, xs, words, unit):
    """The group's two table rows: headline (one per final call and day) and all resorts (one per named resort)."""
    out = []
    for name, pick in (("headline", lambda x: x["grades"][:1]), ("all resorts", lambda x: [g for g in x["grades"] if g[0]])):
        cells = [dlog_grade_cell([(x["key"], g[j][0]) for x in xs for g in pick(x)], words, unit) for j in (1, 2)]
        out.append(f"| {title} | {name} | " + " | ".join(cells) + " |")
    return out


def decision_section(main_dir, now):
    """The scorecard's "Decision log" section. Definitions and the reading rule: header."""
    out = ["", "## Decision log (GO / WATCH / SKIP, what he did, worth it)"]
    r = score_decisions(main_dir, now)
    if r is None:
        return out + ["No calls or answers logged yet (`live/decisions.csv`)."] + spot_check_lines(main_dir)
    unit = r["unit"]
    graded = [x for x in r["days"] if x["grades"]]
    t3 = {call: [x for x in graded if x["c"]["tier"] == "3" and x["c"]["call"] == call] for call in DLOG_CALLS}
    out += [f"Definitions and the reading rule: `pipeline/score_forecasts.py` header, \"Decision log\". Rows issued from "
            f"{DLOG_START}. Counts are rows (units), a unit being consecutive ski days in one region. Under {SLICE_THIN} "
            "rows a group prints counts only; every number is a description at any count, and no share is read before the "
            f"first reading (the Slices' date). Grade = {SLICE_BIG:g}\"+ at the resort's scored stake: the morning report "
            "first, beside it the same with the next morning's report added (an upper bound on the ski day's own snow). "
            "Headline (one per call and day) and all-resorts counts are never pooled; a region-wide SKIP names no resort, "
            "so it is in the headline count only.", "",
            "| Group | Count | Morning report | With in-day snow (upper bound) |", "|---|---|---|---|"]
    for call, title in (("GO", "Tier 3 GO"), ("SKIP", "Tier 3 SKIP"), ("WATCH", "Final WATCH, tier 3 (unresolved)")):
        out += dlog_group_rows(title, t3[call], dlog_words({"tier": "3", "call": call}), unit)
    at = [x for x in r["nocall"] if x["grade"]]
    out.append("| Skied, no call | resort skied | " + " | ".join(
        dlog_grade_cell([(x["key"], x["grade"][j][0]) for x in at], ("made", "not made"), unit) for j in (0, 1)) + " |")

    keys = lambda xs, ok: [x["key"] for x in xs if ok(x)]  # noqa: E731
    out += ["", "- Missed days (a Colorado morning reported 6\"+ with no Colorado GO or WATCH): " + dlog_cell(
        [(s, keys(r["missed"], lambda x: x["state"] == s)) for s in ("not skied", "skied anyway", "unknown")], unit) + "."]
    skied = [x for x in r["days"] if x["answer"] and x["answer"]["did"] == "skied"]
    groups = [(f"tier 3 {call}", [x for x in skied if x["c"]["tier"] == "3" and x["c"]["call"] == call]) for call in DLOG_CALLS]
    for name, xs in groups + [("skied, no call", r["nocall"])]:
        out.append(f"- Worth, {name}: " + dlog_cell(
            [(w, keys(xs, lambda x: worth_word(x["answer"]["worth"]) == w)) for w in ("worth it", "even", "not worth it")], unit,
            [("no number", keys(xs, lambda x: x["answer"]["worth"] is None))]) + ".")
    rated = [x for x in t3["GO"] if x["answer"] and x["answer"]["worth"]]
    for name, pick in (("headline", lambda x: x["grades"][:1]), ("all resorts", lambda x: x["grades"])):
        cells = [dlog_cell([(f"{label} and worth {w}", [x["key"] for x in rated for g in pick(x)
                                                       if g[j][0] == state and (x["answer"]["worth"] >= 4) == good])
                            for state, label in (("made", "made"), ("under", "not made"))
                            for w, good in (("4-5", True), ("1-3", False))], unit) for j in (1, 2)]
        out.append(f"- Tier 3 GO against worth, {name}: morning report {cells[0]}. With in-day snow {cells[1]}.")
    a = r["asked"]
    out.append(f"- Asked-about days (GO and WATCH): {dlog_n(sum(a.values(), []), unit)}: "
               + ", ".join(f"{k} {dlog_n(v, unit)}" for k, v in a.items()) + f" (missing = no answer after {DLOG_MISSING} days).")
    for title, xs in (("Tiers 1-2, call by call (floor met or not, never right or wrong)", [x for x in r["days"] if x["c"]["tier"] != "3"]),
                      ("Tier 3, call by call", [x for x in r["days"] if x["c"]["tier"] == "3"])):
        xs = sorted((x for x in xs if x["grades"] or x["answer"]), key=lambda x: x["key"][::-1])
        if xs:
            out += ["", f"### {title}"] + [dlog_day_line(x, r["since"]) for x in xs]
    out += pick_section(r, main_dir)
    out += [""] + [f"- skied, no call: {x['key'][1]} {x['key'][0]}." + (
        " Morning report {}, with in-day snow {}.".format(*("{}{}".format(
            "" if v is None else f"{v:g}\"{more} ", {"under": "not made"}.get(s, s))
            for (s, v), more in zip(x["grade"], (dlog_since(r["since"], x["answer"]["where"], x["key"][1]), "")))) if x["grade"] else " Not a scored site.")
        + dlog_answer_text(x["answer"]) for x in r["nocall"]]
    out += [f"- missed day: {x['key'][1]}, " + ", ".join(f"{s} {v:g}\"{dlog_since(r['since'], s, x['key'][1])}" for s, v in x["made"]) + f": {x['state']}." for x in r["missed"]]
    out += [f"- no answer after {DLOG_MISSING} days: {day} {region}." for region, day in a["missing"]]
    out += [f"- superseded GO, not graded (a newer row holds its day): {dlog_call_text(c)}." for c in r["gone"]]
    out += [f"- {'an early check, never graded:' if run_of(c) == FIVE_RUN else 'after the cutoff, not graded for'} {', '.join(map(str, days))}: {dlog_call_text(c)}." for c, days in r["late"]]
    out += [f"- replaced by a later answer: {x['from']} {x['region']}.{dlog_answer_text(x)}" for x in r["replaced"]]
    if any("\" since lifts closed)" in x for x in out):
        out.append("- \"Since lifts closed\" is the resort's own number, part of the 24 h beside it (`live/reported.csv`, "
                   "`snow_since_close`): a description, in no grade or count.")
    text = lambda x: ",".join(v for k, v in x.items() if k != "note").rstrip(",")  # noqa: E731
    out += [f"- not counted (issued before {DLOG_START}): `{text(x)}`." for x in r["old"]]
    out += [f"- unreadable, holds no day: `{text(x)}`: {why}." for x, why in r["bad"]]
    return out + spot_check_lines(main_dir)


def spot_draw(main_dir, day=None):
    """[(morning, resort)] of live/reported.csv drawn for the spot-check (header), for one morning or all of them."""
    out = []
    for r in csv_rows(main_dir / "live" / "reported.csv"):
        k = (r.get("morning", ""), r.get("resort", ""))
        try:
            morning = d(k[0])
        except ValueError:
            continue
        if (r.get("kind", "").lower() == "reported" and r.get("captured") == k[0] and morning >= DLOG_START
                and day in (None, morning) and k not in out
                and int(hashlib.sha256(f"reported-check-v1|{k[0]}|{k[1]}".encode()).hexdigest()[:8], 16) % 10 == 0):
            out.append(k)
    return out


def spot_check_lines(main_dir):
    """The spot-check's counts; nothing when no row is drawn and no check is logged."""
    drawn, seen, bad = spot_draw(main_dir), {}, []
    for r in csv_rows(main_dir / "live" / "reported_check.csv"):
        k, res = (r.get("morning", ""), r.get("resort", "")), r.get("result", "").lower()
        if res not in DLOG_CHECK:
            bad.append((k, f"unknown result {res!r}"))
        elif k not in drawn:
            bad.append((k, "not a drawn row"))
        else:
            seen[k] = res   # append only: the last row wins
    if not (drawn or bad):
        return []
    n = {x: sum(1 for v in seen.values() if v == x) for x in DLOG_CHECK}
    checked = n["match"] + n["mismatch"]
    share = f" = {pct(checked, n['mismatch'])}, a description" if checked >= SLICE_THIN else ""
    none = [k for k in drawn if k not in seen]
    return ["", f"Spot-check of `live/reported.csv` (1 row in 10): drawn {len(drawn)}; checked {checked}, mismatches "
            f"{n['mismatch']}{share}; unreadable {n['unreadable']}; unavailable {n['unavailable']}; no check logged {len(none)}"
            + (": " + ", ".join(" ".join(k) for k in none) if none else "") + "."] + \
        [f"- check row not counted: {' '.join(k)}: {why}." for k, why in bad]


def spot_check_cmd(argv, main_dir=pathlib.Path(__file__).resolve().parent.parent):
    """`score_forecasts.py --spot-check [YYYY-MM-DD]`: the day's drawn rows (default today, MT). Reads only this clone."""
    day = d(argv[0]) if argv else dt.datetime.now(dt.timezone.utc).astimezone(MT).date()
    for r in spot_draw(main_dir, day):
        print(" ".join(r))
    print(f"{len(spot_draw(main_dir, day))} of {day}'s live/reported.csv rows drawn for the spot-check")


def water_tables(scored, rows, water_by_i, sites, one_each=False):
    """The water diagnostic's tables. one_each: the standing forecasts, one a storm, all at one lead."""
    counted = [x for x in scored if not x["same_day_revision"]]
    sysrows = [x for x in counted if x.get("source", "system") in ("", "system")]
    out = []
    if not sysrows:
        out.append("No scored forecasts yet.")
    else:
        def block(title, xs):
            n = len(xs)
            hits = sum(1 for x in xs if x["hit"])
            mae = st.mean(abs(x["err"]) for x in xs)
            bias = st.mean(x["err"] for x in xs)
            width = st.mean(x["width"] for x in xs)
            isc = st.mean(x["iscore"] for x in xs)
            paired = [x for x in xs if x["nbm_err"] is not None and x["nbm_method"] == "matched"]
            nb = (by_point(paired, lambda ys: (
                f"{st.mean(abs(x['err']) for x in ys):.2f} vs NBM {st.mean(abs(x['nbm_err']) for x in ys):.2f} "
                f"(n={len(ys)}, we're closer in {sum(1 for x in ys if abs(x['err']) < abs(x['nbm_err']))})"))
                  if paired else "no matched NBM pairs")
            storms = len(storms_of(xs, "_a", "_b"))
            return (f"| {title} | {n} ({storms} storms) | {pct(n, hits)} | {width:.2f} | {isc:.2f} | {mae:.2f} | "
                    f"{bias:+.2f} | {nb} |")
        out += ["| Slice | Rows | Range hit | Mean width | Interval score | Mean abs err | Bias | Us vs NBM, mean abs err |",
                "|---|---|---|---|---|---|---|---|", block("All", sysrows)]
        for c in ("high", "medium", "low"):
            xs = [x for x in sysrows if x["conf"].strip().lower().startswith(c[:3])]
            if xs:
                out.append(block(f"Confidence {c}", xs))
        for name, a, b in (("Lead 1 day", 0, 1), ("Lead 2-3 days", 2, 3), ("Lead 4+ days", 4, 99)):
            xs = [x for x in sysrows if a <= x["lead"] <= b]
            if xs and not one_each:
                out.append(block(name, xs))
        for s in sites:
            xs = [x for x in sysrows if x["site"] == s]
            if xs:
                out.append(block(f"Site {s}", xs))
        blind = [x for x in counted if x.get("source") == "blind"]
        if blind:
            out.append(block("Blind second forecaster", blind))
        with_nbm = [x for x in counted if x["nbm_err"] is not None and x["nbm_method"] == "matched"]
        out += old_point_lines(with_nbm) + gauge_check_lines(with_nbm)
        # Same rule as snow: group every logged row, scored or not, then count a final call only if it is scored. Only a
        # row with all three water numbers can be the final call (header, "Water final call").
        logged = [{"_i": i, "site": r["site"], "source": "system", "issued": r["issued"],
                   "_a": d(r["start"]), "_b": d(r["end"]), "usable": not not_numbers(r, ("water_ml", "water_lo", "water_hi"))}
                  for i, r in enumerate(rows) if r.get("source", "system") in ("", "system") and not in_updates(r["issued"])]
        storms, issued_finals = final_calls(logged, "_a", "_b", STANDING_START)
        finals = [water_by_i[f["_i"]] for f in issued_finals if f["_i"] in water_by_i]
        out += [] if one_each else ["", f"Storms: {len(storms)} (every logged row for one site whose days overlap or touch is one storm). "
                f"{len(issued_finals)} have a final call (the last row issued before the storm's first day that covers all "
                f"of it and has all three water numbers); {len(finals)} of those are scored: {sum(1 for x in finals if x['hit'])} of {len(finals)} in range."]
        out += ["", "### Latest scored (newest 10)", "| Issued | Site | Window | Ours (lo-hi) | Obs | NBM | Hit |",
                "|---|---|---|---|---|---|---|"]
        for x in sorted(scored, key=lambda x: (x["end"], x["issued"]))[-10:]:
            nbt = "—" if x["nbm"] is None else f"{x['nbm']}{'' if x['nbm_method'] == 'matched' else ' (' + x['nbm_method'] + ')'}{' (old point)' if x['nbm_old_point'] else ' (plume site)' if x['nbm_gauge_check'] else ''}"
            out.append(f"| {x.get('logged') or x['issued']}{' (revision)' if x['same_day_revision'] else ''} | {x['site']} | {x['start']}..{x['end']} | {x['water_ml']} ({x['water_lo']}-{x['water_hi']}) "
                       f"| {x['obs_water']} | {nbt} | {'yes' if x['hit'] else 'no'} |")
    return out


def main():
    if sys.argv[1:2] == ["--spot-check"]:
        return spot_check_cmd(sys.argv[2:])
    main_dir, obs_dir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    flow_dir = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] else None
    runs_dir = pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] else None   # RRFS rows (Dec 16)
    posts_path = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] else None   # plumes publish-times.csv (Dec 22)
    now = dt.datetime.now(dt.timezone.utc)
    log = main_dir / "live" / "forecasts.csv"
    rows = []
    if log.exists():
        with log.open() as f:
            for r in csv.DictReader(line for line in f if not line.startswith("#")):
                r = {k: "" if v is None else v for k, v in r.items()}   # a short row's missing fields read as blank
                if any(str(v).strip() for v in r.values()):
                    rows.append(r)
    rows, slips = split_slips(rows)   # header, "Standing forecast"
    mark_starts(rows)                 # before three_way.py's rows leave (header, "Still on the average")
    # Shadow rows leave here, before anything else reads the log (header, "Jackson Hole headline shadow").
    shadow_rows, rows = [r for r in rows if is_shadow(r)], [r for r in rows if not is_shadow(r)]
    start_rows, rows = [r for r in rows if is_start(r)], [r for r in rows if not is_start(r)]   # header, "Three-model start"
    # So do the single-morning calls (header, "Single-morning calls"): the same storm is in a system row.
    day_rows, rows = [r for r in rows if is_day(r)], [r for r in rows if not is_day(r)]
    broken = [(r, unreadable(r)) for r in rows if unreadable(r)]   # named, never scored (header, "Rows that can't be read")
    rows = [r for r in rows if not unreadable(r)]

    water, depth, site_of, src, last_day = load_obs(obs_dir)
    (obs_dir / "scores").mkdir(parents=True, exist_ok=True)
    (obs_dir / "latest").mkdir(parents=True, exist_ok=True)
    frozen_p = obs_dir / "scores" / "nbm_frozen.json"
    frozen = json.loads(frozen_p.read_text()) if frozen_p.exists() else {}
    frozen = {k: (v if isinstance(v, dict) else {"value": v, "method": "legacy", "snapshot": None})
              for k, v in frozen.items()}
    ledger_p = obs_dir / "scores" / "ledger.csv"
    upgrade_header(ledger_p, LEDGER)
    ledger = read_ledger(ledger_p)
    latest = {}
    for e in ledger:
        latest[e["key"]] = e
    new_entries, points, plumes = [], fcst_points(main_dir), plume_points(main_dir)

    revs, extra = same_day_revisions(rows), not_counted(rows)   # the other rows of one call: scored, never counted (header, "Same-day revisions")
    scored, pending, unscorable, bad_revs = [], 0, [b for b in broken if not is_compare(b[0])], []
    for i, r in enumerate(rows):
        if is_compare(r):   # snow only: no water ledger, frozen NBM water or water score (header)
            continue
        if unknown_source(r):   # a mistyped source must not take every score down (PR 64 review)
            unscorable.append((r, unknown_source(r)))
            continue
        no_water = not_numbers(r, ("water_ml", "water_lo", "water_hi"))
        if no_water:   # no water score; its snow is scored below as usual (header, "Rows that can't be read")
            (bad_revs if i in extra else unscorable).append((r, f"{revision_note(i, extra)}no water score: {no_water}"))
            continue
        key = key_of(r)
        rec = issue_record(main_dir, r["issued"])
        if key not in frozen:
            v = nbm_for(r, flow_dir, rec)
            if v is not None:
                frozen[key] = {"value": v[0], "method": v[1], "snapshot": v[2], **snapshot_point(flow_dir, v[2], r["site"], water_read)}
        start, end = d(r["start"]), d(r["end"])
        stations = ((rec or {}).get("snotel") or {}).get(r["site"]) or sorted(
            t for t, s in site_of.items() if s == r["site"])
        obs, daily, snaps, reason = (None, {}, [], None)
        if last_day is not None and end <= last_day:
            obs, daily, snaps, reason = window_obs(stations, water, src, start, end)
        prev = latest.get(key)
        nb = frozen.get(key) or {}
        if obs is not None and (prev is None or abs(float(prev["obs_water"]) - obs) >= 0.005
                                or prev["stations"] != " ".join(stations)):
            entry = {"key": key, "revision": 0 if prev is None else int(prev["revision"]) + 1,
                     "recorded_utc": now.isoformat(timespec="minutes"), "scorer": SCORER,
                     **{k: r[k] for k in ("issued", "site", "start", "end", "source")}, **labels(rows[revs.get(i, i)]),
                     "obs_water": obs, "stations": " ".join(stations),
                     "daily": json.dumps(daily, separators=(",", ":"), sort_keys=True),
                     "snapshots": f"{snaps[0]}..{snaps[-1]}" if snaps else "",
                     "nbm": nb.get("value"), "nbm_method": nb.get("method"), "nbm_snapshot": nb.get("snapshot"),
                     "reason": "first score" if prev is None else "observations or stations changed"}
            new_entries.append(entry)
            latest[key] = prev = entry
        if prev is None:
            if i in extra:   # the counted row is the one listed
                continue
            if last_day is None or end > last_day:
                pending += 1
            else:
                unscorable.append((r, reason))
            continue
        ml, lo, hi = float(r["water_ml"]), float(r["water_lo"]), float(r["water_hi"])
        o = float(prev["obs_water"])
        nbm = None if prev.get("nbm") in (None, "") else float(prev["nbm"])
        method = prev.get("nbm_method") or ""
        gauge = nbm is not None and r["site"] in plumes and nb.get("point") == plumes[r["site"]]
        # Older scorers could freeze a substitute. Keep the audit trail but exclude it.
        if method == "matched" and (not prev.get("nbm_snapshot") or prev["nbm_snapshot"] != issued_snapshot(rec)):
            method = "unverified"
        scored.append({
            **r, "_i": i, "same_day_revision": i in extra,
            "lead": (start - d(r["issued"])).days, "obs_water": o, "revision": prev["revision"],
            "hit": lo <= o <= hi, "err": round(ml - o, 2), "width": round(hi - lo, 2),
            "iscore": round(interval_score(lo, hi, o), 2),
            "nbm": nbm, "nbm_method": method,
            "nbm_err": None if nbm is None else round(nbm - o, 2),
            "nbm_old_point": nbm is not None and not gauge and old_point(points, r["site"], nb.get("point")),
            "nbm_gauge_check": gauge,
            "obs_depth_gain": depth_gain(prev["stations"].split(), depth, start, end),
        })

    frozen_p.write_text(json.dumps(frozen, indent=1, sort_keys=True))
    if new_entries:
        exists = ledger_p.exists()
        with ledger_p.open("a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=LEDGER)
            if not exists:
                w.writeheader()
            w.writerows(new_entries)

    water_by_i = {x["_i"]: x for x in scored}
    try:
        snow_scored, snow_waiting, snow_unscorable, snow_windows = score_snow(rows, main_dir, obs_dir, flow_dir, now, water_by_i)
    except Exception as e:  # the snow score must never take the water score down with it
        snow_scored, snow_waiting, snow_unscorable, snow_windows = [], [], [], []
        print(f"snow scoring failed: {e!r}")
    snow_unscorable = broken + snow_unscorable

    cols = FIELDS + ["lead", "obs_water", "revision", "hit", "err", "width", "iscore", "nbm", "nbm_method",
                     "nbm_err", "obs_depth_gain"] + VERSION_FIELDS + ["same_day_revision", "nbm_old_point", "nbm_gauge_check"]
    with (obs_dir / "scores" / "scored.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(scored)

    # Storms that fell with no system forecast logged at 1+ day lead (last 30 days). Only the system's own
    # rows count, as in every other system tally: a blind row must not hide a storm the system never called.
    sites = sorted({s for s in site_of.values() if s})
    missed = []
    if last_day:
        since = last_day - dt.timedelta(29)
        own = [r for r in rows if (r.get("source") or "system") == "system"]
        first_log = min((d(r["issued"]) for r in own), default=None)
        for s in sites:
            for a, b, tot in find_storms(site_series(s, water, site_of), since, last_day):
                covered = any(r["site"] == s and d(r["start"]) <= b and d(r["end"]) >= a
                              and d(r["issued"]) < a for r in own)
                if not covered and first_log and a > first_log:
                    missed.append((s, a, b, tot))

    for x in scored:
        x["_a"], x["_b"] = d(x["start"]), d(x["end"])
    counted = [x for x in scored if not x["same_day_revision"]]
    out = ["# Forecast scorecard (generated)", "",
           f"Updated {now:%Y-%m-%d %H:%MZ}. Snow at the resort is the primary score; water at SNOTEL is kept beside "
           "it as a second measure.", ""]
    rrfs = None
    if runs_dir:
        try:
            rrfs = score_rrfs(runs_dir, main_dir, obs_dir, water, site_of, src, last_day, now)
        except Exception as e:  # never takes the other scores down
            print(f"RRFS scoring failed: {e!r}")
    hrrr = None
    if runs_dir:
        try:
            hrrr = score_hrrr(runs_dir, main_dir, obs_dir, water, site_of, src, last_day, now)
        except Exception as e:  # never takes the other scores down
            print(f"HRRR scoring failed: {e!r}")
    utah = None
    if runs_dir:
        try:
            utah = score_utah(runs_dir, main_dir, obs_dir, now, posts_path)
        except Exception as e:  # never takes the other scores down
            print(f"Utah Snow Ensemble scoring failed: {e!r}")
    fam = None
    if runs_dir:
        try:
            fam = score_utah_fam(runs_dir, main_dir, obs_dir, now, posts_path)
        except Exception as e:  # never takes the other scores down
            print(f"Utah Snow Ensemble family-mean scoring failed: {e!r}")
    standing_p = obs_dir / "scores" / "nbm_standing.json"
    at_cutoff = json.loads(standing_p.read_text()) if standing_p.exists() else {}
    views = {s: standing_view(rows, snow_scored, s, main_dir, flow_dir, now, at_cutoff) for s in SERIES}
    snow = snow_tables(snow_scored, snow_waiting, snow_unscorable, snow_windows, rows, now, views)
    if utah:   # beside the system's slices, inside the snow section (before its trailing blank line)
        snow = snow[:-1] + utah_section(utah) + snow[-1:]
    if fam:    # the two family means right after the pooled rows
        snow = snow[:-1] + sum((utah_section(fam, src) for src in UTAH_FAM.values()), []) + snow[-1:]
    if shadow_rows:   # its own block, after the snow section's others (never takes the other scores down)
        try:
            snow = snow[:-1] + shadow_section(score_shadow(shadow_rows, main_dir, now), now.astimezone(MT).date()) + snow[-1:]
        except Exception as e:
            print(f"shadow scoring failed: {e!r}")
    if start_rows:
        try:
            snow = snow[:-1] + start_section(score_start(start_rows, main_dir, now)) + snow[-1:]
        except Exception as e:
            print(f"three-model start scoring failed: {e!r}")
    if day_rows:
        try:
            snow = snow[:-1] + day_section(day_rows, main_dir, obs_dir, flow_dir, now, at_cutoff) + snow[-1:]
        except Exception as e:
            print(f"single-morning scoring failed: {e!r}")
    if slips or started(now):
        try:
            snow = snow[:-1] + standing_section(slips, views, rows, day_rows, saved_updates(main_dir), now) + snow[-1:]
        except Exception as e:
            print(f"standing forecast section failed: {e!r}")
    out += snow[:1] + shifted_lines(rows) + range_lines(rows) + snow[1:]   # under the snow heading
    rev_txt = f", {len(extra)} of them same-day revisions, not in the counts that follow" if extra else ""
    out += ["## Water at SNOTEL (diagnostic)",
           f"Water at SNOTEL (site mean over the stations fixed at issue), calendar "
           f"days MT. Last full obs day: {last_day}. Rows logged: {sum(1 for r in rows + [b[0] for b in broken] if not is_compare(r))}{rev_txt}; scored: {len(counted)}; "
           f"pending: {pending}; unscorable: {len(unscorable)}.",
           "Scored population: only the rows the brief logs (from Dec 17 2026 every site amount the brief gives; "
           "before that, most likely water ≥ 0.15\" or the site at WATCH, plus Winter Park, A-Basin and Copper "
           "from Dec 16), so every number here is conditional on that rule; storms outside it show only in the last list.",
           "Range = our low-high, logged as ~P10-P90, so ~80% should hit. Width = hi - lo. Interval score = width "
           f"plus {2 / ALPHA:.0f}× the distance outside the range (lower is better). Error = forecast minus observed "
           "(positive = too wet). NBM comparisons require the recorded issue snapshot and complete hourly water "
           "over the same days. Shifted, legacy and unverified values are excluded. NBM water more than 36 h past its run "
           "comes from longer totals that run low since NBM v5.0, so beating it there on water says little.", ""]
    if not started(now):
        out += water_tables(scored, rows, water_by_i, sites)
    else:   # never one rate over both (header, "Standing forecast")
        view = standing_view(rows, scored, GRADED, main_dir, flow_dir, now, at_cutoff, water=True)
        out += [f"### Water, standing at {GRADED} the evening before the first report morning"] + water_tables(
            view + [x for x in scored if in_updates(x["issued"]) and x.get("source") == "blind"], rows, water_by_i, sites, True) + [""]
        out += [f"### Water, every row issued before {STANDING_START}"] + water_tables([x for x in scored if not in_updates(x["issued"])], rows, water_by_i, sites) + [""]
        standing_p.write_text(json.dumps(at_cutoff, indent=1, sort_keys=True))
        with (obs_dir / "scores" / "scored_standing.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["series", "cutoff", "issued", "writer", "site", "snow_from", "snow_to", "snow_ml", "snow_lo", "snow_hi", "obs_snow",
                                              "counted", "hit", "err", "nbm_snow", "nbm_err"], extrasaction="ignore")
            w.writeheader()
            w.writerows(x for s in SERIES for x in views[s])
        with (obs_dir / "scores" / "standing_rows.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["kind", "issued", "writer", "source", "site", "snow_from", "snow_to", "snow_ml", "snow_lo", "snow_hi", "what", "flag"], extrasaction="ignore")
            w.writeheader()
            w.writerows(standing_rows(rows + day_rows + [r for r, _ in broken], saved_updates(main_dir), now))
    if unscorable or bad_revs:
        out += ["", "### Unscorable (window over and observations incomplete, or the row can't be read)"]
        out += [f"- {r['issued']} {r['site']} {r['start']}..{r['end']}: {why}" for r, why in unscorable + bad_revs]
    if rrfs:
        out += rrfs_notes(*rrfs)
    if hrrr:
        out += hrrr_notes(hrrr, rrfs, [r for r in rows if in_updates(r["issued"]) == started(now)])
    out += resort_point_lines(rrfs, hrrr, main_dir)
    try:
        out += town_lines(rrfs, hrrr, main_dir, obs_dir)
    except Exception as e:  # a description never takes the scores down
        print(f"town observer table failed: {e!r}")
    out += ["", f"### Storms with no forecast logged (>= {MIN_STORM}\" water, last 30 days, since logging began)"]
    out += [f"- {s}: {a}..{b}, {t}\"" for s, a, b, t in missed] or ["- none"]
    try:
        out += decision_section(main_dir, now)
    except Exception as e:  # never takes the other scores down
        print(f"decision log scoring failed: {e!r}")
        out += ["", "The decision log section failed; see the Actions log."]
    (obs_dir / "latest" / "scorecard.md").write_text("\n".join(out) + "\n")
    print("\n".join(out[:16]))


if __name__ == "__main__":
    main()
