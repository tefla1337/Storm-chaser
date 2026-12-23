#!/usr/bin/env python3
"""Checks for the Utah Snow Ensemble family means: utah_fam_read.py (the pixel reader), keep_runs.keep_png (the
picture archive) and the family-mean rows in score_forecasts.py (Dec 18 2026). No network. Needs numpy, Pillow and
tesseract. Run from anywhere: OMP_THREAD_LIMIT=1 python3 pipeline/test_utah_fam.py   (exits 1 on the first failure)

The picture fixture is the real Alta plume of the 00z Dec 18 2026 run with every panel but the snow panel blanked
(its frame, axes, labels and legend kept). The synthetic pictures paint that snow panel white and draw two thick
lines with known values in the chart's own style (3 px dark edge, 9 px fill, 3 px dark edge; ENS Mean drawn first,
GEFS Mean over it), placed with a scale taken by eye from the fixture's ticks (0" at row 617, 100" at row 132; 0 h
at column 1092, 240 h at column 1939), not from the reader.
The lines fixture is the snow panel's first 85 h (rows 480 to 621, columns 1092 to 1391) of Jackson's 12z Dec 22 2026 plume.
The dates fixture is a real label strip (12z Dec 22 2026, Jackson). The title fixture is the real title strip (the top 82 px, in grey) of A-Basin's (SCEC2) plume of the same run.
"""
import csv
import datetime as dt
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
import rrfs_save as rs  # noqa: E402
import utah_fam_read as u  # noqa: E402
import keep_runs  # noqa: E402
import score_forecasts as sf  # noqa: E402

FIX = HERE / "fixtures" / "utah_fam" / "2026121800_CLN.png"
RUN = dt.datetime(2026, 12, 18)
LL = (40.577, -111.638)    # flow.json CLN
FRAME = (1092, 120, 1939, 617)
UTC = dt.timezone.utc


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def row_of(v):
    return 617 - v * 485 / 100


def col_of(h):
    return 1092 + h * 847 / 240


def draw(gefs, ecmwf, path, skip_ecmwf=()):
    """A synthetic plume: the fixture with its snow panel repainted and two thick lines drawn column by column."""
    a = np.asarray(Image.open(FIX).convert("RGB")).copy()
    l, t, r, b = FRAME
    leg = rs.find_legend(a.astype(int), FRAME)
    keep = a[leg[1] - 1:leg[3] + 2, leg[0] - 1:leg[2] + 2].copy()
    a[t + 2:b, l + 2:r - 1] = 255
    a[leg[1] - 1:leg[3] + 2, leg[0] - 1:leg[2] + 2] = keep
    for fn, colour, skip in ((ecmwf, (191, 0, 191), skip_ecmwf), (gefs, (0, 0, 255), ())):
        for x in range(l + 2, r - 1):
            h = (x - 1092) * 240 / 847
            if any(lo <= h <= hi for lo, hi in skip):
                continue
            c = int(round(row_of(fn(h))))
            for y in range(c - 7, c + 8):
                if y <= (leg[3] + 1 if leg[0] - 1 <= x <= leg[2] + 1 else t + 1) or y >= b:
                    continue
                a[y, x] = (0, 0, 0) if abs(y - c) >= 5 else colour
    Image.fromarray(a).save(path)


def ramp(h0, v0, h1, v1):
    return lambda h: v0 if h <= h0 else v1 if h >= h1 else v0 + (v1 - v0) * (h - h0) / (h1 - h0)


def gefs(h):
    return ramp(48, 0.0, 96, 30.0)(h)


def ecmwf(h):
    return ramp(48, 0.0, 96, 12.0)(h) if h <= 96 else ramp(96, 12.0, 180, 29.5)(h)


