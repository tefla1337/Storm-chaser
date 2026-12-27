#!/usr/bin/env python3
"""Makes the web app's GO-day page (app/ `#go`) at the early check: live/early.json, from pipeline/SCAN-EARLY.md "The page".

  early_page.py start DIR                 right after the gate says CHECK, in the background: every reading the page has, into DIR; prints them, and what is missing
  early_page.py finish DIR [--pic SITE=FILE@LEFT,TOP,WIDTH,HEIGHT ...]      after DIR/words.json is written: live/early.json, and what is wrong with the words
Only for a call on Winter Park, Copper or A-Basin (early_check.I70): the page is about that drive. For any other pick `start` says so, and the message stands alone.
What every field means, and how the write-up must read: app/app.js, "the morning of a GO day". Needs numpy and pygrib (the snow, the skiing and the drive) and Pillow (pictures).

START runs each reading (PARTS) as its own process and stops waiting after WAIT seconds: a slow or broken one is left out and named, and never holds the message.
  gauges     early_check.gauge_rows(): depth since 4 pm; A-Basin's is the higher of its two
  coming     snow_hours.coming(), the numbers behind "Still to come today": the hours held on branch `flow`, topped up here from NOAA, so it needs no `flow` run
  ski        ski_day.py on the newest HRRR run and the lift lists on branch `summit-wind`
  drive      app_drive.py; run again by `finish`, so that COtrip's reading (live/road-now.json) made since then is in it
  alerts     the NWS's on the way to these three, in force between now and 6 pm
  avalanche  avalanche.py at the pick
FINISH adds what a script can't: words.json {call, site, why, read [two paragraphs], ski}. The rest it works out:
  just as good   SCAN-EARLY.md step 5's rule, by its own numbers: no more than CLOSE inches behind the pick at the gauges, and by noon in HRRR and in NBM, each on its own. A number
                 missing: nothing is said. words.json may hold "rival": null to leave it out, or a sentence of its own.
  the stakes     live/stakes.csv: this morning's rows by eye less last evening's, as "The stake" says (this low less that high, to this high less that low)
  pictures       cut out of this run's own screenshots, WIDE pixels across, and kept inside live/early.json: one file, so a picture can never belong to another morning
It writes no page (NO PAGE, exit 1) from words that can't be drawn or from another morning's readings. Otherwise it always does: a rule broken by the words is printed, not fatal, because at 3:50 a page with a long paragraph beats none.
--pick, on `start`, rehearses a morning with no GO. --now, on both, rehearses a past morning: NOAA's runs as posted by then; alerts and the avalanche rating can't be read back and are left out. --out: another file than live/early.json.
Tests: test_early_page.py.
"""
import argparse
import base64
import csv
import datetime as dt
import io
import json
import os
import pathlib
import re
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app_data as ad  # noqa: E402
import early_check as ec  # noqa: E402
import score_forecasts as sf  # noqa: E402

MT, UTC, ROOT = ec.MT, ec.UTC, HERE.parent
WAIT, AGAIN = 170, 45            # seconds: for all of `start`'s readings; for the drive once more in `finish`
CLOSE, WIDE = 1, 360
MOST = 0.4                       # of a screenshot: a bigger cut than this is not one stake
RUN_AGE = dt.timedelta(minutes=84)      # a rehearsal: how long after its start an HRRR run is taken as posted through 3 pm (snow_hours.py: 77 to 86)
REPORT = {"CO070": ("Copper's report", "https://www.coppercolorado.com/the-mountain/conditions-weather/snow-report"),
          "SCEC2": ("A-Basin's report", "https://www.arapahoebasin.com/snow-report/"),
          "CABTP": ("Winter Park's report", "https://www.winterparkresort.com/the-mountain/mountain-report")}
SLUG = {"CABTP": "Winter Park", "CO070": "Copper", "SCEC2": "A-Basin"}
WAY = ("Floyd Hill", "Eisenhower Tunnel", "Vail Pass", "Berthoud Pass")      # app_days.ROUTES' places on these three drives
ROAD = ("day", "denver", "trips", "table", "spots", "look")                  # of drive.json, what the page reads
FEEDS = ("flow", "summit-wind")


def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%MZ")


def hour(t):
    t = t.astimezone(MT)
    return f"{t.hour % 12 or 12} {'am' if t.hour < 12 else 'pm'}"


