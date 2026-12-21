#!/usr/bin/env python3
"""Checks for the Jackson Hole headline shadow (Aybars, Dec 21 2026; rules in the score_forecasts.py header, "Jackson
Hole headline shadow"). No network, no pytest. Run from anywhere: python3 pipeline/test_jackson_shadow.py (exits 1
on the first failure).

Covers: the shadow number at the band edges (5.99, 6.00, 11.99, 12.00); N is the 06z run of the issue date only (no
other run, earliest fetch holding both mornings, mornings D+2 and D+3, rounded to 0.1); the brief line and the row
appear only on a qualifying morning, the line names the headline and says it is not the call; --write only for today
and once a day; the scorer scores the row against the resort headline, not Rendezvous Bowl, keeps it out of every
other output byte for byte, lists malformed rows with a reason, waits and then gives up on missing reports, counts
only verified reports, prints counts only under 20 rows, and from 20 prints T over units (overlapping or touching
mornings) with the word the reading rule gives; Apr 30 2027 prints a description under 20; scoring that throws says
so in the scorecard's shadow block."""
import contextlib
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_forecasts as sf  # noqa: E402
import jackson_shadow as js  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


D = dt.date(2026, 12, 23)

# ---------------------------------------------------------------- the number
sn = sf.shadow_number
check(sn(5.99) is None and sn(12.00) is None and sn(None) is None, "no shadow number at 5.99 or 12.00 (band 6 to under 12)")
check(sn(6.00) == 9.3 and abs(sn(11.99) - 18.5845) < 0.001 and sn(8.7) == 13.485, "1.55 x N at 6.00, 11.99 and 8.7")
check(sf.SHADOW_SCALE == 1.55 and sf.SHADOW_SITE == "JHRV" and sf.SHADOW_STAKE == "jacksonhole", "scale, site and stake")
obs = json.loads((HERE / "obs.json").read_text())
jh = {r["slug"]: r for r in obs["reports"]["JHRV"]}
check("jacksonhole" in jh and not jh["jacksonhole"].get("primary") and jh["jacksonhole-rendezvous-bowl"].get("primary"),
      "real obs.json: the headline is logged for JHRV and is not the primary stake (the Bowl is)")


# ---------------------------------------------------------------- picking N
def snap(run, mornings, site="JHRV"):
    return {"run": run, "sites": {site: {"days": [{"morning": m, "snow_in": v} for m, v in mornings]}}}


GOOD = [("2026-12-24", 0.5), ("2026-12-25", 3.1), ("2026-12-26", 5.6)]
p = sf.shadow_pick([("202612230821", snap("2026-12-23T06:00:00+00:00", [("2026-12-25", 1.0), ("2026-12-26", 1.0)])),
                    ("202612230721", snap("2026-12-23T06:00:00+00:00", GOOD))], D)
check(p.get("n") == 8.7 and p["stem"] == "202612230721" and p["run"] == "2026122306"
      and p["mornings"] == [("2026-12-25", 3.1), ("2026-12-26", 5.6)],
      "N = the earliest 06z fetch's D+2 + D+3 at JHRV (8.7), the D+1 morning left out")
p = sf.shadow_pick([("202612230621", snap("2026-12-23T05:00:00+00:00", GOOD)),
                    ("202612230921", snap("2026-12-23T08:00:00+00:00", GOOD)),
                    ("202612220721", snap("2026-12-22T06:00:00+00:00", GOOD)),
                    ("202612230021", snap("2026-12-23T00:00:00+00:00", GOOD))], D)
check("reason" in p and "06z" in p["reason"] and "never another run" in p["reason"],
      "no 06z run of the issue date: no row and it says so (05z, 08z, the day before's 06z and 00z are never used)")
p = sf.shadow_pick([("202612230721", snap("2026-12-23T06:00:00+00:00", [("2026-12-25", 3.1)])),
                    ("202612230817", snap("2026-12-23T06:00:00+00:00", GOOD))], D)
check(p.get("stem") == "202612230817", "a 06z fetch missing a morning is passed over for a later fetch of the same run")
p = sf.shadow_pick([("202612230721", snap("2026-12-23T06:00:00+00:00", [("2026-12-25", 3.1)]))], D)
check("reason" in p and "lacks" in p["reason"], "the only 06z fetch missing a morning: no row, with the reason")
p = sf.shadow_pick([("202612230721", snap("2026-12-23T06:00:00+00:00", [("2026-12-25", 3.1), ("2026-12-26", 2.9)]))], D)
check(p["n"] == 6.0 and sf.shadow_line(D, p) is not None, "3.1 + 2.9 = 6.0 qualifies")
p = sf.shadow_pick([("202612230721", snap("2026-12-23T06:00:00+00:00", [("2026-12-25", 0.1), ("2026-12-26", 6.1)]))], D)
check(p["n"] == 6.2 and sf.shadow_row(D, p)["note"].startswith("nbm06z=6.2 "), "N is rounded to 0.1 (0.1 + 6.1 is 6.199999... in floats)")
p = sf.shadow_pick([("202612230721", snap("2026-12-23T06:00:00+00:00", GOOD, site="GTFM"))], D)
check("reason" in p, "another site's numbers are never used")

