#!/usr/bin/env python3
"""Buzz Aybars's phone when terrain or a lift opens or closes at Alta or Snowbird while he skis there (Aybars, Dec 31 2026, DECISIONS.md).

What it reads, about every 5 minutes on trip days, one small request a page:
  Snowbird  api.snowbird.com lifts and trails, the feed behind its lift and trail page. Words: open, on_hold, expected, closed.
            It goes back to `expected` after closing time. Trails keep the last day's `open` overnight, so only a change counts.
  Alta      the block of data inside alta.com/lift-terrain-status (its /api/ is closed to robots and is not used): lifts, gates to
            Snowbird, terrain areas, runs. An area says `scheduled` when patrol means to open it.
  The road  posts on UDOT's Cottonwood Canyons page about Little Cottonwood closing or opening, every second look.
What it sends (ntfy.sh; the channel is the secret NTFY_TOPIC if set, else the public one in terrain_watch.json):
  - an opening, at the first look that shows it (lifts that start on time wait for the rundown); a closing or hold, once two looks in a row show it, and not the normal end of the day;
    An area's opening also says how long it was closed, the snow each resort reported since, and where to start (`starts` in terrain_starts.json).
    Closed since: the resort's own stamp when it stopped being open. "Untouched" only when that holds for the whole time: our looks had no gap
    in ski hours, or the stamp shows nothing changed in it. Snow: the change in the resort's season total, left out when we have none that old.
  - an area going from closed to scheduled after the morning rundown: a head start;
  - a rundown at the first look after 9:20 and after noon, so a silent phone means "nothing new" and not "broken";
  - a feed we can't read for 15 minutes, one that looks frozen, or a name that is gone from a list. A page that can't be read never counts as closed.
  A message ntfy won't take waits and is tried again; after two misses it also goes out as a comment on a GitHub issue, which emails him,
  and the job hands over to a new machine: ntfy allows 250 free messages a day per address, and GitHub's machines share theirs.
How it stays up: .github/workflows/terrain_watch.yml. State and every change seen: branch `terrain-watch` (state.json, changes.csv).

Usage: terrain_watch.py due | run --out DIR [--minutes 320] [--hop N] | look
"""
import argparse
import csv
import datetime as dt
import html
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).parent
MT = ZoneInfo("America/Denver")
UA = "terrain-watch/1.0"
BRANCH = "terrain-watch"
REPO = os.environ.get("GITHUB_REPOSITORY", "tefla1337/Storm-chaser")
ALTA = "https://www.alta.com/lift-terrain-status"
BIRD = "https://api.snowbird.com/api/v1/dor/drupal/"
ROAD = "https://cottonwoodcanyons.udot.utah.gov/"
PAGE = {"Alta": ALTA, "Snowbird": "https://www.snowbird.com/the-mountain/mountain-report/lift-trail-report/", "Road": ROAD}
NTFY = "https://ntfy.sh"

MORNING, NOON = dt.time(9, 20), dt.time(12, 0)
EARLY = dt.time(8, 30)     # from here a gate or area that opens, or a lift that comes off hold, buzzes even before the rundown
TOO_LATE = dt.time(16, 0)  # an area or gate that opens after this is no use any more
BLIND_MIN = 15            # a feed unread this long is said out loud
FROZEN_MIN = 180          # Alta's weather block is rewritten about hourly, Snowbird's lift lines about every minute
LATE = {"gate": dt.time(15, 20), "area": dt.time(14, 50), "run": dt.time(14, 50)}      # patrol sweeps from here on: normal, no buzz
LAST_CHAIR_MIN = 10       # a lift that stops this close to its listed closing time is a normal end of the day
SECOND_LOOK_S = 75
KEEP_UNSENT_MIN = 45      # an older buzz would mislead more than help
GAP_MIN = 30              # looks further apart than this, in ski hours, could have missed an opening
UNTOUCHED_IN, UNTOUCHED_H = 3, 12
FIELDS = ["seen_mt", "resort", "name", "was", "now", "listed_mt"]
WORD = {"open": "open", "hold": "on hold", "waiting": "not open yet", "scheduled": "scheduled to open", "closed": "closed"}     # Alta's areas say
                          # "scheduled" from about 5:15 pm the day before (first read Jan 1 2027)
