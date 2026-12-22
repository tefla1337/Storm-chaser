#!/usr/bin/env python3
"""Print one `opensnow-model` forecast-log row from OpenSnow's "Daily Forecast" table (no hand math).

Usage, from the repo root, on the day of the read:
  python3 pipeline/opensnow_row.py STORM < table.txt        (prints the row for live/forecasts.csv, or refuses)
table.txt = the table's text from `opensnow.com/location/<slug>/snow-summary`, first day header on, five days or more.
A refusal prints its reason on stderr, prints no row and exits 1: then there is no row, never one worked out by hand.

Definition (fixed Dec 21 2026, before any `opensnow-model` row was scored):
- Why not the page's "Next 1-5 Days" total. OpenSnow: a summary day is "the previous night + the current day"
  (support.opensnow.com/faq/snow-forecast-summary-calculation), day = 6 am to 6 pm, night = 6 pm to 6 am
  (support.opensnow.com/faq/how-to-read-the-10-day-weather-chart); read Dec 21 2026. So on issue day I the total
  ends at 6 pm on I+4, short of the last night in our report mornings I+1..I+5, and starts the evening before I.
- Window: ten half-days, day I's day period to day I+4's night period = 6 am on I to 6 am on I+5. The report mornings
  I+1..I+5 of a 5 am stake run 5 am on I to 5 am on I+5: one hour later at each end. The pages don't name a time zone;
  the resort's local time is assumed.
- Most likely = the sum of the ten midpoints of the printed whole-inch ranges ("5-9" = 7; "0-1" = 0.5; a single value
  is itself). No range: summed ends are not an 80% interval. This is what the page visibly prints, not OpenSnow's exact
  forecast: its worked example uses midpoints, but its page data carries its own central value, which can be lower (PR
  104 review, one read, Dec 21 2026: 0.3 for "0-1", and 9 for a 5-day "6-14", midpoint 10). So our number leans high by
  construction; not corrected, not sized, and the scorecard block says so. The page's embedded data is not read.
- Sites: SITES, the five Colorado ones below; any other code is refused (6 am doesn't fit the other sites' reports).
- The first day period is partly over at scan time. It is used as printed: the reports count that snow too. Whether the
  page then shows the whole 12 h or only what is left is not known, so the read time goes in the note. From 6 pm on the
  period is over: refused.
- Refused: fewer than five days; a day without exactly two periods; a first day that is not today (MT), or a day out of
  order; a snowfall line that is not whole inches ('5-9"' or '3"') right after its temperature line.
- The note starts with score_forecasts.HALF_DAYS, then the read time and the ten printed ranges, so a row can be
  recomputed. The scorer counts an `opensnow-model` row only with that tag (its header, "Expert and outside-model rows").
- Which report windows fit 6 am (`pipeline/obs.json` "reports", Dec 21 2026): STORM's 5 am to 5 am is confirmed. SCEC2
  is recorded as 24 h to 5 am (stake cleared at 5). CO070's 5 am report time is from Aybars, not the resort (stake
  cleared about 4 to 4:30, so up to two hours off). CABTP and SMASS: report window unconfirmed, stakes cleared at 4 pm
  (CABTP from Dec 15); if their morning number is only since 4 pm, it leaves out the ski day's snow and every forecast
  there, ours included, reads high against it.
"""
import argparse
import datetime as dt
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_forecasts as sf  # noqa: E402

DAYS = 5
SITES = ("CABTP", "CO070", "SCEC2", "SMASS", "STORM")   # the header's report windows cover these only
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
PERIOD = re.compile(r"-?\d+ °F\s+(?:\d+(?:\.\d+)?:1|--)")   # a period's first line: temperature, snow ratio
SNOW = re.compile(r'(\d+)(?:-(\d+))?"')


def half_days(text, today):
    """The ten printed snowfall ranges as (lo, hi), day then night, from `today`; ValueError if anything is off."""
    lines = [x.strip() for x in text.replace("\u2013", "-").splitlines() if x.strip()]
    heads = [i for i in range(len(lines) - 1) if lines[i] in WEEKDAYS and re.fullmatch(r"\d{1,2}", lines[i + 1])]
    if len(heads) < DAYS:
        raise ValueError(f"{len(heads)} days in the table, {DAYS} needed")
    out = []
    for n, i in enumerate(heads[:DAYS]):
        day, name = today + dt.timedelta(n), f"{lines[i]} {lines[i + 1]}"
        if (lines[i], int(lines[i + 1])) != (WEEKDAYS[day.weekday()], day.day):
            raise ValueError(f"day {n + 1} is {name}, expected {WEEKDAYS[day.weekday()]} {day.day}")
        block = lines[i + 2:heads[n + 1] if n + 1 < len(heads) else None]
        starts = [k for k, x in enumerate(block) if PERIOD.fullmatch(x)]
        if len(starts) != 2:
            raise ValueError(f"{name} has {len(starts)} periods, expected a day and a night")
        for k in starts:
            m = SNOW.fullmatch(block[k + 1]) if k + 1 < len(block) else None
            if not m:
                raise ValueError(f"{name}: no whole-inch snowfall right after '{block[k]}'")
            lo, hi = int(m[1]), int(m[2] or m[1])
            if lo > hi:
                raise ValueError(f"{name}: snowfall {m[0]} runs backwards")
            out.append((lo, hi))
    return out


def row(text, site, now):
    """The forecasts.csv line for a table read at `now` (MT)."""
    if now.hour >= 18:
        raise ValueError("read after 6 pm: today's day period is over")
    today = now.date()
    periods = half_days(text, today)
    a, b = today + dt.timedelta(1), today + dt.timedelta(DAYS)
    note = f"{sf.HALF_DAYS} read {now:%H:%M} MT: " + " ".join(f"{lo}-{hi}" if lo != hi else str(lo) for lo, hi in periods)
    r = {"issued": today, "site": site, "start": a, "end": b, "snow_from": a, "snow_to": b, "source": "opensnow-model",
         "snow_ml": f"{sum(lo + hi for lo, hi in periods) / 2:g}", "note": note}
    return ",".join(str(r.get(c, "")) for c in sf.FIELDS + sf.SNOW_FIELDS + ["pw_ml", "pw_lo", "pw_hi"] + sf.VERSION_FIELDS)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("site", choices=SITES)
    a = ap.parse_args(argv)
    try:
        print(row(sys.stdin.read(), a.site, dt.datetime.now(sf.MT)))
    except ValueError as e:
        print(f"no row: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
