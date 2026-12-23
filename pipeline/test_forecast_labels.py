#!/usr/bin/env python3
"""Checks for the forecast labels (Aybars, Dec 17 2026): every live/forecasts.csv row carries `method` (the
forecasting method version) and `writer` (<model>/<run>); definitions in pipeline/SCAN.md "Method version".
No network, no pytest. Run from anywhere: python3 pipeline/test_forecast_labels.py (exits 1 on the first failure)

Covers: the real log's header ends with the two columns and every real row still parses (structure only, no
score); the label format (blank = before versioning before 2026-12-17, unlabelled from it; malformed shown as
such; blind only on blind rows); a non-number in a pw field (shifted labels) named on the scorecard; the
scorer carries both labels onto the water and snow ledgers (old headers upgraded in place, old rows kept byte
for byte) and the scored files; the snow section's by-method and by-writer lines, counts only under 20 rows."""
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_forecasts as sf  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


# ---------------------------------------------------------------- the real log (structure only)
with (HERE.parent / "live" / "forecasts.csv").open() as f:
    lines = [ln for ln in f if not ln.startswith("#")]
head = next(csv.reader(lines[:1]))
check(head[-2:] == ["method", "writer"], "live/forecasts.csv: method and writer are the header's last two columns")
check(head[:len(sf.FIELDS)] == sf.FIELDS and head[len(sf.FIELDS):-2] == sf.SNOW_FIELDS + ["pw_ml", "pw_lo", "pw_hi"],
      "live/forecasts.csv: the older columns keep their order (append-only header)")
rows = list(csv.DictReader(lines))
bad = []
for i, r in enumerate(rows, 2):
    try:
        for k in ("issued", "start", "end"):
            dt.date.fromisoformat(r[k])
        assert r["site"] and None not in r                                   # no field past the header
        assert all(r.get(k) in (None, "") or sf.num(r[k]) is not None for k in ("pw_ml", "pw_lo", "pw_hi"))
        assert not any(sf.label_text(r, k).endswith("(malformed)") for k in sf.VERSION_FIELDS)
        assert sf.source_of(r) in sf.KNOWN_SOURCES                           # PR 64 review: a typo is never scored
        assert sf.is_compare(r) or sf.is_shadow(r) or sf.is_day(r) or all(sf.num(r[k]) is not None for k in ("water_ml", "water_lo", "water_hi"))
    except Exception:
        bad.append(i)
check(rows and not bad, f"every real row parses: dates, no extra field, pw blank or a number, labels blank or well formed, "
      f"source known (system, blind, expert or model), water numbers on our rows ({len(rows)} rows; bad: {bad})")

# ---------------------------------------------------------------- the label format
lt = sf.label_text
check(lt({}, "method") == lt({"method": " "}, "writer") == lt({"issued": "2026-12-16"}, "method") == "before versioning",
      "a blank or missing label on a row issued before 2026-12-17 prints as before versioning")
check(lt({"issued": "2026-12-17"}, "method") == lt({"issued": "2026-12-18", "writer": ""}, "writer") == "unlabelled",
      "a blank label on a row issued from 2026-12-17 (m1's start) prints as unlabelled, not before versioning")
check(lt({"method": "m1"}, "method") == "m1" and lt({"method": "m12"}, "method") == "m12", "m1, m12 are method versions")
check(all(lt({"method": v}, "method").endswith("(malformed)") for v in ("m0", "1", "v1", "M1", "m1.1", "2026-12-17")),
      "anything else in method prints as malformed")
check(lt({"writer": "fable-5.2/scan", "source": "system"}, "writer") == "fable-5.2/scan"
      and lt({"writer": "opus-5.5/chat"}, "writer") == "opus-5.5/chat"
      and lt({"writer": "unknown/afternoon", "source": "system"}, "writer") == "unknown/afternoon"
      and lt({"writer": "sonnet-5.5/blind", "source": "blind"}, "writer") == "sonnet-5.5/blind",
      "model/run writers print as logged, for every run type")
check(all(lt({"writer": v, "source": "system"}, "writer").endswith("(malformed)")
          for v in ("fable-5.2", "claude-fable-5-2/scan", "fable-5.2/morning", "Fable-5.2/scan", "fable-5.2/scan/x")),
      "a writer without a run, with the claude- prefix, an unknown run or capitals is malformed")
check(lt({"writer": "fable-5.2/blind", "source": "system"}, "writer").endswith("(malformed)")
      and lt({"writer": "fable-5.2/scan", "source": "blind"}, "writer").endswith("(malformed)"),
      "run blind only on source blind rows, and blind rows always say blind")

