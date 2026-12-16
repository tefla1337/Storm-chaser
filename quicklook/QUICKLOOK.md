# Exploratory, Dec 15 2026: not findings, not evidence for any rule

A quick look Aybars approved ("worth a quick look", Dec 15 2026) to decide what is worth building properly.
Nothing here may be cited for a playbook rule. Questions behind it: `research/backtest.md`, "The daily range
test (question 2)": on wet-forecast days (Blend p50 at least 0.10") at lead 1, the Colorado and Jackson SNOTEL
gauges were below the Blend's 10th percentile on 21-28% and 21% of days (v4.1, v4.2). One untested
explanation is gauge undercatch in wind.

## Definitions (written Dec 15 2026 before any WTEQ was fetched or any per-site count was made; not changed afterwards)

### Part A: precipitation gauge (PREC) against snow pillow (WTEQ)

- **Data.** AWDB REST API (`https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data`), the same endpoint
  and settings `pipeline/backtest_fetch.py` uses for PREC: `duration=DAILY`, `periodRef=END`,
  `returnFlags=false`, element `WTEQ`, the 11 stations of `pipeline/obs.json`, Oct 25 to May 2 of each
  season 2020-21 to 2025-26 (one request per season). PREC is the stored `backtest/obs/snotel_daily.csv`
  on `research-data`, not refetched. Inches throughout.
- **Daily increments.** Gauge water on date d: `dP = PREC(d) - PREC(d-1)`, exactly as the scorer
  (`backtest_score.snotel_water`: consecutive dates only, small negatives clamped to 0). Pillow change:
  `dS = WTEQ(d) - WTEQ(d-1)`, consecutive dates only, **not clamped** (a negative pillow change is kept, so
  noise and settlement errors cancel in a sum rather than bias it upward).
- **Window.** Primary: Dec 1 to Mar 31 (mid-winter, when melt at 8,000-11,500 ft is smallest). Secondary,
  reported beside it but not used for the judgement: the scorer's ski window, Nov 15 to Apr 15.
- **Accumulation day (A1).** A date d in the window with both dP and dS present, and
  1. `max(dP, dS) >= 0.10"`: either instrument says something fell. Selecting on one instrument alone would
     bias the ratio toward that instrument (selecting on the gauge drops exactly the days the gauge missed);
  2. `WTEQ(d-1) >= 2.0"`: an established pack covers the pillow, so new snow falls on snow and the pillow is
     not bridging or reading a thin, patchy cover;
  3. `dS >= -0.10"`: the day is not a clear melt or pillow-error day (a fall of more than 0.10" in a day
     in mid-winter is melt, rain run-off or a sensor event, not accumulation). This screens on the pillow
     only for losses, which undercatch cannot cause.
  Why these days are fair: in mid-winter on a snow-covered pillow the pillow's gain on a precipitation day is
  close to the water that fell, so gauge against pillow on such days isolates the gauge's catch. Remaining
  biases go both ways and are stated, not corrected: wind can drift snow onto the pillow (pillow reads high,
  looks like undercatch) or scour it (pillow low, hides undercatch); rain on snow is caught by the gauge but
  may drain through the pack (rare in this window at these elevations); pillow temperature drift adds noise
  that a sum over many days averages down.
- **Comparison A1, per station and season:** `G = sum dP`, `S = sum dS` over the accumulation days,
  ratio `R1 = G / S`, and n days.
- **Comparison A2, per station and season (cross-check, no day selection):** gauge water summed Dec 1 to
  Mar 31 against the pillow's net gain over the same span, `WTEQ(Mar 31) - WTEQ(Nov 30)`; ratio `R2`.
  The pillow's net gain loses sublimation, wind scour and any melt, so with a perfect gauge R2 should be at
  or above 1 (about 1.0 to 1.2). R2 below 1 means the pillow ended up with more water than the gauge caught.
  A season is left out of A2 if either end value is missing or more than 10 of its gauge days are missing.
- **What counts as evidence of undercatch (fixed now):** at a station, R1 at or below 0.85 in at least 4 of
  its 6 seasons **and** R2 below 1.0 in at least 4 of 6. "No sign": R1 at or above 0.95 in at least 4 of 6.
  Anything else: "unclear". Even "evidence" here means "consistent with undercatch"; drifting onto the
  pillow would look the same, and this test cannot separate them.
