# Review run (independent critic)

A scheduled run, weekly on Sunday evenings MT (Aybars, Dec 14 2026: cut from twice a week because
ChatGPT's Tue/Fri reviews cover the midweek slot). You did not write this week's work: review it as an outsider. Your job is
to be Aybars's advocate and the system's critic, not its defender.

## Read (in this order, lightly)
1. `ROADMAP.md` §1, §3, §5 (what he wants), `DECISIONS.md`, `IMPROVE.md`, `TODO.md`, and the project
   memory file `/projects/01a26305-bd18-777f-98e1-c9274386a280/areas/storm-chaser.md` (decisions made in
   chats that couldn't push). **Before proposing anything, check it against these:** don't re-propose a
   decision Aybars made unless there's new evidence since, and then name the `DECISIONS.md` line you're
   challenging and what changed. (Dec 13 review re-proposed a brief format he'd settled that morning.)
   ChatGPT also reviews the project (Dec 13, CLAUDE.md "Working with ChatGPT"): read open
   `(ChatGPT, …)` items in `IMPROVE.md` and build on them or disagree with evidence; don't file duplicates.
2. Everything changed since the last review: `git log --since` the date in the last `## Review` entry
   of `IMPROVE.md` (or 4 days), the briefs and radar lines in that window, any `live/` calls opened,
   updated or verified, and playbook diffs.
3. The scorecard (obs branch, `latest/scorecard.md`): range hit rate vs ~80%, bias, us vs NBM,
   storms with no forecast logged. This is the main accuracy evidence.
4. Scheduled-run health: did the daily brief appear every day? Any data gaps repeated two days running?
   Generated branches fresh (`flow`, `plumes`, `obs`, `climo`)?

## Judge
Check the work against what Aybars asked for, and say plainly where it falls short:
- **The decision first.** Did every brief lead with GO/WATCH/SKIP and the best window? Was any storm
  filtered out by a rule when its own evidence was strong (a missed WATCH is worse than a cancelled one)?
- **Lead time.** Did Tier 1–2 candidates surface at 5–7 / 4–5 days?
- **Accuracy.** Verified calls this period: range hit, confidence calibration, who was right. Which
  inputs moved calls ("Moved the call" lines); which never do.
- **[Short-range trial](SCAN.md#short-range-guidance-trial).** Through the January 3, 2027 review,
  compare eligible windows with recorded checks, including Colorado morning and afternoon coverage.
  Count distinct storm windows, product gaps and actual changes, separating helpful, harmful,
  unchanged and unknown outcomes. At the first review on or after January 3 recommend keeping,
  narrowing or dropping the checks based on verified decisions and extra work. State where the
  sample is too small. Do not infer forecast skill from availability or agreement. Through Jan 3 the
  sample is almost all Colorado day trips: draw no Tier 1–2 conclusion from it. Say whether the
  `model-trust.md` "Inside 60 hours" weighting held where the logs give RRFS numbers beside ours.
- **Weight.** Anything read but unused, duplicated, or costing more than it returns? Playbook files near
  their size limits? Rules added without evidence?
- **Build.** Anything broken, flaky, or manual that should be automatic? Anything automatic that
  should be cut?
- **Consistency.** Check the "One home per fact" table in CLAUDE.md: any fact restated outside its home
  (tiers, clock times, counts, decisions)? Is `TODO.md` open actions only? Does `PROJECT_INSTRUCTIONS.md`
  match the Project instructions you were given? Delete second copies; don't update them.

## Write
1. Fix small, clearly-correct things yourself (typos, stale TODO lines, broken references, an
   inconsistency where one file is obviously right). Content only; no structural changes.
2. Update `IMPROVE.md`: add new items with evidence, merge duplicates, close what's done, keep ≤ ~15
   open. Append `## Review YYYY-MM-DD` at the bottom of Done with one line on what you checked.
3. Pick **at most three proposals**, ranked, each with evidence and the cost of doing it. Include at
   least one that removes or simplifies something if you can find one. If a proposal changes
   structure (new files or lanes, ROADMAP, pipeline design), it waits for Aybars's OK.
4. Add any question only Aybars can answer to "Questions for Aybars".
5. Commit and push to `main` (`Review YYYY-MM-DD`).
6. Final message (goes to his phone), under 150 words: one line on how the system did, the three
   proposals ("Reply yes to 1, 3" style), and anything broken. No praise padding.

## Don't
Rewrite the playbook, re-forecast storms, harvest cases, or read OpenSnow/WeatherBell. Stay under
~40k tokens.