# ---------------------------------------------------------------- the line, the row, the command
pk = {"n": 8.7, "mornings": [("2026-12-25", 3.1), ("2026-12-26", 5.6)], "stem": "202612230721", "run": "2026122306"}
line = sf.shadow_line(D, pk)
check(line and "8.7\"" in line and "13.5\"" in line and "headline" in line and "not Rendezvous Bowl" in line
      and "not our call" in line and "Fri 12/25 3.1\"" in line, "the brief line: NBM by morning, N, S, the headline, not the Bowl, not the call")
for n in (5.9, 12.0, 0.0):
    check(sf.shadow_line(D, {**pk, "n": n}) is None and sf.shadow_row(D, {**pk, "n": n}) is None,
          f"no line and no row at N = {n}")
row = sf.shadow_row(D, pk)
check(row["source"] == "shadow-jh155" and row["site"] == "JHRV" and row["start"] == row["snow_from"] == "2026-12-25"
      and row["end"] == row["snow_to"] == "2026-12-26" and row["snow_ml"] == "13.485" and row["water_ml"] == ""
      and row["note"] == "nbm06z=8.7 run=2026122306 snapshot=202612230721", "the row: mornings D+2..D+3, S, N in the note, water blank")

with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    HEAD = ("issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note,snow_lo,snow_hi,snow_from,snow_to,"
            "pw_ml,pw_lo,pw_hi,method,writer\n")
    log = t / "forecasts.csv"
    write(log, "# c\n" + HEAD)
    snaps = [("202612230721", snap("2026-12-23T06:00:00+00:00", GOOD))]
    ln, msg, code = js.run(D, snaps, write=True, today=D + dt.timedelta(1), log=log)
    check(code == 2 and "refused" in msg and log.read_text(encoding="utf-8").count("\n") == 2, "--write refused for a day that is not today")
    ln, msg, code = js.run(D, snaps, write=True, today=D, log=log)
    check(code == 0 and ln == line, "--write on a qualifying morning prints the line and appends the row")
    ln, msg, code = js.run(D, snaps, write=True, today=D, log=log)
    check(code == 2 and "already logged" in msg and log.read_text(encoding="utf-8").count("shadow-jh155") == 1,
          "a second --write the same day writes nothing")
    rows = list(sf.csv.DictReader(ln_ for ln_ in log.read_text(encoding="utf-8").splitlines() if not ln_.startswith("#")))
    check(len(rows) == 1 and rows[0]["snow_ml"] == "13.485" and rows[0]["method"] == "" and None not in rows[0]
          and sf.source_of(rows[0]) in sf.KNOWN_SOURCES and sf.is_shadow(rows[0]) and not sf.is_compare(rows[0])
          and not sf.unknown_source(rows[0])
          and isinstance(sf.shadow_check(rows[0], set()), tuple), "the written row reads back under the log's header and is well formed")
    ln, msg, code = js.run(D, [("202612230721", snap("2026-12-23T06:00:00+00:00", [("2026-12-25", 1), ("2026-12-26", 1)]))],
                           write=True, today=D, log=log)
    check(ln is None and code == 0 and "outside" in msg, "a non-qualifying morning: no line, nothing written, the reason on stderr")
    write(t / "flow/runs/nbm/202612230721.json", json.dumps(snaps[0][1]))
    write(t / "flow/runs/nbm/202612210721.json", json.dumps(snap("2026-12-21T06:00:00+00:00", GOOD)))
    check([s for s, _ in js.snaps_from_dir(t / "flow", D)] == ["202612230721"], "--flow reads the issue day's fetches")
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = js.main(["--issued", "2026-12-23", "--flow", str(t / "flow")])
    check(code == 0 and out.getvalue().strip() == line and "not written" in err.getvalue(), "the command prints only the line on stdout")

# ---------------------------------------------------------------- the scorer
REP_HEAD = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n"
OBS_JSON = json.dumps({"sites": [], "reports": {"JHRV": [
    {"slug": "jacksonhole-rendezvous-bowl", "primary": True}, {"slug": "jacksonhole-raymer", "compare": True},
    {"slug": "jacksonhole"}]}})


