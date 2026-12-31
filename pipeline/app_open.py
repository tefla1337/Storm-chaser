#!/usr/bin/env python3
"""Opens every tab of the built web app in Chrome, and fails if one doesn't draw.   python3 pipeline/app_open.py SITE_DIR [PAGE] [--no-signal | --maps | --phone]

app.yml runs it after the data is made and before anything is published, so a page that can't draw never replaces one that can.
A tab passes when it is the one marked as open, its heading is there, the "Loading the forecast" line is gone, and no script stopped on an error,
which also covers the charts and maps drawn after the page. It judges drawing, not the numbers or the maps' looks. Nothing outside the site is
loaded, so another company's slow server can't hold up a forecast. A Chrome that doesn't start gets one more try.
--no-signal instead opens the site once, lets it save its copy (app/sw.js), stops answering, and opens every tab again from that copy. app.yml runs it on
pull requests only: a phone copy that stopped working must not hold back a forecast.
--maps taps through every map: each layer, area and snow ratio, and each model with its newest and oldest run kept, and one that ends at day 6. A map passes when the page says it
finished drawing, it isn't one flat color, and the graphics card reported no error. A slow computer gets the time it needs as long as maps keep coming; one that stops is named. Then it opens each storm map the state tabs link to (maps/). The first check can't see maps, because Chrome there has no WebGL. On a pull request a map that
doesn't draw fails the check; when publishing, the page still goes out and the job ends red.
--phone opens every page at three phone widths and fails on what a reader would trip over: a page that slides sideways, words that run off the side or are cut there, and words printed
over words. It opens each story card and each picture a page can switch to. Part of a table or a row of buttons that is meant to slide is left alone, and so are the words on maps, which
no page can measure. On a pull request it fails the check; when publishing, it runs beside the deploy (`check-phone`), because a word out of place must not hold back a forecast. It doesn't see words cut short with "…" on purpose, or hidden under a box that has no words.
PAGE is the file to open, index.html unless named. A page of the new app (v2/, laid in by app_v2.py) is known by its own scripts and gets that app's addresses: every page, each storm
in the forecast and, with --maps, each mountain's 3D map.
"""
import concurrent.futures as cf
import functools
import http.server
import json
import os
import pathlib
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

TABS = ["today", "days", "outlook", "colorado", "utah", "wyoming"]
AT = "index.html"
V2_MAPS = ["home", "long", "x-maps", "x-ai", "x-snowmap"]      # one page of every kind of map
V2 = [*V2_MAPS, "chase", "trip", "mountains", "explore", "back", "x-compare", "x-snow", "x-members", "x-days", "x-short", "x-talk", "alta", "jackson", "steamboat", "winter-park", "copper", "a-basin", "highlands",
      "how", "how-forecast", "how-models", "how-grading", "how-tests", "how-maps", "how-ski", "how-machine", "how-others", "how-words"]
NEEDS_SIGNAL = {"x-compare"}               # older runs aren't in the saved copy, and the page says so
UNDER = {"trip": "home"}                   # pages without a place of their own in a menu, and the one they are marked under
NO_MAP = ["days"]                          # opened by --maps for its links alone
MAPS_3D = []                               # the new app's 3D maps: a page each, with the storm maps' own page inside
LONGEST, QUIET, AGAIN = 270, 45, 100     # seconds for --maps: in all (app.yml stops it at 300), without a word from the page, and left for a second try to be worth it
GO = "go"       # the GO-day page: in no menu, and one morning's file must not hold back everybody's forecast, so when it doesn't draw this only warns
CHROME = next((p for p in (os.environ.get("CHROME"), shutil.which("google-chrome"), shutil.which("chromium"), "/opt/pw-browsers/chromium") if p and os.path.exists(p)), None)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Server(http.server.ThreadingHTTPServer):
    def handle_error(self, *a):         # Chrome closing with a map still on its way
        pass


def choose(site, page):
    """Sets which page is opened and at which addresses."""
    global AT, TABS, MAPS_3D
    AT, site = page, pathlib.Path(site)
    if "v2-pages.js" in (site / page).read_text(encoding="utf-8"):
        storms = json.loads((site / "data" / "app.json").read_text(encoding="utf-8")).get("storms", [])
        TABS = V2 + [f"storm-{s['first'][5:]}" for s in storms]
        MAPS_3D = [f"map-{t}" for t in ("alta", "jackson", "steamboat", "winter-park", "copper", "a-basin", "highlands")] if (site / "maps" / "stage.html").exists() else []