# ---------------------------------------------------------------- the scorer carries the labels
HEAD = ",".join(sf.FIELDS + sf.SNOW_FIELDS + ["pw_ml", "pw_lo", "pw_hi"] + sf.VERSION_FIELDS) + "\n"
OLD = "2026-12-13,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,5,medium,system,old row,3,8,2026-12-16,2026-12-16\n"
NEW = "2026-12-14,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,5,medium,system,new row,3,8,2026-12-16,2026-12-16,,,,m1,fable-5.2/scan\n"
BLIND = "2026-12-14,STORM,2026-12-15,2026-12-16,0.30,0.15,0.55,6,medium,blind,b,3,9,2026-12-16,2026-12-16,,,,m1,opus-5.5/blind\n"
# The slip the header warns about: no plot water and the three empty pw commas left out, so m1 lands in pw_ml.
SHIFTED = "2026-12-18,JHRV,2026-12-19,2026-12-19,0.30,0.15,0.55,5,medium,system,shifted,3,8,2026-12-19,2026-12-19,m1,fable-5.2/scan\n"
OBS_JSON = json.dumps({"sites": [], "reports": {"STORM": [{"slug": "steamboat", "primary": True}]}})
REP = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n2026-12-16,steamboat,6,reported,,,,2026-12-16,,report,\n"
SNAP = json.dumps({"fetched": "x", "stations": {"825:CO:SNTL": {"site": "STORM", "daily_water": {"2026-12-15": 0.2, "2026-12-16": 0.1}, "daily_depth": {}}}})
OLD_SNOW_LEDGER = sf.SNOW_LEDGER[:-2]
OLD_LEDGER = sf.LEDGER[:-2]