def put(path, x):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def paragraphs(x):
    """words.json's `read` as the list the page draws; one string is cut at its blank lines."""
    return [p.strip() for p in (re.split(r"\n\s*\n", x) if isinstance(x, str) else x or []) if p.strip()]


def held(d, name):
    try:
        return json.loads((d / f"{name}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


# ------------------------------------------------------------------ the readings, each a process of its own
def gauges(d, now, live):
    rows = ec.gauge_rows(list(ec.I70), now)
    if not rows or not any(x["last"] for x in rows):
        raise RuntimeError("no gauge answered" if rows is None else "no reading in the last 4 hours")
    return {"to": hour(max(x["last"] for x in rows if x["last"])),
            "in": {c: max((x["depth"] for x in rows if x["site"] == c and x["depth"] is not None), default=None) for c in ec.I70}}


def coming(d, now, live):
    import snow_hours as sh
    root, t = d / "flow", now.astimezone(UTC).replace(tzinfo=None)
    try:
        sh.fetch(root, t, sh.sources())
    except Exception as e:  # noqa: BLE001  what `flow` held still counts
        print(f"snow still to come: not topped up from NOAA ({type(e).__name__}: {e})")
    a, read, ends = sh.coming(sh.load(root), t)
    if not any(read[c] for c in ec.I70):
        raise RuntimeError("no model has every hour to 4 pm")
    out = {}
    for c in ec.I70:
        got = read[c] or {}
        if len(got) < len(sh.MODELS):           # one model alone is never put as what will happen (snow_hours.py)
            out[c] = {"more": None, "tapers": None, "noon": {m: v[2] for m, v in got.items()}, "why": f"only {sh.MODELS[min(got)]} read" if got else "neither model read"}
            continue
        by = {"9": [v[1] for v in got.values()], "12": [v[2] for v in got.values()], "16": [v[2] + v[3] for v in got.values()]}
        out[c] = {"more": {k: [sh.half(min(v)), sh.half(max(v))] for k, v in by.items()}, "tapers": re.sub("^No real snow through 4 pm", "No real snow", re.sub("^Tapers ", "", ends[c])), "noon": {m: v[2] for m, v in got.items()}}
    return {"from": sh.clock(a), "resorts": out}


def ski(d, now, live):
    import ski_day as sd
    rows, looks = [], []
    for f in sorted((d / "lifts").glob("status-*.csv")):
        rows += csv.DictReader(io.StringIO(f.read_text(encoding="utf-8")))
    rows = [r for r in rows if r["fetched_utc"] <= iso(now)] or rows       # a rehearsal from before the lists were kept: the first ones
    for r in csv.DictReader(io.StringIO((d / "lifts" / "log.csv").read_text(encoding="utf-8"))):
        if r["status"] == "ok" and r["resort"] in SLUG.values():
            looks.append(r["fetched_utc"])
    if not rows:
        raise RuntimeError("no lift list")
    seen = max([x for x in looks if x <= iso(now)] or [min(looks)])
    day = now.astimezone(MT).date()
    run = None if live else (now - RUN_AGE).astimezone(UTC).replace(minute=0, second=0, microsecond=0)
    run, got = sd.read(day, run)
    return {"say": None, "run": iso(run), "lists": f"{ad.when(seen).astimezone(MT):%F}", "resorts": {s: sd.resort(s, *got[s], rows, {}) for s in got}}


def drive(d, now, live):
    import app_drive
    return app_drive.drive(d / "drive", now, wait=0 if live else app_drive.WAIT) and None        # its own file is the answer


def alert(x, now):
    """One alert as the page shows it. x: a row of early_check.alert_rows()."""
    a, b = (ad.when(x[k]).astimezone(MT) for k in ("from", "to"))
    day = lambda t: "" if t.date() == now.astimezone(MT).date() else f" {t:%a}"  # noqa: E731
    clock = lambda t: f"{t.hour % 12 or 12}{f':{t:%M}' if t.minute else ''} {'am' if t.hour < 12 else 'pm'}"  # noqa: E731
    what = x["event"].capitalize() + (f" from {clock(a)}{day(a)}" if a > now else "") + f" until {clock(b)}{day(b)}"
    m = re.search(r"(additional |total )?snow accumulations?(?: of)?(?: (up to))?(?: between)? (\w+)(?: (?:and|to) (\w+))? inch", x["said"], re.I)
    n = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
    num = lambda w: n.get(w.lower(), w if w.isdigit() else None)  # noqa: E731
    more = None
    if m and num(m[3]) and (not m[4] or num(m[4])):
        more = (("up to " if m[2] else "") + num(m[3]) + (f"–{num(m[4])}" if m[4] else "") + '"' + (" more" if (m[1] or "").lower().startswith("add") else ""))
    return {"what": what, "where": ", ".join([p for p in WAY if p in x["on"]] + [SLUG[c] for c in ec.I70 if c in x["at"]]), "more": more}


def alerts(d, now, live, get=ec.days.get_alerts):
    if not live:
        raise RuntimeError("a past morning's can't be read back")
    # alert_rows() makes one row of an event and its times. Zones that share them can have their own amounts, so here the zone's text is part of the event
    apart = lambda *at: [p | {"event": f"{p['event']}\0{p.get('description') or ''}"} for p in get(*at)]  # noqa: E731
    rows, gaps, _ = ec.alert_rows({"colorado": list(ec.I70)}, now, apart)
    end, same = dt.datetime.combine(now.astimezone(MT).date(), dt.time(18), MT), {}
    for x in rows:
        if ad.when(x["from"]) < end:
            x["event"] = x["event"].split("\0")[0]
            y = alert(x, now)
            old = same.setdefault((y["what"], y["more"]), x)
            if old is not x:
                old["on"], old["at"] = old["on"] + x["on"], old["at"] + x["at"]
    return {"list": [y for x in same.values() if (y := alert(x, now))["where"]], "gaps": gaps}


def avalanche(d, now, live):
    if not live:
        raise RuntimeError("a past morning's can't be read back")
    import avalanche as av
    zones, known, out = av.fetch(), av.sites(), {}
    for c in ec.I70:
        said = av.line(c, *known[c], zones, now)
        m = re.search(r": (\w+) \((\d) of 5", said)
        out[c] = {"level": int(m[2]), "word": m[1].capitalize(), "where": f"backcountry near {SLUG[c]}", "warning": (re.search(r"shows an avalanche (warning|watch)", said) or [None, None])[1]} if m else None
    if not any(out.values()):
        raise RuntimeError("no rating in force")
    return out


PARTS = {f.__name__: f for f in (gauges, coming, ski, drive, alerts, avalanche)}
NEEDS = {"gauges": "The gauges", "coming": "Snow still to come", "ski": "Wind, cold, light and lifts", "drive": "The drive", "alerts": "NWS alerts", "avalanche": "The avalanche rating"}


def feeds(d):
    """The two branches the readings start from, into d/flow and d/lifts. One git call: two shallow fetches at once refuse each other."""
    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], check=True, capture_output=True, timeout=60).stdout  # noqa: E731
    (d / "flow" / "hours").mkdir(parents=True, exist_ok=True)
    (d / "lifts").mkdir(exist_ok=True)
    try:
        git("fetch", "-q", "--depth", "1", "origin", *(f"+{b}:refs/remotes/origin/{b}" for b in FEEDS))
    except (OSError, subprocess.SubprocessError) as e:
        print(f"branches {' and '.join(FEEDS)} not refreshed ({type(e).__name__}): using what this clone has")
    for branch, folder, to in (("flow", "hours", d / "flow"), ("summit-wind", "lifts", d)):
        try:
            tar = git("archive", f"origin/{branch}", folder)
            subprocess.run(["tar", "x", "-C", str(to)], input=tar, check=True)
        except (OSError, subprocess.SubprocessError) as e:
            print(f"branch {branch} not read ({type(e).__name__})")