SHUT = tuple(s for s in WORD if s != "open")


class Refused(Exception):
    """The site said no (403, 429). We back off."""


# ---------------------------------------------------------------- reading

def fetch(url, timeout=30):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout) as r:
            return r.read(5_000_000).decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 429):
            raise Refused(f"HTTP {e.code}")
        raise


def clock(text):
    """'15:30' or '3:45 pm' as a time; None if it is neither."""
    m = re.fullmatch(r"\s*(\d{1,2})(?::(\d\d))?\s*([ap]m)?\s*", str(text or ""), re.I)
    if not m:
        return None
    h, mi, half = int(m[1]), int(m[2] or 0), (m[3] or "").lower()
    h = h % 12 + 12 * (half == "pm") if half else h
    return dt.time(h, mi) if h < 24 and mi < 60 else None


def item(status, stamp, close=None, lifts=()):
    """stamp: a mountain time, when the resort last changed this line."""
    return {"s": str(status or "unknown"), "at": f"{stamp:%H:%M}" if stamp else "", "iso": stamp.isoformat() if stamp else "", "close": close.strftime("%H:%M") if close else "", "lifts": list(lifts)}


def alta_time(s):
    return dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").replace(tzinfo=MT)


def read_alta(text):
    mark = "window.Alta = "
    d, _ = json.JSONDecoder().raw_decode(text, text.index(mark) + len(mark))
    ls, out = d["liftStatus"], {}

    def flag(v):
        if not isinstance(v, bool):
            raise ValueError(f"Alta's open is not true or false: {v!r}")
        return "open" if v else "closed"

    def stamp(x):
        try:
            return alta_time(x["updated_at"])
        except (KeyError, TypeError, ValueError):       # an odd stamp costs the stamp, not the list
            return None
    for x in ls["lifts"]:
        out["lift:" + x["name"]] = item(flag(x["open"]), stamp(x), clock(x.get("closing_at")))
        for r in x["runs"]:
            run = out.setdefault("run:" + r["name"], item(flag(r["open"]), stamp(r)))
            run["lifts"].append(x["name"])
    for x in ls["accessGates"]:
        out["gate:" + x["name"]] = item(flag(x["open"]), stamp(x), None, [y["name"] for y in x.get("lifts") or []])
    for x in ls["terrainAreas"]:
        # Only `closed` had been seen when this was written (page read after closing, Dec 31 2026). Another word is passed on as printed.
        out["area:" + x["name"]] = item(str(x["status"]).strip().lower(), stamp(x), None, [y["name"] for y in x.get("lifts") or []])
    c = d["conditions"]
    try:
        snow = [[alta_time(c["dated_at"]).isoformat(), float(c["year_to_date"])]]
    except (KeyError, TypeError, ValueError):
        snow = []           # a weather block without a season total costs the snow line, never the terrain list
    return out, stamp(c), snow


BIRD_WORD = {"on_hold": "hold", "hold": "hold", "expected": "waiting"}


def read_bird_snow(text):
    """[[time, season total]] of its last ten reports, oldest first."""
    return sorted([alta_time(x["date"]).isoformat(), float(x["computed"]["total"])] for x in json.loads(text) if (x.get("computed") or {}).get("total") is not None)


def read_bird(lifts, trails):
    out = {}

    def stamp(x):
        return dt.datetime.fromtimestamp(int(x["updated"]), MT)
    lines = []
    for x in json.loads(lifts):
        lines.append((x.get("waitTime") or {}).get("waitTimeUpdated") or "")
        out["lift:" + x["name"]] = item(BIRD_WORD.get(x["status"], x["status"]), stamp(x), clock(str(x.get("hours") or "").split("-")[-1]))
    for x in json.loads(trails):
        if x["type"] == "alpine_trail":
            lift = (x.get("lift") or {}).get("name")
            out["run:" + x["name"]] = item(BIRD_WORD.get(x["status"], x["status"]), stamp(x), None, [lift] if lift else [])
    return out, dt.datetime.fromisoformat(max(lines).replace("Z", "+00:00")).astimezone(MT) if any(lines) else None


