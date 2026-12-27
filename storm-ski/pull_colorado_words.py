"""What `research/colorado_days.py words` reads: the Colorado Avalanche Information Center's field reports, public back to November 2010. The texts are not kept here.

    python3 pull_colorado_words.py OUT FIRST LAST     winters named by the year they start; about 10 requests a winter, 90 seconds for all 16
"""
import concurrent.futures
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

API = "https://api.avalanche.state.co.us/api/v2/observation_reports?"
KEEP = ("id", "observed_at", "latitude", "longitude", "description")          # nobody's name


def words(o, k):
    return {n: v for n, v in (o.get(k) or {}).items() if isinstance(v, str) and v and ("comment" in n or "description" in n)}


def page(y, n):
    q = urllib.parse.urlencode({"page": n, "per": 250, "r[observed_at_gteq]": f"{y}-11-10", "r[observed_at_lteq]": f"{y + 1}-04-20"})
    for k in range(4):
        try:
            with urllib.request.urlopen(API + q, timeout=90) as r:
                return json.load(r), int(r.headers["total-pages"])
        except OSError:
            if k == 3:
                raise
            time.sleep(3 * (k + 1))


def winter(y):
    n = pages = 1
    while n <= pages:
        got, pages = page(y, n)
        out = [{k: o.get(k) for k in KEEP} | {k: [words({"x": x}, "x") for x in o.get(k + "_observations") or []] for k in ("weather", "snowpack")} | {k + "_detail": [words(o, k + "_detail")] for k in ("weather", "snowpack")} for o in got]
        (to / f"{y}-{n}.json").write_text(json.dumps(out))
        n += 1
    return y, pages


if __name__ == "__main__":
    to = pathlib.Path(sys.argv[1])
    to.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        for r in ex.map(winter, range(int(sys.argv[2]), int(sys.argv[3]) + 1)):
            print(*r, "pages")
