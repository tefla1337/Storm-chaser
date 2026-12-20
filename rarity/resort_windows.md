# Resort-snow rarity in fixed windows

Definition: `pipeline/RARITY.md` §5, "Changed again: fixed windows" (Dec 20 2026), with the report-morning, gap, season, percentile and label rules of "Fixed before the first run". Windows of 3, 5 and 7 calendar days; a window with any gap morning is skipped; one window per storm (biggest first; a window is kept only if its end date is at least 2W-1 days from every bigger kept one). Ranked set: kept windows of 6.0" or more whose first day falls Nov 15 – Apr 15, complete seasons pooled. Aggregates only: no daily rows and no window's dates. Each cut and season median below is one window's total (a median over an even number of seasons is the mean of two), with no date or other detail; on a small set the very-rare cut is often the resort's largest window on record.

Run date: 2026-12-20  
Inputs: resort_daily_snow.csv, resort_daily_snow_wy_ut.csv

## Alta

### 3-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable, very rare.

#### 3-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 93; windows skipped for gaps: 18 of 913 starting Nov 15 – Apr 15
- Notable (p75) cut: 30.0"; windows at or above: 25
- Rare (p90) cut: 41.0"; windows at or above: 10
- Very rare (p97) cut: 52.0"; windows at or above: 3
- The very-rare tier rests on 3 windows.
- Season check (6 seasons with 3+ ranked windows): median best 50.5", median third-best 30.5"

#### 3-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 81; windows skipped for gaps: 15 of 761 starting Nov 15 – Apr 15
- Notable (p75) cut: 31.0"; windows at or above: 19
- Rare (p90) cut: 41.0"; windows at or above: 9
- Very rare (p97) cut: 59.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 52.0", median third-best 31.0"

### 5-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable, rare.

#### 5-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 64; windows skipped for gaps: 26 of 912 starting Nov 15 – Apr 15
- Notable (p75) cut: 43.0"; windows at or above: 17
- Rare (p90) cut: 55.0"; windows at or above: 6
- Very rare (p97) cut: 74.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 61.5", median third-best 42.5"

#### 5-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 55; windows skipped for gaps: 21 of 760 starting Nov 15 – Apr 15
- Notable (p75) cut: 47.0"; windows at or above: 13
- Rare (p90) cut: 53.0"; windows at or above: 6
- Very rare (p97) cut: 74.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 68.0", median third-best 43.0"

### 7-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable.

#### 7-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 49; windows skipped for gaps: 34 of 908 starting Nov 15 – Apr 15
- Notable (p75) cut: 57.0"; windows at or above: 12
- Rare (p90) cut: 75.0"; windows at or above: 4
- Very rare (p97) cut: 98.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 70.5", median third-best 44.5"

#### 7-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 41; windows skipped for gaps: 27 of 756 starting Nov 15 – Apr 15
- Notable (p75) cut: 61.0"; windows at or above: 11
- Rare (p90) cut: 75.0"; windows at or above: 4
- Very rare (p97) cut: 98.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 76.0", median third-best 46.0"

## Arapahoe Basin

### 3-day windows

#### 3-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 60; windows skipped for gaps: 184 of 913 starting Nov 15 – Apr 15
- Notable (p75) cut: 12.0"; windows at or above: 16
- Rare (p90) cut: 18.0"; windows at or above: 6
- Very rare (p97) cut: 23.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 18.5", median third-best 12.5"

#### 3-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 51; windows skipped for gaps: 183 of 761 starting Nov 15 – Apr 15
- Notable (p75) cut: 12.0"; windows at or above: 14
- Rare (p90) cut: 18.0"; windows at or above: 5
- Very rare (p97) cut: 23.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 19.0", median third-best 14.0"

### 5-day windows

#### 5-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 43; windows skipped for gaps: 275 of 913 starting Nov 15 – Apr 15
- Notable (p75) cut: 18.0"; windows at or above: 9
- Rare (p90) cut: 23.0"; windows at or above: 4
- Very rare (p97) cut: 34.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 20.5", median third-best 11.5"

#### 5-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 35; windows skipped for gaps: 274 of 761 starting Nov 15 – Apr 15
- Notable (p75) cut: 18.0"; windows at or above: 8
- Rare (p90) cut: 23.0"; windows at or above: 4
- Very rare (p97) cut: 34.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 21.0", median third-best 11.0"

### 7-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** rare.

