# Daily scan: procedure

Agreed with Aybars Dec 11 2026. Scheduled tasks run this file: the morning scan (~10 am MT, after
the expert posts) and the afternoon second look (~3:15 pm MT). Change it here, not in the task
prompts. Read `ROADMAP.md` §1–3 for tiers and rules; this file says what to read and what to write.

## 1. Read (text first, images last; read each thing once)

**Always**
- Playbook: `playbook/decide.md`, `patterns.md`, `model-trust.md`, `chase-rules.md`; `playbook/sites/`
  for any region with a signal.
- `live/`: open (unverified) calls, the latest `live/season-*.md` if any, the last two briefs in
  `live/briefs/` (for "changed since yesterday").
- Generated branches (`git fetch --depth 1 origin <branch>`, then `git show FETCH_HEAD:<path>`):
  - `flow`: `latest/trend.md`, `latest/summary.md` (6-hourly detail `latest/<CODE>.md` only if needed)
  - `obs`: `latest/obs.md`
  - `plumes`: `latest/alta.md`, `manifest.json` (newest complete run)
- NWS discussions, latest full issuance each (IEM: `retrieve.py?pil=AFDSLC&limit=3&fmt=text`; skip
  short updates without a long-term section): AFDSLC, AFDRIW, AFDBOU, AFDGJT.
- Pattern discussions (IEM): `PMDEPD` (WPC, days 3–7), `PMDMRD` (CPC 6–10 / 8–14).
- OpenSnow, built-in browser (signed in), latest post text, ~6,000 characters each: `utah` (Evan),
  `jacksonhole` (Alan), `colorado` or `winterpark` (Joel), `aspensnowmass` (Sam). Paraphrase only.
- Jim Steenburgh's blog: only if there's a post in the last 3 days.
- Plume images, last: `ens/<run>/CLN.png` (Alta) and `ens/<run>/JHRV.png` (Jackson). Read the GEFS vs
  ECMWF split in the top panels; the Alta numbers cover the rest for Alta.

**When a target has a signal**
- Colorado plume images (STORM, CABTP, SCEC2, CO070, SMASS) for any Colorado site with a signal
  ≥50% in `trend.md` within 5 days. Targhee (GTFM) only if Aybars asks: Jackson stands for it.

**At WATCH or higher** (`decide.md` stages)
- Lake effect (`plumes` branch `latest/lake-effect.md`) for Utah.
- Avalanche centers at COMMIT / EXECUTE only: one line per zone (danger, top problem) as a closure
  and late-opening signal. UAC Salt Lake, Bridger-Teton, CAIC.
- Roads only once a chase is confirmed and we're driving.

Not automated yet: Seth Linden / Chris Horner (Facebook), resort base depth, terrain-opening notes.
Use them if Aybars has pasted something into the repo or the Project.

## 2. Think
Follow `playbook/method.md`: big picture, phases, which tools to trust, a range with a most-likely
value and confidence, ski quality, then the chase call against the Colorado baseline and the season
so far. Apply the effort ladder in `pipeline/PROPOSAL.md`. Rules are defaults, not vetoes: surface a
possibly great storm as a WATCH rather than filter it out.

## 3. Write
1. **`live/briefs/YYYY-MM-DD.md`** (date in MT), this format:

   ```
   # Daily brief — Sat 12/12
   **Headline:** the best option and its call (GO / WATCH / SKIP, best day), or "nothing worth a chase".

   ## Utah (Alta/Snowbird)   [then Jackson, then Colorado]
   - Setup: the pattern and phases in plain words.
   - Snow potential: range with most likely; density and wind.
   - Certainty: high / medium / low and why (model agreement, trend since yesterday).
   - What others say: Evan / Alan / Joel / Sam / Seth / NWS, and where you agree or disagree.
   - Chase angle: tier fit, best day, vs the Colorado baseline.

   **Changed since yesterday:** one or two lines.
   **Afternoon look:** yes / no, and why (yes when something within ~48 h could change a decision).
   ```
   A quiet region is one line. Aim for 250–400 words. Put a GO or a new WATCH at the top.
2. **`live/radar.md`**: append one line, `YYYY-MM-DD | UT … | WY … | CO … | action`.
3. A storm reaching WATCH (or a change to an open call): open or update its `live/<region>-<date>.md`
   from `live/_template.md` before the storm.
4. Commit and push to `main` (message: `Brief YYYY-MM-DD`).
5. Finish with the headline and the brief as the final message (Aybars gets it as a phone
   notification every day).

## Afternoon second look (~3:15 pm MT)
Read today's brief. If its afternoon look is "no", stop with a one-line message and write nothing.
If "yes": re-read only what bears on the flagged window: `flow` `trend.md` and the site's `<CODE>.md`
(12z runs), `obs` (3:05 pm run), the afternoon NWS discussion for that office, and any new expert post.
Append an `## Afternoon update (3 pm)` section to today's brief, update `live/` if a call changed,
push, and finish with the update.

## Cost discipline
Text before images; each source read once; no screenshots for reading pages (use page text); stop
when the brief is written. Morning run target: roughly 50–75k tokens.
