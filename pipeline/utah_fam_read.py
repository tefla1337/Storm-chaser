#!/usr/bin/env python3
"""Read the Utah Snow Ensemble's two family means (GEFS, ECMWF ENS) from the plume pictures, by pixel.

  utah_fam_read.py <archive checkout> <plumes checkout> [--flow flow.json]
  Reads every plume of the SITES below on the plumes checkout (ens/<YYYYMMDDHH>/<CODE>.png, the original picture;
  plumes keeps 7 days) that has no utah/<name>-fam/<YYYYMMDDHH>.json on the archive checkout (runs-<season>) yet,
  and writes that file. APPEND-ONLY for values, as the text runs: a file with status "read" is kept and never replaced,
  so a score built on it cannot change under it. A REFUSAL holds no values and is read again while its picture is still on
  plumes, once per reader version (its "reader" is not READER): a fixed reader recovers the last 7 days' refusals, and
  the new result, a reading or a refusal with its reason, replaces the old refusal. The reader then says which version
  read it; the scorer dates a run by when its picture was posted, not by when it was read. Bump READER with every
  change to how a picture is read. Reads no network. Exit 1 if tesseract is missing (nothing is written then: a missing
  tool is not a refusal). The original is read, not the 64-colour copy keep_runs.py keeps (utah/<name>-png/): on
  the ten Alta runs on hand (Dec 12-18 2026) OCR of the title or time axis failed on 5 of the 64-colour copies (and on
  2 and 1 of 5 hard ones at 128 and 256 colours), never on an original; where both were read, the values agreed.
  The kept copy is a record for eyes, not an input.

SITES (Aybars, Dec 18 2026: Alta first, then the same reading at the Jackson and Colorado plume sites): the seven
sites with an RRFS plume (plumes.json rrfs_sites on Dec 18: Targhee and Steamboat's lower station left out, as
there). The list is held here, not read from rrfs_sites, so stopping the RRFS fetch does not stop these readings.
Folder name: "alta" for CLN (its text runs were already kept under utah/alta/ since Dec 17), the lowercase plume
code for the others, so a site's three folders sit together: utah/<name>/ (text, Alta only), utah/<name>-png/
(keep_runs.keep_png), utah/<name>-fam/ (this reader).

Approved by Aybars Dec 18 2026 ("Read the plume images"). Written before any real value was read with it (the
layout of one picture was looked at to find the colours and the line's structure; no forecast value was taken
from it and no score was read). The scorer: score_forecasts.py header, "Utah Snow Ensemble family means".

WHAT IS READ. Only the "Accumulated Snow" panel (top right) of each site's plume (one layout at every
site). Its legend names four lines: thin "GEFS Members" and "ENS Members", thick "GEFS Mean" (blue, 0/0/255) and "ENS Mean" (magenta,
191/0/191). The thick lines are the family means: the mean, over that family's members (31 GEFS, 51 ECMWF ENS;
Steenburgh, "The Utah Snow Ensemble", Sept 2024), of each member's cumulative snow since the run started, at the
ensemble's own snow-to-liquid ratio. Read at every 6 h step from 6 h to the end of the chart (240 h), the steps of
the text page (fetch_utah_text.py), so at Alta each reading sits beside the pooled Min..Max of the same run and step.

HOW (rrfs_save.py part B's approach and helpers, reused, not copied): six panel frames (find_frames), the panel
title read "accumulated snow" and the chart title's run equal to the file's run and its grid point within
MAX_POINT_KM of the site's flow.json point (read_title); y axis by OCR of the tick labels fitted to a straight line
(read_y_axis); time axis by OCR of the "00z" / "DD-Mon" labels under the ticks, fitted the same way (own function
below; the date labels by rrfs_save.read_date_label; a fit not straight to within
1 px, fewer than 3 labels, or an unread first or last label refuses). In the pixel column of each step (clamped 2 px inside the frame, so the
240 h column is ~0.6 h early) each family's thick line is found as rrfs_save.find_band finds it: a fill of the
family's colour at least 4 px tall between two dark edges; its centre is midway between the outer edges.
Line width W (fill px) and outer thickness T (edge to edge): from that family's legend sample (median over its
columns); without a sample, the median over that family's unclipped columns in the panel; with neither, refused.
Each family at each step is one of (in an overlap the visible line's centre is the middle of its whole fill,
since its dark edge merges with the hidden line's and the outer-edge midpoint would lean toward it):
  whole    found, not clipped, fill >= W - 1 px: its own centre.
  clipped  found on the zero line, the lower edge cut by the frame: centre half a line width below the fill's
           top (rrfs_save's rule), so a line on the zero line reads about 0.
  partial  found, fill < W - 1 px: part of it is under the other family's line.
  absent   not found in the column.
OVERLAP RULE (fixed before any real reading). Where the two thick lines lie within about one line width of each
other, the one drawn on top hides part or all of the other, and the hidden one's own value cannot be read. Then
BOTH families get the visible line's value and both are flagged "overlap" (the true family values may differ by up
to about T px; T is stored). Precisely, a family that is partial or absent takes the other's value, both flagged
"overlap", when the other is whole or clipped at that step and either (partial) its own fill lies within T px of
the other's centre, or (absent) the hidden stretch ends next to the other line: going back (to the 0 h column)
or forward through the consecutive steps where it is absent and the other visible, the first step where it is
found has it within T px of the other's centre. Otherwise the step has no value for that family ("missing: line not found" or
"missing: partly covered, no whole line"). Nothing is interpolated or estimated.
A value read more than one pixel below zero is not stored ("missing: below zero"). A line not found at any step
refuses that family ("not found on the chart"). Hidden or clipped lines are only ever handled as above.
REFUSAL. Any layout, title, axis-OCR or width failure: the file is written with status "refused" and the reason,
and no values: never a guess. A picture that does not open is refused the same way.

FILE utah/<name>-fam/<run>.json: {"run", "reader", "status": "read"|"refused", "reason", "title": {lat, lon,
members}, "in_per_px", "y_labels", "y_range": [inches at the frame's bottom, at its top], "W": {gefs, ecmwf}, "T": {gefs, ecmwf}, "times": [UTC, 6 h steps],
"gefs": [inches|null], "ecmwf": [...], "flags": {"gefs": [...], "ecmwf": [...]}} with flags "" (whole),
"clipped", "overlap", "missing: <why>". Values are inches, the line centre rounded to half a pixel.

PLAUSIBILITY (applied by the scorer, plausible() below; no reference verifies a pixel value directly, so every
row built on these readings is labelled "pixel reading, unverified"). Bounds: at Alta (TEXT_SITES: the only site
with the pooled text page; weather.utah.edu's menu lists one Utah Snow Ensemble text page, "Little Cottonwood
(USE)", and guessed addresses for other sites return the site's home page, Dec 18 2026), the text run of the same
run (its "run" equal to the picture's) must have Min and Max at that step and Min - TOL <= value <= Max + TOL. At
the other six sites (no text page) the WEAKER check: the value must lie on the chart's own snow axis, y_range[0] -
TOL <= value <= y_range[1] + TOL (a value read inside the frame always does, so this guards only against a broken
axis fit); the card says those sites have the weaker check. At every site the value is not
below any earlier passing step's own value of the same family by more than TOL (cumulative snow cannot fall; the
value at 0 h is 0). An "overlap" value is not the family's own reading, so it sets no bar; it fails instead when it
lies above a later own (not overlap) passing value by more than TOL, since then the hidden line was the lower one.
(Added Dec 18 after the first run on the ten real pictures, before any score: 8 ECMWF steps after an overlap failed
the non-decreasing test because the overlap value, the GEFS line's, was the wrong one, not the later own reading.) TOL = TOL_PX (2.5) pixels of the chart's own snow axis (rrfs_save's
tolerance). A family mean always lies inside its family's members' range, which lies inside the pooled range, so a failure means a misreading.
"""
import datetime as dt
import json
import math
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rrfs_save as rs  # noqa: E402

