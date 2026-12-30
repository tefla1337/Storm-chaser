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
    if (part > 0.45 || (b >= 100 && part > 0.15 && span < 9 * 24 * HOUR)) days.push(`<button type="button" data-day="${d}" class="${weekend(d) ? "we" : ""}${num(d) > 9 ? " two" : ""}" style="left:${a}%;width:${b - a}%">${part > 0.75 || (part > 0.5 && span < 9 * 24 * HOUR) ? `<i>${wd(d)} </i>` : ""}<b>${num(d)}</b></button>`);
  }
  const bars = STORMS.map((s) => {
    const a = Math.max(0, pct(at5(plus(s.from, -1)))),
      b = Math.min(100, pct(at5(s.to)));
    return b > 1 && b - a > 1 ? `<a href="#${s.id}" style="left:${a}%;width:${b - a}%" title="${esc(s.name)}"><span>${esc(s.name.replace(/ storm$/, ""))}</span>${/ storm$/.test(s.name) ? "<i> storm</i>" : ""}</a>` : "";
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
      const ours = /^<?\d+"$/.test(s); // our inches, in the stake's figures (type.css); a name or a time is in the page's letters
      ctx.font = ours ? `${weight} ${size * (size > 21 ? 1.28 : 1.12)}px StakeFigures, ${face}` : `${weight} ${size}px ${face}`;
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
  if (!C.some((c) => c.hangs)) forked(C);
  C.forEach((c, i) => c.still && !(c.to > c.from) && leadIn(C, i, now));
  C.forEach((c, i) => {
    c.html = markdown(c.p);
    c.fell = !i && !OLD && !c.still && !(c.to > c.from) && new RegExp(`\\b(?:this morning|${wdl(D.today)})['’]s reports?\\b`, "i").test(c.p) && SITES.some((x) => line(x)[0]?.src === "fell"); // about snow already reported
    if (c.fell) c.from = c.to = now;
    c.mute = !(c.to > c.from) && !c.fell;
    if (c.mute) return;
    const a = mtDay(c.from),
      b = mtDay(c.to - 6 * HOUR);
    c.name = c.fell ? "This morning" : c.hangs ? "What it hangs on" : c.still ? "The setup" : a >= b ? (a === D.today ? "Today" : wdl(a)) : `${a === D.today ? "Today" : wd(a)} to ${wd(b)}`;
  });
  return C;
}
function said(x, now) {
  const c = { p: x.text, still: !!x.hangs, hangs: !!x.hangs, show: x.show || [], told: true, from: 0, to: 0 };
  if (x.from) {
    c.from = Math.max(now, at5(x.from));
    c.to = Math.min(CLOCK.max, at5(plus(x.to || x.from, 1)));
  }
  return c;
}
/* An update that doesn't mark it: the sentence that says what the storm comes down to, with the ones on the models right after it, becomes a part of its own, before the rest of its paragraph. */
const FORK = /\b(?:comes? down to|hangs? on|hinges? on|turns? on whether|depends on whether|(?:open|big|real|main) question|question is)\b/i;
function forked(C) {
  const i = C.findIndex((c) => FORK.test(c.p));
  if (i < 0) return;
  const S = [];
  for (let t = C[i].p.trim(), one; t; S.push(one)) [one, t] = sentence(t).length > 1 ? sentence(t).map((x) => x.trim()) : [t, ""];
  const at = S.findIndex((x) => FORK.test(x));
  let end = at + 1;
  while (end < S.length && /\b(?:European|American|Canadian|models?|runs?|members|forecasters)\b/.test(S[end]) && !/\bI have\b/.test(S[end])) end++;
  const part = { ...C[i], p: S.slice(0, end).join(" "), still: true, hangs: true, from: 0, to: 0 };
  if (end >= S.length) return void (C[i] = part);
  C.splice(i, 1, part, { ...C[i], p: S.slice(end).join(" ") });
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
    rest = m ? m[3].replace(/[.]$/, "") : "",
    now = OLD ? asOf() : mtDay(new Date().toISOString()); // by the reader's own day: a page opened after midnight can be from the evening before
  return !m ? x.decide || "" : d === now ? `Decide today${rest}` : d === plus(now, 1) ? `Decide tomorrow${rest}` : `Decide ${/^ by\b/.test(rest) ? "" : "by "}${wd(d)} ${md(d)}${rest}`;
};
const daysFrom = (a, b) => {
  const out = [];
  for (let d = a; d <= b; d = plus(d, 1)) out.push(d);
  return out;
};
/* The large numbers under the headline: the trip being weighed (Alta and Jackson when there is none), then Colorado (the trip's own mountain, or the one with the most), each with every storm of ours still ahead there, one number a
   storm. They were one sum over the trip's days, so a storm just before the trip dropped out and parts of two storms added up to a number we never called (Aybars, Dec 30 2026).
   A storm is one number of ours, said by the days its snow falls and the reports it is on. Under 3" it stands only where the place has nothing larger. */
function picks() {
  const start = firstMorning(),
    end = mtDay(lastOurs()),
    x = ahead().find((k) => k.open && k.call !== "SKIP" && k.last >= start && k.first <= end),
    inCo = (c) => MTN[c].region === "colorado",
    onReports = (a, b) => `${days2(a, b)} report${a === b ? "" : "s"}`,
    storms = (c) => {
      const next = line(c)[0].src === "fell" ? plus(start, 1) : start, // the first morning not reported yet
        L = D.sites[c].calls
          .filter((k) => k.last >= next && !over1(k))
          .map((k) => {
            const begun = !!(k.left || k.before); // partly reported: only what is left of it, on the mornings left
            return { v: k.left?.gap ? null : stillToCome(k) ?? k.ml, k, begun, first: begun && k.first < next ? next : k.first };
          })
          .filter((m) => m.v == null || m.v > 0)
          .sort((p, q) => (p.first < q.first ? -1 : 1));
      const large = L.filter((m) => m.v == null || m.v >= 3);
      return large.length ? large : L.sort((p, q) => q.v - p.v).slice(0, 1);
    },
    said = (c, m) => {
      const [a, b] = fallsOn({ from: m.first, to: m.k.last, starts: plus(m.first, -1), calls: [{ site: c, call: m.k }] });
      return {
        v: m.v,
        falls: m.v == null ? "Can't say" : `${m.begun ? "Still to fall," : "Falls"} ${a === b ? wd(a) : `${wd(a)}–${wd(b)}`}`,
        when: m.v == null ? "a morning's report is missing" : onReports(m.first, m.k.last),
        trip: x && x.sites.includes(c) && !inCo(c) ? (m.k.last < x.first ? "before the trip" : m.first > plus(x.last, 1) ? "after the trip" : "") : "", // the report after the trip holds the snow of its last day
      };
    },
    /* no storm of ours ahead: 0" when ours is zero, or NBM's is where we made no call; a dash when we have no number */
    none = (c, a, b) => {
      const own = line(c).filter((m) => m.d >= a && m.d <= b && m.src === "ours"),
        days = daysFrom(a, b),
        dry = own.length || (days.length && days.every((d) => (over(c, "nbm", d, d) ?? 9) < 0.25));
      return { v: dry ? 0 : null, falls: dry ? "Dry" : "No number yet", when: own.length ? onReports(own[0].d, own.at(-1).d) : onReports(a, b), trip: "" };
    },
    place = (c, a = start, b = end) => {
      const L = storms(c).map((m) => said(c, m));
      return { c, L: L.length ? L : [none(c, a, b)] };
    },
    much = (c) => storms(c).reduce((t, m) => t + (m.v || 0), 0),
    away = x ? x.sites.filter((c) => !inCo(c)) : [],
    co = (x?.sites.some(inCo) ? x.sites : SITES).filter(inCo).sort((p, q) => much(q) - much(p))[0];
  return [...(away.length ? away.map((c) => place(c, start < x.first ? x.first : start, x.last)) : ["CLN", "JHRV"].map((c) => place(c))), place(co)];
}
const pickRow = () =>
  `<div class="x-lead3">${picks()
    .map((p) => `<a href="#${MTN[p.c].slug}" style="--n:${Math.min(3, p.L.length)}"><strong>${esc(NAME(p.c))}</strong>${p.L.map((k) => `<span><b>${k.v == null ? "–" : `${g(k.v)}<u>"</u>`}</b>${esc(k.falls)}<small>${esc(k.when)}</small>${k.trip ? `<small>${k.trip}</small>` : ""}</span>`).join("")}</a>`)
    .join("")}</div>`;
/* Each call with its reason beside it, never behind a press (Aybars): our own sentence for it, and for a trip still being weighed how its case opens.
   A first sentence that opens on inches ("~12\" at Alta over...") is left to the numbers above. No links inside, since the row is one. */
const flat = (s) => inline(cap(s)).replace(/<\/?a\b[^>]*>/g, "");
const sentences = (s) => {
  const out = [];
  for (let r = tidy(s || ""), one; r; ) {
    [one, r] = sentence(r);
    if (/\b(?:Jan|Feb|Mar|Apr|Aug|Sept?|Oct|Nov|Dec|Mon|Tues?|Wed|Thurs?|Fri|Sat|Sun|St|Mt|vs|U\.S)\.$/.test(out.at(-1) || "")) out.push(`${out.pop()} ${one}`); // a date's full stop is no end of a sentence
    else out.push(one);
  }
  return out;
};
const callRows = () =>
  ahead()
    .slice(0, 3)
    .map((x) => {
      const [one = "", next] = sentences(x.text),
        why = /^(?:about |~)?\d+(?:[–-]\d+)?"/i.test(one) && next ? next : one,
        turn = turns(x, `${why} ${x.open && x.take[0] ? leads(x.take[0]) : ""}`),
        named = !!x.open && voices(x)[0].length > 0 && !!verdict(x), // our case stands first here, so the second opinion's name needs its own place
        change = turn ? `<span class="why turn">${flat(named && theirs(x, turn) ? `${verdict(x)} ${turn}` : turn)}</span>` : "",
        ours = tidy(x.text || "").includes(turn); // it stands with the words it came from, ours or the case's
      return `<a class="x-callrow" href="#${caseAt(x)}">${signOf(x)}<span><b>${esc(x.where)}, <span class="whole">${esc(x.when)}</span></b>${why ? `<span class="why">${flat(why)}</span>` : ""}${ours ? change : ""}${x.open && x.take[0] ? `<span class="why">${flat(leads(x.take[0]))}</span>` : ""}${ours ? "" : change}${named && !theirs(x, turn) ? `<span class="why">${flat(verdict(x))}</span>` : ""}${decideLine(x)}</span></a>`;
    })
    .join("");
const signOf = (x) => `<span class="sign ${x.call || "none"}">${x.call || "Later"}</span>`;
/* where a call's row leads: a trip still being weighed to its case on Home, the rest to the storm chasing page */
const caseAt = (x) => {
  const n = ahead()
    .filter((k) => k.open)
    .findIndex((k) => k.when === x.when && k.where === x.where);
  return n < 0 ? "chase" : `case${n || ""}`;
};
const decideLine = (x) => {
  const d = decideWord(x) || (x.text || "").match(/[^.!?]*\bI(?:'ll)? decide\b[^.!?]*[.!?]/)?.[0].trim() || "";
  return d ? `<small>${esc(d.replace(/[.]?$/, "."))}</small>` : "";
};
/* What would change a call, in the words it was written in: the sentence that says so, from the end of its case back to the call's own text. A second opinion's third
   paragraph opens on it (SECOND-OPINION.md, "What to write"). Ours comes before the second opinion's, which never stands without its name. said: what stands above it already. Nothing found, nothing shown. */
const TURNS = /\b(?:would|could|to) (?:turn|change|flip|sway|move) (?:me|my|it|that|this|the call)\b|\bwhat would (?:turn|change|flip)\b|\bchanges? my mind\b|(?:^|\s)(?!(?:you|I|we) )\S+ would have to\b|\bI'd (?:go|change|switch) (?:only )?if\b/i;
/* a case's paragraphs in two voices: our own, then the second opinion's, which opens on "**Second opinion: ...**" and runs to the end */
const voices = (x) => {
  const i = x.take.findIndex((p) => /^\*\*Second opinion/.test(p));
  return i < 0 ? [x.take, []] : [x.take.slice(0, i), x.take.slice(i)];
};
const verdict = (x) => voices(x)[1][0]?.match(/^\*\*[^*]+\*\*/)?.[0] || "";
const theirs = (x, turn) => !!turn && voices(x)[1].some((p) => tidy(p).includes(turn)); // the second opinion's words
function turns(x, said = "") {
  const [own, second] = voices(x),
    T = own.length ? [...own].reverse().concat(x.text || "", [...second].reverse()) : [...second].reverse().concat(x.text || ""),
    hit = T.flatMap(sentences).find((s) => TURNS.test(s)) || (second.length === 3 ? sentences(second[2])[0] : "");
  return hit && !tidy(said).includes(hit) ? hit : "";
}
/* The call that covers one mountain, for the top of its page on a phone (peak.js, pages.js): go or not, its biggest morning here by our number, what would change it and when we
   decide. A GO or a WATCH comes before a call that is off or not made. No call for this mountain, nothing shown. */
function callHere(c) {
  if (OLD) return "";
  const rank = (x) => ({ GO: 0, WATCH: 1 })[x.call] ?? 2,
    x = ahead()
      .filter((k) => k.last >= firstMorning() && (k.sites.includes(c) || (/\bcolorado\b/i.test(k.where) && MTN[c].region === "colorado")))
      .sort((p, q) => rank(p) - rank(q))[0];
  if (!x) return "";
  const best = biggest(line(c).filter((m) => m.d >= x.first && m.d <= x.last && m.d >= firstMorning() && m.src === "ours")),
    turn = turns(x),
    second = verdict(x) && !theirs(x, turn) ? `<span class="why">${flat(verdict(x))}</span>` : "";
  return `<a class="x-callrow x-here" href="#${caseAt(x)}">${signOf(x)}<span><b>${esc(x.where)}, <span class="whole">${esc(x.when)}</span></b>${best.length ? `<span class="why">Biggest morning${best.length > 1 ? "s" : ""} here: ${saidBig(best, (d) => `${wd(d)} ${md(d)}`)}.</span>` : ""}${turn ? `<span class="why">${flat(theirs(x, turn) ? `${verdict(x)} ${turn}` : turn)}</span>` : ""}${second}${decideLine(x)}</span></a>`;
}
/* a paragraph's bold opening and the sentence after it, or its first sentence */
const leads = (p) => {
  const [a = "", b = ""] = sentences(p);
  return /^\*\*[^*]+\*\*$/.test(a) || a.length < 45 ? `${a} ${b}`.trim() : a;
};
/* A trip still being weighed keeps its whole case on Home, whatever our call, until it is settled (Aybars, Dec 28 2026). Its numbers are on the storm chasing page. */
const caseHome = () =>
  ahead()
    .filter((x) => x.open)
    .map((x, i) => `<section class="band x-case" id="case${i || ""}"><h2>Still being weighed: ${esc(x.where)}</h2><p class="sub">${esc(x.when)}${x.call ? `. Our call is ${x.call}` : ""}.${decideWord(x) ? ` ${esc(decideWord(x).replace(/[.]?$/, "."))}` : ""}</p><div class="take cols">${x.take.map((p) => `<p>${inline(cap(p))}</p>`).join("")}</div><p class="row"><a class="btn" href="#choice${i || ""}">The numbers behind it, morning by morning</a></p></section>`)
    .join("");
/* A page's own line, as large as its length allows (type.css): one statement, up to 60 characters, is set largest; longer ones step down. */
const bigLine = (s) => `<h1${s.length > 95 ? ' class="len3"' : s.length > 60 ? ' class="len2"' : ""}>${inline(s)}</h1>`;
/* Home's: the headline's first sentence, large and without its full stop, and whatever follows it at reading size below. */
const headParts = () => {
  const all = D.overview.headline || opening(D.overview.overall) || "",
    [first, rest] = /^\S.*?\b(?:Jan|Feb|Mar|Apr|Aug|Sept?|Oct|Nov|Dec|Mon|Tues?|Wed|Thu(?:rs)?|Fri|Sat|Sun|St|Mt|vs|No|U\.S)\. /.test(sentence(all)[0] + " ") ? [all, ""] : sentence(all);
  return [bigLine(first.replace(/([^.])\.$/, "$1")), rest ? `<p class="x-more">${inline(rest)}</p>` : ""];
};
const headline = () => headParts().join("");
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
/* ---- the story as a stack of cards, one open at a time (Aybars, Dec 28 2026: "one card visible at a time ... layered on top of each other and expand one into the next, and then are clickable").
   A card fills the pane beside the map. What supports a point (a table, a chart, the analysis behind the number) sits between the paragraphs, not under the map. ---- */
const live = (s) => s.last >= firstMorning();
/* the storm a part is about: the one with the most of its falling days in the part's days */
function stormIn(from, to) {
  const a = mtDay(from),
    b = mtDay(to - 6 * HOUR),
    days = (s) => (Math.min(+day(s.falls[1]), +day(b)) - Math.max(+day(s.falls[0]), +day(a))) / 864e5 + 1;
  return STORMS.filter((s) => live(s) && s.calls.length && days(s) > 0).sort((p, q) => days(q) - days(p) || q.calls[0].call.ml - p.calls[0].call.ml)[0];
}
const callAt = (s, c) => s.calls.find((k) => k.site === c)?.call;
/* parts into cards: a part with no days of its own opens the card of the part after it; in an update that names its days, it goes on with the card before it */
function cards(C) {
  const out = [];
  let held = [];
  C.forEach((c, i) => {
    if (c.told && c.mute && out.length && !held.length) return void out.at(-1).parts.push(i);
    held.push(i);
    if ((c.still && !c.hangs && i < C.length - 1) || (c.mute && !c.hangs && i < C.length - 1)) return;
    out.push({ parts: held });
    held = [];
  });
  if (held.length) out.length ? out.at(-1).parts.push(...held) : out.push({ parts: held });
  for (const [n, k] of out.entries()) {
    const c = C[k.parts.findLast((i) => !C[i].mute) ?? k.parts.at(-1)];
    k.main = c;
    k.hangs = c.hangs;
    k.name = c.name || (n ? "And then" : "Now");
    if (!c.hangs && !c.fell && c.to > c.from) k.storm = stormIn(c.from, c.to);
  }
  /* a storm that runs through two cards is told in the one that has more of its days */
  const days = (k) => (Math.min(k.main.to, +day(plus(k.storm.falls[1], 1))) - Math.max(k.main.from, +day(k.storm.falls[0]))) / 864e5;
  for (const k of out) if (k.storm && out.some((x) => x !== k && x.storm === k.storm && (days(x) > days(k) || (days(x) === days(k) && out.indexOf(x) < out.indexOf(k))))) k.shared = k.storm;
  for (const k of out) if (k.shared) k.storm = null;
  /* what the forecast hangs on is about the storm told next, or the one told before it */
  for (const [n, k] of out.entries()) {
    if (!k.hangs) continue;
    k.storm = (out.slice(n + 1).find((x) => x.storm && !x.hangs) || out.slice(0, n).findLast((x) => x.storm && !x.hangs))?.storm;
    k.forks = forks(k);
  }
  return out;
}
const topCalls = (s) => s.calls.filter((k) => !over1(k.call)).sort((a, b) => (stillToCome(b.call) ?? b.call.ml) - (stillToCome(a.call) ?? a.call.ml));
/* what a closed card says beside its name */
function gist(k) {
  if (k.hangs) {
    const lead = (namedCharts(k)[0] ? namedCharts(k) : chartsFor(k))[0];
    return lead === "lows" && k.forks.low >= 0 ? "Where the low goes" : lead === "mornings" ? "When the snow comes" : k.forks.much ? "How much each model brings" : "Where the models part";
  }
  if (k.storm) return topCalls(k.storm).slice(0, 2).map((x) => `${esc(NAME(x.site))} <b>${g(stillToCome(x.call) ?? x.call.ml)}"</b>`).join(", ");
  const best = SITES.filter((c) => dayRows(k).some((d) => D.sites[c].days?.find((x) => x.d === d)?.tag === "good"));
  return best.length && best.length <= 3 ? `Good at ${listed(best.map((c) => esc(NAME(c))))}` : best.length ? `Good at ${howMany(best.length)} of ${howMany(SITES.length)}` : "";
}
const dayRows = (k) => {
  const c = k.main,
    out = [];
  if (!(c.to > c.from)) return out;
  for (let d = mtDay(c.from); d <= mtDay(c.to - 6 * HOUR) && out.length < 3; d = plus(d, 1)) out.push(d);
  return out;
};
const fig = (title, body, note = "", cls = "") => (body ? `<figure class="x-fig ${cls}"><figcaption>${title}</figcaption>${body}${note ? `<p class="small">${note}</p>` : ""}</figure>` : "");
/* a quiet stretch: how each mountain skis on those days, best first */
function dayFig(k) {
  const days = dayRows(k),
    rank = { great: 0, good: 1, ok: 2, rough: 3 },
    rows = SITES.map((c) => [c, days.map((d) => D.sites[c].days?.find((x) => x.d === d))]).filter(([, v]) => v.some(Boolean));
  if (!rows.length) return "";
  rows.sort((a, b) => (rank[a[1][0]?.tag] ?? 4) - (rank[b[1][0]?.tag] ?? 4));
  return fig(
    `Where it's good ${days.length > 1 ? "on these days" : `on ${fullDay(days[0])}`}`,
    `<table class="x-days"><thead><tr><th></th>${days.map((d) => `<th>${wd(d)}</th>`).join("")}<th></th></tr></thead><tbody>${rows
      .map(([c, v]) => {
        const x = v.find(Boolean);
        return `<tr><th><a href="#${MTN[c].slug}">${esc(NAME(c))}</a></th>${v.map((y) => `<td>${y ? `<b class="x-tag ${y.tag}">${{ ok: "OK" }[y.tag] || cap(y.tag)}</b>` : "–"}</td>`).join("")}<td class="why">${esc(cap((x.why || []).join(", ")))}${x.hi != null ? `<small>${x.lo} to ${x.hi} °F, gusts to ${x.gust} mph</small>` : ""}</td></tr>`;
      })
      .join("")}</tbody></table>`,
  );
}
/* the mornings a number of ours is for, from the next report on: a chart beside it covers the same ones */
const ownDays = (k) => [k.first < firstMorning() ? firstMorning() : k.first, k.last];
/* our number everywhere the storm snows, on one scale */
function numbersFig(s) {
  const all = topCalls(s),
    most = all.filter((k) => k.call.ml >= 3),
    big = most.length ? most : all.slice(0, 1),
    rest = all.filter((k) => !big.includes(k)),
    top = topOf(Math.max(...all.map((k) => k.call.hi)), 4),
    when = (k) => days2(...ownDays(k.call)),
    W = [...new Set(all.map(when))],
    one = W.length === 1;
  if (!all.length) return "";
  return fig(
    one ? `How much, on the ${when(all[0])} reports` : "How much, place by place",
    `<div class="rows">${big.map((k) => row(k.site, k.call, top, [], true)).join("")}</div>`,
    `${rest.length ? `Less than 3": ${rest.map((k) => `${esc(NAME(k.site))} ${g(k.call.ml)}"`).join(", ")}. ` : ""}${one ? "" : `Each is for its own mornings: ${W.map((w) => `${listed(all.filter((k) => when(k) === w).map((k) => esc(NAME(k.site))))} on the ${w} reports`).join("; ")}. `}The line is most likely, the bright bar likely, the darker one possible. A thin line every ${stepOf(top)}", from 0".`,
  );
}
/* when it comes down, half a day at a time, at the two that get the most */
const whenFig = (s) => {
  const two = topCalls(s).slice(0, 2);
  return fig("When it falls, and how it skis", two.map((k) => [k, whenItFalls(k.call, [k.call])]).filter(([, h]) => h).map(([k, h]) => `<div class="x-when"><h4>${esc(NAME(k.site))}</h4>${h}</div>`).join("") + kinds(s));
};
/* the members of all three ensembles for this storm, with our number through them */
const violinFig = (s) => {
  const has = PLUME ? Object.keys(PLUME.PLACE).filter((c) => callAt(s, c) && PLUME.over(PLUME.runs[0], ...ownDays(callAt(s, c)))) : [];
  if (!has.length) return "";
  return fig(
    "What every model run brings",
    `<div class="x-whead"><p class="small">Every dot is one run of the model. Dots piled up mean the runs agree.</p>${has.length > 1 ? `<div class="x-seg" role="group" aria-label="Place">${has.map((c, i) => `<button type="button" data-c="${c}" aria-pressed="${!i}">${esc(NAME(c))}</button>`).join("")}</div>` : ""}</div><div class="x-violin far" data-storm="${s.id}" data-c="${has[0]}"></div>`,
    "",
    "wide",
  );
};
function drawViolins() {
  for (const el of document.querySelectorAll(".x-card.open .x-violin")) {
    const s = STORMS.find((x) => x.id === el.dataset.storm),
      c = el.dataset.c,
      t = PLUME.runs[0],
      k = s && callAt(s, c);
    if (!k || !el.clientWidth || !PLUME.over(t, ...ownDays(k))) continue;
    PLUME.inside(el);
    /* with a report missing we can't say how much of our number is still to come, so it isn't set beside the mornings left */
    const ours = k.left?.gap ? null : stillToCome(k) ?? k.ml;
    el.innerHTML = `<p class="x-ours">${ours == null ? `On the ${days2(...ownDays(k))} reports, without our number: a morning's report is missing, so what is left of it isn't known.` : `<b>Our number: ${g(ours)}"</b>, the line through all three, on the ${days2(...ownDays(k))} reports.`} The models' middle half: ${PLUME.end(t, c, 0.25)} to ${PLUME.end(t, c, 0.75)}".${ours != null && utahStart(c, k) ? " Ours can sit lower, because it starts from Utah's charts, which count less snow." : ""}</p>${PLUME.bars(t, c, ...PLUME.reach(t), ours)}`;
  }
}
/* the analysis behind the numbers: the bullets of the states' Why, each with its bold opening */
const whyOf = (r) => [...(D.states?.[r]?.why || "").matchAll(/^- \*\*(.+?)\*\*\s*(.*)$/gm)].map((m) => ({ r, lead: m[1], rest: m[2] }));
const states = (s) => [...new Set(topCalls(s).filter((k) => k.call.ml >= 3).map((k) => MTN[k.site].region))];
/* the ones about this storm: they name its mornings or its number, and aren't about whether to travel */
function whyStorm(s) {
  const about = (b) => {
    const t = `${b.lead} ${b.rest}`;
    if (/\b(?:SKIP|WATCH|GO)\b|^(?:Confidence|What would change it)/.test(b.lead) || /single runs|families/i.test(b.lead)) return false;
    if (daysIn(t).some((d) => d >= s.from && d <= s.to)) return true;
    return s.calls.some((k) => MTN[k.site].region === b.r && new RegExp(`\\babout ${k.call.ml}"`).test(b.lead));
  };
  return states(s).flatMap((r) => whyOf(r).filter(about).slice(0, 2)).slice(0, 4);
}
/* a bullet out of a state's Why has left its heading behind: when its bold opening names no place there, the place goes in front. Not on a card about what the forecast hangs on, whose bullets are all one state's. The words after it keep their small first letter when the opening runs on into them ("…January 4,** on Tuesday's report") */
const PLACES_IN = { utah: /\b(?:Alta|Snowbird|Utah|Wasatch|Cottonwoods?)\b/, wyoming: /\b(?:Jackson|Tetons?|Wyoming|Rendezvous)\b/, colorado: /\b(?:Colorado|Steamboat|Winter Park|Copper|A-Basin|Arapahoe|Highlands|Snowmass|Aspen|I-70|Park Range|Divide)\b/ };
const bullet = (b, named = true) => {
  const place = named && PLACES_IN[b.r] && !PLACES_IN[b.r].test(b.lead) ? { utah: "Alta/Snowbird", wyoming: "Jackson", colorado: "Colorado" }[b.r] : "";
  return `<p class="x-why"><b>${place ? `${place}: ` : ""}${inline(b.lead)}</b> ${inline(/[.!?:]["”)]?$/.test(b.lead) ? cap(b.rest) : b.rest)}</p>`;
};
/* ---- which map and which charts a card gets. An update can name them (overview.story: "show"); if it doesn't, or what it names has nothing to draw, they are picked from the forecast itself,
   for whatever storm it is (Aybars, Dec 28 2026: "I don't want to be just optimizing this for today's forecast, but for all future forecasts"). ---- */
