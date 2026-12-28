/* The story moves the map (Aybars's pick, Dec 28 2026): Home's opening, the storm chasing page and the long range page, all on one clock.
   Everything here is worked out from the files the other pages read. pages.js calls STORY.home() and falls back to the old opening if it throws.
   Nothing listens to scrolling: a part of the story plays when it is pressed (Aybars, Dec 28 2026). Styles: look.css. */
"use strict";
const HOUR = 36e5;

/* ---- our inches on the ground by a given moment: our own numbers only, the same morning totals the 15 mornings show ---- */
const at5 = (d) => {
  const guess = Date.parse(`${d}T12:00Z`); // 5 am standard time
  return guess - (mtHour(guess) - 5) * HOUR;
};

let PILES = null;
function piles() {
  if (PILES?.of === D) return PILES.v;
  const v = Object.fromEntries(
    SITES.map((c) => {
      const pieces = {};
      for (const k of D.sites[c].calls) for (const x of k.split || []) (pieces[plus(mtDay(x.at), 1)] ??= []).push(x);
      return [
        c,
        line(c)
          .filter((m) => m.src === "ours" && m.v > 0)
          .map((m) => {
            const p = (pieces[m.d] || []).sort((a, b) => (a.at < b.at ? -1 : 1)),
              sum = p.reduce((t, x) => t + x.in, 0),
              end = at5(m.d);
            return { d: m.d, v: m.v, end, start: end - 24 * HOUR, half: sum && p.length === 2 ? p[0].in / sum : 0.5, storm: STORMS.findIndex((s) => s.from <= m.d && s.to >= m.d) };
          }),
      ];
    }),
  );
  PILES = { of: D, v };
  return v;
}
/* storm: only the inches of that storm; rate: inches an hour just now */
const sumBy = (c, t, storm = null) =>
  piles()[c].reduce((s, m) => {
    if (storm != null && m.storm !== storm) return s;
    const f = Math.max(0, Math.min(1, (t - m.start) / (m.end - m.start)));
    return s + m.v * (f < 0.5 ? f * 2 * m.half : m.half + (f - 0.5) * 2 * (1 - m.half));
  }, 0);
const rate = (c, t) => (sumBy(c, t + HOUR) - sumBy(c, t - HOUR)) / 2;
const whole = (v) => (v > 0 && v < 0.5 ? "<1" : String(Math.round(v)));
const lastOurs = () => Math.max(...SITES.flatMap((c) => piles()[c].map((m) => m.end)), Date.parse(D.made) + 24 * HOUR);
const NAME = (c) => (c === "CLN" ? "Alta/Snowbird" : D.sites[c].name);

/* ---- one clock for the page ---- */
const CLOCK = { t: 0, min: 0, max: 0, subs: [], timer: 0, wait: 0 };
function setClock(t, from = "") {
  CLOCK.t = Math.max(CLOCK.min, Math.min(CLOCK.max, t));
  CLOCK.subs.forEach((f) => f(CLOCK.t, from));
}
function stopClock() {
  cancelAnimationFrame(CLOCK.timer);
  CLOCK.timer = 0;
  document.querySelectorAll(".playit").forEach((b) => ((b.querySelector("span").textContent = "Play"), b.classList.remove("on")));
}
/* to: stop there and call done(), for one part of the story */
function playClock(speed = 12, to = CLOCK.max, done = null) {
  if (CLOCK.timer) return stopClock();
  if (CLOCK.t >= CLOCK.max - HOUR) setClock(CLOCK.min, "play");
  document.querySelectorAll(".playit").forEach((b) => ((b.querySelector("span").textContent = "Pause"), b.classList.add("on")));
  let last = 0;
  const step = (now) => {
    const dt = last ? Math.min(80, now - last) / 1000 : 0;
    last = now;
    setClock(Math.min(to, CLOCK.t + dt * speed * HOUR), "play");
    if (CLOCK.t >= to) return stopClock(), done?.();
    CLOCK.timer = requestAnimationFrame(step);
  };
  CLOCK.timer = requestAnimationFrame(step);
}
const clockSays = (t) => mt(t, { weekday: "long", month: "short", day: "numeric", hour: "numeric" });
/* The timeline: a real slider under the storms and over the days. */
function timeline({ storms = true } = {}) {
  const span = CLOCK.max - CLOCK.min,
    pct = (t) => (100 * (t - CLOCK.min)) / span,
    days = [];
  for (let d = mtDay(CLOCK.min); at5(d) - 5 * HOUR < CLOCK.max; d = plus(d, 1)) {
    const a = Math.max(0, pct(at5(d) - 5 * HOUR)),
      b = Math.min(100, pct(at5(d) + 19 * HOUR));
    const part = (b - a) / (2400 / (span / HOUR)); // how much of the day is on the line
    if (part > 0.45 || (b >= 100 && part > 0.15 && span < 9 * 24 * HOUR)) days.push(`<button type="button" data-day="${d}" class="${weekend(d) ? "we" : ""}" style="left:${a}%;width:${b - a}%">${part > 0.75 || (part > 0.5 && span < 9 * 24 * HOUR) ? `<i>${wd(d)} </i>` : ""}<b>${num(d)}</b></button>`);
  }
  const bars = STORMS.map((s) => {
    const a = Math.max(0, pct(at5(plus(s.from, -1)))),
      b = Math.min(100, pct(at5(s.to)));
    return b > 1 ? `<a href="#${s.id}" style="left:${a}%;width:${b - a}%" title="${esc(s.name)}"><span>${esc(s.name.replace(/ storm$/, ""))}</span>${/ storm$/.test(s.name) ? "<i> storm</i>" : ""}</a>` : "";
  }).join("");
  return `<div class="x-tl"><button type="button" class="playit"><svg viewBox="0 0 20 20" aria-hidden="true"><path class="p" d="M5 3l12 7-12 7z"/><path class="q" d="M4 3h4v14H4zM12 3h4v14h-4z"/></svg><span>Play</span></button>
  <div class="x-rail">${storms ? `<div class="x-bars">${bars}</div>` : ""}<input type="range" min="0" max="${Math.round(span / HOUR)}" step="0.5" value="0" aria-label="Forecast time"><div class="tdays">${days.join("")}</div></div></div>`;
}
function wireTimeline(speed) {
  const sl = $(".x-tl input");
  if (!sl) return;
  sl.oninput = () => {
    stopClock();
    setClock(CLOCK.min + sl.value * HOUR, "slider");
  };
  $(".playit").onclick = () => playClock(speed);
  document.querySelectorAll(".tdays button").forEach(
    (b) =>
      (b.onclick = () => {
        stopClock();
        setClock(at5(b.dataset.day) + 7 * HOUR, "slider");
      }),
  );
  CLOCK.subs.push((t) => {
    const v = (t - CLOCK.min) / HOUR;
    sl.value = v;
    sl.style.setProperty("--p", `${(100 * v) / sl.max}%`);
    sl.setAttribute("aria-valuetext", clockSays(t));
  });
}