ROAD_WHERE = re.compile(r"SR-? ?210|\bLCC\b|Little Cottonwood|both canyons", re.I)
ROAD_WHAT = re.compile(r"\bclos(?:ed|ure|ing|es)\b|\b(?:re)?open(?:s|ed|ing)?\b|interlodge|\bavalanche\b|uphill (?:traffic )?(?:is )?(?:held|hold)", re.I)


def read_road(text):
    """[(key, post)] of the page's dated posts about Little Cottonwood closing or opening, newest first."""
    t = html.unescape(re.sub(r"<[^>]+>", "\n", re.sub(r"<(script|style)\b.*?</\1>", "", text, flags=re.S)))
    t = re.sub(r"[\s\u200b\xa0]+", " ", t)
    if "Road and Parking Status Updates" not in t:
        raise ValueError("UDOT's page has changed")
    t = t.split("Road and Parking Status Updates", 1)[1]
    posts = re.split(r"(?=\b\d{1,2}:\d\d ?(?:[ap]m)? \d{1,2}/\d{1,2}\b)", t)[1:]
    posts = [re.split(r" View All ", p)[0].strip() for p in posts]
    return [(p[:60], p[:260]) for p in posts if ROAD_WHERE.search(p) and ROAD_WHAT.search(p) and "FORECAST" not in p[:90]]


def look(now, get=fetch, road=True, skip=(), snow=True):
    """{source: {"items"|"posts", "fresh", "snow"} or {"error", "refused"}}; one that fails never stops the others."""
    def bird():
        items, fresh = read_bird(get(BIRD + "lifts"), get(BIRD + "trails"))
        try:
            return items, fresh, read_bird_snow(get(BIRD + "snow-reports")) if snow else []
        except Exception as e:
            print(f"::warning::Snowbird's snow reports: {type(e).__name__}")
            return items, fresh, []
    jobs = {"Alta": lambda: read_alta(get(ALTA)), "Snowbird": bird}
    if road:
        jobs["Road"] = lambda: (read_road(get(ROAD)), None, [])
    out = {}
    for name, job in jobs.items():
        if name in skip:
            continue
        try:
            got, fresh, fell = job()
            out[name] = {"posts" if name == "Road" else "items": got, "fresh": fresh, "snow": fell}
        except Exception as e:
            out[name] = {"error": f"{type(e).__name__}: {e}"[:200], "refused": isinstance(e, Refused)}
    return out


# ---------------------------------------------------------------- deciding

def reading(w, items):
    """One watched thing out of its places on the list. None: none of them is there any more."""
    got = [(k, items[k]) for k in w["any"] if k in items]
    if not got:
        return None
    k, best = next(((k, x) for k, x in got if x["s"] == "open"), got[0])
    lifts = [items["lift:" + x]["s"] for x in best["lifts"] if "lift:" + x in items]
    return {**best, "kind": k.split(":")[0], "reach": not lifts or "open" in lifts}      # a run listed open under a lift that isn't is last night's word


def too_late(r, now):
    """Is a closing at this hour just the end of the day, or an opening no use any more?"""
    t = now.time()
    if r["kind"] != "lift" and r["s"] not in SHUT:
        return t >= TOO_LATE
    if r["kind"] == "lift":
        close = clock(r["close"]) or dt.time(15, 30)
        return now >= now.replace(hour=close.hour, minute=close.minute, second=0, microsecond=0) - dt.timedelta(minutes=LAST_CHAIR_MIN)
    return t >= LATE[r["kind"]]


def say(name, state):
    return WORD.get(state, state)