#### 7-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 33; windows skipped for gaps: 339 of 913 starting Nov 15 – Apr 15
- Notable (p75) cut: 21.0"; windows at or above: 8
- Rare (p90) cut: 26.0"; windows at or above: 4
- Very rare (p97) cut: 43.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 22.0", median third-best 15.0"
- Left out of the season check (fewer than 3 ranked windows): 2023–24

#### 7-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 26; windows skipped for gaps: 336 of 761 starting Nov 15 – Apr 15
- Notable (p75) cut: 21.0"; windows at or above: 7
- Rare (p90) cut: 28.0"; windows at or above: 2
- Very rare (p97) cut: 43.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (4 seasons with 3+ ranked windows): median best 23.5", median third-best 13.0"
- Left out of the season check (fewer than 3 ranked windows): 2023–24

## Aspen Highlands

### 3-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** rare.

#### 3-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 73; windows skipped for gaps: 160 of 878 starting Nov 15 – Apr 15
- Notable (p75) cut: 16.0"; windows at or above: 18
- Rare (p90) cut: 23.0"; windows at or above: 7
- Very rare (p97) cut: 29.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 24.0", median third-best 17.5"

#### 3-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 64; windows skipped for gaps: 135 of 729 starting Nov 15 – Apr 15
- Notable (p75) cut: 16.0"; windows at or above: 17
- Rare (p90) cut: 24.0"; windows at or above: 6
- Very rare (p97) cut: 29.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 25.0", median third-best 18.0"

### 5-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** very rare.

#### 5-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 53; windows skipped for gaps: 182 of 870 starting Nov 15 – Apr 15
- Notable (p75) cut: 23.0"; windows at or above: 13
- Rare (p90) cut: 29.0"; windows at or above: 5
- Very rare (p97) cut: 38.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 32.5", median third-best 23.5"

#### 5-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 47; windows skipped for gaps: 157 of 723 starting Nov 15 – Apr 15
- Notable (p75) cut: 23.0"; windows at or above: 12
- Rare (p90) cut: 29.0"; windows at or above: 5
- Very rare (p97) cut: 52.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 33.0", median third-best 24.0"

### 7-day windows

#### 7-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 41; windows skipped for gaps: 202 of 862 starting Nov 15 – Apr 15
- Notable (p75) cut: 29.0"; windows at or above: 10
- Rare (p90) cut: 36.0"; windows at or above: 4
- Very rare (p97) cut: 64.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 40.0", median third-best 27.0"

#### 7-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 36; windows skipped for gaps: 177 of 717 starting Nov 15 – Apr 15
- Notable (p75) cut: 29.0"; windows at or above: 10
- Rare (p90) cut: 36.0"; windows at or above: 4
- Very rare (p97) cut: 64.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 44.0", median third-best 27.0"

## Aspen Snowmass

### 3-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** rare, very rare.

#### 3-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 86; windows skipped for gaps: 77 of 909 starting Nov 15 – Apr 15
- Notable (p75) cut: 18.0"; windows at or above: 21
- Rare (p90) cut: 22.0"; windows at or above: 9
- Very rare (p97) cut: 27.0"; windows at or above: 3
- The very-rare tier rests on 3 windows.
- Season check (6 seasons with 3+ ranked windows): median best 26.0", median third-best 19.0"

#### 3-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 75; windows skipped for gaps: 64 of 760 starting Nov 15 – Apr 15
- Notable (p75) cut: 18.0"; windows at or above: 19
- Rare (p90) cut: 23.0"; windows at or above: 8
- Very rare (p97) cut: 33.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 27.0", median third-best 19.0"

### 5-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable.

#### 5-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 65; windows skipped for gaps: 96 of 903 starting Nov 15 – Apr 15
- Notable (p75) cut: 23.0"; windows at or above: 17
- Rare (p90) cut: 28.0"; windows at or above: 6
- Very rare (p97) cut: 39.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 31.5", median third-best 22.0"

#### 5-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 56; windows skipped for gaps: 81 of 756 starting Nov 15 – Apr 15
- Notable (p75) cut: 25.0"; windows at or above: 14
- Rare (p90) cut: 28.0"; windows at or above: 5
- Very rare (p97) cut: 39.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 35.0", median third-best 22.0"

### 7-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** rare, very rare.

#### 7-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 51; windows skipped for gaps: 116 of 897 starting Nov 15 – Apr 15
- Notable (p75) cut: 28.0"; windows at or above: 13
- Rare (p90) cut: 37.0"; windows at or above: 5
- Very rare (p97) cut: 43.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 37.0", median third-best 27.0"