/* ---- the map, drawn at the clock's time, with our inches beside each mountain ---- */
/* counted(): called by maps.js in place of its plain names */
function counted(ctx, to, say, L) {
  const face = getComputedStyle(document.body).fontFamily,
    put = (s, x, y, size, weight, align, fill) => {
      ctx.font = `${weight} ${size}px ${face}`;
      ctx.textAlign = align;
      ctx.textBaseline = "middle";
      ctx.lineJoin = "round";
      ctx.strokeStyle = L.halo;
      ctx.lineWidth = 5;
      ctx.strokeText(s, x, y);
      ctx.fillStyle = fill;
      ctx.fillText(s, x, y);
      return ctx.measureText(s).width;
    },
    dot = (x, y) => {
      ctx.beginPath();
      ctx.arc(x, y, 5, 0, 7);
      ctx.fillStyle = "#fff";
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = "#17181b";
      ctx.stroke();
    },
    wide = ctx.canvas.clientWidth,
    phone = wide < 560,
    big = Math.max(22, Math.min(38, wide / 46)),
    small = phone ? 12.5 : Math.max(14, big * 0.5);
  for (const [n, lo, la] of PLACES) {
    const [x, y] = to(lo, la),
      [v, on] = say(n === "Alta" ? "CLN" : "JHRV"),
      w = v ? put(v, x - 13, y, big, 800, "right", on ? "#fff" : "#d9dbde") : 0;
    put(n, x - 13 - (w ? w + 8 : 0), y + (w ? big * 0.08 : 0), small, 650, "right", L.ink);
    dot(x, y);
  }
  const C = { Steamboat: "STORM", "Winter Park": "CABTP", "A-Basin": "SCEC2", Copper: "CO070", Highlands: "SMASS" },
    P = COLORADO.map(([n, lo, la]) => [n, ...to(lo, la)]),
    row = big * (phone ? 0.74 : 0.82),
    mid = P.reduce((t, p) => t + p[2], 0) / P.length,
    left = Math.max(...P.map((p) => p[1])) + (phone ? 12 : 26),
    sz = big * (phone ? 0.64 : 0.72),
    any = P.some(([n]) => say(C[n])[0]),
    col = any ? sz * 1.75 : 0;
  P.forEach(([n, x, y], i) => {
    const ty = mid + (i - 2) * row;
    for (const [c, lw] of [
      [L.halo, 3],
      ["#fff", 1.2],
    ]) {
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineTo(left - 5, ty);
      ctx.strokeStyle = c;
      ctx.lineWidth = lw;
      ctx.stroke();
    }
  });
  P.forEach(([n, x, y], i) => {
    const ty = mid + (i - 2) * row,
      [v] = say(C[n]);
    if (v) put(v, left + col - 7, ty, sz, 800, "right", "#fff");
    put(n, left + col, ty, small, 650, "left", L.ink);
    dot(x, y);
  });
}
/* A canvas that follows the clock. layer(): the map wanted now. */
function follow(cv, view, layer = () => "track") {
  let want = null,
    busy = false,
    shown = null;
  const draw = async (t) => {
    want = t;
    if (busy || !cv.clientWidth) return;
    busy = true;
    while (want != null && cv.isConnected && cv.clientWidth) {
      const q = want;
      want = null;
      try {
        if (layer() !== "track") shown = await drawFlow(cv, layer(), 0, q, cv.model || "phys");
        else {
          const g = await trackOf("data/"),
            run = Date.parse(g.run),
            hs = g.frames.map((f) => f.h),
            hour = Math.max(hs[0], (q - run) / HOUR),
            k = Math.max(0, hs.findLastIndex((h) => h <= hour));
          cv.count = (c) => {
            const v = sumBy(c, q);
            if (cv.fell?.()) return line(c)[0].src === "fell" ? [`${whole(line(c)[0].v || 0)}"`, line(c)[0].v > 0] : [null, false];
            return [`${whole(v)}"`, rate(c, q) > 0.05];
          };
          shown = await drawTrack(cv, view, k, null, "data/", k + 1 < hs.length ? Math.min(1, (hour - hs[k]) / (hs[k + 1] - hs[k])) : 0);
          for (let i = k + 1; i < Math.min(k + 9, g.frames.length); i++) for (const f of [rainPicture(g, i), hourLines(g.frames[i])]) f.catch(() => {});
        }
        if (want == null) cv.dataset.drawn = layer();
      } catch (e) {
        if (cv.clientWidth) console.error(e); // put away while its files were on the way
      }
      await new Promise(requestAnimationFrame);
    }
    busy = false;
  };
  cv.onpointermove = cv.onpointerdown = (e) => {
    const r = cv.getBoundingClientRect(),
      q = shown?.read(e.clientX - r.left, e.clientY - r.top);
    q ? show(e, q) : hide();
  };
  cv.onpointerleave = hide;
  CLOCK.subs.push(draw);
  draws.push(() => draw(CLOCK.t));
}
const WHOSE = () => `Color is the European model's ${zrun(D.track || D.made)} run. Inches are ours, adding up from this morning.`;
const mapKey = () =>
  `<p class="mapkey"><span><i style="background:linear-gradient(90deg,#c6e0f0,#557ca1,#3a3189,#781693)"></i>Snow</span><span><i style="background:linear-gradient(90deg,#b4e09e,#379b41,#10682d)"></i>Rain</span><span><i style="background:linear-gradient(90deg,#ffc9aa,#e45a3d,#98191f)"></i>Sleet or ice</span><span class="whose">${WHOSE()}</span></p>`;