def how_to(w, r, seen):
    """The way there, from what the two lists say right now."""
    def is_open(key):
        return seen.get(key, {}).get("s") == "open"
    if w["name"] in ("Mineral Basin", "Baldy lift", "Bookends", "Powder Paradise"):
        if is_open("Sugarloaf Pass gate") and is_open("Sugarloaf lift"):
            return "From Alta: Sugarloaf lift, then the Sugarloaf Pass gate (both open)."
        shut = "Sugarloaf Pass gate" if not is_open("Sugarloaf Pass gate") else "Sugarloaf lift"
        side = ["Tram"] * is_open("Tram") + ["Peruvian and the tunnel"] * (is_open("Peruvian lift") and is_open("Peruvian Tunnel"))
        return f"{shut} isn't open, so not from Alta. " + (f"From Snowbird: {' or '.join(side)}." if side else "The tram and the tunnel aren't open either.")
    if w["name"] == "Sugarloaf Pass gate":
        return f"Mineral Basin lift is {say('', seen.get('Mineral Basin', {}).get('s', 'unknown'))}, Baldy lift {say('', seen.get('Baldy lift', {}).get('s', 'unknown'))}."
    if w.get("way"):
        return w["way"]
    if r["lifts"]:
        return "Off " + " or ".join(dict.fromkeys(r["lifts"])) + "."
    return ""


def when(iso):
    return dt.datetime.fromisoformat(iso)


def inches(snow, since, now):
    """Snow the resort reported after `since`, by its season total. None unless a total tells what had fallen by then: one from the hour before,
    or the same one on both sides, or (a little low, so never used to say "none") one from the 3 hours after. None too when no report has come since, or in 12 hours."""
    hour, snow = dt.timedelta(hours=1), [(when(t), n) for t, n in snow]
    before, after = [x for x in snow if x[0] <= since], [x for x in snow if x[0] > since]
    if not after or now - after[-1][0] > dt.timedelta(hours=12):
        return None
    if before and (since - before[-1][0] <= hour or before[-1][1] == after[0][1]):
        base = before[-1][1]
    elif after[0][0] - since <= 3 * hour and after[-1][1] > after[0][1]:
        base = after[0][1]
    else:
        return None
    return max(0, round(after[-1][1] - base))


def why(cfg, w, old, r, seen, snow, hole, now):
    """'Closed since Tue 4 pm, 22" since, untouched. Start with ...' for terrain that just opened; no such line for a plain lift or gate, or after
    a word we don't know. hole: we weren't looking just before this."""
    out = []
    if r["s"] == "open" and (old["kind"] in ("area", "run") or w.get("terrain")) and old.get("since") and not old.get("unsure"):
        since = when(old["since"])
        hours, days = (now - since).total_seconds() / 3600, (now.date() - since.date()).days
        n = inches(snow, since, now)
        if hours < 3:
            m = max(2, round(hours * 60))
            out += [f"Back after {m} minutes."] if old.get("was_open") else []
        elif days > 14:
            out.append("First time open in over two weeks.")
        else:
            day = f"{since:%b %-d}" if days > 5 else f"{since:%a} {since:%-I:%M %p}".replace(":00", "").replace("AM", "am").replace("PM", "pm")
            # Another way in (Baldy lift for Mineral Basin) must have been shut as long. `seen` still holds its last look: it comes later in the list.
            other = seen.get(w.get("also_by"), {})
            shared = other and (other["s"] == "open" or not other.get("since") or when(other["since"]) - since > dt.timedelta(minutes=30))
            late = hole or not r["iso"] or now - when(r["iso"]) > dt.timedelta(minutes=15)          # it opened a while ago
            new = n is not None and n >= UNTOUCHED_IN and hours >= UNTOUCHED_H and not shared and not late
            out.append(f"Closed since {day}" + ("" if n is None else f', {n}" since' if n else ", no new snow since") + (", untouched." if new else "."))
    s = cfg.get("starts", {}).get(w["name"], {})
    out.append(s.get(f"{now:%Y-%m-%d}", s.get("any", "")))
    return " ".join(x for x in out if x)


