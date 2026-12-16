# Resort-reported snowfall: days of 6 inches or more

**What this is:** for ten resorts (six in Colorado, Jackson Hole, Grand Targhee, Alta, Snowbird), every day from October 2020 to Dec 15 2026 on which the resort's own daily report was 6" or more. These are **resort-reported numbers**, not ours and not measured by us. Read on Dec 15 and 16 2026 from the public snowfall-history calendar on each resort's OpenSnow snow-report page, which says the history is reported by the resort (via SnoCountry) and that OpenSnow does not verify it.

**What this is not:** the full daily record. Days under 6", days with no report, and days the page marks as estimated are left out (Aybars, Dec 15 2026, `DECISIONS.md`). So this file lists big days; it cannot show a forecast bust, and it must not be used alone to score a forecast.

**Which day a number belongs to (checked at Alta, Dec 16):** the calendar files a report under the **morning it was reported**. Alta's resort-reported day D matches the Alta-Collins stake's row D-1 (the 24 h from 04:00 MST on D-1), correlation 0.96 over 1,109 days; against the same date it is 0.40. So a date here is the report morning, and the snow fell in the 24 h before it. Assumed, not checked, for the other nine.

**Checks on the full read behind it:** 510 resort-months read; in the 502 with a page total, the days add up to the page's "Monthly Total Snowfall" exactly (recounted by the coordinator). The values were typed from the page's read-outs, so two days swapped within a month would not show in that check; at Alta the day-by-day match with the stake (median monthly correlation 0.98 over 35 months) says placement is right, with one exception: **February 2021 at Alta disagrees with the stake on Feb 13 to 18** (the interlodge week; resort reporting or a typing slip, not re-read). May 2021 has no data at most resorts. October and November of 2020 and 2021 are thin. Over the days both have, Alta's resort reports total about 7% less than the Collins stake.

| Resort | Days of 6"+ here | Reported days in the full read | Estimated days in the full read (left out) |
|---|---|---|---|
| Alta | 210 | 1155 | 308 |
| Arapahoe Basin | 62 | 1203 | 249 |
| Aspen Highlands | 92 | 837 | 512 |
| Aspen Snowmass | 104 | 938 | 456 |
| Copper Mountain | 68 | 1041 | 315 |
| Grand Targhee | 142 | 839 | 543 |
| Jackson Hole | 185 | 890 | 485 |
| Snowbird | 205 | 1112 | 320 |
| Steamboat | 120 | 907 | 471 |
| Winter Park | 122 | 1193 | 228 |

`resort_days_6in.csv`: resort, date (the report morning), reported_snow_in.