def wrong(html, log, tab):
    """What is wrong with a drawn tab, or None. html: the page as drawn; log: what Chrome wrote."""
    main = re.search(r"<main\b.*?</main>", html, re.S)
    if not main:
        return f"no page came back: {log.strip()[-300:]}"
    if "Loading the forecast" in main[0]:
        return f"still loading: a script stopped or the data didn't load. {' '.join(errors(log))}"
    if errors(log):
        return f"a script stopped: {errors(log)[0]}"
    if tab == GO:
        return None if 'class="band goday' in main[0] else "the page didn't draw"
    if not re.search(rf'href="#{UNDER.get(tab, tab)}" aria-current="page"', html):
        return "another tab opened in its place"
    return None if re.search('<h1|aria-level="1"', main[0]) else "no heading in it"


def errors(log):
    return re.findall(r'"(Uncaught .*?)", source:', log, re.S)


def stood_in(log):
    """Why the new app fell back to its plain Home (home() in v2/pages.js), or None"""
    return next(iter(re.findall(r'"story\.js:\s*(.*?)", source:', log, re.S)), None)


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
        with cf.ThreadPoolExecutor(min(4, os.cpu_count() or 2)) as pool:
            pages = pool.map(lambda t: draw(f"http://127.0.0.1:{srv.server_port}/{AT}#{t}"), [*TABS, GO])
            out = {}
            for t, (html, log) in zip([*TABS, GO], pages):
                out[t] = wrong(html, log, t)
                if said := stood_in(log):      # the forecast is up either way, so this only warns
                    print(f"::warning::{t}: the plain Home stands in for the new one: {said}")
            return out
    finally:
        srv.shutdown()


# A page that holds the site in a frame and taps through it: PAGE, then NO_SIGNAL or MAPS.
PAGE = """<!DOCTYPE html><iframe id=f style="width:400px;height:900px"></iframe><script>
const TABS = %s, AT = "%s", NO_MAP = %s, MAPS_3D = %s, UNDER = %s, f = document.getElementById("f"), rest = (ms) => new Promise((ok) => setTimeout(ok, ms)), out = {};
const until = async (test, s) => { for (let i = 0; i < s * 5; i++) { if (await test().catch(() => 0)) return true; await rest(200); } };
const report = () => fetch("driver-report", { method: "POST", body: JSON.stringify(out) });
const note = (at) => fetch("driver-note", { method: "POST", body: JSON.stringify({ ...out, at }) }).catch(() => 0); // where it is, so a run cut short can say so
%s
</script>"""

NO_SIGNAL = """const text = () => [...f.contentDocument.querySelectorAll("#main *")].filter((e) => !e.children.length && /didn't load|Not saved/.test(e.textContent)).map((e) => e.textContent.trim());
const done = async () => { for (const n of await caches.keys()) if (await caches.match("done", { cacheName: n })) return true; };
const count = async () => { let n = 0; for (const k of await caches.keys()) n += (await (await caches.open(k)).keys()).length; return n; };
const settled = async () => { for (let i = 0, had = 0; i < 10; i++) { const n = await count(); if (n === had) return; had = n; await rest(1500); } }; // the pictures and maps that come after "done"
(async () => {
  const live = {}, open = async (tab) => {
    f.src = "about:blank"; await rest(200); f.src = AT + "#" + tab;
    const d = () => f.contentDocument, on = await until(async () => d().querySelector("#main :is(h1, [aria-level='1'])") && d().querySelector(`a[href="#${UNDER[tab] || tab}"][aria-current]`), 15);
    await rest(1500);
    return on;
  };
  for (const tab of TABS) { await open(tab); live[tab] = text(); } // a feed that is down today says so with a signal too
  f.src = AT;
  if (!(await until(done, 30))) out.today = "the copy was never finished";
  else {
    await settled();
    await fetch("driver-down");
    for (const tab of TABS) {
      const on = await open(tab), d = () => f.contentDocument, lost = text().filter((x) => !live[tab].includes(x));
      out[tab] = !on ? "didn't open" : !d().documentElement.dataset.set ? "not the saved copy" : d().querySelector("#stale").hidden ? "doesn't say it is saved"
        : live[tab].some((x) => /map didn't load/.test(x)) ? "a map doesn't draw with a signal either" : lost.length ? lost.join("; ") : null;
    }
  }
  await report();
})();"""

