#!/usr/bin/env python3
"""Tests for stake_cams.py: python3 pipeline/test_stake_cams.py (no network)."""
import contextlib
import datetime as dt
import io
import pathlib
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
from unittest import mock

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
        return live if "after.jpg" not in url else past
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


def test_jackson_is_asked_once_even_when_it_refuses():
    out, names, asked = look((JPG, NOW - MIN), None, "JHRV")
    assert asked == [sc.JACKSON] and names == ["JHRV-now.jpg"] and "taken Thu 3:41 MT" in out[1] and len(out) == 2, out
    assert "jacksonhole-raymer" in out[0] and "NOT KNOWN" in out[0] and "not Rendezvous Bowl" in out[0]
    asked = []

    def refuse(url):
        asked.append(url)
        raise urllib.error.HTTPError(url, 403, "Forbidden", None, None)
    out = sc.look("JHRV", NOW, "unused", refuse)
    assert asked == [sc.JACKSON] and "NO PICTURE" in out[1] and "403" in out[1], out


def test_the_script_name_is_plain():
    sent = []
    with mock.patch.object(urllib.request, "urlopen", side_effect=lambda r, timeout: sent.append(r) or (_ for _ in ()).throw(OSError("offline"))):
        sc.look("JHRV", NOW, "unused")
    assert len(sent) == 1 and sent[0].header_items() == [("User-agent", "stake-cam-script/1.0")], sent


def test_a_barred_resort_is_never_fetched():
    def never(url):
        raise AssertionError(url)
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        assert sc.main([*sc.OTHERS, "XXX"], NOW, never) == 0
    out = f.getvalue()
    assert "XXX: no stake cam known" in out and "Winter Park: never fetched; wiped noon or 4 pm, not settled" in out, out
    assert "http" not in out and "rm -r" not in out, out
    assert set(sc.CAMS) == {"CO070", "CLN", "JHRV"} and not set(sc.CAMS) & set(sc.OTHERS)


def test_the_steps_keep_the_limits():
    here = pathlib.Path(sc.__file__).parent
    s = (here / "SCAN-EARLY.md").read_text(encoding="utf-8")
    for x in ("timeout 60 python3 pipeline/stake_cams.py", "eyeball estimate", "experimental", "never a report", "`live/stakes.csv`", "at least 2\"", "Not read by 3:50: leave it out",
              "never fetch its cam", "never saved, committed or posted", "never moves the pick by itself",
              "never ask to connect", "One page load a run, no click on a cam, no picture saved", "over 30 minutes old", "Only the 24-hour side",
              "since it was last cleared (noon or 4 pm)", "Never rank stakes cleared at different times on the number alone"):
        assert x in s, x
    urls = [u for u in s.split("`") if "opensnow.com" in u]
    assert urls == ["https://opensnow.com/user/favorites/cams"], urls
    assert "no browser but the one page `SCAN-EARLY.md` names" in (here / "SCAN-NOTES.md").read_text(encoding="utf-8")
    assert "stake-shots/" in (here.parent / ".gitignore").read_text(encoding="utf-8").splitlines()


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
