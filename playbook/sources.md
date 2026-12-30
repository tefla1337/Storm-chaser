# Sources

## Expert writing (read every run)
| Source | Covers | Access | Notes |
|---|---|---|---|
| Wasatch Weather Weenies — Jim Steenburgh | Wasatch | Public: wasatchweatherweenies.blogspot.com | Academic, strongest on model limits. Not daily. |
| OpenSnow Utah Daily Snow — Evan Thayer | Utah | Subscriber: opensnow.com/dailysnow/utah | Daily in season. Uses OpenSnow PEAKS models + NBM. |
| OpenSnow Jackson Hole–Targhee Daily Snow — Alan Smith | Tetons | Subscriber: opensnow.com/dailysnow/jacksonhole | Daily. Posts measured recaps (SLR, density, peak gusts) — great for verification. |
| OpenSnow Winter Park / Colorado Daily Snow — Joel Gratz | Winter Park, I-70, Colorado | Subscriber: opensnow.com/dailysnow/winterpark (also `colorado`, `i70`) | Daily in season. Mid-mountain stake totals; strong on day-by-day timing. |
| OpenSnow Aspen Snowmass / I-70 Daily Snow — Sam Collentine | Aspen, Snowmass, I-70 resorts | Subscriber: opensnow.com/dailysnow/aspensnowmass, `i70` | Daily in season. Resort-by-resort placement; names finale days. |
| NWS Area Forecast Discussions (AFDs) | All | Public, archived (see below) | Issued about twice a day, so they show how a call evolves. Forecasters often say which models they trust or discount. Public domain: short verbatim quotes are fine in cases. |
| Seth's Weather Report — Seth Linden (with Chris Horner) | Colorado | Facebook group; Aybars reads it | Local meteorologist Aybars weighs heavily for Colorado; Chris adds local-knowledge commentary models can't give. Not automated yet. Files: `forecasters/seth-linden.md`, `forecasters/chris-horner.md`. |
| WPC Extended Forecast Discussion (`PMDEPD`) and CPC 6–10/8–14 day discussion (`PMDMRD`) | CONUS pattern | Public, IEM archive (same URL pattern, `pil=PMDEPD` / `pil=PMDMRD`) | Big picture for days 3–14: ridge/trough, storm track, pattern changes. |
| Avalanche centers | All | Public: UAC, Bridger-Teton, CAIC, Taos Avalanche Center | Danger level + wind slab info feed the "too big" and "wind board" checks. |

Every post the scan reads is archived in `live/experts.csv` (summary, numbers, link); what it records and what the public repo may hold of each source: `pipeline/SCAN.md`, "Expert log".

### NWS offices by site
| Office (AFD id) | Covers |
|---|---|
| Salt Lake City (AFDSLC) | Alta, Snowbird, Big Cottonwood |
| Riverton (AFDRIW) | JHMR, Targhee, Teton Pass |
| Pocatello (AFDPIH) | Victor / Driggs (lodging, west side of the Tetons) |
| Boulder (AFDBOU) | Winter Park, Copper, A-Basin, I-70 / Berthoud Pass |
| Grand Junction (AFDGJT) | Aspen, Steamboat |
| Albuquerque (AFDABQ) | Taos |
| Cheyenne (AFDCYS) | I-80 Laramie–Rawlins (route to Utah / Jackson) |

**Archive (Iowa Environmental Mesonet), plain text by office and date:**
`https://mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?pil=AFDSLC&sdate=2025-12-16&edate=2025-12-17&fmt=text&limit=10`
Latest only: `...retrieve.py?pil=AFDSLC&limit=1&fmt=text`. Reachable from cloud sessions (allowed
sites, Dec 11).

OpenSnow post URLs follow `opensnow.com/dailysnow/<region>/post/<ID>`; IDs are per-region, and each
post links to the previous one. A web search finds older posts by date. Read through the user's
own signed-in account at a modest pace; store rules and short notes, not copies of posts.

