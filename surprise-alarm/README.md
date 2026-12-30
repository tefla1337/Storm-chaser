# What the 4 am alarm test fetched (research/PLAN.md section 81)
`pulled.jsonl.gz`, written by `research/surprise_alarm.py pull` on Dec 28 2026: one line a file read, `[[kind, start or end in UTC, lead hours], {mountain: inches}]`.
`hrrr`: snow since the run began, nearest cell. `radar`: NOAA's radar-only water for the 12 hours to that time, highest pixel within about 3 km. Forecasts and readings only, no resort report.
The gauges come from AWDB when the script runs. To rerun: unzip it as `pulled.jsonl` into a folder with this branch's `hrrr/`, `blend/asnow1h/` and `stakes/`.
`filled.jsonl.gz`, Dec 30 2026, the same form: the HRRR snow totals `research/alarm_filled.py pull` added for section 96, with two winters more (2020-21, 2021-22). To rerun: unzip it as `filled.jsonl` beside `pulled.jsonl`.