def rundown(cfg, seen, title, blind):
    lines = []
    for resort in ("Alta", "Snowbird"):
        if resort in blind:
            lines.append(f"{resort.upper()}: can't read its list right now.")
            continue
        mine = [(w["name"], seen[w["name"]]["s"]) for w in cfg["watch"] if w["resort"] == resort and w["name"] in seen]
        parts = []
        for state in dict.fromkeys(["hold", "scheduled", "waiting", "closed"] + [s for _, s in mine if s != "open"]):
            names = [n for n, s in mine if s == state]
            if names:
                parts.append(f"{say('', state).capitalize()}: {', '.join(names)}.")
        up = [n for n, s in mine if s == "open" and seen[n]["reach"]]
        lines.append(" ".join([f"{resort.upper()}. Open: {', '.join(up) or 'nothing we watch'}."] + parts))
    return {"title": title, "message": "\n".join(lines), "priority": 3, "tags": ["mountain"]}


def new_state():
    return {"seen": {}, "maybe": {}, "failing": {}, "warned": [], "road": None, "day": "", "told": [], "unsent": [], "missed": 0,
            "snow": {}, "looked": {}}


def step(cfg, state, got, now):
    """One look. Changes `state`; returns (messages, rows for changes.csv). No network, no clock of its own."""
    out, rows, hm, today = [], [], now.strftime("%-I:%M"), f"{now:%Y-%m-%d}"
    if state["day"] != today:
        state.update(day=today, told=[], warned=[], failing={}, maybe={})
    seen, quiet = state["seen"], "morning" not in state["told"]        # before the rundown, changes are only noted

    for src in ("Alta", "Snowbird", "Road"):
        g = got.get(src)
        if g is None:
            continue
        if "error" in g:
            since = state["failing"].setdefault(src, now.isoformat())
            if now - dt.datetime.fromisoformat(since) >= dt.timedelta(minutes=BLIND_MIN) and src not in state["warned"]:
                state["warned"].append(src)
                what = "UDOT's canyon page" if src == "Road" else f"{src}'s list"
                out.append({"title": f"I can't read {what}", "message": f"Not since {dt.datetime.fromisoformat(since):%-I:%M}. Silence from me doesn't mean "
                            "nothing opened there. Tap to check it yourself; I'll say when it's back.", "priority": 4, "tags": ["warning"], "click": PAGE[src]})
            continue
        if state["failing"].pop(src, None) and src in state["warned"]:
            state["warned"].remove(src)
            out.append({"title": f"{'UDOT' if src == 'Road' else src} is back", "message": f"Reading it again since {hm}.", "priority": 3, "tags": ["white_check_mark"]})
        if g["fresh"] and dt.time(9, 30) <= now.time() <= dt.time(15, 30):
            age = (now - g["fresh"]).total_seconds() / 60
            if age > FROZEN_MIN and "frozen " + src not in state["warned"]:
                state["warned"].append("frozen " + src)
                part = "weather" if src == "Alta" else "lift lines"
                out.append({"title": f"{src}'s page looks frozen", "message": f"It last updated its {part} at {g['fresh']:%-I:%M}. Its terrain list may be old too.",
                            "priority": 3, "tags": ["warning"], "click": PAGE[src]})

    gaps = {}
    for src in ("Alta", "Snowbird"):
        g = got.get(src)
        if g and "items" in g:
            gaps[src] = gap(state["looked"].get(src), now)
            state["looked"][src] = now.isoformat()
            kept = {t: n for t, n in state["snow"].get(src, cfg.get("snow_before", {}).get(src, [])) + (g.get("snow") or [])}
            state["snow"][src] = [[t, kept[t]] for t in sorted(kept)][-80:]

    opened, soon, shut = [], [], []
    for w in cfg["watch"]:
        g = got.get(w["resort"])
        if not g or "error" in g:
            continue
        r, name = reading(w, g["items"]), w["name"]
        if r is None:
            if "gone " + name not in state["warned"]:
                state["warned"].append("gone " + name)
                out.append({"title": f"{name} is gone from {w['resort']}'s list", "message": "I can't watch it until that's fixed.", "priority": 2, "tags": ["warning"]})
            continue
        old = seen.get(name)
        if r["s"] != "open":
            last = gaps[w["resort"]]
            unbroken = old and old.get("since") and not (last and r["iso"] and when(r["iso"]) > last)
            r["since"] = old["since"] if unbroken else r["iso"]
            r["was_open"] = bool(old and (old["s"] == "open" or unbroken and old.get("was_open")))       # did we see it open before this?
            r["unsure"] = r["s"] not in WORD or bool(unbroken and old.get("unsure"))                # a word that may mean partly open
        if old and old["s"] == r["s"]:
            state["maybe"].pop(name, None)
            seen[name] = r
            continue
        if old and old["s"] == "open" and state["maybe"].get(name) != r["s"]:      # one odd look isn't a closing
            state["maybe"][name] = r["s"]
            continue
        state["maybe"].pop(name, None)
        seen[name] = r
        if not old:
            continue
        rows.append(dict(zip(FIELDS, [f"{now:%Y-%m-%d %H:%M}", w["resort"], name, old["s"], r["s"], r["at"]])))
        if too_late(r, now):
            continue
        if quiet and (now.time() < EARLY or r["s"] in SHUT or (r["kind"] == "lift" and old["s"] != "hold")):
            continue
        if r["s"] == "open" or r["s"] not in WORD:
            opened.append((w, r, why(cfg, w, old, r, seen, state["snow"].get(w["resort"], []), gaps[w["resort"]], now)))
        elif old["s"] == "open":
            state["told"] += ["off " + name] * (r["s"] == "scheduled")
            shut.append((w, r, ""))
        elif r["s"] == "scheduled" and old["s"] == "closed":          # a head start: patrol means to open it today
            if "soon " + name not in state["told"]:
                state["told"].append("soon " + name)
                soon.append((w, r, ""))
        elif r["s"] == "closed" and old["s"] == "scheduled" and "soon " + name in state["told"] and "off " + name not in state["told"]:     # that plan is off
            state["told"].append("off " + name)
            shut.append((w, r, ""))
        elif r["s"] == "closed" and w.get("star") and r["kind"] == "lift":          # held, and now off for the day
            shut.append((w, r, ""))

    for group, verb, tag in ((opened, "open", "green_circle"), (soon, "scheduled", "hourglass"), (shut, "closed", "red_circle")):
        if not group:
            continue
        group.sort(key=lambda x: not x[0].get("star"))
        star, names = any(w.get("star") for w, *_ in group), [w["name"] for w, *_ in group]
        lead = group[0]
        word = say("", lead[1]["s"]).upper() if len({r["s"] for _, r, _ in group}) == 1 and not (group is shut and lead[1]["s"] == "scheduled") else verb.upper()
        lines, ways, first = [], [], []        # first: what a lock screen shows, the reason to go
        for w, r, reason in group:
            if reason and len(first) < 2:
                first.append(reason if len(group) == 1 else f"{w['name']}: {reason[0].lower()}{reason[1:]}")
            lines.append(f"{w['name']} ({w['resort']}): {say('', r['s'])}, listed {short(r['at'])}")
            way = how_to(w, r, seen) if group is not shut else w.get("strands", "")
            if way and way not in ways:
                ways.append(way if len(group) == 1 or way.startswith(("From", "Sugar", "Baldy")) else f"{w['name']}: {way[0].lower()}{way[1:]}")
        out.append({"title": f"{word}: {', '.join(names[:3])}{f' +{len(names) - 3}' if len(names) > 3 else ''}",
                    "message": "\n".join(first + (list(dict.fromkeys(ways)) + lines if first else lines + list(dict.fromkeys(ways))) + [f"Seen {hm}."]),
                    "priority": (5 if group is opened or any(w.get("strands") for w, *_ in group) else 4) if star else 3, "tags": [tag], "click": PAGE[lead[0]["resort"]]})

    road = got.get("Road")
    if road and "posts" in road:
        keys = [k for k, _ in road["posts"]]
        if state["road"] is not None:
            for k, post in reversed(road["posts"]):
                if k not in state["road"]:
                    out.append({"title": "Canyon road (UDOT)", "message": post, "priority": 4, "tags": ["oncoming_automobile"], "click": ROAD})
        state["road"] = list(dict.fromkeys(keys + (state["road"] or [])))[:60]

    blind = [k for k in ("Alta", "Snowbird") if k in state["failing"]]
    if now.time() >= MORNING and "morning" not in state["told"] and seen:
        state["told"] += ["morning"] + (["noon"] if now.time() >= NOON else [])
        out.append(rundown(cfg, seen, f"Watching since {hm}" if now.time() >= dt.time(9, 40) else f"This morning, {hm}", blind))
    elif now.time() >= NOON and "noon" not in state["told"]:
        state["told"].append("noon")
        out.append(rundown(cfg, seen, f"Still watching, {hm}", blind))
    return out, rows