def run(d, names, now, live, wait):
    """Runs these readings side by side. {name: why it failed}, None when it is in d."""
    stamp, jobs, bad = [] if live else ["--now", iso(now)], {}, {}
    for n in names:
        (d / f"{n}.json").unlink(missing_ok=True)
        log = open(d / f"{n}.log", "w", encoding="utf-8")
        jobs[n] = subprocess.Popen([sys.executable, __file__, "part", str(d), n, *stamp], stdout=log, stderr=subprocess.STDOUT)
        log.close()
    end = time.monotonic() + wait
    for n, j in jobs.items():
        try:
            j.wait(max(0.1, end - time.monotonic()))
        except subprocess.TimeoutExpired:
            j.kill()
            j.wait()
            bad[n] = f"not done in {wait} s"
            continue
        if j.returncode:
            last = [x for x in (d / f"{n}.log").read_text(encoding="utf-8", errors="replace").splitlines() if x.strip()]
            bad[n] = last[-1][:200] if last else "failed"
    return bad


def road(d, day):
    x = held(d / "drive", "drive")
    return {k: x[k] for k in ROAD} if x and x["day"] == day else None


def table(path):
    """The log's rows; none when the file is missing or can't be read: it never costs the page."""
    try:
        return list(ad.rows(path))
    except (OSError, ValueError, csv.Error) as e:
        print(f"{path.name} not read ({type(e).__name__})")
        return []