# 22b: date labels read clear of the hour label and the picture's edge, only the run's months' letters offered;
# 22: January-safe date labels, first and last label required; 12-18f2: y_range, seven sites
READER = "2026-12-22b"
FAMILIES = (("gefs", (0, 0, 255)), ("ecmwf", (191, 0, 191)))   # thick "GEFS Mean", thick "ENS Mean"
STEP_H = 6
TOL_PX = rs.TOL_PX
MAX_POINT_KM = rs.MAX_POINT_KM
SITES = {"CLN": "alta", "JHRV": "jhrv", "STORM": "storm", "CABTP": "cabtp", "SCEC2": "scec2", "CO070": "co070",
         "SMASS": "smass"}   # plume code -> folder name under utah/ (header, SITES)
TEXT_SITES = {"CLN"}         # sites with the pooled text page (fetch_utah_text.py; keep_runs.TEXT_SITES = ("alta",))


def read_x_axis(img, a, frame, run):
    """Time axis of an ensemble plume panel: {"a", "k", "first_h", "last_h"} (hours = a + k * px) or Refused."""
    import re
    l, t, r, b = frame
    px, hours, labelled = [], [], []
    for x in rs.ticks(a, frame, "x"):
        if not (a[b + 8:b + 26, int(x) - 6:int(x) + 7].sum(axis=2) < 500).any():
            continue  # an unlabelled tick
        labelled.append(x)
        hh = rs.ocr_text(img.crop((int(x) - 30, b + 4, int(x) + 31, b + 30)), 7, "0123456789z").replace(" ", "")
        dd = rs.read_date_label(img, x, b, run)
        m1, m2 = re.fullmatch(r"(\d\d)[z27]", hh), re.fullmatch(r"(\d\d)-?([A-Z][a-z]{2})", dd)
        if not (m1 and m2 and m2.group(2) in rs.MONTHS and int(m1.group(1)) < 24):
            continue
        cands = []
        for y in (run.year - 1, run.year, run.year + 1):
            try:
                cands.append(dt.datetime(y, rs.MONTHS[m2.group(2)], int(m2.group(1)), int(m1.group(1))))
            except ValueError:
                pass
        if not cands:
            continue
        when = min(cands, key=lambda c: abs(c - run))
        px.append(x)
        hours.append((when - run).total_seconds() / 3600)
    if len(px) < 3:
        raise rs.Refused(f"time axis: {len(px)} readable tick labels")
    a0, k, worst = rs.fit_line(px, hours)
    if worst > 1.0 or k <= 0:
        raise rs.Refused(f"time axis labels (hours {hours}) are not a straight scale (worst {worst:.1f} px)")
    if px[0] != labelled[0] or px[-1] != labelled[-1]:   # else the chart would pass as a shorter one (rrfs_save's rule)
        raise rs.Refused(f"time axis: the first or last label is not readable ({len(px)} of {len(labelled)} read)")
    return {"a": a0, "k": k, "first_h": min(hours), "last_h": max(hours)}


