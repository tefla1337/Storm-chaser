#!/usr/bin/env python3
"""Do the app's words for a ski day (great, good, ok, rough: pipeline/app_days.py) match how past days skied? Rules: research/PLAN.md section 53.

Usage: python3 research/day_words.py pull|score STORM_SKI_DIR CACHE_DIR     (needs numpy and pygrib)
STORM_SKI_DIR: a checkout of research-data's storm-ski/ (with rendezvous-bowl/ and stakes/ beside it). research/day_words_days.csv: the days with a written account.
pull reads the forecasts and prints counts, never a rating. score prints the reading.

What each day is built from, as close to the live page as the archives allow:
  snow      Alta: the Collins stake. Jackson: Rendezvous Bowl. Elsewhere: the morning report the case gives, else research-data stakes/ (6"+ only), else 0", so the
            10"-in-two-mornings line and a dusting on yesterday's snow are mostly out of reach there. A day Alta's or the Bowl's record misses is left out.
  more      NBM's snow from 5 to 11 am, for the NWS grid's.
  weather   NBM's 06z run of the day (11 pm the evening before), for the NWS grid, which is not archived: gust the most of 8 am, 11 am and 2 pm (the live page
            takes the most of two whole 6 h blocks, so this reads calmer); cloud their mean;
            temperature and wind the mean of 11 am and 2 pm; the snow falling from 5 am to 5 pm. No rain reading: nothing here is called ROUGH for rain.
  light     HRRR's direct sun by app_light.py's rule, from that 06z run, on the days with an account. The snow-words days use the cloud.
  the air   HRRR's 700 mb temperature 6 h into the four runs before the morning, each weighted by its water in those hours (1 mm or more counts whole), and at 11 am. Under 3" new,
            the four runs before the morning before. The live page uses the European ensemble, and the report's own water where it gives one; neither is on file here.
"""
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import json
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "pipeline"), str(HERE)]
import app_days as ad  # noqa: E402
import app_light as al  # noqa: E402

UTC, H, D1 = dt.timezone.utc, dt.timedelta(hours=1), dt.timedelta(1)
FIRST = dt.date(2020, 11, 1)           # NBM's archive is whole from fall 2020
NBM = "https://noaa-nbm-grib2-pds.s3.amazonaws.com/blend.{d:%Y%m%d}/{d:%H}/core/blend.t{d:%H}z.core.f{f:03d}.co.grib2"
SITES = {s["code"]: (s.get("fcst_point") or s) for s in json.loads((HERE.parent / "pipeline" / "flow.json").read_text())["sites"]}
POINTS = {c: {"lat": p["lat"], "lon": p["lon"]} for c, p in SITES.items()}
STAKES = {"CABTP": "Winter Park", "CO070": "Copper Mountain", "SCEC2": "Arapahoe Basin", "SMASS": "Aspen Highlands", "STORM": "Steamboat", "GTFM": "Grand Targhee"}
RANK = {"rough": 0, "ok": 1, "good": 2, "great": 3}
DRAWS, SEED = 4000, 53


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(x for x in f if not x.startswith("#")))


def snow_words(work):
    """{(site, day): rating} from the blind readers of the avalanche centers' words."""
    out = {}
    for code, a, b in (("CLN", "ratings.csv", "words_key.csv"), ("CLN", "rest_ratings.csv", "rest_words_key.csv"), ("JHRV", "jackson_ratings.csv", "jackson_words_key.csv")):
        day = {r["id"]: dt.date.fromisoformat(r["day"]) for r in rows(work / b)}
        out |= {(code, day[r["id"]]): float(r["rating"]) for r in rows(work / a) if r["rating"] not in ("-", "") and day[r["id"]] >= FIRST}
    return out


def accounts():
    """[row] of day_words_days.csv that can be read: a known site, a day the archives reach, not shut all day."""
    return [r | {"day": dt.date.fromisoformat(r["ski_day"]), "rating": float(r["rating"])} for r in rows(HERE / "day_words_days.csv")
            if r["site"] in SITES and dt.date.fromisoformat(r["ski_day"]) >= FIRST and not r["words"].lower().startswith("closed")]


def one(url, run, f, fields):
    """app_light.read() of one file, or {} with the reason printed. NBM writes a 6 h sum as "a-b hour acc fcst", so it is read here."""
    try:
        return al.read(run, f, POINTS, fields, url) or {}
    except Exception as e:  # noqa: BLE001
        print(f"{run:%Y-%m-%d %Hz} f{f}: {type(e).__name__}: {e}"[:160], file=sys.stderr)
        return {}


def six(url, run, f, var):
    """{site: the sum over the 6 h to hour f} (NBM snow in m, HRRR from its start in mm)."""
    link = url.format(d=run, f=f)
    index = al.get(link + ".idx")
    x = [p.split(":") for p in (index or b"").decode().splitlines()]
    hit = [i for i, p in enumerate(x) if p[3] == var and p[4] == "surface" and p[5] == f"{f - 6}-{f} hour acc fcst" and not "".join(p[6:]).strip()]
    if not hit:
        return {}
    end = int(x[hit[0] + 1][1]) - 1 if hit[0] + 1 < len(x) else int(x[hit[0]][1]) + 20_000_000
    v, lat, lon, _ = al.am.grib(al.get(link, (int(x[hit[0]][1]), end)))
    return {c: float(v.flat[al.cell(lat, lon, c, p)]) for c, p in POINTS.items()}


