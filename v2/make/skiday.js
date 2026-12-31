/* Every mountain's ski-day plan and its picture, read off the map's own page:  node v2/make/skiday.js OUT [slug ...]
   Needs v2, data/ and maps/ (with stage.html, make/stage.py) served together on port 8200 (or PORT). Writes OUT/skiday.json and OUT/day-*.png (then make/views.py's webp step, 1200 wide).
   In the app this would be one more step of the hourly build, so the words and the picture are always from the same forecast as the map. */
const { chromium } = require(process.env.PLAYWRIGHT || "playwright");
const fs = require("fs");
const AT = `http://localhost:${process.env.PORT || 8200}/`;
const [OUT, ...only] = process.argv.slice(2),
  MAPS = { alta: "altabird:Alta", snowbird: "altabird:Snowbird", jackson: "jackson", steamboat: "steamboat", "winter-park": "winterpark", copper: "copper", "a-basin": "abasin", highlands: "highlands" },
  STAKE = { alta: 9662, snowbird: 9662, jackson: 9580, steamboat: 10384, "winter-park": 10350, copper: 11250, "a-basin": 11500, highlands: 10610 };
(async () => {
  const get = async (u) => (await fetch(AT + u)).json(),
    [app, bands, data] = [await get("data/app.json"), await get("data/bands.json"), await get("maps/data.json")],
    known = await get("maps/local.json"),
    file = `${OUT}/skiday.json`,
    b = await chromium.launch({ executablePath: process.env.CHROME, args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  for (const slug of only.length ? only : Object.keys(MAPS)) {
    const m = MAPS[slug],
      [k, r] = m.split(":"),
      p = await b.newPage({ viewport: { width: 780, height: 416 }, deviceScaleFactor: 1.6 });
    await p.route("**/blank", (q) => q.fulfill({ contentType: "text/html", body: `<style>body{margin:0}iframe{width:780px;height:416px;border:0}</style><iframe id="f"></iframe>` }));
    /* Without a graphics card a frame takes seconds, and the map asks for the next one at once, which leaves no time to load. One frame in 0.7 s halves the wait; words and picture come out the same. */
    await p.addInitScript(() => {
      const frame = window.requestAnimationFrame.bind(window);
      window.requestAnimationFrame = (f) => setTimeout(() => frame(f), 700);
    });
    let busy = 0;
    p.on("request", () => busy++);
    p.on("requestfinished", () => busy--);
    p.on("requestfailed", () => busy--);
    p.on("pageerror", (e) => console.log(slug, e.message));
    p.on("console", (e) => e.type() === "error" && !/Failed to load/.test(e.text()) && console.log(slug, e.text().slice(0, 300)));
    await p.goto(AT + "blank");
    const says = await p.evaluate(
      ([m, at, from]) =>
        new Promise((done, no) => {
          const got = {};
          let todo = null;
          const f = document.getElementById("f"),
            ask = (q) => f.contentWindow.postMessage({ stage: q }, "*");
          addEventListener("message", (e) => {
            const q = e.data?.stage;
            if (q?.ready) ask({ m, view: "plan" });
            if (!q?.plan) return;
            f.contentWindow.STILL?.on && f.contentWindow.STILL.set(0); // the slow average of a view held still: here it would keep an early picture, without its trees
            if (!q.plan.days.length) return done(got);
            got[q.plan.day] = q.plan;
            todo ??= q.plan.days.filter((d) => d >= from).concat(q.plan.days).filter((d, i, a) => a.indexOf(d) === i); // the picture is of the first
            const next = todo.find((d) => !got[d]);
            if (next) return ask({ day: next });
            if (q.plan.day !== todo[0]) ask({ day: todo[0] });
            setTimeout(() => done(got), 9000);
          });
          f.src = `/maps/stage.html?${new URLSearchParams({ m, show: "snow", at })}`;
          setTimeout(() => no(Error(`${m}: no plan in 5 minutes`)), 300000);
        }),
      [m, Date.parse(app.made) + 6e4, new Date(Date.parse(app.made) + 3 * 36e5).toISOString().slice(0, 10)], // from 2 pm the first day worth a picture is tomorrow
    );
    await p.waitForFunction(() => document.getElementById("f").contentWindow.TREES.shown > 0, null, { polling: 1000, timeout: 300000 }); // the trees come last, and a picture without them looks right enough to miss
    for (let calm = 0; calm < 3; calm = busy ? 0 : calm + 1) await p.waitForTimeout(1000); // the trees' own pictures and the finer ground
    await p.evaluate(async () => {
      const w = document.getElementById("f").contentWindow;
      for (let i = 0; i < 6; i++) await new Promise((k) => w.requestAnimationFrame(k)); // everything that has come is drawn within a few frames
    });
    await p.evaluate(() => (document.getElementById("f").contentWindow.requestAnimationFrame = () => 0)); // drawing on and on, without a graphics card, leaves no time for the picture
    await p.screenshot({ path: `${OUT}/day-${slug}.png`, timeout: 120000 });
    await p.close();
    const areas = data[k].areas.filter((a) => !r || a.n.startsWith(r + ": ")),
      B = bands.maps[k],
      /* two resorts share one map: a known spot belongs to the one whose area is nearest */
      spots = (known[k] || []).flatMap((l, i) => (!r || data[k].areas.reduce((a, b) => (Math.hypot(a.x - l.x, a.y - l.y) <= Math.hypot(b.x - l.x, b.y - l.y) ? a : b)).n.startsWith(r) ? [i] : [])),
      all = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file)) : {};
    all[slug] = { days: says, areas: data[k].areas.map((a) => a.n), spots, g: B.g, ref: B.ref, ...(B.curve && { curve: B.curve }), stake: STAKE[slug], base: Math.min(...areas.map((a) => a.e[0])), top: Math.max(...areas.map((a) => a.e[1])) };
    fs.writeFileSync(file, JSON.stringify(all));
    console.log(slug, Object.keys(says), all[slug].base, all[slug].top);
  }
  await b.close();
})();