/* ---- the update's words as chapters, each with the hours it is about ---- */
const MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");
/* "01-02" in the year that puts it nearest today */
const nearYear = (md2) => [-1, 0, 1].map((k) => `${+D.today.slice(0, 4) + k}-${md2}`).sort((a, b) => Math.abs(day(a) - day(D.today)) - Math.abs(day(b) - day(D.today)))[0];
/* The days a text names, from today on. A weekday right before its date is that date; "Monday's 5 inches" and a bare name for yesterday name no day ahead. */
function daysIn(text) {
  const names = [0, 1, 2, 3, 4, 5, 6].map((i) => day(plus(D.today, i)).toLocaleDateString("en-US", { weekday: "long" })),
    month = "Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?",
    out = [];
  for (const m of text.matchAll(new RegExp(`\\b(${month})\\.? (\\d{1,2})\\b|New Year['’]s (Day|Eve|morning)|\\b(${names.join("|")})\\b(?!['’]s|(?: morning| afternoon| evening| night)?,? (?:${month})\\b)`, "g"))) {
    if (m[1]) out.push(nearYear(`${String(MONTHS.indexOf(m[1].slice(0, 3)) + 1).padStart(2, "0")}-${m[2].padStart(2, "0")}`));
    else if (m[3]) out.push(nearYear(m[3] === "Eve" ? "12-31" : "01-01"));
    else if (names.indexOf(m[4]) < 6 || out.includes(plus(D.today, 5))) out.push(plus(D.today, names.indexOf(m[4]))); // yesterday's name is six days out only beside the day before it
  }
  return out.filter((d) => d >= D.today && d < plus(D.today, 40));
}
/* The update can say which days each paragraph is about (overview.story: from and to, both days counted, hangs: what the forecast hangs on). Without that they are read
   out of the words, and a paragraph that names no day and no trough or ridge gets no play button. */
const wdl = (d) => day(d).toLocaleDateString("en-US", { weekday: "long" });
function chapters() {
  const now = CLOCK.min,
    told = Array.isArray(D.overview.story) && D.overview.story.length ? D.overview.story.filter((x) => x?.text) : null,
    C = told ? told.map((x) => said(x, now)) : guessed(now);
  C.forEach((c, i) => c.still && !(c.to > c.from) && leadIn(C, i, now));
  C.forEach((c, i) => {
    c.html = markdown(c.p);
    c.fell = !i && !OLD && !c.still && !(c.to > c.from) && new RegExp(`\\b(?:this morning|${wdl(D.today)})['’]s reports?\\b`, "i").test(c.p) && SITES.some((x) => line(x)[0]?.src === "fell"); // about snow already reported
    if (c.fell) c.from = c.to = now;
    c.mute = !(c.to > c.from) && !c.fell;
    if (c.mute) return;
    const a = mtDay(c.from),
      b = mtDay(c.to - 6 * HOUR);
    c.name = c.fell ? "This morning" : c.still ? "What it hangs on" : a >= b ? (a === D.today ? "Today" : wdl(a)) : `${a === D.today ? "Today" : wd(a)} to ${wd(b)}`;
  });
  return C;
}
function said(x, now) {
  const c = { p: x.text, still: !!x.hangs, from: 0, to: 0 };
  if (x.from) {
    c.from = Math.max(now, at5(x.from));
    c.to = Math.min(CLOCK.max, at5(plus(x.to || x.from, 1)));
  }
  return c;
}
/* a part about the pattern, with no days of its own, plays the day and a half before the part it leads to, and that part's first day */
function leadIn(C, i, now) {
  const b = C.slice(i + 1).find((x) => x.from) || C.slice(0, i).findLast((x) => x.from);
  [C[i].from, C[i].to] = b ? [Math.max(now, b.from - 36 * HOUR), Math.min(CLOCK.max, b.from + 24 * HOUR)] : [0, 0];
}
function guessed(now) {
  const C = (D.overview.overall || "")
    .split(/\n\s*\n/)
    .filter((x) => x.trim())
    .map((p) => {
      const d = daysIn(p.replace(/\*\*/g, "")),
        last = [...d].sort().at(-1); // from the first day it names to the latest
      return d.length ? { p, from: Math.max(now, at5(d[0])), to: Math.min(CLOCK.max, at5(plus(last, 1))) } : { p, from: 0, to: 0, still: /\b(?:trough|ridge|low)\b/.test(p) }; // still: about the shape of the pattern, not a day
    });
  C.forEach((c, i) => {
    const next = c.from && C.slice(i + 1).find((x) => x.from > c.from);
    if (next) c.to = Math.min(c.to, next.from);
  });
  return C;
}

