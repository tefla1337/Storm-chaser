#!/usr/bin/env python3
"""Tests for terrain_watch.py (run: python3 pipeline/test_terrain_watch.py [--show]). No network. Pages as printed Dec 31 2026, 4:32 pm MT, trimmed, and
the real lift changes of Dec 23-31 from the summit-wind branch, in pipeline/fixtures/terrain/. --show prints the replayed days' messages."""
import copy
import csv
import datetime as dt
import json
import os
import pathlib
import sys
import tempfile
import urllib.error

sys.path.insert(0, os.path.dirname(__file__))
import terrain_watch as T

FIX = pathlib.Path(__file__).parent / "fixtures" / "terrain"
CFG = T.config()
SNOW = (FIX / "snowbird-snow.json").read_text()
ALTA, LIFTS, TRAILS = [(FIX / n).read_text() for n in ("alta.html", "snowbird-lifts.json", "snowbird-trails.json")]
fails = []


def ok(name, good, got=""):
    print(("ok    " if good else "FAIL  ") + name + ("" if good else f"  got: {got}"))
    if not good:
        fails.append(name)


def at(h, m=0, day=2):
    return dt.datetime(2027, 1, day, h, m, tzinfo=T.MT)


# ---- reading the real pages
alta, fresh, fell = T.read_alta(ALTA)
bird, _ = T.read_bird(LIFTS, TRAILS)
both = {"Alta": alta, "Snowbird": bird}
ok("every watched name is on the real lists, in every place it is looked for",
   all(k in both[w["resort"]] for w in CFG["watch"] for k in w["any"]), [k for w in CFG["watch"] for k in w["any"] if k not in both[w["resort"]]])
ok("names are not repeated", len({w["name"] for w in CFG["watch"]}) == len(CFG["watch"]))
ok("closing times", (alta["lift:Supreme"]["close"], bird["lift:Mineral Basin"]["close"], bird["lift:Aerial Tram"]["close"]) == ("15:30", "15:30", "15:45"))
ok("hours like '9 am - 4 pm '", T.clock("4 pm ") == dt.time(16) and T.clock("12:15 pm") == dt.time(12, 15) and T.clock("x") is None)
ok("Alta's stamp is mountain time", fresh == dt.datetime(2026, 12, 31, 16, 5, 7, tzinfo=T.MT), fresh)
ok("season totals", fell == [["2026-12-31T16:00:00-07:00", 173.0]] and T.read_bird_snow(SNOW)[-1] == ["2026-12-31T15:55:00-07:00", 170.0], fell)
ok("hiking trails are left out", "run:Creek Road (Gad Valley)" not in bird)
try:
    T.read_alta(ALTA.replace('"open": false', '"open": "no"'))
    ok("a changed Alta page is refused", False)
except ValueError:
    ok("a changed Alta page is refused", True)


def day(**now_open):
    """The real evening lists with some things set: day(Alta={"gate:Sugarloaf Pass": "open"})"""
    got = {k: {"items": copy.deepcopy(v), "fresh": None} for k, v in both.items()}
    for resort, sets in now_open.items():
        for k, s in sets.items():
            got[resort]["items"][k]["s"] = s
    return got


UP = dict(Alta={"lift:" + x: "open" for x in ("Collins", "Wildcat", "Sugarloaf", "Supreme")},
          Snowbird={"lift:Aerial Tram": "open", "lift:Peruvian": "open", "lift:Mineral Basin": "hold", "lift:Baldy": "hold"})


def plus(**more):
    return day(**{r: {**UP[r], **more.get(r, {})} for r in UP})


def morning(got=None):
    s = T.new_state()
    T.step(CFG, s, day(), at(7))
    m, _ = T.step(CFG, s, got or plus(), at(9, 21))
    return s, m


s, m = morning()
ok("openings before the rundown make one message", len(m) == 1 and "This morning" in m[0]["title"], m)
ok("the rundown says what is on hold", "On hold: Mineral Basin, Baldy lift." in m[0]["message"], m)
e = T.new_state()
T.step(CFG, e, plus(Alta={"lift:Collins": "hold"}, Snowbird={"lift:Aerial Tram": "waiting"}), at(8))
a = T.step(CFG, e, plus(Alta={"gate:Sugarloaf Pass": "open"}), at(9, 2))[0]
ok("before the rundown a gate and a lift off hold buzz, a lift that starts on time doesn't", [x["title"] for x in a] == ["OPEN: Sugarloaf Pass gate, Collins lift"], a)
a = T.step(CFG, e, plus(Alta={"gate:Sugarloaf Pass": "open", "area:East Castle": "opened"}), at(9, 7))[0]
ok("so does a word never seen", len(a) == 1 and "East Castle" in a[0]["title"], a)
ok("last night's open run under a lift on hold is not called open",
   "West Baldy" not in morning(plus(Snowbird={"lift:Aerial Tram": "hold"}))[1][0]["message"] and "West Baldy" in m[0]["message"], m)