def legend_widths(a, leg, alpha, resid):
    """(W fill px, T outer px) of a family's legend sample, or (None, None)."""
    import numpy as np
    if not leg:
        return None, None
    dark = a.sum(axis=2) < 120
    ws, ts = [], []
    for x in range(leg[0] + 2, leg[2] - 1):
        fill = (alpha[leg[1] + 1:leg[3], x] > 0.85) & (resid[leg[1] + 1:leg[3], x] < 40)
        for s, e in rs.runs_of(fill):
            if e - s + 1 < 4:
                continue
            s, e = s + leg[1] + 1, e + leg[1] + 1
            top, bot = s - 1, e + 1
            if not (dark[top, x] and dark[bot, x]):
                continue
            while dark[top - 1, x]:
                top -= 1
            while dark[bot + 1, x]:
                bot += 1
            ws.append(e - s + 1)
            ts.append(bot - top + 1)
    if not ws:
        return None, None
    return float(np.median(ws)), float(np.median(ts))


def classify(band, W):
    """'whole' | 'clipped' | 'partial' | 'absent' for one family's find_band result in one column."""
    if band is None:
        return "absent"
    if band[3]:
        return "clipped"
    return "whole" if band[2] - band[1] + 1 >= W - 1 else "partial"


def centre_of(band, W):
    centre, s, e, clipped = band
    return s + (W - 1) / 2 if clipped else centre


