#!/usr/bin/env python3
"""Does the Canadian global model (GDPS) bring mountain water closer, 3 to 5 days out, beside ECMWF and GEFS? Rules: research/PLAN.md section 105. One-off; it builds on mountain_ai.py and mountain_fit.py (sections 89 and 90).

Usage:
    mountain_gem.py sites  DIR              the gauges asked for -> DIR/gem-sites.csv
    mountain_gem.py pull   DIR              past Canadian forecasts at those gauges (Open-Meteo, Previous Runs) -> DIR/gem/<winter>-<n>.json (skips what is there; stops at its own daily cap)
    mountain_gem.py days   DIR              gauge days from them -> DIR/gem-days.npz; prints counts, never an amount beside a gauge
    mountain_gem.py choose DIR              the one weight, on Jan 21 to Apr 30 2024 only -> prints; set PICK by hand
    mountain_gem.py score  DIR --reviewed   the one scoring run -> DIR/gem-numbers.npz and DIR/gem-result.md
    mountain_gem.py report DIR              the tables again from the saved numbers

DIR also holds section 89's stations.csv, table-3-5.npz, ground.npz and section 90's ai/ and ai-numbers-3-5.npz. Needs numpy, pandas. No key. Nothing here touches a live forecast.

Open-Meteo keeps no whole Canadian runs before April 2026, only hourly columns "previous_dayK": the newest run started at least K days before the hour (00z and 12z runs; `feeds`).
So a day k after a 00z run of date d is put together hour by hour, never from a run newer than d 00z ("fair"): half its hours are that run's, half the run 12 hours older. "fresh": the same with the other half from the run 12 hours NEWER; printed only. A whole 00z run should land between the two.
"""
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "pipeline"))
import backtest_score as bs  # noqa: E402
import mountain_ai as ma  # noqa: E402  (sets the 99% ranges)
import mountain_fit as mf  # noqa: E402

URL = "https://previous-runs-api.open-meteo.com/v1/forecast"
MODEL = "gem_global"
COLUMNS = range(1, 8)
SPANS = {2023: (dt.date(2024, 1, 19), dt.date(2024, 5, 1)), 2024: (dt.date(2024, 11, 1), dt.date(2025, 5, 1)), 2025: (dt.date(2025, 11, 1), dt.date(2026, 5, 1)), 2026: (dt.date(2026, 11, 1), dt.date(2026, 12, 29))}
OTHERS, SEED = 110, 105                                        # gauges beyond our mountains, drawn at random
JACKSON_KM = 80                                                # only 3 gauges lie within 40 km of Jackson
BATCH = 10                                                     # gauges a request
CAP, HOURLY = 9000, 4500                                       # calls as Open-Meteo counts them: its free limits are 10,000 a day and 5,000 an hour
MM_IN = 25.4
NEW_MODEL = dt.datetime(2026, 5, 26, 12, tzinfo=bs.UTC)         # the first run steered toward an AI forecast (ECCC's notice to data users)
LEARN, SCORED, NOW = 2023, (2024, 2025), 2026
W = mf.MAIN                                                    # days 3 to 5 only
PICK = .1                                                      # the weight, from `choose` on Jan 21 to Apr 30 2024, Dec 30 2026


# ---------- the pull ----------
def regions(st):
    """{name: [gauge]}: section 89's 40 km around each mountain, 80 km around Jackson."""
    d = {n: mf.km(st.lat.values, st.lon.values, *p) for n, p in mf.OURS.items()}
    return {"Colorado": np.min([d[n] for n in ("Winter Park", "Copper", "A-Basin", "Steamboat")], 0) <= mf.OURS_KM, "Alta": d["Alta"] <= mf.OURS_KM, "Jackson": d["Jackson"] <= JACKSON_KM}


def sites(root):
    st = pd.read_csv(root / "stations.csv")
    y, season = (np.load(root / f"table-{W}.npz")[k] for k in ("y", "season"))
    ok = np.all([np.isfinite(y[season == s]).any(0) for s in (LEARN, *SCORED)], 0)      # a counted winter in all three: whether, not how much
    must = np.any(list(regions(st).values()), 0) & ok
    rest = np.flatnonzero(~must & ok)
    keep = must.copy()
    keep[np.random.default_rng(SEED).choice(rest, OTHERS, replace=False)] = True
    st[keep].to_csv(root / "gem-sites.csv", index=False)
    print(int(keep.sum()), "gauges:", {k: int((v & keep).sum()) for k, v in regions(st).items()}, "others", OTHERS)


