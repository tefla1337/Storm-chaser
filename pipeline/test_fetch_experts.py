#!/usr/bin/env python3
"""Tests for fetch_experts.py (run: python3 pipeline/test_fetch_experts.py). No network: fixtures in
pipeline/fixtures/experts/ (real IEM products, public domain; a made-up Blogger feed and listing page)."""
import csv, datetime as dt, json, os, re, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fetch_experts as fx

FIX = os.path.join(HERE, "fixtures", "experts")
fx.SLEEP = lambda s: None
UTC = dt.timezone.utc
NOW = dt.datetime(2026, 12, 17, 5, 0, tzinfo=UTC)
CFG = json.load(open(os.path.join(HERE, "experts.json")))


def fixture(name, mode="r"):
    with open(os.path.join(FIX, name), mode, **({} if "b" in mode else {"encoding": "latin-1"})) as f:
        return f.read()


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


calls = []
tgftp = {}  # file name -> bytes on the NWS raw-text server; empty: that server is down too
failing = set()


def fake_get(url, tries=3):
    calls.append(url)
    if any(p in url for p in failing):
        return None
    if "retrieve.py" in url:
        pil = re.search(r"pil=(\w+)", url).group(1)
        name = f"iem_{pil}.txt"
        return fixture(name, "rb") if os.path.exists(os.path.join(FIX, name)) else b""
    if "blogspot" in url:
        return fixture("blogger_feed.json", "rb")
    if "tgftp" in url:
        return tgftp.get(url.rsplit("/", 1)[1])
    if "sethsweather" in url:
        return fixture("seth_listing.html", "rb")
    raise AssertionError(url)


fx.http_get = fake_get

# ---- splitting and headers ----
prods = fx.split_products(fixture("iem_AFDSLC.txt"))
assert len(prods) == 3 and all(p.startswith("FXUS65 KSLC ") for p in prods)
assert not any("\x01" in p or "\x03" in p for p in prods)
w = (dt.date(2026, 12, 7), dt.date(2026, 12, 18))
issued, office, bbb = fx.parse_header(prods[0], *w)
assert issued == dt.datetime(2026, 12, 16, 18, 18, tzinfo=UTC) and office == "KSLC" and bbb == ""
# the date comes from the request window: day 30 in a window spanning Nov 25 - Dec 5 is Nov 30
p30 = "FXUS65 KSLC 300400\nAFDSLC\n"
assert fx.parse_header(p30, dt.date(2026, 11, 25), dt.date(2026, 12, 5))[0] == dt.datetime(2026, 11, 30, 4, 0, tzinfo=UTC)
assert fx.parse_header(p30, dt.date(2026, 12, 2), dt.date(2026, 12, 15)) is None  # no day 30 in the window (+1 day margin)
pih = fx.split_products(fixture("iem_AFDPIH.txt"))
assert [fx.parse_header(p, *w)[2] for p in pih] == ["", "CCA"]

# ---- kind / has_long_term tags ----
assert fx.classify(prods[0], "AFDSLC") == ("full", "y")       # fresh discussion
assert fx.classify(prods[1], "AFDSLC") == ("update", "y")     # ".DISCUSSION, Issued <earlier>..." carried over
riw = fx.split_products(fixture("iem_AFDRIW.txt"))[0]
assert fx.classify(riw, "AFDRIW") == ("update", "y")          # .UPDATE section
bou = fx.split_products(fixture("iem_AFDBOU.txt"))[0]
assert fx.classify(bou, "AFDBOU") == ("full", "y")            # ".DISCUSSION /Through Sunday/..."
assert fx.classify("FXUS65 KXXX 010000\nAFDXXX\n\nArea Forecast Discussion\n\n.AVIATION...\nx\n", "AFDXXX") == ("other", "n")
assert fx.classify("FXUS65 KXXX 010000\nAFDXXX\n\nArea Forecast Discussion...UPDATED\n\n.DISCUSSION...\n", "AFDXXX")[0] == "update"
assert fx.classify(fx.split_products(fixture("iem_PMDEPD.txt"))[0], "PMDEPD") == ("full", "")

# ---- request windows ----
ncfg = CFG["nws"]
assert fx.nws_chunks([], "AFDSLC", NOW, None, ncfg) == [(dt.date(2026, 12, 7), dt.date(2026, 12, 18))]  # nothing saved: 10 days
saved = [{"pil": "AFDSLC", "issued_utc": "2026-12-16T18:18Z"}, {"pil": "AFDSLC", "issued_utc": "2026-12-15T05:31Z"},
         {"pil": "AFDRIW", "issued_utc": "2026-12-01T00:00Z"}]