def visible_centre(band, W):
    """The top line's centre in an overlap: the middle of its whole fill (its dark edge merges with the hidden
    line's, so the outer-edge midpoint would lean toward the hidden line), or the clipped rule on the zero line."""
    centre, s, e, clipped = band
    return s + (W - 1) / 2 if clipped else (s + e) / 2


def resolve(steps, cols, W, T):
    """Apply the overlap rule. cols: {h: {fam: band or None}} for h in steps (and 0). Returns
    {fam: {h: (row or None, flag)}} for h in steps (0 excluded)."""
    fams = [f for f, _ in FAMILIES]
    kind = {h: {f: classify(cols[h][f], W[f]) for f in fams} for h in cols}
    out = {f: {} for f in fams}
    for h in steps:
        for f in fams:
            o = fams[1 - fams.index(f)]
            k, ko = kind[h][f], kind[h][o]
            if k in ("whole", "clipped"):
                if out[f].get(h, (None, ""))[1] != "overlap":   # its partner, read first, may have set the overlap
                    out[f][h] = (centre_of(cols[h][f], W[f]), "clipped" if k == "clipped" else "")
                continue
            if ko not in ("whole", "clipped"):
                out[f][h] = (None, "missing: line not found" if k == "absent" else "missing: partly covered, no whole line")
                continue
            oc = centre_of(cols[h][o], W[o])
            tt = max(T[f], T[o])
            if k == "partial":
                _, s, e, _ = cols[h][f]
                near = min(abs(s - oc), abs(e - oc)) <= tt
            else:
                near = False
                order = sorted(cols)
                i = order.index(h)
                for step in (-1, 1):   # through the run of steps where f is absent and o visible, to where f shows
                    j = i + step
                    while 0 <= j < len(order) and kind[order[j]][f] == "absent" \
                            and kind[order[j]][o] in ("whole", "clipped"):
                        j += step
                    if not 0 <= j < len(order):
                        continue
                    hn = order[j]
                    if cols[hn][f] is None or kind[hn][o] not in ("whole", "clipped"):
                        continue
                    if abs(centre_of(cols[hn][f], W[f]) - centre_of(cols[hn][o], W[o])) <= tt:
                        near = True
            if near:
                vc = visible_centre(cols[h][o], W[o])
                out[f][h] = (vc, "overlap")
                out[o][h] = (vc, "overlap")
            else:
                out[f][h] = (None, "missing: line not found" if k == "absent" else "missing: partly covered, no whole line")
    return out


