# Roadmap and working agreements

Agreed with Aybars on Dec 10 2026. Future sessions follow this. Change it only after discussing
with him.

## 1. What the system is for
Make good chase decisions with enough lead time, in this order of importance:

| Trip tier | What it is | Destinations | Bar | Notice needed |
|---|---|---|---|---|
| **Tier 1** | The one longer trip of the season with Sarah (and the dog) | Jackson (Victor/Driggs lodging) or Alta/Snowbird | Plausibly the best cycle of the season | Soft plan at 5–7 days; commit at 2–3 |
| **Tier 2** | Solo ski-bum trips, ~3 nights (longer if it's really good), cheapest decent lodging; 1–2 per season. No one-day out-of-state trips on most occasions (~15–16 h of driving for one ski day; Aybars, Dec 16) | Alta/Snowbird (cheaper) or Jackson | Clearly beats Colorado for those days; a top-few cycle | Heads-up at 4–5 days; commit at 2–3 |
| **Tier 3** | Colorado day trips | Winter Park, Copper, A-Basin; Aspen, Steamboat (Aspen: very early start or a booked bed) | Low; timing is everything. Scored as worth the drive at 6"+ reported at the stake the site is scored on (`pipeline/obs.json` "reports"; Aybars, Dec 17) | 0–2 days |

Taos is parked. Jackson means JHMR: Grand Targhee stays in the data but is looked at only once a
Jackson trip is planned (Aybars, Dec 12). "Destinations" are places; "tiers" are trip types. The core product is a
GO / WATCH / SKIP call with a best day, early enough for the tier.

At 5–7 days the models are weak. The goal there is a soft plan on the radar, expecting to
cancel often, not a confident forecast.

## 2. Rhythm
- **Daily scan (1–10 days out):** a daily brief (agreed Dec 11, `pipeline/SCAN.md`), with any GO or new
  WATCH at the top. Tier 1 heads-up at about 5–7 days, Tier 2 at about 4–5. Built on the pipeline
  (section 4).
- **Per storm:** open a `live/` log at WATCH (4–6 days), update at COMMIT (2–3) and EXECUTE (0–1),
  verify within two days after. Verified logs count as evidence like cases.
- **Timing (agreed Dec 11):** scheduled live updates and verifications run after the morning expert
  posts are out, not before ~9:30 am MT. The NWS morning discussion is out by ~4 am MT; Evan's post
  came out ~7:20 am MT on Dec 10; Jim posts irregularly. If a post isn't out yet, say so in the note.
- **Weekly:** a one-page `live/season-YYYY-YY.md` note: snowpack and base by region, notable
  storms, chases used. The relative bar ("one of the best?") is judged against it.
- **Harvesting: restarted (Aybars, Dec 15)** for the research month (`research/PLAN.md`, workstream 4).
  Candidates come from the snow record (top cycles and busts by what fell), not from what forecasters wrote
  about; aim at the missing seasons (2018–19 to 2021–22) and the gaps in `cases/BACKLOG.md`. Each new case
  fills its `## Index` rows, and the blank index columns of old cases get filled from sources already read.
  Pace: 4 new cases a day from Dec 16, 1 in 5 spot-checked against its sources (Aybars, Dec 15; was 2 a day
  on the first day). Verification of real storms still comes first.
- **Monthly:** playbook review: promote, demote, prune, check size limits. Count evidence from
  `cases/INDEX.md` where it helps (phase rows from cases and verified live calls, agreed Dec 13).
- **Review (agreed Dec 12):** an independent critic run (`pipeline/REVIEW.md`), weekly on Sunday
  evenings (cut from twice a week Dec 14: ChatGPT reviews Tue/Fri). It triages
  `IMPROVE.md` and sends at most three ranked proposals. Every working session also ends with one
  critic note there (CLAUDE.md, "Partner and critic").

## 3. Playbook rules
**Rules are defaults, not vetoes.** Aybars should never miss a great storm because a rule said
SKIP. Rules set the starting point and say what to check; judgment makes the call. When the
evidence for a specific storm is strong (big, cold, light wind, good base, clean access), say so
and override the default, naming the rule and why. Lean toward surfacing a possible exception
early (a WATCH) rather than filtering it out. A missed great storm is a worse error than a
cancelled soft plan. Every override gets logged in `live/` and scored like any other call.

**Rule format.** Every rule in `playbook/` is a card:
```
### Short name
**Rule:** one sentence.  **Status:** trusted | working | observed | yours | expert | prior
**When:** the setup it applies to.  **Do:** what it changes in the call.
**Evidence:** tags.  **Against:** [contradicted: N] and cases.  **Reviewed:** YYYY-MM-DD
```
Dated examples and numbers live in the cases, not in the playbook; a rule cites them by id.
A change to a card's Rule, When, Do or Status bumps the forecast method version (`pipeline/SCAN.md`, "Method version").

**Promotion ladder.**
- `prior` (general meteorology) or `expert` (a named forecaster said it): plausible, untested.
- `yours`: from Aybars's own chases. `observed`: one case or verified live log.
- **working:** 2+ cases or verified live logs, none against.
- **trusted:** 4+ cases across at least 2 seasons, and against < a quarter of for.
- When cases against reach cases for, rewrite or demote the rule.
- One season can't make a rule trusted (2025–26 was a record-warm outlier).
- **Backtest evidence (Aybars, Dec 15; hold-out changed Dec 17):** a result on a `research/` findings page
  counts with the tag `[backtest: n, page]`. It can lift a rule as far as **working**, never to trusted on its
  own. **Season-by-season check** (replaces the single 2025–26 hold-out): take the statistic the findings
  page already uses for that cell (a paired block vote, mean error, share or median) and compute it for each season
  separately. A season *counts* if it has 10+ site-days in the cell from 3+ storm blocks (as `research/PLAN.md` §6 defines them). The result passes when
  the pooled cell meets the page's own test with 20+ site-days, at least three seasons count, and none of
  them points the other way when three or four count, at most one when five or more count (a sign the other
  way, not a test). Blend seasons before
  the July 2022 patch count only where the page shows the patch did not change that cell. This is a
  consistency check on seasons already read, not an unseen test: the page lists cells tried beside cells
  passed. **The unseen test is live:** a backtest `working` rule is rechecked at each monthly playbook
  review against its live scorecard cell; once that live cell has 20+ rows and its statistic points the
  other way, it drops to description; with no live cell it stays `working` and says so on the card. Cases and verified live logs
  still decide trusted. Results read before Dec 17 are re-read under this bar as written, not re-tuned.

**Size limits.** About 15 lines per pattern and 4 lines per model-trust card. Any playbook file
over about 300 lines gets a consolidation pass before new rules are added. `playbook/decide.md`
stays one page.

**Evidence counting.** `[case:N ...]` lists exactly N case or live-log ids. One storm seen in two
regions counts once per region.

## 4. Pipeline (rewritten Dec 11 to match what's built)
Status of each piece and the lanes: `pipeline/README.md`. Effort ladder by radar state: `pipeline/SCAN.md` §1. The daily
run: `pipeline/SCAN.md`.

1. **Data lanes, not one snapshot file.** GitHub Actions write small, reduced tables to generated
   branches, keyed to the 00z and 12z runs where that matters: `plumes` (Utah Snow Ensemble and RRFS
   plumes, Alta numbers, lake effect), `flow` (700 hPa flow, run-to-run trend across five ensembles,
   NBM by site), `obs` (SNOTEL). No Claude usage and
   no dependence on Aybars's computer.
2. **Daily scan:** a scheduled Claude run (~10 am MT, after the expert posts) reads the lanes, the
   expert inputs and the playbook, and writes a daily brief with a phone notification, GO or a new
   WATCH first. A conditional ~5:15 pm second look follows the 12z runs when something is close
   (moved from 3:15 pm Dec 13: the 12z IFS ENS and Utah plumes land ~4 pm MT).
3. **Subscriber lane:** the same scheduled runs use the desktop app's built-in browser on Aybars's
   always-on computer, where he's signed in: OpenSnow posts and resort pages, WeatherBell multi-run
   and member charts when a storm is on the radar, Seth's Weather Report when Colorado has a storm.
   No passwords in GitHub. Modest pace; store numbers and short notes, never copies.
4. **Rarity (built Dec 11):** a weekly climatology lane (`climo` branch, Alta-Collins daily since
   2004–05 plus SNOTEL) gives each WATCH a simple two-part read: how rare (common / notable / rare /
   very rare) and what kind of rare ("rare ski storm" vs "very rare wet storm, ski quality common"). No "chance it's the season's best": seasons
   vary too much to check it (Aybars, Dec 11). **Later:** CAIC 2 km Colorado points (lane C).

Open-Meteo and the Utah products supply the ensemble *numbers*; the NBM is the baseline everyone
adjusts from; WeatherBell is for eyes on run-to-run drift and member clusters.

**Effort ladder (agreed Dec 11):** data depth scales with how close and how compelling a storm is,
and with its tier. A site that looks dry for the period gets the daily tables and expert posts only.
A storm on the radar adds plume images and WeatherBell multi-run trends; a WATCH or Tier 1
possibility gets the most. Base depth comes from the resort report (OpenSnow or the resort site),
not SNOTEL.

## 5. Working agreements
- Commit content straight to `main`: cases, rule updates within the card format, live logs,
  scorecards.
- Discuss first: anything that changes the project's structure (new folders or files in
  `playbook/`, renamed concepts, changes to this roadmap, the pipeline's design).
- Keep the core function (section 1) true, and keep the playbook from bloating (section 3).