ok("nothing new, no message", T.step(CFG, s, plus(), at(9, 26)) == ([], []))

mineral = {"lift:Mineral Basin": "open", "lift:Baldy": "open"}
a, rows = T.step(CFG, copy.deepcopy(s), plus(Snowbird=mineral), at(10, 40))
ok("Mineral Basin opening: one loud message at the first look", len(a) == 1 and a[0]["priority"] == 5 and a[0]["title"].startswith("OPEN: Mineral Basin"), a)
ok("gate shut: not sent there from Alta", "Sugarloaf Pass gate isn't open" in a[0]["message"] and "From Snowbird: Tram." in a[0]["message"], a)
ok("both changes are recorded", [r["name"] for r in rows] == ["Mineral Basin", "Baldy lift"], rows)
a, _ = T.step(CFG, copy.deepcopy(s), plus(Snowbird=mineral, Alta={"gate:Sugarloaf Pass": "open"}), at(10, 40))
ok("gate open: the way from Alta", "From Alta: Sugarloaf lift, then the Sugarloaf Pass gate (both open)." in a[0]["message"], a)
a, _ = T.step(CFG, copy.deepcopy(s), plus(Alta={"run:East Castle": "open"}), at(13, 5))
ok("East Castle open in one of its two places", "OPEN: East Castle" == [x for x in a if x["priority"] == 5][0]["title"] and "Off Supreme, by" in a[-1]["message"] + a[0]["message"], a)
a, _ = T.step(CFG, copy.deepcopy(s), plus(Alta={"area:Backside": "limited"}), at(11))
ok("a word never seen is passed on, not dropped", a and "limited" in a[0]["message"], a)

a, _ = T.step(CFG, copy.deepcopy(s), plus(Alta={"area:Backside": "scheduled"}), at(10))
ok("closed to scheduled is a head start", len(a) == 1 and a[0]["title"] == "SCHEDULED TO OPEN: Backside" and "Off Collins." in a[0]["message"] and "losed since" not in a[0]["message"], a)
f = copy.deepcopy(s)
flips = [[m["title"] for m in T.step(CFG, f, plus(Alta={"area:Backside": x}), at(10, 5 * k))[0]] for k, x in enumerate(["scheduled", "closed", "scheduled", "closed", "scheduled", "open"])]
ok("one head start a day, and word when the plan is off", flips == [["SCHEDULED TO OPEN: Backside"], ["CLOSED: Backside"], [], [], [], ["OPEN: Backside"]], flips)
T.step(CFG, f, plus(Alta={"area:Backside": "scheduled"}), at(10, 30))
a = [m for k, x in ((35, "scheduled"), (40, "closed")) for m in T.step(CFG, f, plus(Alta={"area:Backside": x}), at(10, k))[0]]
ok("open to scheduled to closed is one closing", [x["title"] for x in a] == ["CLOSED: Backside"], a)
e = T.new_state()
plan = {"area:Catherine's Area": "scheduled", "area:Backside": "closed"}
a = [m for h, mi in ((7, 3), (8, 40), (9, 21)) for m in T.step(CFG, e, plus(Alta=plan), at(h, mi))[0]]
ok("the rundown lists what is scheduled", len(a) == 1 and "Scheduled to open: Catherine's Area." in a[0]["message"], a)
old = copy.deepcopy(e)
old["seen"]["Catherine's Area"].update(s="scheduled", doubt=True)          # as the first version saved it
T.step(CFG, old, plus(Alta=plan), at(9, 26))
ok("scheduled is no longer a word in doubt", not old["seen"]["Catherine's Area"]["unsure"])
a, _ = T.step(CFG, e, plus(Alta={**plan, "area:Catherine's Area": "open"}), at(9, 31))
ok("scheduled to open says since when it was closed", a[0]["title"] == "OPEN: Catherine's Area" and a[0]["message"].startswith("Closed since"), a)