def read_family_means(path, run, site_ll, site="CLN"):
    """Everything read from one picture (dict, status "read"), or raises rs.Refused with the reason."""
    import numpy as np
    from PIL import Image
    try:
        img = Image.open(path)
        img.load()
        img = img.convert("RGB")
    except (OSError, SyntaxError, ValueError) as e:
        raise rs.Refused(f"not a readable picture: {type(e).__name__}: {e}") from None
    a = np.asarray(img).astype(int)
    frames = rs.find_frames(a)
    if len(frames) != 6:
        raise rs.Refused(f"layout: {len(frames)} panel frames, expected 6")
    sf = frames[1]
    w3 = (sf[2] - sf[0]) // 5
    words = rs.ocr_text(img.crop((sf[0] + w3, sf[1] - 38, sf[2] - w3, sf[1] - 2)), 7).lower().split()
    got = " ".join(w for w in words if w.isalpha())
    if got != "accumulated snow":
        raise rs.Refused(f"layout: panel title {got!r}, expected 'accumulated snow'")
    title = rs.read_title(img, frames)
    if title["run"] != run:
        raise rs.Refused(f"title run {title['run']:%Y%m%d%H} does not match the file's run {run:%Y%m%d%H}")
    km = rs.haversine(site_ll[0], site_ll[1], title["lat"], title["lon"])
    if km > MAX_POINT_KM:
        raise rs.Refused(f"title point {title['lat']}N {title['lon']}W is {km:.1f} km from {site}")
    y_ax = rs.read_y_axis(img, a, sf)
    x_ax = read_x_axis(img, a, sf, run)
    l, t, r, b = sf
    leg = rs.find_legend(a, sf)
    sub = a.astype(float)
    tints = {f: rs.tint(sub, c) for f, c in FAMILIES}
    hours = [h for h in range(0, int(math.floor(x_ax["last_h"])) + 1, STEP_H) if h >= x_ax["first_h"] - 0.5]
    cols = {}
    for h in hours:
        x = min(max(int(round((h - x_ax["a"]) / x_ax["k"])), l + 2), r - 2)
        top = leg[3] if leg and leg[0] - 2 <= x <= leg[2] + 2 else t
        cols[h] = {f: rs.find_band(sub[:, x], tints[f][0][:, x], tints[f][1][:, x], top, b) for f, _ in FAMILIES}
    W, T = {}, {}
    for f, _ in FAMILIES:
        W[f], T[f] = legend_widths(a, leg, *tints[f])
        if W[f] is None:
            clear = [bd[2] - bd[1] + 1 for c in cols.values() for bd in [c[f]] if bd and not bd[3]]
            if not clear:
                raise rs.Refused(f"{f}: no line width (no legend sample and no unclipped column)")
            W[f] = float(np.median(clear))
            T[f] = W[f] + 6.0   # the dark edges are 3 px each on the charts looked at (Dec 18)
        if not any(c[f] for c in cols.values()):
            raise rs.Refused(f"{f}: not found on the chart")
    steps = [h for h in hours if h > 0]
    res = resolve(steps, cols, W, T)
    in_per_px = -y_ax["k"]
    out = {"run": f"{run:%Y%m%d%H}", "reader": READER, "status": "read", "reason": "",
           "title": {"lat": title["lat"], "lon": title["lon"], "members": title["members"]},
           "in_per_px": round(in_per_px, 5), "y_labels": y_ax["labels"],
           "y_range": [round(rs.value_at(y_ax, b), 2), round(rs.value_at(y_ax, t), 2)], "W": W, "T": T,
           "times": [f"{run + dt.timedelta(hours=h):%Y-%m-%dT%H:%MZ}" for h in steps], "flags": {}}
    for f, _ in FAMILIES:
        vals, flags = [], []
        for h in steps:
            row, flag = res[f][h]
            if row is None:
                vals.append(None)
                flags.append(flag)
                continue
            row = round(row * 2) / 2
            v = rs.value_at(y_ax, row)
            if v < -in_per_px:
                vals.append(None)
                flags.append("missing: below zero")
                continue
            vals.append(round(v, 2))
            flags.append(flag)
        out[f] = vals
        out["flags"][f] = flags
    return out


def plausible(fam, text, family):
    """{UTC time: (value or None, reason or "")} for one family of one reading (header, PLAUSIBILITY). fam: a
    utah/<name>-fam JSON; text: the same run's utah/alta JSON (pooled Min-Max bounds), or None at a site with no
    text page (the weaker check: the chart's own axis range). The caller decides which applies and checks the run."""
    tol = TOL_PX * fam["in_per_px"]
    if text is not None:
        tt = text["tables"]["snow_total"]
        lo = dict(zip(tt["times"], tt["rows"]["Min"]))
        hi = dict(zip(tt["times"], tt["rows"]["Max"]))
        what = "pooled Min-Max"
    else:
        lo = dict.fromkeys(fam["times"], fam["y_range"][0])
        hi = dict.fromkeys(fam["times"], fam["y_range"][1])
        what = "chart's snow axis"
    out, highest = {}, 0.0
    for t, v, flag in zip(fam["times"], fam[family], fam["flags"][family]):
        if v is None:
            out[t] = (None, flag or "missing")
            continue
        if lo.get(t) is None or hi.get(t) is None:
            out[t] = (None, "no pooled Min/Max at this step")
        elif not (lo[t] - tol <= v <= hi[t] + tol):
            out[t] = (None, f"outside the {what} ({lo[t]:g}-{hi[t]:g})")
        elif v < highest - tol:
            out[t] = (None, f"falls below an earlier step ({highest:g})")
        else:
            out[t] = (v, flag)
            if flag != "overlap":
                highest = max(highest, v)   # only an own reading that passed sets the bar for later ones
    lowest = math.inf                       # an overlap value above a later own reading: the overlap step fails
    for t in reversed(fam["times"]):
        v, flag = out[t]
        if v is None:
            continue
        if flag == "overlap" and v > lowest + tol:
            out[t] = (None, f"overlap value above a later own reading ({lowest:g})")
        elif flag != "overlap":
            lowest = min(lowest, v)
    return out