def gap(last, now):
    """When we last looked, if an opening could have come and gone since: a hole of over GAP_MIN in ski hours. Else None. Nights don't count."""
    if not last:
        return None
    last, hole, day = dt.datetime.fromisoformat(last), 0, dt.timedelta(days=1)
    d = last.replace(hour=0, minute=0, second=0, microsecond=0)
    while d <= now:
        a, b = max(last, d.replace(hour=8, minute=30)), min(now, d.replace(hour=16, minute=30))
        hole += max(0, (b - a).total_seconds() / 60)
        d += day
    return last if hole > GAP_MIN else None


def short(hhmm):
    t = clock(hhmm)
    return t.strftime("%-I:%M") if t else "with no time"


# ---------------------------------------------------------------- sending

def ntfy(topic, m):
    """None when ntfy took it, else why not. Never prints or returns the channel."""
    body = json.dumps({"topic": topic, **m}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(NTFY + "/", data=body, headers={"User-Agent": UA}), timeout=20) as r:
            return None if r.status == 200 else f"HTTP {r.status}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}"
    except Exception as e:
        return type(e).__name__


def room():
    """Free ntfy messages this machine's address has left today; None if it won't say."""
    try:
        return int(json.loads(fetch(NTFY + "/v1/account"))["stats"]["messages_remaining"])
    except Exception:
        return None


