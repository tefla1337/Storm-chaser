# How to harvest a case

The workflow used to build the case library. Follow it so cases stay comparable.

## 1. Pick the cycle
Take the next item from `cases/BACKLOG.md` (Aybars's own chases first, then Utah/Jackson, aimed at the gaps listed in the backlog).

## 2. Find the OpenSnow posts
- Web search: `opensnow <region> daily snow <Month D YYYY>` or `opensnow.com/dailysnow/<region>/post`.
  Search snippets give post IDs and dates. Regions: `utah`, `jacksonhole`, `colorado`, `winterpark`,
  `i70`, `aspensnowmass`, `copper`.
- URLs: `https://opensnow.com/dailysnow/<region>/post/<ID>`. IDs are per region; a wrong-region ID 404s.
- Each post links to its neighbors: use `find` for "Previous Daily Snow" / "Next Daily Snow".
- Read posts in the Claude desktop app's built-in browser (Aybars is signed in to OpenSnow there;
  scripts are off on that site, so use navigate + get_page_text, `max_chars` ~4,000–7,000).
- Read the arc: one post 3–5 days before, one the day before / day of, and the recap after.
  Three to five posts per cycle is usually enough.
- **Pace (Aybars, Dec 11: don't risk the account).** OpenSnow is read through his paid login, so
  browse like a person: one page at a time, at least ~20–30 s between page loads, no more than ~25
  OpenSnow pages in a session and ~50 in a day, no scripted loops or ID scans (Dec 11 a ~60-request
  ID scan happened once; don't repeat it). Find post IDs with web search or the Previous / Next links.
  Same courtesy for Facebook (also his login). Public sites (Jim's blog, IEM, sethsweather.com,
  alta.com) can go a bit faster, but still one request at a time.

## 2b. Seth Linden
- **Website first:** `https://sethsweather.com/weather-report` lists every post since Nov 2024 by
  date; posts are `/weather-report/<slug>`. Public, no sign-in. In the built-in browser, read the
  index once, then fetch the cycle's post pages in one page-JS call (DOMParser, text from the first
  `MM/DD/YY` stamp to "Like what you read"). His forecast map is the first large `framerusercontent`
  PNG in a map post: open the image URL and take one zoomed screenshot (~1.5k tokens). Read only the
  maps that carry the call being scored.
- **Facebook** only for storms before Nov 2024 or posts the site doesn't have (it carries a quarter
  to a third of them). Aybars can paste those.
- Facebook mechanics: Claude in Chrome (Aybars's Chrome, signed in). Group: `facebook.com/groups/212623405490878`. Use the
  group's own search to land on the posts for one cycle; don't scroll the feed to collect posts.
- What search can do (tested Dec 11): keyword search plus a date filter, results newest first. The UI
  offers years only, but the `filters` URL parameter takes a day range: base64 of
  `{"rp_creation_time:0": "{\"name\":\"creation_time\",\"args\":\"{...start_day: 2025-3-19, end_day: 2025-3-23...}\"}"}`
  (args also need start_year, end_year, start_month, end_month). Build it in page JS and search a
  common word (`snow`, `mountains`) for the cycle's 3–5 days: that lands on every post in the window.
  Cap it at 3 searches per cycle; if nothing turns up, note "Seth: not found" (or "away") and move on.
- Read post text only, 3–5 posts per cycle: 3–5 days before, the day before, and any recap. Store his
  numbers, timing, which resorts he favored and why, in short paraphrase. Never copy posts or comments.
- Human pace: one cycle at a time, within the daily 3–5. If Facebook shows a checkpoint or rate notice,
  stop and tell Aybars.
- Score each call in `playbook/forecasters/seth-linden.md` (calibration table) against the case's
  observed numbers.

## 3. Add the other sources
- NWS discussions (public domain) from the IEM archive; see `playbook/sources.md` for offices and
  the URL pattern. Open in the browser; the cloud shell can't reach it.
- Jim Steenburgh's blog for Utah (public).
- Station data and forecaster recaps beat news roundups for verification. News stories have
  conflated storms before (see `utah-2025-02-13`).

## 4. Write the case
- Use `cases/_template.md`; file under `cases/<region>/<region>-YYYY-MM-DD.md`.
- Paraphrase OpenSnow and blog content; store numbers, calls and short notes, never copies of posts.
- Record what was forecast at each lead time, what happened, how it skied, and how a Denver
  chaser should have played it.

## 5. Update the playbook
- Turn lessons into rules in `playbook/` with evidence tags; bump `[case:N]` counts and add
  `[contradicted: N]` when a case goes against a rule.
- Add the forecaster calls to the scorecards in `playbook/forecasters/`.
- Move the item to Done in `cases/BACKLOG.md`.

## 6. Commit and push
Commit straight to `main` with a short message listing the cases and the rule changes.
