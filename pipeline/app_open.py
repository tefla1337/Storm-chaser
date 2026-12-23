#!/usr/bin/env python3
"""Opens every tab of the built web app in Chrome, and fails if one doesn't draw.   python3 pipeline/app_open.py SITE_DIR [--no-signal]

app.yml runs it after the data is made and before anything is published, so a page that can't draw never replaces one that can.
A tab passes when it is the one marked as open, its heading is there, the "Loading the forecast" line is gone, and no script stopped on an error,
which also covers the charts and maps drawn after the page. It judges drawing, not the numbers or the maps' looks. Nothing outside the site is
loaded, so another company's slow server can't hold up a forecast. A Chrome that doesn't start gets one more try.
--no-signal instead opens the site once, lets it save its copy (app/sw.js), stops answering, and opens every tab again from that copy. app.yml runs it on
pull requests only: a phone copy that stopped working must not hold back a forecast.
"""
import concurrent.futures as cf
import functools
import http.server
import json
import os
import queue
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


DRIVER = """<!DOCTYPE html><iframe id=f style="width:400px;height:900px"></iframe><script>
const f = document.getElementById("f"), rest = (ms) => new Promise((ok) => setTimeout(ok, ms)), out = {};
const until = async (test, s) => { for (let i = 0; i < s * 5; i++) { if (await test().catch(() => 0)) return true; await rest(200); } };
const text = () => [...f.contentDocument.querySelectorAll("#main *")].filter((e) => !e.children.length && /didn't load|Not saved/.test(e.textContent)).map((e) => e.textContent.trim());
const done = async () => { for (const n of await caches.keys()) if (await caches.match("done", { cacheName: n })) return true; };
(async () => {
  const live = {}, open = async (tab) => {
    f.src = "about:blank"; await rest(200); f.src = "./#" + tab;
    const d = () => f.contentDocument, on = await until(async () => d().querySelector("#main h1") && d().querySelector(`a[href="#${tab}"][aria-current]`), 15);
    await rest(1500);
    return on;
  };
  for (const tab of TABS) { await open(tab); live[tab] = text(); } // a feed that is down today says so with a signal too
  f.src = "./";
  if (!(await until(done, 30))) out.today = "the copy was never finished";
  else {
    await fetch("driver-down");
    for (const tab of TABS) {
      const on = await open(tab), d = () => f.contentDocument, lost = text().filter((x) => !live[tab].includes(x));
      out[tab] = !on ? "didn't open" : !d().documentElement.dataset.set ? "not the saved copy" : d().querySelector("#stale").hidden ? "doesn't say it is saved"
        : live[tab].some((x) => /map didn't load/.test(x)) ? "a map doesn't draw with a signal either" : lost.length ? lost.join("; ") : null;
    }
  }
  await fetch("driver-report", { method: "POST", body: JSON.stringify(out) });
})();
</script>"""


def no_signal(site, wait=100):
    """{tab: what is wrong with it when opened from the phone's saved copy, or None}"""
    got, down = queue.Queue(), threading.Event()

    class Phone(Quiet):
        def do_GET(self):
            if self.path == "/driver.html":
                body = DRIVER.replace("of TABS", f"of {json.dumps(TABS)}").encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                return self.wfile.write(body)
            if self.path == "/driver-down":
                down.set()
                return self.send_error(404)
            if down.is_set():
                self.close_connection = True        # no answer at all
                return None
            return super().do_GET()

        def do_POST(self):
            got.put(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.send_error(404)

    srv = Server(("127.0.0.1", 0), functools.partial(Phone, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        chrome = subprocess.Popen([CHROME, "--headless", "--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-proxy-server",  # the maps need WebGL
                                   "--remote-debugging-port=0", f"--user-data-dir={d}",
                                   "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1", f"http://127.0.0.1:{srv.server_port}/driver.html"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            out = got.get(timeout=wait)
        except queue.Empty:
            out = {}
        finally:
            chrome.kill()
            chrome.wait()
            srv.shutdown()
    return {t: out.get(t, "no answer") for t in TABS}


if __name__ == "__main__":
    if not CHROME:
        sys.exit("no Chrome found")
    bad = 0
    for tab, why in (no_signal if "--no-signal" in sys.argv else check)(sys.argv[1]).items():
        print(f"{tab}: {why or 'draws'}")
        bad += bool(why)
    sys.exit(f"{bad} of {len(TABS)} tabs didn't draw" if bad else 0)
