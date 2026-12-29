/* The app's own screens for "How it works" (assets/how-app-*.webp): phone pictures of the pages as they stand.
   node howshots.js URL OUTDIR ["CHROME"]   then save each as webp, 585 px wide (HOW.md). URL: the published site (its 3D maps aren't on the site branch). Needs playwright. */
const pw = require(process.env.PLAYWRIGHT || "playwright");
const [, , url, out, chrome] = process.argv;
const S = [["home", "home"], ["mountain", "steamboat"], ["map", "map-alta"], ["back", "back"]];
(async () => {
  const b = await pw.chromium.launch({ ...(chrome && { executablePath: chrome }), ...(process.env.HTTPS_PROXY && { proxy: { server: process.env.HTTPS_PROXY } }), args: ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const c = await b.newContext({ viewport: { width: 390, height: 800 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, serviceWorkers: "block" });
  await Promise.all(S.map(async ([name, page]) => {
    const g = await c.newPage();
    await g.goto(`${url}#${page}`);
    await g.waitForSelector("#main h1, #main iframe", { timeout: 30000 }).catch(() => console.log(name, "didn't open"));
    await g.waitForTimeout(page.startsWith("map") ? 65000 : 6000);
    // the front page from its numbers down: the calls above them are one person's plans
    if (page === "home") await g.evaluate(() => scrollBy(0, ([...document.querySelectorAll("#main *")].find((e) => /^\d+"$/.test(e.textContent.trim()))?.getBoundingClientRect().top || 0))), await g.waitForTimeout(1500);
    await g.screenshot({ path: `${out}/app-${name}.png`, timeout: 60000 });
  }));
  await b.close();
})();
