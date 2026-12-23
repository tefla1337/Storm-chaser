#!/usr/bin/env python3
"""Read the Utah Snow Ensemble's two family means (GEFS, ECMWF ENS) from the plume pictures, by pixel.

  utah_fam_read.py <archive checkout> <plumes checkout> [--flow flow.json]
  utah_fam_read.py <archive checkout> <plumes checkout> --lines      (header, COVERED LINES; no tesseract)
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

COVERED LINES (Dec 23 2026; Aybars: "teach the reader to see the partly covered line"). A second reading of the steps
the first one flags "overlap" or finds no line at, in a file of its own, utah/<name>-lines/<run>.json, written once
for every "read" file above whose original is still on plumes, never replaced. The -fam file is not touched and the scorer doesn't
read this one, so no grade moves; fam_total.py does. It needs no OCR: the axis is the stored reading's, 0 h is the
frame's left edge and 240 h its right (within half a pixel on all 77 originals on plumes, Dec 23), and a picture whose
GEFS line does not match the stored values (median within 1 px) is refused. Rule and goals were written
before any value was read with it; three details came from counts and drawn charts after that (the blend's colour tolerance, a bottom cut by
the frame, the tighter bound for steep hidden lines), none from a forecast value:
- On top: the GEFS line is drawn over the ECMWF line (seen at every overlap). Its fill is whole, so its centre is its
  own ("top"). ECMWF's own reading is taken only where it can be seen, as follows.
- What counts as ECMWF's edge. From the GEFS fill, outward each way: dark, then only magenta or black-magenta blend,
  then dark again, as far as that goes. Only the two thick lines have black edges, so where the last dark pixel lies
  more than EXPOSED px beyond GEFS's own edge it is ECMWF's outer edge. A member line (thin, no black), a grid line or white ends the walk, so
  none of them can be taken for it. Where the frame cuts the bottom edge, the last row of the magenta fill serves, if it shows.
- Half thickness. A line's vertical half thickness grows with its slope m by q = sqrt(1 + m^2): (T + 1) / 2 * q - 1 px
  for the black line and (W - 0.5) / 2 * q - 0.5 px for the fill, the pixel lost to blending taken off (fitted on clear stretches of the 77
  originals, q 1 to 2.7). At a step the line bends, so the top edge is fitted over the 9 px after the step and the bottom
  edge over the 9 px before it (snow totals only rise, so those are the parts the edge belongs to there); if neither can be used, the
  same edges on the other side of the step, 5 to 15 px off, carried to it. A stretch counts only if the edge is exposed in every
  column and straight within 1 px.
- "edge": ECMWF's centre = that edge minus or plus the half thickness, +-EDGE_PX; with more than one, their mean if they agree within 3 px.
- "hidden": no usable edge. Both of its edges lie inside the joined black outline, so its centre lies between the outline's top + 7 and
  its bottom - 7 px, +-HIDDEN_PX: a middle and a +- that covers all of it. Where the frame cuts the outline's bottom, down to 0".
  Steep lines leave a wide gap there; if no edge shows over the whole 6 h before or after, the two lines can't differ in slope or
  height by more than HIDDEN_PX + 24k / (21 - 16k) px, k = m / q, and GEFS's centre +- that is used when tighter. Claimed only if,
  going back or forward from the step, the line first shows again as an edge at the GEFS line, or it is hidden all the way from 0 h; else nothing is read.
- Goals for the validation (synthetic covers of known lines): "edge" within 2 px at 95%, and the truth outside
  the stated +- at no more than 1% of steps read, "edge" and "hidden" together.
Result (Dec 23): 300 drawn charts (matplotlib, both lines and 82 members, slopes to 2.4), 9,607 covered steps with a reading: "edge"
within 2 px at 99.8% (95% within 0.9, worst 3.5), truth outside the stated +- at 0.4%; 0.2% refused. The real GEFS line laid over the real ECMWF
line at offsets of 0 to 16 px, 2,539 tries: worst edge 1.0 px, none outside, 8% left unread (mostly 15 to 16 px, the lines just apart). On the 77 originals no reading contradicts a clear one before or after it by more than TOL_PX. On
the 64-colour copies a visible edge is now and then missed and called hidden, so only originals are read.
FILE: {"run", "lines", "status", "reason", "gefs": [null | [inches, +- inches, "top"]], "ecmwf": [null | [inches, +- inches, "edge"|"hidden"]]},
on the -fam file's times. null: the step's own reading stands, or nothing could be read.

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
LINES = "2026-12-23"         # version of COVERED LINES
EDGE_PX, TOP_PX, HIDDEN_PX, EXPOSED = 2.0, 1.5, 1.5, 1.5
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


def outline(a, frame, W):
    """Per picture column of the panel, the joined black outline round the GEFS line (header, COVERED LINES): "fs",
    "fe" the GEFS fill's rows (nan where it is not whole), "ot", "ob" the outline's, "clip" the frame cuts its bottom ("ef": ECMWF's fill still ends above it),
    "apart" ECMWF found on its own, "up", "down" ECMWF's edge shows above or below GEFS's own edge."""
    import numpy as np
    l, t, r, b = frame
    sub = np.full((b + 3, r + 1, 3), 255.0)
    sub[t:, l:] = a[t:b + 3, l:r + 1]     # the rest is not looked at
    dark = sub.sum(axis=2) < 120
    magenta = (sub[:, :, 1] < 60) & (abs(sub[:, :, 0] - sub[:, :, 2]) < 60)   # magenta, black and their blend
    tints = {f: rs.tint(sub, c) for f, c in FAMILIES}
    leg = rs.find_legend(a, frame)
    o = {k: np.full(r + 1, np.nan) for k in ("fs", "fe", "ot", "ob", "ef")}
    o["clip"], o["apart"] = np.zeros(r + 1, bool), np.zeros(r + 1, bool)

    def walk(y, step, stop, x):
        got, k = None, 0
        while (stop - y) * step > 0 and not dark[y, x] and k < 10:   # the fill's blend into its own edge
            y, k = y + step, k + 1
        while (stop - y) * step > 0 and dark[y, x]:
            while (stop - y) * step > 0 and dark[y, x]:
                got, y = y, y + step
            while (stop - y) * step > 0 and magenta[y, x] and not dark[y, x]:
                y += step
        return got, y

    for x in range(l + 2, r - 1):
        top = leg[3] if leg and leg[0] - 2 <= x <= leg[2] + 2 else t
        g, e = (rs.find_band(sub[:, x], tints[f][0][:, x], tints[f][1][:, x], top, b) for f, _ in FAMILIES)
        if classify(g, W["gefs"]) not in ("whole", "clipped"):
            continue
        (ot, _), (ob, end) = walk(g[1] - 1, -1, top + 2, x), walk(g[2] + 1, 1, b - 1, x)
        if ot is None or ot <= top + 3:
            continue
        o["clip"][x] = clip = g[3] or ob is None or end >= b - 4     # black or magenta runs into the frame's line
        o["fs"][x], o["fe"][x], o["ot"][x], o["ob"][x] = g[1], g[2], ot, b if clip else ob
        if clip and not g[3]:        # the magenta fill's own last row, where its lower edge shows above the frame's line
            m = np.flatnonzero(magenta[g[2] + 2:b - 2, x] & (sub[g[2] + 2:b - 2, x, 0] > 160))
            if len(m) and dark[g[2] + 2 + m[-1] + 1:b - 1, x].any():
                o["ef"][x] = g[2] + 2 + m[-1]
        o["apart"][x] = e is not None and (e[1] > o["ob"][x] or e[2] < ot)
    q = np.ones(r + 1)
    for x in range(l + 2, r - 1):     # the steeper of the 5 px either side, so a bend never passes for an edge
        m = [abs(o["fs"][y] - o["fs"][x]) / 5 for y in (x - 5, x + 5) if l + 2 <= y <= r - 2]
        q[x] = math.sqrt(1 + np.nanmax([0] + m) ** 2)
    edge = 3.75 * q - 0.5            # GEFS's own black edge: the outline's half thickness less the fill's
    with np.errstate(invalid="ignore"):
        o["up"] = o["fs"] - edge - o["ot"] >= EXPOSED
        o["down"] = (o["ob"] - o["fe"] - edge >= EXPOSED) & ~o["clip"]
    return o


def covered(o, x, frame, zero):
    """((GEFS centre row, +-), (ECMWF centre row, +-, how) or None) at picture column x; None if GEFS is not whole
    there (header, COVERED LINES). zero: the row of 0"."""
    import numpy as np
    l, _, r, _ = frame

    def centre(rows, sign, half, windows, ok=None):
        """The centre at x from one edge (sign +1: a top edge), by the first window that holds a straight one."""
        for lo, hi in windows:
            c = np.arange(max(x + lo, l + 2), min(x + hi, r - 2) + 1)
            if len(c) < 5 or np.isnan(rows[c]).any() or (ok is not None and not ok[c].all()):
                continue
            m, k = np.polyfit(c - x, rows[c], 1)
            if abs(rows[c] - m * (c - x) - k).max() <= 1:
                return [k + sign * half(math.sqrt(1 + m * m))]
        return []

    fill, black = lambda q: 4.25 * q - 0.5, lambda q: 8 * q - 1
    after, before = ((0, 9), (-15, -5)), ((-9, 0), (5, 15))
    if np.isnan(o["fs"][x]):
        return None
    own = centre(o["fs"], 1, fill, after) + centre(o["fe"], -1, fill, before, ~o["clip"])
    if not own or max(own) - min(own) > 3:
        return None
    gefs = (sum(own) / len(own), TOP_PX)
    if o["apart"][x]:
        return gefs, None
    ot, ob, clip = o["ot"][x], o["ob"][x], o["clip"][x]
    got = centre(o["ot"], 1, black, after, o["up"]) + centre(o["ob"], -1, black, before, o["down"])
    got = got or centre(o["ef"], -1, fill, before)
    if got and max(got) - min(got) <= 3:
        row = sum(got) / len(got)
        if row - 7 >= ot - 2 and (clip or row + 7 <= ob + 2):
            return gefs, (row, EDGE_PX, "edge")
    seen = o["up"] | o["down"]
    for step in (-1, 1):
        y = x
        while l + 2 <= y <= r - 2 and not np.isnan(o["fs"][y]) and not o["apart"][y] and not seen[y]:
            y += step
        if y < l + 2 or (y <= r - 2 and seen[y]):
            lo, hi = ot + 7, max(ot + 7, zero if clip else ob - 7)
            row, err = (lo + hi) / 2, (hi - lo) / 2 + HIDDEN_PX
            for c in (np.arange(max(x - 20, l + 2), x + 1), np.arange(x, min(x + 20, r - 2) + 1)):
                if len(c) > 15 and not (seen[c] | o["clip"][c] | o["apart"][c] | np.isnan(o["fs"][c])).any():
                    m = np.polyfit(c, o["fs"][c], 1)[0]
                    k = abs(m) / math.sqrt(1 + m * m)
                    if HIDDEN_PX + 24 * k / (21 - 16 * k) < err:
                        row, err = gefs[0], HIDDEN_PX + 24 * k / (21 - 16 * k)
            return gefs, (row, err, "hidden")
    return gefs, None


def read_lines(path, fam):
    """The covered-line reading of one original picture beside its stored reading `fam` (header, COVERED LINES)."""
    import numpy as np
    from PIL import Image
    try:
        a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    except (OSError, SyntaxError, ValueError) as e:
        raise rs.Refused(f"not a readable picture: {type(e).__name__}: {e}") from None
    frames = rs.find_frames(a)
    n, px = len(fam["times"]), fam["in_per_px"]
    if "y_range" not in fam:
        raise rs.Refused("the stored reading has no y_range (first reader)")
    if len(frames) != 6 or n * STEP_H != 240 or set(fam["W"].values()) != {9.0} or set(fam["T"].values()) != {15.0}:
        raise rs.Refused("not the layout this was built on (6 panels, 240 h, lines of 9 and 15 px)")
    l, _, r, b = frame = frames[1]
    zero = b + fam["y_range"][0] / px
    o = outline(a, frame, fam["W"])
    out, off = {"gefs": [None] * n, "ecmwf": [None] * n}, []
    for i in range(n):
        x = min(int(round(l + (i + 1) * (r - l) / n)), r - 2)
        got = covered(o, x, frame, zero)
        if got is None:
            continue
        if fam["gefs"][i] is not None:
            off.append(abs(zero - fam["gefs"][i] / px - got[0][0]))
        for f, z in zip(out, (got[0] + ("top",), got[1])):
            if z and (fam["flags"][f][i] == "overlap" or fam["flags"][f][i].startswith(("missing: line", "missing: partly"))):
                out[f][i] = [round(float(max(0.0, (zero - z[0]) * px)), 2), round(float(z[1] * px), 2), z[2]]
    if not off or np.median(off) > 1:
        raise rs.Refused("the GEFS line does not match the stored reading")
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


def settled(out_p, key="reader", version=READER):
    """True if this run's file stays as it is: a reading, or a refusal by this reader version (header, APPEND-ONLY). A
    file that can't be read as one of ours is left alone too."""
    if not out_p.exists():
        return False
    try:
        j = json.loads(out_p.read_text())
        return not (j["status"] == "refused" and j.get(key) != version)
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


def read_all_lines(archive_dir, plumes_dir):
    """The covered-line readings (header, COVERED LINES) of every stored reading whose original is on plumes and has
    none yet. Returns {"read", "refused", "kept"}."""
    done = {"read": 0, "refused": 0, "kept": 0}
    for code, name in SITES.items():
        utah = pathlib.Path(archive_dir) / "utah"
        for p in sorted((pathlib.Path(plumes_dir) / "ens").glob(f"*/{code}.png")):
            fam_p, out_p = (utah / f"{name}-{kind}" / f"{p.parent.name}.json" for kind in ("fam", "lines"))
            if settled(out_p, "lines", LINES):
                done["kept"] += 1
                continue
            fam = json.loads(fam_p.read_text()) if fam_p.exists() else {}
            if fam.get("status") != "read":
                continue
            out = {"run": p.parent.name, "lines": LINES, "status": "read", "reason": ""}
            try:
                out.update(read_lines(p, fam))
            except rs.Refused as e:
                out.update(status="refused", reason=str(e))
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(json.dumps(out, separators=(",", ":")) + "\n")
            done[out["status"]] += 1
            if out["reason"]:
                print(f"utah_fam_read: lines {code} {p.parent.name} refused {out['reason']}")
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
    if "--lines" in args:
        print(json.dumps(read_all_lines(args[0], args[1])))
        sys.exit(0)
    flow = args[args.index("--flow") + 1] if "--flow" in args else str(HERE / "flow.json")
    if not shutil.which("tesseract"):
        print("::error::utah_fam_read: tesseract is not installed; nothing read")
        sys.exit(1)
    print(json.dumps(read_all(args[0], args[1], site_lls(flow))))