#### 7-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 44; windows skipped for gaps: 99 of 752 starting Nov 15 – Apr 15
- Notable (p75) cut: 29.0"; windows at or above: 11
- Rare (p90) cut: 38.0"; windows at or above: 4
- Very rare (p97) cut: 49.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 39.0", median third-best 27.0"

## Copper Mountain

### 3-day windows

#### 3-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 71; windows skipped for gaps: 131 of 913 starting Nov 15 – Apr 15
- Notable (p75) cut: 14.0"; windows at or above: 17
- Rare (p90) cut: 20.0"; windows at or above: 7
- Very rare (p97) cut: 28.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 22.5", median third-best 13.5"

#### 3-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 59; windows skipped for gaps: 131 of 761 starting Nov 15 – Apr 15
- Notable (p75) cut: 14.0"; windows at or above: 16
- Rare (p90) cut: 20.0"; windows at or above: 6
- Very rare (p97) cut: 28.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 23.0", median third-best 14.0"

### 5-day windows

#### 5-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 54; windows skipped for gaps: 164 of 913 starting Nov 15 – Apr 15
- Notable (p75) cut: 18.0"; windows at or above: 13
- Rare (p90) cut: 27.0"; windows at or above: 5
- Very rare (p97) cut: 39.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 29.0", median third-best 16.0"

#### 5-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 45; windows skipped for gaps: 164 of 761 starting Nov 15 – Apr 15
- Notable (p75) cut: 18.0"; windows at or above: 12
- Rare (p90) cut: 27.0"; windows at or above: 5
- Very rare (p97) cut: 39.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 32.0", median third-best 18.0"

### 7-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable.

#### 7-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 44; windows skipped for gaps: 189 of 913 starting Nov 15 – Apr 15
- Notable (p75) cut: 22.0"; windows at or above: 11
- Rare (p90) cut: 35.0"; windows at or above: 4
- Very rare (p97) cut: 45.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 32.5", median third-best 18.0"

#### 7-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 36; windows skipped for gaps: 189 of 761 starting Nov 15 – Apr 15
- Notable (p75) cut: 23.0"; windows at or above: 9
- Rare (p90) cut: 35.0"; windows at or above: 4
- Very rare (p97) cut: 45.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 35.0", median third-best 21.0"

## Grand Targhee

### 3-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** rare.

#### 3-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 78; windows skipped for gaps: 266 of 899 starting Nov 15 – Apr 15
- Notable (p75) cut: 23.0"; windows at or above: 20
- Rare (p90) cut: 31.0"; windows at or above: 8
- Very rare (p97) cut: 40.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 33.5", median third-best 24.0"

#### 3-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 66; windows skipped for gaps: 256 of 747 starting Nov 15 – Apr 15
- Notable (p75) cut: 23.0"; windows at or above: 18
- Rare (p90) cut: 32.0"; windows at or above: 7
- Very rare (p97) cut: 40.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 34.0", median third-best 25.0"

### 5-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable, rare, very rare.

#### 5-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 50; windows skipped for gaps: 325 of 893 starting Nov 15 – Apr 15
- Notable (p75) cut: 30.0"; windows at or above: 13
- Rare (p90) cut: 43.0"; windows at or above: 6
- Very rare (p97) cut: 52.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 45.5", median third-best 27.5"

#### 5-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 40; windows skipped for gaps: 313 of 741 starting Nov 15 – Apr 15
- Notable (p75) cut: 39.0"; windows at or above: 10
- Rare (p90) cut: 44.0"; windows at or above: 4
- Very rare (p97) cut: 53.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 47.0", median third-best 30.0"

### 7-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable.

#### 7-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 40; windows skipped for gaps: 347 of 884 starting Nov 15 – Apr 15
- Notable (p75) cut: 40.0"; windows at or above: 10
- Rare (p90) cut: 56.0"; windows at or above: 4
- Very rare (p97) cut: 62.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (4 seasons with 3+ ranked windows): median best 56.0", median third-best 31.5"
- Left out of the season check (fewer than 3 ranked windows): 2022–23, 2023–24

#### 7-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 31; windows skipped for gaps: 334 of 734 starting Nov 15 – Apr 15
- Notable (p75) cut: 46.0"; windows at or above: 8
- Rare (p90) cut: 56.0"; windows at or above: 4
- Very rare (p97) cut: 62.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (3 seasons with 3+ ranked windows): median best 56.0", median third-best 37.0"
- Left out of the season check (fewer than 3 ranked windows): 2022–23, 2023–24

## Jackson Hole

### 3-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable, rare, very rare.

