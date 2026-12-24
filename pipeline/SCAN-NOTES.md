# The app's updates: notes and history

Why the steps in `SCAN.md` are what they are: who decided and when, how a problem was found, past examples, superseded
behaviour, and the method-version log. **Not part of a run's read**, but for the section just below, through Jan 2. Open the rest when a step is questioned. The steps
themselves live only in `SCAN.md`, under the same headings. Split out Dec 22 2026 (`DECISIONS.md`); until then these passages sat inside the steps.

- The procedure was agreed with Aybars Dec 11 2026. Two written updates of the app instead of a brief: Aybars, Dec 23 (`DECISIONS.md`).

## Side-by-side week
From the first update after PR 179's merge (planned: 5:15 pm, Wed Dec 23) to Sat Jan 2: every update writes the app **and** the brief. The judgment is written once, in `live/states.md` and `live/overview.md`; this assembles the brief from them, so never edit the brief by hand. By code, from the logs: our numbers with band and odds, the snow after the lifts close, a line for every Colorado resort (ours, else OpenSnow's model by name, else a dash), What fell, the snow since the close, how our last calls did. The calls line at the top is the bold start of each Ahead bullet. Write none of them.
1. Write `live/states.md` and `live/overview.md`, with every row logged.
2. From the repo root, the same at every update: `sed -n '/^```python/,/^```$/p' pipeline/SCAN-NOTES.md | sed '1d;$d' > /tmp/brief.py && python3 /tmp/brief.py`
   At 10 am it writes `live/briefs/<today>.md` anew, at 5:15 pm its `## Afternoon update` (after a missed 10 am, both), with the picture. No row to draw: no picture, nothing to say. A row but no picture: Data gaps.
3. Go on with `SCAN.md` Write step 7, from its check. A MISS is fixed in the two files or the rows, then step 2 again.
4. Commit the brief and its `.svg` files (if any) with the update.

```python
import datetime as dt, pathlib, re, subprocess, sys
sys.path.insert(0, "pipeline")
import app_data as ad, band_score as bs, brief_visual as bv, score_forecasts as sf
now = dt.datetime.now(sf.MT)
day = sys.argv[1] if len(sys.argv) > 1 else f"{now:%F}"
L, d0 = pathlib.Path("live"), dt.date.fromisoformat(day)
def parts(name):                      # {heading without its date: (", afternoon" or "", text)}, today's sections only
    t = (L / name).read_text(encoding="utf-8")
    return {m[1]: (m[2] or "", m[3].strip()) for m in re.finditer(rf"(?ms)^## ([^(\n]+?) \({day}(, afternoon)?[^)\n]*\)\n(.*?)(?=^## |\Z)", t)}
S, O = parts("states.md"), parts("overview.md")
pm = bool(S["Notes"][0])
say = lambda h: O.get(h, ("", ""))[1]
sub = lambda state, h: (re.search(rf"(?ms)^### {h}[^\n]*\n(.*?)(?=^### |\Z)", S[state][1]) or ["", ""])[1].strip()
link = f"https://github.com/tefla1337/Storm-chaser/blob/main/live/briefs/{day}.md"
pic = subprocess.run([sys.executable, "pipeline/brief_visual.py", "--issued", day] + ["--afternoon"] * pm, capture_output=True, text=True).stdout.strip()
pic = pic if pic.startswith("<picture>") else ""                  # no row to draw: no picture
calls = sorted((h.strip().rstrip(".:") for s in ("Colorado", "Utah", "Wyoming") for h in re.findall(r"(?m)^- \*\*(.+?)\*\*", sub(s, "Ahead"))),
               key=lambda h: 0 if re.search(r"\bGO\b", h) else 1 if "WATCH" in h else 2)
opening = f"**{say('What changed')}** {say('Headline')}\n\n**Calls and dates:** " + (" | ".join(calls) or "none ahead") + "."
log = [r for r in bs.read_forecasts(".") if r["issued"].strip() <= day]
rows = bs.system_ranged(log, ("system", sf.DAY_SOURCE))
last = max((r["issued"].strip() for r in rows), default=day)      # the newest day with numbers, as in the app; both updates' rows
rows = list({sf.call_key(r): r for r in rows if r["issued"].strip() == last and sf.snow_window(r)[1] > d0}.values())
cut = lambda r, x: not bv.is_pm(r) and bv.is_pm(x) and r["site"] == x["site"] and sf.is_day(r) == sf.is_day(x) and all(sf.snow_window(p)[0] <= sf.snow_window(q)[1] for p, q in ((r, x), (x, r)))
rows = [r for r in rows if not any(cut(r, x) for x in rows)]      # the 5:15 pm update moved a storm's mornings: its row replaces the 10 am one
split = {(d["site"], d["day"]): d["report"] for d in bv.days(bv.read_timing("."), last, True)}
def numbers(region):                  # our rows as band_score.py prints them, with the snow after the lifts close; in Colorado every resort
    out, name = [], bv.NAMES
    for r in rows:
        c, (a, b, _), (lo, ml, hi) = r["site"].strip(), sf.snow_window(r), (sf.num(r[k]) for k in ("snow_lo", "snow_ml", "snow_hi"))
        if sf.SLICE_REGION[c] != region:
            continue
        when = f"{a:%A} morning's report alone" if sf.is_day(r) else f"{bs.window_label(a, b)} (reports {a.month}/{a.day}–{b.month}/{b.day})"
        x = f'- **{name[c]}, {when}: {bs.inch(lo)}–{bs.inch(hi)}", most likely {bs.inch(ml)}", {bs.brief_text(lo, ml, hi)}**'
        if last < day:
            x += f" ({dt.date.fromisoformat(last):%A}'s number, not logged again since.)"
        near = [d for d in (a + dt.timedelta(n) for n in range((b - a).days + 1)) if (d - d0).days <= 2 or (c, d) in split] if region == "Colorado" else []
        for d in near:
            v = split.get((c, d))
            x += f" {d:%A}'s report, after the lifts close: " + ("timing not read." if v is None else "all or nearly all of it." if v and v >= ml else f'about {bs.inch(v)}".')
        out.append(x)
    for r in log if region == "Colorado" else []:
        c = r["site"].strip()
        if sf.source_of(r) == "opensnow-model" and r["issued"].strip() == day and sf.SLICE_REGION[c] == region and not any(x.startswith(f"- **{name[c]}") for x in out):
            a, b, _ = sf.snow_window(r)
            out.append(f'- **{name[c]}:** {bs.inch(sf.num(r["snow_ml"]))}" in OpenSnow\'s model over the {a:%a} to {b:%a} reports; no number of ours.')
    out += [f"- **{n}:** –" for c, n in name.items() if region == "Colorado" == sf.SLICE_REGION[c] and not any(x.startswith(f"- **{n}") for x in out)]
    return "\n".join(out)
def fell():                           # what the resorts reported, since the close, and how the storms just over did (app_data.graded(), as in the app)
    named = {x["slug"]: bv.NAMES[c] + (f' ({x["stake"]})' if len(xs) > 1 and x["primary"] and c in ("JHRV", "STORM") else "") for c, xs in ad.REPORTS.items() for x in xs if x["primary"]}
    named |= {"snowbird": "Snowbird", "jacksonhole": "Jackson Hole (resort)", "jacksonhole-raymer": "Jackson (Raymer)", "steamboat-mid": "Steamboat (mid-mountain)", "aspenhighlands": "Aspen Highlands"}
    got = {(r["resort"], r["morning"]): r for r in ad.rows(L / "reported.csv") if r["window"] == "report" and r["kind"] != "estimated"}
    days = [d0 - dt.timedelta(n) for n in (2, 1, 0)]
    val = lambda x, d, k: (got.get((x, f"{d}")) or {}).get(k) or ""
    out = ["| Resort | " + " | ".join(f"{d:%a} {d.month}/{d.day}" for d in days) + " | Three days | Base | Open |", "|---" * 7 + "|"]
    for x, n in named.items():
        v = [val(x, d, "snow_24h") for d in days]
        total = bs.inch(sum(map(float, v))) + '"' if all(v) else "–"
        base, pct = val(x, d0, "base"), val(x, d0, "pct_open")
        out.append(f"| {n} | " + " | ".join(i + '"' if i else "–" for i in v) + f" | {total} | {base and base + chr(34) or '–'} | {pct and pct + '%' or '–'} |")
    since = [f'{n} {s}"' for x, n in named.items() if (s := val(x, d0, "snow_since_close"))]
    out += ["", f"**Of {d0:%A}'s reports, since the lifts closed:** " + (", ".join(since) + ". The others: not published." if since else "not published.")]
    done = [f'- **{bv.NAMES[c]}, {k["dates"]}:** {bs.inch(k["got"])}" against {bs.inch(k["ml"])}" ({bs.inch(k["lo"])}–{bs.inch(k["hi"])}")' for c, v in ad.graded(pathlib.Path("."), d0).items() for k in v]
    return "\n".join(out + (["", "**How our last calls did, reported against called:**", *done] if done else []))
path = L / "briefs" / f"{day}.md"
missed = "No 10 am update ran today"
old = path.read_text(encoding="utf-8").split("\n## Afternoon update")[0].rstrip() if pm and path.exists() else ""
if not old or missed in old:          # the brief itself; after a missed 10 am, with only what the section below doesn't hold
    def state(s, n):
        t = "\n\n".join(f"**{h}:**\n{x}" for h in ("Skiing", "Days", "Sources") if (x := sub(s, h))) if pm else re.sub(r"(?m)^### (.+)$", r"**\1:**", S[s][1])
        return f"## {n}\n" + ("" if pm else f"**Our numbers:**\n{numbers(n.split(' ')[0]) or 'none ahead.'}\n\n") + t
    old = "\n\n".join(filter(None, [f"# Daily brief — {d0:%a} {d0.month}/{d0.day}\n{link}", opening, f"{missed}: calls, numbers and reasons are in the afternoon update below." if pm else "",
        f"## Our snow forecast\n{pic}" if pic and not pm else "", f"## The big picture\n{say('Overall')}\n\n{say('Long range')}", "## What fell (resort-reported)\n" + fell(),
        *(state(s, n) for s, n in (("Colorado", "Colorado"), ("Utah", "Utah (Alta/Snowbird)"), ("Wyoming", "Jackson (JHMR · Targhee)"))),
        "## On the radar\n" + ("\n".join(filter(None, (sub(s, "Ahead") for s in ("Wyoming", "Utah", "Colorado")))) or "- Nothing ahead."),
        "---\nAfternoon look: the 5:15 pm update runs daily · Read today: under Sources in each state\n" + S["Notes"][1]]))
out = [old]
if pm:
    out += [f"## Afternoon update\n{link}", opening, pic]
    for s, n in (("Colorado", "Colorado"), ("Utah", "Utah"), ("Wyoming", "Jackson")):
        t = "\n\n".join(f"**{h}:**\n{x}" for h in ("Next ski day", "Ahead", "Our numbers", "Avalanche and roads", "Why") if (x := numbers(n) if h == "Our numbers" else sub(s, h)))
        out.append(f"- **{n}:** " + "\n".join("  " + x if x.strip() else "" for x in t.splitlines()).strip())
    out.append(S["Notes"][1])
path.write_text("\n\n".join(filter(None, out)) + "\n", encoding="utf-8")
print(path, path.stat().st_size, "bytes")
```