assert fx.nws_chunks(saved, "AFDSLC", NOW, None, ncfg) == [(dt.date(2026, 12, 15), dt.date(2026, 12, 18))]  # newest - 1 day
assert fx.nws_chunks(saved, "AFDRIW", NOW, None, ncfg)[0][0] == dt.date(2026, 12, 7)  # capped at 10 days back
back = fx.nws_chunks(saved, "AFDSLC", NOW, dt.date(2026, 10, 1), ncfg)  # --since overrides, in chunks
assert back[0][0] == dt.date(2026, 10, 1) and back[-1][1] == dt.date(2026, 12, 18)
assert all(e - s <= dt.timedelta(days=ncfg["chunk_days"]) for s, e in back)
assert all(a[1] == b[0] for a, b in zip(back, back[1:]))  # contiguous, no gap

# ---- a full run into a temp dir, then a rerun ----
tmp = tempfile.mkdtemp()
try:
    assert fx.run(CFG, tmp, now=NOW) == 0
    nws = rows(os.path.join(tmp, "nws", "index.csv"))
    assert list(nws[0].keys()) == fx.NWS_COLS
    # SLC fixture holds a repeated issuance: saved once
    assert sum(r["pil"] == "AFDSLC" for r in nws) == 2
    assert len(nws) == 2 + 1 + 1 + 2 + 1
    r = next(r for r in nws if r["path"].endswith("AFDSLC_202612161818Z.txt"))
    assert r == {"issued_utc": "2026-12-16T18:18Z", "pil": "AFDSLC", "office": "KSLC", "kind": "full",
                 "has_long_term": "y", "bytes": str(os.path.getsize(os.path.join(tmp, r["path"]))),
                 "path": "nws/AFDSLC/2026-12/AFDSLC_202612161818Z.txt", "fetched_utc": "2026-12-17T05:00Z"}
    assert any(r["path"] == "nws/AFDPIH/2026-12/AFDPIH_202612110049Z_CCA.txt" for r in nws)
    for pil in ncfg["pils"]:  # rows are appended per request: in time order within each product
        t = [r["issued_utc"] for r in nws if r["pil"] == pil]
        assert t == sorted(t), pil
    saved_text = open(os.path.join(tmp, r["path"]), encoding="latin-1").read()
    assert saved_text.startswith("FXUS65 KSLC 161818\nAFDSLC\n") and saved_text == prods[0]
    # every product asked for, one request each (7 products, one chunk each)
    assert sum("retrieve.py" in c for c in calls) == len(ncfg["pils"])

    jim = rows(os.path.join(tmp, "jim", "index.csv"))
    assert list(jim[0].keys()) == fx.JIM_COLS and len(jim) == 3
    assert jim[-1] == {"published_utc": "2026-12-16T16:04Z", "updated_utc": "2026-12-16T23:22Z",
                       "title": "Test post three, edited", "url": "https://wasatchweatherweenies.blogspot.com/2026/12/test-three.html",
                       "labels": "Snow;Record Event", "fetched_utc": "2026-12-17T05:00Z"}
    jim_url = next(c for c in calls if "blogspot" in c)
    assert "orderby=updated" in jim_url and "updated-min=2026-12-07T00%3A00%3A00Z" in jim_url

    seth = rows(os.path.join(tmp, "seth", "index.csv"))
    assert list(seth[0].keys()) == fx.SETH_COLS
    # the 2024 post is before the window; the dateless card and the script's link are skipped; the repeat once
    assert [(s["posted_date"], s["url"]) for s in seth] == [
        ("2026-12-09", "https://sethsweather.com/weather-report/test-snow-totals.-reports-below."),
        ("2026-12-16", "https://sethsweather.com/weather-report/test-storm-likely-12-21-12-23")]
    assert seth[1]["title"] == "Test storm likely 12/21-12/23"

    # no post text anywhere in the blog indexes
    for name in ("jim/index.csv", "seth/index.csv"):
        assert "MUST NOT BE SAVED" not in open(os.path.join(tmp, name), encoding="utf-8").read()

    # rerun: nothing rewritten, nothing duplicated
    before = {p: open(os.path.join(tmp, p), "rb").read() for p in
              ["nws/index.csv", "jim/index.csv", "seth/index.csv", "nws/AFDSLC/2026-12/AFDSLC_202612161818Z.txt"]}
    assert fx.run(CFG, tmp, now=NOW + dt.timedelta(hours=1)) == 0
    for p, b in before.items():
        assert open(os.path.join(tmp, p), "rb").read() == b, p

    # an edited Jim post gets a new row; its old row stays (append-only)
    feed = json.loads(fixture("blogger_feed.json"))
    feed["feed"]["entry"][1]["updated"]["$t"] = "2026-12-17T08:00:00.000-07:00"
    fx.http_get = lambda url, tries=3: json.dumps(feed).encode() if "blogspot" in url else fake_get(url)
    assert fx.run({"jim": CFG["jim"]}, tmp, now=NOW + dt.timedelta(hours=10)) == 0
    jim2 = rows(os.path.join(tmp, "jim", "index.csv"))
    assert jim2[:3] == jim and len(jim2) == 4 and jim2[3]["updated_utc"] == "2026-12-17T15:00Z"
    fx.http_get = fake_get

    # a source that fails: exit 1, the others still saved
    tmp2 = tempfile.mkdtemp()
    failing.add("pil=AFDRIW")
    assert fx.run(CFG, tmp2, now=NOW) == 1
    nws2 = rows(os.path.join(tmp2, "nws", "index.csv"))
    assert not any(r["pil"] == "AFDRIW" for r in nws2) and any(r["pil"] == "AFDSLC" for r in nws2)
    assert os.path.exists(os.path.join(tmp2, "jim", "index.csv"))
    failing.clear()
    # ... and the next run catches the missed product up
    assert fx.run(CFG, tmp2, now=NOW + dt.timedelta(hours=1)) == 0
    assert any(r["pil"] == "AFDRIW" for r in rows(os.path.join(tmp2, "nws", "index.csv")))
    shutil.rmtree(tmp2)

    # IEM down: give up after NWS_GIVE_UP failed requests in a row; the blogs, read first, are still saved
    tmp4 = tempfile.mkdtemp()
    failing.add("retrieve.py")
    calls.clear()
    assert fx.run(CFG, tmp4, now=NOW) == 1
    assert sum("retrieve.py" in c for c in calls) == fx.NWS_GIVE_UP == 2
    assert "retrieve.py" not in calls[0] and "retrieve.py" not in calls[1]
    assert all(os.path.exists(os.path.join(tmp4, d, "index.csv")) for d in ("jim", "seth"))
    failing.clear()
    # ... and the next run that reaches IEM saves everything missed
    assert fx.run(CFG, tmp4, now=NOW + dt.timedelta(hours=5)) == 0
    assert len(rows(os.path.join(tmp4, "nws", "index.csv"))) == 7
    # failures that are not in a row don't stop the run
    tmp5 = tempfile.mkdtemp()
    failing.update({"pil=AFDSLC", "pil=AFDPIH"})
    calls.clear()
    assert fx.run(CFG, tmp5, now=NOW) == 1
    assert sum("retrieve.py" in c for c in calls) == len(ncfg["pils"])
    failing.clear()
    shutil.rmtree(tmp4)
    shutil.rmtree(tmp5)

    # ---- IEM down, the NWS raw-text server up ----
    def raw_text(wmo, pil, when, local, body=".DISCUSSION...\nSnow 2\u20134 inches.\n"):
        return f"{wmo} {when}\n{pil}\n\nArea Forecast Discussion\nOffice\n{local}\n\n{body}".encode("utf-8")
    def name_of(pil):
        return ncfg["fallback"][pil].rsplit("/", 1)[1]
    def names(d):
        return [r["path"].rsplit("/", 1)[1] for r in rows(os.path.join(d, "nws", "index.csv"))]
    assert set(ncfg["fallback"]) == {*ncfg["pils"], "QPFHSD"}      # read by read_kit.py, not saved
    tmp6 = tempfile.mkdtemp()
    def iem_day(when, local):  # IEM answering every product with one issuance
        def get(url, tries=3):
            m = re.search(r"pil=(\w+)", url)
            if not m:
                return fake_get(url)
            return b"\x01" + raw_text(" ".join(name_of(m.group(1)).upper().split(".")[:2]), m.group(1), when, local) + b"\x03"
        return get
    fx.http_get = iem_day("170030", "530 PM MST Wed December 16 2026")
    assert fx.run(CFG, tmp6, now=NOW) == 0 and not os.path.exists(os.path.join(tmp6, "nws", "fallback.csv"))
    fx.http_get = fake_get
    failing.add("retrieve.py")
    for pil in ncfg["pils"]:
        wmo = name_of(pil).upper().split(".")
        tgftp[name_of(pil)] = raw_text(f"{wmo[0]} {wmo[1]}", pil, "180030", "530 PM MST Thu December 17 2026")
    later = dt.datetime(2026, 12, 18, 1, 0, tzinfo=UTC)
    before = {n: open(os.path.join(tmp6, "nws", "index.csv"), "rb").read() for n in ("index",)}["index"]
    assert fx.run(CFG, tmp6, now=later) == 0  # every product read: green
    fb = rows(os.path.join(tmp6, "nws", "fallback.csv"))
    assert list(fb[0].keys()) == fx.FALLBACK_COLS and [r["pil"] for r in fb] == ncfg["pils"]
    assert open(os.path.join(tmp6, "nws", "index.csv"), "rb").read().startswith(before)  # append-only
    slc = os.path.join(tmp6, "nws/AFDSLC/2026-12/AFDSLC_202612180030Z.txt")
    assert "2\u20134 inches" in open(slc, encoding="utf-8").read()  # the long dash survives
    # the same newest issuance an hour later: nothing new, no duplicate
    n = len(names(tmp6))
    assert fx.run(CFG, tmp6, now=later + dt.timedelta(hours=1)) == 0 and len(names(tmp6)) == n
    # the window still starts from the newest issue IEM gave (Dec 17), not from the fallback's (Dec 18)
    failing.clear()
    calls.clear()
    assert fx.run(CFG, tmp6, now=later + dt.timedelta(days=2)) == 0
    assert "pil=AFDSLC&sdate=2026-12-16&" in next(c for c in calls if "pil=AFDSLC" in c)
    assert not any("tgftp" in c for c in calls)  # IEM up: the fallback isn't touched
    # IEM silent for over FALLBACK_DAYS: red even though the fallback works
    failing.add("retrieve.py")
    assert fx.run(CFG, tmp6, now=NOW + dt.timedelta(days=4)) == 1
    # ... judged per product: IEM giving the others doesn't hide one it has stopped giving
    failing.clear()
    tmp8 = tempfile.mkdtemp()
    shutil.copytree(tmp6, tmp8, dirs_exist_ok=True)
    day4 = dt.datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
    fresh = {p: raw_text(" ".join(name_of(p).upper().split(".")[:2]), p, "201130", "430 AM MST Sun December 20 2026")
             for p in ncfg["pils"]}
    def only_down(pil):
        def get(url, tries=3):
            if "retrieve.py" in url:
                p = re.search(r"pil=(\w+)", url).group(1)
                return None if p == pil else b"\x01" + fresh[p] + b"\x03"
            return fresh[next(p for p in fresh if name_of(p) in url)] if "tgftp" in url else fake_get(url)
        return get
    fx.http_get = only_down("AFDRIW")
    assert fx.run(CFG, tmp8, now=day4) == 1  # AFDRIW's newest from IEM is days old
    # ... and one miss right after an outage is no alarm once IEM has given that product again
    fresh.update({p: t.replace(b" 201130\n", b" 201150\n").replace(b"430 AM", b"450 AM") for p, t in fresh.items()})
    fx.http_get = only_down("none")
    assert fx.run(CFG, tmp8, now=day4) == 0
    fx.http_get = only_down("AFDRIW")
    assert fx.run(CFG, tmp8, now=day4 + dt.timedelta(hours=1)) == 0
    fx.http_get = fake_get
    shutil.rmtree(tmp8)
    failing.add("retrieve.py")
    # one product missing on both servers, or a backfill: red
    gone = tgftp.pop(name_of("AFDGJT"))
    assert fx.run(CFG, tmp6, now=later) == 1
    tgftp[name_of("AFDGJT")] = gone
    assert fx.run(CFG, tmp6, now=later, since=dt.date(2026, 12, 16)) == 1
    # only the product IEM did not give is read from the fallback
    failing.clear()
    failing.add("pil=AFDRIW")
    calls.clear()
    assert fx.run(CFG, tmp6, now=later) == 0
    assert [c.rsplit("/", 1)[1] for c in calls if "tgftp" in c] == [name_of("AFDRIW")]
    failing.clear()
    shutil.rmtree(tmp6)
    # refused: a stale file whose day fits this month, no date line, another product's text, a future time
    failing.add("retrieve.py")
    good = tgftp[name_of("AFDSLC")]
    for bad in (good.replace(b"December 17 2026", b"November 15 2026"), good.replace(b"530 PM", b"later"),
                good.replace(b"AFDSLC", b"AFDBOU"), good.replace(b"180030", b"200030").replace(b"17 2026", b"19 2026")):
        tmp7 = tempfile.mkdtemp()
        tgftp[name_of("AFDSLC")] = bad
        fx.run(CFG, tmp7, now=later)
        assert not any(p.startswith("AFDSLC") for p in names(tmp7)), bad[:60]
        shutil.rmtree(tmp7)
    # an old but self-consistent file is not read as the newest: not saved, and the run is red
    tgftp[name_of("AFDSLC")] = good
    tmp9 = tempfile.mkdtemp()
    got = fx.run_fallback(ncfg, tmp9, later + dt.timedelta(days=4), ["AFDSLC"], set(), set())
    assert got == (0, False) and not os.path.exists(os.path.join(tmp9, "nws"))
    # stopped between listing a file and indexing it: the next run indexes it, still as a fallback copy, once
    real_save = fx.save_product
    def cut(*a):
        real_save(*a)
        raise KeyboardInterrupt
    fx.save_product = cut
    try:
        fx.run_fallback(ncfg, tmp9, later, ["AFDSLC"], set(), set())
    except KeyboardInterrupt:
        pass
    fx.save_product = real_save
    fx.run(CFG, tmp9, now=later)
    assert names(tmp9).count("AFDSLC_202612180030Z.txt") == 1
    assert [r["pil"] for r in rows(os.path.join(tmp9, "nws", "fallback.csv"))].count("AFDSLC") == 1
    shutil.rmtree(tmp9)
    # a real old issuance keeps its own month: Nov 18 text is filed under November, not December
    old = good.replace(b"December 17 2026", b"November 17 2026")
    assert fx.parse_latest(old.decode("latin-1"), later)[0] == dt.datetime(2026, 11, 18, 0, 30, tzinfo=UTC)
    failing.clear()
    tgftp.clear()

    # a run cut short (kill or exception at the 4th product's request) still leaves one row per saved file,
    # and a file saved with no row (stopped between writing it and its row) is indexed by the next run
    def all_files(d):
        return sorted(os.path.relpath(os.path.join(r, f), d).replace(os.sep, "/")
                      for r, _, fs in os.walk(os.path.join(d, "nws")) for f in fs if f.endswith(".txt"))
    for exc in (KeyboardInterrupt, RuntimeError):
        tmp3 = tempfile.mkdtemp()
        n = [0]
        def stopping_get(url, tries=3, exc=exc):
            if "retrieve.py" in url:
                n[0] += 1
                if n[0] == 4:
                    raise exc("stopped")
            return fake_get(url)
        fx.http_get = stopping_get
        try:
            fx.run(CFG, tmp3, now=NOW)
        except KeyboardInterrupt:
            pass
        fx.http_get = fake_get
        idx = os.path.join(tmp3, "nws", "index.csv")
        assert sorted(r["path"] for r in rows(idx)) == all_files(tmp3) and len(all_files(tmp3)) == 5, exc
        # stopped between writing a file and its row: drop the AFDPIH CCA row, keep the file
        lines = open(idx, encoding="utf-8").read().splitlines(True)
        open(idx, "w", encoding="utf-8").write("".join(l for l in lines if "_CCA.txt" not in l))
        assert fx.run(CFG, tmp3, now=NOW + dt.timedelta(hours=1)) == 0
        got = rows(idx)
        assert sorted(r["path"] for r in got) == all_files(tmp3) and len(got) == 7, exc  # exactly one row each
        cca = next(r for r in got if r["path"].endswith("_CCA.txt"))
        assert (cca["issued_utc"], cca["pil"], cca["office"], cca["fetched_utc"]) == \
            ("2026-12-11T00:49Z", "AFDPIH", "KPIH", "2026-12-17T06:00Z")
        assert cca["bytes"] == str(os.path.getsize(os.path.join(tmp3, cca["path"])))
        assert fx.run(CFG, tmp3, now=NOW + dt.timedelta(hours=2)) == 0 and len(rows(idx)) == 7  # no duplicates
        shutil.rmtree(tmp3)
finally:
    shutil.rmtree(tmp)

# ---- CLI: an empty --since (the dispatch input left blank) is no backfill ----
seen = {}
fx.run = lambda cfg, out, since=None: seen.update(since=since, out=out) or 0
assert fx.main([os.path.join(HERE, "experts.json"), "/tmp/x", "--since", ""]) == 0 and seen["since"] is None
assert fx.main([os.path.join(HERE, "experts.json"), "/tmp/x", "--since", "2026-10-01"]) == 0
assert seen["since"] == dt.date(2026, 10, 1) and seen["out"] == "/tmp/x"

# ---- the workflow keeps the branch append-only: never a force push ----
wf = open(os.path.join(HERE, "..", ".github", "workflows", "experts.yml"), encoding="utf-8").read()
assert "--force" not in wf and "push -f" not in wf and "+HEAD" not in wf
assert "checkout_branch.sh" in wf and "experts-archiver" in wf

print("fetch_experts: all tests passed")
