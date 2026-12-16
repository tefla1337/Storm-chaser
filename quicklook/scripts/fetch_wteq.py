#!/usr/bin/env python3
"""Quick look, Part A: daily WTEQ (snow pillow) for the obs.json SNOTEL stations, six seasons, from AWDB
(same endpoint and settings as pipeline/backtest_fetch.py uses for PREC). Writes wteq_daily.csv and
stations.csv. Usage: fetch_wteq.py <obs.json> <out_dir>"""
import csv, json, sys, time, urllib.parse, urllib.request, pathlib
AWDB = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1"
UA = "storm-chaser-quicklook/0.1"
def get(path, params):
    url = f"{AWDB}/{path}?" + urllib.parse.urlencode(params, safe=",:")
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except Exception as e:
            print("retry", i, e, flush=True); time.sleep(60 if "403" in str(e) else 10)
    raise SystemExit("AWDB failed: " + url)
cfg = json.load(open(sys.argv[1])); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
trip = [st["triplet"] for s in cfg["sites"] for st in s["stations"]]
site_of = {st["triplet"]: s["code"] for s in cfg["sites"] for st in s["stations"]}
meta = get("stations", {"stationTriplets": ",".join(trip), "returnForecastPointMetadata": "false",
                        "returnReservoirMetadata": "false", "returnStationElements": "false"})
with open(out / "stations.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["triplet", "site", "name", "lat", "lon", "elev_ft", "begin_date"])
    for m in meta:
        w.writerow([m["stationTriplet"], site_of[m["stationTriplet"]], m["name"], m["latitude"], m["longitude"], m["elevation"], m["beginDate"][:10]])
rows = []
for y in range(2020, 2026):
    time.sleep(10)
    d = get("data", {"stationTriplets": ",".join(trip), "elements": "WTEQ", "duration": "DAILY", "periodRef": "END",
                     "returnFlags": "false", "beginDate": f"{y}-10-25", "endDate": f"{y + 1}-05-02"})
    n0 = len(rows)
    rows += [(st["stationTriplet"], v["date"][:10], "" if v.get("value") is None else v["value"])
             for st in d for e in st.get("data", []) for v in e.get("values", [])]
    print(y, len(rows) - n0, "station-days", flush=True)
rows.sort()
with open(out / "wteq_daily.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["triplet", "date", "wteq"]); w.writerows(rows)
