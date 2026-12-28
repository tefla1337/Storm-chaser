"""Which report mornings are forecast to have an east wind over Colorado, for the card "East wind: half of the ensembles' number at Winter Park" (playbook/model-trust.md). fetch_flow.py prints the line on latest/trend.md.

As in the test behind the card (research/PLAN.md section 76, part 5; research/colorado_wind.py): the American ensemble at 700 mb over Steamboat (code STORM), a wind averaged as a vector over the report's 24 hours (12Z to 12Z), which
blows from 350 degrees round through east to 180. The average of all members' winds (NOAA's geavg) decides. The unperturbed control member's, which the first test used and which changes sides from run to run, is only a reason to lean low.
Steps are 6 hours apart and count by the time they span, so the two ends count half. No network, writes nothing. Tests: test_east_wind.py.
"""
import datetime as dt
import math

MODEL, SITE = "ncep_gefs05", "STORM"
WEST = 180, 350                      # degrees the wind blows from on the west side; the rest is the east side
MORNINGS, CUT_FROM = range(2, 9), 3  # report mornings after the run's date on the line, and the first the card cuts


def mean(directions, speeds):
    """[degrees, knots] of the average of several winds, as vectors; None where any has no value."""
    if not directions or len(directions) != len(speeds) or None in (*directions, *speeds):
        return None
    u, v = (sum(s * f(math.radians(d)) for d, s in zip(directions, speeds)) / len(speeds) for f in (math.sin, math.cos))
    return [round(math.degrees(math.atan2(u, v)) % 360, 1), round(math.hypot(u, v), 1)]


def wind(steps, morning, which):
    """(degrees it blows from, knots) over the 24 hours to 12Z of `morning`, or None unless all five steps hold that wind."""
    end = dt.datetime.combine(morning, dt.time(12))
    at = {s["valid"]: s.get(which) for s in steps}
    got = [at.get(f"{end - dt.timedelta(hours=h):%Y-%m-%dT%H:%MZ}") for h in (24, 18, 12, 6, 0)]
    if not all(got):
        return None
    u, v = (sum(w * kt * f(math.radians(d)) for w, (d, kt) in zip((.125, .25, .25, .25, .125), got)) for f in (math.sin, math.cos))
    return math.degrees(math.atan2(u, v)) % 360, math.hypot(u, v)


def east(degrees):
    return not WEST[0] <= degrees < WEST[1]


def line(run, compass):
    """The line for trend.md from the newest run of MODEL (None: there is none). compass: degrees to a name."""
    head = "**Colorado's east wind** (American ensemble's average, 700 mb over Steamboat, each report's 24 hours): "
    if not run:
        return head + "not known, no run."
    day, steps = dt.datetime.strptime(run["run"], "%Y%m%d%H").date(), run["sites"].get(SITE, {}).get("steps", [])
    all_, one, gone, days = [], [], [], [day + dt.timedelta(days=k) for k in MORNINGS]
    name = lambda m: f"{m:%a} {m.month}/{m.day}"  # noqa: E731
    for m in days:
        average, control = (wind(steps, m, w) for w in ("mean", "control"))
        if average is None:
            gone.append(name(m))
        elif east(average[0]):
            all_.append(f"{name(m)} ({compass(average[0])} {average[1]:.0f} kt{'' if (m - day).days >= CUT_FROM else '; two days out: lean low, no cut'})")
        elif control and east(control[0]):
            one.append(f"{name(m)} ({compass(control[0])} {control[1]:.0f} kt; average {compass(average[0])})")
    if len(gone) == len(days):
        return head + f"not known, the {run['run'][8:]}z run has no such wind saved."
    return (head + (f"**EAST for the report of {', '.join(all_)}**: the card \"East wind: half of the ensembles' number at Winter Park\"" if all_ else "none")
            + (f"; in the control run but not in the average for {', '.join(one)}: lean low, no cut" if one else "") + (f"; not known: {', '.join(gone)}" if gone else "")
            + f" ({run['run'][8:]}z run, reports {name(days[0])} to {name(days[-1])}).")