# ------------------------------------------------------------------ the reader on a picture with known lines
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    draw(gefs, ecmwf, td / "syn.png")
    rd = u.read_family_means(td / "syn.png", RUN, LL)
    at = {f: dict(zip(range(6, 241, 6), zip(rd[f], rd["flags"][f]))) for f in ("gefs", "ecmwf")}
    px = rd["in_per_px"]
    check(rd["status"] == "read" and len(rd["times"]) == 40 and rd["times"][0] == "2026-12-18T06:00Z",
          "40 steps, 6 h to 240 h, on the text page's clock")
    check(abs(px - 100 / 485) < 0.002, "snow axis read by OCR: ~0.206\" a pixel")
    clear = [(f, h) for f, fn in (("gefs", gefs), ("ecmwf", ecmwf)) for h in (78, 90, 108, 132, 150)]
    check(all(at[f][h][1] == "" and abs(at[f][h][0] - fn(h)) <= 1.0 * px
              for f, h in clear for fn in [gefs if f == "gefs" else ecmwf]),
          "clear lines: each family's own value within a pixel at its step")
    check(all(at[f][h][1] == "overlap" for f in ("gefs", "ecmwf") for h in (6, 12, 24, 42)),
          "both on the zero line (GEFS on top, ENS hidden): both flagged overlap")
    check(all(abs(at[f][h][0]) <= px for f in ("gefs", "ecmwf") for h in (6, 24, 42)),
          "clipped zero line: both read ~0 (centre half a line width below the fill's top)")
    check(all(at["ecmwf"][h][1] == "overlap" and at["ecmwf"][h][0] == at["gefs"][h][0] for h in (186, 210, 240)),
          "ENS line partly under the GEFS line (3\" lower, < one line width): it gets the visible GEFS value")
    check(all(at["gefs"][h][1] == "overlap" for h in (186, 210, 240)), "and the visible family is flagged overlap too")
    check(all(abs(at["gefs"][h][0] - 30.0) <= px for h in (186, 240)), "the visible value is the top line's own")
    check(rd["W"] == {"gefs": 9.0, "ecmwf": 9.0} and rd["T"] == {"gefs": 15.0, "ecmwf": 15.0},
          "line width and outer thickness from the legend samples")

    # COVERED LINES on the same picture: beside the reading, never instead of it
    ln = u.read_lines(td / "syn.png", rd)
    check(all(z is None for f in ("gefs", "ecmwf") for z, h in zip(ln[f], range(6, 241, 6)) if at[f][h][1] in ("", "clipped")),
          "covered lines: a step with its own reading gets no second one")
    lat = {f: dict(zip(range(6, 241, 6), ln[f])) for f in ln}
    check(all(lat["ecmwf"][h][2] == "edge" and abs(lat["ecmwf"][h][0] - 29.5) <= 1.5 * px for h in (192, 210, 234))
          and all(abs(lat["gefs"][h][0] - 30.0) <= px and lat["gefs"][h][2] == "top" for h in (192, 210, 234)),
          "ENS line 2.4 px under the GEFS line: each family its own value")
    check(all(z[2] == "hidden" and z[0] - z[1] <= 0 <= z[0] + z[1] for z in (lat["ecmwf"][h] for h in (6, 24, 42))),
          "both on the zero line: a range that holds 0")
    try:
        u.read_lines(td / "syn.png", {**rd, "gefs": [v + 5 * px for v in rd["gefs"]]})
        check(False, "a picture that is not the stored reading's must refuse")
    except rs.Refused as e:
        check("does not match" in str(e), "covered lines: a picture that does not match the stored reading is refused")

    # a line that vanishes away from the other is never filled in
    draw(gefs, ecmwf, td / "gap.png", skip_ecmwf=((117, 135),))
    rd = u.read_family_means(td / "gap.png", RUN, LL)
    at = dict(zip(range(6, 241, 6), zip(rd["ecmwf"], rd["flags"]["ecmwf"])))
    check(all(at[h] == (None, "missing: line not found") for h in (120, 126, 132)),
          "ENS line absent where GEFS is far away: no value, never the GEFS value")
    check(at[114][1] == "" and at[138][1] == "", "the steps around the gap keep their own values")
    ln = dict(zip(range(6, 241, 6), u.read_lines(td / "gap.png", rd)["ecmwf"]))
    check(all(ln[h] is None for h in (120, 126, 132)), "covered lines: nor claimed as hidden there")

    # OCR failure on the snow axis: refused, never a guess; read_all writes the refusal and keeps it
    a = np.asarray(Image.open(td / "syn.png").convert("RGB")).copy()
    a[110:640, 1092 - 90:1092 - 6] = 255
    Image.fromarray(a).save(td / "noaxis.png")
    try:
        u.read_family_means(td / "noaxis.png", RUN, LL)
        check(False, "y axis without labels must refuse")
    except rs.Refused as e:
        check("y axis" in str(e), "y axis labels unreadable: refused with the reason")
    (td / "notpng.png").write_bytes(b"<html>error</html>")
    try:
        u.read_family_means(td / "notpng.png", RUN, LL)
        check(False, "a non-picture must refuse")
    except rs.Refused as e:
        check("not a readable picture" in str(e), "not a picture: refused")
    try:
        u.read_family_means(td / "syn.png", RUN + dt.timedelta(hours=12), LL)
        check(False, "wrong run must refuse")
    except rs.Refused as e:
        check("does not match" in str(e), "title run differs from the file's run: refused")

    check(rd["y_range"][0] == 0.0 or abs(rd["y_range"][0]) <= px, "y_range: the frame's bottom is ~0\"")
    check(abs(rd["y_range"][1] - (617 - 120) * 100 / 485) <= 2 * px, "y_range: the frame's top, ~102\"")

    pl, arch = td / "plumes", td / "arch"
    for run, src in (("2026121800", "syn.png"), ("2026121812", "noaxis.png")):
        (pl / "ens" / run).mkdir(parents=True)
        (pl / "ens" / run / "CLN.png").write_bytes((td / src).read_bytes())
    (pl / "ens" / "2026121812" / "JHRV.png").write_bytes(b"x")
    (pl / "ens" / "2026121812" / "GTFM.png").write_bytes((td / "syn.png").read_bytes())   # not one of SITES
    check(u.pending(arch, pl) == [("CLN", "2026121800"), ("CLN", "2026121812"), ("JHRV", "2026121812")],
          "pending: every site's pictures with no reading (Targhee is not a site)")
    # the 12z file carries the 00z picture's title in this fixture, so it is refused for the run, which is the point
    done = u.read_all(arch, pl, {"CLN": LL, "JHRV": (43.595, -110.87)})
    check({k: done[k] for k in ("read", "refused", "kept")} == {"read": 1, "refused": 2, "kept": 0}
          and done["sites"]["CLN"] == {"read": 1, "refused": 1, "kept": 0}
          and done["sites"]["JHRV"] == {"read": 0, "refused": 1, "kept": 0},
          "read_all: one read, one refused at Alta; the broken Jackson picture refused, counted per site")
    check(json.loads((arch / "utah/jhrv-fam/2026121812.json").read_text())["status"] == "refused"
          and not (arch / "utah/gtfm-fam").exists(), "each site in its own folder, utah/<code lower>-fam/")
    # the Alta picture filed as Jackson's: its title point is ~340 km away, so it is refused for that site
    (pl / "ens" / "2026121800" / "JHRV.png").write_bytes((td / "syn.png").read_bytes())
    u.read_all(arch, pl, {"JHRV": (43.595, -110.87)})
    ref = json.loads((arch / "utah/jhrv-fam/2026121800.json").read_text())
    check(ref["status"] == "refused" and "km from JHRV" in ref["reason"], "a title point far from the site: refused")
    (pl / "ens" / "2026121800" / "JHRV.png").unlink()
    ref = json.loads((arch / "utah/alta-fam/2026121812.json").read_text())
    check(ref["status"] == "refused" and ref["reason"] and "gefs" not in ref, "a refusal is written with its reason, no values")
    first = (arch / "utah/alta-fam/2026121800.json").read_bytes()
    (pl / "ens" / "2026121800" / "CLN.png").write_bytes((td / "gap.png").read_bytes())
    check({k: v for k, v in u.read_all(arch, pl, {"CLN": LL}).items() if k != "sites"} == {"read": 0, "refused": 0, "kept": 2}
          and (arch / "utah/alta-fam/2026121800.json").read_bytes() == first,
          "append-only: a reading is never replaced")

    # the covered lines: a file of their own, once per picture; the stored reading and the scorer's input stay as they are
    (pl / "ens" / "2026121800" / "CLN.png").write_bytes((td / "syn.png").read_bytes())
    was = sf.load_fam(arch)
    check(u.read_all_lines(arch, pl) == {"read": 1, "refused": 0, "kept": 0}
          and not (arch / "utah/alta-lines/2026121812.json").exists(), "--lines: the one stored reading, not the refused ones")
    lp = arch / "utah/alta-lines/2026121800.json"
    check(json.loads(lp.read_text())["ecmwf"][34][2] == "edge" and u.read_all_lines(arch, pl)["kept"] == 1, "written once")
    check((arch / "utah/alta-fam/2026121800.json").read_bytes() == first and str(sf.load_fam(arch)) == str(was),
          "the -fam file is byte for byte the same and the scorer reads the same")
    lp.write_text(json.dumps({"run": "2026121800", "lines": "older", "status": "refused", "reason": "x"}))
    check(u.read_all_lines(arch, pl)["read"] == 1, "an older version's refusal is read again")

    # a refusal is read again while its picture is on plumes, once per reader version; a reading never is
    ref_p, read_p = arch / "utah/alta-fam/2026121812.json", arch / "utah/alta-fam/2026121800.json"
    check(u.pending(arch, pl) == [], "a refusal by this reader version does not wait again")
    old_read = json.dumps({**json.loads(read_p.read_text()), "reader": "older"})
    read_p.write_text(old_read)
    ref_p.write_text(json.dumps({"run": "2026121812", "reader": "older", "status": "refused", "reason": "old reason"}))
    check(u.pending(arch, pl) == [("CLN", "2026121812")], "an older version's refusal waits, its reading does not")
    done = u.read_all(arch, pl, {"CLN": LL})["sites"]["CLN"]
    ref = json.loads(ref_p.read_text())
    check(done == {"read": 0, "refused": 1, "kept": 1} and ref["reader"] == u.READER and "old reason" not in ref["reason"]
          and read_p.read_text() == old_read, "read again and refused again: the new reason stored; the older reading untouched")
    check(u.read_all(arch, pl, {"CLN": LL})["sites"]["CLN"] == {"read": 0, "refused": 0, "kept": 2}
          and not u.pending(arch, pl), "and not tried a second time by the same version")
    (pl / "ens" / "2026121800" / "CLN.png").write_bytes((td / "syn.png").read_bytes())
    read_p.write_text(json.dumps({"run": "2026121800", "reader": "older", "status": "refused", "reason": "old reason"}))
    check(u.read_all(arch, pl, {"CLN": LL})["sites"]["CLN"]["read"] == 1 and read_p.read_bytes() == first,
          "a refusal the newer reader can read becomes a reading")

    # the picture archive: 64-colour copy, append-only, a broken picture not kept
    (pl / "ens" / "2026121900").mkdir()
    (pl / "ens" / "2026121900" / "CLN.png").write_bytes(b"")
    k = keep_runs.keep_png(pl, arch)
    check(k == {"seen": 4, "added": 2, "kept": 0, "unreadable": 2}, "keep_png: two kept, the empty and broken files not")
    kept = Image.open(arch / "utah/alta-png/2026121800.png")
    check(kept.mode == "P" and len(kept.getcolors()) <= 64 and kept.size == (1984, 1962), "kept copy: 64 colours, full size")
    check(not (arch / "utah/alta-png/2026121900.png").exists() and not (arch / "utah/jhrv-png").exists()
          and not (arch / "utah/gtfm-png").exists(), "only readable pictures of the seven sites are kept")
    (pl / "ens" / "2026121812" / "SMASS.png").write_bytes((td / "syn.png").read_bytes())
    keep_runs.keep_png(pl, arch)
    check((arch / "utah/smass-png/2026121812.png").exists(), "a Colorado site's picture: utah/smass-png/<run>.png")
    before = (arch / "utah/alta-png/2026121800.png").read_bytes()
    (pl / "ens" / "2026121800" / "CLN.png").write_bytes((td / "syn.png").read_bytes())
    check(keep_runs.keep_png(pl, arch)["kept"] == 3 and (arch / "utah/alta-png/2026121800.png").read_bytes() == before,
          "keep_png is append-only")

