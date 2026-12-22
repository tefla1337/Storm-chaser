#!/usr/bin/env python3
"""Expert write-up archive: a dated, append-only record of what the experts wrote and when (Dec 17 2026).

Run by .github/workflows/experts.yml. Usage: fetch_experts.py <experts.json> <archive_dir> [--since YYYY-MM-DD]
Writes into a checkout of the `experts` branch. Nothing already saved is ever rewritten or removed; every
index file only grows. Collection only: nothing here reads numbers out of a write-up or scores it.

NWS (public domain; whole text). Every issuance of each product in experts.json "nws" "pils":
  nws/<PIL>/<YYYY-MM>/<PIL>_<YYYYMMDDHHMM>Z.txt   one file per issuance, named by the WMO header's issue time
                                                 (UTC); a correction or amendment issued at the same minute
                                                 carries its BBB code: ..._<YYYYMMDDHHMM>Z_CCA.txt
  nws/index.csv    issued_utc, pil, office, kind, has_long_term, bytes, path, fetched_utc
                   Exactly one row per saved file. Rows are appended after each request (sorted within it),
                   so a run cut short loses at most the rows of one request; each run first indexes any file
                   under nws/ that has no row (fetched_utc = that run's time). Sort by issued_utc to read in
                   time order. File names follow the WMO header time; IEM's own product ids follow the local
                   time line in the text and can differ by 1-3 minutes.
  Known limitation: two different products with the same header minute and the same BBB keep only the
  first (none seen in Dec 2026 data).
  Source: IEM's AFOS archive, retrieve.py?pil=..&sdate=..&edate=..&fmt=text (edate exclusive; products are
  separated by \\x01 ... \\x03). One request per product per chunk of `chunk_days`, 1 s apart, retries with
  backoff. Window per product: from its newest saved issue time minus `overlap_days`, but no more than
  `max_back_days` back, to today; with --since, from that date (backfill; IEM keeps the history). The
  header gives day-of-month and time only; the date comes from the request window, which is shorter than
  a month, so the day is unambiguous.
  When IEM is down (NWS_GIVE_UP requests in a row fail after their retries) the rest of its requests are
  skipped: at up to 3.5 min per dead request, seven would outlast the workflow step (Dec 21 2026). The next
  normal run that reaches IEM catches up from each product's newest saved issue time (within max_back_days).
  A --since backfill that gave up does not catch up by itself: dispatch it again with the same date.
  Fallback while IEM is down (Dec 22 2026): each product IEM did not give is read from the NWS's own raw-text
  server (experts.json "fallback", tgftp.nws.noaa.gov: byte-identical to IEM's copy for all seven products on
  Dec 22) and saved under the same path and index as usual. That server keeps only the newest issuance, so
  one replaced between two runs is missed until IEM is back. For that reason
    nws/fallback.csv   issued_utc, pil, path, fetched_utc: every file saved this way, append-only
  and those rows are left out when the request window is worked out, so the catch-up still starts from the
  newest issue IEM gave us. Not used: api.weather.gov, which drops every non-ASCII character ("2-4 inches"
  typed with a long dash comes out as "24 inches"; 52 of 218 products differed, Dec 15-22 2026). The month and
  year come from the text's own local date line; a text whose date line disagrees with its header, or whose issue
  is over FALLBACK_DAYS old, is refused and counts as not read.
  A run where the fallback read every product IEM did not give ends 0 with a warning, until any of those
  products' newest issue from IEM is over FALLBACK_DAYS old: then it ends 1, while the 10-day catch-up window
  can still fill the gaps.
  kind and has_long_term are rough tags read from the section headings, for finding things, not for scoring:
    kind (AFD): "update" when the title says UPDATE, a .UPDATE section is present, or the discussion section
      is carried over from an earlier issuance (".DISCUSSION, Issued <earlier time>...", Salt Lake City's
      style); otherwise "full" when it has a .DISCUSSION / .SHORT TERM / .LONG TERM section; else "other".
      PMD products: "full".
    has_long_term (AFD): "y" when a .LONG TERM, .EXTENDED or .DISCUSSION section is present (all five offices
      write one .DISCUSSION covering every period as of Dec 2026), else "n". Blank for PMD products.

Jim Steenburgh, Wasatch Weather Weenies (copyrighted: links and dates only, no post text):
  jim/index.csv    published_utc, updated_utc, title, url, labels, fetched_utc
  Blogger JSON summary feed (/feeds/posts/summary: no post bodies downloaded) ordered by update time, from `max_back_days` back (or --since). One row per post per
  update time: an edited post gets a new row and its old rows stay.

Seth Linden, Seth's Weather Report (copyrighted: links and dates only, no post text):
  seth/index.csv   posted_date, title, url, fetched_utc
  The listing page (server-rendered; each post is a link ./weather-report/<slug> holding its title and a
  date like "Dec 16, 2026"). One row per post URL, for posts dated from `max_back_days` back (or --since).
  The page gives a date, not a time.

Order: the two blogs first, then NWS, so an IEM outage cannot stop the blog indexes.

Exit status: 0 when every source was read (NWS: from IEM or the fallback, see above), 1 when any failed (what the others saved is still written, and
the workflow publishes it). Prints a one-line count per source.
"""
import csv
import datetime as dt
import gzip
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