def email(m, token):
    """The backup: a comment naming him on one GitHub issue, which GitHub emails."""
    def api(path, body=None):
        req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/{path}", data=json.dumps(body).encode() if body else None,
                                     headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": UA})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read())
    title = "Terrain alerts the phone app didn't take"
    found = [i for i in api("issues?state=open&creator=github-actions%5Bbot%5D&per_page=50") if i["title"] == title]
    issue = found[0] if found else api("issues", {"title": title, "body": "Backup for pipeline/terrain_watch.py."})
    api(f"issues/{issue['number']}/comments", {"body": f"@{REPO.split('/')[0]} **{m['title']}**\n\n{m['message']}"})


def send(state, messages, now, post, mail=None):
    """Sends what waits and what is new, oldest first. True if anything is still waiting."""
    queue = state["unsent"] + [{"m": m, "at": now.isoformat(), "mailed": False} for m in messages]
    left, why = [], None
    for q in queue:
        age = (now - dt.datetime.fromisoformat(q["at"])).total_seconds() / 60
        if age > KEEP_UNSENT_MIN:
            continue
        m = q["m"] if age < 4 else {**q["m"], "title": f"{q['m']['title']} ({age:.0f} min late)"}
        why = why or post(m)            # once ntfy says no, the rest waits
        if why:
            left.append(q)
    state["unsent"], state["missed"] = left, state["missed"] + 1 if left else 0
    if left:
        print(f"::warning::ntfy did not take {len(left)} message(s): {why}")
        if state["missed"] >= 2 and mail:
            for q in left:
                if not q["mailed"]:
                    try:
                        mail(q["m"])
                        q["mailed"] = True
                    except Exception as e:
                        print(f"::warning::the email backup failed: {type(e).__name__}")
    return bool(left)


# ---------------------------------------------------------------- running

def git(repo, *args, check=True):
    return subprocess.run(["git", "-C", str(repo), *args], check=check, capture_output=True, text=True)