def asks(st):
    for s, (a, b) in SPANS.items():
        for n in range(0, len(st), BATCH):
            yield s, n // BATCH, st.iloc[n:n + BATCH], a, b


def cost(places, a, b):
    return places * max(((b - a).days + 1) / 14, 1)


def pull(root):
    (root / "gem").mkdir(exist_ok=True)
    log = root / "gem/spent.csv"                                # time, calls: its own count, so a restart keeps to the cap
    st = pd.read_csv(root / "gem-sites.csv")
    for s, n, some, a, b in asks(st):
        out = root / f"gem/{s}-{n:02d}.json"
        if out.exists():
            continue
        c = cost(len(some), a, b)
        while True:
            spent = [tuple(map(float, x.split(","))) for x in log.read_text().split()] if log.exists() else []
            now = time.time()
            if sum(x for t, x in spent if now - t < 86400) + c > CAP:
                sys.exit("the day's cap is reached: run again tomorrow")
            if sum(x for t, x in spent if now - t < 3600) + c <= HOURLY:
                break
            time.sleep(30)
        q = {"latitude": ",".join(f"{v:.4f}" for v in some.lat), "longitude": ",".join(f"{v:.4f}" for v in some.lon), "hourly": ",".join(f"precipitation_previous_day{k}" for k in COLUMNS),
             "models": MODEL, "cell_selection": "nearest", "start_date": a, "end_date": b}
        for i in range(60):
            try:
                with urllib.request.urlopen(urllib.request.Request(URL + "?" + urllib.parse.urlencode(q, safe=","), headers={"User-Agent": "storm research, one-off"}), timeout=120) as r:
                    j = json.loads(r.read())
                break
            except urllib.error.HTTPError as e:
                if e.code != 429:
                    raise
                print("asked to wait:", e.read()[:90], flush=True)
            except OSError as e:
                print("no answer:", e, flush=True)
            time.sleep(60)
        else:
            sys.exit("no answer in an hour")
        if len(j) != len(some):
            sys.exit("not the places asked for")
        with log.open("a") as f:
            f.write(f"{time.time():.0f},{c:.1f}\n")
        tmp = out.with_suffix(".part")
        tmp.write_text(json.dumps(j))
        tmp.rename(out)
        print(out.name, round(c), flush=True)
        time.sleep(max(c / 600 * 60, 5))                        # its per-minute limit
    print("all there", flush=True)


# ---------- gauge days ----------
def feeds(t, k):
    """The run that hour t of previous_dayK comes from. Before the new model a 3-hour step came whole from one run, so an hour goes with the hour its step ends in (seen in these files: every step flat, the first run's data
    starting at 10z, not 12z); this fall's columns change run hour by hour (seen, and pipeline/backtest_score.py's gate on December 2026)."""
    return bs.source_run(MODEL, t + dt.timedelta(hours=-t.hour % 3) if t < NEW_MODEL else t, k)


def column(t, issue, k, fair=True):
    """The column that holds hour t of day k after the 00z run of `issue`: the newest run no newer than it (fair), or no more than 12 hours newer (fresh)."""
    return k + (feeds(t, k) > issue + dt.timedelta(hours=0 if fair else 12))


def gauge_day(series, issue, k, fair=True):
    """Inches from 08z on issue + k to 08z the next day. series {column: {hour: mm}}; an hour's value is what fell in the hour before it. Blank if an hour is missing."""
    start = dt.datetime.combine(issue + dt.timedelta(days=k), dt.time(ma.mm.DAY_START), bs.UTC)
    run = dt.datetime.combine(issue, dt.time(0), bs.UTC)
    v = [series[column(t, run, k, fair)].get(t) for t in (start + dt.timedelta(hours=h) for h in range(1, 25))]
    return np.nan if any(x is None for x in v) else max(sum(v), 0) / MM_IN


