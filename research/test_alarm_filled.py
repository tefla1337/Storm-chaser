"""Invented forecasts: the fill gives back what was taken out, learns only from winters before, and the readings follow PLAN section 96."""
import alarm_filled as af
import surprise_alarm as sa

A, B = 0.8, 0.5


def world(a=A, b=B):
    """Every hour snows an inch; the dry pieces hold shares a and b of it."""
    have = {}
    for _, _, end in af.mornings():
        n = af.needs(end)
        k = n["down"][1]
        for piece, v in (("older to 00z", 6.0), ("older to 1 am", 6.0 + k), ("down", a * k), ("night", a * k + 4), ("left", 4 * b)):
            have[n[piece]] = dict.fromkeys(sa.SITES, v)
    return have


def test():
    ms = af.mornings()
    assert ms[0][1].isoformat() == "2020-12-04" and sa.WINTERS[0] == "2022-23"
    summer = next(e for w, d, e in ms if d.isoformat() == "2024-04-01")
    assert summer.hour == 11 and af.needs(summer)["down"][1] == 7 and af.needs(summer)["left"][0].hour == 7
    have = world()
    P = af.pieces(have)
    a, b = af.shares(P, af.SEASONS[:2])
    assert abs(a - A) < 1e-9 and abs(b - B) < 1e-9
    key = next((w, d) for w, d, e in ms if d.isoformat() == "2024-01-10")
    row = {key: {s: {"evening": 1.0, "runs": (A * 8 + 4 * B + 12) / 2, "gauge": None, "radar": None} for s in sa.SITES}}
    out = af.fill(row, have, {key[0]: (a, b)})
    assert abs(out[key]["Steamboat"]["runs"] - 12) < 1e-9 and row[key]["Steamboat"]["runs"] < 12, "whole again, and the old row untouched"
    row[key]["Steamboat"]["runs"] = None
    assert af.fill(row, have, {key[0]: (a, b)})[key]["Steamboat"]["runs"] is None
    x = {"evening": 0, "radar": None}
    assert af.hinted({"Steamboat": x | {"runs": 4.0, "gauge": None}, "Copper Mountain": x | {"runs": 3.9, "gauge": 0.34}, "Aspen Snowmass": x | {"runs": 6.6, "gauge": 0.5}}) == ["Steamboat"]
    assert [af.verdict(*v) for v in ((9, 3, 2), (9, 3, 3), (10, 3, 0), (3, 1, 0), (4, 1, 0), (0, 0, 0), (5, 2, 2))] == [
        "Points at more", "Points at more, but no better than a lower line", "No help", "A little", "No help", "No help", "A little, but no better than a lower line"]


if __name__ == "__main__":
    test()
    print("ok")