def falling_air(day):
    """{time: {site: [700 mb C, weight]}} for the 24 h to the morning of `day`, and at 11 am."""
    out, z = {}, lambda h, d: dt.datetime.combine(d, dt.time(h), UTC)
    for run in (z(12, day - D1), z(18, day - D1), z(0, day), z(6, day), z(12, day)):
        got = one(al.HRRR, run, 6, {"t": ("TMP", "700 mb")})
        try:
            wet = six(al.HRRR, run, 6, "APCP")
        except Exception:  # noqa: BLE001
            wet = {}
        out[f"{run + 6 * H:%Y-%m-%dT%H:%MZ}"] = {c: [got["t"][c] - 273.15, min(1, wet[c])] for c in POINTS} if got and wet else {}
    return out


def fetch_before(job):
    """The same air a day earlier, for a day that skis the snow of the report before."""
    day, cache = job
    path = cache / f"{day}.before.json"
    if not path.exists():
        path.write_text(json.dumps(falling_air(day - D1)))


def fetch(job):
    """One day's forecasts at every site, kept in the cache."""
    day, sun, cache = job
    path = cache / f"{day}.json"
    old = json.loads(path.read_text()) if path.exists() else {}
    if old and (not sun or old.get("sun")):
        return
    z = lambda h, d=day: dt.datetime.combine(d, dt.time(h), UTC)
    out = old
    if not old:
        out["nbm"] = {}
        for t in (z(15), z(18), z(21)):
            want = {"gust": ("GUST", "10 m above ground"), "sky": ("TCDC", "surface")}
            if t.hour != 15:
                want |= {"temp": ("TMP", "2 m above ground"), "wind": ("WIND", "10 m above ground")}
            out["nbm"][str(t.hour)] = one(NBM, z(6), (t - z(6)) // H, want)
        out["snow"] = {}
        for f in (12, 18):
            try:
                out["snow"][str(f)] = six(NBM, z(6), f, "ASNOW")
            except Exception as e:  # noqa: BLE001
                print(day, f, "NBM snow", e, file=sys.stderr)
        out["air"] = falling_air(day)
    if sun:
        hours = [dt.datetime(day.year, day.month, day.day, h, tzinfo=al.MT).astimezone(UTC) for h in al.HOURS]
        got = [one(al.HRRR, z(6), (t - z(6)) // H, al.FIELDS) for t in hours]
        out["sun"] = {c: [al.hour(g["beam"][c], g["sky"][c], al.sun(t, p["lat"], p["lon"])) if g else None for t, g in zip(hours, got)] for c, p in POINTS.items()}
    path.write_text(json.dumps(out))


def pull(work, cache):
    cache.mkdir(exist_ok=True)
    told = {r["day"] for r in accounts()}
    days = sorted(told | {d for _, d in snow_words(work)})
    print(f"{len(accounts())} days with an account ({len(told)} dates), {len(snow_words(work))} days with snow words, {len(days)} dates to read")
    with cf.ProcessPoolExecutor(4) as pool:
        list(pool.map(fetch, [(d, d in told, cache) for d in days]))
        look = inches(work)
        old = {r["day"] for r in accounts() if yesterdays(look, r["site"], r["day"], r["snow_report_in"])} | {d for c, d in snow_words(work) if yesterdays(look, c, d)}
        list(pool.map(fetch_before, [(d, cache) for d in sorted(old)]))
    held = [json.loads(p.read_text()) for p in cache.glob("????-??-??.json")]
    print(f"{len(held)} dates held; whole weather on {sum(all(x['nbm'].values()) and len(x['snow']) == 2 and all(x['snow'].values()) for x in held)}, whole air on {sum(all(x['air'].values()) for x in held)}")


def inches(work):
    """f(site, day, the case's own number or None): the morning report, None where Alta's or the Bowl's record misses the day."""
    import storm_ski as ss
    snow = {c: {d: v[0] for d, v in days.items()} for c, days in ss.load_snow(work).items()}
    stakes = {(r["resort"], r["date"]): float(r["reported_snow_in"]) for r in rows(work.resolve().parent / "stakes" / "resort_days_6in.csv")}
    return lambda site, day, said=None: snow[site].get(day) if site in snow else float(said) if said else stakes.get((STAKES[site], day.isoformat()), 0)


def yesterdays(look, site, day, said=None):
    """Is the snow skied that day the report before's? (app_data.new_snow())"""
    return (look(site, day, said) or 0) < 3 and bool(look(site, day - D1))


def words_of(site, day, snow, cache, account):
    """{"new": (word, why), "old": (word, why), ...} of one day, or None where the archives have a hole."""
    path = cache / f"{day}.json"
    x = json.loads(path.read_text()) if path.exists() else None
    if not x or not all(x["nbm"].values()) or not all(x["snow"].get(k) for k in ("12", "18")):
        return None
    v = lambda h, k: x["nbm"][h][k][site]
    gust = round(max(v(h, "gust") for h in ("15", "18", "21")) * 2.23694)
    sky = sum(v(h, "sky") for h in ("15", "18", "21")) / 3
    temp = sum(v(h, "temp") for h in ("18", "21")) / 2 * 1.8 - 459.67
    feel = ad.feels(temp, sum(v(h, "wind") for h in ("18", "21")) / 2 * 2.23694)
    am, pm = (x["snow"][k][site] * 39.3701 for k in ("12", "18"))      # 5 to 11 am, 11 am to 5 pm
    light = al.day(x["sun"][site]) if account and x.get("sun") else None
    light = light and {"kind": light[0], "says": light[1]}
    a, b = snow
    air = {t: c[site] for t, c in x["air"].items() if c}
    if a is None or b is None:
        return None
    top = day if a >= 3 or not b else day - D1
    if top != day:
        before = cache / f"{day}.before.json"
        air = {t: c[site] for t, c in json.loads(before.read_text()).items() if c} | {t: c for t, c in air.items() if t[11:13] == "18" and t[:10] == str(day)}
    s = {"in": a, "before": b, "more": am, "heavy": ad.heavy(top, air, None, day)}
    return {"new": ad.tag(sky, gust, feel, am + pm, False, light, s), "old": ad.tag(sky, gust, feel, am + pm, False, light), "in": ad.powder(s)[0], "gust": gust, "feel": feel, "snow": s}


def right(pairs, key):
    """Of two days with different ratings, how often the better-rated one has the better word; the same word counts half."""
    n = hit = 0
    for i, a in enumerate(pairs):
        for b in pairs[:i]:
            if a["rating"] != b["rating"]:
                n += 1
                d = (key(a) - key(b)) * (a["rating"] - b["rating"])
                hit += 1 if d > 0 else .5 if d == 0 else 0
    return hit / n if n else float("nan")


def spread(got, *keys):
    """(value, 5%, 95%) of each key's right(), and of the first less each other. Whole groups (a storm, or a winter's month) redrawn."""
    by = collections.defaultdict(list)
    for g in got:
        by[g["group"]].append(g)
    rng, names, draws = random.Random(SEED), sorted(by), []
    for _ in range(DRAWS):
        s = [g for k in rng.choices(names, k=len(names)) for g in by[k]]
        draws.append([right(s, k) for k in keys])
    base = [right(got, k) for k in keys]
    cut = lambda v: (sorted(v)[int(.05 * len(v))], sorted(v)[int(.95 * len(v))])
    return [(base[i], *cut([d[i] for d in draws])) for i in range(len(keys))] + [(base[0] - base[i], *cut([d[0] - d[i] for d in draws])) for i in range(1, len(keys))]


def score(work, cache):
    look = inches(work)

    def table(title, days, account):
        got, holes = [], 0
        for r in days:
            w = words_of(r["site"], r["day"], (look(r["site"], r["day"], r.get("snow_report_in")), look(r["site"], r["day"] - D1)), cache, account)
            holes += w is None
            got += [r | w] if w else []
        print(f"\n{title}: {len(got)} days ({holes} left out for a hole in the records)")
        for which in ("new", "old"):
            by = {k: [g["rating"] for g in got if g[which][0] == k] for k in RANK}
            print(f"  {which}: " + "; ".join(f"{k} {len(v)} days, average {sum(v) / len(v):.1f}" if v else f"{k} none" for k, v in reversed(by.items())))
        key = lambda which: lambda g: RANK[g[which][0]]
        for name, v in zip(("new rule", "old rule", "inches alone", "new less old", "new less inches"), spread(got, key("new"), key("old"), lambda g: g["in"])):
            print(f"  {name:16} {v[0]:+.0%} ({v[1]:+.0%} to {v[2]:+.0%})")
        great, rough = [g for g in got if g["new"][0] == "great"], [g for g in got if g["new"][0] == "rough"]
        print(f"  great but rated 2 or less: {sum(g['rating'] <= 2 for g in great)} of {len(great)}; rough but rated 4 or more: {sum(g['rating'] >= 4 for g in rough)} of {len(rough)}")
        return got

    told = table("Days with an account of how they skied", [r | {"group": r["case"]} for r in accounts()], True)
    for g in sorted(told, key=lambda g: (g["aybars"] != "1", g["day"])):
        print(f"    {'* ' if g['aybars'] == '1' else '  '}{g['day']} {g['site']:5} rated {g['rating']:g}  old {g['old'][0]:5} new {g['new'][0]:5} | {', '.join(g['new'][1])} | {g['words']}")
    table("Fresh days, by the avalanche centers' words on the snow", [{"site": c, "day": d, "rating": r, "group": f"{c}{d:%Y%m}"} for (c, d), r in sorted(snow_words(work).items())], False)


if __name__ == "__main__":
    {"pull": pull, "score": score}[sys.argv[1]](pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]))