/* the maps beside the cards: the name an update writes, the layer it draws */
const MAPS = { snow: "track", pattern: "shape", jet: "jet", moisture: "wet", models: "shape" };
/* the snow map tells most stretches. The pattern map tells one about the setup, and a dry one the words explain by a ridge or a trough. */
function mapFor(c) {
  const named = c.show?.find((x) => MAPS[x]);
  if (named) return named;
  if (c.still) return "pattern";
  return !c.fell && !stormIn(c.from, c.to) && /\b(?:ridge|trough|high pressure|split flow)\b/i.test(c.p) ? "pattern" : "snow";
}
const lowsT = (i) => Date.parse(D.lows.run) + D.lows.hours[i] * HOUR;
/* where a low is, by the state lines: the way (north to south, or west to east) the two models are further apart on */
const ZONES = [
  [["North of Utah", (l) => l && l[1] > 42], ["Level with Utah and Colorado", (l) => l && l[1] >= 37 && l[1] <= 42], ["South of Utah and Colorado", (l) => l && l[1] < 37]],
  [["West of Utah", (l) => l && l[0] < -114], ["Over or in line with Utah", (l) => l && l[0] >= -114 && l[0] <= -109], ["East of Utah", (l) => l && l[0] > -109]],
].map((z) => [...z, ["No closed low over the West", (l) => !l]]);
const lowShare = (m, i, f) => m.at[i].filter(f).length / m.n;
/* how far apart the two models' runs are at one time: 0 the same, 1 nothing in common */
function lowApart(i) {
  const [a, b] = Object.values(D.lows.models);
  return ZONES.map((z) => [z.reduce((t, [, f]) => t + Math.abs(lowShare(a, i, f) - lowShare(b, i, f)), 0) / 2, z]).sort((p, q) => q[0] - p[0])[0];
}
/* the half day in a stretch when they part the most over a low, the first that comes near it; -1 when they agree or there is no low to speak of */
function lowAt(from, to) {
  if (!D.lows) return -1;
  const M = Object.values(D.lows.models),
    ok = D.lows.hours.map((_, i) => i).filter((i) => lowsT(i) >= from && lowsT(i) <= to && M.every((m) => lowShare(m, i, Boolean) >= 0.25)),
    most = Math.max(0, ...ok.map((i) => lowApart(i)[0]));
  return most < 0.2 ? -1 : ok.find((i) => lowApart(i)[0] >= 0.8 * most);
}
/* each model's own average for a storm at one place, a morning at a time */
function byModel(s, c) {
  const k = PLUME?.PLACE[c] && callAt(s, c);
  if (!k) return null; // a place this storm has no number for says nothing about it
  const t = PLUME.runs[0],
    days = [];
  for (let [d, end] = ownDays(k); d <= end; d = plus(d, 1)) days.push(d);
  const rows = PLUME.names.map((n) => [n, days.map((d) => (PLUME.over(t, d, d) ? PLUME.mid(n, t, c) : null))]).filter(([, v]) => v.every((x) => x != null));
  return rows.length > 1 && days.length ? { days, rows } : null;
}
/* what the models part on, from the models: the place of the low, the morning the most falls, the amount */
function forks(k) {
  const c = k.main,
    /* over the days it falls, and the half day before */
    w = k.storm ? [+day(k.storm.falls[0]) - 12 * HOUR, +day(plus(k.storm.falls[1], 1))] : [c.from, c.to],
    out = { low: lowAt(...w), time: false, much: false };
  for (const x of k.storm ? Object.keys(PLUME?.PLACE || {}) : []) {
    const B = byModel(k.storm, x);
    if (!B) continue;
    const all = B.rows.map(([, v]) => v.reduce((t, y) => t + y, 0)),
      top = B.rows.map(([, v]) => v.indexOf(Math.max(...v))),
      hi = Math.max(...all);
    if (hi < 3) continue;
    /* a morning is a model's own heaviest only when it stands clear of the ones the others pick */
    if (B.rows.some(([, v], i) => top.some((j) => j !== top[i] && v[top[i]] - v[j] >= Math.max(1.5, 0.25 * all[i])))) out.time = true;
    if (hi - Math.min(...all) >= Math.max(3, 0.25 * hi)) out.much = true;
  }
  return out;
}
const COMPASS = ["north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"];
/* one run's low at any moment, from its places every 12 hours: on the way between two of them, or, with only one (or two too far apart to be the same low), within 3 hours of it */
function lowThen(at, t) {
  const H = D.lows.hours,
    h = (t - Date.parse(D.lows.run)) / HOUR,
    k = H.findLastIndex((x) => x <= h),
    [a, b] = [at[k], at[k + 1]];
  if (a && b && Math.hypot((a[0] - b[0]) * 0.77, a[1] - b[1]) < 11) return a.map((x, i) => x + ((b[i] - x) * (h - H[k])) / (H[k + 1] - H[k]));
  return a && h - H[k] <= 3 ? a : b && H[k + 1] - h <= 3 ? b : null;
}
/* a low in words, from Alta */
function whereLow(l) {
  if (!l) return "no closed low here";
  const y = (l[1] - 40.59) * 69,
    x = (l[0] + 111.64) * 69 * Math.cos((40.6 * Math.PI) / 180),
    far = Math.round(Math.hypot(x, y) / 25) * 25;
  return far < 50 ? "over Alta" : `${far} miles ${COMPASS[Math.round(Math.atan2(x, y) / (Math.PI / 4) + 8) % 8]} of Alta`;
}
function lowsFig(k) {
  const i = k.forks ? k.forks.low : lowAt(k.main.from, k.main.to);
  if (i < 0) return "";
  const M = Object.entries(D.lows.models),
    z = lowApart(i)[1],
    t = lowsT(i),
    pct = (m, f) => Math.round(100 * lowShare(m, i, f));
  return fig(
    `Where each model has the low at ${mt(t, { hour: "numeric" })} ${fullDay(mtDay(t))}`,
    `<table class="x-lows"><thead><tr><th></th>${M.map(([n, m]) => `<th><i class="${n}"></i>${n}<small>${m.n} runs</small></th>`).join("")}</tr></thead><tbody>${z.map(([n, f]) => `<tr><th>${n}</th>${M.map(([x, m]) => `<td><span class="${x}" style="--v:${pct(m, f)}%"></span><b>${pct(m, f)}%</b></td>`).join("")}</tr>`).join("")}${M.every(([, m]) => m.one) ? `<tr class="one"><th>Its main run</th>${M.map(([, m]) => `<td>${cap(whereLow(m.one[i]))}</td>`).join("")}</tr>` : ""}</tbody></table>`,
    "Share of each model's runs. A closed low is one that has pinched off from the jet stream. Without one here, the trough is still open or the low is somewhere else.",
  );
}
/* each model's average a morning at a time, for when they part on the day */
const morningsFig = (s) =>
  fig(
    "Which morning each model picks",
    Object.keys(PLUME?.PLACE || {})
      .filter((c) => callAt(s, c))
      .map((c) => [c, byModel(s, c)])
      .filter(([, B]) => B && B.days.length > 1)
      .map(([c, B]) => {
        const mine = Object.fromEntries(line(c).filter((x) => x.src === "ours").map((x) => [x.d, x.v])),
          most = Math.max(1, ...B.rows.flatMap(([, v]) => v), ...B.days.map((d) => mine[d] || 0)),
          cells = (v) => v.map((x) => `<td style="--v:${Math.round((70 * (x || 0)) / most)}%">${x == null ? "–" : `${whole(x)}"`}</td>`).join("");
        return `<table class="x-morn"><thead><tr><th>${esc(NAME(c))}</th>${B.days.map((d) => `<th>${wd(d)}</th>`).join("")}</tr></thead><tbody>${B.rows.map(([n, v]) => `<tr><th>${esc(n)}</th>${cells(v)}</tr>`).join("")}<tr class="us"><th>Our number</th>${cells(B.days.map((d) => mine[d]))}</tr></tbody></table>`;
      })
      .join(""),
    "New snow on each morning's 5 am report: the average of each model's runs.",
  );
/* a storm big for the place, against that mountain's own past */
function sizeFig(s, asked = false) {
  for (const { site, call } of topCalls(s)) {
    const n = (day(call.last) - day(call.first)) / 864e5 + 1,
      span = n <= 3 ? 3 : n <= 5 ? 5 : 7,
      m = D.sites[site].rarity?.[`${span}-day`];
    if (m && (asked || call.ml >= m.notable)) return fig(`How big is ${g(call.ml)}" for ${esc(NAME(site))}?`, ladder(call, m, span));
  }
  return "";
}
const talkFig = (rs) => {
  const x = (rs.length ? D.experts?.[rs[0]] || [] : []).slice(0, 3);
  return x.length ? fig("What the forecasters say", says(x)) : "";
};
/* the charts an update can name, each the card's own facts drawn */
const CHARTS = {
  days: (k) => dayFig(k),
  amounts: (k) => k.storm && numbersFig(k.storm),
  timing: (k) => k.storm && whenFig(k.storm),
  runs: (k) => k.storm && violinFig(k.storm),
  mornings: (k) => k.storm && morningsFig(k.storm),
  lows: (k) => lowsFig(k),
  size: (k, asked) => k.storm && sizeFig(k.storm, asked),
  forecasters: (k) => talkFig(k.storm ? states(k.storm) : Object.keys(D.regions)) // the state with the most snow,
};
const namedCharts = (k) => [...new Set(k.parts.flatMap((i) => TOLD[i].show || []))].filter((x) => CHARTS[x]);
/* the ones a card gets by itself */
function chartsFor(k) {
  const f = k.forks;
  if (k.hangs) return [f.low >= 0 && "lows", f.time && "mornings", "runs", "forecasters"].filter(Boolean);
  if (!k.storm) return ["days"];
  if (!k.alone) return ["amounts", "timing", "size"];
  const own = forks(k);
  return ["amounts", "timing", "size", own.time && "mornings", "runs"].filter(Boolean);
}
/* what sits between a card's paragraphs, in order: the charts, with the analysis behind the number between them */
function supports(k, words) {
  const named = namedCharts(k),
    draw = (L, asked) => L.map((x) => CHARTS[x](k, asked)).filter(Boolean),
    figs = named.length ? draw(named, true) : [],
    F = figs.length ? figs : draw(chartsFor(k), false);
  let B = [];
  if (words > 1) return F; // the update wrote the detail itself
  if (k.hangs) {
    const r = k.storm ? states(k.storm)[0] : null,
      W = r ? whyOf(r) : [];
    B = [/single runs|families|the models|split/i, /^Confidence/, /^What would change it/].map((x) => W.find((b) => x.test(b.lead))).filter(Boolean);
  } else if (k.storm) B = whyStorm(k.storm);
  B = B.map((b) => bullet(b, !k.hangs));
  return Array.from({ length: Math.max(F.length, B.length) }, (_, i) => [F[i], B[i]]).flat().filter(Boolean);
}
let DECK = [];
function deckHtml(C) {
  TOLD = C;
  C.forEach((c) => (c.map = mapFor(c)));
  DECK = cards(C);
  DECK.forEach((k) => (k.alone = !k.hangs && !DECK.some((x) => x !== k && x.hangs && x.storm === k.storm))); // the violin goes with what the storm hangs on, or here when there is no such card
  return `<div class="x-parts x-deck"><div class="x-phead"><h2>How it plays out</h2>${C.every((c) => c.mute) ? "" : `<button type="button" class="x-all">${ICON}<span>Play it all</span></button>`}</div>
${DECK.map((k, n) => {
  /* the two models' own maps, one above the other: where they part, or where the update asks for them */
  k.main.pair = !!D.lows && (k.main.map === "models" || (k.hangs && k.main.map === "pattern" && !k.main.show?.includes("pattern")));
  if (k.main.pair && k.forks?.low >= 0) {
    const t = lowsT(k.forks.low); // they stop at the time the table is about
    k.main.from = Math.max(CLOCK.min, t - 36 * HOUR);
    k.main.to = Math.min(CLOCK.max, t);
  }
  /* the first words, then a chart, then the next paragraph, and so on to the end of both */
  const lead = k.parts.findLastIndex((i) => C[i] === k.main) + 1,
    more = k.parts.slice(lead).map((i) => part1(C[i], i)),
    S = supports(k, 1 + more.length),
    say = k.parts.slice(0, lead).map((i) => part1(C[i], i)).join("") + Array.from({ length: Math.max(S.length, more.length) }, (_, i) => (S[i] || "") + (more[i] || "")).join("");
  return `<section class="x-card${n ? "" : " open"}" data-n="${n}"><h3><button type="button" class="x-tab" aria-expanded="${!n}"><b>${esc(k.name)}</b><span>${gist(k)}</span></button></h3><div class="x-room"><div class="x-in">${say}${DECK[n + 1] ? `<button type="button" class="x-onward" data-to="${n + 1}">Next: <b>${esc(DECK[n + 1].name)}</b></button>` : ""}</div></div></section>`;
}).join("")}</div>`;
}
const part1 = (c, i) => `<article class="x-part${c.mute ? " mute" : ""}" data-i="${i}">${c.mute ? "" : `<button type="button" class="x-go" aria-label="Play this part: ${esc(c.name)}">${ICON}<span>${c.pair || c.hangs ? "Play it on the map" : `Play ${esc(c.name.replace(/^The/, "the").replace(/^Today/, "today"))}`}</span></button>`}<div class="txt">${c.html}</div><i class="x-prog" aria-hidden="true"></i></article>`;
/* the card just opened, by hand, brought to where it and the map are both in sight; its place is worked out for when the card above it has folded up */
function toCard(n) {
  const els = [...document.querySelectorAll(".x-card")],
    tabs = els.slice(0, n).reduce((t, e) => t + e.querySelector(".x-tab").offsetHeight - 10, 0),
    deck = els[0].getBoundingClientRect().top + scrollY,
    map = $(".x-beside"),
    y = innerWidth > 1000 ? Math.max(map.getBoundingClientRect().top + scrollY - 70, deck + tabs - innerHeight * 0.4) : deck + tabs - map.offsetHeight - 24;
  scrollTo({ top: y, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
}
/* open one card, close the others */
function openCard(n) {
  document.querySelectorAll(".x-card").forEach((e, i) => {
    const on = i === n;
    if (e.classList.contains("open") === on) return;
    e.classList.toggle("open", on);
    e.querySelector(".x-tab").setAttribute("aria-expanded", on);
  });
  drawViolins();
}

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
    const card = els[i].closest(".x-card");
    if (card && !card.classList.contains("open")) openCard(+card.dataset.n);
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
    const card = els[i].closest(".x-card"),
      turned = card && !card.classList.contains("open");
    light(i);
    nextUp.hidden = true;
    els.forEach((e, j) => e.classList.toggle("playing", i === j));
    /* the whole map in sight: near the end of the story it has slid up under the header */
    const up = $(".x-stick").getBoundingClientRect().top - 70;
    if (up < -4 && innerWidth > 1000) scrollBy({ top: up, behavior: calm ? "auto" : "smooth" });
    else if (chain && turned) toCard(+card.dataset.n);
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
  /* On a phone the calls come right under the headline, then the three numbers, so both are on the first screen, and the rest of the headline after them (x-rest; look.css) */
  const [big, more] = headParts(),
    jump = OLD ? "" : `<a class="x-jump" href="#changed">What changed</a>`;
  return `<section class="x-read"><div class="mast">${oldWords()}${big}${more}<div class="x-under">${stamp()}${jump}</div>${looked()}</div>
  <div class="tops">${pickRow()}<div class="x-calls">${callRows() || `<p class="x-nocall">No trip or ski day on the table right now.</p>`}</div></div>
  <div class="x-rest">${more}${looked()}${jump}</div>
  <div class="x-beside"><div class="x-stick"><div class="nowline"><b></b><span></span></div><div class="x-frame x-solo"><canvas role="img" aria-label="Weather map; our inches beside each mountain add up as it plays"></canvas></div><div class="x-duo" hidden></div>${timeline({ storms: false })}<button type="button" class="x-nextup" hidden>Next: <b></b>${ICON}</button>${mapKey()}</div></div>
  <div class="tale">${deckHtml(C)}<p class="small x-whose">${WHOSE()}</p></div></section>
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
  const layer = () => MAPS[part?.map] || "track",
    solo = $(".x-solo"),
    duo = $(".x-duo");
  follow(cv, "west", layer);
  /* What it hangs on: the two models one above the other, each one's main run with the low in every one of its runs as a dot */
  const pair = () => {
    if (duo.firstChild) return;
    duo.innerHTML = [["euro1", "European"], ["amer1", "American"]].map(([m, n]) => `<figure><figcaption><i class="${n}"></i><b>${n}</b><span></span></figcaption><div class="x-frame"><canvas data-model="${m}" data-n="${n}" role="img" aria-label="Troughs and ridges in the ${n} model's main run, and where each of its runs has the low"></canvas></div></figure>`).join("");
    duo.querySelectorAll("canvas").forEach((v) => {
      const M = D.lows.models[v.dataset.n],
        any = M.at.some((x) => x.some(Boolean)),
        tell = v.closest("figure").querySelector("figcaption span");
      v.stageH = () => v.parentElement.clientHeight;
      v.model = v.dataset.model;
      v.flow = true;
      v.look = { lon: -112.5, lat: 38.8, wide: 0.5 };
      v.over = (ctx, to, t) => {
        const near = M.at[0].map((_, m) => lowThen(M.at.map((x) => x[m]), t)).filter(Boolean);
        for (const [lon, lat] of near) {
          const [x, y] = to(lon, lat);
          ctx.beginPath();
          ctx.arc(x, y, 5, 0, 7);
          ctx.fillStyle = v.dataset.n === "European" ? "#c95fc4" : "#17a58b";
          ctx.fill();
          ctx.lineWidth = 1.6;
          ctx.strokeStyle = "#17132b";
          ctx.stroke();
        }
        const L = M.one && lowThen(M.one, t); // its main run, the one the lines are
        if (L) {
          const [x, y] = to(L[0], L[1]);
          ctx.font = "800 26px NationalPark, Arial, sans-serif";
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          ctx.lineWidth = 5;
          ctx.strokeStyle = "#fff";
          ctx.strokeText("L", x, y);
          ctx.fillStyle = "#17132b";
          ctx.fillText("L", x, y);
        }
        tell.textContent = near.length ? `A closed low here in ${near.length} of its ${M.n} runs` : any ? "No closed low here now" : "";
      };
      follow(v, "west", () => "shape");
    });
  };
  /* both maps have to be here, and from the run the table is about; else it stays one map */
  let both = null;
  const ready = () =>
    (both ??= Promise.all(["euro1", "amer1"].map((m) => getJSON(`data/${MODELS[m].file}height.json`))).then(
      (F) => F.every((f) => f.run === D.lows.run),
      () => false,
    ));
  const show = (c, sure = false) => {
    part = c;
    const two = !!(c.pair && D.lows && sure);
    if (c.pair && D.lows && !sure) ready().then((ok) => ok && part === c && cv.isConnected && (show(c, true), setClock(CLOCK.t)));
    solo.hidden = two;
    duo.hidden = !two;
    if (two) pair();
    const any = two && Object.values(D.lows.models).some((m) => m.at.some((x) => x.some(Boolean)));
    if (two) return void (key.innerHTML = `${SHAPEKEY}${any ? `<span class="x-lkey"><i></i><i class="American"></i>One run's low</span><span class="x-lkey"><b>L</b>Main run's low</span>` : ""}<span class="whose">Lines and color: each model's main run, ${zrun(D.lows.run)}.</span>`);
    const L = LAYERS[layer()];
    key.innerHTML =
      layer() === "track"
        ? keyWas
        : `${layer() === "shape" ? SHAPEKEY : `<span><i style="background:linear-gradient(90deg,${L.stops.slice(1).map((x) => x[1]).join(",")})"></i>${L.name}, ${L.key[0].replace("<", "under ")} to ${L.key.at(-1)}</span>`}<span class="whose">${layer() === "wet" ? "Share of the European model's 51 runs with 0.2\" of water or more in a day" : "Average of the European model's 51 runs"}, ${zrun(D.flow.run)}.</span>`;
  };
  CLOCK.subs.push((t) => {
    says.firstElementChild.textContent = innerWidth < 700 ? mt(t, { weekday: "short", month: "short", day: "numeric", hour: "numeric" }) : clockSays(t);
    says.lastElementChild.textContent = part?.fell ? "New snow on this morning's reports" : { shape: "Dips and ridges in the jet stream", jet: "The jet stream, near 34,000 feet", wet: "Where a storm is likely that day" }[layer()] || "Rain and snow, last 6 hours";
  });
  wireParts(TOLD, (c) => show(c)); // not its place in the list, which show() would read as "both maps are here"
  document.querySelectorAll(".x-tab, .x-onward").forEach(
    (b) =>
      (b.onclick = () => {
        const n = +(b.dataset.to ?? b.closest(".x-card").dataset.n),
          first = DECK[n].parts.find((i) => !TOLD[i].mute);
        openCard(n);
        if (first != null) document.querySelector(`.x-part[data-i="${DECK[n].parts.findLast((i) => !TOLD[i].mute)}"] .x-go`).click();
        toCard(n);
      }),
  );
  document.querySelectorAll(".x-fig .x-seg button").forEach(
    (b) =>
      (b.onclick = () => {
        const f = b.closest(".x-fig");
        f.querySelectorAll(".x-seg button").forEach((e) => e.setAttribute("aria-pressed", e === b));
        f.querySelector(".x-violin").dataset.c = b.dataset.c;
        drawViolins();
      }),
  );
  drawViolins();
  draws.push(drawViolins);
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
  return `<section class="x-read x-far"><div class="mast">${bigLine(sentence(P[0] || "The long range")[0].replace(/\.$/, ""))}<div class="x-under">${stamp()}</div></div>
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
/* How our number for each storm has moved, update by update: steadiness is one of the things a trip waits on. */
function steady(c, calls, high) {
  /* the hour an update was written: its own clock time when it has one ("1:15 pm"), or about when that kind comes (app_data.py, "trend") */
  const hour = (t) => {
    const [, h, m, half] = /^(\d+)(?::(\d+))?\s*([ap])m/i.exec(t.at || "") || [];
    return h ? (h % 12) + (m || 0) / 60 + (half.toLowerCase() === "p" ? 12 : 0) : t.mid ? 10 : t.pm ? 16 : 5;
  };
  if (!calls.length) return "";
  const step = [5, 10, 20].find((v) => (high + 1) / v <= 5) || 50,
    top = Math.ceil((high + 1) / step) * step;
  return `<div class="steady">${calls
    .map((k) => {
      const T = k.trend.map((t) => ({ ...t, at: Date.parse(`${t.day}T00:00Z`) + hour(t) * HOUR })),
        w = 330,
        h = 172,
        L = 30,
        d0 = T[0].day,
        days = Math.round((Date.parse(T.at(-1).day) - Date.parse(d0)) / 864e5) + 1,
        x = (ms) => L + ((ms - Date.parse(d0)) / 864e5 / days) * (w - L - 4),
        y = (v) => 16 + (h - 46) * (1 - v / top);
      /* a number at each dot where it moved and at the last one: under the line at a low before a rise, and left out where it would sit on a newer one */
      const said = [];
      for (let i = T.length - 1; i >= 0; i--) {
        if (i < T.length - 1 && T[i - 1]?.ml === T[i].ml) continue;
        const at = { i, x: x(T[i].at), y: y(T[i].ml) + (T[i + 1]?.ml > T[i].ml ? 21 : -10) };
        if (said.every((k) => Math.abs(k.x - at.x) > 21 || Math.abs(k.y - at.y) > 12)) said.push(at);
      }
      const every = Math.ceil(days / 11); // dates a phone has room for
      return `<figure><figcaption><b>${esc(NAME(c))}, ${esc(k.dates.replace(/ morning reports?$/, ""))}</b></figcaption><svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Our number update by update: ${T.map((t) => `${md(t.day)}, ${t.ml} inches`).join("; ")}">${Array.from({ length: top / step + 1 }, (_, i) => i * step)
        .map((v) => `<line class="${v ? "" : "zero"}" x1="${L}" x2="${w}" y1="${y(v)}" y2="${y(v)}"/><text class="d" x="${L - 6}" y="${y(v) + 4.5}" text-anchor="end">${v}"</text>`)
        .join("")}${Array.from({ length: days }, (_, i) => plus(d0, i))
        .map((d, i) => `${i ? `<line class="tick" x1="${x(Date.parse(d))}" x2="${x(Date.parse(d))}" y1="${y(0)}" y2="${y(0) + 5}"/>` : ""}${i % every ? "" : `<text class="d" x="${x(Date.parse(d) + 12 * HOUR)}" y="${h - 9}">${i ? num(d) : md(d)}</text>`}`)
        .join("")}<path d="M${T.map((t) => `${x(t.at)} ${y(t.ml)}`).join("L")}"/>${T.map((t, i) => `<circle cx="${x(t.at)}" cy="${y(t.ml)}" r="${i === T.length - 1 ? 5.5 : 3.5}"><title>${md(t.day)}: ${g(t.ml)}"</title></circle>`).join("")}${said.map((k) => `<text x="${k.x}" y="${k.y}">${g(T[k.i].ml)}"</text>`).join("")}</svg></figure>`;
    })
    .join("")}</div>`;
}
/* The block a trip's case carries: its own storms at every away place, all on one scale so they compare. An update's number for other mornings than the storm has now isn't in trend. */
function held(sites, trip) {
  const mine = (c) => (D.sites[c]?.calls || []).filter((k) => !k.left && k.trend?.length > 1 && k.last >= firstMorning() && k.last >= trip.first && k.first <= trip.last),
    all = sites.flatMap(mine).flatMap((k) => k.trend.map((t) => t.ml));
  return all.length ? `<div class="block"><h3 class="big3">Has our number held?</h3><p class="small">Inches we called for, by the day we called it. Each dot is one update, and the last is our number now. A storm starts over here when its mornings change.</p><div class="holds">${sites.map((c) => steady(c, mine(c), Math.max(...all))).join("")}</div></div>` : "";
}
/* The case for each trip and the storms below it are the ones pages.js has always made (trip, stormList). */
function chasePage() {
  const trips = ahead().filter((x) => x.open),
    x = trips.find((k) => k.call !== "SKIP") || trips[0],
    d = x && decideWord(x);
  return `<section class="band chase">${bigLine(x ? `${x.where}: ${x.call === "SKIP" ? "our call is to skip it" : d ? d.charAt(0).toLowerCase() + d.slice(1) : x.when}` : "No trip on the table right now")}${stamp()}${board()}</section>
  ${trips.map(trip).join("")}
  ${stormList()}`;
}

/* ---- coming and going: pages.js calls these from route() ---- */
window.STORY = {
  held,
  here: callHere,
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