## Model and guidance data
| Source | What | Access |
|---|---|---|
| U of Utah Weather Center (weather.utah.edu) | Utah Snow Ensemble (downscaled), HRRR-snow, RRFS snow ensemble, Little Cottonwood text forecasts, lake-effect guidance | Public |
| Jim Steenburgh's Utah Snow Ensemble explainer | How the ensemble is built and how to read plumes, violins and min/max maps: wasatchweatherweenies.blogspot.com/2024/09/the-utah-snow-ensemble.html (summary in `model-trust.md`) | Public |
| Open-Meteo ensemble API | ECMWF IFS ENS (51), ECMWF AIFS ENS (51), GFS ensemble (31), AI GFS ensemble (31), Google WeatherNext 2 (64): snowfall, freezing level, winds | Free, non-commercial. Reachable from cloud sessions since Dec 11; lane B (Action) reduces it. |
| WeatherBell | Maps, meteograms (multi-run and member QPF) | Subscriber, no API. Built-in browser when a storm is on the radar; codes in `pipeline/SCAN.md`. |
| National Blend (NBM) | Hourly blend at each site | Open-Meteo `ncep_nbm_conus`, `flow` branch `latest/nbm.md`. |
| NWS point forecast | Each office's issued grid and text periods at each site | api.weather.gov via the flow Action, `flow` branch `latest/nws.md`. How chats read it: `method.md`, "Live questions". |
| Alta-Collins and other resort stations | New snow last 12 h / 12–24 h | OpenSnow `location/<slug>/weather-stations` (built-in browser). Synoptic API: paid or .edu only (Dec 11). |

## Research and tools we go by (first review Dec 30 2026)
Paraphrased, never copied. "Ours" says whether we tested it. New ones: `research/new_finds.py`, monthly (`TODO.md`).
| Finding | Source | Ours |
|---|---|---|
| HRRR's first hours hold far too little water in Colorado's mountains (0 to 1 h strung together about 60% low); hours 5 to 12 are 25 to 30% low | Bytheway and others 2024, doi 10.1175/jhm-d-23-0158.1 | True at our gauges, smaller: `research/backtest.md`, "HRRR's first hours at our mountains". Filling them in did nothing for the 4 am alarm ("Would the 4 am alarm have pointed at more surprises") |
| At Collins over four winters HRRR held 29% too little water, GFS 33%; usual snow ratios hide it by being too fluffy | Pletcher and others 2024, doi 10.1175/waf-d-23-0176.1 | Agrees with our Alta water factors |
| Little Cottonwood's biggest 12 h snowfalls come most often on west-northwest flow, the wettest on south-southwest or north-northwest, though both come on many; a moisture plume is a weak guide there | Wasserstein and Steenburgh 2024, doi 10.1175/mwr-d-23-0206.1 | Not tested |
| Snow behind a front in the Wasatch is shallow (tops about 1,260 m above ground) and often grows near the ground, where radar probably sees little | Mountain and valley profiling radars, 2026, doi 10.1175/mwr-d-25-0305.1 (summary read) | Fits radar adding nothing to the alarm (`research/PLAN.md` §81) |
| HRRR in Colorado and Wyoming: light winds too strong, strong winds too weak, worst in the lee of high mountains | 2024, doi 10.1175/waf-d-23-0036.1 (summary read) | Our own summit factors: `research/PLAN.md` §53 and §55 |
| Formulas for new snow density from weather at the snow's surface (eight compared) did poorly at Alta, 16 storms | Morrison and others, ISSW 2026 P4.1 | Ours uses the air above |
| Jackson, 42 winters, three plots: new snow is denser with warmth and, less, with wind; at mid-mountain temperature explains 18% of it | Wright and others, ISSW 2016 P4.05 | Not tested (`TODO.md`) |
| Jackson: loose snow turns to slab somewhere from 5 to 10 m/s average summit wind; hard slab with humidity over about 90%. Ten storms | Wright and Comey, ISSW 2018 P10.27 | Not tested |
| Steamboat's top 5% snow days since 1979: -3 to 10 °F, northwest wind up to about 20 mph | Storm Peak Laboratory, news reports only (Steamboat Pilot, 2025) | Our cold-night line leans the same way (`research/PLAN.md` §87) |
| Vernier: an open AI model that sharpens HRRR's wind and temperature to 100 m; by its makers, strong winds still read low | arXiv 2611.39922; huggingface.co/allenai/vernier | No better for wind on top; about half a degree closer on temperature (`research/backtest.md`, "Does Vernier's 100 m wind and temperature beat ours?") |