def site_lls(flow_json):
    """{plume code: (lat, lon)} for SITES from flow.json."""
    got = {s["code"]: (float(s["lat"]), float(s["lon"])) for s in json.load(open(flow_json))["sites"]}
    missing = [c for c in SITES if c not in got]
    if missing:
        raise SystemExit(f"{missing} not in {flow_json}")
    return {c: got[c] for c in SITES}


def settled(out_p):
    """True if this run's file stays as it is: a reading, or a refusal by this reader version (header, APPEND-ONLY). A
    file that can't be read as one of ours is left alone too."""
    if not out_p.exists():
        return False
    try:
        j = json.loads(out_p.read_text())
        return not (j["status"] == "refused" and j.get("reader") != READER)
    except (ValueError, KeyError, TypeError):
        return True


def read_all(archive_dir, plumes_dir, lls):
    """Read every plume of SITES on plumes whose file is not settled. Returns {"read", "refused", "kept", "sites":
    {code: {"read", "refused", "kept"}}}. lls: {code: (lat, lon)}; a site not in it is skipped."""
    src = pathlib.Path(plumes_dir) / "ens"
    done = {"read": 0, "refused": 0, "kept": 0, "sites": {}}
    for code, name in SITES.items():
        if code not in lls:
            continue
        dst = pathlib.Path(archive_dir) / "utah" / f"{name}-fam"
        per = done["sites"].setdefault(code, {"read": 0, "refused": 0, "kept": 0})
        for p in sorted(src.glob(f"*/{code}.png")) if src.is_dir() else []:
            out_p = dst / f"{p.parent.name}.json"
            if settled(out_p):
                done["kept"] += 1
                per["kept"] += 1
                continue
            try:
                run = dt.datetime.strptime(p.parent.name, "%Y%m%d%H")
            except ValueError:
                continue
            try:
                out = read_family_means(p, run, lls[code], code)
            except rs.Refused as e:
                out = {"run": p.parent.name, "reader": READER, "status": "refused", "reason": str(e)}
            dst.mkdir(parents=True, exist_ok=True)
            out_p.write_text(json.dumps(out, separators=(",", ":")) + "\n")
            done[out["status"]] += 1
            per[out["status"]] += 1
            print(f"utah_fam_read: {code} {p.parent.name} {out['status']} {out['reason']}")
    return done


def pending(archive_dir, plumes_dir):
    """(code, run) pairs on plumes with no settled file on the archive (the workflow installs tesseract only when there
    are some)."""
    out = []
    for code, name in SITES.items():
        dst = pathlib.Path(archive_dir) / "utah" / f"{name}-fam"
        out += [(code, p.parent.name) for p in sorted((pathlib.Path(plumes_dir) / "ens").glob(f"*/{code}.png"))
                if not settled(dst / f"{p.parent.name}.json")]
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) < 2 or args[0].startswith("-"):
        sys.exit(__doc__)
    if "--pending" in args:   # print how many runs wait for a reading, nothing else
        print(len(pending(args[0], args[1])))
        sys.exit(0)
    flow = args[args.index("--flow") + 1] if "--flow" in args else str(HERE / "flow.json")
    if not shutil.which("tesseract"):
        print("::error::utah_fam_read: tesseract is not installed; nothing read")
        sys.exit(1)
    print(json.dumps(read_all(args[0], args[1], site_lls(flow))))