/* ---- pieces every Home shares ---- */
const decideWord = (x) => {
  const m = (x.decide || "").match(/(\d{1,2})\/(\d{1,2})(.*)$/),
    d = m && nearYear(`${m[1].padStart(2, "0")}-${m[2].padStart(2, "0")}`),
    rest = m ? m[3].replace(/[.]$/, "") : "";
  return !m ? x.decide || "" : d === D.today ? `Decide today${rest}` : d === plus(D.today, 1) ? `Decide tomorrow${rest}` : `Decide by ${wd(d)} ${md(d)}${rest}`;
};
const daysFrom = (a, b) => {
  const out = [];
  for (let d = a; d <= b; d = plus(d, 1)) out.push(d);
  return out;
};
function picks() {
  const end = mtDay(lastOurs()),
    x = ahead().find((k) => k.open && k.call !== "SKIP" && k.last >= firstMorning() && k.first <= end),
    from = x && firstMorning() < x.first ? x.first : firstMorning(),
    to = x ? x.last : end,
    /* the days beside a number are the ones it covers: a morning of ours we can't split out is left to the models, not counted as none */
    one = (c, a, b, home) => {
      const own = line(c).filter((m) => m.d >= a && m.d <= b && m.src === "ours"),
        L = own.filter((m) => m.v > 0);
      if (!L.length) {
        /* 0" when ours is zero, or NBM's is where we made no call; a dash when we have no number, or one that can't be told apart by morning */
        const days = daysFrom(a, b),
          blur = D.sites[c].calls.some((k) => k.first <= b && k.last >= a && k.ml > 0 && days.some((d) => d >= k.first && d <= k.last && !own.some((m) => m.d === d))),
          dry = own.length || (days.length && days.every((d) => (over(c, "nbm", d, d) ?? 9) < 0.25));
        return { c, home, v: dry && !blur ? 0 : null, when: `${own.length ? days2(own[0].d, own.at(-1).d) : days2(a, b)} reports` };
      }
      return { c, home, v: L.reduce((t, m) => t + m.v, 0), when: home ? `by the ${md(L.at(-1).d)} report` : `${days2(L[0].d, L.at(-1).d)} reports` };
    },
    co = SITES.filter((c) => MTN[c].region === "colorado")
      .map((c) => one(c, firstMorning(), end, true))
      .sort((p, q) => q.v - p.v)[0];
  return [...(x ? x.sites.filter((c) => MTN[c].region !== "colorado") : ["CLN", "JHRV"]).map((c) => one(c, from, to)), co];
}
const pickRow = () => `<div class="x-lead3">${picks().map((k) => `<a href="#${MTN[k.c].slug}"><b>${k.v == null ? "–" : `${g(k.v)}<u>"</u>`}</b><span>${esc(NAME(k.c))}<small>${esc(k.v == null ? "no number of ours yet" : k.when)}</small></span></a>`).join("")}</div>`;
/* Each call with its reason beside it, never behind a press (Aybars): our own sentence for it, and for a trip still being weighed how its case opens.
   A first sentence that opens on inches ("~12\" at Alta over...") is left to the numbers above. No links inside, since the row is one. */
