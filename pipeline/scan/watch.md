# The updates: a call at WATCH or GO, or an open trip

Part of [`SCAN.md`](../SCAN.md): opened when [its table](../SCAN.md#run-order) says. From §1 Read: At WATCH or higher. From §2 Think: Rarity; Cold and calm.

### At WATCH or higher
(`decide.md` stages)
- **Lake effect** (`plumes` branch `latest/lake-effect.md`) for Utah.
- **WeatherBell** Member View & Mean, Total QPF, ECMWF ENS (`indiv_qpf`), for the WATCH site: are the members one cluster or two (hit vs miss)?
- **Avalanche centers**, once the draft call is made, for a [live trip](../SCAN.md#draft-call-and-live-trips) and **every Tier 3 GO** (CAIC): one line per zone as a closure and late-opening signal. UAC Salt Lake, Bridger-Teton, CAIC. Paste the line `python3 pipeline/avalanche.py <site code>` prints, unchanged. The rating that counts is the one for the ski day.
- **Roads**, for a [live trip](../SCAN.md#draft-call-and-live-trips): one line per planned route from the official page (Colorado COtrip, below; Teton Pass and I-80 in Wyoming `www.wyoroad.info`; SR-210 `cottonwoodcanyons.udot.utah.gov`; Utah's I-80: UDOT, no page set): status, time checked, next scheduled update. Refresh it on departure morning. Tier 3: the evening before and the morning of (earlier, the line says when it will be read).
  - **Read it for him; never tell him to check a road.** The line gives the surface now by stretch, closures or a traction law. Colorado: COtrip's list and closures, by step 1 of "READING COTRIP" in the header of `pipeline/road_now.py` (no cameras, no file). The drive up to Winter Park, Copper or A-Basin: `trips.<code>.up.says` in `data/drive.json` on the `site` branch, if its `day` is that ski day (after 4 pm it is tomorrow).
  - The line goes next to the call, not in the footer. A status that can't be read: what sensors, alerts and forecast do say, and what isn't known.

Chris Horner and terrain-opening notes: only if Aybars has pasted something into the repo or the Project.

### Rarity
At WATCH or higher only: how rare the cycle is in an average season, ski quality first, by the steps in [`RARITY.md` §6](../RARITY.md#6-reading-it-for-a-forecast). How rare comes from the resort-window table, what kind from `climo` ("rare ski storm", "rare wet storm"); say which is which. Neither is a trip threshold.

**Hold out for** (Aybars, Dec 25 2026): a Tier 1–2 trip to Utah or Jackson at WATCH or GO: `python3 pipeline/hold_out.py <the storm's first report morning, YYYY-MM-DD>`.
- **Weigh it when you make the call; never print it** (Claude's reading of Aybars's Dec 26 2026 note on how an open trip is written; he can ask for it back). It says what the forecast should show, not what has to fall, and it hasn't been shown to pay off on real forecasts.
- **Never set our amount against it:** it was made from the ensembles, so ours is only a rough match, and within about 3" don't call the storm above or below it.
- Never a pass mark, and never the point a trip rests on. It moves no call, amount or row.

### Cold and calm
Aybars, Dec 26 2026 ("Yes, show it"); the rule card is "Cold and calm days at Alta" in `playbook/chase-rules.md`. For an Alta/Snowbird storm at WATCH or GO, never Jackson or Colorado: read `flow` `latest/cold_calm.md` for the storm's ski days 5 days away or less that have a yes or a no under cold and calm together.
- **One plain sentence right after the storm's inches in its "Ahead" bullet, before the paragraphs.** Some do: "If the snow shows up, Saturday and Sunday look cold and calm, and days like that have tended to ski better at Alta." None do: "None of Alta's days look cold and calm yet, though most of those still ski well." Some days of the storm not covered yet: name the ones you speak of. Never "best", and never more sure for a day 2 or 3 days out: the test was at 4 and 5.
- **Say nothing** for "no snow forecast", MISSING, no file, or a run older than yesterday's.
- **If it disagrees with the snow or wind in our own words** for the same day (we say warm or windy, it says yes), leave its sentence out of the bullet and say in `### Why` which one to go by and why. No percentages, no degrees or knots from the file.
- It moves no call, amount or row. A no is never a point against the trip.
- **Tie-breaker between two Alta chases** (Aybars, Dec 26 2026, a trial: "Yes, as a trial tie-breaker"), by the card "Cold and calm as a tie-breaker between Alta chases" in `chase-rules.md`: only when its When holds for the pair. Here read the first three ski days of each storm, days 6 and 7 too. One plain sentence with the word "tie-breaker", in [the trip's paragraphs](../SCAN.md#an-open-trip-told-in-paragraphs) where the other storm comes up: "The two look about the same size, so the tie-breaker goes to this one: it looks colder and calmer, which skied a little better in past winters, though that could be luck." The other storm has no answer yet: "This one looks cold and calm and it's too early to say for the next, so the tie-breaker leans a little to this one, though that could be luck." It is never the point a trip rests on, and never sets Alta against Jackson. No second storm, or no lean: no sentence.

## Blind second forecast (Tier 1–2 at COMMIT only)
The first time a trip to Utah or Jackson is a [live trip](../SCAN.md#draft-call-and-live-trips) 2–3 days out, before our draft call is written up:
1. Spawn a separate agent with the Agent tool. Give it the region, dates, tier, `cases/INDEX.md`, the data branches, the playbook, the same covering short-range product links and cycles during the trial, and the expert posts' URLs, but **not** our `live/` call, `live/states.md`, `live/overview.md`, or our reasoning.
2. Ask for: most likely total and range, best day, ski quality, GO / WATCH / SKIP with confidence, and the one thing most likely to make it wrong.
3. Log its call as a row in the `live/` file ("Blind second forecast") and in `live/forecasts.csv` with `source` = blind, then write ours.
4. Where they differ by more than a third on totals or on the call, say why in one line, in that state's Why.
5. Score both at verification. A few runs a season; skip for Tier 3.
