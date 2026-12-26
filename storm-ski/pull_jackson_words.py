"""What `research/storm_ski.py jwords` reads: the Bridger-Teton Avalanche Center's field reports and bulletins. Neither is kept here.

    python3 pull_jackson_words.py reports OUT FIRST LAST     Tetons field reports, winters named by the year they start; none before 2022-23. Through the
                                                             center's own page in Chrome (needs playwright), as the address behind it answers only there
    python3 pull_jackson_words.py bulletins OUT FIRST LAST   bulletins for Rendezvous Bowl's fresh days and the day after (avalanche.org's public list, back to 2003)
"""
import concurrent.futures
import csv
import datetime as dt
import json
import pathlib
import sys
import zoneinfo

PAGE = "https://bridgertetonavalanchecenter.org/observations/"
LIST = "https://api.avalanche.org/obs/v1/public/observation/list/?start_date[gte]={}-11-01&start_date[lte]={}-04-30&page={}&page_size=100&sort_by=start_date&sort_order=desc&bbox=-111.35,43.2,-110.55,44.0"
API, D1 = "https://api.avalanche.org/v2/public/", dt.timedelta(1)


def reports(out, winters):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        page = b.new_page()
        page.goto(PAGE, wait_until="domcontentloaded", timeout=60000)
        for y in winters:
            n, pages = 1, 1
            while n <= pages:
                x = json.loads(page.evaluate("u => fetch(u).then(r => r.text())", LIST.format(y, y + 1, n)))
                (out / f"{y}-{n}.json").write_text(json.dumps(x["results"]))
                n, pages = n + 1, x["pages"]
            print(y, x["total"], "reports")
        b.close()


def bulletins(out, winters):
    import requests
    with open(pathlib.Path(__file__).resolve().parent.parent / "rendezvous-bowl" / "rb_daily.csv") as f:
        snow = {dt.date.fromisoformat(r["date"]): float(r["bowl_in"]) for r in csv.DictReader(f) if r["bowl_in"]}
    fresh = [d for d in snow if d.year - (d.month < 8) in winters and ((d.month, d.day) >= (11, 15) or (d.month, d.day) <= (4, 15)) and d - D1 in snow and (snow[d] >= 6 or snow[d] + snow[d - D1] >= 10)]
    need, want = {d + k * D1 for d in fresh for k in (0, 1)}, {}
    for y, m in sorted({(d.year, d.month) for d in need}):
        a = dt.date(y, m, 1)
        r = requests.get(API + "products", params={"avalanche_center_id": "BTAC", "date_start": a, "date_end": (a + dt.timedelta(32)).replace(day=1)}, timeout=90)
        r.raise_for_status()
        for p in r.json():
            t = dt.datetime.fromisoformat(p["published_time"] or p["start_date"]).astimezone(zoneinfo.ZoneInfo("America/Denver"))
            if t.date() in need and any(z["name"] == "Tetons" for z in p["forecast_zone"]):
                want[p["id"]] = t

    def one(i):
        r = requests.get(f"{API}product/{i}", timeout=60)
        r.raise_for_status()
        x = r.json()
        (out / f"{i}.json").write_text(json.dumps({"mt": want[i].isoformat(), "type": x["product_type"], "bottom_line": x.get("bottom_line"), "hazard_discussion": x.get("hazard_discussion"),
                                                   "problems": [q.get("discussion") for q in x.get("forecast_avalanche_problems") or []]}))
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        list(ex.map(one, want))
    print(len(fresh), "fresh days,", len(want), "bulletins")


if __name__ == "__main__":
    to = pathlib.Path(sys.argv[2])
    to.mkdir(parents=True, exist_ok=True)
    {"reports": reports, "bulletins": bulletins}[sys.argv[1]](to, range(int(sys.argv[3]), int(sys.argv[4]) + 1))