# ------------------------------------------------------------------ covered lines, on a real stretch and on known steep ones
panel = np.asarray(Image.open(HERE / "fixtures" / "utah_fam" / "2026122212_JHRV_lines.png").convert("RGB")).astype(int)
WIDTH, FR = {"gefs": 9.0, "ecmwf": 9.0}, (0, 0, 299, 137)
o = u.outline(panel, FR, WIDTH)
g48, e48 = u.covered(o, 169, FR, 137)
check(abs(g48[0] + 480 - 596) <= 0.5 and e48[2] == "edge" and abs(e48[0] + 480 - 589) <= 0.5,
      "Jackson, 48 h: GEFS centre row 596 (3.4\"), ECMWF 589 (4.5\") from the edge that shows above it")
R4 = [round(i * 847 / 40) for i in range(1, 13)]
check(all(u.covered(o, x, FR, 137)[1] for x in R4), "every one of its first twelve steps gives ECMWF a reading or a range")


def lines(g, e, member=None, b=287):
    """A white panel with both lines drawn by distance (16 px black, 10 px colour, as the charts'), nodes every 21 px;
    g, e: heights above the bottom line in px. member: height of a thin magenta line under them, 3 px thick."""
    yy, xx = np.mgrid[0:b + 5, 0:21 * (len(g) - 1) + 1].astype(float)
    a = np.full(yy.shape + (3,), 255.0)
    if member:
        a[abs(b - yy - member) <= 1.5] = (191, 0, 191)
    for h, colour in ((e, (191, 0, 191)), (g, (0, 0, 255))):
        d = np.full(yy.shape, 1e9)
        for i in range(len(h) - 1):
            x0, y0, dy = 21 * i, b - h[i], h[i] - h[i + 1]
            w = np.clip(((xx - x0) * 21 + (yy - y0) * dy) / (441 + dy * dy), 0, 1)
            d = np.minimum(d, np.hypot(xx - x0 - w * 21, yy - y0 - w * dy))
        for half, c in ((8, (0, 0, 0)), (5, colour)):       # edge pixels blended by how much of them the line covers
            part = np.clip(half + 0.5 - d, 0, 1)[..., None]
            a = a * (1 - part) + np.array(c) * part
    a = a.round().astype(int)
    a[b:], a[b] = 255, 0
    f = (0, 0, yy.shape[1] - 1, b)
    out = u.outline(a, f, WIDTH)
    return [u.covered(out, 21 * i, f, b) for i in range(1, len(g) - 1)]