#### 3-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 89; windows skipped for gaps: 77 of 880 starting Nov 15 – Apr 15
- Notable (p75) cut: 26.0"; windows at or above: 23
- Rare (p90) cut: 35.0"; windows at or above: 9
- Very rare (p97) cut: 48.0"; windows at or above: 3
- The very-rare tier rests on 3 windows.
- Season check (6 seasons with 3+ ranked windows): median best 47.5", median third-best 31.0"

#### 3-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 76; windows skipped for gaps: 64 of 733 starting Nov 15 – Apr 15
- Notable (p75) cut: 28.0"; windows at or above: 19
- Rare (p90) cut: 36.0"; windows at or above: 7
- Very rare (p97) cut: 49.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 48.0", median third-best 32.0"

### 5-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable, rare.

#### 5-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 59; windows skipped for gaps: 83 of 868 starting Nov 15 – Apr 15
- Notable (p75) cut: 41.0"; windows at or above: 14
- Rare (p90) cut: 50.0"; windows at or above: 6
- Very rare (p97) cut: 67.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 63.5", median third-best 37.0"

#### 5-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 51; windows skipped for gaps: 70 of 723 starting Nov 15 – Apr 15
- Notable (p75) cut: 43.0"; windows at or above: 13
- Rare (p90) cut: 55.0"; windows at or above: 5
- Very rare (p97) cut: 67.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 64.0", median third-best 41.0"

### 7-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable.

#### 7-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 44; windows skipped for gaps: 89 of 856 starting Nov 15 – Apr 15
- Notable (p75) cut: 48.0"; windows at or above: 11
- Rare (p90) cut: 69.0"; windows at or above: 4
- Very rare (p97) cut: 78.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 69.0", median third-best 41.0"

#### 7-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 38; windows skipped for gaps: 76 of 713 starting Nov 15 – Apr 15
- Notable (p75) cut: 50.0"; windows at or above: 10
- Rare (p90) cut: 69.0"; windows at or above: 4
- Very rare (p97) cut: 78.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 69.0", median third-best 44.0"

## Snowbird

### 3-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable, very rare.

#### 3-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 89; windows skipped for gaps: 43 of 908 starting Nov 15 – Apr 15
- Notable (p75) cut: 31.0"; windows at or above: 22
- Rare (p90) cut: 42.0"; windows at or above: 9
- Very rare (p97) cut: 53.0"; windows at or above: 3
- The very-rare tier rests on 3 windows.
- Season check (6 seasons with 3+ ranked windows): median best 50.5", median third-best 31.0"

#### 3-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 80; windows skipped for gaps: 23 of 756 starting Nov 15 – Apr 15
- Notable (p75) cut: 30.0"; windows at or above: 21
- Rare (p90) cut: 42.0"; windows at or above: 8
- Very rare (p97) cut: 58.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 53.0", median third-best 31.0"

### 5-day windows

#### 5-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 63; windows skipped for gaps: 45 of 908 starting Nov 15 – Apr 15
- Notable (p75) cut: 44.0"; windows at or above: 16
- Rare (p90) cut: 58.0"; windows at or above: 6
- Very rare (p97) cut: 77.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 57.0", median third-best 45.0"

#### 5-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 55; windows skipped for gaps: 25 of 756 starting Nov 15 – Apr 15
- Notable (p75) cut: 44.0"; windows at or above: 14
- Rare (p90) cut: 58.0"; windows at or above: 6
- Very rare (p97) cut: 77.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 61.0", median third-best 47.0"

### 7-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable, rare.

#### 7-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 48; windows skipped for gaps: 47 of 908 starting Nov 15 – Apr 15
- Notable (p75) cut: 57.0"; windows at or above: 12
- Rare (p90) cut: 68.0"; windows at or above: 5
- Very rare (p97) cut: 83.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 73.0", median third-best 44.5"

#### 7-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 41; windows skipped for gaps: 27 of 756 starting Nov 15 – Apr 15
- Notable (p75) cut: 63.0"; windows at or above: 10
- Rare (p90) cut: 72.0"; windows at or above: 4
- Very rare (p97) cut: 83.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 74.0", median third-best 46.0"

## Steamboat

### 3-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable, very rare.

#### 3-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 87; windows skipped for gaps: 64 of 895 starting Nov 15 – Apr 15
- Notable (p75) cut: 19.0"; windows at or above: 22
- Rare (p90) cut: 25.0"; windows at or above: 8
- Very rare (p97) cut: 30.0"; windows at or above: 3
- The very-rare tier rests on 3 windows.
- Season check (6 seasons with 3+ ranked windows): median best 28.0", median third-best 19.0"

