#!/usr/bin/env python3
"""Opens every tab of the built web app in Chrome, and fails if one doesn't draw.   python3 pipeline/app_open.py SITE_DIR

app.yml runs it after the data is made and before anything is published, so a page that can't draw never replaces one that can.
A tab passes when its own heading is there and the "Loading the forecast" line is gone. It judges drawing, not the numbers or the maps' looks.
"""
import concurrent.futures as cf
import functools
import http.server
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading

TABS = {"today": 'id="next"', "outlook": "<h1", "colorado": "<h1", "utah": "<h1", "wyoming": "<h1", "questions": "<h1"}
CHROME = next((p for p in (os.environ.get("CHROME"), shutil.which("google-chrome"), shutil.which("chromium"), "/opt/pw-browsers/chromium") if p and os.path.exists(p)), None)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def wrong(html, mark):
    """What is wrong with a drawn tab, or None."""
    main = re.search(r"<main\b.*?</main>", html, re.S)
    if not main:
        return "no page came back"
    if "Loading the forecast" in main[0]:
        return "still loading: a script stopped or the data didn't load"
    return None if mark in main[0] else f"no {mark} in it"


def draw(url):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        r = subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--no-proxy-server", f"--user-data-dir={d}", "--virtual-time-budget=8000", "--dump-dom", url],
                           capture_output=True, text=True, timeout=90)
    return r.stdout


def check(site):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with cf.ThreadPoolExecutor(2) as pool:
            pages = pool.map(lambda t: draw(f"http://127.0.0.1:{srv.server_port}/index.html#{t}"), TABS)
            return {t: wrong(html, mark) for (t, mark), html in zip(TABS.items(), pages)}
    finally:
        srv.shutdown()


if __name__ == "__main__":
    if not CHROME:
        sys.exit("no Chrome found")
    bad = 0
    for tab, why in check(sys.argv[1]).items():
        print(f"{tab}: {why or 'draws'}")
        bad += bool(why)
    sys.exit(f"{bad} of {len(TABS)} tabs didn't draw" if bad else 0)