base = np.array([30, 30, 32, 62, 92, 124, 126, 126, 140, 160, 160])     # slopes to 1.5
errs, kinds = [], []
for off in range(-14, 15):
    for i, z in enumerate(lines(base, base + off), 1):
        if z is None or abs(287 - base[i] - z[0][0]) > u.TOP_PX:
            check(False, f"the line on top: its own value (offset {off}, step {i}, {z})")
        if z[1]:
            kinds.append(z[1][2])
            errs.append((abs(287 - base[i] - off - z[1][0]), z[1][1], z[1][2]))
edges = [e for e, _, k in errs if k == "edge"]
check(len(errs) >= 0.95 * 29 * 9 and len(edges) > 0.75 * len(errs) and max(edges) <= u.EDGE_PX and all(e <= s for e, s, _ in errs),
      f"covered by 0 to 14 px either way, slopes to 1.5: {len(edges)} edges within {max(edges):.1f} px, every range holds the truth")
flat = [40.0] * 9
z = lines(flat, flat, member=49.5)[4][1]
check(z[2] == "hidden" and abs(287 - 40 - z[0]) <= z[1] <= 2.5, "a magenta member line along the GEFS edge is not taken for the ECMWF line's edge")
z = lines([12.0] * 9, [0.0] * 9)[4][1]
check(z is None or 287 - z[0] - z[1] <= 0, "ECMWF on the zero line, cut by the frame, never reads as the GEFS value above it")

# ------------------------------------------------------------------ the title (rrfs_save.read_title, shared with RRFS)
# A-Basin's real title: at the old 4x OCR scale "39.679N" read "39.6/79N" and all 10 SCEC2 pictures were refused
title = rs.read_title(Image.open(HERE / "fixtures" / "utah_fam" / "2026121800_SCEC2_title.png"), [(0, 120, 0, 0)])
check((title["run"], title["members"], title["lat"], title["lon"]) == (RUN, 82, 39.679, -105.904),
      "A-Basin's title: run, members and grid point read whole (39.679N, not 39.6/79N)")
check(rs.haversine(*u.site_lls(HERE / "flow.json")["SCEC2"], title["lat"], title["lon"]) <= rs.MAX_POINT_KM,
      "and its point is within MAX_POINT_KM of flow.json's SCEC2 point")

# ------------------------------------------------------------------ the time axis's date labels
# Jackson's real label strip, 12z Dec 22 2026 (rows from the snow panel's bottom spine down, columns 1040 to the picture's
# right edge): "01-Jan" read "o1Jan", with the hour label's feet and 2 px beyond the picture in the crop
strip = Image.open(HERE / "fixtures" / "utah_fam" / "2026122212_JHRV_dates.png").convert("RGB")
AX = (46, 0, 903, 0)
D22 = dt.datetime(2026, 12, 22, 12)
xa = u.read_x_axis(strip, np.asarray(strip).astype(int), AX, D22)
check((xa["first_h"], xa["last_h"]) == (0, 240), "12z Dec 22's axis reads to its last label, 01-Jan")
real_ocr = rs.read_date_label
try:
    for bad in ("1-Jan", "o1Jan"):   # a label that lost a digit, or a letter for one: unread, never a guess
        rs.read_date_label = lambda im, x, b, run: bad if x > 900 else real_ocr(im, x, b, run)   # noqa: B023
        try:
            u.read_x_axis(strip, np.asarray(strip).astype(int), AX, D22)
            check(False, f"a last label read {bad!r} must refuse")
        except rs.Refused as e:
            check("first or last label" in str(e), f"last label read {bad!r}: refused, not repaired")
finally:
    rs.read_date_label = real_ocr

# ------------------------------------------------------------------ plausibility (header, PLAUSIBILITY)
T6 = ["2026-12-20T06:00Z", "2026-12-20T12:00Z", "2026-12-20T18:00Z", "2026-12-21T00:00Z"]


def fam_json(run, g, e, flags=None, times=T6, px=0.2):
    return {"run": run, "reader": "t", "status": "read", "reason": "", "in_per_px": px, "times": times,
            "gefs": g, "ecmwf": e, "flags": flags or {"gefs": [""] * len(times), "ecmwf": [""] * len(times)}}


def text_json(run, mn, mx, times=T6):
    rows = {k: [0.0] * len(times) for k in ("P10", "P25", "P50", "P75", "P90")}
    rows.update(Min=mn, Max=mx)
    tab = {"times": times, "rows": rows}
    return {"run": run, "point": "p", "tables": {k: tab for k in keep_runs.TEXT_TABLES}}


j = fam_json("2026122000", [0.0, 2.0, 1.0, 5.0], [0.0, 9.9, 3.0, 3.2])
tx = text_json("2026122000", [0.0, 0.0, 0.0, 0.0], [1.0, 9.0, 9.0, 9.0])
p = u.plausible(j, tx, "gefs")
check(p["2026-12-20T06:00Z"] == (0.0, "") and p["2026-12-21T00:00Z"] == (5.0, ""), "inside Min-Max and rising: kept")
check(p["2026-12-20T18:00Z"][0] is None and "falls below" in p["2026-12-20T18:00Z"][1],
      "a step 1\" below an earlier one (tolerance 0.5\"): dropped")
check(p["2026-12-20T12:00Z"] == (2.0, ""), "and the earlier step itself stays")
p = u.plausible(j, tx, "ecmwf")
check(p["2026-12-20T12:00Z"][0] is None and "outside the pooled Min-Max" in p["2026-12-20T12:00Z"][1],
      "above the pooled Max by more than 2.5 px: dropped")
check(p["2026-12-21T00:00Z"] == (3.2, "") and u.plausible(fam_json("r", [0, 9.4, 9.4, 9.4], [0] * 4), tx, "gefs")
      ["2026-12-20T12:00Z"] == (9.4, ""), "within the tolerance of Max (0.5\"), and a 0.2\" dip: kept as read")
ov = fam_json("r", [0.0, 4.0, 1.5, 2.0], [0.0] * 4, {"gefs": ["", "overlap", "", ""], "ecmwf": [""] * 4})
p = u.plausible(ov, tx, "gefs")
check(p["2026-12-20T12:00Z"][0] is None and "overlap value above a later own reading" in p["2026-12-20T12:00Z"][1]
      and p["2026-12-20T18:00Z"] == (1.5, "") and p["2026-12-21T00:00Z"] == (2.0, ""),
      "an overlap value above a later own reading fails, and sets no bar for the own readings after it")
