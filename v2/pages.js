/* The pages: Ahead (home), a storm's own page, and for now a plan of what goes in the other three. */
"use strict";
{
  let stageOf = null;
  const main = $("#main"),
    LIVE = "https://tefla1337.github.io/Storm-chaser/";
  const reports = (s) => (s.first === s.last ? `${wd(s.first)}, ${md(s.first)} report` : `${span(s.first, s.last)} reports`),
    falls = (s) => `${wd(s.first)} ${day(s.last) - day(s.first) < 1.5 * 864e5 ? "and" : "to"} ${wd(s.last)} mornings, ${span(s.first, s.last)}`;
  const track = (s) =>
    `<div class="stagebar" role="img" aria-label="${STAGES[s.stage]}">${STAGES.map((_, i) => `<i class="${i <= s.stage ? "on" : ""}"></i>`).join("")}<span>${s.stage === 3 ? "Snowing now" : `${STAGES[s.stage]}, ${Math.round((day(s.falls[0]) - day(D.today)) / 864e5)} days out`}</span></div>`;
  const move = (k) => {
    const c = k.change;
    if (!c) return "first number";
    return c.by ? `${c.by > 0 ? "up" : "down"} ${g(Math.abs(c.by))}" since ${c.since || (k.issued === D.issued ? "yesterday" : wd(plus(k.issued, -1)))}` : "unchanged";
  };
  const late = () => Date.parse(RUNS[0]) + 8 * 36e5 > Date.parse(STORY.from);
  const callSign = (s) => {
    const c = callFor(s);
    return c ? SIGN(c.call) : `<span class="sign none">${s.first === STORY.decision?.storms?.[0] || STORY.decision?.storms?.includes(s.first) ? "Undecided" : "No call"}</span>`;
  };

  /* ---- Ahead ---- */
  function home() {
    const best = SITES.map((c) => [c, D.sites[c].calls.reduce((t, k) => t + k.ml, 0)]).sort((a, b) => b[1] - a[1])[0][0];
    if (!SITES.includes(S.site)) S.site = SITES.includes(store.get("site")) ? store.get("site") : best;
    if (!line(S.site).some((q) => q.d === S.day)) S.day = [...line(S.site)].filter((q) => q.src === "ours").sort((a, b) => b.in - a.in)[0]?.d || firstMorning();
    const C = D.updates?.changed,
      [lede, ...rest] = (D.overview.long || "").split(/\n+/).filter(Boolean),
      parts = rest.map((x) => x.match(/^\*\*(.+?)\.?\*\*\s*([\s\S]*)/)).filter(Boolean);
    main.innerHTML = `<section class="hero"><canvas class="sky" aria-hidden="true"></canvas>
    <div class="head"><div class="in"><h1>${esc(STORY.headline || D.overview.headline)}</h1>${STORY.morning ? `<div class="morning">${SIGN(STORY.morning.call)}<p><b>${esc(STORY.morning.when)}.</b> ${esc(STORY.morning.say)} <span class="written">Written ${mt(STORY.from)}.</span></p></div>` : ""}
      <div class="picks" role="group" aria-label="Mountain">${[...SITES].sort((a, b) => D.sites[b].calls.reduce((t, k) => t + k.ml, 0) - D.sites[a].calls.reduce((t, k) => t + k.ml, 0)).map((c) => `<button data-site="${c}" aria-pressed="${c === S.site}">${esc(name(c))}</button>`).join("")}</div></div></div>
    <div class="stage"><img class="mtn" alt=""><canvas class="fx" role="img" aria-label="The next 15 days, today at the left. Drag across to pick a day."></canvas><div class="cols"></div></div></section>
  <section class="dayread" aria-live="polite"><div></div></section>
  ${
    STORY.decision
      ? `<section class="wrap sheet"><div class="two"><div class="decide"><p class="dt">${esc(STORY.decision.title)}</p><p>${esc(STORY.decision.say)}</p><p class="small">${esc(STORY.decision.more || "")}</p></div>${tripSnow()}</div></section>`
      : ""
  }
  <section class="wrap"><h2>Storms on the way</h2><div>${D.overview.changed && C ? `<p style="margin-top:10px;max-width:44em">${inline(D.overview.changed)} <span style="color:var(--soft)">Arrows show the change since ${mt(C.since, { weekday: "long" })}.</span></p>` : ""}</div><div class="storms">${STORMS.map(stormRow).join("")}</div></section>
  <section class="wrap"><div class="two"><div><h2>Why it's stormy, and for how long</h2><p class="lede">${esc((lede || "").replace(/\*\*/g, ""))}</p>${parts.map((x, i) => `<details${i ? "" : " open"}><summary>${esc(x[1])}</summary><div><p>${inline(x[2])}</p></div></details>`).join("")}</div>
  <div class="mapbox" id="pattern"></div></div></section>`;
    const hero = $(".hero"),
      read = () => ($(".dayread > div").innerHTML = readDay());
    stageOf = scene(hero, { onpick: read });
    read();
    $$("[data-site]", hero).forEach(
      (b) =>
        (b.onclick = () => {
          S.site = b.dataset.site;
          store.set("site", S.site);
          $$("[data-site]", hero).forEach((x) => x.setAttribute("aria-pressed", x === b));
          stageOf.set();
          read();
        }),
    );
    const on = $("[data-site][aria-pressed=true]", hero);
    on.parentElement.scrollLeft = on.offsetLeft - on.parentElement.offsetLeft - 40;
    const big = STORMS.at(-1);
    stormMap($("#pattern"), { from: Date.now(), to: Date.now() + 15 * 864e5, at: Date.parse(`${big ? big.falls[0] : plus(D.today, 3)}T18:00Z`), view: innerWidth < 700 ? "west" : "wide", play: "Play the next 15 days" });
  }
  /* The snow the decision hangs on: the places in the running over the same mornings, then where the first stands in its own record. */
  function tripSnow() {
    const { sites, from, to, why } = STORY.decision,
      rows = sites.map((c) => {
        const q = line(c).filter((x) => x.d >= from && x.d <= to);
        return { c, q, sum: q.reduce((t, x) => t + (x.show || 0), 0), all: spread(c, from, to), soft: q.some((x) => x.src !== "ours") };
      });
    return `<div class="versus"><h3>${sites.map(name).join(" or ")}, the same mornings</h3>${rows
      .map(
        ({ c, q, sum, all, soft }) => `<div class="vs"><div class="who"><b>${esc(name(c))}</b><strong>${g(sum)}"</strong></div><div class="falls">${q
          .map((x) => `<div class="${x.src === "ours" ? "" : "soft"}" style="${snowStyle(x.in)}"><b>${x.show ? g(x.show) + '"' : "–"}</b>${wd(x.d)} ${num(x.d)}</div>`)
          .join("")}</div>${all ? `<p class="small">Eight in ten model runs put these mornings between ${Math.round(all.lo)} and ${Math.round(all.hi)}".${soft ? " Dashed days are the models' average, no number of ours yet." : ""}</p>` : ""}</div>`,
      )
      .join("")}${why ? `<p>${inline(why)}</p>` : ""}<h3 style="margin-top:20px">${g(rows[0].sum)}" against ${esc(name(sites[0]))}'s own record</h3>${ladder(sites[0], { first: from, last: to, ml: rows[0].sum })}</div>`;
  }
  function stormRow(s) {
    const more = s.w.open?.length;
    return `<a class="storm" href="#${s.id}"><div class="top"><div><h3>${esc(s.name)}</h3><p class="when">${falls(s)}</p></div>${callSign(s)}</div><p>${esc(s.w.say || "")}</p>
    <div class="side"><div class="amts">${s.calls.map((k) => `<div><span><b>${g(k.ml)}"</b><i>${k.change?.by ? `${k.change.by > 0 ? "↑" : "↓"} ${g(Math.abs(k.change.by))}"` : ""}</i></span>${esc(name(k.site))}</div>`).join("")}${more ? `<div><b style="font-weight:500;color:var(--soft)">?</b>I-70, Steamboat</div>` : ""}</div>${track(s)}</div></a>`;
  }
  function readDay() {
    const q = line(S.site).find((x) => x.d === S.day),
      s = STORMS.find((x) => q.call && x.calls.some((k) => k.site === S.site && k.first === q.call.first)),
      where = both(S.site),
      wide = (d) => fmt(d, { weekday: "long" }),
      hours = `what falls from 5 am ${wide(plus(q.d, -1))} to 5 am ${wide(q.d)}`,
      big = q.in == null ? "?" : q.show ? `${g(q.show)}"` : "Dry",
      out =
        q.src === "ours"
          ? q.show
            ? `New at ${where} on that morning's report: ${hours}.`
            : `Nothing new at ${where} on that morning's report.`
          : q.src === "nbm"
            ? `New at ${where} on that morning's report, from NBM, NOAA's mix of models. We have no number of our own for it.`
            : q.src === "ens"
              ? `New at ${where} on that morning's report, the average of three sets of model runs. Eight in ten runs fall between ${Math.round(q.ens.lo)} and ${Math.round(q.ens.hi)}".`
              : `Too far out for inches at ${where}.`,
      odds = q.src !== "ours" && q.wet != null && q.i > 2 ? ` ${Math.round(q.wet / 10) || "Under 1"} in 10 runs have some snow the day before.` : "",
      w = q.wx ? `The day itself: ${q.wx.why.join(", ")}, ${minus(q.wx.lo)} to ${minus(q.wx.hi)}°, gusts to ${q.wx.gust} mph.` : "";
    return `<span class="big${q.show ? "" : " dry"}">${big}</span><div><h2>${long(q.d)}</h2><p>${esc(out + odds)}${w ? ` <span class="small" style="font-size:inherit">${esc(w)}</span>` : ""}</p>${s ? `<button class="why" data-why="${S.site}|${q.call.first}">Where the ${g(q.call.ml)}" for the ${esc(s.name)} comes from</button>` : ""}</div>`;
  }

  /* ---- a storm ---- */
  function storm(s) {
    const w = s.w,
      top = s.calls[0],
      usual = [s.first < firstMorning() ? firstMorning() : s.first, s.last],
      max = roundTop(Math.max(...s.calls.map((k) => k.hi))),
      withRuns = s.calls.map((k) => k.site).filter((c) => membersFor(c, ...usual)),
      extra = ["CLN", "JHRV"].filter((c) => !withRuns.includes(c) && membersFor(c, ...usual)),
      runSites = [...withRuns, ...extra],
      i = STORMS.indexOf(s),
      tableSites = [...new Set([...s.calls.map((k) => k.site), ...SITES])],
      rows = tableSites.map((c) => [c, sameMornings(c, ...readOn(c, s)), readOn(c, s)]).filter(([, v]) => Object.values(v).some((x) => x != null)),
      MODELS = ["NBM", "NWS", "European", "American"],
      call = callFor(s);
    S.site = top.site;
    main.innerHTML = `<section class="hero thin"><canvas class="sky" aria-hidden="true"></canvas><div class="head"><div class="in"><a class="crumb" href="#home">← All storms</a><h1>${esc(s.name)}</h1><p>${esc(w.say || "")}</p><div class="facts">${callSign(s)}<span>${falls(s)}</span><span>${esc(w.best || "")}</span></div></div></div><div class="stage"><img class="mtn" alt=""><canvas class="fx" hidden></canvas></div></section>
  <nav class="jump" aria-label="On this page"><div>${[
    ["much", "How much"],
    ["why", "Why"],
    ["sure", "How sure"],
    ["change", "Changes"],
    ["ski", "Skiing"],
    ["say", "Experts"],
  ]
    .map(([k, l]) => `<a href="#${s.id}" data-jump="${k}">${l}</a>`)
    .join("")}</div></nav>
  ${STORY.decision?.storms?.includes(s.first) ? `<section class="wrap sheet"><div class="decide"><p class="dt" style="font-size:25px">${esc(STORY.decision.title)}</p><p>${esc(STORY.decision.short || STORY.decision.say)}</p></div></section>` : ""}
  <section class="wrap chap" id="much"><h2>How much, morning by morning</h2><div class="txt"><p>Our numbers, for the ${reports(s)}. Tap one to see where it comes from.</p></div><div class="nums">${s.calls
    .map(
      (k) =>
        `<div class="nrow"><h3>${esc(both(k.site))}<small>${esc(D.sites[k.site].fell.stake)} stake, ${D.sites[k.site].fell.ft.toLocaleString("en-US")} ft${k.first === s.first && k.last === s.last ? "" : `, ${span(k.first, k.last)} reports`}</small></h3><button class="ml" data-why="${k.site}|${k.first}">${g(k.ml)}"<small>${move(k)}</small></button><div class="mid">${rangeBar(k, max)}${fallBoxes(k)}</div></div>`,
    )
    .join("")}</div></section>
  <section class="wrap sheet" id="why"><div class="two"><div class="chap"><h2>What's driving it</h2><div class="txt">${words(w.why)}</div></div><div class="mapbox" id="smap"></div></div></section>
  <section class="wrap" id="sure"><div class="two"><div class="chap"><h2>How sure we are</h2><div class="txt">${words(w.sure)}${late() ? `<p>The model runs here came in after our number was written, so the two can sit apart until the next update.</p>` : ""}</div>${rows.length ? `<h3>Each model at every mountain</h3><div class="scroll"><table><thead><tr><th></th>${MODELS.map((m) => `<th class="n">${m}</th>`).join("")}</tr></thead><tbody>${rows.map(([c, v, [from, to]]) => `<tr><td>${esc(name(c))}${from === usual[0] && to === usual[1] ? "" : `<small>${span(from, to)}</small>`}</td>${MODELS.map((m) => `<td class="n">${v[m] == null ? "–" : amount(v[m])}</td>`).join("")}</tr>`).join("")}</tbody></table></div><p class="small">New snow on the ${span(...usual)} reports${s.stage === 3 ? ", the mornings still to come" : ""}, unless another span is given under the name. A dash means that model doesn't cover all of them. NBM is NOAA's mix of models, NWS the Weather Service's own forecast.</p>` : ""}</div>
  ${
    runSites.length
      ? `<div class="chap"><h3>Every model run, as a dot</h3><p class="small">Each dot is one run's snow on the ${span(...usual)} reports. Dots piled together mean the runs agree. The bar under them holds the middle half, and the solid mark is the average.</p>${runSites.length > 1 ? `<div class="seg" role="group" aria-label="Mountain">${runSites.map((c, j) => `<button data-runs="${c}" aria-pressed="${!j}">${esc(both(c))}</button>`).join("")}</div>` : ""}<div class="dots"></div></div>`
      : ""
  }