# ------------------------------------------------------------------ what finish works out
def behind(a, b):
    """Is b no more than CLOSE behind a? None when either is missing."""
    return None if a is None or b is None else a - b <= CLOSE


def as_good(pick, deep, noon):
    """The other I-70 resorts that are just as good as the pick. deep: {site: gauge inches}; noon: {site: {model: inches by noon}}."""
    out = []
    for c in ec.I70:
        if c == pick:
            continue
        got = [behind(deep.get(pick), deep.get(c))] + [behind((noon.get(pick) or {}).get(m), (noon.get(c) or {}).get(m)) for m in ("hrrr", "nbm")]
        if all(got):
            out.append(c)
    return out


def our_number(main, day):
    """Our own number for Winter Park on this morning's report, or None: SCAN-EARLY.md step 5."""
    got = [r for r in table(main / "live" / "forecasts.csv") if r["site"] == "CABTP" and r["source"] in ("system-day", "system") and r["snow_from"] == r["snow_to"] == day and r["snow_ml"] and r["issued"] < day]
    best = max(got, key=lambda r: (r["issued"], r["source"] == "system-day"), default=None)
    return best and f"{float(best['snow_ml']):g}"


def rival(pick, good, number=None):
    """The page's line on the resort that is just as good, or None. Whose report decides, and by when: SCAN-EARLY.md step 5."""
    if not good:
        return None
    say = lambda c, text, by: {"name": SLUG[c], "site": c, "say": text, "button": REPORT[by][0], "url": REPORT[by][1]}  # noqa: E731
    also = [SLUG[c] for c in good[1:]]
    if pick != "SCEC2" and good[0] != "SCEC2":              # Copper against Winter Park
        c = good[0]
        rule = (f": Copper if its Overnight shows more than our {number}\" for Winter Park" if c == "CO070" else f": stay with Copper if its Overnight shows at least our {number}\" for Winter Park") if number else ""
        text = f"{SLUG[c]} is just as good. {'Its' if c == 'CO070' else 'Copper' + chr(39) + 's'} 5:00 report decides, before Empire{rule}."
        return say(c, text + "".join(f" {n} is just as good too." for n in also), "CO070")
    c = "CO070" if pick == "SCEC2" and "CO070" in good else good[0]
    others = [SLUG[x] for x in good if x != c]
    return say(c, f"{SLUG[c]} is just as good. Check its report before Empire; not up, stay with {SLUG[pick]}." + "".join(f" {n} is just as good too." for n in others), c)


def clock(text):
    m = re.search(r"(\d{1,2}):(\d\d)", text or "")
    return m and f"{(int(m[1]) - 1) % 12 + 1}:{m[2]} {'am' if int(m[1]) < 12 else 'pm'}"


def stakes(rows, day):
    """({site: {"in": [low, high], "since"}}, the pictures' time). Only a stake read this morning. since None: what the snow on the board dates from isn't known."""
    last, out, at = {}, {}, None
    for r in rows:
        if r["morning"] == day:
            last[r["resort"], {"afternoon": "pm", sf.SHORT: "pm"}.get(sf.run_of(r), sf.run_of(r))] = r
    for c, name in SLUG.items():
        new, old = (next((r for (slug, by), r in last.items() if by == run and slug.replace("-", "").replace(" ", "").lower() == name.replace("-", "").replace(" ", "").lower()), None) for run in ("5am", "pm"))          # last evening's: the short update of 4:35 pm reads them ("pm+16:41"), the afternoon one did until Dec 27 2026
        if not new or not new["low"] or not new["high"]:
            continue
        lo, hi, at = int(new["low"]), int(new["high"]), max(at or "", new["read_at"])
        since = None if (new["since"] or "unknown").strip().lower() == "unknown" else new["since"].strip()
        if old and old["low"] and old["high"] and hi >= int(old["low"]):        # lower than last evening: cleared since, so nothing is taken off
            lo, hi, since = max(0, lo - int(old["high"])), hi - int(old["low"]), clock(old["read_at"]) or since
        out[c] = {"in": [lo, hi], "since": since}
    return out, clock(at)