tx2 = text_json("2026122000", [0.0, None, 0.0, 0.0], [1.0, None, 9.0, 9.0])
check(u.plausible(j, tx2, "gefs")["2026-12-20T12:00Z"] == (None, "no pooled Min/Max at this step"),
      "no pooled Min-Max at the step: dropped")

# no pooled text page (every site but Alta): the weaker check, the chart's own axis range, and not falling
ax = fam_json("r", [0.0, 2.0, 1.0, 40.0], [0.0, 30.4, 31.0, 31.0])
ax["y_range"] = [0.0, 30.0]
p = u.plausible(ax, None, "gefs")
check(p["2026-12-20T12:00Z"] == (2.0, "") and p["2026-12-20T18:00Z"][0] is None
      and "falls below" in p["2026-12-20T18:00Z"][1], "no text: a value that falls is still dropped")
check(p["2026-12-21T00:00Z"][0] is None and "outside the chart's snow axis (0-30)" in p["2026-12-21T00:00Z"][1],
      "no text: a value above the axis top by more than 2.5 px is dropped")
p = u.plausible(ax, None, "ecmwf")
check(p["2026-12-20T12:00Z"] == (30.4, "") and p["2026-12-20T18:00Z"][0] is None,
      "no text: within 2.5 px (0.5\") of the top kept, 1\" over it dropped")
check(list(u.SITES) == ["CLN", "JHRV", "STORM", "CABTP", "SCEC2", "CO070", "SMASS"] and u.TEXT_SITES == {"CLN"},
      "the seven sites (Aybars, Dec 18: rrfs_sites that day); only Alta has the text page")
wf = (HERE.parent / ".github/workflows/keep_runs.yml").read_text()
check(all(f"'/ens/*/{c}.png'" in wf for c in u.SITES), "the workflow checks out every site's pictures")
check("utah_fam_read.py keep plumes --lines" in wf, "the workflow reads the covered lines")
check("'/utah/*-fam/*.json'" in (HERE.parent / ".github/workflows/obs.yml").read_text(),
      "the scorer's workflow checks out every site's readings")

# ------------------------------------------------------------------ the rows (score_forecasts header, family means)
NOW = dt.datetime(2026, 12, 24, 18, tzinfo=UTC)
OBS_JSON = json.dumps({"sites": [], "reports": {"CLN": [{"slug": "alta", "primary": True, "report_mt": "04:00 MST"}]}})
REP_HEAD = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h\n"   # test_utah_ens_score
REP = ("2026-12-21,alta,7,reported,,,,2026-12-21,,report,\n"
       "2026-12-22,alta,13,reported,,,,2026-12-22,,report,\n")


def steps(run):
    r = dt.datetime.strptime(run, "%Y%m%d%H").replace(tzinfo=UTC)
    return [f"{r + dt.timedelta(hours=h):%Y-%m-%dT%H:%MZ}" for h in range(6, 241, 6)]


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


LOG_HEAD = "product,run,first_last_modified,first_fetched,sites_at_first_seen\n"


def site_log(t, rows=None):
    """t/posts.csv. rows: whole log lines; by default every site's picture of the three fixture runs, posted in time."""
    rows = [f"ens-{c},{r},{r[:4]}-{r[4:6]}-{r[6:8]}T12:00Z,,1" for r in ("2026122000", "2026122100", "2026122200")
            for c in u.SITES] if rows is None else rows
    write(t / "posts.csv", LOG_HEAD + "".join(x + "\n" for x in rows))
    return t / "posts.csv"