UA = "storm-chaser expert archive (github.com/tefla1337/Storm-chaser); hourly at most, ~9 requests"
SLEEP = time.sleep  # tests replace it
NWS_GIVE_UP = 2  # failed NWS requests in a row before the rest are skipped this run
FALLBACK_DAYS = 3  # IEM silent this long on a product: the run fails even if the fallback works
FALLBACK_COLS = ["issued_utc", "pil", "path", "fetched_utc"]
NWS_COLS = ["issued_utc", "pil", "office", "kind", "has_long_term", "bytes", "path", "fetched_utc"]
JIM_COLS = ["published_utc", "updated_utc", "title", "url", "labels", "fetched_utc"]
SETH_COLS = ["posted_date", "title", "url", "fetched_utc"]


# ---------- fetching ----------

def http_get(url, tries=3):
    """GET -> bytes (gzip handled). Backoff on 5xx/429/network errors; None on failure or another 4xx."""
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    body = gzip.decompress(body)
                return body
        except urllib.error.HTTPError as e:
            print(f"  HTTP {e.code} {url[:160]}")
            if e.code < 500 and e.code != 429:
                return None
        except Exception as e:  # network hiccup or a truncated body
            print(f"  error {e} {url[:160]}")
        if i < tries - 1:
            SLEEP(10 * 2 ** i)
    return None


def stamp(t):
    return t.strftime("%Y-%m-%dT%H:%MZ")