MAPS = """(async () => {
  const d = () => f.contentDocument, shown = (e) => e.offsetParent, links = new Set(MAPS_3D.map((x) => AT + "#" + x));
  const colors = (cv) => {
    const c = Object.assign(document.createElement("canvas"), { width: 64, height: 64 }).getContext("2d");
    c.drawImage(cv, 0, 0, 64, 64);
    return new Set(new Uint32Array(c.getImageData(0, 0, 64, 64).data.buffer)).size;
  };
  for (const tab of TABS) {
    note(`opening ${tab}`);
    f.src = "about:blank"; await rest(200); f.src = AT + "#" + tab;
    if (!(await until(async () => d().querySelector("#main :is(h1, [aria-level='1'])") && d().querySelector(`a[href="#${UNDER[tab] || tab}"][aria-current]`), 15))) { out[tab] = "didn't open"; continue; }
    await rest(300);
    const bad = [], maps = [...d().querySelectorAll("#main .map canvas")];
    for (const cv of maps) {
      const box = cv.closest(".map"), all = box.closest("#snow") || box.parentElement, on = (q) => [...all.querySelectorAll(q)].filter(shown);
      const judge = async (name) => {
        note(`${tab}, ${name}`);
        const says = () => box.querySelector(".when").textContent, gone = () => /didn't load/.test(says());
        stuck = !(await until(async () => cv.dataset.drawn || gone(), 15));
        const err = f.contentWindow.eval("typeof gpu === 'undefined' || !gpu ? 0 : gpu.gl.getError()");
        const why = gone() ? "didn't load" : !cv.dataset.drawn ? "never finished" : err ? `graphics error ${err}` : colors(cv) < 12 ? "is blank" : "";
        if (why) bad.push(`${name} ${why}`);
        out.count = (out.count || 0) + 1;
      };
      const tap = async (b, name) => { if (stuck) return; delete cv.dataset.drawn; box.querySelector(".when").textContent = ""; const what = name + b.textContent.trim(); note(`${tab}, ${what}`); b.click(); await judge(what); };
      let stuck = false; // after a map that never finishes, the rest of its set is skipped, so the report still arrives
      await judge("first map");
      for (const l of on("[data-layer]").length ? on("[data-layer]") : [null]) {
        const name = l ? `${l.textContent.trim()}, ` : "snow, ";
        if (l) await tap(l, "");
        for (const kind of ["ratio", "view", "a"]) for (const b of on(`[data-${kind}]`)) await tap(b, name);
        for (const m of on("[data-model]").length ? on("[data-model]") : [null]) {
          if (m) await tap(m, name);
          const runs = on("[data-run]"), by = m ? `${name}${m.textContent.trim()}, run ` : `${name}run `;
          if (runs.length > 1) for (const r of new Set([runs.at(-1), runs.find((b) => /6 days/.test(b.textContent)) || runs[0], runs[0]])) await tap(on("[data-run]")[runs.indexOf(r)], by);
        }
      }
      const zoom = all.querySelector("#zoom");
      if (zoom) { await tap(zoom, "snow, "); await tap(zoom, "snow, "); }
    }
    const drawn = async (cv, name) => {
      note(`${tab}, ${name}`);
      const drew = await until(async () => cv.dataset.drawn, 15), err = f.contentWindow.eval("typeof gpu === 'undefined' || !gpu ? 0 : gpu.gl.getError()");
      const why = !drew ? "never finished" : err ? `graphics error ${err}` : colors(cv) < 12 ? "is blank" : "";
      if (why) bad.push(`${name} ${why}`);
      out.count = (out.count || 0) + 1;
    };
    const told = [...d().querySelectorAll("#main .x-frame canvas")].filter(shown), cards = [...d().querySelectorAll("#main .x-card")]; // the map a page's words move: as it opens, then at the end of its bar
    for (const cv of told) for (const name of ["first map", "last hour"]) {
      const bar = cv.closest(".x-stick").querySelector("input[type=range]");
      if (name === "last hour") { delete cv.dataset.drawn; bar.value = bar.max; bar.dispatchEvent(new f.contentWindow.Event("input", { bubbles: true })); }
      await drawn(cv, name);
    }
    // Home's cards: each one opened, and every map it shows, where its stretch ends. A card about where the models part shows one map for each, once both files and lows.json are of one run
    const run = (x) => fetch(`data/${x}.json`).then((r) => (r.ok ? r.json() : {})).then((x) => x.run).catch(() => 0);
    const runs = cards.length ? await Promise.all(["lows", "flow-euro1-height", "flow-amer1-height"].map(run)) : [], two = runs[0] && runs.every((r) => r === runs[0]);
    for (const [n, card] of cards.entries()) {
      const name = `card ${n + 1}`, both = () => [...d().querySelectorAll("#main .x-duo canvas")].filter(shown);
      note(`${tab}, ${name}`);
      card.querySelector(".x-tab").click();
      if (!(await until(async () => card.matches(".open") && d().querySelectorAll("#main .x-card.open").length === 1, 5))) { bad.push(`${name} doesn't open`); continue; }
      const pair = two && f.contentWindow.eval(`!!(DECK[${n}].main.pair && D.lows)`);
      if (pair && !(await until(async () => both().length === 2, 15))) { bad.push(`${name} doesn't show both models' maps`); continue; }
      f.contentWindow.eval("stopClock()");
      const seen = [...d().querySelectorAll("#main .x-frame canvas")].filter(shown);
      if (!seen.length) bad.push(`${name} has no map beside it`);
      seen.forEach((cv) => delete cv.dataset.drawn);
      f.contentWindow.eval(`setClock(DECK[${n}].main.to || CLOCK.t, "part")`);
      for (const cv of seen) await drawn(cv, `${name}${cv.dataset.n ? `, ${cv.dataset.n}` : ""}`);
    }
    out[tab] = bad.length ? bad.join("; ") : maps.length + told.length || NO_MAP.includes(tab) ? null : "no map on it";
    for (const b of d().querySelectorAll("[data-site]")) { b.click(); d().querySelectorAll('a[href^="maps/"]').forEach((a) => links.add(a.getAttribute("href"))); }
  }
  const bad = [];
  for (const link of links) {
    note(link);
    f.src = "about:blank"; await rest(200); f.src = link;
    const map = () => (link.startsWith(AT) ? d().querySelector("iframe").contentWindow : f.contentWindow), key = () => new URLSearchParams(map().location.search).get("m").split(":")[0];
    if (!(await until(async () => map().document.querySelector(`canvas[data-drawn="${key()}"]`), 15))) bad.push(`${link} never finished`);
    out.count++;
    if (bad.length > 1) break;
  }
  out["storm maps"] = bad.length ? bad.join("; ") : links.size ? null : "no link to them";
  await report();
})();"""