- **Link to the range test:** list the stations and sites by R1 (median of seasons) beside their wet-day
  lead 1 below-p10 rate (v4.1 and v4.2 from Part B) and say in words whether the lowest R1 goes with the
  heaviest low-end misses. No correlation statistic: 8 sites, 11 stations, not independent.

### Part B: per-site breakdown of the range test

- Done by importing `pipeline/blend_score.py` from `main` and calling its own functions (`load_product`,
  `load_obs`, `qmd_rows`, `qmd_site_days`, `inside`, `is_wet`, `qmd_version`), so matching, the wet-day rule
  (p50 at least 0.10"), the version groups (by run date) and the two-gauge mean are the scorer's, not copies.
  Lead 1, SNOTEL calendar-day clock, wet days only. Columns: v4.1, v4.2, held-out 2025-26 (v4.3).
- **Check first:** the pooled Colorado and Jackson lead 1 wet-day cells must equal `blend/score/results/
  q2_range.md` exactly (n and the three percentages). If not, stop.
- **Per site** = per scorer site code (two-gauge sites, A-Basin SCEC2 and Aspen SMASS, use the gauges'
  mean as the scorer does). **Per gauge** for those two sites as a supplement: each gauge alone against
  the same forecast. Every cell gives n; under 20 site-days is marked **thin**.
- Distance and elevation: station coordinates and elevation from AWDB station metadata; the resort
  "upper mountain" point is the site's target in `pipeline/flow.json` (lat, lon, `target_m`); great-circle
  distance computed from those coordinates. Nothing guessed.

### Part C: resort stake history (feasibility only)

Public sources only, one sample page per source at most, numbers and paraphrase only. For each: publisher,
how far back, daily or not, the resort's own stake or a model estimate, how it is read, terms on automated use.

Files here: `wteq_daily.csv` (pulled), `stations.csv` (AWDB station metadata), `part_a.csv`, `part_b.csv`,
`distances.csv`, and `scripts/` (`fetch_wteq.py`, `part_a.py`, `part_b.py`). Rerun:
`fetch_wteq.py <main>/pipeline/obs.json <dir>`; `part_a.py <research-data> wteq_daily.csv stations.csv part_a.csv`;
`part_b.py <main>/pipeline <research-data> part_b.csv`.

## Part A result: gauge against pillow

AWDB answered (one HTTP 500 on the 2024-25 request, which succeeded on retry). Station records: Atwater
starts 2022-08-25 (4 seasons) and Castle Peak 2024-09-18 (2 seasons); the others cover all six.
R1 = gauge / pillow on accumulation days, Dec 1 to Mar 31; cell = R1 (n days). R2 = gauge total / pillow net
gain, Dec 1 to Mar 31. Secondary window (Nov 15 to Apr 15) medians are within 0.03 of the primary ones at every
station (`part_a.csv`).

| station (site) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 | median R1 | R1 <= 0.85 | R2 < 1 | reading (by the fixed rule) |
|---|---|---|---|---|---|---|---|---|---|---|
| Atwater (CLN) | - | - | 0.78 (84) | 0.86 (67) | 0.83 (58) | 0.97 (35) | 0.85 | 2 of 4 | 3 of 4 | unclear (4 seasons only) |
| Snowbird (CLN) | 0.88 (57) | 0.84 (46) | 0.76 (83) | 0.74 (66) | 0.80 (57) | 0.93 (34) | 0.82 | 4 of 6 | 5 of 6 | consistent with undercatch |
| Phillips Bench (JHRV) | 0.96 (66) | 1.02 (48) | 1.00 (78) | 0.98 (66) | 0.99 (62) | 1.07 (56) | 1.00 | 0 of 6 | 2 of 6 | no sign |
| Grand Targhee (GTFM) | 0.75 (73) | 0.69 (61) | 0.62 (86) | 0.69 (79) | 0.73 (74) | 0.81 (23) | 0.71 | 6 of 6 | 5 of 5 | consistent with undercatch |
| Tower (STORM) | 0.88 (69) | 0.97 (60) | 0.90 (89) | 0.84 (74) | 0.95 (78) | 0.98 (69) | 0.92 | 1 of 6 | 4 of 6 | unclear |
| Berthoud Summit (CABTP) | 1.05 (63) | 1.20 (79) | 1.23 (91) | 1.17 (68) | 1.09 (73) | 1.13 (57) | 1.15 | 0 of 6 | 0 of 6 | no sign (gauge above pillow) |
| Grizzly Peak (SCEC2) | 0.90 (58) | 1.03 (50) | 0.91 (65) | 0.90 (52) | 0.90 (57) | 1.01 (43) | 0.90 | 0 of 6 | 5 of 6 | unclear |
| Loveland Basin (SCEC2) | 0.86 (67) | 0.92 (63) | 0.98 (69) | 0.91 (57) | 0.87 (59) | 0.93 (46) | 0.92 | 0 of 6 | 6 of 6 | unclear |
| Copper Mountain (CO070) | 1.25 (55) | 1.05 (58) | 1.00 (59) | 0.99 (58) | 0.89 (49) | 1.05 (47) | 1.03 | 0 of 6 | 4 of 6 | no sign |
| Castle Peak (SMASS) | - | - | - | - | 0.96 (62) | 1.18 (42) | 1.07 | 0 of 2 | 1 of 2 | unclear (2 seasons only) |
| Independence Pass (SMASS) | 0.92 (54) | 1.02 (58) | 0.98 (71) | 0.98 (61) | 0.94 (49) | 1.07 (44) | 0.98 | 0 of 6 | 5 of 6 | no sign |

R2 in 2025-26 runs 1.26 to 2.20 at most stations (pillows ended March far below their mid-winter gain: melt or
loss that season), so R2 says little that season; it was not dropped, it is in `part_a.csv`.

**Against the low-end misses** (Part B, below-p10 share, wet days, lead 1, v4.1 / v4.2 / 2025-26):

| site | gauge(s), median R1 | below p10 (n) |
|---|---|---|
| CO070 Copper | Copper Mountain 1.03 (no sign) | 37% (78) / 39% (46) / 43% (30) |
| SCEC2 A-Basin | Grizzly Peak 0.90, Loveland Basin 0.92 (unclear) | 38% (81) / 17% (46) / 36% (36) |
| SMASS Aspen | Independence Pass 0.98 (no sign); Castle Peak from 2024-25 | 33% (63) / 6% (33) / 7% (30) |
| GTFM Targhee | Grand Targhee 0.71 (consistent) | 29% (93) / 25% (57) / 19% (31) |
| STORM Steamboat | Tower 0.92 (unclear) | 24% (106) / 21% (68) / 18% (49) |
| JHRV Jackson | Phillips Bench 1.00 (no sign) | 13% (92) / 18% (55) / 11% (47) |
| CABTP Winter Park | Berthoud Summit 1.15 (no sign) | 13% (92) / 18% (51) / 26% (38) |
| CLN Alta | Snowbird 0.82 (consistent), Atwater 0.85 (unclear) | 7% (100) / 4% (53) / 11% (44) |

In words: the lowest gauge-to-pillow ratios do **not** line up with the heaviest misses. Copper, the site with
the most misses below p10 in every column, has a gauge that reads at or above its pillow; Snowbird reads low
against its pillow and has among the fewest misses. Grand Targhee is the one site where both point the same
way. As a general explanation of the Colorado result, undercatch (as this test can see it) looks weak; at
Targhee it stays live.

## Part B result: per-site range counts

**Reproduction check: passed.** The script's pooled lead 1 wet-day cells equal `q2_range.md` exactly:
Colorado n=420 below 28% inside 64% above 8%, n=244 21/66/14, n=183 26/62/12; Jackson n=185 21/69/10,
n=112 21/63/15, n=78 14/74/12 (v4.1 / v4.2 / 2025-26); Utah also matches.

Per site (scorer's site-days; cell = below p10 / inside / above p90, %, with n). None is under 20 (thin)
except where stated.

| site (resort) | v4.1 | v4.2 | 2025-26 (held out) |
|---|---|---|---|
| CABTP (Winter Park) | n=92: 13 / 82 / 5 | n=51: 18 / 73 / 10 | n=38: 26 / 71 / 3 |
| SCEC2 (A-Basin, two gauges' mean) | n=81: 38 / 58 / 4 | n=46: 17 / 70 / 13 | n=36: 36 / 64 / 0 |
| CO070 (Copper) | n=78: 37 / 59 / 4 | n=46: 39 / 57 / 4 | n=30: 43 / 53 / 3 |
| SMASS (Aspen, two gauges' mean from 2024-25) | n=63: 33 / 60 / 6 | n=33: 6 / 64 / 30 | n=30: 7 / 57 / 37 |
| STORM (Steamboat) | n=106: 24 / 58 / 18 | n=68: 21 / 65 / 15 | n=49: 18 / 63 / 18 |
| JHRV (Jackson) | n=92: 13 / 75 / 12 | n=55: 18 / 67 / 15 | n=47: 11 / 79 / 11 |
| GTFM (Targhee) | n=93: 29 / 62 / 9 | n=57: 25 / 60 / 16 | n=31: 19 / 68 / 13 |
| CLN (Alta, two gauges' mean) | n=100: 7 / 83 / 10 | n=53: 4 / 89 / 8 | n=44: 11 / 80 / 9 |

Per gauge, the two-gauge sites (each gauge alone against the same forecast):

| gauge | v4.1 | v4.2 | 2025-26 |
|---|---|---|---|
| Grizzly Peak | n=81: 47 / 48 / 5 | n=46: 20 / 63 / 17 | n=36: 47 / 50 / 3 |
| Loveland Basin | n=81: 35 / 62 / 4 | n=46: 26 / 70 / 4 | n=36: 36 / 64 / 0 |
| Independence Pass | n=63: 33 / 60 / 6 | n=33: 30 / 52 / 18 | n=30: 27 / 60 / 13 |
| Castle Peak | n=0 (no record) | n=33: 9 / 61 / 30 | n=30: 3 / 40 / 57 |
| Atwater | n=100: 7 / 80 / 13 | n=53: 4 / 85 / 11 | n=44: 14 / 80 / 7 |
| Snowbird | n=100: 8 / 87 / 5 | n=53: 11 / 87 / 2 | n=44: 9 / 84 / 7 |

Note on SMASS: the site's observation changes under the columns (Independence Pass alone in v4.1; the mean
with Castle Peak once Castle Peak starts in 2024-09), so the drop in SMASS's below-p10 share from v4.1 to v4.2
is the gauge mix, not the Blend: Independence Pass alone stays at 27-33%.

Where the gauges sit (AWDB station metadata, `stations.csv`; target = the site's point in
`pipeline/flow.json`, which is the project's forecast point, not necessarily the resort's summit; Blend grid
point from `blend/README.md`; great-circle distances computed; `distances.csv`):

| gauge | lat, lon | elev ft | site target (flow.json) | target ft | gauge minus target ft | km to target | km to Blend grid point |
|---|---|---|---|---|---|---|---|
| Atwater | 40.5912, -111.6378 | 8,750 | Alta-Collins | 9,485 | -735 | 1.6 | 1.6 |
| Snowbird | 40.5691, -111.6585 | 9,170 | Alta-Collins | 9,485 | -315 | 1.9 | 1.9 |
| Phillips Bench | 43.5169, -110.9126 | 8,170 | JHMR Rendezvous Bowl | 10,246 | -2,076 | 9.3 | 8.9 |
| Grand Targhee | 43.7793, -110.9278 | 9,260 | Freds Mt | 9,790 | -530 | 1.0 | 2.4 |
| Tower | 40.5374, -106.6766 | 10,610 | Storm Peak Lab | 10,446 | +164 | 10.8 | 10.2 |
| Berthoud Summit | 39.8036, -105.7779 | 11,300 | Berthoud Pass (for Winter Park) | 11,316 | -16 | 0.6 | 1.4 |
| Grizzly Peak | 39.6465, -105.8694 | 11,110 | E Eisenhower Tunnel (for A-Basin) | 11,791 | -681 | 5.1 | 4.2 |
| Loveland Basin | 39.6743, -105.9026 | 11,410 | E Eisenhower Tunnel (for A-Basin) | 11,791 | -381 | 0.9 | 0.1 |
| Copper Mountain | 39.4892, -106.1715 | 10,500 | Vail Pass (for Copper) | 10,607 | -107 | 6.0 | 4.6 |
| Castle Peak | 39.0007, -106.8391 | 11,510 | Snowmass Cirque | 9,711 | +1,799 | 23.1 | 22.3 |
| Independence Pass | 39.0754, -106.6115 | 10,570 | Snowmass Cirque | 9,711 | +859 | 31.9 | 30.9 |

Resort summit elevations are not in the repo's site metadata for most of these, so the gauge is compared with
the target point, not with a typed-in summit. The Copper gauge is 4.6 km from the Blend grid point it is
scored against (which sits near Vail Pass), so "the gauge and the Blend point are different places" is a
competing explanation at Copper that this look did not test.

## Part C result: does daily resort-reported snowfall history exist publicly?

| source | publisher | daily? | how far back | stake or model | how to read it | automated use |
|---|---|---|---|---|---|---|
| OnTheSnow "historical snowfall" pages (Winter Park, Copper, A-Basin, Steamboat, Aspen Snowmass) | Mountain News LLC | **No**: monthly averages and season totals (with a count of snowfall days) only; the `?y=` season parameter showed the same layout | season totals 2012-13 on | built from resort reports (the terms say resorts publish their own reports); not stated per page | HTML page per resort | terms: strictly personal use; other reproduction and commercial use need written permission. No mention of robots |
| OnTheSnow partner API (snowreport and snowfall) | Mountain News | yes | **last 7 days only** | resort reports | API with `x-api-key`; how to get a key not stated | partner key |
| SnowStash "snowfall history" (A-Basin; pages exist for Winter Park, Steamboat, Aspen Highlands) | SnowStash | daily reports, but **only since May 2025** at A-Basin (about 1.5 seasons) | 2024-25 on | source not stated | HTML page, per-day view | "all rights reserved"; nothing on automation seen |
| snow-forecast.com "history" | Snow-Forecast | **No**: week-of-year averages | 2007 on (inconsistent on the page) | **model** (nowcast / model averages) | HTML; past-weather hindcast is a paid feature | not checked |
| Aspen Snowmass weather station data (`weather.aspensnowmass.com`) | Aspen Skiing Company | hourly automated height of new snow at Snowmass (Timberline, Mid Alt), plus water, wind | **rolling ~2 days**, no archive link | resort's own automated sensors (raw, unverified per the page) | HTML summary per mountain | none stated |
| Steamboat Ski Resort Snow Data (NSF NCAR EOL, DOI 10.26023/R7A0-6Y6B-QQ13) | EOL, author A. G. Hallar | daily snowfall and base, mid-mountain and summit | **one season, Oct 2024 to May 2025** | resort data (per the description) | XLS, **password required** (not tried) | none listed |
| Internet Archive snapshots of resort report pages | Internet Archive | would be daily only where snapshots exist | unknown | resort's own report | Wayback CDX API | not reachable from this shell (no response) |
| OpenSnow per-resort history | OpenSnow | yes (per Aybars) | unknown | resort reports | behind Aybars's login | **not checked, by instruction** |

Not found: any public, multi-season, daily record of the resort's own stake for Winter Park, Copper or
A-Basin, and none found for Steamboat or Aspen beyond the one-season, password-protected Steamboat set.
The resorts' own sites were not searched page by page.
The project's own `live/reported.csv` (scan, from Dec 2026) is the only daily stake record for these
resorts that this repo will have, and it starts this season.

## What this is not

- Not findings, and not evidence for any rule. No chance tests: each number has its n, nothing more.
- Pooling and windows were fixed above before computing; nothing was regrouped after seeing results. The
  verdict rule in Part A was written before any WTEQ was read.
- Days are correlated (storms last several days, and the same storm hits neighbouring sites), and sites are
  correlated (A-Basin, Copper and Winter Park see the same storms), so the effective n is far below the
  printed n. Eight sites cannot carry a correlation, and none is computed.
- The pillow is not truth: drifting onto it reads as undercatch, scour off it hides undercatch, and the
  ratio on accumulation days is not the ratio on the windy, wet-forecast days the range test scores.
  A gauge-pillow ratio near 1 does not rule out undercatch in the specific windy storms.
- Part B speaks for the Blend percentile product at lead 1 only, versions v4.1, v4.2 and v4.3; not v5.x.