with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    tm = steps("2026122000")
    n = len(tm)
    g = [0.0] * n
    e = [0.0] * n
    for i, s in enumerate(tm):   # GEFS: 4" by 12Z Dec 20, 10" by 12Z Dec 21; ENS: 2" then 5"
        h = (i + 1) * 6
        g[i] = 0.0 if h < 12 else 4.0 if h < 36 else 10.0
        e[i] = 0.0 if h < 12 else 2.0 if h < 36 else 5.0
    fl = {"gefs": [""] * n, "ecmwf": [""] * n}
    fl["gefs"][9] = fl["ecmwf"][9] = "overlap"                       # 60 h = 12Z Dec 22: an overlap step
    write(t / "runs/utah/alta-fam/2026122000.json", json.dumps(fam_json("2026122000", g, e, fl, tm)))
    write(t / "runs/utah/alta/2026122000.json", json.dumps(text_json("2026122000", [0.0] * n, [30.0] * n, tm)))
    tm1 = steps("2026122100")
    g1 = [0.0] * len(tm1)
    g1[5] = 50.0                                                    # 36 h: far above the pooled Max (30")
    write(t / "runs/utah/alta-fam/2026122100.json", json.dumps(fam_json("2026122100", g1, [0.0] * len(tm1), None, tm1)))
    write(t / "runs/utah/alta/2026122100.json", json.dumps(text_json("2026122100", [0.0] * len(tm1), [30.0] * len(tm1), tm1)))
    write(t / "runs/utah/alta-fam/2026122200.json", json.dumps({"run": "2026122200", "reader": "t", "status": "refused",
                                                                "reason": "y axis: 1 readable tick labels"}))
    write(t / "main/pipeline/obs.json", OBS_JSON)
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + REP)
    (t / "obs/scores").mkdir(parents=True)
    f = sf.score_utah_fam(t / "runs", t / "main", t / "obs", NOW, site_log(t))
    got = {(x["source"], x["day"].isoformat(), x["lead"]): x for x in f["built"]}
    r1 = got[("utah-ens-gefs-mean", "2026-12-21", 1)]
    check(r1["ml"] == 6.0 and r1["lo"] is None and r1["hi"] is None and r1["flag"] == "" and r1["run"] == "2026122000",
          "lead 1 for Dec 21 (00z Dec 20, 12Z-12Z): GEFS mean 10 - 4 = 6\"; no range")
    check(got[("utah-ens-ecmwf-mean", "2026-12-21", 1)]["ml"] == 3.0, "ECMWF mean scored on its own: 5 - 2 = 3\"")
    r2 = got[("utah-ens-gefs-mean", "2026-12-22", 2)]
    check(r2["ml"] == 0.0 and r2["flag"] == "overlap", "lead 2 for Dec 22: 10 - 10 = 0\", flagged overlap from its end step")
    check(("utah-ens-gefs-mean", "2026-12-22", 1) not in got and any(
        x[2] == 1 and x[1].isoformat() == "2026-12-22" and "outside the pooled Min-Max" in x[3] and x[4] == "utah-ens-gefs-mean"
        for x in f["notes"]), "an implausible end step (50\" over a 30\" Max): no row, the reason as a note")
    check(any("picture refused: y axis" in x[3] for x in f["notes"]), "a refused picture: no row, its reason as the note")
    led = list(csv.DictReader((t / "obs/scores/utah_fam_ledger.csv").open()))
    check(led and "flag" in led[0] and {x["source"] for x in led} == {"utah-ens-gefs-mean", "utah-ens-ecmwf-mean"},
          "one ledger for both sources, with the flag column")
    n0 = len(led)
    sf.score_utah_fam(t / "runs", t / "main", t / "obs", NOW, site_log(t))
    check(len(list(csv.DictReader((t / "obs/scores/utah_fam_ledger.csv").open()))) == n0, "a rerun adds nothing")
    check(not (t / "obs/scores/utah_ens_ledger.csv").exists(), "the pooled ledger is not touched")
    lines = sf.utah_section(f, "utah-ens-gefs-mean")
    check(any("model: Utah Snow Ensemble, GEFS mean (read from image)" in x for x in lines)
          and all("pixel reading, unverified" in x for x in lines if x.startswith("| model")),
          "card: the GEFS name, every slice line labelled pixel reading, unverified")
    body = [x for x in lines if x.startswith("| ") and not x.startswith("| Slice")]
    check(len(body) == 3 + len(sf.SLICE_LEADS) and all(
        "GEFS mean (read from image) [pixel reading, unverified]" in x.split(" | ")[0] for x in body)
        and any(f"{sf.SLICE_WET:g}\"+: lead 1 |" in x for x in body), "every table row, lead rows included, names the model and the label")
    REPORTED = {"2026-12-21", "2026-12-22"}
    wait = {src: sum(1 for x in f["built"] if x["source"] == src and x["day"].isoformat() not in REPORTED)
            for src in sf.UTAH_FAM.values()}
    check(wait["utah-ens-gefs-mean"] != wait["utah-ens-ecmwf-mean"] and all(
        any(f"built, no report on file: {wait[src]};" in x for x in sf.utah_section(f, src)) for src in wait),
        f"waiting rows counted per family, not pooled ({wait})")
    check(any("Rows with an overlap step: 1 of 2 scored" in x for x in lines), "card counts the overlap rows")
    check(any("mean or reported 6\"+" in x for x in lines) and not any("median" in x for x in lines if x.startswith("|")),
          "slices on the family mean, not the median")
    lines = sf.utah_section(f, "utah-ens-ecmwf-mean")
    check(any("ECMWF mean (read from image)" in x for x in lines) and not any("GEFS mean" in x for x in lines),
          "the ECMWF table holds only ECMWF rows")
    check(sf.fam_value({"refused": "x"}, None, None, None)[1] == "picture refused: x", "fam_value: refused picture")

with tempfile.TemporaryDirectory() as t:   # a text file holding another cycle's run, same valid times
    t = pathlib.Path(t)
    tm = steps("2026122000")
    write(t / "utah/alta-fam/2026122000.json", json.dumps(fam_json("2026122000", [1.0] * len(tm), [1.0] * len(tm), None, tm)))
    write(t / "utah/alta/2026122000.json", json.dumps(text_json("2026121912", [0.0] * len(tm), [30.0] * len(tm), tm)))
    st, _ = sf.load_fam(t)
    recs = [st[src]["CLN"]["2026122000"] for src in sf.UTAH_FAM.values()]
    check(all(all(v is None for v in r["P50"]) and r["why"][0] == "text run file names another run" for r in recs),
          "a text file naming another run: no step passes the Min-Max check")

# scope change (Aybars, Dec 18): the six other sites, each on its own stake and clock, with the weaker check
OBS7 = json.dumps({"sites": [], "reports": {
    "CLN": [{"slug": "alta", "primary": True, "report_mt": "04:00 MST"}],
    "JHRV": [{"slug": "jacksonhole-rendezvous-bowl", "primary": True, "report_mt": "05:00"}],
    "CABTP": [{"slug": "winterpark", "primary": True}]}})
REP7 = REP + ("2026-12-21,jacksonhole-rendezvous-bowl,9,reported,,,,2026-12-21,,report,\n"
              "2026-12-21,winterpark,5,reported,,,,2026-12-21,,report,\n")
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    tm = steps("2026122000")
    n = len(tm)
    g = [0.0 if (i + 1) * 6 < 12 else 4.0 if (i + 1) * 6 < 36 else 10.0 for i in range(n)]
    for name in ("jhrv", "cabtp"):
        j_ = fam_json("2026122000", g, g, None, tm)
        j_["y_range"] = [0.0, 50.0]
        write(t / f"runs/utah/{name}-fam/2026122000.json", json.dumps(j_))
    j_ = fam_json("2026122000", g, [0.0, 0.0] + [80.0] * (n - 2), None, tm)   # ENS off the 0-50" axis
    j_["y_range"] = [0.0, 50.0]
    write(t / "runs/utah/storm-fam/2026122000.json", json.dumps(j_))
    write(t / "main/pipeline/obs.json", OBS7)
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + REP7)
    (t / "obs/scores").mkdir(parents=True)
    f = sf.score_utah_fam(t / "runs", t / "main", t / "obs", NOW, site_log(t))
    jh = {(x["source"], x["day"].isoformat(), x["lead"]): x for x in f["built"] if x["site"] == "JHRV"}
    r = jh[("utah-ens-gefs-mean", "2026-12-21", 1)]
    check(r["ml"] == 6.0 and r["shift"] == 0.0 and f"{r['s']:%Y-%m-%dT%H}" == "2026-12-20T12"
          and f"{r['e']:%Y-%m-%dT%H}" == "2026-12-21T12",
          "Jackson: no text page, read with the axis check; its own 05:00 MT window (12Z-12Z in MST, no shift)")
    check(not any(x["site"] == "CABTP" for x in f["built"])
          and any(x[0] == "CABTP" and "no report time" in x[3] for x in f["notes"]),
          "Winter Park: no stated report time, so no rows (a note), as for the RRFS rows")
    check(not any(x["site"] == "STORM" for x in f["built"]), "Steamboat: not in this obs.json's reports, no rows")
    sc = {(x["source"], x["site"]): x for x in f["scored"] if x["day"] == "2026-12-21" and x["lead"] == 1}
    check(sc[("utah-ens-gefs-mean", "JHRV")]["obs_snow"] == 9.0 and sc[("utah-ens-gefs-mean", "JHRV")]["counted"],
          "Jackson against its own stake's report (9\"), counted")
    lines = sf.utah_section(f, "utah-ens-gefs-mean")
    check(any("only the WEAKER check" in x and "JHRV, STORM, CABTP, SCEC2, CO070, SMASS" in x for x in lines)
          and any("Counted by site: CLN 0, JHRV " in x for x in lines),
          "card: the six sites named with the weaker check; counted rows by site")
    st = sf.load_fam(t / "runs")[0]["utah-ens-ecmwf-mean"]["STORM"]["2026122000"]
    check(st["P50"][2] is None and "outside the chart's snow axis" in st["why"][2] and st["P50"][1] == 0.0,
          "a value off the chart's axis at a site with no text page: dropped with the reason")

