#!/usr/bin/env python3
"""What came out since a date that we should look at: Steenburgh's posts about products, new papers, and changes to Utah's menu. A list to read, not a judgement.

    python3 research/new_finds.py 2026-12-30           everything since that day
    python3 research/new_finds.py --menu               writes Utah's menu as it stands to research/utah_menu.txt (commit it, so the next run compares against it)

Why it exists: Steenburgh announced a point forecast tool in Nov 2023 and we found it in Dec 2026 (playbook/sources.md, "Research and tools we go by"). It sees only the places named below.
A source that can't be read is named at the top and the exit code is 1: a short list is then not a quiet month. No key. About half a minute.
"""
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
MENU = HERE / "utah_menu.txt"
BLOG = "https://wasatchweatherweenies.blogspot.com/feeds/posts/default?alt=json&max-results=100&published-min={}T00:00:00Z&start-index={}"
PRODUCT = re.compile(r"weather\.utah\.edu|new product|experimental|time series|algorithm|our (?:new |recent )?(?:paper|study|work)|journal|github|dataset", re.I)
TITLE = re.compile(r"HRRR|RRFS|AIFS|update|graphics|new |ensemble|model|resolution|forecast tool", re.I)
# people whose new papers bear on our mountains (OpenAlex ids)
AUTHORS = {"Steenburgh": "A5008048694", "Veals": "A5036297950", "Pletcher": "A5100287106", "Wasserstein": "A5093861850", "Hallar (Storm Peak Lab)": "A5038615253", "Alcott": "A5024997878",
           "Garrett": "A5031923483", "Geerts": "A5010610341", "Bytheway (HRRR in Colorado)": "A5036961371"}
TOPICS = ("HRRR precipitation", "HRRR snow", "HRRR wind terrain", '"Rapid Refresh Forecast System"', '"National Blend of Models"', "snow-to-liquid ratio", "snowfall forecast mountains", "snowfall forecast machine learning", "orographic snowfall",
          "new snow density", "Wasatch snow", "Teton snow", "Colorado snowfall", "ski resort snowfall", "AI weather precipitation western United States", "ensemble snowfall postprocessing", "wind downscaling terrain", "SNOTEL forecast")      # every word has to be in the title or summary: keep them short
MOST = 100                                              # rows a search gives; more than that is said, never cut in silence
ABOUT = re.compile(r"snow|precip|orograph|mountain|wind|forecast|ski|terrain|HRRR|RRFS|ensemble", re.I)
ELSEWHERE = re.compile(r"Himalaya|China|Tibet|Korea|Turk|Iran|India|Andes|Africa|Antarc|Greenland|Norw|hurricane|typhoon|tropical|monsoon|Taiwan|Jordan|Morocco|Vietnam|sea ice|glacier|pollen|dust|sand|air quality|solar|wind (?:farm|turbine|power)|urban", re.I)


CUT = []


def get(url):
    for tries in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
                return json.load(r)
        except Exception:  # noqa: BLE001
            if tries == 2:
                raise
            time.sleep(4 * (tries + 1))


def posts(since):
    out, start = [], 1
    while True:
        got = get(BLOG.format(since, start))["feed"].get("entry", [])
        for e in got:
            text = re.sub(r"<[^>]+>", " ", e.get("content", {}).get("$t", ""))
            hits = sorted({m.lower() for m in PRODUCT.findall(text)} | {m.lower().strip() + " in the title" for m in TITLE.findall(e["title"]["$t"])})
            if hits:
                out.append((e["published"]["$t"][:10], e["title"]["$t"], ", ".join(hits), next((x["href"] for x in e["link"] if x["rel"] == "alternate"), "")))
        if len(got) < 100:
            return out
        start += 100


def works(where):
    got = get(f"https://api.openalex.org/works?{where}&select=title,publication_date,doi&per-page={MOST}&sort=publication_date:desc")
    if got["meta"]["count"] > MOST:
        CUT.append(f"{got['meta']['count']} for {urllib.parse.unquote(where.split(',')[0].split(':', 1)[1])}")
    return got["results"]


def papers(since):
    """[(date, title, doi, why)], each paper once. The index often adds a paper weeks late, so a month's overlap is wise."""
    out = {}
    for who, i in AUTHORS.items():
        for w in works(f"filter=author.id:{i},from_publication_date:{since}"):
            out.setdefault((w["title"] or "").lower(), (w["publication_date"], w["title"], w["doi"], who))
    for q in TOPICS:
        for w in works(f"filter=title_and_abstract.search:{urllib.parse.quote(q)},from_publication_date:{since},type:article|preprint"):
            t = w["title"] or ""
            if ABOUT.search(t) and not ELSEWHERE.search(t):
                out.setdefault(t.lower(), (w["publication_date"], t, w["doi"], f"search: {q}"))
    out.pop("", None)
    return sorted(out.values(), reverse=True)


def links(page):
    """The menu's links and words, one a line, without run times."""
    got = re.findall(r'<a[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', page, re.S | re.I)
    return sorted({f"{' '.join(re.sub(r'<[^>]+>|&nbsp;', ' ', words).split())} | {href}" for href, words in got if not re.search(r"20\d{6}", href)})


def menu():
    return links(subprocess.run(["bash", str(HERE.parent / "pipeline" / "utah_get.sh"), "https://weather.utah.edu/"], capture_output=True, text=True, check=True, timeout=90).stdout)


def main(arg):
    if arg == "--menu":
        MENU.write_text("\n".join(menu()) + "\n")
        return print(MENU, "written")
    bad, out = [], []

    def part(name, make):
        try:
            rows = make()
        except Exception as e:  # noqa: BLE001  the other sources still tell
            bad.append(f"{name} ({type(e).__name__})")
            return
        out.extend(["", f"## {name}: {len(rows)}", *rows])
    part("Steenburgh's posts that name a product, a paper or data", lambda: [f"- {d} {t} [{w}] {u}" for d, t, w, u in posts(arg)])
    part("Papers", lambda: [f"- {d} {t} ({why}) {doi or ''}" for d, t, doi, why in papers(arg)])

    def changed():
        was, now = set(MENU.read_text().splitlines()), set(menu())
        if not now:
            raise ValueError("no links read")
        return [f"- new: {x}" for x in sorted(now - was)] + [f"- gone: {x}" for x in sorted(was - now)]
    part("Changes to weather.utah.edu's menu", changed)
    print(f"# New since {arg}" + (f"\n**NOT READ: {', '.join(bad)}.**" if bad else ""))
    if CUT:
        print(f"**Only the newest {MOST} read of: {'; '.join(CUT)}.** Take a later date or a narrower search.")
    print("\n".join(out))
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) != 2 or not re.fullmatch(r"--menu|\d{4}-\d\d-\d\d", sys.argv[1]):
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