class FakeNow(dt.datetime):
    at = dt.datetime(2027, 1, 20, 18, tzinfo=dt.timezone.utc)

    @classmethod
    def now(cls, tz=None):
        return cls.at


sf.dt.datetime = FakeNow

SYS = ("2026-12-23,JHRV,2026-12-24,2026-12-25,0.60,0.30,1.00,10,medium,system,s,6,15,2026-12-25,2026-12-26,"
       "0.7,0.4,1.1,m1,fable-5.2/scan\n")


def srow(issued, n, frm=None, to=None, ml=None, site="JHRV", note=None):
    i = dt.date.fromisoformat(issued)
    a = frm or (i + dt.timedelta(2)).isoformat()
    b = to or (i + dt.timedelta(3)).isoformat()
    s = ml if ml is not None else f"{sf.shadow_number(n) or 0:g}"
    return f"{issued},{site},{a},{b},,,,{s},,shadow-jh155,{note or f'nbm06z={n:g} run=x snapshot=y'},,,{a},{b},,,,,\n"


def rep(m, resort, snow, kind="reported", window="report"):
    return f"{m},{resort},{snow},{kind},,,,{m},,{window},\n"


def setup(t, rows, reports):
    write(t / "main/live/forecasts.csv", "# c\n" + HEAD + rows)
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + reports)
    write(t / "main/pipeline/obs.json", OBS_JSON)
    write(t / "obs/daily/2027-01-19.json", json.dumps({"fetched": "x", "stations": {}}))


def score(t):
    sys.argv = ["score_forecasts.py", str(t / "main"), str(t / "obs"), ""]
    with contextlib.redirect_stdout(io.StringIO()):
        sf.main()
    return (t / "obs/latest/scorecard.md").read_text()


def strip_shadow(card):
    """The scorecard without the shadow block (its heading through the first blank line) and the clock line."""
    out, skip = [], False
    for ln_ in card.splitlines():
        if ln_.startswith("### Jackson Hole headline shadow"):
            skip = True
        if not skip and not ln_.startswith("Updated "):
            out.append(ln_)
        if skip and ln_ == "":
            skip = False
    return out


BASE_REP = "".join(rep(m, s, v) for m in ("2026-12-25", "2026-12-26")
                   for s, v in (("jacksonhole", 9), ("jacksonhole-rendezvous-bowl", 4), ("jacksonhole-raymer", 9)))
with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
    a, b = pathlib.Path(a), pathlib.Path(b)
    setup(a, SYS, BASE_REP)
    setup(b, SYS + srow("2026-12-23", 8.0), BASE_REP)
    ca, cb = score(a), score(b)
    other = lambda t: {p.relative_to(t / "obs").as_posix(): p.read_bytes() for p in (t / "obs").rglob("*")  # noqa: E731
                       if p.is_file() and p.name != "scorecard.md"}
    check(other(a) == other(b) and strip_shadow(ca) == strip_shadow(cb) and "headline shadow" not in ca,
          "a shadow row changes no other output byte for byte (ledgers, scored files, the rest of the scorecard)")
    check("Counted rows: 1; units (overlapping or touching mornings): 1; waiting: 0; not counted: 0." in cb
          and "Counts only" in cb and "T =" not in cb, "one counted row: counts only, no value")
    res = sf.score_shadow([dict(zip(HEAD.strip().split(","), srow("2026-12-23", 8.0).strip().split(",")))], b / "main", FakeNow.at)
    x = res["counted"][0]
    check(x["r"] == 18.0 and x["n"] == 8.0 and x["s"] == 12.4 and abs(x["d"] - ((18 - 12.4) - (18 - 8))) < 1e-9,
          "R is the headline (9 + 9 = 18), not Rendezvous Bowl (8); d = |R - S| - |R - N|")
    real = sf.score_shadow

    def boom(*_a, **_k):
        raise RuntimeError("test failure")

    sf.score_shadow = boom
    try:
        cf = score(b)
    finally:
        sf.score_shadow = real
    check("### Jackson Hole headline shadow" in cf and "Shadow scoring failed this run: RuntimeError('test failure')" in cf
          and strip_shadow(cf) == strip_shadow(cb), "shadow scoring that throws prints a one-line error in its block, the rest unchanged")

HEADS = HEAD.strip().split(",")


def as_rows(text):
    return [dict(zip(HEADS, ln_.split(","))) for ln_ in text.strip().splitlines()]


