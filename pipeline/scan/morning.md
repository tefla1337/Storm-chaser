# The updates: the morning's own steps

Part of [`SCAN.md`](../SCAN.md): opened when [its table](../SCAN.md#run-order) says. From §1 Read: Resort snow reports; Snow since the lifts closed; The named stakes; While a storm is falling; WeatherBell: how to read it. From §3 Write: Write step 5: Thursdays, the weekly season note.

### Resort snow reports
**Every scan**, built-in browser, `opensnow.com/location/<slug>/snow-report`: Alta, Snowbird, Jackson Hole (`jacksonhole`), Grand Targhee (`grandtarghee`), Steamboat, Winter Park, A-Basin (`arapahoebasin`), Copper, Snowmass, Aspen Highlands (`aspenhighlands`).
- One JS call per page, after it loads: click "Show Snowfall History", then take `main` innerText from "Recent Snow" to "Season Snowfall" (24 h, 5 days, base, % open, report time, per-day reported snow this month).
- Append one row per resort to `live/reported.csv`:
  - `morning` = today (MT).
  - `kind` = `reported` if the page says "Reported at …" this morning, `estimated` if it says "Estimated at …" (OpenSnow's model; never scored).
  - Base, % open and report time as shown; `window` = `report` (the resort's own morning number).
- An earlier morning this month with no row: add it from the history panel with `kind` = `history`.
- To correct a value, append a new row (the last one wins).
- What each resort's number measures (stake, height, hours): `pipeline/obs.json` "reports". When a storm day shows an entry is wrong or still unconfirmed, fix it there.

### Snow since the lifts closed
`snow_since_close`, the last column: the source's own number, blank when it prints none; never subtracted, summed or estimated. Read today for:
- The two Steamboat stakes ([below](#the-named-stakes)).
- `jacksonhole`: the resort's `https://www.jacksonhole.com/mountain-report` (built-in browser), "Snow Totals", check its "Updated" date is today (empty or another day: blank, even if the page shows 0), row OVERNIGHT, Summit value.
- `copper`: `https://www.coppercolorado.com/the-mountain/conditions-weather/snow-report`, tile "Overnight"; if it won't load, the feed's `overnight_amount` (address: `obs.json`). Only if the report's date is today, the row is `reported` and Copper's own "24 Hour" tile (feed: `amount`) equals the `snow_24h` logged; else blank, with a note saying which failed.
- Other resorts: blank, and why (`obs.json` `since_close`).

### The named stakes
Two sites are scored on a stake, not the headline, so log those too, each as its own row, `kind` = `reported`, `window` = `report`. Built-in browser, one JS call each after the page loads; details in `obs.json`.
- **Jackson:** `jacksonhole-rendezvous-bowl` (forecast and score this one) and `jacksonhole-raymer`, from `https://view.btjhwxavyproject.com/` (the avalanche center's 5AM–5AM sheet).
  - Check the "For <date>" line is today, then take the rows `RBowl 9,580` and `Raymer 9,360`: New Snow is cell 13, water 14 (log it as `swe_24h`), density 15: `[...document.querySelectorAll('tr')].map(r=>[...r.querySelectorAll('th,td')].map(c=>c.innerText.trim())).filter(c=>/^(Summit|RBowl|Raymer|Mid Mtn)/.test(c[0]||''))`
  - For the wind check in the open call, from the `Summit 10,450` row: 24 h average wind (cells 6–7, not 4–5, the *current* wind), highest hour (time, speed, direction: cells 9–11) and max gust (cell 12).
  - Past mornings: the page's "Previous" button steps the date back a day.
- **Steamboat:** `steamboat-summit` (forecast and score this one) and `steamboat-mid`, from `https://www.steamboat.com/the-mountain/mountain-report`, the Daily Message ("snow report from 5am"): "At Mid Mountain, we've had N new inches … past 24 hours" and "At the Summit, we've had N new inches … past 24 hours". Check its date is today. The tiles show mid-mountain only.
  - When it also says how much of that fell since close, log each stake's figure as `snow_since_close`; "all since close" means that stake's 24 h figure and "none since close" means 0; any other wording, or none, blank.
- **A page fails** and only an automated station's rolling 24 h is on hand: log that with `window` = `rolling-10am` (shown, not scored).

### While a storm is falling
While a storm with an open `live/` call is falling, and the morning after (Utah or Jackson): OpenSnow `location/<alta|jacksonhole>/weather-stations` page text: new snow in the last 12 h and 12–24 h at the plots the forecasters verify on (Alta-Collins; at Jackson, the mountain stations listed there). Log one line per morning in the open call. It only shows 24 h: don't skip a morning.

### WeatherBell: how to read it
- Page: `https://maps.weatherbell.com/view/meteogram?t=meteogram&p=<product>&pr=<model>&d=<station>`. Load it, then get the chart's URL with page JS: `[...document.images].map(i=>i.src).filter(s=>/meteogram/.test(s))`. Replace the page body with the image in one JS call (`document.body.innerHTML='<img src="…" style="width:100vw">'`), then take one screenshot (~1.5k tokens). Don't open the image URL (it downloads) or screenshot the page around the chart.
- Products: `total_precip_multirun` (Multi-run Total QPF), `indiv_qpf` (Member View & Mean, Total QPF). Models: `ecmwf-ensemble`, `ecmwf-aifs-ensemble`.
- Stations (valley airports are proxies, so read trend, not amount): Alta `ATAU1`; Jackson `KJAC`; Targhee `KDIJ` (Driggs); Winter Park `K0CO` (Berthoud Pass); A-Basin `COET` (Eisenhower Tunnel); Copper `COVP` (Vail Pass); Steamboat `KSBS`; Aspen `KASE`.
- Cap: 6 WeatherBell images per run. Colorado only if Aybars asks.

#### Spot-check
After appending today's `live/reported.csv` rows, run `python3 pipeline/score_forecasts.py --spot-check` (prints today's drawn rows), check each on its second page and append the result to `live/reported_check.csv`; a mismatch also gets an `IMPROVE.md` item that day. Draw, pages and what counts as a mismatch: `pipeline/score_forecasts.py` header, "Decision log".

### Write step 5: Thursdays, the weekly season note
`live/season-*.md`, from reads this scan already made:
- Rewrite **Standing** (base and % open from today's snow-report pages; a cell with no value today keeps its old one and date) and **The bar right now**.
- Add the week's storms with their `live/` file or day; update Chases used, Watching, the "Last updated / Next" line and one Weekly log line.
- Availability lines change only on a newer ruling in `DECISIONS.md`; what you write holds nothing a [public page](../SCAN.md#nothing-personal) can't. One page. Missed on Thursday: the next morning update does it.