# What a phone shows: how each page fits at three widths. Four pages are open at a time.
PHONES = [390, 360, 320]
PHONE = """const SIZES = %s;
/* every run of words a reader can see, as boxes on the page: cut to what the boxes around it let through */
const words = (d, W) => {
  const w = d.defaultView, out = [], off = [], look = d.createTreeWalker(d.body, 4);
  for (let n; (n = look.nextNode()); ) {
    const e = n.parentElement;
    if (!/[\\p{L}\\d]/u.test(n.data) || e.closest("script, style, option, noscript, iframe") || !e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    let clip = [-1e9, -1e9, 1e9, 1e9], slides = false, pinned = null, dots = false;
    for (let q = e; q && q !== d.body; q = q.parentElement) {
      const c = w.getComputedStyle(q), b = q.getBoundingClientRect(), free = (x) => /auto|scroll/.test(x);
      if (!pinned && /fixed|sticky/.test(c.position)) pinned = q;
      if (c.clip !== "auto" && c.position === "absolute") clip = [0, 0, 0, 0]; // words for a screen reader alone
      if (c.textOverflow === "ellipsis") dots = true;
      if (c.overflowX !== "visible" || c.overflowY !== "visible") {
        if (free(c.overflowX) && q.scrollWidth > q.clientWidth + 1) slides = true;
        clip = [Math.max(clip[0], b.left), Math.max(clip[1], b.top), Math.min(clip[2], b.right), Math.min(clip[3], b.bottom)];
      }
    }
    const r = d.createRange(), said = n.data.trim().replace(/\\s+/g, " ").slice(0, 28);
    const mark = /["']$/.test(said) ? parseFloat(w.getComputedStyle(e).fontSize) * .3 : 0; // an inch mark hangs high: words may tuck in under it
    r.selectNodeContents(n);
    for (const k of r.getClientRects()) {
      if (k.width < 2 || k.height < 4) continue;
      const in_ = k.height * .26, box = [Math.max(k.left, clip[0]), Math.max(k.top + in_, clip[1]), Math.min(k.right - mark, clip[2]), Math.min(k.bottom - in_, clip[3])]; // the letters, without the air above and below them
      if (box[3] - box[1] < 1) continue; // folded away
      if (!slides && !dots && (k.right > W + 1.5 || k.left < -1.5 || (box[2] - box[0] > 1 && (k.right > clip[2] + 2.5 || k.left < clip[0] - 2.5)))) off.push(said);
      if (box[2] - box[0] > 1) out.push({ said, box, n, e, pinned });
    }
  }
  return [out, off];
};
const fit = (d, W) => {
  const [all, off] = words(d, W), bad = [], slide = d.documentElement.scrollWidth - W, over = new Set();
  if (slide > 1) bad.push(`slides sideways by ${slide}`);
  if (off.length) bad.push(`cut off at the side: ${[...new Set(off)].slice(0, 4).join(" / ")}`);
  all.sort((a, b) => a.box[1] - b.box[1]);
  all.forEach((a, i) => {
    for (let j = i + 1; j < all.length && all[j].box[1] < a.box[3]; j++) {
      const b = all[j];
      if (a.n === b.n || a.pinned !== b.pinned) continue; // a bar that stays put passes over the page
      const num = /^[.+\\u2212-]?\\d/, row = a.e !== b.e && a.e.parentElement === b.e.parentElement && num.test(a.said) && num.test(b.said); // numbers side by side under a scale read as one before they overlap
      if (Math.min(a.box[2], b.box[2]) - Math.max(a.box[0], b.box[0]) > (row ? -1 : 2.5) && Math.min(a.box[3], b.box[3]) - Math.max(a.box[1], b.box[1]) > 2) over.add(`"${a.said}" on "${b.said}"`);
    }
  });
  if (over.size) bad.push(`words over words: ${[...over].slice(0, 4).join(", ")}${over.size > 4 ? ` and ${over.size - 4} more` : ""}`);
  return bad.join("; ");
};
(async () => {
  f.remove();
  const jobs = SIZES.flatMap((W) => TABS.map((tab) => [W, tab]));
  await Promise.all([1, 2, 3, 4].map(async () => {
    const f = document.body.appendChild(document.createElement("iframe")), d = () => f.contentDocument;
    f.style.cssText = "border:0;height:780px";
    for (let job; (job = jobs.shift()); ) {
      const [W, tab] = job, bad = [], see = async (what) => {
        let why = fit(d(), W);
        if (why) { await rest(3000); why = fit(d(), W); } // a picture still putting its names in place: only what stays counts
        out.count = (out.count || 0) + 1;
        if (why) bad.push(`${what}${why}`);
      };
      note(`${tab} at ${W}`);
      f.style.width = `${W}px`;
      f.src = "about:blank"; await rest(100); f.src = AT + "#" + tab;
      if (!(await until(async () => d().querySelector("#main :is(h1, [aria-level='1'])") && d().querySelector(`a[href="#${UNDER[tab] || tab}"][aria-current]`), 15))) bad.push("didn't open");
      else {
        await d().fonts.ready;
        await rest(1200);
        await see("");
        for (const q of [".x-card .x-tab", ".turns button"]) for (const n of [...d().querySelectorAll(`#main ${q}`)].keys()) {
          const b = d().querySelectorAll(`#main ${q}`)[n];
          if (!b?.offsetParent) continue;
          b.click();
          await rest(1200);
          await see(`${b.textContent.trim().replace(/\\s+/g, " ").slice(0, 24)}: `);
        }
      }
      (out[tab] ||= []).push(...new Set(bad.map((x) => `at ${W}, ${x}`)));
    }
    f.remove();
  }));
  await report();
})();""" % json.dumps(PHONES)
# a phone's finger, not a mouse: some of the page's rules ask
FINGER = ["--hide-scrollbars", "--blink-settings=primaryPointerType=2,availablePointerTypes=2,primaryHoverType=1,availableHoverTypes=1"]