with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + "".join(rep(f"2026-12-{k:02d}", "jacksonhole", 5) for k in range(20, 32))
          + rep("2027-01-01", "jacksonhole", 5, kind="history") + rep("2027-01-02", "jacksonhole", 5)
          + rep("2027-01-05", "jacksonhole", 5) + rep("2027-01-06", "jacksonhole", 5, kind="estimated"))
    bad = as_rows(srow("2026-12-21", 8.0) + srow("2026-12-23", 8.0, site="GTFM") + srow("2026-12-24", 8.0, frm="2026-12-25")
                  + srow("2026-12-25", 12.0, ml="18.6") + srow("2026-12-26", 8.0, ml="12.5")
                  + srow("2026-12-27", 8.0, note="nbm=8") + srow("2026-12-22", 8.0) + srow("2026-12-22", 9.0))
    res = sf.score_shadow(bad, t / "main", FakeNow.at)
    why = [w for _, w in res["not_counted"]]
    check(len(res["counted"]) == 1 and len(why) == 7 and why[0].startswith("issued before") and "site" in why[1]
          and "mornings" in why[2] and "outside" in why[3] and "1.55" in why[4] and "nbm06z" in why[5] and "second" in why[6],
          "not counted, each with its reason: before the start, wrong site, wrong mornings, N at 12, snow_ml not 1.55 x N, "
          "no N, a second row for one day")
    late = as_rows(srow("2026-12-30", 8.0) + srow("2027-01-03", 8.0) + srow("2027-01-17", 8.0))
    res = sf.score_shadow(late, t / "main", FakeNow.at)
    check(not res["counted"] and len(res["waiting"]) == 1 and len(res["not_counted"]) == 2
          and "history" in res["not_counted"][0][1] and "estimated" in res["not_counted"][1][1],
          "a history fill or an estimate is never counted (listed after the grace days); a recent row waits")

# twenty counted rows: T over units and the reading word
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    FakeNow.at = dt.datetime(2027, 2, 10, 18, tzinfo=dt.timezone.utc)
    days = [dt.date(2026, 12, 22) + dt.timedelta(k) for k in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 13, 14, 15, 16, 17, 21, 23, 26, 31, 32)]
    reps, text = {}, ""
    for i, day in enumerate(days):
        for k in (2, 3):
            reps[(day + dt.timedelta(k)).isoformat()] = 10 if i < 10 else 2
        text += srow(day.isoformat(), 8.0)
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + "".join(rep(m, "jacksonhole", v) for m, v in sorted(reps.items())))
    rows20 = as_rows(text)
    res = sf.score_shadow(rows20[:19], t / "main", FakeNow.at)
    check(len(res["counted"]) == 19 and res["t"] is None and "Counts only" in "\n".join(sf.shadow_section(res, dt.date(2027, 2, 10))),
          "19 counted rows: counts only")
    res = sf.score_shadow(rows20, t / "main", FakeNow.at)
    unit = sf.shadow_units(res["counted"])
    starts = {}
    for x in res["counted"]:
        starts.setdefault(unit[id(x)], []).append(x["issued"])
    check(res["units"] == 5 and sorted(len(v) for v in starts.values()) == [1, 2, 2, 5, 10],
          "units: mornings that overlap or touch chain (issue days 2 apart join), 3 days apart splits")
    groups = {}
    for x in res["counted"]:
        groups.setdefault(unit[id(x)], []).append(x["d"])
    want = sum(sum(g) / len(g) for g in groups.values()) / len(groups)
    check(abs(res["t"] - want) < 1e-9 and res["ci"] is not None and res["ci"][0] <= res["t"] <= res["ci"][1],
          "T = mean over units of the unit mean of d, with a 90% interval around it")
    sec = "\n".join(sf.shadow_section(res, dt.date(2027, 1, 20)))
    word = "holds" if res["t"] <= 0 else "closes the shadow"
    check("T = " in sec and f"\"{word}\"" in sec, f"20 counted rows: T printed with the rule's word ({word})")
    res2 = dict(res, t=-0.5)
    check("\"holds\"" in "\n".join(sf.shadow_section(res2, dt.date(2027, 1, 20))) and
          "\"closes the shadow\"" in "\n".join(sf.shadow_section(dict(res, t=0.01), dt.date(2027, 1, 20))) and
          "\"holds\"" in "\n".join(sf.shadow_section(dict(res, t=0.0), dt.date(2027, 1, 20))),
          "T at or below 0 reads holds; above 0 closes")
    FakeNow.at = dt.datetime(2027, 4, 30, 18, tzinfo=dt.timezone.utc)
    res = sf.score_shadow(rows20[:5], t / "main", FakeNow.at)
    sec = "\n".join(sf.shadow_section(res, dt.date(2027, 4, 30)))
    check(res["t"] is not None and "description only" in sec and "holds" not in sec and "closes" not in sec,
          "on Apr 30 2027, under 20 rows: T as a description, no verdict word")
print("all shadow checks passed")