def picture(spec):
    """(site, data: address of a small JPEG) from SITE=FILE@LEFT,TOP,WIDTH,HEIGHT."""
    from PIL import Image
    m = re.fullmatch(r"(\w+)=(.+)@(\d+),(\d+),(\d+),(\d+)", spec)
    if not m or m[1] not in SLUG:
        raise ValueError(f"not SITE=FILE@LEFT,TOP,WIDTH,HEIGHT: {spec}")
    x, y, w, h = map(int, m.groups()[2:])
    with Image.open(m[2]) as im:
        if w < 40 or h < 40 or x + w > im.width or y + h > im.height:
            raise ValueError(f"{m[1]}: outside the {im.width} x {im.height} screenshot, or too small")
        if w * h > MOST * im.width * im.height:
            raise ValueError(f"{m[1]}: a cut of {w} x {h} is too much of the screenshot for one stake")
        im = im.convert("RGB").crop((x, y, x + w, y + h))
    if w > WIDE:
        im = im.resize((WIDE, round(h * WIDE / w)))
    out = io.BytesIO()
    im.save(out, "JPEG", quality=72)
    return m[1], "data:image/jpeg;base64," + base64.b64encode(out.getvalue()).decode()


ROADS = re.compile(r"cotrip|check (the |your )?(road|pass|route|drive)|look at the road|before you (go|leave), (check|look)|roads? (is|are|look) (fine|clear|good)", re.I)
GENERIC = re.compile(r"models can be wrong|always (some )?uncertain|ski with a partner|tree wells?|use caution|drive safe|be careful|stay safe|conditions (can|may) change", re.I)


def wrong(words, page):
    """What the write-up breaks of app.js's rules, in plain words."""
    said, out = " ".join(words.get("read") or []), []
    n = len(said.split())
    if page["pick"]["call"] == "GO" and not 80 <= n <= 110:
        out.append(f"the write-up has {n} words; 80 to 110")
    everything = " ".join([said, words.get("ski") or "", words.get("why") or ""])
    for rule, why in ((ROADS, "sends him to look at the road himself, or calls it fine"), (GENERIC, "is a generic warning")):
        if m := rule.search(everything):
            out.append(f'"{m[0]}" {why}')
    if "—" in everything:
        out.append("a long dash: use a comma or a full stop")
    known = {f"{x:g}" for r in page["resorts"] for v in ([r["gauge_in"]] if r["gauge_in"] is not None else [], *(r["more"] or {}).values(), (r["stake"] or {}).get("in", [])) for x in v}
    odd = [x for x in re.findall(r'(\d+(?:\.\d+)?)"', said) if f"{float(x):g}" not in known]
    if odd:
        out.append(f"inches that are nowhere on the page: {', '.join(x + chr(34) for x in odd)}")
    return out


