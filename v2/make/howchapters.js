/* The nine small pictures under "Where to go from here" (assets/how-ch-*.webp): each one is a piece of the app on that chapter's own subject (Aybars, Dec 30 2026).
   node howchapters.js URL SCREENS OUTDIR ["CHROME"]   URL: the app with these pages in it; SCREENS: howshots.js's folder. Then save each as webp, 1200 x 600 (HOW.md). Needs playwright. */
const pw = require(process.env.PLAYWRIGHT || "playwright"),
  fs = require("fs");
const [, , url, screens, out, chrome] = process.argv,
  only = process.env.ONLY?.split(",");
const pic = (f) => `data:image/png;base64,${fs.readFileSync(f).toString("base64")}`;
(async () => {
  const b = await pw.chromium.launch({ ...(chrome && { executablePath: chrome }), args: ["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const c = await b.newContext({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 2, serviceWorkers: "block" });
  /* a 600 x 300 sheet over the page, in the page's own colors, filled by `fill` */
  const sheet = async (name, page, fill, arg, before) => {
    if (only && !only.includes(name)) return;
    const g = await c.newPage();
    g.on("pageerror", (e) => console.log(name, e.message));
    await g.goto(`${url}#${page}`);
    await g.waitForSelector("#main h1", { timeout: 30000 });
    await g.waitForTimeout(1500);
    if (before) arg = await before(g);
    await g.evaluate(() => {
      const s = document.createElement("div");
      s.id = "sheet";
      s.style.cssText = "position:fixed;left:0;top:0;width:600px;height:300px;z-index:9999;overflow:hidden;background:var(--bg)";
      document.getElementById("main").append(s);
    });
    await g.evaluate(fill, arg);
    await g.waitForTimeout(700);
    await g.locator("#sheet").screenshot({ path: `${out}/ch-${name}.png` });
    await g.close();
  };
  /* part of a picture: x, y, w of the piece, in 1440 px wide screens */
  const crop = ([src, x, y, w]) => {
    document.getElementById("sheet").innerHTML = `<img src="${src}" style="position:absolute;max-width:none;width:${(1440 * 600) / w}px;left:${(-x * 600) / w}px;top:${(-y * 600) / w}px">`;
  };
  /* part of a page: the element, how much bigger, and where its corner goes */
  const piece = ([sel, k, x, y, css]) => {
    const e = document.querySelector(sel),
      w = e.getBoundingClientRect().width,
      s = document.getElementById("sheet"),
      box = document.createElement("div");
    box.style.cssText = `position:absolute;left:${x}px;top:${y}px;width:${w}px;transform:scale(${k});transform-origin:0 0`;
    box.append(e.cloneNode(true));
    s.append(box);
    if (css) s.insertAdjacentHTML("beforeend", `<style>${css}</style>`);
  };
  await Promise.all([
    sheet("forecast", "how-forecast", piece, [".h-odds .see svg", 1.3, -70, 26]),
    sheet("models", "how", crop, [pic(`${screens}/app-home.png`), 784, 196, 440]),
    sheet("grading", "how", crop, [pic(`${screens}/app-back.png`), 165, 326, 520]),
    sheet("tests", "how-tests", piece, [".h-tally", 1, 0, 0, "#sheet .h-tally{display:grid;grid-template-columns:repeat(10,1fr);gap:8px;width:560px;margin:14px 20px} #sheet .h-tally button{width:auto;height:47px;border-radius:6px}"]),
    sheet("ski", "how", crop, [pic(`${screens}/app-map.png`), 500, 240, 560]),
    sheet("machine", "how-machine", piece, [".h-flow", 1, 20, 4]),
    /* the Reach row of that page's table */
    sheet("others", "how-others", () => {
      const R = [["Snow-Forecast.com", 16], ["OpenSnow", 15], ["This app", 9], ["Weather Service", 7]];
      document.getElementById("sheet").innerHTML = `<div style="padding:22px 28px;font:600 23px/1.2 var(--face);color:var(--ink)"><div style="color:var(--dim);font-weight:500;margin-bottom:15px">Days ahead, in inches</div>${R.map(([n, d]) => `<div style="display:grid;grid-template-columns:224px 1fr;align-items:center;margin-top:13px${d === 9 ? ";color:var(--hot)" : ""}"><span>${n}</span><span style="display:flex;align-items:center;gap:12px"><i style="width:${d * 17}px;height:36px;border-radius:0 5px 5px 0;background:${d === 9 ? "var(--hot)" : "#8f6a57"}"></i>${d}</span></div>`).join("")}</div>`;
    }),
    sheet("words", "how-words", () => {
      document.getElementById("sheet").innerHTML = `<div style="position:absolute;inset:0;padding:20px 26px;font:750 60px/1.17 var(--face);letter-spacing:-.01em;color:color-mix(in srgb,var(--hot) 36%,var(--bg));white-space:nowrap">HRRR QPF 700 mb<br>SNOTEL <span style="color:var(--hot)">SWE</span> NBM 12z<br>GEFS AFD CRPS RRFS</div><div style="position:absolute;left:0;right:0;bottom:0;padding:12px 28px 15px;background:var(--panel);font:500 25px/1.3 var(--face);color:var(--ink)"><b style="color:var(--hot)">SWE</b>&ensp;the water in the snow</div>`;
    }),
    /* Alta's laser hits, trees green and ground brown, as the third card of the story draws them */
    sheet("maps", "how-maps", (a) => {
      document.getElementById("sheet").innerHTML = `<img src="${a}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">`;
    }, null, async (g) => {
      await g.addStyleTag({ content: ".h-mlabels{display:none!important}.h-mframe{width:900px!important;height:450px!important}" });
      await g.locator(".h-mframe").scrollIntoViewIfNeeded();
      await g.waitForFunction(() => window.HOWSCENE, null, { timeout: 30000 });
      await g.evaluate(() => HOWMAP.step(2));
      await g.waitForTimeout(9000);
      return `data:image/png;base64,${(await g.locator(".h-mframe").screenshot()).toString("base64")}`;
    }),
  ]);
  await b.close();
})();