# closings
c = copy.deepcopy(s)
T.step(CFG, c, plus(Alta={"gate:Sugarloaf Pass": "open"}), at(11))
one, _ = T.step(CFG, c, plus(), at(11, 5))
back, _ = T.step(CFG, c, plus(Alta={"gate:Sugarloaf Pass": "open"}), at(11, 10))
ok("one odd look is not a closing", one == [] and back == [], (one, back))
T.step(CFG, c, plus(), at(11, 15))
two, _ = T.step(CFG, c, plus(), at(11, 20))
ok("two looks are", len(two) == 1 and two[0]["title"] == "CLOSED: Sugarloaf Pass gate" and two[0]["priority"] == 4, two)
c = copy.deepcopy(s)
a, _ = T.step(CFG, c, plus(Snowbird={"lift:Mineral Basin": "closed", "lift:Baldy": "closed"}), at(11))
ok("on hold, then off for the day, is said", a and a[0]["title"] == "CLOSED: Mineral Basin, Baldy lift", a)
c = copy.deepcopy(s)
T.step(CFG, c, plus(Snowbird=mineral), at(11))
T.step(CFG, c, plus(Snowbird={"lift:Mineral Basin": "open"}), at(12, 50))
a = T.step(CFG, c, plus(Snowbird={"lift:Mineral Basin": "open"}), at(12, 52))[0]
a = [x for x in a if "Baldy" in x["title"]]
ok("Baldy lift on hold is loud and says why", len(a) == 1 and a[0]["priority"] == 5 and "way back to Alta" in a[0]["message"], a)
c = copy.deepcopy(s)
T.step(CFG, c, plus(), at(12, 1))
ev = [x for t in (at(15, 31), at(15, 36), at(16, 1), at(16, 6), at(16, 31)) for x in T.step(CFG, c, day(), t)[0]]
late = T.step(CFG, copy.deepcopy(s), plus(), at(15, 36))
ok("the normal end of the day is silent", [x for x in ev if "Collins" not in x["title"]] == [], ev)

a = T.step(CFG, copy.deepcopy(s), plus(Alta={"area:Devil's Castle": "open"}), at(14, 55))[0]
b = T.step(CFG, copy.deepcopy(s), plus(Alta={"gate:Sugarloaf Pass": "open"}), at(15, 25))[0]
ok("a late opening still buzzes", any("Devil's Castle" in x["title"] for x in a) and any("OPEN: Sugarloaf Pass gate" in x["title"] for x in b), (a, b))
g = plus()
g["Snowbird"]["items"]["lift:Baldy"] = T.item(None, at(9, 30))
ok("a list entry with no word doesn't stop the watch", "BALDY" in T.step(CFG, copy.deepcopy(s), g, at(10))[0][0]["title"].upper())

# why go: closed since, snow since, where to start
w = {**CFG, "starts": {"Ballroom": {"any": "Start with A.", "2027-01-03": "Start with B."}}}
q = T.new_state()


def snowy(total, when, **sets):
    g = plus(**sets)
    g["Alta"]["snow"] = [[when.isoformat(), total]]
    return g


def ballroom(state, total, t, cfg=w):
    g = snowy(total, t.replace(minute=0), Alta={"area:Ballroom": "open"})
    g["Alta"]["items"]["area:Ballroom"]["iso"] = t.isoformat()
    got = T.step(cfg, copy.deepcopy(state), g, t)[0]
    return [x for x in got if "Ballroom" in x["title"]][0]["message"].split("\n")[0]


T.step(w, q, snowy(186.0, at(6)), at(9, 21))
q2 = copy.deepcopy(q)
for m in range(26, 60, 5):
    T.step(w, q2, snowy(186.0, at(6)), at(9, m))
