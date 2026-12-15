# Rendezvous Bowl and Raymer daily new snow (Bridger-Teton Avalanche Center archive)

Pulled Dec 15 2026 through the public form at
https://archive.bridgertetonavalanchecenter.org/historicalData.php (Data Details, New Snowfall, Teton Area),
one calendar day per query, each query returning that day for every year on record. Nov 1 to Apr 30,
182 calendar days. Read in the browser at human pace by seven Sonnet runs; no direct calls to the site's
data address.

- `raw/MM-DD.csv`: one file per calendar day, exactly as the page showed it (`NA` where the page shows
  N/A; a year the page does not list is simply absent). The `#rows` and `#sum_*` header lines were computed
  in the page; `verify.py` recomputes them from the saved rows. All 182 files pass.
- `rb_daily.csv`: the same values in date order (8,433 rows): `bowl_in` = Bowl 9,580' (Rendezvous Bowl),
  `raymer_in` = Raymer 9,360', `midmtn_in` = Mid Mtn 8,180', `base_in` = Base 6,510'. Inches of new snow.
  Six cells holding the site's -99 marker are blank here (they are kept in `raw/`). No gap is filled.

**Limits**
- New snow only. The form has no water or density for these plots.
- The page does not say which 24 hours a day's value covers.
- **Not yet shown to be the same series as the 5AM-5AM sheet the scorer reads.** Three plot-days could be
  compared (Dec 13-14 2026): Bowl Dec 14 5.0 vs 5.0; Raymer Dec 14 10.0 vs 11.0; Bowl Dec 13 0.0 vs 1.0.
  Unexplained; too few days to say why.
- One independent match: JHMR's own Jan 30 2020 recap lists daily Rendezvous numbers for Jan 8-15 2020 that
  equal this archive's Bowl column day for day (found while harvesting `jackson-2020-01-08`).
- Rendezvous Bowl starts in 1975, Raymer in 1997-98. From 2000-01 on, 149 to 153 of the ~152 days between
  Nov 15 and Apr 15 have a Bowl value; earlier seasons 110 to 147; 1991-92 is nearly empty.
- Checked against a separate scouting pull on the dates the two share (9 dates in 2023-24): identical.