def read_index(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def append_index(path, cols, rows):
    if not rows:
        return
    new = not os.path.exists(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerows(rows)


# ---------- NWS ----------

WMO = re.compile(r"^([A-Z]{4}\d{2}) ([A-Z]{4}) (\d{2})(\d{2})(\d{2})(?: ([A-Z]{3}))?\s*$")
HEAD = re.compile(r"^\.([A-Z]+(?: [A-Z]+)*)")


def split_products(raw):
    """IEM text -> list of product texts, each starting at its WMO header line."""
    out = []
    for part in raw.split("\x01"):
        part = part.replace("\x03", "").replace("\r", "")
        lines = part.split("\n")
        for i, line in enumerate(lines[:6]):
            if WMO.match(line):
                text = "\n".join(lines[i:]).strip("\n") + "\n"
                out.append(text)
                break
    return out


def parse_header(text, sdate, edate):
    """-> (issued datetime UTC, office, BBB or '') or None. sdate/edate: the request window (dates)."""
    m = WMO.match(text.split("\n", 1)[0])
    if not m:
        return None
    day, hh, mm = int(m.group(3)), int(m.group(4)), int(m.group(5))
    d = sdate - dt.timedelta(days=1)
    hits = []
    while d <= edate:
        if d.day == day:
            hits.append(d)
        d += dt.timedelta(days=1)
    if len(hits) != 1 or hh > 23 or mm > 59:
        return None
    issued = dt.datetime(hits[0].year, hits[0].month, hits[0].day, hh, mm, tzinfo=dt.timezone.utc)
    return issued, m.group(2), m.group(6) or ""


def classify(text, pil):
    """-> (kind, has_long_term). Rough tags from the section headings (module header)."""
    if not pil.startswith("AFD"):
        return "full", ""
    lines = text.split("\n")
    title = next((l for l in lines[:12] if "Discussion" in l), "")
    heads = [l for l in lines if HEAD.match(l)]
    names = [HEAD.match(l).group(1).strip() for l in heads]
    disc = [l for l, n in zip(heads, names) if n in ("DISCUSSION", "SHORT TERM", "LONG TERM", "EXTENDED")]
    if "UPDATE" in title.upper() or "UPDATE" in names or any(", Issued" in l for l in disc):
        kind = "update"
    elif disc:
        kind = "full"
    else:
        kind = "other"
    has_lt = "y" if any(n in ("LONG TERM", "EXTENDED", "DISCUSSION") for n in names) else "n"
    return kind, has_lt


DATE_LINE = re.compile(r"^\s*\d{1,2}:?\d{2} [AP]M [A-Z]{2,4} [A-Z]{3} ([A-Z]{3})[A-Z]* (\d{1,2}) (\d{4})\s*$", re.I | re.M)


def parse_latest(text, now):
    """Header of a "newest issuance" file, which has no request window: -> parse_header's tuple, or None unless
    the text's own local date line is within a day of the header's date and the issue time is not in the future."""
    m = DATE_LINE.search("\n".join(text.split("\n")[:12]))
    if not m:
        return None
    try:
        local = dt.datetime.strptime(" ".join(m.groups()), "%b %d %Y").date()
    except ValueError:
        return None
    head = parse_header(text, local, local + dt.timedelta(days=1))
    return head if head and head[0] <= now + dt.timedelta(hours=1) else None


def nws_chunks(rows, pil, now, since, cfg):
    """Request windows [(sdate, edate exclusive)] for one product."""
    if since:
        start = since
    else:
        floor = (now - dt.timedelta(days=cfg["max_back_days"])).date()
        times = [r["issued_utc"] for r in rows if r["pil"] == pil]
        if times:
            newest = dt.datetime.strptime(max(times), "%Y-%m-%dT%H:%MZ")
            start = max((newest - dt.timedelta(days=cfg["overlap_days"])).date(), floor)
        else:
            start = floor
    end = now.date() + dt.timedelta(days=1)  # exclusive: through today (UTC)
    out, s = [], start
    while s < end:
        e = min(s + dt.timedelta(days=cfg["chunk_days"]), end)
        out.append((s, e))
        s = e
    return out


def nws_path(pil, issued, bbb):
    name = f"{pil}_{issued:%Y%m%d%H%M}Z" + (f"_{bbb}" if bbb else "") + ".txt"
    return f"nws/{pil}/{issued:%Y-%m}/{name}"


FILE = re.compile(r"^([A-Z0-9]+)_(\d{12})Z(?:_([A-Z]{3}))?\.txt$")


def nws_row(text, pil, issued, office, path, nbytes, now):
    kind, has_lt = classify(text, pil)
    return {"issued_utc": stamp(issued), "pil": pil, "office": office, "kind": kind,
            "has_long_term": has_lt, "bytes": nbytes, "path": path, "fetched_utc": stamp(now)}


def index_orphans(out, known, now):
    """Rows for files under nws/ with no index row (left by a run cut short between writing and indexing)."""
    rows, base = [], os.path.join(out, "nws")
    if not os.path.isdir(base):
        return rows
    for pil in sorted(os.listdir(base)):
        pdir = os.path.join(base, pil)
        if not os.path.isdir(pdir):
            continue
        for month in sorted(os.listdir(pdir)):
            mdir = os.path.join(pdir, month)
            if not os.path.isdir(mdir):
                continue
            for name in sorted(os.listdir(mdir)):
                m = FILE.match(name)
                path = f"nws/{pil}/{month}/{name}"
                if not m or m.group(1) != pil or path in known:
                    continue
                with open(os.path.join(mdir, name), "rb") as f:
                    data = f.read()
                text = data.decode("latin-1")
                wmo = WMO.match(text.split("\n", 1)[0])
                issued = dt.datetime.strptime(m.group(2), "%Y%m%d%H%M").replace(tzinfo=dt.timezone.utc)
                rows.append(nws_row(text, pil, issued, wmo.group(2) if wmo else "", path, len(data), now))
                known.add(path)
    rows.sort(key=lambda r: (r["issued_utc"], r["pil"], r["path"]))
    return rows


def save_product(text, pil, head, out, known, now):
    """Save one issuance unless its path is already on file -> its index row, or None."""
    issued, office, bbb = head
    path = nws_path(pil, issued, bbb)
    full = os.path.join(out, path)
    if path in known or os.path.exists(full):
        return None
    os.makedirs(os.path.dirname(full), exist_ok=True)
    data = text.encode("latin-1")
    with open(full, "wb") as f:
        f.write(data)
    known.add(path)
    return nws_row(text, pil, issued, office, path, len(data), now)


def run_fallback(cfg, out, now, pils, known, listed):
    """Newest issuance of each product from the NWS raw-text server -> (new issuances saved, all read?).
    listed: paths already in nws/fallback.csv."""
    total, ok, dead = 0, True, 0
    for pil in pils:
        url = cfg.get("fallback", {}).get(pil)
        if not url or dead >= NWS_GIVE_UP:
            ok = False
            continue
        SLEEP(1)
        raw = http_get(url, tries=1)
        if raw is None:
            print(f"  nws {pil}: fallback failed")
            ok, dead = False, dead + 1
            continue
        dead = 0
        texts = split_products(raw.decode("latin-1"))
        head = parse_latest(texts[0], now) if len(texts) == 1 else None
        if head is None or texts[0].split("\n")[1].strip() != pil:
            print(f"  nws {pil}: fallback text unreadable (header, product or date line); skipped")
            ok = False
            continue
        if head[0] < now - dt.timedelta(days=FALLBACK_DAYS):
            print(f"  nws {pil}: fallback text is old ({stamp(head[0])}); skipped")
            ok = False
            continue
        path = nws_path(pil, head[0], head[2])
        if path in known or os.path.exists(os.path.join(out, path)):
            continue
        if path not in listed:
            # listed before the file exists: a run cut short must not let the file pass for one IEM gave us
            append_index(os.path.join(out, "nws", "fallback.csv"), FALLBACK_COLS,
                         [{"issued_utc": stamp(head[0]), "pil": pil, "path": path, "fetched_utc": stamp(now)}])
        row = save_product(texts[0], pil, head, out, known, now)
        if row:
            append_index(os.path.join(out, "nws", "index.csv"), NWS_COLS, [row])
            total += 1
    return total, ok


def run_nws(cfg, out, now, since):
    """-> (new issuances saved, ok)."""
    index = os.path.join(out, "nws", "index.csv")
    rows = read_index(index)
    known = {r["path"] for r in rows}
    orphans = index_orphans(out, known, now)
    if orphans:
        print(f"  nws: indexed {len(orphans)} saved file(s) that had no index row")
        append_index(index, NWS_COLS, orphans)
        rows += orphans
    fell_back = {r["path"] for r in read_index(os.path.join(out, "nws", "fallback.csv"))}
    rows = [r for r in rows if r["path"] not in fell_back]  # only what IEM gave us sets the window
    total, first, dead, missed = 0, True, 0, []
    for pil in cfg["pils"]:
        if dead >= NWS_GIVE_UP:
            missed.append(pil)
            continue
        for sdate, edate in nws_chunks(rows, pil, now, since, cfg):
            if not first:
                SLEEP(1)
            first = False
            q = urllib.parse.urlencode({"pil": pil, "sdate": sdate.isoformat(), "edate": edate.isoformat(),
                                        "fmt": "text", "limit": 9999})
            raw = http_get(f"{cfg['url']}?{q}")
            if raw is None:
                print(f"  nws {pil} {sdate}..{edate}: fetch failed")
                dead += 1
                if pil not in missed:
                    missed.append(pil)
                if dead >= NWS_GIVE_UP:
                    print(f"  nws: {dead} requests in a row failed; skipping the rest this run")
                    break
                continue
            dead = 0
            new_rows = []
            for text in split_products(raw.decode("latin-1")):
                head = parse_header(text, sdate, edate)
                if head is None:
                    print(f"  nws {pil}: unreadable header {text.splitlines()[0]!r}; skipped")
                    continue
                row = save_product(text, pil, head, out, known, now)
                if row:
                    new_rows.append(row)
            new_rows.sort(key=lambda r: (r["issued_utc"], r["pil"], r["path"]))
            append_index(index, NWS_COLS, new_rows)  # per request: a run cut short loses at most these rows
            rows += new_rows
            total += len(new_rows)
    if not missed:
        return total, True
    n, ok = run_fallback(cfg, out, now, missed, known, fell_back)
    print(f"  nws: IEM gave nothing for {', '.join(missed)}; {n} new from the NWS raw-text server")
    if since:
        return total + n, False  # a backfill needs IEM's history
    newest = {pil: max((r["issued_utc"] for r in rows if r["pil"] == pil), default="never") for pil in missed}
    late = [f"{pil} ({t})" for pil, t in newest.items()
            if t == "never" or t < stamp(now - dt.timedelta(days=FALLBACK_DAYS))]
    if late:
        print(f"::error::IEM's newest issue is over {FALLBACK_DAYS} days old for {', '.join(late)}; in-between "
              f"issuances are lost if this goes on past {cfg['max_back_days']} days")
        return total + n, False
    if ok:
        print("::warning::IEM is down; the newest NWS discussions came from the NWS raw-text server instead")
    return total + n, ok


# ---------- Jim (Blogger feed) ----------

def to_utc(s):
    return stamp(dt.datetime.fromisoformat(s).astimezone(dt.timezone.utc))


def parse_blogger(feed):
    """Blogger JSON feed -> rows without fetched_utc (no post text is read)."""
    rows = []
    for e in feed.get("feed", {}).get("entry", []) or []:
        url = next((l["href"] for l in e.get("link", []) if l.get("rel") == "alternate"), "")
        rows.append({"published_utc": to_utc(e["published"]["$t"]), "updated_utc": to_utc(e["updated"]["$t"]),
                     "title": e.get("title", {}).get("$t", "").strip(), "url": url,
                     "labels": ";".join(c["term"] for c in e.get("category", []))})
    return rows


def run_jim(cfg, out, now, since):
    index = os.path.join(out, "jim", "index.csv")
    known = {(r["url"], r["updated_utc"]) for r in read_index(index)}
    floor = since or (now - dt.timedelta(days=cfg["max_back_days"])).date()
    got, start, size = [], 1, cfg["page_size"]
    while True:
        q = urllib.parse.urlencode({"alt": "json", "orderby": "updated", "max-results": size,
                                    "start-index": start, "updated-min": f"{floor.isoformat()}T00:00:00Z"})
        raw = http_get(f"{cfg['feed']}?{q}")
        if raw is None:
            return 0, False
        try:
            page = parse_blogger(json.loads(raw))
        except (ValueError, KeyError) as e:
            print(f"  jim: unreadable feed ({e})")
            return 0, False
        got += page
        if len(page) < size or start > 2000:
            break
        start += size
        SLEEP(1)
    new = []
    for r in sorted(got, key=lambda r: (r["updated_utc"], r["url"])):
        if (r["url"], r["updated_utc"]) not in known:
            known.add((r["url"], r["updated_utc"]))
            new.append(dict(r, fetched_utc=stamp(now)))
    append_index(index, JIM_COLS, new)
    return len(new), True


# ---------- Seth (listing page) ----------

DATE = re.compile(r"^([A-Z][a-z]{2}) (\d{1,2}), (\d{4})$")


class _Cards(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards, self.cur, self.depth = [], None, 0

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        if self.cur is not None:
            self.depth += 1
            return
        href = dict(attrs).get("href") or ""
        if href.startswith("./weather-report/"):
            self.cur, self.depth = {"href": href, "text": []}, 1

    def handle_endtag(self, tag):
        if tag == "a" and self.cur is not None:
            self.depth -= 1
            if self.depth == 0:
                self.cards.append(self.cur)
                self.cur = None

    def handle_data(self, data):
        if self.cur is not None and data.strip():
            self.cur["text"].append(data.strip())


def parse_seth(html, base):
    """Listing page -> rows without fetched_utc: posted_date, title, url (no post text is read)."""
    p = _Cards()
    p.feed(html)
    rows, seen = [], set()
    for c in p.cards:
        dates = [t for t in c["text"] if DATE.match(t)]
        if not dates:
            continue
        try:
            day = dt.datetime.strptime(dates[0], "%b %d, %Y").date()
        except ValueError:
            continue
        title = next((t for t in c["text"] if not DATE.match(t)), "")
        url = urllib.parse.urljoin(base, c["href"])
        if url not in seen:
            seen.add(url)
            rows.append({"posted_date": day.isoformat(), "title": title, "url": url})
    return rows


def run_seth(cfg, out, now, since):
    index = os.path.join(out, "seth", "index.csv")
    known = {r["url"] for r in read_index(index)}
    floor = since or (now - dt.timedelta(days=cfg["max_back_days"])).date()
    raw = http_get(cfg["url"])
    if raw is None:
        return 0, False
    rows = parse_seth(raw.decode("utf-8", "replace"), cfg["url"])
    if not rows:
        print("  seth: no posts found on the listing page (layout changed?)")
        return 0, False
    new = [dict(r, fetched_utc=stamp(now)) for r in sorted(rows, key=lambda r: (r["posted_date"], r["url"]))
           if r["url"] not in known and r["posted_date"] >= floor.isoformat()]
    append_index(index, SETH_COLS, new)
    return len(new), True


# ---------- main ----------

def run(cfg, out, now=None, since=None):
    now = now or dt.datetime.now(dt.timezone.utc).replace(second=0, microsecond=0)
    ok_all = True
    for name, fn in (("jim", run_jim), ("seth", run_seth), ("nws", run_nws)):
        if name not in cfg:
            continue
        try:
            n, ok = fn(cfg[name], out, now, since)
        except Exception as e:  # one broken source must not stop the others
            print(f"  {name}: {type(e).__name__}: {e}")
            n, ok = 0, False
        print(f"{name}: {n} new{'' if ok else ' (FAILED: see above)'}")
        ok_all &= ok
    return 0 if ok_all else 1


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    since = None
    if "--since" in argv:
        val = argv[argv.index("--since") + 1]
        args.remove(val)
        if val.strip():
            since = dt.date.fromisoformat(val.strip())
    if len(args) != 2:
        print(__doc__.split("\n")[2])
        return 2
    with open(args[0], encoding="utf-8") as f:
        cfg = json.load(f)
    return run(cfg, args[1], since=since)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