const flat = (s) => inline(cap(s)).replace(/<\/?a\b[^>]*>/g, "");
const callRows = () => {
  const all = ahead(),
    open = all.filter((x) => x.open);
  return all
    .slice(0, 3)
    .map((x) => {
      const [one, more] = sentence(tidy(x.text || "")),
        why = /^(?:about |~)?\d+(?:[–-]\d+)?"/i.test(one) && more ? sentence(more)[0] : one,
        d = decideWord(x) || (x.text || "").match(/[^.!?]*\bI(?:'ll)? decide\b[^.!?]*[.!?]/)?.[0].trim() || "",
        n = open.indexOf(x);
      return `<a class="x-callrow" href="#${n < 0 ? "chase" : `case${n || ""}`}"><span class="sign ${x.call || "none"}">${x.call || "Later"}</span><span><b>${esc(x.where)}, ${esc(x.when)}</b>${why ? `<span class="why">${flat(why)}</span>` : ""}${x.open && x.take[0] ? `<span class="why">${flat(leads(x.take[0]))}</span>` : ""}${d ? `<small>${esc(d.replace(/[.]?$/, "."))}</small>` : ""}</span></a>`;
    })
    .join("");
};
/* a paragraph's bold opening and the sentence after it, or its first sentence */
const leads = (p) => {
  const [a, b] = sentence(p);
  return /^\*\*[^*]+\*\*$/.test(a) || a.length < 45 ? `${a} ${sentence(b)[0]}`.trim() : a;
};
/* A trip still being weighed keeps its whole case on Home, whatever our call, until it is settled (Aybars, Dec 28 2026). Its numbers are on the storm chasing page. */
const caseHome = () =>
  ahead()
    .filter((x) => x.open)
    .map((x, i) => `<section class="band x-case" id="case${i || ""}"><h2>Still being weighed: ${esc(x.where)}</h2><p class="sub">${esc(x.when)}${x.call ? `. Our call is ${x.call}` : ""}.${decideWord(x) ? ` ${esc(decideWord(x).replace(/[.]?$/, "."))}` : ""}</p><div class="take cols">${x.take.map((p) => `<p>${inline(cap(p))}</p>`).join("")}</div><p class="row"><a class="btn" href="#choice${i || ""}">The numbers behind it, morning by morning</a></p></section>`)
    .join("");
const headline = () => inline(D.overview.headline || opening(D.overview.overall));
const stamp = () => `<p class="x-stamp"><b>${cap(written())}.</b> Maps run to ${mt(D.made, { hour: "numeric", minute: "2-digit" })}.</p>`;
/* Every number still ahead against the last update's, held ones too, so that "nothing else moved" can be read off it. The same reading of updates.changed as pages.js's
   changedTable(): what moved, a first number, one now only for what is still to fall, one for other mornings, one dropped. */
function movedLine() {
  if (OLD) return ""; // the list of changes is the newest update's
  const c = D.updates?.changed,
    why = whyChanged(),
    runs = newerRuns(SITES),
    calls = callMoves(c),
    head = `<h2>What changed${c ? ` since ${mt(c.since)}` : ""}</h2>`,
    notes = `${why ? markdown(why) : ""}${runs}${calls.length ? `<ul class="newcalls">${calls.join("")}</ul>` : ""}`;
  if (!c) return notes ? `<section class="band movedline" id="changed">${head}<div class="say">${notes}</div></section>` : "";
  const start = firstMorning(),
    S = STORMS.filter((s) => s.last >= start),
    at = (x, s) => D.sites[x].calls.find((k) => k.last >= start && shared(k, s)),
    rows = SITES.map((x) => [x, S.map((s) => at(x, s))]).filter(([, v]) => v.some(Boolean)),
    cols = S.filter((_, i) => rows.some(([, v]) => v[i])),
    arrow = (up) => `<svg viewBox="0 0 12 12" aria-hidden="true"><path d="${up ? "M6 1l5 6H8v4H4V7H1z" : "M6 11L1 5h3V1h4v4h3z"}"/></svg>`,
    inches = (k) => (k.left || k.before ? stillToCome(k) : k.ml);
  let moved = 0,
    all = 0;
  const cell = (x, k, s) => {
    /* no number of ours: 0" where the models are dry too, a dash where they aren't */
    if (!k) return `<td class="none">${over(x, "nbm", s.from < start ? start : s.from, s.to) < 0.5 && over(x, "nbm", s.from < start ? start : s.from, s.to) != null ? '0"' : "–"}</td>`;
    all++;
    const v = inches(k),
      num = `<b>${v == null ? "–" : `${g(v)}"`}</b>`,
      z = (c.numbers || []).find((q) => q.site === x && q.now.some((n) => shared(n, k))),
      now = z?.now.find((n) => shared(n, k)),
      was = z?.was.find((n) => shared(n, now)),
      same = was && was.first === now.first && was.last === now.last,
      fresh = now?.rest && was && !was.rest,
      out = (kind, words) => (moved++, `<td class="${kind}">${num} <em>${words}</em></td>`);
    if (!z || (was && !same && !fresh && was.last === now.last && now.first > was.first)) return `<td>${num} <em>${k.left || k.before ? "still to come" : "same"}</em></td>`; // fewer mornings only because some have been
    if (!was) return out("up", "first number");
    if (fresh) return out("", "still to come");
    if (!same) return out("", `was ${g(was.ml)}" for ${days2(was.first, was.last)}`);
    if (now.ml === was.ml) return out("", "same, new range");
    return out(now.ml > was.ml ? "up" : "down", `${arrow(now.ml > was.ml)}${now.ml > was.ml ? "up" : "down"} from ${g(was.ml)}"`);
  };
  const body = rows.map(([x, v]) => `<tr><th><a href="#${MTN[x].slug}">${esc(NAME(x))}</a></th>${cols.map((s) => cell(x, v[S.indexOf(s)], s)).join("")}</tr>`).join(""),
    gone = (c.numbers || []).filter((q) => !q.now.length).flatMap((q) => q.was.map((k) => `${esc(NAME(q.site))}'s ${g(k.ml)}" for the ${days2(k.first, k.last)} reports`)),
    table = `<div>${rows.length ? `<table><thead><tr><th>Our number</th>${cols.map((s) => `<th>${esc(s.name)}<small>${days2(s.first < start ? start : s.first, s.last)} reports</small></th>`).join("")}</tr></thead><tbody>${body}</tbody></table>` : ""}<p class="small">${moved ? `${howMany(moved) === String(moved) ? moved : cap(howMany(moved))} of ${all} numbers moved. ${moved < all ? "The rest are where they were." : ""}` : gone.length ? "" : "None of our numbers moved."}${gone.length ? ` We no longer have a number for ${listed(gone)}.` : ""}</p></div>`;
  const still = !moved && !gone.length && !notes;
  return `<section class="band movedline" id="changed">${head}${
    still ? `<p class="sub">Nothing. Every number and call of ours is where it was.</p>${rows.length ? `<details class="why15"><summary>See the numbers</summary><div class="x-moved solo">${table}</div></details>` : ""}` : `<div class="x-moved${notes ? "" : " solo"}">${notes ? `<div class="say">${notes}</div>` : ""}${table}</div>`
  }</section>`;
}
const mornings15 = (sub) => `<h2>The next 15 mornings</h2><p class="sub">${sub || "New snow on each morning's 5 am report. Pick a storm or a mountain to go further in."}</p>${matrix().replace(whereInchesStop(), (x) => (x ? `<details class="why15"><summary>Why Colorado's inches stop first</summary>${x}</details>` : ""))}`;
const after15 = () => {
  const L = (D.overview.long || "").trim().split(/\n\s*\n/),
    P = PLUME,
    t = P?.runs[0];
  if (!L[0]) return "";
  P?.over(t);
  return `<section class="band beyond"><div class="x-next"><div><h2>And after that</h2><p class="lead">${inline(L[0])}</p>${L.at(-1) !== L[0] ? `<p>${inline(L.at(-1))}</p>` : ""}<p class="row"><a class="btn big" href="#long">Open the long range</a></p></div>
  ${P ? `<div class="x-fig15"><h3>The next 15 days</h3>${Object.entries(P.PLACE).map(([c, n]) => `<p><b>${P.end(t, c, 0.25)} to ${P.end(t, c, 0.75)}"</b><span>${n}<small>half the model runs. ${P.r.places[c].usual}" is a normal 15 winter days</small></span></p>`).join("")}</div>` : ""}</div></section>`;
};


/* ---- the story as parts to press: each plays its own days on the map and stops there ---- */
const ICON = `<svg viewBox="0 0 20 20" aria-hidden="true"><path class="p" d="M5 3l12 7-12 7z"/><path class="q" d="M4 3h4v14H4zM12 3h4v14h-4z"/></svg>`;
const partsHtml = (C, head) => `<div class="x-parts"><div class="x-phead"><h2>${head}</h2>${C.every((c) => c.mute) ? "" : `<button type="button" class="x-all">${ICON}<span>Play it all</span></button>`}</div>${C.every((c) => c.mute) ? "" : `<p class="x-hint">Press any part to play those days on the map.</p>`}
${C.map((c, i) => `<article class="x-part${c.mute ? " mute" : ""}" data-i="${i}">${c.mute ? "" : `<button type="button" class="x-go" aria-label="Play this part: ${esc(c.name)}">${ICON}<span>${esc(c.name)}</span></button>`}<div class="txt">${c.html}</div><i class="x-prog" aria-hidden="true"></i></article>`).join("")}</div>`;
/* show(c, i): get the map ready for that part. Nothing here listens to scrolling (Aybars, Dec 28 2026). */
function wireParts(C, show, speed = 9) {
  const els = [...document.querySelectorAll(".x-part")],
    nextUp = $(".x-nextup"),
    all = $(".x-all"),
    calm = matchMedia("(prefers-reduced-motion: reduce)").matches,
    after = (i) => C.findIndex((c, j) => j > i && !c.mute), // the next part that plays
    idleAll = () => all && (all.classList.remove("on"), (all.querySelector("span").textContent = "Play it all"));
  let cur = -1,
    chain = 0;
  const light = (i) => {
    if (i === cur) return;
    cur = i;
    els.forEach((e, j) => (e.classList.toggle("on", i === j), e.style.setProperty("--done", "0%")));
    show(C[i], i);
  };
  const ended = () => {
    els[cur]?.classList.remove("playing");
    const n = after(cur);
    if (chain && n > 0) CLOCK.wait = setTimeout(() => play(n), 1100);
    else {
      chain = 0;
      idleAll();
    }
    nextUp.hidden = n < 0 || !!chain;
    if (n > 0) nextUp.querySelector("b").textContent = C[n].name;
  };
  const halt = () => {
    clearTimeout(CLOCK.wait);
    chain = 0;
    stopClock();
    idleAll();
    els.forEach((e) => e.classList.remove("playing"));
  };
  const play = (i, on = false) => {
    clearTimeout(CLOCK.wait);
    if (CLOCK.timer) stopClock();
    light(i);
    nextUp.hidden = true;
    els.forEach((e, j) => e.classList.toggle("playing", i === j));
    /* the whole map in sight: near the end of the story it has slid up under the header */
    const up = $(".x-stick").getBoundingClientRect().top - 70;
    if (up < -4 && innerWidth > 1000) scrollBy({ top: up, behavior: calm ? "auto" : "smooth" });
    else if (chain && innerWidth <= 1000) (els[i].style.scrollMarginTop = `${$(".x-beside").offsetHeight + 6}px`), els[i].scrollIntoView({ block: "start", behavior: calm ? "auto" : "smooth" }); // the words being played stay under the map
    const c = C[i];
    if (!on || CLOCK.t >= c.to - HOUR || CLOCK.t < c.from) setClock(c.from, "part");
    if (c.to - c.from < HOUR) CLOCK.wait = setTimeout(ended, chain ? 2600 : 0);
    else if (calm) (setClock(c.to, "part"), ended());
    else playClock(speed, c.to, ended);
  };
  const press = (i) => {
    const going = els[i].classList.contains("playing") && CLOCK.timer;
    if (going) return halt();
    const half = i === cur && CLOCK.t > C[i].from && CLOCK.t < C[i].to - HOUR;
    halt();
    play(i, half);
  };
  els.forEach(
    (e, i) =>
      (e.onclick = (ev) => {
        if (C[i].mute || ev.target.closest("a") || String(getSelection())) return;
        press(i);
      }),
  );
  if (all) all.onclick = () => {
    if (chain) return halt();
    halt();
    chain = 1;
    all.classList.add("on");
    all.querySelector("span").textContent = "Stop";
    play(after(-1));
  };
  nextUp.onclick = () => press(after(cur));
  /* the map's own Play goes on from where the slider is, inside a part about the pattern's shape it stays in that part */
  $(".playit").onclick = () => {
    if (CLOCK.timer) return halt();
    const c = C[cur];
    if (c?.still) return play(cur, true);
    halt();
    nextUp.hidden = true;
    playClock(speed + 2);
  };
  CLOCK.subs.push((t, from) => {
    if (from === "start") return;
    const own = els[cur]?.classList.contains("playing");
    const now = C.findLastIndex((c) => !c.still && !c.mute && c.from <= t);
    if (!own && !C[cur]?.still && now >= 0) light(now);
    if (from === "slider") (els.forEach((e) => e.classList.remove("playing")), clearTimeout(CLOCK.wait), (nextUp.hidden = true));
    const c = C[cur];
    if (c) els[cur].style.setProperty("--done", `${Math.max(0, Math.min(100, (100 * (t - c.from)) / (c.to - c.from || 1)))}%`);
  });
}


/* ---- Home ---- */
let TOLD = [];
function storyHome() {
  piles();
  CLOCK.min = Date.parse(D.made);
  CLOCK.max = lastOurs();
  CLOCK.t = CLOCK.min;
  const C = (TOLD = chapters());
  return `<section class="x-read"><div class="mast">${oldWords()}${looked()}<h1>${headline()}</h1><div class="x-under">${stamp()}${OLD ? "" : `<a class="x-jump" href="#changed">What changed</a>`}</div></div>
  <div class="tops">${pickRow()}<div class="x-calls">${callRows()}</div></div>
  <div class="x-beside"><div class="x-stick"><div class="nowline"><b></b><span></span></div><div class="x-frame"><canvas role="img" aria-label="Weather map; our inches beside each mountain add up as it plays"></canvas></div>${timeline({ storms: false })}<button type="button" class="x-nextup" hidden>Next: <b></b>${ICON}</button>${mapKey()}</div></div>
  <div class="tale">${partsHtml(C, "How it plays out")}<p class="small x-whose">${WHOSE()}</p></div></section>
  ${caseHome()}
  ${movedLine()}
  <section class="band" id="days15">${mornings15()}</section>${after15()}`;
}
const SHAPEKEY = `<span><i style="background:linear-gradient(90deg,#3f6fb5,#a9c4e4)"></i>Trough, storms</span><span><i style="background:linear-gradient(90deg,#f0b59c,#c9583a)"></i>Ridge, dry</span>`;
function storyStart() {
  const cv = $(".x-read canvas"),
    says = $(".nowline"),
    key = $(".x-stick .mapkey"),
    keyWas = key.innerHTML;
  let part = null;
  cv.stageH = () => cv.parentElement.clientHeight;
  cv.fell = () => part?.fell;
  cv.flow = true;
  const layer = () => (part?.still ? "shape" : "track");
  follow(cv, "west", layer);
  const show = (c) => {
    part = c;
    key.innerHTML = layer() === "shape" ? `${SHAPEKEY}<span class="whose">Average of the European model's 51 runs, ${zrun(D.flow.run)}.</span>` : keyWas;
  };
  CLOCK.subs.push((t) => {
    says.firstElementChild.textContent = innerWidth < 700 ? mt(t, { weekday: "short", month: "short", day: "numeric", hour: "numeric" }) : clockSays(t);
    says.lastElementChild.textContent = part?.fell ? "New snow on this morning's reports" : layer() === "shape" ? "Dips and ridges in the jet stream" : "Rain and snow, last 6 hours";
  });
  wireParts(TOLD, show);
}


/* ---- Long range: the same way of reading, over 15 days ---- */
let C15 = [];
function longPage() {
  CLOCK.min = Date.parse(D.made);
  CLOCK.max = Math.min(at5(plus(firstMorning(), 14)), Date.parse(D.flow.run) + 360 * HOUR);
  CLOCK.t = CLOCK.min;
  const P = (D.overview.long || "").split(/\n\s*\n/).filter((x) => x.trim()),
    wk = at5(plus(D.today, 7));
  C15 = P.map((p, i) => {
    const d = daysIn(p),
      late = /second week|\bnext week\b/i.test(p),
      doubt = /don['’]t trust|disagree|\bsplit\b|far apart|part ways/i.test(p);
    let from = d.length ? at5(d[0]) : CLOCK.min,
      to = d.length ? at5([...d].sort().at(-1)) + 24 * HOUR : CLOCK.max;
    if (!i) [from, to] = [CLOCK.min, CLOCK.max];
    else if (late) [from, to] = [wk, CLOCK.max];
    else if (doubt) [from, to] = [at5(plus(D.today, 4)), wk + 24 * HOUR];
    else if (to - from < 30 * HOUR) to = from + 72 * HOUR;
    [from, to] = [Math.max(CLOCK.min, from), Math.min(CLOCK.max, to)];
    return { p, html: markdown(p), from, to, mute: !(to > from), layer: doubt ? "spread" : "shape", name: !i ? "All 15 days" : doubt ? "Where the runs disagree" : late ? "The second week" : `${wd(mtDay(from))} to ${wd(mtDay(to - 6 * HOUR))}` };
  });
  const t = PLUME?.runs[0];
  return `<section class="x-read x-far"><div class="mast"><h1>${inline(sentence(P[0] || "The long range")[0])}</h1><div class="x-under">${stamp()}</div></div>
  <div class="x-beside"><div class="x-stick"><div class="nowline"><b></b><span></span></div><div class="x-frame"><canvas role="img" aria-label="Troughs and ridges, day by day for 15 days"></canvas></div>${timeline({ storms: false })}<button type="button" class="x-nextup" hidden>Next: <b></b>${ICON}</button><p class="mapkey"></p></div></div>
  <div class="tale">${C15.length ? partsHtml(C15, "The pattern") : "<p>No words on the long range in this update.</p>"}</div></section>
  ${t ? `<section class="band"><h2>How much, all 15 days</h2><p class="sub">Every model run is a dot, over the snow it brings by ${wd(mtDay(Date.parse(t) + 360 * HOUR))}, ${md(mtDay(Date.parse(t) + 360 * HOUR))}. Dots piled up mean the runs agree.</p><div id="x-dots15" class="ens2"></div></section>
  <section class="band"><h2>Morning by morning</h2><p class="sub">The likeliest new snow on each report, the range 8 in 10 runs fall in, and how dense it is.</p><div id="x-box15" class="ens2"></div></section>` : ""}
  <section class="band"><h2>The next 15 mornings, all seven</h2><p class="sub">Past our own numbers, Colorado gets a word instead of inches. Press it to see why.</p>${matrix().replace(whereInchesStop(), "")}</section>
  <section class="band"><p class="row"><a class="btn" href="#x-maps">Every map and model</a><a class="btn" href="#x-snow">15 days of snow, in full</a><a class="btn" href="#x-ai">AI against regular</a></p></section>`;
}
const each2 = (f) => `<div class="two">${Object.entries(PLUME.PLACE).map(([c, n]) => `<div class="far">${f(c, n)}</div>`).join("")}</div>`;
function longStart() {
  const cv = $(".x-far canvas"),
    says = $(".nowline"),
    key = $(".x-far .mapkey");
  let part = C15[0] || { layer: "shape" };
  cv.stageH = () => $(".x-far .x-frame").clientHeight;
  cv.flow = true;
  follow(cv, "west", () => part.layer);
  const word = () => {
    key.innerHTML = part.layer === "spread" ? `<span><i style="background:linear-gradient(90deg,#efe7f6,#8a4fb0,#4b1a78)"></i>The darker, the further apart the 51 runs are</span>` : `<span><i style="background:linear-gradient(90deg,#3f6fb5,#a9c4e4)"></i>Trough: stormy, colder</span><span><i style="background:linear-gradient(90deg,#f0b59c,#c9583a)"></i>Ridge: dry, milder</span>`;
    key.innerHTML += `<span class="whose">Average of the European's 51 runs, ${zrun(PLUME?.runs[0] || D.made)}.</span>`;
  };
  word();
  CLOCK.subs.push((t) => {
    says.firstElementChild.textContent = clockSays(t).replace(/,? \d+ [AP]M$/, "");
    says.lastElementChild.textContent = part.layer === "spread" ? "How far apart the runs are" : "Dips and ridges in the jet stream";
  });
  wireParts(C15, (c) => ((part = c), word()), 30);
  if (!PLUME) return;
  const P = PLUME,
    t = P.runs[0],
    a = $("#x-dots15"),
    b = $("#x-box15");
  P.inside(a);
  P.over(t);
  const span = P.reach(t);
  a.innerHTML = each2((c, n) => `<h3 class="place">${n}</h3><p class="lands"><span><b>${P.end(t, c, 0.25)} to ${P.end(t, c, 0.75)}"</b> likely</span><span><b>${Math.round(P.all(t, c, P.LAST))}"</b> average</span><span><b>${P.r.places[c].usual}"</b> a normal 15 winter days</span></p>${P.bars(t, c, ...span)}`);
  b.innerHTML = each2((c, n) => `<h3 class="place">${n}<small>${Math.round(P.all(t, c, P.LAST))}" in all</small></h3>${P.boxes(t, c)}`);
}

/* ---- Storm chasing: the same page in each look ---- */
function board() {
  const start = firstMorning(),
    days = Array.from({ length: 15 }, (_, i) => plus(start, i)),
    col = (d) => Math.max(0, Math.min(15, Math.round((day(d) - day(start)) / 864e5))),
    word = (x) => x.call || "Later",
    opens = ahead().filter((x) => x.open),
    rows = ahead().filter((x) => x.last >= start && (x.open || x.call !== "SKIP")),
    fell = Object.fromEntries(SITES.map((c) => [c, D.sites[c].graded || []])),
    seen = {};
  for (const u of [D, ...(D.updates?.earlier || [])]) for (const L of Object.values(u.decisions || {})) for (const k of L) if (k.to <= D.today) seen[k.site + k.from] ??= k; // newest first: the call as it stood at the end
  const passed = Object.values(seen).filter((k) => k.call === "SKIP").map((k) => {
    const r = (fell[k.site] || []).find((x) => shared({ first: k.from, last: k.to }, x));
    return `<li><b>${esc(NAME(k.site))}, ${days2(k.from, k.to)}.</b> We passed.${r ? ` Our number was ${g(r.ml)}" and ${g(r.got)}" fell.` : ""}</li>`;
  });
  return `<div class="x-board"><div class="bg"><span></span>${days.map((d) => `<span class="${weekend(d) ? "we" : ""}">${wd(d)}<b>${num(d)}</b></span>`).join("")}</div>
  ${rows
    .map((x) => {
      const a = col(x.first),
        b = col(x.last) + 1,
        dd = decideWord(x);
      return `<a class="br" href="#${x.open ? `choice${opens.indexOf(x) || ""}` : MTN[x.sites[0]]?.slug || "mountains"}"><span class="x-who"><span class="sign ${x.call || "none"}">${word(x)}</span><span><b>${esc(x.where)}</b><small>${esc(dd || (x.tier ? cap(x.tier) : ""))}</small></span></span><span class="lane"><i class="${x.call || "none"}" style="--a:${a};--b:${b}"><em>${esc(x.when)}</em></i></span></a>`;
    })
    .join("")}</div>${passed.length ? `<ul class="passed">${passed.join("")}</ul>` : ""}`;
}
/* The case for each trip and the storms below it are the ones pages.js has always made (trip, stormList). */
function chasePage() {
  const trips = ahead().filter((x) => x.open),
    x = trips.find((k) => k.call !== "SKIP") || trips[0],
    d = x && decideWord(x);
  return `<section class="band chase"><h1>${x ? `${esc(x.where)}: ${x.call === "SKIP" ? "our call is to skip it" : esc(d ? d.charAt(0).toLowerCase() + d.slice(1) : x.when)}` : "No trip on the table right now"}</h1>${stamp()}${board()}</section>
  ${trips.map(trip).join("")}
  ${stormList()}`;
}

/* ---- coming and going: pages.js calls these from route() ---- */
window.STORY = {
  home: storyHome,
  /* #choice: older links to a trip's case, which Home used to carry */
  pages: { chase: [chasePage, "chase", "Storm chasing"], ...Object.fromEntries([0, 1, 2].map((i) => [`choice${i || ""}`, [chasePage, "chase", "Storm chasing"]])), long: [longPage, "long", "Long range"] },
  leave() {
    clearTimeout(CLOCK.wait); // the pause between two parts
    stopClock();
    CLOCK.subs = [];
  },
  arrive() {
    const far = !!$(".x-far");
    if (!far && !$(".x-read")) return;
    wireTimeline(far ? 30 : 12);
    far ? longStart() : storyStart();
    setClock(CLOCK.min, "start");
  },
};