with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    check(sf.score_utah_fam(t, t, t, NOW) is None, "no utah/<name>-fam/ files: nothing built or written")

# ------------------------------------------------------------------ the posting check, per site (Dec 22; header)
def Z(*a):
    return dt.datetime(*a, tzinfo=UTC)


R20, ISS = "2026122000", Z(2026, 12, 20, 17)       # 10:00 MST
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    write(t / "nob.csv", "run,latest_utc,pictures_utc\n")

    def verdict(rows, site="JHRV", issue=ISS, run=R20, bounds=None):
        return sf.utah_unposted(run, issue, sf.load_posts(site_log(t, rows), bounds or t / "nob.csv", site))

    check(verdict([f"ens-JHRV,{R20},2026-12-20T17:00Z,2026-12-20T18:11+00:00,1"]) is None,
          "the site's own Last-Modified on the instant: counted, though we fetched later")
    check(verdict([f"ens-JHRV,{R20},2026-12-20T17:01Z,2026-12-20T18:11+00:00,1"]) == sf.UTAH_LATE, "a minute after: posted late")
    check(verdict([f"ens-JHRV,{R20},,2026-12-20T17:00+00:00,1"]) is None
          and verdict([f"ens-JHRV,{R20},,2026-12-20T17:01+00:00,1"]) == sf.UTAH_UNSHOWN,
          "blank Last-Modified: the picture's arrival decides")
    two = [f"ens-CLN,{R20},2026-12-20T16:58Z,,1", f"ens-JHRV,{R20},2026-12-20T17:03Z,,1"]
    check(verdict(two, "CLN") is None and verdict(two, "JHRV") == sf.UTAH_LATE,
          "Alta's picture up in time, Jackson's 5 min later and late: each site by its own time")
    check(verdict(two, "STORM") == sf.UTAH_UNSHOWN, "another site's row proves nothing")
    check(verdict([f"alta-text,{R20},2026-12-20T12:00Z,,1"], "CLN") == sf.UTAH_UNSHOWN, "nor does the text page's row")
    check(verdict([f"ens,{R20},2026-12-20T12:00Z,2026-12-20T18:11+00:00,9"]) == sf.UTAH_UNSHOWN,
          "the 'ens' row's Last-Modified is one site's: no proof, fetched after the instant: not shown")
    check(verdict([f"ens,{R20},,2026-12-20T16:45+00:00,9"]) is None
          and verdict([f"ens,{R20},,2026-12-20T16:46+00:00,9"]) == sf.UTAH_UNSHOWN,
          "an 'ens' fetch time is the check's start: proof only when the job's 15 min also ended by the instant")
    check(verdict([f"ens,{R20},,2026-12-20T12:11+00:00,8"]) == sf.UTAH_UNSHOWN
          and verdict([f"ens,{R20},,2026-12-20T12:11+00:00,"]) == sf.UTAH_UNSHOWN,
          "fewer than nine sites at first sight, or no count: no site is shown")
    check(verdict([f"ens,{R20},,2026-12-20T12:11+00:00,8", f"ens-JHRV,{R20},2026-12-20T13:00Z,,1"]) is None,
          "fewer sites, but the site's own row in time: counted")
    check(verdict([f"ens-JHRV,{R20},,,1", f"ens,{R20},,2026-12-20T12:11+00:00,9"]) is None,
          "a site row with no time of its own: the 'ens' row can still show it")
    write(t / "b.csv", f"run,latest_utc,pictures_utc\n{R20},2026-12-20T18:00Z,2026-12-20T17:00Z\n2026122100,2026-12-21T12:00Z,\n")
    check(verdict([], bounds=t / "b.csv") is None and verdict([], bounds=t / "b.csv", run="2026122100",
                                                               issue=Z(2026, 12, 21, 17)) == sf.UTAH_UNSHOWN,
          "no log row: the pictures' own bound decides, never the text's; a blank one is no bound")
    check(verdict([f"ens-JHRV,{R20},2026-12-20T17:01Z,,1"], bounds=t / "b.csv") == sf.UTAH_LATE, "a site row outranks the bound")
    check(verdict([f"ens-JHRV,{R20},,,1"], bounds=t / "b.csv") is None
          and verdict([f"ens-JHRV,{R20},2026-12-19T23:59Z,,1"], bounds=t / "b.csv") is None,
          "a site row with no usable time does not hide the bound")
    early9 = f"ens,{R20},2026-12-20T15:00Z,2026-12-20T15:11+00:00,9"
    check(verdict([early9, f"ens-JHRV,{R20},2026-12-20T17:50Z,2026-12-20T18:11+00:00,1"]) == sf.UTAH_LATE
          and verdict([early9, f"ens-JHRV,{R20},,2026-12-20T18:11+00:00,1"]) == sf.UTAH_UNSHOWN,
          "the site's own late time outranks an 'ens' row that says all nine were in early")
    mar, m_iss = "2027032000", sf.utah_issue(dt.date(2027, 3, 21), 1)
    check(m_iss == Z(2027, 3, 20, 16) and verdict([f"ens-JHRV,{mar},2027-03-20T16:30Z,,1"], run=mar, issue=m_iss) == sf.UTAH_LATE
          and verdict(["ens-JHRV,2027031300,2027-03-13T16:30Z,,1"], run="2027031300",
                      issue=sf.utah_issue(dt.date(2027, 3, 14), 1)) is None,
          "a picture posted 16.5 h after its run: in time at 10:00 MST, late at 10:00 MDT")
    check(verdict([f"ens,{mar},,2027-03-20T15:45+00:00,9"], run=mar, issue=m_iss) is None
          and verdict([f"ens,{mar},,2027-03-20T16:11+00:00,9"], run=mar, issue=m_iss) == sf.UTAH_UNSHOWN,
          "and the 'ens' row in daylight time, against 16Z")
    P = sf.load_posts(t / "none.csv", t / "nob.csv", "JHRV")
    check(sf.utah_unposted(R20, ISS, P) == sf.UTAH_UNREAD, "log unreadable: undecided, not 'not shown'")
    real = {s: sf.load_posts(None, None, s)["bounds"] for s in u.SITES}
    check(all(len(b) == 12 and all(0 < (x - sf.rrfs_run_time(r)).total_seconds() < 86400 for r, x in b.items())
              for b in real.values()), "the committed pictures' bounds read: 12 runs, each within a day after its run")