def save(out, state, rows):
    """Writes state and changes and pushes, never by force. A push that fails is only a warning: the watch goes on and the next save carries it."""
    out.mkdir(parents=True, exist_ok=True)
    (out / "state.json").write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")
    path = out / "changes.csv"
    fresh = not path.exists()
    with path.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        if fresh:
            w.writeheader()
        w.writerows(rows)
    if not (out / ".git").exists():
        return
    git(out, "add", "-A")
    if git(out, "diff", "--cached", "--quiet", check=False).returncode:
        git(out, "commit", "-q", "-m", "terrain watch")
    if git(out, "push", "-q", "origin", f"HEAD:{BRANCH}", check=False).returncode:
        print("::warning::could not push the state")


def trip_time(cfg, now):
    """Seconds until today's watch ends; 0 when there is nothing to watch now. Up to an hour early counts as now (run() waits)."""
    if not cfg["first_day"] <= f"{now:%Y-%m-%d}" <= cfg["last_day"]:
        return 0
    start, end = (dt.datetime.combine(now.date(), clock(cfg[k]), MT) for k in ("from", "until"))
    return max(0, (end - now).total_seconds()) if now >= start - dt.timedelta(hours=1) else 0


def run(cfg, out, minutes, hop):
    topic, token = os.environ.get("NTFY_TOPIC", "").strip() or cfg["channel"], os.environ.get("GITHUB_TOKEN", "")
    path = out / "state.json"
    state = {**new_state(), **(json.loads(path.read_text()) if path.exists() else {})}
    free = room()
    print(f"ntfy messages left for this machine: {free}")
    if free is not None and free < 25 and hop < 4:
        return "swap"
    stop, looks, wait, hurried = time.time() + minutes * 60, 0, {}, False
    while True:
        now = dt.datetime.now(MT)
        if not trip_time(cfg, now):
            save(out, state, [])
            return "done"
        if time.time() > stop:
            save(out, state, [])
            return "again"
        if now.time() >= clock(cfg["from"]):
            got = look(now, road=looks % 2 == 0, snow=looks % 12 == 0, skip=[k for k, t in wait.items() if time.time() < t])
            for k, g in got.items():
                if g.get("refused"):               # asked to stop: we leave it alone for 30 minutes
                    wait[k] = time.time() + 1800
            got.update({k: {"error": "left alone, it refused us"} for k, t in wait.items() if time.time() < t})
            messages, rows = step(cfg, state, got, now)
            stuck = send(state, messages, now, lambda m: ntfy(topic, m), (lambda m: email(m, token)) if token else None)
            print(f"{now:%H:%M} " + ", ".join(f"{k} {g.get('error', 'ok')}" for k, g in got.items()) + f"; {len(rows)} changes, {len(messages)} messages", flush=True)
            if rows or messages or stuck or looks % 12 == 0:
                save(out, state, rows)
            if stuck and state["missed"] >= 2 and hop < 4:
                return "swap"
            looks += 1
        time.sleep(SECOND_LOOK_S if state["maybe"] and not hurried else cfg["every_min"] * 60)     # a closing is checked again soon, not in 5 minutes
        hurried = bool(state["maybe"]) and not hurried


def config():
    cfg = json.loads((HERE / "terrain_watch.json").read_text())
    return {**cfg, **json.loads((HERE / "terrain_starts.json").read_text())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["due", "run", "look"])
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("out"))
    ap.add_argument("--minutes", type=float, default=320)
    ap.add_argument("--hop", type=int, default=0)
    a = ap.parse_args()
    cfg, now = config(), dt.datetime.now(MT)
    if a.cmd == "due":
        print("yes" if trip_time(cfg, now) else "no")
    elif a.cmd == "look":
        got = look(now)
        for w in cfg["watch"]:
            g = got[w["resort"]]
            r = None if "error" in g else reading(w, g["items"])
            print(f"{w['resort']:9} {w['name']:27} " + (g["error"] if "error" in g else f"{r['s']:8} listed {r['at']} {'/'.join(r['lifts'])}" if r else "GONE"))
        print("Road:", got["Road"].get("posts", got["Road"].get("error")), "| Alta updated", got["Alta"].get("fresh"))
    else:
        verdict = run(cfg, a.out, a.minutes, a.hop)
        print("verdict:", verdict)
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as fh:
                fh.write(f"next={verdict}\n")


if __name__ == "__main__":
    main()