### The Jan 3 switch
Two separate yeses (`TODO.md`): stopping the brief, asked Sat Jan 2 after the 5:15 pm update; the new grading start ("Rows" below), asked Sun Jan 3. No task's clock time changes.
**No yes to stopping the brief by then: before the 10 am update on Jan 3, move the date.** `NO_BRIEF_FROM` (`pipeline/rules_check.py`; one test in `test_rules_check.py` has its saved days in early January and moves with it), the "Jan 2" and "Jan 3" in `SCAN.md` (opening; Write step 7 items 1 and 3; step 8 item 4; not the short-range trial's) the Jan 2 in this file's opening and in "Side-by-side week", and `PRACTICE_END` in `brief_check.py` (the check that yesterday's brief has its afternoon part). Otherwise no brief is made that day, and nothing says so.
- [ ] `SCAN.md`: cut in the opening "**through Sat Jan 2 2027 each update also makes the brief** …", the prompt table's "[code makes the brief]", "Through Jan 2" in Write step 7 item 1 (saving, then the check, stays), and in Write step 8 item 4 "Through Jan 2 …". Also the radar line (Write step 2, Run order item 12): the check stops reading it on Jan 3 ("Step audit").
- [ ] **Rows, with `STANDING_START = dt.date(2027, 1, 4)` in the same PR** (rule: `score_forecasts.py` header, "Standing forecast"), never one without the other: `/am@`, `/pm@` and `/5am@` rows with it unset are scored nowhere, and untimed rows after it can leave an older number graded. **If his yes comes late: merge after a 5:15 pm update and before the next 10 am, with `STANDING_START` that next day.** **Merge it after the Jan 3 5:15 pm update and before 10 am on Jan 4.** Not Jan 3: that morning's rows end `/scan` with no time, count as logged at 23:59, miss that day's 7 pm cutoff, and an older number would be graded in their place. Through Jan 3 the endings stay `/scan`, `/afternoon` and `/5am`, graded as now (an `/am` or `/pm` row dated before the start isn't scored). In `SCAN.md` "Method version", Write step 4, 5:15 pm item 4, the "10 am missed" row of "Late, missed, twice or refused" (rows `/pm@HH:MM`), and `SCAN-EARLY.md` step 7:
  - `writer` ends `/am@HH:MM`, `/pm@HH:MM`, `/5am@HH:MM`, or in a chat `/chat@HH:MM` (`PROJECT_INSTRUCTIONS.md` too): MT from `date`, one time per update for all its rows, taken once, before `save_update.py` runs.
  - 10 am logs a row for every number the page shows, changed or not. 5:15 pm logs only what changed, report mornings included.
  - A new row replaces an older one only if it starts on the same report morning, not every row it overlaps. A storm that moves or is dropped gets a 0" row for each report morning it leaves (or the amount you still expect there), or the old number is graded. One that grows after its first 7 pm gets its own row for the added mornings. This takes the place of the two "moved" points under 5:15 pm item 4, which fit only the grading through Jan 3.
  - `SCAN.md` Write step 4, "A window can grow, never shrink", and the line under "Owed a number" that repeats it: a storm that moved or shrank may leave a morning still ahead if that morning gets its own row, 0" or what you still expect there; never the whole old window logged again beside the new one. One with neither is still wrong. `brief_check.py` changes to this by itself for rows issued from `STANDING_START` on.
  - A chat that logs a snow number also runs `save_update.py` and commits its file (`PROJECT_INSTRUCTIONS.md` too), or the number is flagged when graded.
- [ ] Delete `SCAN-EVENING.md` with what reads it in `test_forecast_labels.py` (the `evening` text, its run-order check and links); no need to wait for Jan 3.
- [ ] This file: "Side-by-side week" down to here.
- [x] **The check and the monthly tally** (PR 210): `brief_check.py` and `rules_check.py` `moved_the_call()` read the app's own files by themselves from `NO_BRIEF_FROM`.
- [x] **The app** (PR 212): `app_data.py` and `app.js` go by the dates in the files, so the page drops the brief by itself with the first update that has none. The page's own note starts with that update too. The missed-run alert comes only with `STANDING_START`: until then nothing emails about a missed update. `issue_record.py` still writes to `live/briefs/`, which the scorer and `nws_rows.py` read: leave the path.
- [ ] **Jackson shadow line:** he picked a labelled line in the brief (Dec 21). In Notes it is folded under the app's "System notes, for debugging", so paste it as the last line of Wyoming's `### Why` instead (`SCAN.md`, "Jackson headline shadow"), unless he drops it when asked.
- [ ] Words that name the brief: `CLAUDE.md` (tiered read, the `live/states.md` row, rules), `PROJECT_INSTRUCTIONS.md` (the "Always" read; "the daily brief has its own format"), `ROADMAP.md` §1 and its daily-scan lines, `playbook/decide.md`, `playbook/method.md` "Answer format", `pipeline/README.md`, `pipeline/REVIEW.md` item 4, `live/briefs/README.md` (closed, kept as the record), root `README.md`.
- [ ] Going back: revert the PR. The logs need no repair.

## Step audit
Dec 23 2026, for the two updates. **Cut** = done in this file's PR. The rest waits for what is named.

| Step in `SCAN.md` | Verdict | Why |
|---|---|---|
| Dispatch, stale branches | Keep; to code later | Hourly jobs dispatch too (cron-job.org), but a run needs the newest page at its own minute |
| Always: playbook, decisions, NWS, WPC, CPC, experts | Keep | Every call rests on them |
| Always: last two briefs | **Cut** | "What changed" compares with `states.md` and `overview.md`: about 40 KB less to read. What was asked before: one `grep` |
| `fam_total.py` and its change lines | Keep; to code | Could run in the flow job and print one page for all seven sites |
| Resort reports, since close, stakes, spot-check | Keep | They are what our numbers are scored on. Copper's feed could be read by code; the others build in a browser |
| Colorado by resort | Keep | `opensnow-model` rows |
| Seth, WeatherBell, storm falling, lake effect | Keep, on their triggers | Read on few days |
| Avalanche and road lines | Keep | His rule, every GO |
| Short-range trial | Keep to Jan 3 | Its review decides; then cut to what survives (`TODO.md`) |
| RRFS rows in the scorecard | **Cut** | It said only that nobody does anything |
| Timing rows, after the lifts close | Keep; to code | The arithmetic is mechanical once the hours page covers the window |
| Rarity | **Moved** to `RARITY.md` §6 | Needed only at WATCH or higher. The table lookup could be code |
| Lookalikes, NWS totals, blind forecast | Keep | Judgment, or already one command |
| Brief format, big picture, On the radar | **Cut** as writing | State detail and overview hold them; the brief is assembled |
| What fell table by hand | **Cut** | From `reported.csv` by code. So is the grading: `app_data.py` `graded()`, in the app and the brief |
| Each day's weather by hand (Days) | **Cut** | The app's Ski days tab has it by code. Best day, day to avoid and why stay, in a sentence or two |
| Picture by code | **Cut** from the steps | The assembly runs it; gone on Jan 3, since the app draws the numbers |
| Band and odds pasted into words | **Cut** | The app shows them from the row; the brief gets them by code while `brief_check.py` looks for the text |
| Jackson shadow: row / line | Keep / ask him | The row is scored. That the line shows was his pick (`DECISIONS.md`, Dec 21): dropping it needs his yes |
| Inputs as issued, forecast, decision, expert rows, verify line | Keep | Scoring |
| "Did you ski" line | Keep; drop once the app's own question has been answered there | The app asks it already |
| Radar line (`live/radar.md`) | Keep to Jan 3, then drop | No script but `brief_check.py` reads it; saved updates will hold the same |
| Light or full look, practice mode, `## Afternoon update` format | **Cut** | One 5:15 pm update every day |
| Evening gate, quiet morning log, trial in a scratch copy | **Cut** | Superseded Dec 23 |
| `brief_check.py` | Keep | Checks the app's files once the brief stops (PR 210) |
| Final message | **Shortened** | The app is where he reads it |

## Late, missed, twice or refused
Why 3 pm: the NWS offices' afternoon issues start about 2:30, and the run has to end before 17:17. A `call` row stays allowed after 9 pm since the decision log has its own cutoff.
A second `save_update.py` after the commit would keep the same words twice in the app's list of earlier updates.

## 1. Read (text first, images last; read each thing once)

### Effort ladder
Agreed Dec 11.

### Dispatch first
- GitHub drops most scheduled runs here (Dec 12), so the scan is the reliable trigger. Each job only fetches what's new.
- The flow fetcher stores whatever cycle is newest (00/06/12/18z).

### Always
- **`latest/nbm.md`:** the baseline the NWS and forecasters adjust from. Its snow carries the NBM's own snow ratio. Why its water stops at 36 h: `DECISIONS.md` Dec 22, `pipeline/fetch_nbm.py` header.
- **700 hPa terrain:** audit F-01.
- **`research-data`:** rerun by hand on Aybars's PC, not on a schedule.
- **`obs` `aspen/`:** Aspen station pages, raw and unscored (`IMPROVE.md`, Aspen item).
- **Newest discussion, updates included (Dec 23):** all 2,004 issuances from the four offices, Oct 1 to Dec 23 2026, hold a discussion section, so an
  "update" is the whole product with one part new. Skipping it cost the newer key messages (Salt Lake, Dec 22, 5:19 am against 9:21 pm). The "Issued" line is the best
  date a part has, not a sure one: Riverton's Dec 22 text still carried Monday's stamp.
- **Project memory:** nothing in the repo shows how a scheduled run on Aybars's PC opens that path, or that one has. A chat that can push logs for itself, so what a
  missed read loses is only what a chat could not push.
- **api.weather.gov drops dashes:** `pipeline/fetch_experts.py` header.
- **SKEW:** the flag comes from pooled percentiles and fires on any lopsided spread (it said "GEFS wetter" in 5 of 5 runs Dec 11–13; audit F-04).
- **Family amounts by command (`fam_total.py`, Dec 22):** the scan read two points off the plume's curves and subtracted. For Jackson's reports
  Dec 25–27 it logged the American family as 10", 11.5" and 12" on Dec 20, 21 and 22; the saved pixel readings give 13.4", 14.4" and 17.6"
  (`live/jackson-2026-12-25.md`, "Correction"). They were on `runs-2026-27` five hours before the Dec 22 brief, unread. Where one line hides the
  other, how the command gets a figure and its range: its header.
- **IFS · GEFS column:** its direction is unproven (`IMPROVE.md`).

### Stale or missing branches
- Don't run the fetchers from a cloud shell instead of the Action: Open-Meteo resets connections there.
- SNOTEL and alta.com did answer from a cloud session on Dec 11 late evening, but keep it in the Actions.
- The Utah text script works locally only with the emSign root added (`SSL_CERT_FILE` = the normal bundle + `pipeline/certs/emsign-root-ca-g1.pem`).

### Colorado by resort
- `snow-summary` pages run ~3,200 characters each.
- Machine-written prose overselling: "solid dump" on a 5" week.
- Joel's regional range hiding splits, Dec 11: "3–6" north" while Steamboat's point forecast was 4–8".
- OpenSnow's numbers are only the starting point; Aybars sees them on his favorites page.
- Why the plumes are read too, Dec 11: ECMWF ran about twice GEFS for Fri night at every Colorado site, the reverse of the Utah split.

### Resort snow reports
- Read every scan: Aybars, Dec 13. The rows in `live/reported.csv`: Aybars, Dec 14 (resort-reported snow is the primary score).
- ~150 tokens a page. These are the numbers the brief reports.
- A `history` row is shown beside the call and never counted in a rate.

### Snow since the lifts closed
Decided Dec 21 and Dec 22 (PRs 102 and 130; `DECISIONS.md`).

### The named stakes
- Scored on a stake Aybars named, not the headline (Dec 14). Page reads checked Dec 14 2026.
- Jackson: the resort's own report shows only "Summit", which is the higher plot, so the avalanche center's sheet is read instead.
- Jackson wind cells: cells 4–5, the current wind, were misread as the average on Dec 15 and 17.
- `rolling-10am` is shown, not scored, because five hours can move snow from one ski day to the next.
- Steamboat's mid-mountain number: a poor one matters even when the summit did well.

### When a target has a signal
- **WeatherBell:** Alta and Jackson are the Tier 1–2 destinations; signed in Dec 11. Its snow is a 10:1 ratio, hence QPF.
- **Seth's trigger** is his section's (snow within 5 days, or a WATCH), not "any signal 3–10 days out", as the ladder said until Dec 23: `ROADMAP.md` §4 reads him when Colorado has a storm.
- **Seth Linden** (Aybars, Dec 12): his live posts are on Facebook, not the website. The group only reshares some of the main page's posts.

### While a storm is falling
The page text is ~2,500 characters. One line per morning puts the storm total on file by verification day.

### At WATCH or higher
- **Road pages:** the ones the web app links (`pipeline/app_days.py`). COtrip can't be read from a cloud run by itself, but can in the browser on his PC (Dec 24; `road_now.py` header).
- **Avalanche line:** `avalanche.py` prints the danger with its valid period, tomorrow's danger and the top problem when the center's feed gives them (UAC's doesn't).
- **Roads** (Aybars: road status once a chase is confirmed; audit F-18, Dec 13 2026). Read only for a live trip or a Tier 3 GO: usage.

### WeatherBell: how to read it
- Codes checked Dec 11. The stations are the nearest WeatherBell has.
- Superseded: opening the chart's image URL and taking one screenshot there (1226×808). Dec 12: in the built-in browser that started a download, so the page body is replaced instead.

### Short-range guidance trial
- Approved by Aybars on Dec 14 2026 as a build-hold exception (grading the system needs short-range data), running from merge.
- It tests whether short-range guidance changes a trip decision in time to act, and it keeps what that guidance said so it can be checked afterward. The trial grades against the provisional call.
- The 17:17 look is the last scheduled look before an early drive.
- RRFS posting times, Dec 14: 00z at ~22 MT, 06z at ~04 MT. `latest_complete_run` is not used because one failing site holds it back.
- Plume fetching has no end date (Aybars, Dec 15; `DECISIONS.md`).
- More sites than plume slots, e.g. Jackson at COMMIT plus two Colorado candidates.
- Grid-point elevation, Dec 14: the Alta-Collins point is 9,287 ft vs the 9,662 ft plot.
- Last valid hour, for example: Monday 12 UTC HRRR at +48 h ends Wednesday 05:00 MST, before a 09:00 opening.

#### Weighing it
Aybars signed off Dec 14.

#### After reading
- Numbers go in the entry because the archive keeps RRFS images only 4 days. The storm archive that reads the `runs:` line: `pipeline/archive_storms.py`.
- A second row the same day: the scorer counts the first row and shows the revision beside it (`score_forecasts.py` header, "Same-day revisions").

#### When it falls
- Aybars, Dec 21 2026: fine that it is rough "as long as it's still based on some decent reasoning".
- Why 6 h steps can't make a split: they end at 5 and 11 am MST, so neither NWS nor NBM says what fell by 9 am.
- The factor: the shape is the source's, the size is ours. Below 0.5 or above 2 means the source is telling another story.

#### Snow after the lifts close, in words
- Aybars, Dec 22 2026 (`DECISIONS.md`): shown beside the 24 h, no weighting and no combined score.
- Why `to_report` is its own column: the blocks run to 9 am, and the snow from 5 to 9 am is on the next day's report. Taken with the row's own run and factor, it can't be more than its
  before first chair. It can pass the single-morning number, which is judged apart (Dec 21: 4.5" against 4" at Winter Park), hence "all or nearly all",
  in the picture too.
- Why 60 h: timing rows stop there. Why the stake line: with a 4 pm clearing the morning number may hold no lift-hours snow, so a part of it "after the close" can understate.
- No method bump: one more hour of a source the step already reads, and no logged amount is made differently.

#### RRFS rows in the scorecard
Dec 16. The scorer builds them from the daily RRFS save (`pipeline/rrfs_save.py`, `runs-<season>` `rrfs/`): `rrfs` (NOAA water mean
against SNOTEL water for the station day, a night-before and a morning-of run), and `rrfs-model` (NOAA snowfall mean) and `rrfs-utah`
(the plume's mean snow, verified charts only) against the resort report, one run per morning. The two prerequisites are met there: windows
matched to the observation's own clock (where they can't be, no row and a note), and a regression test that RRFS never counts as coverage in
the missed-storm list (`test_rrfs_score.py`). Windows, run rule and points: `score_forecasts.py` header. HRRR rows (Dec 16) use the same runs
and windows, and a pairing table sets RRFS beside HRRR, NBM and our own single-day call on the same site-days (same header).

#### At verification
The sample through Jan 3 was expected to be almost all Colorado day trips (Dec 19–21 is Colorado only; Dec 22–23 was passed).

## 2. Think

### Rarity
- Aybars, Dec 11, Dec 17 and Dec 20. The two-part label: Aybars, Dec 11.
- Percentile marks: `pipeline/RARITY.md` §5, "Added: percentile marks and gap naming", item 4.
- Why "below a cut" doesn't rule the tier out: a forecast is ranked by its own percentile, and between the cut and the next smaller window total
  it can already reach that tier. Illustration on the Alta 5-day shape, Dec 20 run, n = 64: if all 58 smaller totals sit below 54.9", then
  54.9" against the 55" rare cut ranks p90.6, rare.
- "Windows skipped for gaps" showed a large share at Grand Targhee and Arapahoe Basin in the Dec 20 run.
- No estimate of the chance it's the season's best: seasons vary too much for that to be checkable.
- The resort-window table and the climo tiers rank different populations, so their labels may not mean the same (open, `TODO.md`).

### Lookalikes
Agreed Dec 13. The 7–10 day line was always in the steps; the opening said ~7 days until Dec 23, and no brief from Dec 11 to 22 used one that far out. The 700 mb archive column as model output, not a measurement: audit F-10.

### Draft call and live trips
Claude's proposal, Aybars's to accept by merging its PR (Dec 23).
- **Inches:** the bars in `ROADMAP.md` §1 are relative ("a top-few cycle"), so they can't be compared with a range. The only inches written for a trip are the "Target conditions" in
  `chase-rules.md`, which he gave as a rough figure for Tier 1; the test uses them for both tiers. They say nothing of a cycle's last storm, which he may chase for about 12": that trip is
  still live when the call is GO or WATCH.
- **Why a SKIP can count:** Jackson, Dec 22, 3 days out, 5–22" with a SKIP. By days out alone every quiet storm would get a second forecast; by the call alone, a wrong SKIP never would.
- **Only snow to come:** it is what a second forecaster can call. On Dec 13 Jackson's 14–23" held 7" already down; 7–16" was to come, so not live.
- **On the draft call, after Think:** the test needs the day's own call and range. Yesterday's can differ (Jackson: WATCH on Dec 21, SKIP on Dec 22).
- **The word:** COMMIT is the 2–3 day stage (`ROADMAP.md` §2) and nothing else.

## 3. Write

### Write step 1: the state detail
- **Its home, `live/states.md` (Dec 23):** its own file, not more sections in `overview.md`, because the overview is a casual reader's page and an unknown heading there shows as a problem in the app.
- The brief's format, which its fields come from, was reworked with Aybars, Dec 13 2026 (replaces the Dec 11 "at a glance" format).
- Every region always gets a section: all are reachable, and season progress matters even when quiet.
- "What fell", like for like: a call for Alta-Collins through Sat evening is scored on Alta-Collins through Sat evening, not on the resort's Sat + Sun
  mornings. The Dec 13 brief's "17" vs 9–14"" mixed the two.

#### Data gaps
Audit F-06.

#### Jackson headline shadow
Aybars, Dec 21 2026. What it computes and how it is scored: `pipeline/score_forecasts.py` header, "Jackson Hole headline shadow".

#### Band and odds by code
Aybars, Dec 21 2026. `band_score.py` prints the report mornings each line covers and marks a "single morning".

#### Picture by code
Aybars, Dec 21 2026. It draws the same rows as the band and odds: a multi-morning call is one total, never split by day.

#### Inputs as issued
Audit F-08/F-14; every brief from Dec 14 2026. The scorer uses the `.inputs.json` file's NBM snapshot and SNOTEL stations for every row issued that day, so the
baseline is the NBM you actually saw and the station set can't drift.

#### Why: plain words, few numbers
Dec 23, after the first run by these steps: 354 to 479 words and 64 to 75 numbers a state. Aybars, Dec 23, on numbers in paragraphs: "word salad", "format it for readability or move/remove it"; Dec 17: a quiet day is still not a short brief. So the figures moved and the reasoning stayed. "About three" is Claude's choice, not a tested limit.
- **Why Sources holds the figures:** the page shows it behind its own tap, `save_update.py` keeps it with every update, and the next update compares with it. A storm with an open `live/` log already had them in a table. No script reads a number from Why or Sources: `brief_check.py` takes our amounts from the rows, `rules_check.py` the "Moved the call:" line. The assembled 5:15 pm brief leaves Sources out, as before.
- No method bump: how it is written, not how an amount is made.

#### Nothing personal
A companion's name: Dec 23. Lodging and booking notes, kept out Dec 23 and 24, are welcome again: Aybars, Dec 24 (`DECISIONS.md`); so questions about them sit in the words, where a `grep` finds them. Confirmation numbers and payment details stay out as plain care, not a ruling of his.

#### Rules for the writing
- The rules as a set: Aybars, Dec 13. "NBM", never "the Blend": Dec 21. Likely band and odds: Dec 20 2026. Quiet days: Dec 17.
  A question asked twice is not asked again: Dec 21. Own call before any question: Dec 13. How rare, in conversation: Dec 17.

#### Days
Aybars, Dec 17 and 21.

#### The web app's overview
Rewritten Dec 23 2026 on his notes about the app; no method bump (it logs no amount).
- **What he said:** he didn't want a headline about our calls, but "just a quick sentence or two on how things are looking across the west broadly". The afternoon paragraph was "word salad". The long range should open with "your overall thoughts" and "identify the real synoptic trends", and each state should get "a simple takeaway section like that".
- **His to change, all Claude's choice:** the word limits, the standings and their tests. 6", 3" and 1" are there to stop loose use; they were not fitted to anything.
- **Long range's sources reach different distances:** `trend.md` stops at day 10; CPC's text and `compare.json` cover the second week.
- **The headings are read by code** (`pipeline/app_data.py`): it skips a heading it doesn't know and lists it as a problem on the page, so change it there first. On Dec 23 the AI section's heading said "afternoon" as well as its run, and the page left it out.
- **For later, `brief_check.py`:** the seven headings with their dates, words per section, GO/WATCH/SKIP outside the 5 am sentence, "today" or "tomorrow", a standing from the list (its last line takes what is left, so one always fits), the same sentence in two sections. The afternoon update: one bold sentence, one bullet per region.

### Write step 3: open calls and the decision log
- Verify line in `TODO.md`: Aybars, Dec 21. It waits for that morning's reports because §1 logs station lines "while a storm … is falling, and the morning after".
- Decision log: from Dec 21 2026; `TODO.md` item D.
- Rows from chats: on Dec 22 a chat moved the pick from Winter Park to Copper before the lifts opened and wrote no row; the fallback then covered only his answers.

### Write step 4: forecast log
- **`end` is the day before the last report (Dec 23):** the scorer sums SNOTEL water over the calendar days `start`..`end`, and 19 of a 5 am report's 24 hours
  fall on the day before. Of our 59 `system` rows that name report mornings and were issued through Dec 22, 43 have both dates by this rule. The other 16 stay as logged: 8 from Dec 21 end
  on the last report day, one more day of water, which also leaves 7 storms without a water final call (no earlier call covers that extra day); 5 from Dec 15 are for the next morning's
  report alone and hold that report's day (2 of them the issue day too); 3 for Jackson, Dec 15 to 17, start a day late.
- **`start` may be today (Dec 23), only when tomorrow's report is all that is left.** "Never today" put that row on the report's own day, next to but not touching the earlier rows'
  day before, so the scorer made two storms of one report and graded the second on the wrong day's water. With `end` always the day before the last report, every row for the same last
  report shares that day, so they stay one storm. Such a row is never a water final call (issued on the storm's first day). It still counts among the water rows, on a day partly over
  when it was called. The snow score doesn't read these dates.
- Every forecast is scored, whatever the call: Aybars, Dec 17. Before that a row was due only at ≥ 0.15" or WATCH.
- Repeating the row on later days: lead-time scoring needs it. Storms that fall with no row show up as misses.
- Snow as the primary score: Dec 14.
- The scorer is automatic (obs workflow) and keeps every score in an append-only ledger on the `obs` branch.
- Labels: Dec 17.

#### Owed a number
- Aybars, Dec 24 2026 (decision card, "Yes, 3' or more"). On Dec 23 Alta had no number for the Dec 26 to 28 reports while NBM, the European and the American each had 6" or more there; had it surprised, no score would have shown it.
- Replayed on the six updates of Dec 21 to 23: 2, 4 and 3 more rows a day, and Steamboat's window a morning wider on two days; up to 3 more where a chart's hidden lines leave it open. The table: the PR that added `owed.py`.
- **0.5" a morning, not 1" (review, Dec 24):** at 1", 13 of 156 NBM and NWS wet spells of 3"+ (Dec 18 to 23) had no owed storm in that source; at 0.5", 6, and those are printed when nothing else is owed there. Any snow at all
  would catch every one, but with rows at three more resorts than 1" on Dec 22 and four on Dec 23, and storms of six and seven mornings. At 1" the same replay gave 2, 2 and 1 rows.
- **Why widen, not add:** the scorer groups rows that share a morning into one storm, and grades only a row that covers all of it. On the Dec 24 log, a Steamboat row for Dec 23 and 24, issued with the storm already under
  way, would have cost that storm its final call; one for the added morning alone does not.
- **Why a window never shrinks:** three rows for one storm, 6" on two mornings, 7" on three, then 14" on two again: the scorer's final call was the stale 7" (review, Dec 24). From the standing forecast's start a dropped first morning does the same, unless it gets its own row ("The Jan 3 switch").
  Holds for every row of ours, not just owed ones; `brief_check.py` checks it. The real log has it on Dec 14 and 15.
- **What it does to the scores:** low numbers that verify low enter "every row" and the storms line and lift their hit rate, as dry days do. The 3"+ and 6"+ slices take them only when 3" or 6" was forecast or fell, so a brush-by that surprises now counts there as a miss.

#### Single-morning number
Aybars, Dec 21 2026. Scored apart, never in our tallies: `score_forecasts.py` header, "Single-morning calls".

#### Expert rows
- Aybars, Dec 17 2026: score the experts against the resort reports like our own rows, Seth included, and track OpenSnow's per-resort model
  numbers. Rows count from issue date Dec 18 2026 (`EXPERT_START` in the scorer).
- The scorer's key is issued|site|start|end|source, one per row; that is why `start`..`end` copy the snow mornings.
- `nws`: read from the whole stored grid (about 7 days, not only the page's table). What the number is, what it misses and why: the script's
  header. The scorer counts no `nws` row without the script's tag.
- `opensnow-model`: scored in a block beside NBM, not with the experts. The "Next 1-5 Days" total covers other hours, and the scorer counts no row
  without the script's tag. What the number is and why: the script's header.
- How the rows are scored (one-sided bounds, pairing with our row, our slices on each source's own rows, kept out of our tallies and slices): the
  header of `pipeline/score_forecasts.py`. Each expert is scored over time like NBM.

### Write step 5: Thursdays, the weekly season note
ROADMAP §2 asks for it weekly and no run wrote it until Dec 14.

### Write step 7: check for skipped steps, then commit
Aybars, Dec 21.

### Write step 8: final message
The GitHub link: Aybars, Dec 14.

## The 5:15 pm update (17:17 MT)
- Moved from 3:15 pm with Aybars, Dec 13: the 12z IFS ENS reaches Open-Meteo ~4 pm MT and the 12z Utah plumes post ~4–4:15 pm MT (`plumes`
  `publish-times.csv`; one came at ~9 pm). At 3:15 the look saw neither.
- Until Dec 23 it was a "second look" with a light and a full form, in practice mode to Jan 3. No paragraph of numbers: Aybars, Dec 23 ("Either format it for readability or move/remove it").
- **12z Utah charts** (`plumes` `publish-times.csv`, `ens` rows, Dec 9 to 22): there at 5:17 on 7 of 14 evenings; three came at 9:02 to 9:12 pm; four days have no 12z row at all. The family reading follows our fetch by about 11 minutes: hence `fam_total.py` after it.
- **When it lands:** the run starts 17:20 to 17:27, and its commits so far came between 17:20 and 17:32. A grading cut at exactly 5:30 pm would miss some of them.
- **The heading label is `, afternoon`** because `app_data.py` already reads it. Not `, evening`: `score_forecasts.py` and `check_freshness.py` take that as the evening edition's done marker.
- **No method bump:** the same sources feed the logged amounts, and hours by HRRR and NBM were already in (`m8`).
- **What the dry run changed (Dec 22's 5:15 pm and Dec 23's 10 am, from the stored branches and the real briefs):** a trip window that spans two states needed one home; "GO or WATCH" in Next ski day set off the check; all three states had to be rewritten at 5:15 on Dec 22, so "only what moved" saves little on a day like that.
- **Every section dated by both updates (Dec 23):** the page shows only sections of the newest day (`app_data.py`), so one left with its old date would vanish the next time the others moved on. The early check changes no date for the same reason: its words sit on the evening's page.
- **The HRRR against NBM line:** on Dec 22 they were 3.7" and 0.2" at A-Basin for the next day, and the look had no reason to open the page. What counts as big, and why: `snow_hours.py` header, "BIG GAP". No method bump: information only.
- Which posts: the afternoon rows logged through Dec 22 are all NWS, WPC or CPC.
- One `nws` row a day: the first row of the day is the one graded (PR 107).
- **A storm that moved (Dec 23), tried on invented rows.** Display: an afternoon row drops the morning's window only where the two share a report morning (PR 183), so a window left with none in common stays until its own dates are logged again. Logging an overlapped old window again brings it back in place of the new one.
  Grading through Jan 3: nothing withdraws a row. The first row for each set of dates counts, so the morning's number and the new window's both do. The old window logged again at 0" is a same-day revision, in no count but its storm's final call, which it corrects. A row for only part of the old window would be a new counted row: hence none. A storm that moved with a morning in common has no final call unless one row covers all its mornings. No method bump: when a row is due, not how an amount is made.

## Early check
- **Time (Aybars, Dec 23 2026):** "honestly … like 4am or something", because the roads are bad when it snows: "Out the door by like 515am if it's a proper snow day. Earlier if I'm chasing Aspen especially." It replaces 5:07 and 5:45. One run serves Aspen too.
- **What that costs: no resort has reported.** Of about 90 resort mornings in `live/reported.csv` (Dec 15 to 23), the earliest page time is 4:38 (Steamboat, Dec 19); Copper is 5:00 or 5:02 every day, Snowbird from 5:06, Winter Park and A-Basin from 5:05 and 5:10 but often after 6, Snowmass never before 7:05. "5:00" on the Jackson and Steamboat stakes is the end of their 24 h, not when the page came up. So the check rests on gauges, and names the report to look at before he leaves.
- **What is up at 3:40 to 3:55, as read Dec 19 to 23:**
  - SNOTEL: hourly, about 1 to 2 hours behind (at 5:22 am on Dec 22 most stood at 5:00, some at 4:00). It carries depth and water; no ratio for a gauge is tested here, so it is never turned into new snow.
  - Aspen's sensor pages: refreshed at five past every hour (3:05 am on Dec 22). On that storm Timberline had 4.8" since 4 pm by 3 am; Snowmass then reported 7" for its 24 h.
  - HRRR and NBM: the 2 am MT runs were up by 3:26 and 2:46 at the latest (77 to 86 and 41 to 46 min after their start through the 4 pm close, the widest of two counts, Dec 13 to 23). Before Dec 23 `snow_hours.py` read none between 11 pm and 3 am, so the page would have been the 11 pm one.
  - A `flow` dispatch: 0.6 to 4.7 min from asking to published, 2 to 5 am MT, Dec 19 to 23. If it fails, the timer's own check at 3:17 is no stand-in for HRRR's 2 am run, which is usually posted just after it; the page then has an older one, and says so.
  - RRFS: its 06z run posts about 4 am, so the newest is the evening's.
  - Avalanche: Colorado's forecast (4:30 pm) covers the morning; Utah's and Bridger-Teton's are the day before's until about 7.
  - NWS: grids and discussions of about 11:30 pm to 3 am; alerts live, with road words for the I-70 mountains and Berthoud Pass.
- **Roads:** COtrip's page builds itself on screen and its data service answers "Not Authorized" without a key (Dec 23). A free key would add road conditions, closures and incidents by highway, so the message could say "I-70 open at 3:45"; until then the check opens the page itself, in the browser on his PC, as he would (Aybars, Dec 24, `DECISIONS.md`: "check it yourself" defeats the section). On Dec 22 he drove a variable to snow-covered road from downtown Denver on, and our first version had Denver dry (`app_drive.py` header), hence the cameras. Tried once, Dec 24 at noon, about a minute: not yet in the dark, in a storm or against the 3:55 clock; the caps in step 4 are our choice. `road-now.json` goes to `main` because the app is built from there. Wyoming's and the Cottonwoods' pages can be read as text.
- **Rows cover one day:** the app and `brief_check.py` take the newest row (by `issued` and `time`) that covers a day, so a longer one would stand for the days after.
- **Three I-70 resorts:** the Dec 21 GO named Winter Park and Snowmass, and the switch went to Copper, which a check of only the named resorts would never have read.
- **Late start:** past 5:30 he has left. The hour is our choice. A leave time under 10 minutes off is printed as `now`.
- **Which calls (Aybars, Dec 23):** GO days only, "since that is usually decided the night before and just confirmed in the morning (or decided for what resort since often times the CO resorts closest to Denver are dependent on just small differences)". So the evening settles a Colorado WATCH, and a GO is checked every day it covers, saying so when its best day is another.
- **"Just as good" (our choice, Dec 23, not tested):** 1" because a gauge's depth is read to the inch and jitters; to noon because he often leaves then on a weekday. It never moves the pick, only names the report to look at.
- **Alerts on the Aspen drive:** Glenwood Canyon and CO-82 at Basalt are asked in `early_check.py`, not in the app's list (`app_days.py` `ROUTES`), which would change the app's page. With Vail Pass and Snowmass they reach each NWS forecast zone past Vail; a small warning drawn between the points (a snow squall) can still be missed.
- **Stake cams (Aybars, Dec 23):** the test on Aspen's two cams is `research/stake_test.py`: Snowmass 6 of 6, all dry mornings, so too thin to call; Highlands failed on its one snowy morning, when the report, taken in the Bowl, had 3" and the board at Cloud Nine none. After it, their player's robots.txt was found to turn Claude away by name, so no run fetches them. Copper, Snowbird and Jackson have never been set beside a report, hence "experimental" and the log. Who may be fetched and why: the header of `stake_cams.py`. The 2" and the time caps are our choice.
- **One page for every stake (Aybars, Dec 23, `DECISIONS.md`):** his OpenSnow favorite cams, tried that evening about 9:50 pm: 40 seconds, legible in two columns at 780 x 800; pictures load only once scrolled to; a click on a cam opens a video player. On it: Snowbird, Jackson Hole, Alta (no label), Aspen Highlands and Steamboat Summit (cleared 4 pm), Copper (4 am), A-Basin (5 am; marks too small and dim), Winter Park (12 pm; `obs.json` has 4 pm). Read at 3:27 am on Dec 24, all eight stakes. A-Basin alone at about 500 wide (one column) is untried. The 5:15 pm update reads the same page before a GO, so the morning's stake can be taken against the same stake the evening before: the only way to the same hours when each is cleared at its own time. It replaces the picture tool of the same evening.
- **A silent day and a failed run look the same.** The evening's plan is written to stand alone for that reason.

**The scheduled run.** A scheduled message into one standing thread of this project, "Check GO days at 4 am" (since Dec 24; a fresh session each time before that), daily at `CRON_TZ=America/Denver 40 3 * * *` (Mountain time, so nothing to change in March), phone notification on. Nothing in the repo has to change when it is switched on or off. Its prompt is below.
- **Why one thread:** the cams page needs a thread connected to his PC. He allowed that once, in this one, on Dec 24.
- **Never mark it resolved:** that probably drops the connection. On Dec 24 a thread resolved the evening before had lost its browser tools at 3:25 am, while one left open read all eight stakes at 3:27. The cause is not proven.
- **His PC must be on with the Claude app open.** Otherwise the check falls back to `stake_cams.py`.
- **Next test:** a silent stakes reading in that thread, once, Dec 25 at 3:28 am. If it fails: a scheduled task tied to his PC instead.

The prompt (this is the copy; the live scheduled message is updated to match it after the merge, not before):

> This is the Storm Chaser early check for today (America/Denver). It must be quiet on most days. Work from the files, not from what earlier mornings in this thread said.
> 1. Attach the GitHub repository tefla1337/Storm-chaser with push access if it isn't attached, and get a fresh copy of its main branch (pull, or clone again if the folder is gone). If it can't be attached, try once more, then clone the public repository and go on without pushing.
> 2. From the clone's root, run `python3 pipeline/early_check.py` before reading anything else. If its first line starts with CHECK or with "STOP: no GO covers today", open the project memory if you can and look for a `Decision log row:` line whose days include today; if it is stamped later than that region's latest row for today in `live/decisions.csv` (latest by `issued` and `time`, not the lowest line), append it there as `pipeline/SCAN.md` Write step 3 says (it trims anything personal from the note), run the command again and use its new first line. If the line is then a STOP, end now: post no message, commit and push nothing, and end the turn silently. If the command fails, or its first line is neither STOP nor CHECK, that is not a STOP: go to step 3 and use that file's "If something is missing".
> 3. On CHECK, read `pipeline/SCAN-EARLY.md` and follow it exactly. He reads your message in bed at about 3:55 am and may drive on it: post it in this thread by then, as one short message in that file's shape, before you log anything or write the app's words.
> 4. Then log, save, check and push to main as the file says. Post nothing more unless the push failed.
> Never mark this thread resolved, on a STOP day either: it holds the connection to his PC. Never post a connect card at this hour.
> Work alone: no browser but the pages `SCAN-EARLY.md` names (if it names none, no browser), no questions to him, no other workflow than the one the file names, no pull request.

## Expert log
- So experts can be scored (Aybars, Dec 17 2026).
- Why `url` comes from IEM: its time follows the local issue line and can differ from the path's.

## Method version
- Aybars, Dec 17 2026. Labels are there so a change of method or model splits the scores instead of mixing into them. The scorer prints counted rows by both.
- Why bump when unsure: a needless bump splits a group, a missed one mixes two. The exact files behind any brief are in its footer's `main` commit.
- **Log** (one line per version, newest last):
  - `m1`, from 2026-12-17: the method on `main` at `55ec73c` (the PR that added this section changed no
    playbook file and no amount). Blank labels print as "before versioning" on rows issued before it, "unlabelled" after.
  - `m2`, from 2026-12-22 (PR 104's merge commit; correct the date if it merges later): the scan reads OpenSnow's Daily
    Forecast table (§1), and an `opensnow-model` row is built from it (Write step 4). No rule card changed.
  - `m3`, from 2026-12-22 (the merge commit of the PR that added `pipeline/nws_rows.py`; correct the date if it merges
    later): an NWS total (§2) and an `nws` row (Write step 4) come from the grid's 6 h steps, not the text periods. No rule
    card changed.
  - `m4`, from 2026-12-22 (the merge commit of the PR that added `fcst_point` to `pipeline/flow.json`; correct the date
    if it merges later): the NBM and NWS numbers read (§1) for Copper, A-Basin and Winter Park are at the resort, not at
    the plume site 6 to 8 km off. No rule card changed. (The later `gauge_check` read is no bump: only the scorer uses it.)
  - `m5`, from 2026-12-22 (the merge commit of the PR that added `pipeline/brief_check.py`; correct the date if it merges
    later): single-morning rows for day trips (Write step 4) and a new card, "NBM calling 6" to under 12" the day before"
    (`model-trust.md`). No existing card's Rule, When, Do or Status changed.
  - `m6`, from 2026-12-22 (the merge commit of the PR that added `pipeline/fam_total.py`; correct the date if it merges
    later): the Utah Snow Ensemble's family amounts between two mornings (§1) come from the saved pixel readings, not from
    the picture by eye. No rule card changed.
  - `m7`, from 2026-12-23 (the merge commit of the PR that added the split check to `pipeline/fam_total.py`; correct the date if it
    merges later): a new card, "ECMWF and GEFS far apart, 3 to 8 days out" (`model-trust.md`). No existing card changed.
  - `m8`, from 2026-12-23 (the merge commit of the PR that added `pipeline/snow_hours.py`; correct the date if it merges
    later): the short-range look (§1) can read HRRR and NBM snow by the hour from `flow` `latest/hours.md`. No rule card changed.
  - `m9`, from 2026-12-23 (the merge commit of the PR that added `band_score.py --range`; correct the date if it merges
    later): a 6"+ total first due 4 to 9 mornings out starts its range from past storms' widths by distance and size
    (a new card, "Ranges widen with distance", `model-trust.md`). No existing card changed.
  - `m10`, from 2026-12-23 (the merge commit of the PR that settled ten open points in this file's steps; correct the date if it merges later): the newest NWS
    discussion is read, updates included, and Seth on one trigger (§1); lookalikes may be named to 10 days out (§2); a row's `end` is the day before its
    last report, and `start` is today when only tomorrow's is left (Write step 4), which moves the logged water, not the snow. No rule card changed.
  - `m11`, from 2026-12-24 (the merge commit of the PR that added `pipeline/owed.py`; correct the date if it merges later): every resort with 3"+ for a storm in NBM, the NWS
    or an ensemble family gets a row (Write step 4), so the logged rows hold more low calls than before. No rule card changed.
  - `m12`, from 2026-12-24 (the merge commit of the PR that added `pipeline/three_way.py`; correct the date if it merges later): at five resorts the next morning's number starts from
    the average of NBM, HRRR and the Utah RRFS chart, not from NBM (§1, §2; a new card, "Tomorrow morning's number", with a pointer in "Inside 60 hours" and "NBM calling 6" to under 12"", `model-trust.md`).
- Not `research/PLAN.md` §7's replay `method` (`pb-<main SHA>+<model ID>`): that labels replay rows by playbook
  copy; here `m…` maps to its `main` SHA in this log, and `writer`'s model is the same model ID shortened.
