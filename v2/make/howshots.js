/* The app's own screens for "How it works" (assets/how-app-*.webp): computer pictures of the pages as they stand (Aybars, Dec 30 2026: the phone look isn't settled yet).
   node howshots.js URL OUTDIR ["CHROME"]   (ONLY=home,back for some of them), then save each as webp, 1440 px wide (HOW.md). URL: the published site (its 3D maps aren't on the site branch). Needs playwright. */
const pw = require(process.env.PLAYWRIGHT || "playwright");
const [, , url, out, chrome] = process.argv, only = process.env.ONLY;
const S = [["home", "home"], ["mountain", "steamboat"], ["map", "map-alta"], ["back", "back"]];
(async () => {
  const b = await pw.chromium.launch({ ...(chrome && { executablePath: chrome }), ...(process.env.HTTPS_PROXY && { proxy: { server: process.env.HTTPS_PROXY } }), args: ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const c = await b.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1.5, serviceWorkers: "block" });
  await Promise.all(S.filter(([n]) => !only || only.split(",").includes(n)).map(async ([name, page]) => {
    const g = await c.newPage();
    await g.goto(`${url}#${page}`);
    await g.waitForSelector("#main h1, #main iframe", { timeout: 30000 }).catch(() => console.log(name, "didn't open"));
    await g.waitForTimeout(page.startsWith("map") ? 65000 : 6000);
    // Home from the story down: the calls above it are one person's plans. Look back from its stake charts.
    const top = { home: "How it plays out", back: "How the number moved" }[page];
    if (top) {
      await g.evaluate((t) => { const h = [...document.querySelectorAll("#main h2")].find((e) => e.textContent.trim().startsWith(t)); scrollBy(0, h.getBoundingClientRect().top - (document.querySelector("header")?.getBoundingClientRect().bottom || 0) - 26); }, top);
      await g.waitForTimeout(1500);
    }
    await g.screenshot({ path: `${out}/app-${name}.png`, timeout: 60000 });
  }));
  await b.close();
})();