one = ballroom(q2, 186.0, at(10))
ok("closed since the resort's stamp, snow since by the season totals, where to start", one == "Closed since Tue 4 pm, 22\" since, untouched. Start with A.", one)
q3 = copy.deepcopy(q2)
q3["snow"]["Alta"] = q3["snow"]["Alta"][-1:]
one = ballroom(q3, 186.0, at(10), {**w, "starts": {}})
ok("no total that old: no inches, not called untouched", one == "Closed since Tue 4 pm.", one)
g = snowy(186.0, at(6))
g["Alta"]["items"]["area:Ballroom"]["iso"] = at(11, 40).isoformat()         # it opened and shut while we weren't looking
q4 = copy.deepcopy(q2)
T.step(w, q4, g, at(12, 30))
one = ballroom(q4, 189.0, at(15))
ok("a hole in our looks and a new stamp: closed since the new stamp", one.startswith("Closed since Sat 11:40 am") and "untouched" not in one, one)
q5 = copy.deepcopy(q2)
T.step(w, q5, snowy(186.0, at(6)), at(12, 30))
one = ballroom(q5, 186.0, at(13))
ok("a hole, but the resort's stamp hasn't moved: still closed since Tuesday", one.startswith("Closed since Tue 4 pm, 22"), one)
q6 = copy.deepcopy(q2)
T.step(w, q6, snowy(186.0, at(6)), at(16, 25))
T.step(w, q6, snowy(199.0, at(6, day=3)), at(8, 40, day=3))
ok("the night is no hole, and Sunday has its own start", T.gap(at(16, 25).isoformat(), at(8, 40, day=3)) is None and ballroom(q6, 199.0, at(10, day=3)).endswith("Start with B."))
q7 = copy.deepcopy(q2)
T.step(w, q7, plus(Alta={"area:Ballroom": "open"}), at(10))
for m in (20, 22):
    g = plus()
    g["Alta"]["items"]["area:Ballroom"]["iso"] = at(10, 18).isoformat()
    T.step(w, q7, g, at(10, m))
one = ballroom(q7, 186.0, at(11, 8))
ok("shut for a while: how long, no inches", one == "Back after 50 minutes. Start with A.", one)
one = ballroom(q2, 186.0, at(12))
ok("opened while we weren't looking: not called untouched", one.startswith("Closed since Tue 4 pm, 22\" since. "), one)


def catherine(state, total, t, word="open"):
    g = snowy(total, t.replace(minute=0), Alta={"area:Catherine's Area": word})
    g["Alta"]["items"]["area:Catherine's Area"]["iso"] = t.isoformat()
    return T.step({**w, "starts": {}}, state, g, t)[0]


j = T.new_state()
g = plus()
g["Alta"]["snow"] = []
T.step(w, j, g, at(9, 30, day=1))
g = copy.deepcopy(j)
one = catherine(g, 181.0, at(9, 40, day=1))
ok("only the snow since it closed at 3 pm, not the storm before", 'Closed since Thu 3 pm, 8" since, untouched.' in one[0]["message"], one)
g = copy.deepcopy(j)
g["snow"]["Alta"] = [["2026-12-31T14:00:00-07:00", 171.0]]
last = plus(Alta={"area:Catherine's Area": "open"})
last["Alta"]["items"]["area:Catherine's Area"]["iso"] = at(9, 40, day=1).isoformat()
one = T.step({**w, "starts": {}}, g, last, at(9, 40, day=1))[0]
tots = lambda *x: [[at(h, m, day=2).isoformat(), n] for h, m, n in x]
ok("shut mid-storm: no count when the totals can't say what came after",
   T.inches(tots((5, 30, 100), (12, 55, 106), (14, 0, 106)), at(10, 0), at(14, 30)) is None
   and T.inches(tots((9, 0, 100), (15, 0, 104)), at(11, 55), at(15, 30)) is None
   and T.inches(tots((9, 0, 100), (15, 0, 104)), at(9, 30), at(15, 30)) == 4)
ok("no report since it closed: no word on snow", one[0]["message"].startswith("Closed since Thu 3 pm.\n"), one)
g = copy.deepcopy(j)
one = catherine(g, 181.0, at(9, 40, day=1), "limited")
two = catherine(g, 181.0, at(9, 45, day=1))
ok("an unknown word, and the opening after it, claim nothing", "losed since" not in one[0]["message"] + two[0]["message"], (one, two))
g = plus()
g["Alta"]["items"]["area:Ballroom"]["iso"] = at(9, 5).isoformat()
q8 = T.new_state()
T.step({**w, "starts": {}}, q8, g, at(9, 21))
one = ballroom(q8, 186.0, at(9, 26), {**w, "starts": {}})
ok("a stamp from this morning on something we never saw open: no 'back after'", one.startswith("Ballroom (Alta): open"), one)
q9 = copy.deepcopy(q2)
q9["looked"]["Alta"] = at(16, 29, day=4).isoformat()
one = ballroom(q9, 199.0, at(8, 45, day=5))
ok("a week later it gives the date", one.startswith("Closed since Dec 29,"), one)