def build(d, main, now, words, pics=()):
    """(the page's file, [what is wrong or missing, in words])."""
    t, notes = now.astimezone(MT), []
    day, got = f"{t:%F}", {n: held(d, n) for n in PARTS}
    pick = words["site"]
    if pick not in SLUG:
        raise SystemExit(f"no page for {pick}: only {', '.join(SLUG)}")
    deep, still = (got["gauges"] or {}).get("in", {}), (got["coming"] or {}).get("resorts", {})
    by_eye, at = stakes(table(main / "live" / "stakes.csv"), day)
    off = words.get("call", "GO") != "GO"
    late = t + ec.SEND > dt.datetime.combine(t.date(), ec.LEAVE[pick], MT)
    page = {"v": 1, "day": day, "asof": iso(now), "pick": {"call": words.get("call", "GO"), "name": SLUG[pick], "site": pick, "leave": "now" if late else f"{ec.LEAVE[pick]:%-H:%M}", "why": words.get("why") or None},
            "rival": None, "stakes": {"at": at}, "read": words.get("read") or [], "gauge": ["4 pm", (got["gauges"] or {}).get("to")], "from": (got["coming"] or {}).get("from"),
            "resorts": [{"site": c, "name": SLUG[c], "gauge_in": deep.get(c), "more": (still.get(c) or {}).get("more"), "tapers": (still.get(c) or {}).get("tapers"), "stake": by_eye.get(c)}
                        for c in (pick, *(x for x in ec.I70 if x != pick))]}
    if not off:
        if isinstance(words.get("rival"), str):
            good = [c for c in ec.I70 if c != pick and SLUG[c] in words["rival"]]
            page["rival"] = good and rival(pick, good) | {"say": words["rival"]} or None
        elif "rival" not in words:
            page["rival"] = rival(pick, as_good(pick, deep, {c: x.get("noon") for c, x in still.items()}), our_number(main, day))
    if words.get("example"):
        page["example"] = words["example"]
    for spec in pics:
        try:
            site, data = picture(spec)
            next(r for r in page["resorts"] if r["site"] == site)["pic"] = data
        except Exception as e:  # noqa: BLE001  a picture never costs the page
            notes.append(f"picture left out: {e}")
    if got["ski"]:
        import ski_day as sd
        page["ski"] = got["ski"] | {"say": words.get("ski") or None}
        for r in page["resorts"]:
            new = sd.fresh(r)
            page["ski"]["resorts"][r["site"]]["slides"] = new is not None and new >= sd.SLIDES
    else:
        page["ski"] = None
    page["road"] = road(d, day)
    page["drive"] = {"alerts": (got["alerts"] or {}).get("list") or []}
    page["avalanche"] = (got["avalanche"] or {}).get(pick)
    look = (page["road"] or {}).get("look")
    unread = [f"{SLUG[c]}'s stake" for c in SLUG if c not in by_eye]
    unread = ["Any stake"] if len(unread) == len(SLUG) else unread
    unread += [NEEDS[n] for n in ("gauges", "coming", "ski", "alerts") if not got[n]] + [NEEDS["drive"]] * (not page["road"]) + [NEEDS["avalanche"]] * (not page["avalanche"])
    unread += [f"Alerts for {g}" for g in (got["alerts"] or {}).get("gaps", [])] + ["Road cameras and closures"] * bool(page["road"] and not look)
    page["unread"] = unread + ["Any resort's morning report"]
    return page, notes + wrong(words, page)


def show(d, now):
    """What `start` read, for the run to write from."""
    got, day = {n: held(d, n) for n in PARTS}, f"{now.astimezone(MT):%F}"
    deep, still, ski_ = (got["gauges"] or {}).get("in", {}), (got["coming"] or {}).get("resorts", {}), (got["ski"] or {}).get("resorts", {})
    q = lambda x: "not read" if x is None else f'{x:g}"'  # noqa: E731
    for c, name in SLUG.items():
        s, k = still.get(c) or {}, ski_.get(c)
        more = s.get("more")
        print(f"- {name}: gauge {q(deep.get(c))} deeper since 4 pm; " + ("still to come, HRRR and NBM: " + ", ".join(f"by {h} {a:g}–{b:g}\"" for h, (a, b) in zip(("9 am", "noon", "4 pm"), more.values())) + f"; tapers {s['tapers']}" if more else f"still to come: {s.get('why', 'not read')}"))
        if s.get("noon"):
            print("    by noon, each model: " + ", ".join(f"{m.upper()} {v:.1f}\"" for m, v in s["noon"].items()))
        if k:
            print(f"    on top 9 am to 3 pm: {k['temp'][0]} to {k['temp'][1]}°F, feels {k['mostly']}° mostly, {k['feels']}° at {k['feels_at']}; wind {k['mph'][0]} to {k['mph'][1]} mph from the {k['from']}, most at {k['peak']}"
                  f"{', rough: this wind is poorly known here' if k['rough'] else ''}; light: {k['light'].lower()}; holds: {k['hold']['word']}")
    if r := road(d, day):
        print(f"- Denver: {(r['denver'] or {}).get('says')}")
        for c in SLUG:
            print(f"- up to {SLUG[c]}: {r['trips'][c]['up']['says']}")
    for x in (got["alerts"] or {}).get("list", []):
        print(f"- {x['what']}{', ' + x['more'] if x['more'] else ''}. {x['where']}")
    for c, x in (got["avalanche"] or {}).items():
        print(f"- avalanche near {SLUG[c]}: {x['word'] + ', ' + str(x['level']) + ' of 5' if x else 'no rating'}" + (f"; the feed also shows an avalanche {x['warning']}" if x and x["warning"] else ""))


