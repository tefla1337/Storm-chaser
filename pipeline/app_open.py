#!/usr/bin/env python3
"""Opens every tab of the built web app in Chrome, and fails if one doesn't draw.   python3 pipeline/app_open.py SITE_DIR

app.yml runs it after the data is made and before anything is published, so a page that can't draw never replaces one that can.
A tab passes when it is the one marked as open, its heading is there, the "Loading the forecast" line is gone, and no script stopped on an error,
which also covers the charts and maps drawn after the page. It judges drawing, not the numbers or the maps' looks. Nothing outside the site is
loaded (web fonts, for one), so another company's slow server can't hold up a forecast. A Chrome that doesn't start gets one more try.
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

TABS = ["today", "days", "outlook", "colorado", "utah", "wyoming"]
CHROME = next((p for p in (os.environ.get("CHROME"), shutil.which("google-chrome"), shutil.which("chromium"), "/opt/pw-browsers/chromium") if p and os.path.exists(p)), None)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Server(http.server.ThreadingHTTPServer):
    def handle_error(self, *a):         # Chrome closing with a map still on its way
        pass


def wrong(html, log, tab):
    """What is wrong with a drawn tab, or None. html: the page as drawn; log: what Chrome wrote."""
    main = re.search(r"<main\b.*?</main>", html, re.S)
    if not main:
        return f"no page came back: {log.strip()[-300:]}"
    if "Loading the forecast" in main[0]:
        return f"still loading: a script stopped or the data didn't load. {' '.join(errors(log))}"
    if errors(log):
        return f"a script stopped: {errors(log)[0]}"
    if not re.search(rf'href="#{tab}" aria-current="page"', html):
        return "another tab opened in its place"
    return None if "<h1" in main[0] else "no heading in it"


def errors(log):
    return re.findall(r'"(Uncaught .*?)", source:', log, re.S)


def draw(url):
    """(the page as drawn, Chrome's log)"""
    for left in (1, 0):
        try:
            html, log = once(url)
        except subprocess.TimeoutExpired:
            html, log = "", "Chrome took over 60 s"
        if html.strip() or not left:
            return html, log


def once(url):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        r = subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--no-proxy-server", "--enable-logging=stderr",
                            "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1", f"--user-data-dir={d}", "--virtual-time-budget=8000", "--dump-dom", url],
                           capture_output=True, text=True, timeout=60)
    return r.stdout, r.stderr


def check(site):
    srv = Server(("127.0.0.1", 0), functools.partial(Quiet, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with cf.ThreadPoolExecutor(2) as pool:
            pages = pool.map(lambda t: draw(f"http://127.0.0.1:{srv.server_port}/index.html#{t}"), TABS)
            return {t: wrong(html, log, t) for t, (html, log) in zip(TABS, pages)}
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
