/* Takes the mountain pictures from the 3D storm maps (see README.md): node views.js OUT [name ...]  ->  OUT/<name>.png, for views.py to finish. */
const { chromium } = require(process.env.PLAYWRIGHT || "playwright");
const [, , out, ...only] = process.argv,
  W = 2400,
  H = 1000,
  /* m: the map. az: the compass bearing the camera looks along; el: how far down, in degrees; dist: meters from what it looks at.
     at: that point, as a share of the map from its west and north edges; up: meters above the ground there. lit: the hour of the light (8 to 15). */
  VIEWS = {
    highlands: { m: "highlands", az: 205, el: 12, dist: 2350, at: [0.47, 0.78], up: 0, lit: 10 },
    abasin: { m: "abasin", az: 155, el: 13, dist: 2150, at: [0.36, 0.5], up: -40, lit: 14 },
    copper: { m: "copper", az: 192, el: 13, dist: 2900, at: [0.6, 0.55], up: 20, lit: 14 },
    altabird: { m: "altabird:Alta", az: 214, el: 13, dist: 3100, at: [0.7, 0.55], up: 40, lit: 10 },
    winterpark: { m: "winterpark", az: 235, el: 13, dist: 3100, at: [0.45, 0.5], up: 20, lit: 9 },
    steamboat: { m: "steamboat", az: 92, el: 13, dist: 3200, at: [0.6, 0.5], up: 20, lit: 15 },
    jackson: { m: "jackson", az: 278, el: 13, dist: 2800, at: [0.44, 0.5], up: 20, lit: 9 },
  };

async function take(browser, name) {
  const v = VIEWS[name],
    page = await browser.newPage({ viewport: { width: W, height: H + 100 } });
  /* the mountain alone: no lifts, roads or lots, and the run lines moved off the map (their count has to stay) */
  await page.route("**/maps/data.json", async (r) => {
    const x = await r.fetch(),
      d = await x.json();
    for (const k in d) {
      d[k].lifts = d[k].roads = d[k].lots = [];
      for (const q of d[k].runs) q[1] = "M-9000 -9000L-9001 -9001";
    }
    await r.fulfill({ json: d });
  });
  /* named jumps and cliffs are drawn on the ground too */
  await page.route("**/maps/local.json", (r) => r.fulfill({ json: {} }));
  await page.route("**/maps/?m=*", async (r) => {
    const x = await r.fetch(),
      was = "X.light[0]=='flat'?'lit-cloud':'lit-10'",
      t = await x.text();
    if (!t.includes(was)) throw Error("the map page picks its light another way now");
    await r.fulfill({ response: x, body: t.replace(was, was.replace("lit-10", `lit-${v.lit}`)) });
  });
  /* calm, clear, trees on, no color layer */
  await page.addInitScript(() => (localStorage.wind6 = JSON.stringify({ v: 0, sk: 1, l: 0, c: 4, t: 1, y: 1, hr: 0, mo: 1, s: 0 })));
  await page.goto("http://localhost:8151/maps/?m=" + encodeURIComponent(v.m));
  await page.waitForSelector("[data-drawn]", { timeout: 90000 });
  await page.evaluate(([w, h]) => {
    const e = document.getElementById("map");
    document.body.appendChild(e);
    e.style.cssText = `position:fixed;inset:0;width:${w}px;height:${h}px;z-index:99999;max-width:none;border-radius:0;margin:0;border:0`;
    for (const x of e.children) if (x.tagName !== "CANVAS") x.style.display = "none";
    dispatchEvent(new Event("resize"));
  }, [W, H]);
  await page.waitForTimeout(3000);
  /* DBG is the map page's own way in, on localhost only */
  const rad = Math.PI / 180;
  await page.evaluate(
    (s) => DBG(s),
    `(()=>{const X=${v.at[0]}*M.R.w,Z=${v.at[1]}*M.R.h,Y=hAt(X,Z)+${v.up},d=${v.dist * Math.cos(v.el * rad)};cam.fov=30;cam.updateProjectionMatrix();ctl.target.set(X,Y,Z);
    cam.position.set(X-(${Math.sin(v.az * rad)})*d,Y+${Math.sin(v.el * rad) * v.dist},Z+(${Math.cos(v.az * rad)})*d);ctl.update();mat.uniforms.w.value.set(0,0,0,0);mat.uniforms.z.value.set(0,0,0,0);ask()})()`,
  );
  /* the finer ground loads square by square */
  for (let i = 0; i < 12; i++) {
    await page.waitForTimeout(1300);
    await page.evaluate(() => DBG("ask()"));
  }
  await page.locator("#map canvas").first().screenshot({ path: `${out}/${name}.png`, timeout: 60000 });
  await page.close();
}
(async () => {
  const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  for (const name of only.length ? only : Object.keys(VIEWS)) await take(browser, name);
  await browser.close();
})();