**Weather Service mountain odds** (experimental): two 12 h periods at named peaks, water and snow at 5, 25, 75 and 95%, hourly ratio and wind. `https://www.weather.gov/source/<office>/snow/js/<place>.json`, offices `slc` (`alta`), `riw` (`Rendezvous_Mountain`), `bou` (`Mt_Werner`, `Berthoud_Pass`, `Loveland_Pass`, `Vail_Pass`, `Snowmass`);
readable from the cloud with a browser's name, Dec 30. The spread is WPC's 61-member ensemble moved to fit the office's own number. Saved since Dec 30 2026 (`pipeline/nws_odds_save.py`), not graded.
The same offices' written forecasts at those peaks (products AVGBOU, AVGRIW, AVGSLC) are archived back to 2020 and 2021: `research/nws_peak_text.py`, tables on `research-data` `nws-peaks/`. Not graded.

## Verification data
| Source | What |
|---|---|
| Alta-Collins (MesoWest / Utah Avalanche Center) | Upper Little Cottonwood snowfall and SWE |
| SNOTEL | Snow depth / SWE / new water at 11 stations near the targets: `obs` branch, `latest/obs.md` (stations in `pipeline/obs.json`) |
| Resort snow reports | Reported 24h / storm totals |
| Forecaster recaps | Alan Smith posts measured totals, SLR, density and peak gusts after storms |

## Tool notes

### CAIC WRF point forecasts (from Aybars, Dec 11 2026)
- Plain text, hourly, 2 km WRF: `https://looper.avalanche.state.co.us/weather/ptfcst/wrfhr/current/<SITE>.txt`.
  Sites so far: STEAMBOAT, FWAB (A-Basin), COPPERMTN, WINTERPARK, AHIGHLANDS (Aspen Highlands).
  The folder isn't browsable, so new site names come from CAIC's pages.
- Columns: temp, dewpoint, RH, wind dir/speed and gust (at the model surface), ceiling, visibility,
  weather, precip, snow, wet-bulb; header gives the model elevation (Steamboat 9,593 ft); a summary
  block gives totals. 84 h long (12z run of Dec 27 2026, all five pages, stamped 1:26 pm MST). Biases unknown.
- **Automated reads:** the center's terms bar robots and data mining (avalanche.state.co.us/terms-use, read Dec 27 2026).
  Aybars has its spoken permission for light use, its station feed included; no high-volume pulls (`DECISIONS.md`, Dec 27).
  Saved each run since Dec 27 (`pipeline/README.md`). The updates read it and comment on it, but it is ungraded, so it moves no number yet; what we expect of it: `research/PLAN.md` §72.
- **What its own modeler has published** (John Snook; ISSW 2016 paper O15.01, 11 snowy mornings of 2016; ISSW 2023 O4.03): snow low on
  mornings of 4"+, by about 1" a day ahead and over 4" three days ahead (on all 11, even at a day ahead and 2" low at three); better than its older 4 km version where small terrain matters
  and in ridge wind; snow made from water at 15:1 at most; snowpacks built on it deeper than measured. It may have changed since.
- Also: CAIC's text weather discussion (avalanche.state.co.us/weather; thin unless a big storm) and
  its station map, which includes ski-area stations.

### Open-Meteo ensemble API (tested Dec 11 2026)
- Has AIFS ENS (`ecmwf_aifs025_ensemble`) and IFS ENS (`ecmwf_ifs025`), 51 members each, with
  per-member precipitation, snowfall, and 700 hPa temperature, wind speed and direction.
  Freezing level came back empty for both. A raw 3-day pull for one site is ~290k characters, so
  the pipeline must reduce it to percentiles before Claude reads it.