def mineral_buzz(**first):
    s = T.new_state()
    for k in range(2):
        g = plus(Snowbird=first)
        g["Snowbird"]["snow"] = [["2026-12-31T15:55:00-07:00", 170.0], [at(5, 30, day=1).isoformat(), 178.0]]
        T.step(w, s, g, at(9, 21 + 5 * k, day=1))
    g = plus(Snowbird=mineral)
    g["Snowbird"]["items"]["lift:Mineral Basin"]["iso"] = at(9, 30, day=1).isoformat()
    return T.step(w, s, g, at(9, 31, day=1))[0][0]["message"]


ok("Mineral Basin untouched only if Baldy lift was shut too", 'since, untouched.' in mineral_buzz() and "untouched" not in mineral_buzz(**{"lift:Baldy": "open"}), (mineral_buzz(), mineral_buzz(**{"lift:Baldy": "open"})))
ok("months: no date", [x for x in T.step({**w, "starts": {}}, copy.deepcopy(q2), plus(Alta={"area:East Castle": "open"}), at(10))[0]][0]["message"].startswith("First time open in over two weeks."))
ok("the starts name things we watch", set(CFG["starts"]) <= {x["name"] for x in CFG["watch"]} and all(len(t) <= 100 for v in CFG["starts"].values() for t in v.values()))
g = plus(Snowbird={"lift:Mineral Basin": "open", "lift:Gad 2": "open"})
a = T.step(w, copy.deepcopy(q2), g, at(10))[0]
ok("a plain lift gets no such line", a and "Gad 2: closed" not in a[0]["message"], a)

# feeds
c, bad = copy.deepcopy(s), {**plus(), "Alta": {"error": "HTTPError: 500"}}
quiet = T.step(CFG, c, bad, at(10))[0] + T.step(CFG, c, bad, at(10, 10))[0]
loud, again = T.step(CFG, c, bad, at(10, 16))[0], T.step(CFG, c, bad, at(10, 21))[0]
ok("a list unread for 15 minutes is said once", quiet == [] and len(loud) == 1 and "can't read Alta" in loud[0]["title"] and again == [], (quiet, loud, again))
ok("an unread list closes nothing", c["seen"]["Collins lift"]["s"] == "open")
noon = T.step(CFG, c, bad, at(12))[0]
ok("the noon rundown says so too", len(noon) == 1 and "ALTA: can't read its list right now." in noon[0]["message"], noon)
b = T.step(CFG, c, plus(Alta={"area:Ballroom": "open"}), at(12, 5))[0]
ok("back again, with what opened meanwhile", [x["title"] for x in b] == ["Alta is back", "OPEN: Ballroom"], b)
c, g = copy.deepcopy(s), plus()
g["Alta"]["fresh"] = at(6)
ok("a frozen Alta page is said once", len(T.step(CFG, c, g, at(10))[0]) == 1 and T.step(CFG, c, g, at(10, 5))[0] == [])
c, g = copy.deepcopy(s), plus()
del g["Snowbird"]["items"]["lift:Mineral Basin"]
a = T.step(CFG, c, g, at(10))[0]
ok("a name gone from the list is said", len(a) == 1 and a[0]["title"] == "Mineral Basin is gone from Snowbird's list", a)
ok("one bad page, or no snow report, doesn't stop the others", (lambda g: "error" in g["Alta"] and "items" in g["Snowbird"])(
    T.look(at(9), get=lambda u: {T.BIRD + "lifts": LIFTS, T.BIRD + "trails": TRAILS, T.BIRD + "snow-reports": "nonsense"}.get(u, "nothing"), road=False)))


def refuse(u):
    raise T.Refused("HTTP 429")


ok("a refusal is marked", T.look(at(9), get=refuse)["Alta"]["refused"] is True)

# the road
page = "<h2>Road and Parking Status Updates</h2><strong>1:10pm 1/3</strong><p>SR-210 CLOSED at the mouth for avalanche work.</p><strong>9:00am 1/3</strong><p>SR-190 is closed.</p>" \
       "<strong>8:00am 1/3</strong><p>SR-210 UPDATE Snow and slush, limited visibility.</p><strong>7:24am 1/3</strong><p>SR-190 &amp; SR-210 FORECAST closures possible</p> View All "
posts = T.read_road(page)
ok("only Little Cottonwood closing or opening", len(posts) == 1 and posts[0][1].startswith("1:10pm 1/3 SR-210 CLOSED"), posts)
ok("ways UDOT says open", all(T.ROAD_WHAT.search(x) for x in ("SR-210 OPEN", "has opened", "opens at 8:30am", "reopened")) and not T.ROAD_WHAT.search("slush and road snow"))
c = copy.deepcopy(s)
first = T.step(CFG, c, {"Road": {"posts": [], "fresh": None}}, at(12))[0]
new, rep = [T.step(CFG, c, {"Road": {"posts": posts, "fresh": None}}, at(13, k))[0] for k in (10, 20)]
ok("a new road post is sent once", len(new) == 1 and rep == [], (new, rep))