def days(root):
    """gem-days.npz: fair, fresh [run date, gauge of gem-sites, day 1 to 5]; dates; cell [gauge: lat, lon, height m]."""
    st = pd.read_csv(root / "gem-sites.csv")
    dates, out, cell = [], {"fair": [], "fresh": []}, np.zeros((len(st), 3))
    for s, (a, b) in SPANS.items():
        places = []
        for q, n, some, *_ in asks(st):
            if q == s:
                places += json.loads((root / f"gem/{s}-{n:02d}.json").read_text())
        assert len(places) == len(st)
        when = [dt.datetime.fromisoformat(t).replace(tzinfo=bs.UTC) for t in places[0]["hourly"]["time"]]
        issues = [a + dt.timedelta(days=i) for i in range(-5, (b - a).days)]
        got = {f: np.full((len(issues), len(st), 5), np.nan, "float32") for f in out}
        for g, p in enumerate(places):
            series = {k: dict(zip(when, p["hourly"][f"precipitation_previous_day{k}"])) for k in COLUMNS}
            cell[g] = p["latitude"], p["longitude"], p["elevation"]
            for f in out:
                for i, d in enumerate(issues):
                    got[f][i, g] = [gauge_day(series, d, k, f == "fair") if d + dt.timedelta(days=k) >= a else np.nan for k in range(1, 6)]
        dates += [d.toordinal() for d in issues]
        for f in out:
            out[f].append(got[f])
        print(s, len(issues), "runs; share of days 3 to 5 there:", round(float(np.isfinite(got["fair"][:, :, 2:]).all(2).mean()), 3), flush=True)
    np.savez_compressed(root / "gem-days.npz", dates=dates, cell=cell, **{f: np.concatenate(v) for f, v in out.items()})
    far = mf.km(st.lat.values, st.lon.values, cell[:, 0], cell[:, 1])
    print("gauge to the middle of its cell, km: median", round(float(np.median(far)), 1), "most", round(float(far.max()), 1))


# ---------- the numbers ----------
def load(root):
    """(section 89's table, the Canadian's days 3 to 5 added up {fair, fresh} [row, gauge], the GraphCast and AIFS water of the same rows). A gauge not asked for is blank."""
    t = mf.Table.load(root, W)
    st, some, z = pd.read_csv(root / "stations.csv"), pd.read_csv(root / "gem-sites.csv"), np.load(root / "gem-days.npz")
    at = {int(d): i for i, d in enumerate(z["dates"])}
    col = st.reset_index().set_index("code")["index"].loc[some.code].values
    a, b = mf.WINDOWS[W][0]
    out = {f: np.full(t.y.shape, np.nan, "float32") for f in ("fair", "fresh")}
    for r, d in enumerate(t.day):
        i = at.get(int(d) - a)
        if i is not None:
            for f in out:
                out[f][r, col] = z[f][i, :, a - 1:b].sum(1)
    return t, out


def blocks(t, season):
    """[row of that winter] its ten-day block."""
    return (t.day[t.season == season] - dt.date(int(season), 11, 1).toordinal()) // mf.BLOCK