def start(d, now, live, main, pick=None):
    for n in (*PARTS, "words", "morning", "drive/drive"):          # first of all: an earlier morning's readings never outlive a `start` that stops early
        (d / f"{n}.json").unlink(missing_ok=True)
    why, calls = (None, {"colorado": {"site": pick}}) if pick else ec.gate(main, now)
    call = calls.get("colorado")
    if why or not call or call["site"] not in SLUG:
        print(f"NO PAGE: {why or 'the call names no I-70 resort first'}. The message stands alone.")
        return 0
    d.mkdir(parents=True, exist_ok=True)
    put(d / "morning.json", f"{now.astimezone(MT):%F}")
    t0 = time.monotonic()
    feeds(d)
    bad = run(d, PARTS, now, live, WAIT)
    put(d / "words.json", {"call": "GO", "site": call["site"], "why": None, "read": ["", ""], "ski": ""} | ({"example": "A rehearsal on real readings"} if pick else {}))
    print(f"READ in {time.monotonic() - t0:.0f} s, for {SLUG[call['site']]}:")
    show(d, now)
    for n, x in bad.items():
        print(f"- NOT READ: {NEEDS[n]} ({x})")
    deep, still = (held(d, "gauges") or {}).get("in", {}), (held(d, "coming") or {}).get("resorts", {})
    if x := rival(call["site"], as_good(call["site"], deep, {c: v.get("noon") for c, v in still.items()}), our_number(main, f"{now.astimezone(MT):%F}")):
        print(f"- {x['say']}")
    print(f"\nWrite {d / 'words.json'} (rules: app/app.js, \"the morning of a GO day\"), then: python3 pipeline/early_page.py finish {d}")
    return 0


def unusable(words):
    """Why no page can be drawn from words.json, or None."""
    if not isinstance(words, dict):
        return "words.json is missing or not valid JSON"
    if words.get("site") not in tuple(SLUG):
        return f"words.json's site must be one of {', '.join(SLUG)}"
    if str(words.get("call", "GO")).upper() not in ("GO", "SKIP"):
        return "words.json's call must be GO or SKIP"
    read = words.get("read")
    if not (read is None or isinstance(read, str) or isinstance(read, list) and all(isinstance(p, str) for p in read)):
        return "words.json's read must be a list of paragraphs"
    if any(not isinstance(words.get(k), (str, type(None))) for k in ("why", "ski", "rival", "example")):
        return "words.json's why, ski and rival must each be one piece of text"
    return None


def finish(d, now, live, main, pics, out):
    words = held(d, "words")
    why = unusable(words)
    if not why and (of := held(d, "morning")) != f"{now.astimezone(MT):%F}":
        why = f"the readings in {d} are {'from ' + of if of else 'of no known morning'}: run `start` first"
    if why:
        print(f"NO PAGE: {why}. The message stands alone.")
        return 1
    words = words | {"call": words.get("call", "GO").upper(), "read": paragraphs(words.get("read"))}
    if live or not (d / "drive" / "drive.json").exists():
        run(d, ["drive"], now, live, AGAIN)            # the state's list and the cameras, read since `start`; a failure leaves the first one
    page, notes = build(d, main, now, words, pics)
    out.parent.mkdir(parents=True, exist_ok=True)
    put(out, page)
    print(f"WROTE {out} ({out.stat().st_size // 1024} KB)" + "".join(f"\n- fix if there is time: {x}" for x in notes))
    return 0


def main_(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("do", choices=("start", "finish", "part"))
    ap.add_argument("dir", type=pathlib.Path)
    ap.add_argument("part", nargs="?", choices=tuple(PARTS))
    ap.add_argument("--now", type=ad.when)
    ap.add_argument("--pick", choices=tuple(SLUG), help="start: rehearse with this resort, whatever the log says; the page then says it is a rehearsal")
    ap.add_argument("--pic", action="append", default=[])
    ap.add_argument("--out", type=pathlib.Path, default=ROOT / "live" / "early.json")
    a = ap.parse_args(argv)
    now, live = a.now or dt.datetime.now(UTC), not a.now
    if a.do == "part":
        x = PARTS[a.part](a.dir, now, live)
        if x is not None:
            put(a.dir / f"{a.part}.json", x)
        return 0
    return start(a.dir, now, live, ROOT, a.pick) if a.do == "start" else finish(a.dir, now, live, ROOT, a.pic, a.out)


if __name__ == "__main__":
    sys.exit(main_())