- Raw ~25 km grid: use it for flow direction, 700 hPa wind and temperature, timing and agreement,
  not mountain totals (see model-trust "To track"). The grid smooths the terrain: at Berthoud Pass,
  Eisenhower Tunnel and Vail Pass the model's ground is ~3,100–3,330 m, above 700 hPa (~3,000 m)
  on most days, so those 700 hPa values are extrapolated; at Jackson and Steamboat 700 hPa is real
  but ~100–200 m below the summit (checked Dec 13 2026, audit F-01; `flow.json` terrain).
- Run time: `ensemble-api.open-meteo.com/data/<model id>/static/meta.json` (`last_run_initialisation_time`).
  Ready ~8.5–9 h after run time. 06z/18z IFS ENS runs are ~6 days long and Open-Meteo pads the rest
  with the older run, so use 00z/12z for anything past day 6. Lane B (`flow` branch) does this.

### Utah Snow Ensemble (weather.utah.edu)
- Cloud sessions fetch it with `pipeline/utah_get.sh <url> [out]` (certificate fix for this host only).
  Text forecast for Little Cottonwood: `/text/ensgefsdslccforecast.html`.
From Jim Steenburgh's explainer (wasatchweatherweenies.blogspot.com/2024/09/the-utah-snow-ensemble.html).
`[expert: Jim Steenburgh, 2024-09]`
- 82 members (51 ECMWF ENS + 31 GEFS), 10 days, 6-hourly. Precipitation downscaled from 0.25° to
  800 m using climatological precipitation–elevation relationships, so it misses events where
  orographic enhancement departs strongly from climatology.
- SLR from a regression on temperature and wind profiles where model terrain is above the 0.5°C
  wet-bulb level; below it SLR ramps to 0 over 200 m (0 means "would be rain"). Error sources:
  warm noses, near-isothermal layers, graupel. No freezing rain or sleet.
- Snow is summed in 6-hour boards, so totals run above depth change (settlement).
- Plumes: compare the wet-bulb 0.5°C violin with the *model* elevation in the plume header. Short
  violin = agreement; tall and sparse = wide range; two clusters = two distinct outcomes.
  Red bar = median, thick black = middle 50%, thin red = middle 90%, whiskers = min/max.
- Min/max maps mix members point by point; not a plausible area-wide scenario, and not for hype.
  The control member shows one physically consistent run.
- Before trusting a snow total, check that the SLR and wet-bulb distributions agree.
- Alta-Collins plume URL (from Aybars, Dec 11 2026; the site was rebuilt in fall 2026, so old
  bookmarks may fail): `https://weather.utah.edu/index.php?runcode=YYYYMMDDHH&t=ensgefsds&d=PL&r=CLN`.
  `runcode` is the run (e.g. 2026121100 = 00z Dec 11), so the address changes every run.
  The built-in browser failed to load it on Dec 11 while Aybars's own browser and Claude in Chrome could.
- The plume itself is one PNG: `https://weather.utah.edu/YYYYMMDD/images/models/ensgefsds/ENSGEFSDSPL_<CODE>YYYYMMDDHHF240.png`.
  Only 00z runs showed up on Dec 11 (12z Dec 10 was "product not available"). RRFS plumes: `t=rrfsqsf`.
- Plume codes (`r=`): Alta-Collins CLN; Storm Peak Lab STORM; Steamboat Springs KSBS; Berthoud Pass
  CABTP; E Eisenhower Tunnel SCEC2; Keystone Summit KEYSS; Vail Pass CO070; Snowmass Cirque SMASS;
  Aspen Resort Summit CAAXT; JHMR-Rendezvous Bowl JHRV; Freds Mt (Targhee) GTFM; Silver Lake
  Brighton PKCU1. Check the model elevation in each plume header against the resort's.