yml = (HERE.parent / ".github/workflows/plumes.yml").read_text()
check("timeout-minutes: 15" in yml and sf.UTAH_CHECK_MAX == dt.timedelta(minutes=15)
      and len(json.loads((HERE / "plumes.json").read_text())["ensemble_sites"]) == sf.UTAH_PICS_ALL,
      "the 15 min is the plumes job's own limit, and nine sites are fetched")

# the lane, the ledger and the card: two sites, one run
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    tm = steps(R20)
    g = [4.0 if (i + 1) * 6 < 36 else 10.0 for i in range(len(tm))]
    j_ = {**fam_json(R20, g, g, None, tm), "y_range": [0.0, 50.0]}
    write(t / f"runs/utah/jhrv-fam/{R20}.json", json.dumps(j_))
    write(t / f"runs/utah/alta-fam/{R20}.json", json.dumps(j_))
    write(t / f"runs/utah/jhrv-fam/2026121912.json", json.dumps({**j_, "run": "2026121912"}))   # an older run, never a stand-in
    write(t / f"runs/utah/alta/{R20}.json", json.dumps(text_json(R20, [0.0] * len(tm), [30.0] * len(tm), tm)))
    write(t / "main/pipeline/obs.json", OBS7)
    write(t / "main/live/reported.csv", "# c\n" + REP_HEAD + REP7)
    write(t / "nob.csv", "run,latest_utc,pictures_utc\n")
    (t / "obs/scores").mkdir(parents=True)
    led = lambda: list(csv.DictReader((t / "obs/scores/utah_fam_ledger.csv").open()))   # noqa: E731
    row = lambda c, hhmm: f"ens-{c},{R20},2026-12-20T{hhmm}Z,,1"   # noqa: E731
    good = [row("CLN", "12:00"), row("JHRV", "12:06")]

    def score(rows, now=NOW):
        return sf.score_utah_fam(t / "runs", t / "main", t / "obs", now,
                                 rows if rows is None else site_log(t, rows), t / "nob.csv")

    sites = lambda f: {x["site"] for x in f["scored"]}   # noqa: E731
    f = score(good)
    n0 = len(led())
    check(sites(f) == {"CLN", "JHRV"} and n0 == len(f["scored"]) == 6, "both sites' pictures in time: both scored, both families")
    late = [row("CLN", "16:58"), row("JHRV", "17:03")]
    f = score(late)
    inv = led()[n0:]
    check(sites(f) == {"CLN"} and len(inv) == 2 and all(
        x["site"] == "JHRV" and x["reason"] == f"invalidated: run {R20} posted late" for x in inv),
        "Jackson's picture late: only its ledger rows are invalidated, Alta's stay")
    check(not any(x["site"] == "JHRV" for x in f["built"]), "and its pairs are dropped, no older run in their place")
    n_late = sum(1 for x in f["notes"] if x[3].endswith(sf.UTAH_LATE) and x[4] == "utah-ens-gefs-mean")
    card = sf.utah_section(f, "utah-ens-gefs-mean")
    check(n_late and any(f"{n_late} posted late; 0 not shown" in x for x in card)
          and not any(x.startswith("No row") and "posted late" in x for x in card), "the family's card counts them once, by reason")
    n1 = len(led())
    score(late)
    check(len(led()) == n1, "a rerun adds nothing")
    f = score(good)
    check(sites(f) == {"CLN", "JHRV"} and [x["reason"] for x in led()[n1:]] == ["restored"] * 2, "in time again: restored")
    n2 = len(led())
    f = score(None)
    check(not f["scored"] and len(led()) == n2 and any("COULD NOT READ plumes publish-times.csv" in x
                                                       for x in sf.utah_section(f, "utah-ens-ecmwf-mean")),
          "log unreadable: nothing counted, the card says why, the ledger not touched")
    f = score([])
    check(not f["scored"] and len(led()) == n2 and all(any("LOST ROWS: 3 rows" in x for x in sf.utah_section(f, s))
                                                       for s in sf.UTAH_FAM.values()),
          "only the header left: withheld, each family's card counts its own rows, the ledger not touched")
    f = score([row("CLN", "12:00"), f"ens,{R20},,2026-12-20T18:11+00:00,9"])
    check(sites(f) == {"CLN"} and len(led()) == n2 and f["gone"] == {s: 1 for s in sf.UTAH_FAM.values()},
          "Jackson's row lost, an 'ens' row that proves nothing left: Jackson withheld, not invalidated")
    f = score([row("CLN", "12:00"), f"ens-JHRV,{R20},,,1"])
    check(sites(f) == {"CLN"} and len(led()) == n2 and f["gone"] == {s: 1 for s in sf.UTAH_FAM.values()},
          "Jackson's row has neither time and there is no bound: withheld, not invalidated")
    write(t / "nob.csv", f"run,latest_utc,pictures_utc\n{R20},,2026-12-20T12:08Z\n")
    f = score([row("CLN", "12:00"), f"ens-JHRV,{R20},,,1"])
    check(sites(f) == {"CLN", "JHRV"} and len(led()) == n2, "and with a bound in time: counted, the ledger not touched")
    check(any("only if that site's picture is shown" in x and "compare them only on" in x for x in card),
          "the card states the check and where the pooled and family rows can be compared")
print("utah_fam: all tests pass")
