/* Checks the names on the 3D maps (names.js) and the search over them:  node v2/make/names-check.js [slug ...]
   Needs the app served as again.sh leaves it, on port 8210 (or PORT). At each mountain, from 40 views: every name lies on the screen, beside its own line, on no other name and under none of
   the page's boxes, also halfway through a turn, when names only slide along; every run and lift can be found by name; picking one, or a tap on its name, shows its card; and the Names button clears them. Prints what fails. */
const { chromium, webkit } = require(process.env.PLAYWRIGHT || "playwright");
const AT = `http://localhost:${process.env.PORT || 8210}/`,
  ALL = ["alta", "snowbird", "jackson", "steamboat", "winter-park", "copper", "a-basin", "highlands"],
  only = process.argv.slice(2),
  [W, H] = (process.env.SIZE || "1440x810").split("x").map(Number),
  phone = W < 820;
(async () => {
  const b = await (process.env.WEBKIT ? webkit.launch() : chromium.launch({ executablePath: process.env.CHROME, args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }));
  let bad = 0;
  for (const slug of only.length ? only : ALL) {
    const c = await b.newContext({ viewport: { width: W, height: H }, hasTouch: phone, isMobile: phone, reducedMotion: "reduce" }), p = await c.newPage(), say = (t) => (bad++, console.log(slug, "FAIL", t));
    p.on("pageerror", (e) => say(e.message));
    /* the map's script keeps everything to itself: the check gets a way in */
    await p.route("**/stage.html*", async (r) => { const q = await r.fetch(); await r.fulfill({ response: q, body: (await q.text()).replace("const STAGE = (() => {", "window.check=s=>eval(s);const STAGE = (() => {") }); });
    await p.goto(`${AT}index.html#map-${slug}-scout`, { waitUntil: "commit", timeout: 90000 });
    await p.waitForSelector(".atlas.live", { timeout: 180000 });
    const f = p.frames().find((x) => /stage\.html/.test(x.url())), run = (s) => f.evaluate((s) => window.check(s), s);
    await p.waitForFunction(() => document.querySelector(".a-search"));
    await run("document.fonts.ready");
    const r = await run(`(()=>{
      STILL.set(0);R3.render=(a,c)=>{c.updateMatrixWorld();c.matrixWorldInverse.copy(c.matrixWorld).invert();LOOKS.pre()};
      const out=[],c0=cam.position.clone(),t0=ctl.target.clone(),W=box.clientWidth,H=box.clientHeight,ms=[],ns=[];let slid=0,turned=0;
      const near=(q)=>{let d=1e9;const L=q.k<0?[]:q.it.L[q.k].map(p=>proj(p[0],p[2],q.it.lift?p[1]-hAt(p[0],p[2]):1));const m=q.pts[q.pts.length>>1];for(let i=1;i<L.length;i++)if(L[i]&&L[i-1])d=Math.min(d,seg2(m,L[i-1],L[i]));return d};
      const look=(where,rest)=>{const A=NAMES.all().filter(q=>q.g.style.visibility!='hidden');
        for(const q of A){const d=near(q);if(q.k>=0&&(d>q.L.off+7||rest&&d<q.L.off-8))out.push(where+': '+q.it.name+' is '+d.toFixed(0)+' px from its line');
          if(rest)for(const p of q.pts){if(p[0]<0||p[1]<0||p[0]>W||p[1]>H){out.push(where+': '+q.it.name+' runs off the screen');break}
            const k=NAMES.keep.find(b=>p[0]>b[0]&&p[0]<b[2]&&p[1]>b[1]&&p[1]<b[3]);if(k){out.push(where+': '+q.it.name+' is under a box');break}}}
        if(rest)for(let i=0;i<A.length;i++)for(let j=0;j<i;j++)if(A[i].pts.some(a=>A[j].pts.some(b=>Math.hypot(a[0]-b[0],a[1]-b[1])<12)))out.push(where+': '+A[i].it.name+' touches '+A[j].it.name);
        return A.length};
      for(let v=0;v<40;v++){
        const k=[1,.55,.3,.15][v&3],a=v*2.4,up=[.35,.6,.9,1.3][(v>>2)&3],R=M.R.runs.length,m=k==1?null:M.mid[(v*37)%R],T=m?new THREE.Vector3(m[0],hAt(...m),m[1]):t0,d=Math.max(300,c0.distanceTo(t0)*k);
        ctl.target.copy(T);cam.position.set(T.x+Math.sin(a)*Math.cos(up)*d,T.y+Math.sin(up)*d,T.z+Math.cos(a)*Math.cos(up)*d);ctl.update();
        NAMES.fresh();show();ms.push(NAMES.ms);ns.push(look('view '+v,1));
        const was=NAMES.all().map(q=>q.back);
        for(let s=0;s<3;s++){orbit(.05,.01);show()}
        slid+=look('view '+v+' while turning',0);turned+=NAMES.all().filter((q,i)=>q.back!=was[i]).length}
      ctl.target.copy(t0);cam.position.copy(c0);ctl.update();NAMES.fresh();show();ms.sort((a,b)=>a-b);
      return{out,names:ns.reduce((a,b)=>a+b)/ns.length,most:Math.max(...ns),ms:ms[20],worst:ms[39],slid,turned,runs:[...new Set(M.R.runs.map(r=>r[0]))],lifts:M.R.lifts.map(l=>l[0])}})()`);
    r.out.slice(0, 12).forEach(say);
    bad += Math.max(0, r.out.length - 12);
    /* from here on the ground itself isn't drawn any more: without a graphics card that is nearly all the time this takes */
    /* the search finds everything the map names, typed as people type: small letters, no marks */
    const lost = await p.evaluate(([runs, lifts]) => { const q = document.querySelector("#a-q"), L = []; for (const n of [...runs, ...lifts]) { q.value = n.toLowerCase().replace(/['’.]/g, ""); q.dispatchEvent(new Event("input", { bubbles: true })); if (![...document.querySelectorAll("#a-list b")].some((b) => b.textContent === n)) L.push(n); } q.value = ""; q.dispatchEvent(new Event("input", { bubbles: true })); return L; }, [r.runs, r.lifts]);
    if (lost.length) say(`not found by name: ${lost.join(", ")}`);
    /* one of each, picked with the keyboard */
    for (const n of [r.runs[3], r.lifts[0]]) {
      await p.evaluate(() => { document.querySelector(".atlas").classList.add("finding"); document.querySelector("#a-q").focus(); });
      await p.keyboard.insertText(n);
      await p.keyboard.press("Enter");
      const got = await p.waitForFunction((n) => document.querySelector(".a-txt h2")?.textContent === n, n, { timeout: 40000 }).then(() => 1, () => 0);
      if (!got) say(`picked ${n}, no card`);
      else if (!(await f.waitForFunction((n) => window.check("NAMES.all()").some((q) => q.on && (q.it.name === n || q.it.lift)), n, { timeout: 40000 }).then(() => 1, () => 0))) say(`${n} is picked but its name isn't on the map`);
    }
    /* a tap on a name opens that run or lift, and the Names button takes them all away */
    await p.evaluate(() => { document.querySelector("[data-close]")?.click(); document.querySelector('[data-see="home"]').click(); });
    await p.waitForTimeout(2500);
    const t = await run(`(()=>{NAMES.fresh();show();const q=NAMES.all().find(q=>!q.it.lift&&!q.on),m=q.pts[q.pts.length>>1];return{n:q.it.name,x:m[0],y:m[1]}})()`),
      at = await p.evaluate(() => { const b = document.querySelector(".a-map iframe").getBoundingClientRect(); return [b.left, b.top]; });
    await (phone ? p.touchscreen.tap(at[0] + t.x, at[1] + t.y) : p.mouse.click(at[0] + t.x, at[1] + t.y));
    if (!(await p.waitForFunction((n) => document.querySelector(".a-txt h2")?.textContent === n, t.n, { timeout: 40000 }).then(() => 1, () => 0))) say(`a tap on the name ${t.n} opens ${await p.evaluate(() => document.querySelector(".a-txt h2")?.textContent)}`);
    if (!phone) {
      await p.evaluate(() => document.querySelector("[data-names]").click());
      if (!(await f.waitForFunction(() => !window.check("NAMES.all()").length, null, { timeout: 40000 }).then(() => 1, () => 0))) say("the Names button leaves names up");
    }
    console.log(slug, `${r.names.toFixed(0)} names a view, ${r.most} at most; ${r.ms.toFixed(1)} ms to place them, ${r.worst.toFixed(1)} at worst; ${r.slid} checked while turning, ${r.turned} turned over; ${r.runs.length} runs and ${r.lifts.length} lifts searched`);
    await c.close();
  }
  await b.close();
  console.log(bad ? `${bad} failed` : "all right");
  process.exit(bad ? 1 : 0);
})();