def picking(t, c):
    """[(squared miss on early 2024, weight)]. ECMWF and GEFS corrected from the winters before; the Canadian's factor at each gauge from the other ten-day blocks of early 2024, those next to the block left out too."""
    t = cut(t, t.season <= LEARN)
    c = c[:len(t.y)]
    rows, usual = t.season == LEARN, np.nanmean(t.y, 0)
    base = mf.number(t, mf.own_factor(t.totals(), [s for s in np.unique(t.season) if s < LEARN]), rows)
    b, mine = blocks(t, LEARN), np.full(base.shape, np.nan)
    k = t.whole[rows] & np.isfinite(c[rows])
    for q in np.unique(b):
        u = k & (np.abs(b - q) > 1)[:, None]
        y, f = np.where(u, t.y[rows], 0).sum(0), np.where(u, c[rows], 0).sum(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            mine[b == q] = (c[rows] * np.where((f > 0) & (y > 0), y / f, np.nan))[b == q]
    return [(mf.squared(t, LEARN, (1 - w) * base + w * mine, usual), w) for w in ma.WEIGHTS]


def cut(t, keep):
    return mf.Table(t.x[keep], t.y[keep], t.day[keep], t.season[keep], t.names, t.lat, t.lon, t.elev, t.over30, t.prism)


def one_winter(t, gem, graph, target, w):
    """{method: [row of the target winter, gauge]}, learned on earlier winters only: the target's gauges are blanked here."""
    keep = t.season <= target
    y = np.where((t.season == target)[:, None], np.nan, t.y)[keep]
    t = mf.Table(t.x[keep], y, t.day[keep], t.season[keep], t.names, t.lat, t.lon, t.elev, t.over30, t.prism)
    rows, seasons = t.season == target, [int(s) for s in np.unique(t.season) if s < target]
    late = [s for s in seasons if s >= LEARN]
    tot = t.totals()
    out = mf.one_test(t, tot, seasons, target, None, trees=())
    mine = {f: c[keep][rows] * ma.factor_of(t, c[keep], late) for f, c in gem.items()}
    g = graph[keep][rows] * ma.factor_of(t, graph[keep], [s for s in seasons if s in ma.AI])
    out |= {"canadian": mine["fair"], "canadian, fresh": mine["fresh"], "graphcast": g}
    for q in ma.WEIGHTS:
        out[f"w={q:.1f}"] = (1 - q) * out["factor"] + q * mine["fair"]
        out[f"fresh, w={q:.1f}"] = (1 - q) * out["factor"] + q * mine["fresh"]
    out["mix"] = out[f"w={w:.1f}"]
    out["mix, fresh"] = out[f"fresh, w={w:.1f}"]
    out["mix, graphcast"] = (1 - GRAPH) * out["factor"] + GRAPH * g
    out["both"] = (1 - w) * out["mix, graphcast"] + w * mine["fair"]
    return out


GRAPH = ma.PICK[W][0]                                          # section 90's weight, as picked there


def score(root):
    t, gem = load(root)
    graph = ma.water(root, "graphcast", t, *mf.WINDOWS[W][0])[0]
    parts = [one_winter(t, gem, graph, s, PICK) for s in (*SCORED, NOW)]
    np.savez_compressed(root / "gem-numbers.npz", **{k: np.concatenate([p[k] for p in parts[:-1]]).astype("float32") for k in parts[0]}, **{"now|" + k: v.astype("float32") for k, v in parts[-1].items()})


# ---------- the reading ----------
HEAD = ["| Where | Reading | Best bar | Average miss smaller by | Squared miss smaller by | Winters ahead | Total over gauges | Big caught, mix / bar (difference) | Size on big days, mix / bar |", "|" + "---|" * 9]


def storms(root, codes, seasons, over=.25):
    """{winter: count}: spells of gauge days whose average over these gauges is `over` inches or more, a day under it ending the spell. Day window as in section 89."""
    out = {}
    for s in seasons:
        a = SPANS[s][0] if s == LEARN else dt.date(s, 11, 1)
        z = min(dt.date(s + 1, 4, 30), dt.date(2026, 12, 28))
        rise = mf.truth(root, codes, pd.date_range(a, z))[0]
        wet = np.nanmean(rise, 1) >= over
        out[s] = int((wet & ~np.r_[False, wet[:-1]]).sum())
    return out


def report(root):
    t, z, st = mf.Table.load(root, W), np.load(root / "gem-numbers.npz"), pd.read_csv(root / "stations.csv")
    picked = st.code.isin(pd.read_csv(root / "gem-sites.csv").code).values
    whole = np.where(np.isin(t.season, mf.CHOOSE + mf.SCORE)[:, None], t.y, np.nan)
    usual, big = np.nanmean(whole, 0), np.maximum(np.nanquantile(whole, mf.BIG_Q, 0), mf.BIG_MIN)
    now = {k[4:]: z[k] for k in z.files if k.startswith("now|")}
    n = {k: z[k] for k in z.files if "|" not in k}
    spots = {"All": picked, "Our mountains": picked & (mf.groups(t.lat, t.lon) == 0), **{k: v & picked for k, v in regions(st).items()}}

    def sc(numbers, seasons, keep):
        rows = np.isin(t.season, seasons)
        return mf.Score(t.y[rows], t.whole[rows], t.day[rows], t.season[rows], usual, big, numbers, keep)
    out = [f"Days 3 to 5 added up. The Canadian's weight: {PICK:.1f}. Ranges are 99%. A label is given for All and Our mountains only.", "", *HEAD]
    s = {name: sc(n, SCORED, keep) for name, keep in spots.items()}
    for name, x in s.items():
        r = ma.judge(x, "mix", None)
        r["label"] = r["label"] if name in ("All", "Our mountains") else "-"
        out.append(f"| {name} ({x.whole.shape[1]} gauges, {int(x.whole.sum()):,} windows, {int(x.bigs.sum())} big) " + mf.line(r).rsplit("|", 2)[0] + "|")
    out += ["", "Storms (spells of days averaging 0.25\" or more over the region's gauges): " + "; ".join(f"{k} {storms(root, list(st.code[spots[k]]), (LEARN, *SCORED, NOW))}" for k in ("Colorado", "Alta", "Jackson")) + ".", ""]

    def against(x, a, b):
        g = {k: x.gain(a, b, k) for k in ("abs", "sq")}
        return ", ".join(f"{w} {mf.pct(g[k][0])} ({mf.pct(mf.ends(g[k])[0])} to {mf.pct(mf.ends(g[k])[1])})" for k, w in (("abs", "average"), ("sq", "squared")))
    out += ["Printed, no verdict:", ""]
    for name, x in s.items():
        out += [f"- {name}: the fresher Canadian in the mix, closer than the best bar: {against(x, 'mix, fresh', ma.BARS)}. Section 90's GraphCast mix here: {against(x, 'mix, graphcast', ma.BARS)}. The Canadian added to that mix, closer than it alone: {against(x, 'both', ['mix, graphcast'])}."]
    out += ["", "| Method | Average miss | Squared miss | Total over gauges | Big caught | Size on big days |" + "".join(f" Average / squared {q}-{(q + 1) % 100} |" for q in SCORED) + " Colorado | Alta | Jackson |", "|" + "---|" * (9 + len(SCORED))]
    x = s["All"]
    for k in ("raw", *ma.BARS, "canadian", "canadian, fresh", "graphcast", "mix", "mix, fresh", "mix, graphcast", "both", *(k for k in n if "w=" in k)):
        out.append(f"| {k} | {x.miss(k, 'abs')[0]:.3f} | {x.miss(k, 'sq')[0]:.3f} | {x.total(k):.2f} | {mf.pct(x.catches(k)[0], 0)} | {x.size(k):.2f} |"
                   + "".join(f" {x.miss(k, 'abs', x.only(q))[0]:.3f} / {x.miss(k, 'sq', x.only(q))[0]:.3f} |" for q in SCORED) + "".join(f" {s[r].miss(k, 'abs')[0]:.3f} / {s[r].miss(k, 'sq')[0]:.3f} |" for r in ("Colorado", "Alta", "Jackson")))
    rows = np.isin(t.season, SCORED)
    k = t.whole[rows] & np.all([np.isfinite(n[q]) for q in ("factor", "canadian", "graphcast")], 0) & picked
    e = {q: ((n[q] - t.y[rows]) / usual)[k] for q in ("factor", "canadian", "graphcast")}
    out += ["", f"How alike the misses are (correlation): the Canadian's and ours {np.corrcoef(e['canadian'], e['factor'])[0, 1]:.2f}, GraphCast's and ours {np.corrcoef(e['graphcast'], e['factor'])[0, 1]:.2f}.", ""]
    for name, keep in spots.items():
        x = sc(now, (NOW,), keep)
        out.append(f"- This fall, the new Canadian model with the old one's factor, {name} ({int(x.whole.sum()):,} windows, {int(x.bigs.sum())} big, {len(x.blocks)} blocks): the mix closer than the best bar by average {mf.pct(x.gain('mix', ma.BARS, 'abs')[0])}, squared {mf.pct(x.gain('mix', ma.BARS, 'sq')[0])}; "
                   f"big caught {mf.pct(x.catches('mix')[0], 0)} against {mf.pct(x.catches('factor')[0], 0)}.")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore", "Mean of empty slice|All-NaN slice")
    job, where, *rest = sys.argv[1:] if len(sys.argv) > 2 else sys.exit(__doc__)
    where = pathlib.Path(where)
    if job in ("sites", "pull", "days"):
        globals()[job](where)
    elif job == "choose":
        t, gem = load(where)
        for sq, w in sorted(picking(t, gem["fair"])):
            print(f"{sq:.4f} weight {w:.1f}")
    elif job in ("score", "report"):
        if PICK is None:
            sys.exit("set PICK from `choose` first")
        if job == "score":
            if "--reviewed" not in rest:
                sys.exit("scored once, after the rules and this code are reviewed: add --reviewed")
            score(where)
        (where / "gem-result.md").write_text(report(where))
    else:
        sys.exit(__doc__)