def drive(site, script, wait, quiet=None, tabs=None, flags=()):
    """What the page made of PAGE and script reports, or {}. A GET of /driver-down makes the server stop answering.
    Cut short after `wait` seconds, or `quiet` seconds without a word from the page, it returns the last note, whose `at` says where the page was."""
    got, down, last, end = queue.Queue(), threading.Event(), {}, time.monotonic() + wait

    class Phone(Quiet):
        def do_GET(self):
            if self.path == "/driver.html":
                body = (PAGE % (json.dumps(tabs or TABS), "./" if AT == "index.html" else AT, json.dumps(NO_MAP), json.dumps(MAPS_3D), json.dumps(UNDER), script)).encode()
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
            got.put((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
            self.send_error(404)

    srv = Server(("127.0.0.1", 0), functools.partial(Phone, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        chrome = subprocess.Popen([CHROME, "--headless", "--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-proxy-server",  # the maps need WebGL
                                   "--remote-debugging-port=0", f"--user-data-dir={d}", *flags,
                                   "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1", f"http://127.0.0.1:{srv.server_port}/driver.html"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            while True:
                path, said = got.get(timeout=max(.1, min(end - time.monotonic(), quiet or wait)))
                if path == "/driver-report":
                    return said
                last = said
        except queue.Empty:
            return last
        finally:
            chrome.kill()
            chrome.wait()
            srv.shutdown()


def no_signal(site):
    """{tab: what is wrong with it when opened from the phone's saved copy, or None}"""
    tabs = [t for t in TABS if t not in NEEDS_SIGNAL]
    out = drive(site, NO_SIGNAL, 100 if len(tabs) < 10 else 200, tabs=tabs)
    return {t: out.get(t, "no answer") for t in tabs}


def maps(site):
    """{tab: which of its maps don't draw, or None}"""
    start, among = time.monotonic(), V2_MAPS if TABS[0] == V2[0] else TABS
    spent = lambda: time.monotonic() - start  # noqa: E731
    where = lambda out: f"at {out['at']}" if "at" in out else "before the first map"  # noqa: E731
    out, first = drive(site, MAPS, LONGEST, QUIET, among), {}
    if (not out or "at" in out) and LONGEST - spent() >= AGAIN:      # a Chrome that doesn't start, or stops on the way, gets one more try
        print(f"First try stopped {where(out)}, after {spent():.0f} s")
        first, out = out, drive(site, MAPS, LONGEST - spent(), QUIET, among)
    print(f"{out.get('count', 0)} maps tried in {spent():.0f} s")
    tabs = [*among, *(["storm maps"] if (pathlib.Path(site) / "maps").exists() else [])]
    return {t: first.get(t) or out.get(t, f"no answer, stopped {where(out or first)}") for t in tabs}     # what the first try found wrong still counts


def phone(site):
    """{page: what doesn't fit on a phone, or None}"""
    start = time.monotonic()
    out = drive(site, PHONE, 200, 45, flags=FINGER) or drive(site, PHONE, 200, 45, flags=FINGER)      # a Chrome that doesn't start gets one more try
    print(f"{out.get('count', 0)} looks in {time.monotonic() - start:.0f} s")
    stopped = f"no answer, stopped at {out['at']}" if "at" in out else "no answer"
    return {t: "; ".join(out[t]) or None if t in out else stopped for t in TABS}


if __name__ == "__main__":
    if not CHROME:
        sys.exit("no Chrome found")
    bad, args = 0, [a for a in sys.argv[1:] if not a.startswith("--")]
    choose(args[0], args[1] if len(args) > 1 else AT)
    for tab, why in (no_signal if "--no-signal" in sys.argv else maps if "--maps" in sys.argv else phone if "--phone" in sys.argv else check)(args[0]).items():
        print(f"{'::warning::' if why and tab == GO else ''}{tab}: {why or 'draws'}")
        bad += bool(why) and tab != GO
    sys.exit(f"{bad} of these didn't draw" if bad else 0)