# sending
s, sent = T.new_state(), []
M = {"title": "OPEN: East Castle", "message": "x", "priority": 5}
mailed = []
ok("ntfy says no: it waits", T.send(s, [M], at(10), lambda m: "HTTP 429", mailed.append) and len(s["unsent"]) == 1 and not mailed)
T.send(s, [], at(10, 5), lambda m: "HTTP 429", mailed.append)
T.send(s, [], at(10, 10), lambda m: "HTTP 429", mailed.append)
ok("after two misses it is emailed, once", len(mailed) == 1, mailed)
ok("then sent, saying it is late", not T.send(s, [], at(10, 15), lambda m: sent.append(m)) and sent[0]["title"].endswith("(15 min late)") and s["unsent"] == [], sent)
T.send(s, [M], at(10), lambda m: "HTTP 429")
T.send(s, [], at(11), lambda m: sent.append(m))
ok("an hour-old buzz is dropped", len(sent) == 1)

# days
ok("trip days only", T.trip_time(CFG, at(8)) > 0 and T.trip_time(CFG, at(8, day=6)) == 0 and T.trip_time(CFG, at(17)) == 0 and T.trip_time(CFG, at(4)) == 0)
with tempfile.TemporaryDirectory() as d:
    out = pathlib.Path(d) / "out"
    T.save(out, T.new_state(), rows)
    T.save(out, T.new_state(), rows)
    ok("state and changes are written", len(list(csv.DictReader((out / "changes.csv").open()))) == 4 and json.loads((out / "state.json").read_text())["seen"] == {})

# ---- the real lift changes of Dec 25, 26, 30, 31, looked at every 5 minutes. The moment of a change is the resort's own stamp; our hourly log can miss short ones.
lifts_cfg = {**CFG, "watch": [w for w in CFG["watch"] if w["any"][0].startswith("lift:")]}
log = []
for r in csv.DictReader((FIX / "lifts-dec-2026.csv").open()):
    u = r["feed_updated"]
    t = dt.datetime.fromtimestamp(int(u), T.MT) if u.isdigit() else dt.datetime.strptime(u, "%Y-%m-%d %H:%M:%S").replace(tzinfo=T.MT)
    log.append((t, r["resort"], "lift:" + r["lift"], T.BIRD_WORD.get(r["status"], r["status"])))
log.sort(key=lambda x: x[0])


def replay(d):
    items, state, told = {"Alta": {}, "Snowbird": {}}, T.new_state(), []
    t = dt.datetime(2026, 12, d, 7, 2, tzinfo=T.MT)
    while t.hour < 17:
        for when, resort, k, status in log:
            if when <= t:
                items[resort][k] = T.item(status, when, T.clock(both[resort][k]["close"]))
        got = {r: {"items": copy.deepcopy(x), "fresh": None} for r, x in items.items()}
        told += [(t, m) for m in T.step(lifts_cfg, state, got, t)[0]]
        t += dt.timedelta(minutes=5)
    return told


days = {d: replay(d) for d in (25, 26, 27, 28, 30, 31)}
if "--show" in sys.argv:
    for d, told in days.items():
        print(f"\n===== Dec {d}")
        for t, m in told:
            print(f"[{t:%H:%M} p{m['priority']}] {m['title']}\n    " + m["message"].replace("\n", "\n    "))
hit = [t for t, m in days[31] if m["title"].startswith("OPEN: Mineral Basin")]
ok("Dec 31: Mineral Basin buzzes within 5 minutes of its 9:44 stamp", len(hit) == 1 and dt.time(9, 44) <= hit[0].time() <= dt.time(9, 50), hit)
shut = [t for t, m in days[30] if "Collins lift" in m["title"]]
ok("Dec 30: Collins and Sugarloaf closing for wind buzzes before Alta's 1:53 pm post", len(shut) == 1 and shut[0].time() < dt.time(13, 54), shut)
ok("Dec 27 and 28, nothing on hold: only the two rundowns", all(len(days[d]) == 2 for d in (27, 28)), [[m["title"] for _, m in days[d]] for d in (27, 28)])

print(f"\n{len(fails)} failed" + (": " + ", ".join(fails) if fails else ""))
sys.exit(bool(fails))