class FakeNow(dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return dt.datetime(2026, 12, 17, 18, tzinfo=dt.timezone.utc)


sf.dt.datetime = FakeNow

with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    write(t / "main/live/forecasts.csv", "# comment\n" + HEAD + OLD + NEW + BLIND + SHIFTED)
    write(t / "main/live/reported.csv", REP)
    write(t / "main/pipeline/obs.json", OBS_JSON)
    write(t / "obs/daily/2026-12-17.json", SNAP)
    # Ledgers written by the scorer before the labels: old header, one old row each, CRLF on the water one.
    snow_old = ",".join(OLD_SNOW_LEDGER) + "\n" + ",".join(["k0", "0"] + [""] * (len(OLD_SNOW_LEDGER) - 2)) + "\n"
    water_old = ",".join(OLD_LEDGER) + "\r\n" + ",".join(["w0", "0"] + [""] * (len(OLD_LEDGER) - 2)) + "\r\n"
    write(t / "obs/scores/snow_ledger.csv", snow_old)
    (t / "obs/scores/ledger.csv").write_bytes(water_old.encode())
    sys.argv = ["score_forecasts.py", str(t / "main"), str(t / "obs"), str(t / "flow")]
    with contextlib.redirect_stdout(io.StringIO()):
        sf.main()
    snow_raw, water_raw = (t / "obs/scores/snow_ledger.csv").read_text(), (t / "obs/scores/ledger.csv").read_bytes()
    check(snow_raw.startswith(",".join(sf.SNOW_LEDGER) + "\n" + snow_old.split("\n", 1)[1]),
          "snow ledger: header gains method,writer at the end; the old row is untouched")
    check(water_raw.startswith((",".join(sf.LEDGER) + "\r\n").encode() + water_old.encode().split(b"\n", 1)[1]),
          "water ledger: header gains method,writer at the end (CRLF kept); the old row is untouched")
    snow = {e["issued"] + e["source"]: e for e in csv.DictReader(io.StringIO(snow_raw)) if e["key"] != "k0"}
    water = {e["issued"] + e["source"]: e for e in csv.DictReader(io.StringIO(water_raw.decode())) if e["key"] != "w0"}
    check(len(snow) == 3 and None not in snow["2026-12-14system"] and
          (snow["2026-12-13system"]["method"], snow["2026-12-13system"]["writer"]) == ("", "")
          and (snow["2026-12-14system"]["method"], snow["2026-12-14system"]["writer"]) == ("m1", "fable-5.2/scan")
          and snow["2026-12-14blind"]["writer"] == "opus-5.5/blind",
          "snow ledger rows carry each forecast's method and writer (blank on the unlabelled row)")
    check(len(water) == 3 and (water["2026-12-14system"]["method"], water["2026-12-14system"]["writer"]) == ("m1", "fable-5.2/scan")
          and water["2026-12-13system"]["method"] == "",
          "water ledger rows carry them too")
    for name in ("scored_snow.csv", "scored.csv"):
        sc = list(csv.DictReader((t / "obs/scores" / name).open()))
        check(sc and all(k in sc[0] for k in sf.VERSION_FIELDS)
              and {(x["note"], x["method"], x["writer"]) for x in sc} >= {("old row", "", ""), ("new row", "m1", "fable-5.2/scan")},
              f"{name} carries method and writer")
    card = (t / "obs/latest/scorecard.md").read_text()
    snow_part = card[card.index("## Snow at the resort"):card.index("## Water at SNOTEL")]
    check("- By method version (system rows): before versioning 1; m1 1." in snow_part,
          "snow section: counted system rows by method version, unlabelled ones as before versioning")
    check("- By writer (system and blind rows): before versioning 1; fable-5.2/scan 1; opus-5.5/blind 1." in snow_part,
          "snow section: counted rows by writer, blind included")
    check("**Log check: 1 row(s)" in snow_part and "2026-12-18 JHRV (pw_ml, pw_lo)" in snow_part
          and snow_part.index("Log check") < snow_part.index("Observed ="),
          "a row whose labels shifted into pw_ml/pw_lo is named at the top of the snow section")
    check("range hit" not in snow_part.split("### By method version and writer")[1].split("###")[0],
          "under 20 rows a group prints its count only")
    sf.dt.datetime = dt.datetime

# ---------------------------------------------------------------- statistics from VERSION_THIN rows
def x(method, hit, err, source="system", writer="fable-5.2/scan", issued="2026-12-16"):
    return {"counted": True, "source": source, "method": method, "writer": writer, "hit": hit, "err": err,
            "issued": issued}


xs = [x("m1", i < 15, 1.0) for i in range(sf.VERSION_THIN)] + [x("m2", True, -2.0)] + [x("", False, 0.0)]
xs += [{**x("m1", True, 0.0), "counted": False}, x("m1", True, 0.0, source="blind", writer="opus-5.5/blind")]
out = "\n".join(sf.version_lines(xs))
check(f"m1 {sf.VERSION_THIN}, range hit 75%, bias +1.0; m2 1." in out and "before versioning 1; m1" in out,
      "at 20 rows a group adds range hit and bias; smaller groups stay counts; uncounted and blind rows stay out of the method line")
check(f"fable-5.2/scan {sf.VERSION_THIN + 2}," in out and "opus-5.5/blind 1." in out, "the writer line counts system and blind rows")
check(sf.version_lines([{**x("m1", True, 0.0), "counted": False}]) == [], "no counted rows: no lines")
out = "\n".join(sf.version_lines([x("", True, 0.0), x("", True, 0.0, issued="2026-12-18"), x("m1", True, 0.0, issued="2026-12-18")]))
check("- By method version (system rows): before versioning 1; m1 1; unlabelled 1." in out,
      "a counted blank row issued from 2026-12-17 is grouped as unlabelled, apart from before versioning")
check(sf.shifted_lines([{"pw_ml": "", "pw_lo": None}, {"pw_ml": "0.4", "pw_lo": "0.2", "pw_hi": "0.6"}]) == []
      and len(sf.shifted_lines([{"issued": "2026-12-18", "site": "X", "pw_hi": "m1"}])) == 2,
      "blank or numeric pw fields are not flagged; a non-number in any pw field is")
# ---------------------------------------------------------------- SCAN.md: what a row's dates mean, when a trip reaches COMMIT, links
import re  # noqa: E402
ROOT = pathlib.Path(__file__).resolve().parent.parent
scan = (ROOT / "pipeline" / "SCAN.md").read_text(encoding="utf-8")
win = next(ln for ln in scan.splitlines() if ln.startswith("- **Window** (`start`..`end`)"))
check("the day before the first report morning to the day before the last, each never before tomorrow" in win, "SCAN.md: a row's end is the day before its last report")
day = r"(\d{4}-\d\d-\d\d)"
a, b, c, e = re.search(rf"`end` {day}\.\.{day}, `snow_from`\.\.`snow_to` {day}\.\.{day}", win).groups()
check(tuple(map(str, sf.snow_window({"start": a, "end": b})[:2])) == (c, e), "its example: the scorer derives the same report mornings from start..end")
check("for the Wed and Thu reports, 23..23 and 23..24" in win, "its example with a first report tomorrow: start stays tomorrow, end is the day before the last")
card = next(ln for ln in scan.splitlines() if ln.startswith("- **A Tier 1–2 trip reaches COMMIT**"))
name = re.search(r'`chase-rules\.md`, "([^"]+)"', card).group(1)
check(re.search(rf'\*\*{re.escape(name)}:\*\* \d+–\d+"', (ROOT / "playbook" / "chase-rules.md").read_text(encoding="utf-8")) is not None,
      "the COMMIT test points at a line of chase-rules.md that gives inches")
check(all(s in scan for s in ("[reaches COMMIT](#at-watch-or-higher)", "**Avalanche centers**, for a Tier 1–2 trip that reaches COMMIT", "**Roads**, for a Tier 1–2 trip that reaches COMMIT")),
      "the blind forecast, avalanche and road steps use that one test")
heads = {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in re.findall(r"(?m)^#+ (.+)$", scan)}
lost = {x for x in re.findall(r"\]\(#([^)]+)\)", scan) if x not in heads}
check(not lost, f"every link inside SCAN.md has its heading: {sorted(lost)}")
print("all forecast-label checks passed")