</div></section>
  <section class="wrap sheet chap" id="change"><h2>What could change it</h2><div class="txt">${words(w.change)}</div></section>
  <section class="wrap"><div class="two"><div class="chap" id="ski"><h2>How it should ski</h2><div class="txt">${words(w.ski)}</div></div><div class="chap"><h2>How big is this, really?</h2><p>${esc(name(top.site))}'s own record, all storms this long.</p>${ladder(top.site, top)}</div></div></section>
  <section class="wrap sheet chap" id="say"><h2>What the forecasters say</h2><div>${(w.notes || [])
    .map(([who, says]) => {
      const e = Object.values(D.experts).flat().find((x) => x.who === who);
      return `<div class="quote"><b>${esc(who)}</b><p>${esc(says)}</p>${e ? `<p class="small">${mt(e.posted)} · <a href="${esc(e.url)}">Read the original</a></p>` : ""}</div>`;
    })
    .join("")}</div></section>
  <section class="wrap"><div class="next">${STORMS[i - 1] ? `<a class="btn" href="#${STORMS[i - 1].id}">← ${esc(STORMS[i - 1].name)}</a>` : ""}${STORMS[i + 1] ? `<a class="btn" href="#${STORMS[i + 1].id}">${esc(STORMS[i + 1].name)} →</a>` : ""}<a class="btn" href="#home">All storms</a></div></section>`;
    header(s);
    stormMap($("#smap"), { from: Date.parse(`${s.falls[0]}T06:00Z`) - 12 * 36e5, to: Date.parse(`${s.last}T18:00Z`), at: Date.parse(`${s.falls[1]}T06:00Z`) });
    const runs = (c) => {
      const m = membersFor(c, ...usual),
        top = roundTop(Math.max(...Object.values(m).map((v) => quant(v, 0.98))) * 1.05),
        at = s.calls.find((k) => k.site === c)?.ml >= 5 || !s.calls.some((k) => k.site === c) ? 12 : 6;
      $(".dots").innerHTML = MODELS3.map(
        (n) =>
          `<div><div class="who"><b>${n}</b><span><strong>${Math.round(mean(m[n]))}"</strong> average</span><span><strong>${m[n].filter((v) => v >= at).length} of ${m[n].length}</strong> runs have ${at}" or more</span></div><svg data-n="${n}" role="img" aria-label="${n}: average ${Math.round(mean(m[n]))} inches"></svg></div>`,
      ).join("");
      $$(".dots svg").forEach((el) => dotPlot(el, m[el.dataset.n], COLOR[el.dataset.n], top));
    };
    if (runSites.length) runs(runSites[0]);
    $$("[data-runs]").forEach(
      (b) =>
        (b.onclick = () => {
          $$("[data-runs]").forEach((x) => x.setAttribute("aria-pressed", x === b));
          runs(b.dataset.runs);
        }),
    );
    $$("[data-jump]").forEach(
      (a) =>
        (a.onclick = (e) => {
          e.preventDefault();
          const t = $("#" + a.dataset.jump),
            y = t.getBoundingClientRect().top + scrollY - (innerWidth < 820 ? 48 : 106);
          scrollTo({ top: y, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
        }),
    );
  }
  /* A storm page's top: its snowiest mountain under that storm's own sky. */
  function header(s) {
    const c = s.calls[0].site,
      m = MTN[c],
      img = $(".hero .mtn"),
      cv = $(".hero .sky");
    img.src = `assets/scene-${m.pic}.webp`;
    img.alt = `${both(c)}, drawn from its own terrain and trees`;
    img.style.objectPosition = `${m.x}% 0`;
    const x = cv.getContext("2d");
    cv.width = 420;
    cv.height = 240;
    const base = x.createLinearGradient(0, 0, 0, 240);
    base.addColorStop(0, "#10333b");
    base.addColorStop(0.5, "#2c4f5a");
    base.addColorStop(1, isDark() ? "#33505a" : "#8ea3ae");
    x.fillStyle = base;
    x.fillRect(0, 0, 420, 240);
    let seed = 5;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) % 1e4) / 1e4;
    for (let i = 0; i < 46; i++) {
      const X = rnd() * 420,
        Y = 110 + rnd() * 90,
        r = 24 + rnd() * 40,
        p = x.createRadialGradient(X, Y, 0, X, Y, r),
        l = rnd() < 0.4 ? "190,205,212" : "52,72,82";
      p.addColorStop(0, `rgba(${l},.34)`);
      p.addColorStop(1, `rgba(${l},0)`);
      x.fillStyle = p;
      x.fillRect(X - r, Y - r, 2 * r, 2 * r);
    }
  }

  /* ---- where a number comes from ---- */
  function why(c, first) {
    const k = D.sites[c].calls.find((x) => x.first === first),
      s = STORMS.find((x) => x.calls.some((y) => y.site === c && y.first === first)),
      m = sameMornings(c, ...readOn(c, s)),
      top = Math.max(k.ml, ...k.trend.map((t) => t.ml)),
      dl = $("#sheet"),
      got = Object.entries(m).filter(([, v]) => v != null);
    dl.innerHTML = `<div class="in"><button class="x" aria-label="Close">×</button><div><h2>${g(k.ml)}" at ${esc(both(c))}</h2><p class="small">${esc(s.name)}, ${span(k.first, k.last)} morning reports</p></div>
    <div><h3>What each model says for the same mornings</h3><table style="margin-top:8px"><tbody>${got.map(([n, v]) => `<tr><td>${n === "NBM" ? "NBM, NOAA's mix of models" : n === "NWS" ? "The Weather Service" : `${n} runs, average`}</td><td class="n"><b>${amount(v)}</b></td></tr>`).join("")}</tbody></table></div>
    <div><h3>How our number has moved</h3>${k.trend.length > 1 ? `<div class="hist">${k.trend.map((t) => `<div><b>${g(t.ml)}"</b><i style="height:${Math.max(3, (78 * t.ml) / top)}px"></i>${wd(t.day)}${t.pm ? " pm" : ""}</div>`).join("")}</div>` : `<p>This is the first one.</p>`}</div>
    <p>${inline((s.w.sure || "").split("\n")[0])}</p>
    ${location.hash === "#" + s.id ? "" : `<div class="next"><a class="btn" href="#${s.id}">Open the ${esc(s.name)}</a></div>`}</div>`;
    dl.showModal();
    $(".x", dl).onclick = () => dl.close();
  }
  addEventListener("click", (e) => {
    const b = e.target.closest?.("[data-why]"),
      dl = $("#sheet");
    if (b) why(...b.dataset.why.split("|"));
    else if (dl.open && (e.target === dl || e.target.closest("a"))) dl.close();
  });

  /* ---- what the other three pages will hold: everything the live app has, sorted by the question it answers ---- */
  const PLAN = {
    mountains: [
      "Pick a day, see which mountain is best",
      "One day at a time, every mountain side by side: new snow, light, wind and cold. Then each mountain gets its own page under its own drawing.",
      [
        ["Any day, every mountain", [["Alta beside Jackson, any mornings you pick", "New: the trip comparison from the opening screen, for your own dates"], ["Overnight and while lifts run", "New snow split at first chair"], ["Light by the hour", "The sun dots, 9 am to 3 pm"], ["Good days and bad days", "The whole week, one row a mountain"], ["Avalanche danger and the drive", "Beside the mountain they belong to"]]],
        ["Each mountain's page", [["The 3D storm map", "Moves to the top of the page: today it is a link near the bottom"], ["Open and groomed runs, base, percent open", ""], ["Hour by hour", "Snow, wind, temperature"], ["The stake", "The last ten mornings"]]],
        ["On a GO morning", [["The 4 am page takes over the opening screen", "Stakes, still to come, how it'll ski, the drive"]]],
      ],
    ],
    explore: [
      "The workbench: every map and model, yours to dig through",
      "Nothing goes away. It gets sorted by the question it answers, and the mountain and day you picked come along with you.",
      [
        ["Where is the storm?", [["Storm track, total snow, troughs and ridges, jet, storm odds", "One map, any layer, any run"], ["Switch models in place", "New: European, American, AI, NBM with one tap on the same map"], ["Two runs side by side", "New: drag a divider to see what moved between runs, or AI against regular"]]],
        ["How much?", [["Every run as a dot, and every run by day", "The 15-day chart"], ["Snowfall map, any mornings", "With each model's number beside it"], ["How it adds up, and the trend", ""]]],
        ["When?", [["Hour by hour, short range", "The two short-range models: HRRR and Utah's RRFS average"], ["Which days have snow", "Five ensembles"]]],
        ["Pattern and air", [["AI against the regular European", ""], ["Wind aloft, day by day", ""], ["The national centers' outlooks (WPC and CPC)", ""]]],
      ],
    ],
    back: [
      "What fell, and how we did",
      "A storm doesn't vanish when it ends. Its page stays, with what we said beside what fell.",
      [
        ["Past storms", [["We said, it snowed", "Every graded number"], ["What fell", "Every mountain, morning by morning"]]],
        ["Your days", [["Log a ski day", "The form at the end of today's Outlook"], ["Earlier written updates", "What the forecast said at any point"]]],
      ],
    ],
  };
  function plan(k) {
    const [h, p, S] = PLAN[k];
    main.innerHTML = `<section class="wrap chap"><h1 style="max-width:16em">${h}</h1><p class="lede" style="max-width:36em">${p}</p><p>This page isn't built yet. Below is what goes in it. Everything not marked new works today in the <a href="${LIVE}">live app</a>${k === "mountains" ? `, including the <a href="${LIVE}maps/?m=altabird:Alta">3D storm maps</a>` : ""}.</p></section>
  <section class="wrap" style="padding-top:0"><div class="plan">${S.map(([t, v]) => `<section><h2 style="font-size:27px">${t}</h2><ul>${v.map(([a, b]) => `<li><b>${a}</b>${b}</li>`).join("")}</ul></section>`).join("")}</div></section>`;
  }

  /* ---- the thinking behind v2 ---- */
  const IDEAS = [
    ["What was wrong", [
      ["The app is sorted by where the data came from", "State tabs, model sections, map sections. The New Year's storm is told in six places, and no one place tells all of it."],
      ["It's long", "The live app is about 70 phone screens and 11,000 words. The first screen has no snow number on it."],
      ["Every page has its own habits", "Three snow color scales, several ways to write a date, and long notes under each chart."],
    ]],
    ["The rules of v2", [
      ["The storm is the story", "You chase storms, not states or models. Each storm gets one page that holds everything about it."],
      ["One question per page", "Ahead: what's coming, and what do I do? Mountains: where is it good? Explore: let me look myself. Look back: were we right?"],
      ["Every number is a door", "Tap one to see each model for the same mornings and how our number has moved."],
      ["Say it once", "If two places need the same fact, one of them links."],
      ["One clock", "Every day is a morning report, 5 am to 5 am, on every page."],
    ]],
    ["The look", [
      ["A real mountain under the coming sky", "Drawn from the same laser-scanned ground and trees as your storm maps. Clouds thicken and snow falls on the storm days, and far-off days go hazy because we see them less clearly."],
      ["The page is the snow", "White by day, night snow in dark mode. One loud color, patrol red-orange, is kept for our number, the stake and what you have picked."],
      ["The snow stake is the control", "Drag it through the next 15 mornings and the snow piles up behind it."],
    ]],
    ["Big ideas, not built yet", [
      ["The app changes with the day", "On a GO morning your 4 am page becomes the opening screen. While it snows, the stake takes over. The morning after opens on what fell against what we said."],
      ["Storm pages that age", "A page starts as a first hint, fills in as the storm nears, then keeps its grade. By spring you have a season book of storms."],
      ["Slide between two model runs", "Drag a divider across the map to see what moved since yesterday, or AI against regular."],
      ["Trip builder", "Pick any mornings and any mountains and get the Alta or Jackson comparison for them."],
    ]],
    ["Where this goes against what you asked for earlier", [
      ["The Colorado, Utah and Wyoming tabs go away", "Storms and mountains replace them. Each state's take moves into the storm it is about."],
      ["\"Which days have snow\" and the long chart notes leave the main path", "They live in Explore."],
      ["The headline is the whole West summary", "The longer paragraph moves down to \"Why it's stormy\"."],
    ]],
  ];
  const thinking = () => (main.innerHTML = `<section class="wrap chap"><h1>The thinking behind v2</h1><p class="lede" style="max-width:36em">Lead with the storm and the decision. Keep every model and map one tap behind it.</p></section><section class="wrap" style="padding-top:0"><div class="plan">${IDEAS.map(([t, v]) => `<section><h2 style="font-size:27px">${t}</h2><ul>${v.map(([a, b]) => `<li><b>${a}</b>${b}</li>`).join("")}</ul></section>`).join("")}</div></section>`);

  /* ---- start ---- */
  function route() {
    const h = location.hash.slice(1) || "home",
      s = STORMS.find((x) => x.id === h),
      page = PLAN[h] || h === "thinking" ? h : "home";
    $("#sheet").open && $("#sheet").close();
    $$("#nav a").forEach((a) => (a.getAttribute("href") === "#" + page ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")));
    s ? storm(s) : h === "thinking" ? thinking() : PLAN[h] ? plan(h) : home();
    scrollTo(0, 0);
  }
  (async () => {
    try {
      [D, R, STORY] = await Promise.all(["data/app.json", "data/radar.json", "story.json"].map(getJSON));
    } catch (e) {
      main.innerHTML = '<p class="loading">The forecast didn\'t load. Try again in a minute.</p>';
      return console.error(e);
    }
    RUNS = Object.keys(R.runs.European).filter((t) => MODELS3.every((n) => R.runs[n]?.[t]));
    findStorms();
    $("#asof").textContent = `Written ${mt(STORY.from)}, models ${zrun(RUNS[0])}`;
    $("#foot").innerHTML = `<div class="wrap"><p style="font-size:19px"><a href="#thinking"><b>The thinking behind v2</b></a></p><p><b>Test copy of v2.</b> Words from the ${mt(STORY.from, { weekday: "long", hour: "numeric" })} update, re-cut storm by storm. Model runs: ensembles ${zrun(RUNS[0])}, NBM ${zrun(D.runs.nbm.run)}. The live app keeps updating; this copy doesn't.</p><p>Mountains drawn from USGS laser-scanned ground. Models: ECMWF open data (CC BY 4.0) with 9 km fields by Open-Meteo, NOAA, University of Utah. Snow ratio: Veals and others, 2025. Lines: Natural Earth.</p><p>A personal forecast, not an avalanche or road-safety product.</p></div>`;
    addEventListener("hashchange", route);
    route();
    new MutationObserver(() => stageOf?.redraw()).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    document.fonts?.ready.then(() => stageOf?.redraw());
  })();
}
