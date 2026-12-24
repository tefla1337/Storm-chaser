#!/usr/bin/env python3
"""Tests for stake_cams.py: python3 pipeline/test_stake_cams.py (no network)."""
import contextlib
import datetime as dt
import io
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import stake_cams as sc  # noqa: E402

NOW = dt.datetime(2026, 12, 24, 10, 42, tzinfo=dt.timezone.utc)      # 3:42 am MT
MIN = dt.timedelta(minutes=1)
JPG = b"\xff\xd8 a picture"


def look(live, past, code="CO070"):
    d = tempfile.mkdtemp()
    asked = []

    def get(url):
        asked.append(url)
        return live if url.endswith("last.jpg") else past
    out = sc.look(code, NOW, d, get)
    names = sorted(p.name for p in pathlib.Path(d).iterdir())
    shutil.rmtree(d)
    return out, names, asked


def test_both_pictures_with_their_age():
    out, names, asked = look((JPG, NOW - 4 * MIN), (JPG, NOW - sc.BACK + 2 * MIN))
    assert names == ["CO070-earlier.jpg", "CO070-now.jpg"] and "taken Thu 3:38 MT, 4 min ago" in out[1] and "taken Wed 22:14 MT" in out[2], out
    assert "h=22.2&tz=America%2FDenver" in asked[1] and "YESTERDAY" in out[0]


def test_a_stale_undated_or_broken_picture_is_refused():
    for live in ((JPG, NOW - 21 * MIN), (JPG, None), (b"<html>", NOW)):
        out, names, _ = look(live, (JPG, NOW - sc.BACK))
        assert "NO PICTURE" in out[1] and "no reading" in out[1] and names == ["CO070-earlier.jpg"], out


def test_the_current_picture_sent_for_an_old_one_is_refused():
    out, names, _ = look((JPG, NOW), (JPG, NOW))
    assert "earlier: NO PICTURE" in out[2] and names == ["CO070-now.jpg"], out


def test_a_barred_resort_is_a_link_and_is_never_fetched():
    def never(url):
        raise AssertionError(url)
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        assert sc.main([*sc.LINKS, "XXX"], NOW, never) == 0
    assert set(sc.CAMS) == {"CO070", "CLN"} and not set(sc.CAMS) & set(sc.LINKS)
    assert "Look yourself: [Winter Park stake](https://www.winterparkresort.com/" in f.getvalue() and "XXX: no stake cam known" in f.getvalue() and "rm -r" not in f.getvalue()


def test_the_steps_keep_the_limits():
    s = (pathlib.Path(sc.__file__).parent / "SCAN-EARLY.md").read_text(encoding="utf-8")
    for x in ("pipeline/stake_cams.py", "eyeball estimate", "experimental", "never a report", "`live/stakes.csv`", "at least 2\"", "Look yourself:"):
        assert x in s, x


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