#### 3-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 75; windows skipped for gaps: 59 of 755 starting Nov 15 – Apr 15
- Notable (p75) cut: 20.0"; windows at or above: 17
- Rare (p90) cut: 25.0"; windows at or above: 8
- Very rare (p97) cut: 31.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 30.0", median third-best 20.0"

### 5-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable, rare.

#### 5-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 62; windows skipped for gaps: 66 of 889 starting Nov 15 – Apr 15
- Notable (p75) cut: 26.0"; windows at or above: 16
- Rare (p90) cut: 36.0"; windows at or above: 6
- Very rare (p97) cut: 41.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 37.5", median third-best 26.5"

#### 5-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 54; windows skipped for gaps: 61 of 751 starting Nov 15 – Apr 15
- Notable (p75) cut: 29.0"; windows at or above: 13
- Rare (p90) cut: 37.0"; windows at or above: 5
- Very rare (p97) cut: 41.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 38.0", median third-best 29.0"

### 7-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable, rare.

#### 7-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 45; windows skipped for gaps: 68 of 882 starting Nov 15 – Apr 15
- Notable (p75) cut: 35.0"; windows at or above: 11
- Rare (p90) cut: 43.0"; windows at or above: 5
- Very rare (p97) cut: 52.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 48.5", median third-best 29.5"

#### 7-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 39; windows skipped for gaps: 63 of 746 starting Nov 15 – Apr 15
- Notable (p75) cut: 36.0"; windows at or above: 9
- Rare (p90) cut: 48.0"; windows at or above: 4
- Very rare (p97) cut: 52.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 49.0", median third-best 31.0"

## Winter Park

### 3-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable, rare, very rare.

#### 3-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 97; windows skipped for gaps: 24 of 913 starting Nov 15 – Apr 15
- Notable (p75) cut: 15.0"; windows at or above: 24
- Rare (p90) cut: 20.0"; windows at or above: 10
- Very rare (p97) cut: 27.0"; windows at or above: 3
- The very-rare tier rests on 3 windows.
- Season check (6 seasons with 3+ ranked windows): median best 24.0", median third-best 17.5"

#### 3-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 82; windows skipped for gaps: 24 of 761 starting Nov 15 – Apr 15
- Notable (p75) cut: 16.0"; windows at or above: 20
- Rare (p90) cut: 21.0"; windows at or above: 9
- Very rare (p97) cut: 35.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 26.0", median third-best 18.0"

### 5-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable.

#### 5-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 70; windows skipped for gaps: 28 of 913 starting Nov 15 – Apr 15
- Notable (p75) cut: 21.0"; windows at or above: 17
- Rare (p90) cut: 28.0"; windows at or above: 7
- Very rare (p97) cut: 50.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 29.0", median third-best 23.0"

#### 5-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 59; windows skipped for gaps: 28 of 761 starting Nov 15 – Apr 15
- Notable (p75) cut: 23.0"; windows at or above: 15
- Rare (p90) cut: 28.0"; windows at or above: 7
- Very rare (p97) cut: 50.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 30.0", median third-best 25.0"

### 7-day windows
**A cut changes tier without 2025–26 (it gets a different label against the other set; both sets' cuts below):** notable, rare, very rare.

#### 7-day, all complete seasons
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25, 2025–26
- Ranked set n = 53; windows skipped for gaps: 34 of 913 starting Nov 15 – Apr 15
- Notable (p75) cut: 28.0"; windows at or above: 13
- Rare (p90) cut: 36.0"; windows at or above: 5
- Very rare (p97) cut: 55.0"; windows at or above: 2
- The very-rare tier rests on 2 windows.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (6 seasons with 3+ ranked windows): median best 39.5", median third-best 25.0"

#### 7-day, without 2025–26
- Seasons: 2020–21, 2021–22, 2022–23, 2023–24, 2024–25
- Ranked set n = 44; windows skipped for gaps: 32 of 761 starting Nov 15 – Apr 15
- Notable (p75) cut: 30.0"; windows at or above: 11
- Rare (p90) cut: 37.0"; windows at or above: 4
- Very rare (p97) cut: 62.0"; windows at or above: 1
- The very-rare tier rests on 1 window.
- **Warning:** the very-rare tier rests on fewer than 3 windows; treat it as a rough mark.
- Season check (5 seasons with 3+ ranked windows): median best 42.0", median third-best 30.0"

