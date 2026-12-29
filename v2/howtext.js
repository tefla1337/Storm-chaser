/* "How it works": the pages themselves. Every number here is a saved result with its date and count; where each comes from: v2/make/HOW.md. The drawing is in how.js.
   Friends read these pages: nothing personal, no resort's private daily history beyond averages, nothing from behind another provider's sign-in. */
"use strict";
(() => {
  const { fig, key, flow, wipe, pick, rows, units, lines, calc, storms, tally } = HOWDRAW,
    ON = "December 28, 2026",
    B = "#4aa3dc", // a cool series
    O = "#dd8430", // a warm one
    G2 = "#3fae78", // a third
    D2 = "#8d6b57", // what it is held against
    out = (href, t) => `<a href="${href}" target="_blank" rel="noopener">${t}</a>`;

  const CH = [
    ["how-forecast", "How a snow number is made", "Forecast", "From dozens of model runs to one number, a range and honest odds.", "peak/alta-mountain-s.webp"],
    ["how-models", "The models, and what each is for", "Models", "Which ones we read, how far ahead, and which we have caught being wrong.", "peak/steamboat-mountain-s.webp"],
    ["how-grading", "Keeping score", "Grading", "Every call is saved before the storm and graded after it. The misses stay up.", "peak/copper-mountain-s.webp"],
    ["how-tests", "Ideas we put on trial", "Tests", "49 ski beliefs and bright ideas, held up to past winters. A third of them changed something.", "peak/highlands-mountain-s.webp"],
    ["how-maps", "Building the mountains", "Maps", "Airborne laser scans, 2.27 million trees, and rock you could recognize.", "peak/snowbird-mountain-s.webp"],
    ["how-ski", "Snow is not the same as skiing", "Ski days", "Cold and calm, lifts that open late, and the 4 am call.", "peak/jackson-mountain-s.webp"],
    ["how-machine", "The machine behind it", "Machine", "What runs every four minutes, who checks the work, and what breaks.", "peak/abasin-mountain-s.webp"],
    ["how-others", "Beside other forecasts", "Others", "What the big services do better, and what we do differently.", "peak/winterpark-mountain-s.webp"],
    ["how-words", "The words and letters", "Words", "NBM, SWE, SNOTEL and the rest, in plain English.", "peak/mineral-mountain-s.webp"],
  ];
  const menu = (at) => `<nav class="subnav h-menu" aria-label="How it works">${[["how", "", "Overview"], ...CH].map(([h, , s]) => `<a href="#${h}"${h === at ? ' aria-current="page"' : ""}><b>${s}</b></a>`).join("")}</nav>`;
  const head = (at, title, lead, more = "") => `<section class="band head h-head">${menu(at)}<h1>${title}</h1><p class="lead">${lead}</p>${more}</section>`;
  const next = (at) => {
    const i = CH.findIndex(([h]) => h === at),
      n = CH[i + 1] || CH[0];
    return `<section class="band h-next"><a href="#${n[0]}"><small>${i === CH.length - 1 ? "Back to the first chapter" : "Next"}</small><b>${n[1]}</b><span>${n[3]}</span></a><a class="all" href="#how"><small>All chapters</small><b>How it works</b></a></section>`;
  };
  const band = (title, body, cls = "") => `<section class="band ${cls}"><h2>${title}</h2>${body}</section>`;
  const p = (...x) => {
    const t = x.map((t) => `<p class="h-p">${t}</p>`).join("");
    return x.length > 1 ? `<div class="h-text">${t}</div>` : t;
  };
  const facts = (list) => `<dl class="h-facts">${list.map(([n, t]) => `<div><dt>${n}</dt><dd>${t}</dd></div>`).join("")}</dl>`;

  /* ================= overview ================= */
  function overview() {
    const T = tally();
    return `<section class="h-hero"><img src="assets/peak/jackson-mountain.webp" alt="Jackson Hole, drawn from laser scans"><div class="in">${menu("how")}<h1>How it works</h1><p class="lead">A storm forecast for eight mountains. It says its number before the snow falls, leaves every miss on the board, and throws out its own ideas when past winters don't back them.</p></div></section>
    <section class="band tight">${facts([
      [T.n ? `${T.inside} of ${T.n}` : "–", "finished storms that landed inside our range so far. The range aims for 8 in 10."],
      ["Up to 47 winters", "of records behind the tests. Many had only 4 to 6 to go on, and say so"],
      ["2.27 million", "single trees on the 3D maps, each one found by an airplane's laser"],
      ["Every 4 minutes", "a watcher looks for new model runs, all day and all night"],
      ["18 days", `from the first saved file to this page. 398 changes went in by ${ON}`],
    ])}</section>
    ${band("What you're looking at", `<div class="h-screens">${[
      ["home", "The front page", "The story of the week first, then our number for each mountain. Tall figures are always ours, or what fell. A model never gets them.", [["how-forecast", "Where the number comes from"]]],
      ["alta", "A mountain", "Our storm total laid on the real mountain by height, with a range at each spot. Press play and it snows hour by hour.", [["how-maps", "How the picture was made"]]],
      ["map", "Its 3D map", "The same mountain, live. It picks where to start the day and why, or turns into bare ground for scouting.", [["how-ski", "How a ski day is judged"]]],
      ["back", "The report card", "Every finished storm, ours beside the models, misses included.", [["how-grading", "How the scoring works"]]],
    ].map(([k, t, w, l]) => `<div><img src="assets/how-app-${k}.webp" alt="${t}, on a phone" width="585" height="1200" loading="lazy"><h3>${t}</h3><p>${w}</p>${l.map(([h, x]) => `<a class="h-door" href="#${h}">${x}</a>`).join("")}</div>`).join("")}</div>`, "panel")}
    ${band("From a satellite to a ski day", `${p("Everything on the app comes down one path. Governments and universities run the weather models. We collect them as they are posted, reason about the storm the way a good human forecaster would, publish a number, and then wait for a person at the resort to read the stake. What the stake says goes back in at the start.")}${flow(
      [
        ["Collect", [["models", "Weather models", "US, European and AI models, hundreds of runs a day", "src"], ["people", "Forecasters", "Weather Service offices, OpenSnow's writers, a professor's blog", "src"], ["gauges", "Gauges and stakes", "Snow and water already on the ground", "src"]]],
        ["Reason", [["think", "Read the storm", "Big picture, then phases, then which tool to trust for each"], ["number", "Set the number", "Low, most likely, high, and how sure"], ["ski", "Judge the skiing", "Density, wind, light, which lifts will spin"]]],
        ["Decide", [["go", "GO, WATCH or SKIP", "Seven looks a day, each on newer runs", "out"], ["map", "Draw it on the mountain", "Snow by height, wind by slope, where to ski", "out"]]],
        ["Grade", [["stake", "The resort's morning report", "The only judge", "store"], ["score", "Score it", "Ours beside every model's, storm by storm"]]],
        ["Learn", [["trial", "Put the idea on trial", "Rules written first, then past winters opened"], ["rule", "Change the method", "Usually only if it passed. An override is written down"]]],
      ],
      ["models>think", "people>think", "gauges>think", "think>number", "number>ski", "number>map", "ski>go", "go>stake", "stake>score", "score>trial", "trial>rule:passed", "rule>number"],
      "The path of a forecast from models to grading and back"
    )}<p class="small h-hover">Point at a box, or tab to it, to light up everything that feeds it and everything it feeds.</p>`)}
    ${band("The season so far, misses included", `<p class="sub">Each column is one finished storm at one mountain, with the last number we gave before it began. This chart reads the live record, so it changes when the next storm ends.</p>${storms()}${T.worst ? p(`The typical miss is ${T.miss.toFixed(1)}". The worst was ${esc(graded(T.worst.site))} on ${days2(T.worst.first, T.worst.last)}: we said ${g(T.worst.calls.at(-1).ml)}" and ${g(T.worst.got)}" fell. It is far too early to claim we beat anyone, and <a href="#how-grading">the scoring page</a> says where we are losing.`) : ""}`, "panel")}
    ${band("Six things skiers say that past winters didn't back", `<p class="sub">We expected some of these to hold too. The card opens the test.</p><div class="h-myths">${[
      ["An east wind is good for Winter Park.", "It's a bad one.", "With wind from the east side, a forecast inch brought less than half of what it brings on other days.", "t76"],
      ["The biggest storm is the best skiing.", "It was in 7 winters of 20.", "At Alta, the snowiest storm of the winter gave the most good days about as often as luck would.", "t34b"],
      ["The newest model run knows best.", "It's one more vote.", "The average of the last three European runs was closer at every range we tried, by 3 to 8%.", "t32"],
      ["Northwest flow over-delivers at Steamboat.", "0.87\" fell for each inch forecast.", "Better than other winds there, and still short of what was promised.", "t19"],
      ["Alta gets more than Snowbird.", "Within 2% over six winters.", "One snowy morning in six they are 3\" apart or more, and nothing we tried says ahead of time which way.", "t13"],
      ["Wait, a bigger one is coming.", "The bigger one won 44% of the time.", "When a larger storm showed 8 to 12 days out behind a decent near one, the near one brought as much or more 56% of the time. That is too close to call, so no reason by itself to wait.", "t37"],
    ].map(([a, b, c, t]) => `<a href="#how-tests" data-hto="${t}"><q>${a}</q><b>${b}</b><span>${c}</span></a>`).join("")}</div>`)}
    ${band("The chapters", `<div class="h-chapters">${CH.map(([h, t, , w, pic]) => `<a href="#${h}"><img src="assets/${pic}" alt="" loading="lazy"><b>${t}</b><span>${w}</span></a>`).join("")}</div>`, "panel")}
    ${band("What it believes", `<div class="h-beliefs">${[
      ["Say it first", "A number counts only if it was saved before the snow fell. The log can be added to and never edited."],
      ["A range is a promise", "Eight times in ten the snow should land inside it. Ranges that never miss are too wide, and ours may be."],
      ["Write the rules before looking", "Each test says in advance what would count as a yes. A near miss is a no. A person can overrule it, and that is written down."],
      ["\"We can't tell\" is an answer", `${TESTS.filter((t) => t[3] === "dunno").length} of the ${TESTS.length} questions on the tests page end there. It keeps a hunch out of the forecast without pretending it was disproved.`],
      ["Experts are inputs", "We read them, credit them, and write down when we disagree and why."],
      ["Inches aren't the goal", "The question is whether the day will ski well, and whether it's worth the drive."],
    ].map(([a, b]) => `<div><h3>${a}</h3><p>${b}</p></div>`).join("")}</div>`)}
    ${band("Who does the work", p("One skier in Colorado sets the goals and makes every decision that matters: what to build, what to trust, when to go. Claude, an AI model, reads the weather, writes the forecasts and builds the software. A different AI model then checks the changes that matter without being told what the answer should be. The snow does the grading.", "It's a personal project, not a company. It costs nothing to look at, it sells nothing, and it should never be used for avalanche decisions."), "tight")}`;
  }

  /* ================= forecast ================= */
  function forecast() {
    const x = (SEASON?.storms || []).find((s) => s.site === "CLN" && s.first === "2026-12-22");
    return `${head("how-forecast", "How a snow number is made", "Every number you see started as dozens of model runs and ended as three figures: a low, a most likely and a high. Here is every step between.")}
    ${band("Which way a storm goes through", `<p class="sub">The first question is always how far off it is. The tools that are good tomorrow are useless next week, and the other way round.</p>${flow(
      [
        ["A storm shows up", [["storm", "3\" or more", "In NBM, the Weather Service or either ensemble, at any of seven stakes", "src"]]],
        ["How far off?", [["when", "First morning it would be reported", "", "ask"]]],
        ["Where the number starts", [["near", "Average of three", "NBM, HRRR and Utah's RRFS chart, at five resorts"], ["mid", "Middle of two ensembles", "European and American, drawn at the mountain's own height by the University of Utah"], ["far", "A word for the stretch", "Quieter, usual or snowier. Alta and Jackson keep inches under it"]]],
        ["What the place does to it", [["alta", "Alta", "From January: the 15-day chart's middle, or in a warm storm Utah's plus a tenth"], ["wp", "Winter Park", "East wind? Count half"], ["other", "Everyone else", "No fixed correction yet. Judgment only"]]],
        ["Argue with it", [["check", "Second opinions", "NBM, Weather Service, local forecasters, and past storms like it, for how it will ski"], ["range", "Set the range", "Wider the further off it is"]]],
        ["Out", [["log", "Saved to the log", "With the method's version. It can't be edited", "store"], ["odds", "Odds of 6, 12, 18\"", "Worked out from the range, not judged", "out"]]],
      ],
      ["storm>when", "when>near:tomorrow", "when>mid:2 to 9 days", "when>far:10 or more", "mid>alta", "mid>wp", "mid>other", "near>check", "alta>check", "wp>check", "other>check", "check>range", "range>log", "range>odds"],
      "How the forecast number is chosen by how far off the storm is"
    )}`)}
    ${band("Try it: a range becomes odds", `<p class="sub">The app never makes up its odds. They follow from the three numbers by one formula, so you can pull the sliders and get exactly what an update would print.</p>${calc()}${p("The shape is a lognormal curve: snow can't go below zero but it can always surprise you upward, so the high side stretches further than the low side. The low and high are set so that one storm in ten falls under and one in ten goes over. The odds are rounded to 5% and never go past 5 or 95, because nothing about snow is that sure.")}`, "panel")}
    ${x ? band("One storm, start to finish", `<p class="sub">Alta, December 22 and 23, 2026. Our number each day on the way in, the models' numbers on the same days, and then the stake.</p><div class="figs h-one">${closing(x)}</div>${p(`We moved a little and ended at ${g(x.calls.at(-1).ml)}". ${g(x.got)}" fell. The American ensemble spent the week between ${Math.round(Math.min(...x.calls.map((k) => k.amer)))} and ${Math.round(Math.max(...x.calls.map((k) => k.amer)))}", the European between ${Math.round(Math.min(...x.calls.map((k) => k.euro)))} and ${Math.round(Math.max(...x.calls.map((k) => k.euro)))}". The middle of the two was close.`)}`) : ""}
    ${band("Ranges should be wider further out. Ours weren't", `<p class="sub">We took three winters of model forecasts and asked how wide a range had to be to catch 8 of 10. Until December 22, 2026 ours were about the same width at every distance.</p>${rows(
      [
        ["1 to 2 days out", "565 forecasts, 119 wet spells", [{ lo: 0.47, hi: 1.63, c: B, t: "0.47 to 1.63" }]],
        ["3 to 5 days", "823 forecasts, 125 wet spells", [{ lo: 0.34, hi: 1.91, c: B, t: "0.34 to 1.91" }]],
        ["6 to 8 days", "735 forecasts, 121 wet spells", [{ lo: 0.18, hi: 2.26, c: B, t: "0.18 to 2.26" }]],
      ], 3, 0.5, "", { line: [1, ""] })}<p class="small">1 is the forecast itself; 2 is twice as much. So a 10" call 3 to 5 days ahead would need a range of about 3 to 19". Tested on water at mountain gauges, not on snow: ECMWF and GEFS together, read December 22, 2026. Ranges have widened with distance since.</p>`, "panel")}
    ${band("The snow ratio, and the bend we found in it", `${p("Models forecast water. Skiers want inches, and the number between them is the snow ratio: at 10 to 1, an inch of water makes 10 inches of snow. It is the least glamorous number in skiing, and getting it wrong ruins a perfect water forecast.", "Utah's published formula falls in a straight line as it warms. Alta's stake says otherwise: the snow is fluffiest between about 0 and 7 F, and it falls off fast on the warm side. So we fitted the bend on 13 winters and tried it on 7 the fit had never seen. It held, and it went live on December 25.")}${lines(
      ["under 0", "0 to 3", "3 to 9", "9 to 13", "13 to 18", "18 to 21", "21 to 25", "over 25"],
      [["Alta's stake", "var(--ink)", [14.1, 19.2, 17.7, 14.2, 11.7, 9.0, 7.9, 5.6], 1], ["With our bend", B, [16.5, 17.8, 17.6, 14.4, 11.4, 8.7, 7.8, 6.0]], ["Utah's formula", O, [19.0, 17.3, 15.4, 13.7, 12.1, 10.1, 9.2, 7.1]]],
      { lo: 4, hi: 20, by: 4, unit: "", x: "Air temperature about 1,300 feet above the stake, F" })}${key([["var(--ink)", "Measured at Alta's stake"], [B, "With our bend", "dash"], [O, "Utah's formula", "dash"]])}<p class="small">Inches of snow from each inch of water. 798 stake readings, 33 to 185 in a step. The coldest step has only 33.</p>`)}
    ${band("The east wind at Winter Park", `<p class="sub">When the wind over Colorado blows from the east, the plains side of the Divide gets the storm and the ski side gets the leftovers. The models put too much on the ski side anyway. So on those mornings, 3 to 8 days out, we now count half of the ensembles' number.</p><div class="h-two">${fig("What halving would have done to big calls", units([[24, 25, G2, "24 of 25 false calls for 6\" or more would have gone away"], [5, 6, B, "5 of 6 right ones would have stayed. One good morning lost"]]))}${fig("The average miss on those mornings", rows([["As the ensembles said", "", [{ v: 3.49, c: D2, t: '3.5"' }]], ["Counting half", "", [{ v: 1.59, c: G2, t: '1.6"' }]]], 4, 1, '"'))}</div><p class="small">86 forecasts for 37 mornings in 24 spells over six winters. The rule was chosen on these same winters, so the real proof is this one. Live since December 28, 2026.</p>`, "panel")}
    ${band("Seven looks a day, set by the models' clocks", `<p class="sub">Updates used to run at tidy hours. Now each one starts when its news has landed. Mountain time.</p>${clock()}<p class="small">The overnight and midday ones do the full read, and 9:35 adds the forecasters' posts and the resorts' reports. The four short ones read what just landed and change only what it moved. Being tried through January 3, 2027.</p>`)}
    ${band("23 versions of the method, each one stamped", `${p("Every forecast of ours since December 17 carries the version of the method that made it. When the method changes the number goes up, so an improvement can't quietly take credit for old forecasts, and an old mistake can't hide behind new ones. Before a change is approved it is run on a real storm, and the bigger ones are tested on past winters first.")}${versions()}<p class="small">By the day each version started. Some only changed when runs are read, or added a sentence, and still got a stamp. It is also a warning sign: a method that changes this often is hard to grade, and the log says so.</p>`, "panel")}
    ${next("how-forecast")}`;
  }
  const clock = () => {
    const T = [[4.6, "4:35 am", "Overnight ensembles", 128, "big"], [9.6, "9:35 am", "Resort reports, forecasters' posts", 128, "big"], [12.33, "12:20 pm", "New European and American runs", 24, "back"], [13.4, "1:25 pm", "Midday European ensemble", 128, "big"], [16.6, "4:35 pm", "Utah's charts, Weather Service", 84, ""], [18.33, "6:20 pm", "Evening runs", 14, ""], [23.5, "11:30 pm", "Night's first European run", 24, "back"]];
    return `<ol class="h-clock">${T.map(([h, t, w, up, k]) => `<li class="${k}" style="--h:${(h / 24) * 100}%;--up:${up}px"><b>${t}</b><span>${w}</span></li>`).join("")}</ol>`;
  };
  const versions = () => {
    const V = [["Dec 17", 1], ["18", 0], ["19", 0], ["20", 0], ["21", 0], ["22", 5], ["23", 4], ["24", 3], ["25", 0], ["26", 4], ["27", 4], ["28", 2]];
    let n = 0;
    return `<div class="h-ver">${V.map(([d, k]) => `<div>${Array.from({ length: k }, () => `<b>m${++n}</b>`).reverse().join("")}<small>${d}</small></div>`).join("")}</div>`;
  };

  /* ================= models ================= */
  function models() {
    const M = [
      ["NBM", "National Blend of Models", "US Weather Service", "2.5 km", "about 11 days", "The yardstick. Dozens of models blended and corrected. If we can't beat it, we have no reason to exist."],
      ["ECMWF ENS", "European ensemble", "ECMWF, backed by 35 countries", "9 km", "15 days, 51 runs", "Half of our starting number from 2 to 9 days out, and the better half in Colorado."],
      ["GEFS", "American ensemble", "NOAA", "25 km", "16 days, 31 runs", "The other half. Usually the wetter one at Alta and Jackson."],
      ["Utah Snow Ensemble", "Both of the above, at mountain height", "University of Utah", "800 m", "10 days, 82 runs", "Turns coarse rain and snow into what Collins or Rendezvous Bowl would see."],
      ["HRRR", "High-Resolution Rapid Refresh", "NOAA", "3 km", "18 or 48 hours, new every hour", "Timing, wind on top, light. The next morning's snow."],
      ["RRFS", "Rapid Refresh Forecast System", "NOAA", "3 km", "84 hours, small ensemble", "NOAA's newest 3 km model, on trial here since December 14."],
      ["CAIC WRF", "The avalanche center's own model", "Colorado Avalanche Information Center", "2 km", "84 hours", "Read and commented on. Ungraded, so it moves no number yet."],
      ["AIFS, AI GEFS, WeatherNext 2", "AI models that learned weather from decades of it", "ECMWF, NOAA, Google", "about 25 km", "15 days, 51 + 31 + 64 runs", "Agreement and trend. No snow number starts from them alone."],
      ["NWS grid", "What the local office issued", "Five Weather Service offices", "2.5 km", "7 days", "A human forecaster's number, held beside ours and graded with it."],
    ];
    return `${head("how-models", "The models, and what each is for", "No single model is good at mountains. A global model sees the Tetons as a gentle hill. So the work is knowing which one to ask, about what, and how many days ahead.")}
    ${band("What we read", `<div class="h-models">${M.map(([a, b, c, d, e, f]) => `<div><h3>${a}</h3><p class="full">${b}</p><p>${f}</p><dl><dt>Run by</dt><dd>${c}</dd><dt>Grid</dt><dd>${d}</dd><dt>Reach</dt><dd>${e}</dd></dl></div>`).join("")}</div><p class="small">Grid: how far apart the model's points are. Raw global models are read for flow and agreement; for snow totals they are read only after Utah's correction for height.</p>`)}
    ${band("Who gets asked, by how far off the storm is", `<p class="sub">One bar for each tool, over the days when we lean on it.</p>${rows(
      [["HRRR and RRFS", "timing, wind, tomorrow", [{ lo: 0, hi: 2.5, c: B }]], ["NBM", "the yardstick at every range it reaches", [{ lo: 0, hi: 11, c: B }]], ["Weather Service, local writers", "phases, snow level, density", [{ lo: 0, hi: 5, c: B }]], ["Utah Snow Ensemble", "the number and the range", [{ lo: 1, hi: 9, c: B }]], ["Raw and AI ensembles", "is there a storm at all?", [{ lo: 4, hi: 15, c: B }]]],
      15, 3, "")}<p class="small">Days ahead.</p>`, "panel")}
    ${band("European or American? Less of a gap than you've heard", `<div class="h-two">${fig("How much smaller the European's miss was", rows([["Colorado", "95% range 11 to 25", [{ v: 18, c: B }]], ["Jackson", "-1 to 14, so not sure", [{ v: 7, c: B }]], ["Utah", "-10 to 12, so a tie", [{ v: 1, c: B }]]], 25, 5, "%"), { note: "Water at six mountain gauges, 3 to 5 days out: 2,706 forecasts over 127 wet spells, each model first corrected for how dry it usually runs there. Read December 22, 2026." })}<div>${p("Everybody says the European is much better. On mountain water it has been about a tenth better, and nearly all of that is in Colorado.", "When the two disagree, picking a side wasn't shown to be the best move anywhere. Taking the middle beat trusting the American alone. That is why our number starts in the middle.", "Even this year's favorites get the same treatment: the AI ensembles are saved every run, and will be graded when there is enough snow to grade them with.")}</div></div>`)}
    ${band("The newest run is one more vote", `<div class="h-two">${fig("How much closer the average of the last three runs was", rows([["Inside 4 days", "", [{ lo: 3, hi: 4, c: B, t: "3 to 4%" }]], ["6 to 8 days", "", [{ v: 8, c: B }]]], 12, 2, "%"), { note: "Against the newest European run by itself. 1,224 runs, read December 26, 2026." })}<div>${p("A new run lands and everyone's plans swing with it. In the record, the average of the last three runs beat the newest one at every range we tried.", "So one dramatic run moves our number a little. Three in a row that agree move it a lot.")}</div></div>`, "panel")}
    ${band("Do the models warn of a monster? At Alta, sometimes", `<div class="h-two">${fig("One or two days out, how often a day came in far above NBM", units([[3, 10, O, "3 in 10 when both ensembles ran at least a quarter above NBM"], [1, 8, D2, "1 in 8 when they didn't"]]), { note: "784 forecast days. Read December 22, 2026. Alta; close in, Jackson and Colorado showed no clear difference." })}<div>${p("When NBM says a middling day and the ensembles both run well above it, the odds of a huge one more than double at Alta. We save that warning every day and are testing it this winter before it changes anything.", "The other half of the story: across all our places, two in three of the big surprises came with no warning at all. A quiet forecast isn't a promise.")}</div></div>`)}
    ${band("Two weeks out: how much, but not when", `<div class="h-two">${fig("A big storm, 9 to 11 days ahead", rows([["What 4 in 10 model runs say", "", [{ v: 40, c: D2 }]], ["How often it came", "", [{ v: 50, c: B }]], ["Any time of that length", "the usual odds", [{ v: 20, c: D2 }]]], 60, 10, "%"), { note: "Big is 18\" in three days at Alta, 12\" at Jackson. 1,679 windows over six winters, read December 24, 2026." })}<div>${p("The 15-day chart is more honest than its reputation. Past day 8 its amounts ran neither high nor low on average, and when it hinted at a big storm, one came more often than the hint.", "What it can't do is name the day. Where one morning stood out past day 8, it turned out to be the snowiest only 3 times in 10. So the app shows that far out as a lean and a word, and never as a plan.")}</div></div>`, "panel")}
    ${band("A pretty map that reads low in Colorado", `<div class="h-two">${fig("What resorts reported for each 10\" on the plain European snow map", rows([["Winter Park", "", [{ v: 17.5, c: O }]], ["Copper", "", [{ v: 16, c: O }]], ["Steamboat", "", [{ v: 13.5, c: O }]]], 20, 5, '"', { line: [10, "the map"] }), { note: "Storms of 3\" or more in five days, two winters. Read December 26, 2026." })}<div>${p("Maps like this are all over social media. They draw the storm at the model's smoothed-out height, and in Colorado that loses a third of the snow.", "We built a corrected version. It passed 17 of the 18 checks we had set, and failed the one that mattered most: a forecast you could read a number off at Copper, A-Basin and Winter Park. It was not used.")}</div></div>`)}
    ${next("how-models")}`;
  }

  /* ================= grading ================= */
  function grading() {
    const T = tally(),
      G = SEASON?.storms || [];
    const R = [["Snowmass", 12, 1.0, 0.6], ["Winter Park", 12, 1.3, -1.1], ["Steamboat", 14, 1.5, 0.8], ["A-Basin", 7, 2.6, 2.6], ["Alta", 11, 2.7, -2.7], ["Copper", 7, 2.7, -2.1], ["Jackson", 14, 5.2, -1.5]];
    return `${head("how-grading", "Keeping score", "Most forecasts vanish the moment the storm arrives. Ours are saved with a time stamp before it, scored after it by a program, and left where anyone looking at the app can see them.")}
    ${band("The life of one call", `${flow(
      [
        ["Before the storm", [["call", "A number is given", "Low, most likely, high, for named mornings"], ["row", "Row in the log", "Time, method version, who wrote it. Added to, never edited", "store"], ["rivals", "Rivals' rows", "NBM, Weather Service, European, American, same mornings", "store"]]],
        ["The storm", [["fell", "The 5 am report", "Read off the resort's own stake", "src"]]],
        ["Scoring", [["drop", "Set apart", "Kept, shown, not averaged in", "stop"], ["same", "Same stake, same mornings?", "", "ask"], ["score", "Scored by a program", "Miss, lean, in range or not"]]],
        ["Reading it", [["wait", "Counts only", "No claim made", "stop"], ["enough", "20 rows? 5 storms?", "", "ask"], ["say", "Say what it shows", "On this page and in the app", "out"]]],
        ["Feeding back", [["blame", "Was it the forecast or the method?", "One storm proves nothing"], ["trial", "A test on past winters", ""]]],
      ],
      ["call>row", "row>fell", "rivals>fell", "fell>same", "same>score:yes", "same>drop:no", "score>enough", "enough>wait:no", "enough>say:yes", "say>blame", "blame>trial"],
      "How a call is saved and graded"
    )}`)}
    ${G.length ? band(`Said, and what fell`, `<p class="sub">All ${T.n} finished storms, newest first, with the last number before each began. Live from the record.</p>${saidFell([...G].sort((a, b) => (a.last < b.last ? 1 : -1)))}`, "panel") : ""}
    ${G.length ? reportCard(G) : ""}
    ${band("Where we're weak", `<div class="h-two">${fig("Average miss by mountain", rows(R.map(([n, k, m, b]) => [n, `${k} forecasts, leans ${b > 0 ? "high" : "low"} by ${Math.abs(b).toFixed(1)}"`, [{ v: m, c: n === "Jackson" || n === "A-Basin" ? O : B, t: `${m.toFixed(1)}"` }]]), 6, 1, '"'), { note: `Every counted forecast, not only the last before a storm: 77 rows. From the scorecard of ${ON}.` })}<div>${p("<b>Jackson.</b> Our worst place, missing by 5.2\" on average. NBM missed by 5.1\". Nothing we do there has earned its keep yet.", "<b>A-Basin.</b> We say too much every time, by 2.6\" on average, and NBM was closer, even read a few miles off as it was then.", "<b>Alta.</b> We say too little, by 2.7\". That still beat NBM on 9 of 11 forecasts, which says more about NBM than about us.", "<b>Leaving NBM.</b> On the 18 forecasts where we moved well away from it, we ended up closer 9 times and farther 9 times. A coin would do that.", "<b>Too safe.</b> 96% of all rows landed inside their range, where 80% is the aim. Our ranges may be too wide, and a range that never misses isn't telling you much.")}</div></div>`)}
    ${band("How much this proves: not much yet", `${p(`${T.n} storms sounds like a lot. But when one storm crosses Colorado and hits four resorts, that is one lucky or unlucky read counted four times. The 44 rows with 6\" or more come from only 6 separate storms.`, "So the scoring program refuses to draw conclusions. Under 20 rows it prints a count and nothing else. Storms of a foot or more are described and never graded. The first proper readings are dated ahead of time, February 10 and March 10, 2027, so that nobody can peek and stop on a good day.")}`, "panel")}
    ${band("A second forecaster who can't see our answer", `<div class="h-two"><div>${p("Before a big trip is called, a second AI forecaster gets the same weather and none of our reasoning. It writes its own number. Both are logged, and both are graded. If the two are far apart, that is worth knowing before anyone books a flight.", "We tried the same trick on the past: 48 old forecast days, with the outcome hidden. Our forecaster came out level with NBM, 1.6\" against 1.7\" on the average miss, closer on 29 of 80 forecasts and farther on 23. A second round of 60 tried a formula that combines the models. It was no better than NBM and was dropped.")}</div><div>${p("The honest footnote: the dates had been hidden too, and the AI still worked out the right winter in 45 of 48. Weather leaves fingerprints. In the first round it never gave a number for a morning it was scored on. In the second it often remembered the general weather. So a replay can't be called blind, and we don't count it as proof of anything.")}</div></div>`)}
    ${next("how-grading")}`;
  }

  /* ================= tests ================= */
  /* id, topic, the question, verdict kind, what the record said, how much record. kinds: use = it changed something; no = held to its bar and missed; dunno = can't be told apart; know = an answer that changes no number */
  const TESTS = [
    ["t76", "Colorado", "Is an east wind good for Winter Park?", "use", "No. A forecast inch brought 0.39 to 0.48 of what it brings on other days. We now count half.", "six winters, checked on 15 older ones"],
    ["t24", "Alta", "Does snow get steadily denser as it warms?", "use", "No, it bends. Fluffiest between about 0 and 7 F, then falls off fast. The bend held on winters it had never seen.", "13 winters to fit, 7 to check"],
    ["t23", "Alta", "Is the standard snow formula right at Alta?", "use", "About right on small days, too fluffy on wet ones. The chart came down 10%, then got the bend.", "20 winters"],
    ["t16", "Ranges", "Should ranges widen with distance?", "use", "Yes, a lot. Ours were the same width at 2 days and at 8.", "2,123 forecasts"],
    ["t22", "Alta", "Should an Alta total start above Utah's chart?", "use", "January to April, a tenth higher. The two months were picked after looking, and the note says so.", "six winters"],
    ["t45", "Jackson", "Does the 15-day chart run low at Jackson?", "use", "Yes. Raised by 1.23 it holds 0.95 of what fell, not 0.78.", "six winters"],
    ["t52", "In a storm", "Is what's left of a storm our call less what fell?", "use", "No. The newest NBM missed by 3.5\", our leftovers by 5.5\". Closer in 96 storms, farther in 23.", "119 storms"],
    ["t65", "Maps", "Does mid-mountain get what the map says?", "use", "More at Jackson: 0.84 of Rendezvous Bowl, where the map had 0.70. Fixed.", "3,582 mornings"],
    ["t34", "Skiing", "Do cold, calm days ski better?", "use", "At Alta, yes. Called 4 or 5 days ahead, such a day rode better in 57% of pairs and worse in 17%.", "215 fresh days, 13 winters"],
    ["t60", "Skiing", "Do past storms that looked like this one help?", "use", "For how it skied, yes: 21% good after bad matches, 72% after good ones. For inches, no.", "21 winters"],
    ["t68", "Lifts", "Can we say which lifts will open late?", "use", "At Snowbird, yes. With 6\" and wind, Mineral Basin was shut at 11 am on 39 of 47 mornings.", "240 days of posts"],
    ["t67", "Colorado", "Can we say anything past day 10?", "use", "Yes, a word. Colorado gets the word alone; Alta and Jackson keep inches under it.", "six winters, 711 runs"],
    ["t35", "Chasing", "When is a storm good enough to go?", "use", "Start picky, loosen up. 24\" expected at New Year's, 17\" by mid-March, with two trips left.", "43 winters"],
    ["t20", "Tomorrow", "Is an average of models better than NBM alone?", "use", "By a little: closer in 23 storms, farther in 8. On trial for the next morning.", "36 storms"],
    ["t12", "Alta", "Does cold northwest wind beat the forecast?", "use", "At Alta, yes. 1.82\" fell for each inch NBM called, against 0.85\" on other days. A reason to lean high.", "31 mornings, 25 storms"],
    ["t75", "Alta", "Can the warm-storm miss be mended?", "use", "Part of it. Too high by 1.22 times became 1.11.", "six winters"],
    ["t14", "Models", "Is the European much better?", "know", "A tenth better on mountain water. 18% in Colorado, 1% in Utah.", "2,706 forecasts"],
    ["t32", "Models", "Is the newest run the best one?", "know", "No. The average of the last three was 3 to 8% closer.", "1,224 runs"],
    ["t17", "Models", "Do the ensembles warn of huge days?", "know", "At Alta, close in: 3 in 10 against 1 in 8. Two in three big surprises had no warning.", "784 forecast days"],
    ["t21", "Models", "Does the 15-day chart cry wolf?", "know", "No. Its amounts held up. Its days didn't: right 3 times in 10.", "1,679 windows"],
    ["t29", "Models", "Is the snow put on the right day?", "know", "The biggest day was right 6 or 7 times in 10. Guessing gets 4 to 5.", "six winters"],
    ["t30", "Alta", "What does a warm, wet storm make?", "know", "8 to 10\" of snow from an inch of water, not 12 to 14.", "126 storms"],
    ["t33", "Colorado", "Does the plain snow map read low?", "know", "At all four resorts. Winter Park reported 17.5\" for each 10\" drawn.", "two winters"],
    ["t13", "Alta", "Alta or Snowbird?", "know", "Within 2% over six winters. Ten kinds of weather tried, none says which.", "93 storms"],
    ["t50", "Wind", "Is the wind on top right?", "know", "At most mountains. A third too strong at A-Basin, 30% at Highlands.", "105 powder mornings, then six winters"],
    ["t57", "Wind", "Does the model turn the wind on time?", "know", "On time, but it misses over half of the turns: 41% of them showed up.", "six mountains"],
    ["t49", "Records", "Can the old snow records be trusted?", "know", "One can't. An Alta observer read 36% low for 20 winters. It isn't used.", "eight neighbors compared"],
    ["t34b", "Skiing", "Is the biggest storm the best skiing?", "know", "At Alta, in 7 winters of 20. Dealt at random it would be 6 or 7. Size is a weak guide past 20 inches.", "20 winters"],
    ["t43", "Chasing", "Do early-winter storms ski worse?", "know", "No. 50% of big ones skied well before January 10, 53% after.", "44 older winters"],
    ["t36", "Long range", "Do El Niño and friends call our winters?", "know", "Only El Niño leans, against Colorado's I-70 mountains and Steamboat before March. Of 44 tests, 1 leaned.", "47 winters"],
    ["t78", "Misses", "What else do we get wrong the same way?", "know", "Only temperature. Mild storms bring about three quarters of what cold ones do at Alta.", "21 winters"],
    ["t63", "Chasing", "Alta or stay in Colorado?", "know", "When Alta showed 12\" or more, it beat Colorado by 6\" in 63%, and lost in 21%.", "399 cases"],
    ["t37", "Chasing", "Is it worth waiting for the bigger one?", "dunno", "The bigger, later storm won 44% of the time. The range runs either side of even.", "60 pairs of storms"],
    ["t61", "Alta", "Too far south to hit Alta?", "dunno", "Not shown. The line we set made no difference. Storms over Mexico brought less, but we only saw that afterward.", "21 winters"],
    ["t48", "Chasing", "Do two cold-and-calm trips beat the first two?", "dunno", "2.7 good days against 2.3 out of 6. Not enough to rule out luck. On trial as a tie-breaker.", "21 winters"],
    ["t47", "Skiing", "Cold and calm at Jackson too?", "dunno", "It leans that way, but the first two winters show nothing.", "four winters"],
    ["t19", "Colorado", "Does northwest flow over-deliver at Steamboat?", "dunno", "Not shown. 0.87\" fell for each inch, 0.70\" in other winds.", "four winters"],
    ["t15", "Alta", "Does a longer northwest flow add more?", "dunno", "It leaned that way in every winter that counts. Too few storms to rule out luck.", "four winters"],
    ["t77", "Misses", "Does reading the jet and moisture help?", "dunno", "Not shown. Probably the models already count them.", "21 winters"],
    ["t62", "Jackson", "Do lookalike storms work at Jackson and in Colorado?", "dunno", "Not shown at Jackson. A hair in Colorado, too little to use.", "21 winters"],
    ["t64", "Colorado", "Can we call a good ski day in Colorado?", "no", "Right 62% of the time. The bar was 65. Alta's version gets 70.", "16 winters"],
    ["t81", "In a storm", "Could an alarm catch surprise snow at 4 am?", "no", "It caught 10 of 39 surprises. The bar was a third. Switched on anyway, by choice, with a look at the stake added.", "496 mornings"],
    ["t39", "Maps", "Can the West-wide snow map be corrected?", "no", "It met 17 of 18 marks and missed the one that mattered. Not used.", "821 gauges"],
    ["t25", "Models", "Can the 15-day chart be tuned?", "no", "Thirteen changes tried, one at a time. None made it 1% better.", "four winters"],
    ["t8", "Models", "Can a formula combine it all?", "no", "No closer than plain NBM. Dropped.", "60 replayed days"],
    ["t58", "Wind", "Should maps use the measured wind?", "no", "Right side of the mountain in 85% of hours. The model: 87%.", "past storms"],
    ["t73", "Alta", "Do lookalikes improve the inches?", "no", "The miss went from 9.1\" to 9.0\" on four mornings. Not worth a moving part.", "21 winters"],
    ["t82", "Skiing", "Can we draw the light hour by hour?", "no", "Calling flat light by the hour barely beat habit. The app says \"windier later\" and stops there.", "past seasons"],
    ["t11", "Wind", "Does a 3D airflow simulation beat a straight wind?", "no", "Off by 85 degrees low on the mountain. A straight wind: 83. The other maps were never run.", "three Jackson stations"],
  ];
  const KIND = { use: ["Changed something", "#3fae78"], know: ["Good to know", "#4aa3dc"], dunno: ["Can't tell", "#8d6b57"], no: ["Failed its bar", "#dd8430"] };
  function tests() {
    const c = (k) => TESTS.filter((t) => t[3] === k).length;
    return `${head("how-tests", "Ideas we put on trial", "Skiers know a thousand things about storms. Some are true. We write the rules of a test down before reading the result, and most were reviewed first.")}
    ${band("How a hunch becomes a rule, or doesn't", `${flow(
      [
        ["A hunch", [["idea", "\"Northwest flow always over-delivers\"", "From a skier, a forecaster, or a miss of our own", "src"]]],
        ["Before looking", [["plan", "Write the test", "Which winters, which numbers, what counts as yes"], ["review", "Another AI model tries to break it", ""], ["freeze", "Lock and date the rules", "Changing them later has to be confessed", "store"]]],
        ["Look once", [["run", "Open the winters", "One run. Blocks of days, so one long storm can't vote ten times"]]],
        ["The bar", [["clear", "Clear of luck?", "", "ask"], ["big", "Big enough to matter?", "", "ask"]]],
        ["What happens", [["none", "Written up and left out", "So nobody tries it again next year", "stop"], ["trial", "On trial this winter", "Logged beside the forecast, moves nothing"], ["use", "It goes in", "With a version number", "out"]]],
      ],
      ["idea>plan", "plan>review", "review>freeze", "freeze>run", "run>clear", "clear>big:yes", "clear>none:no", "big>use:yes", "big>trial:maybe"],
      "How an idea is tested"
    )}${p("Why so strict? Because with enough winters and enough ideas, something always looks like a pattern. If 44 useless signals are tried, two will look real by luck. Writing the rule first is the only defense that works on yourself.")}`)}
    ${band(`${TESTS.length} questions, and what past winters said`, `<div class="h-wall"><div class="h-tally" aria-hidden="true">${TESTS.map(([t, , q, k]) => `<button tabindex="-1" data-hgo="${t}" style="--k:${KIND[k][1]}" data-tip="${esc(`<b>${esc(q)}</b>${KIND[k][0]}`)}"></button>`).join("")}</div><div class="chips"><button class="chip" data-hkind="all" aria-pressed="true">All ${TESTS.length}</button>${Object.entries(KIND).map(([k, [n, col]]) => `<button class="chip" data-hkind="${k}" aria-pressed="false"><i style="--k:${col}"></i>${n} ${c(k)}</button>`).join("")}</div><div class="h-cards">${TESTS.map(([t, topic, q, k, a, n]) => `<article id="${t}" data-kind="${k}" tabindex="-1" style="--k:${KIND[k][1]}"><small>${topic}</small><h3>${q}</h3><p>${a}</p><footer><i></i>${KIND[k][0]}<span>${n}</span></footer></article>`).join("")}</div></div><p class="small">Read between December 15 and 28, 2026. "Can't tell" means the record was too thin or the gap too small to rule out luck, not that the idea is false. Winters differ from test to test because records do.</p>`, "panel")}
    ${next("how-tests")}`;
  }

  /* ================= maps ================= */
  function maps() {
    const trees = [["Steamboat", 464556], ["Highlands", 396673], ["Winter Park", 395602], ["Copper", 359015], ["Alta and Snowbird", 355089], ["Jackson Hole", 166117], ["Arapahoe Basin", 128303]];
    return `${head("how-maps", "Building the mountains", "The maps aren't a picture with snow painted on. They are the mountains, rebuilt from laser scans flown by the US Geological Survey, down to the single tree and the crack in the cliff.")}
    ${band("From an airplane to your phone", `${flow(
      [
        ["Measured", [["laser", "Laser scan from the air", "2 to 19 ground hits per square meter", "src"], ["photo", "Aerial and satellite photos", "Color, green trees, where snow lies in spring", "src"]]],
        ["The mountain", [["ground", "Bare ground", "A height every half meter"], ["trees", "Single trees", "Each local top 8 to 148 feet tall"], ["rock", "True rock", "Overhangs too, straight from the laser points"]]],
        ["Winter", [["cover", "Lay the snowpack", "Fill gullies, thin the ridges, let the big rocks stick out"], ["runs", "Drape runs and lifts", "Names checked against each resort's trail map", "src"], ["storm", "Add the forecast", "By height, from our own number"], ["wind", "Turn the wind", "Which slopes load and which get stripped"]]],
        ["What you see", [["live", "The live 3D map", "Fly it, find a run, ask where to ski", "out"], ["still", "The big picture", "Drawn once in Blender, forecast laid on live", "out"]]],
      ],
      ["laser>ground", "laser>trees", "laser>rock", "photo>trees", "photo>rock", "ground>cover", "trees>cover", "rock>cover", "ground>wind", "cover>live", "storm>live", "wind>live", "runs>live", "cover>still", "storm>still"],
      "How the 3D maps are made"
    )}`)}
    ${band("What sharper ground buys you", `<p class="sub">Copper's Spaulding Bowl, before and after we went back to the raw laser points. Drag the line.</p><div class="h-two h-wide"><div>${wipe("ground-a", "ground-b", "The first map", "Rebuilt from the laser", "Spaulding Bowl", 982, 643)}</div><div>${p("Most 3D ski maps stand on a national grid with a point every 10 meters or so. At that size a cliff becomes a steep bit and a chute disappears.", "The laser scans hold far more than that. The catch is that every survey is different: another year, another company, holes where the laser never came back. Where one survey has a hole, an older one fills it.")}</div></div>`, "panel")}
    ${band("2,265,355 trees, one at a time", `<div class="h-two">${fig("Trees on each map", rows(trees.map(([n, v]) => [n, "", [{ v: v / 1000, c: G2, t: v.toLocaleString("en-US") }]]), 600, 150, "k"))}<div>${p("A tree is a spot where the laser's highest return stands well above the ground, with nothing taller next to it. That simple rule also finds chairlift towers, condo roofs and rock pinnacles.", "So the unsexy part is throwing things out: anything within 9 meters of a lift line, anything on a road, anything that isn't green in the photo. A-Basin's East Wall grew a small forest until rock had to prove it wasn't one.", "Because they are the real trees in their real places, you can see which glades are open. The Steamboat ones alone are 464,556.")}</div></div>`)}
    ${band("Rock you'd recognize", `<p class="sub">Corbet's Couloir. A height map can only store one height per spot, so a wall turns into melted wax. On the right, the rock is drawn from the laser points themselves.</p><div class="h-two h-even"><div>${wipe("corbets-a", "corbets-b", "Height map", "Laser rock", "Corbet's Couloir", 862, 485)}</div><div>${fig("9 in 10 laser points we held back lay this close to our rock", rows([["Jackson, Alta and Snowbird", "ground alone: 21 to 26\"", [{ lo: 4, hi: 7, c: B, t: '4 to 7"' }]], ["Winter Park", "ground alone: 15 to 24\"", [{ lo: 7, hi: 9, c: B, t: '7 to 9"' }]], ["Steamboat", "ground alone: 15 to 30\"", [{ lo: 8, hi: 11, c: B, t: '8 to 11"' }]]], 30, 5, '"'))}${p("To check it, some laser points were kept out of the build and measured against it afterward. 105 squares of terrain on five maps have this rock. The smooth cliffs at Copper and A-Basin don't: their scans are ten years old and have only 2 or 3 hits per square meter.")}</div></div>`, "panel")}
    ${band("The time the mountain was wearing snow", `<div class="h-two h-wide"><div>${wipe("spring-a", "spring-b", "With the hidden May snow", "Taken out", "Corbet's and S&amp;S", 744, 466)}</div><div>${p("Jackson's best scan was flown on May 29 and 30, 2021. There was still snow up there, and the survey's \"ground\" was the top of it: 11 feet too high in Corbet's Couloir.", "It turned up one night when we checked the maps against the real mountains, run by run. Every other mountain had been scanned bare.", "The fix took a second scan from August 2008, when the ground was bare, to work out where the snow had been and peel it off. Then a third source to check it: a NASA satellite that measured heights over the resort on August 27, 2020. Before, our ground was 5 feet off it. After, about 4 inches.")}</div></div>`)}
    ${band("How deep is it today?", `<p class="sub">The same face at four snow depths, each from Alta's own record. A thin December and a record April are different mountains. The live map offers the middle two.</p>${pick([["baldy-0", '16", Christmas 2025'], ["baldy-1", '35", December 24, 2026'], ["baldy-2", '65", a usual February 1'], ["baldy-3", '199", the record, April 2023']], "Mount Baldy at Alta")}${p("Snow doesn't lie evenly. Wind strips the ribs and fills the gullies. To learn how much, we used NASA flights that measured snow depth every 3 meters over Colorado, fitted the pattern at Highlands and Copper, and checked it at A-Basin. After a few changes made with that check in view, the squared miss was 21% lower in the hollows and 27% lower on the humps than under our old rule.")}`, "panel")}
    ${band("Wind: three tries, two failures", `<div class="h-tries">${[
      ["no", "A wind simulator used for wildfires", "WindNinja bends the wind around ridges. Low on the mountain it was off by 50 degrees. A straight wind was off by 47."],
      ["no", "A full 3D airflow simulation, forest included", "OpenFOAM, the kind of tool used on race cars. Off by 85 degrees at three Jackson stations. A straight wind: 83. The remaining 64 runs were never started."],
      ["use", "The forecast wind on top, and an honest shrug below", "We draw snow blowing off the ridges, where the direction is right. Lower down the puffs just swirl in place, because we don't know, and drawing an arrow would be making it up."],
    ].map(([k, t, w]) => `<div style="--k:${KIND[k][1]}"><small><i></i>${k === "use" ? "Used" : "Not used"}</small><h3>${t}</h3><p>${w}</p></div>`).join("")}</div>${p("The slope colors, which side a storm likely loads and which it strips, blend a rule about shelter with that first simulator's wind, which does better up high. Against NASA snow flights they matched only in part: a correlation of 0.24 on the first and about 0.5 on later ones, where 1 is perfect. They are a hint about where to look first. They are marked experimental, they never decide a GO, and they say nothing about avalanches.")}`)}
    ${band("The big pictures, and the ones that were sent back", `<div class="h-two h-even">${fig("Winter Park, turned down", '<img src="assets/how-wp-no.webp" alt="First Winter Park picture" loading="lazy">', { note: "Too flat, wonky lifts, half the frame is parking lot, and Mary Jane is a footnote." })}${fig("Winter Park, approved", '<img src="assets/how-wp-yes.webp" alt="Final Winter Park picture" loading="lazy">', { note: "Turned toward Mary Jane, Panoramic and Eagle Wind. The mountain, how you remember it." })}</div>${p("Each mountain opens on a picture made in Blender, the software animated films are made with: about 30 by 26 kilometers of real terrain, rendered in a minute or two on a gaming computer. The angle is borrowed from the resort's own trail map, because someone already worked out how that mountain wants to be seen.", "The forecast is never baked in. Each picture is stored with the true height of every pixel, so the app can lay today's snow on it in the right place, and change it when the next run lands.")}<div class="h-two h-wide"><div>${wipe("haze-a", "haze-b", "Haze by area", "Haze by true distance", "Snowbird's Gad side", 100, 62)}</div><div><h3 class="h-sub">A whole round of notes about haze</h3>${p("On the left, the first try: haze brushed over whole areas, which flattened the ridge.", "On the right, every ridge fades by its real distance from the camera. The ski terrain is kept a little clearer than the ground beside it, so the eye knows where to look.")}</div></div>`, "panel")}
    ${band("The picture is the map", `<div class="h-two h-even">${fig("The picture", '<img src="assets/how-copper-picture.webp" alt="Copper Mountain, a draft of the big picture" loading="lazy">')}${fig("The live map, from the same spot", '<img src="assets/how-copper-live.webp" alt="The live 3D map of Copper from the same camera" loading="lazy">')}</div>${p("Both share one camera, so tapping the picture opens the live map at the same angle. This is Copper, being checked against the map, run by run.")}${facts([["7 maps", "for 8 mountains. Alta and Snowbird share one"], ["1,228", "run lines, 101 lifts and 55 spots only locals name"], ["86", "places where a run crosses a drop of 20 feet or more, looked at one by one. 22 run lines moved"], ["About 38 a second", "pictures drawn on an iPhone, one steep chute, December 26. A heavier version had made the phone close the page"]])}<p class="small">Counted ${ON}.</p>`)}
    ${next("how-maps")}`;
  }

  /* ================= skiing ================= */
  function skiing() {
    return `${head("how-ski", "Snow is not the same as skiing", "Twenty inches of heavy, wind-hammered snow with the lifts on hold is a bad day. Eight inches on a cold, still morning can be the best of the year. So the inches are only the first question.")}
    ${band("Past 20 inches, size is a weak guide", `<div class="h-two">${fig("How Alta's 146 big storms skied", `<div class="h-split"><i style="--w:59;--k:${G2}"><b>59%</b> skied well</i><i style="--w:23;--k:${D2}"><b>23%</b> mixed</i><i style="--w:18;--k:${O}"><b>18%</b> no good day</i></div>`, { note: "Storms of 20\" or more in three mornings since 2004-05. Skied well: two or more good days of four, judged from avalanche forecasters' own field notes. Read December 26, 2026." })}<div>${p("Of the 26 that never gave a good day, dense snow was a reason in 23 and wind in 15.", "The best clue wasn't more snow. It was a forecast, 4 or 5 days ahead, of <b>cold and calm</b>. When two fresh days are put side by side, the cold and calm one rode better 57% of the time, the same 27%, and worse 17%. It held in all 12 winters with enough days to say.", "It is an Alta rule. At Jackson it leaned the same way and wasn't shown, so the app doesn't use it there.")}</div></div>`)}
    ${band("Storms that looked like this one", `<div class="h-two">${fig("How often a storm brought two or more good days", rows([["Its ten lookalikes skied badly", "", [{ v: 21, c: O }]], ["All storms that size", "", [{ v: 42, c: D2 }]], ["Its ten lookalikes skied well", "", [{ v: 72, c: G2 }]]], 100, 25, "%"), { note: "Alta, storms seen four days out over 21 winters. Read December 27, 2026. Two storms in three fall between the ends, where this says little." })}<div>${p("Every storm that shows up four days out is matched with the ten most alike from 21 past winters: the same size, then timing, temperature, wind, and the shape of the weather map.", "They say something real about how it will ski. They say almost nothing extra about how many inches. We checked, and left the inches alone.")}</div></div>`, "panel")}
    ${band("The bar drops as winter runs out", `<div class="h-two">${fig("Expected snow worth spending a trip on, with two trips left", rows([["New Year's", "", [{ v: 24, c: B }]], ["Early February", "", [{ v: 22, c: B }]], ["Late February", "", [{ v: 20, c: B }]], ["Second week of March", "", [{ v: 17, c: B }]]], 30, 10, '"'), { note: "Best three mornings, Alta or Jackson. From 43 winters played day by day. Read December 25, 2026." })}<div>${p("With only a few trips a winter, a 20\" storm in early January might be one to pass up. In all of the last 22 winters there were at least two more of them still to come. By March, it's the one.", "The caution: when a storm's size is known, being picky clearly pays. When it is only a forecast, much of that gain disappears, because forecasts of the biggest storms run high. So this is a guide, and it has never overruled a storm that looked special.")}</div></div>`)}
    ${band("Which lifts will still be shut at 11", `<div class="h-two">${fig("Late opening at Snowbird, on mornings with 6\" and strong wind", rows([["Mineral Basin", "39 of 47", [{ v: 83, c: O }]], ["Baldy", "20 of 24", [{ v: 83, c: O }]], ["Peruvian", "14 of 34", [{ v: 41, c: B }]], ["Tram", "7 of 35", [{ v: 20, c: B }]], ["Little Cloud", "5 of 35", [{ v: 14, c: B }]], ["Gadzoom", "5 of 36", [{ v: 14, c: B }]], ["Gad 2", "3 of 33", [{ v: 9, c: B }]]], 100, 25, "%"), { note: "Still shut at 11 am, from the resort's own posts, January 2018 to March 2020. Read December 27, 2026." })}<div>${p("Everyone knows Mineral Basin opens late on a storm day. Now it has a number. With neither new snow nor wind it was late 3% of the time. And once it was late, two times in three it still wasn't open by 1 pm.", "So a storm day plan starts where the lifts will be turning. We looked for the same record at Jackson, Copper, Winter Park and A-Basin and found none, so the app stays quiet about them.")}</div></div>`, "panel")}
    ${band("3:40 in the morning", `<p class="sub">The evening before, a GO is only a plan. This is what happens while everyone is asleep.</p>${flow(
      [
        ["3:40 am", [["go", "Is there a GO today?", "", "ask"]]],
        ["Look again", [["stakes", "Snow stakes", "Read from the resort's camera, by eye", "src"], ["hours", "Snow still to come", "HRRR and NBM by the hour", "src"], ["road", "The drive", "Closures, cameras, pavement sensors", "src"], ["avy", "Avalanche danger", "", "src"], ["quiet", "Did it snow anyway?", "Short-range runs and gauges say 4\" or more nobody called", "ask"]]],
        ["Think", [["pick", "Is there a real reason to change?", "A closure, a warning, a storm that didn't come. A new run alone isn't one", "ask"], ["stake2", "What does the stake say?", "", "ask"]]],
        ["3:55 am", [["same", "Go, as planned", "When to leave, where to ski, what's open", "out"], ["switch", "Switch, or stay in bed", "", "out"], ["ring", "Wake up", "\"Surprise snow at Steamboat\"", "out"], ["sleep", "Silence", "Most mornings", "stop"]]],
      ],
      ["go>stakes:yes", "go>hours:yes", "go>road:yes", "go>avy:yes", "go>quiet:no", "stakes>pick", "hours>pick", "road>pick", "avy>pick", "pick>same:no", "pick>switch:yes", "quiet>stake2:yes", "stake2>ring:enough", "stake2>sleep:not enough", "quiet>sleep:no"],
      "What the early morning check does"
    )}${p("The surprise alarm failed its test. On runs and gauges alone it caught 10 of 39 surprise mornings over four winters. It was switched on anyway on December 28, because reading the stake at 3:40 am adds something the test couldn't, and because a wrong alarm costs a little sleep. That was a person's choice, and it is logged as one, to be looked at again after ten alarms.")}`)}
    ${next("how-ski")}`;
  }

  /* ================= machine ================= */
  function machine() {
    const P = [["Dec 14", 7], ["15", 13], ["16", 33], ["17", 11], ["18", 7], ["19", 2], ["20", 12], ["21", 32], ["22", 40], ["23", 37], ["24", 27], ["25", 35], ["26", 47], ["27", 44], ["28", 51]];
    return `${head("how-machine", "The machine behind it", "No server, no database, no budget to speak of. It runs on free, public computers that GitHub lends to open projects, and on a lot of small programs that check each other.")}
    ${band("What runs, and what starts what", `${flow(
      [
        ["Clocks", [["timer", "An outside timer", "Hourly, and at set times. GitHub's own timer skips most of its turns", "src"], ["watch", "The watcher", "Looks every 4 minutes for new runs", "src"]]],
        ["Fetchers", [["flow", "Winds, NBM, Weather Service", "Hourly, eight places"], ["plumes", "Utah's charts", "Read off the picture, pixel by pixel"], ["early", "Early European read", "Every member, hours before most sites post it"], ["short", "HRRR, RRFS, avalanche center", "Each run as it lands"], ["obs", "Gauges and reports", "11 mountain stations"]]],
        ["Shelves", [["runs", "Season archive", "Every run kept, nothing deleted", "store"], ["latest", "Newest of each", "Seven days, then gone", "store"]]],
        ["Writers", [["update", "The written update", "Claude, seven times a day"], ["build", "The app builder", "Maps, charts, pages"], ["scores", "Scores", "Rebuilt from the log each time", "store"], ["scorer", "The scorer", "Plain code, no AI"]]],
        ["Gate", [["open", "Does every page open?", "", "ask"]]],
        ["You", [["app", "The new page goes up", "And saves itself on your phone for no signal", "out"], ["old", "The last good one stays", "And an alarm is raised", "stop"]]],
      ],
      ["timer>flow", "timer>plumes", "timer>obs", "watch>early", "watch>flow", "watch>short", "flow>latest", "plumes>latest", "early>latest", "short>runs", "latest>runs", "latest>update", "latest>build", "runs>scorer", "obs>scorer", "scorer>scores", "scores>build", "update>build", "build>open", "open>app:yes", "open>old:no"],
      "How the programs start each other"
    )}`)}
    ${band("By the numbers", `${facts([["25", "automatic jobs, which have run 6,603 times"], ["807", "automatic tests in 162 files. About three lines of code in ten are there to check the rest"], ["319", "forecasts on file, ours and the rivals' beside them"], ["227", "phases of past storms written up by hand-checked rules, to compare the next one with"], ["2.3 GB", "of runs, scans, maps and records, most of it kept for good"]])}${fig("Changes merged each day", `<div class="h-cols">${P.map(([d, n]) => `<div data-tip="${esc(`<b>December ${d.replace("Dec ", "")}</b>${n} changes`)}"><b>${n}</b><i style="height:${(n / 51) * 150}px"></i><small>${d}</small></div>`).join("")}</div>`, { note: `Mountain time. The first line was saved on the evening of December 10, 2026. Counted ${ON}.` })}`, "panel")}
    ${band("Nobody grades their own homework", `${flow(
      [
        ["Build", [["ask", "A problem or an idea", "", "src"], ["builder", "Builder", "One AI model writes it, with tests"]]],
        ["Check", [["tests", "All tests run", "", "ask"], ["reviewer", "Reviewer", "A different AI model, told the goal and not the answer. It works out the key numbers with its own code"]]],
        ["Try it", [["real", "Run on this week's real storms", "A test copy, before anyone is asked"]]],
        ["Decide", [["size", "Does it change a forecast, a call or the look?", "", "ask"], ["him", "A person decides", "In plain words: what it does, what it risks"]]],
        ["Live", [["merge", "It goes in", "With a way back written down", "out"]]],
      ],
      ["ask>builder", "builder>tests", "tests>reviewer:they pass", "tests>builder:fail", "reviewer>real", "real>size", "size>merge:no", "size>him:yes", "him>merge"],
      "How a change gets in"
    )}${p("Two copies of the same AI tend to miss the same things. A different one catches more. Two reviews of one map change turned up 13 problems, from a flash in the picture to a hole left behind when the graphics card restarts. Another found five errors in a test before anyone had read its result.")}`)}
    ${band("The unsexy part", `<p class="sub">Nobody screenshots these. They took more time than the maps.</p><div class="h-beliefs">${[
      ["The clock that skips", "GitHub offers to run jobs on a schedule and then drops most of them. An outside timer now knocks on the door every hour, and a separate alarm rings if the data goes stale."],
      ["The wrong side of the mountain", "For days, NBM was being read 6 to 8 km from Copper, A-Basin and Winter Park. The point was moved to the resort. The old rows are still there, marked, and kept out of every average."],
      ["Snow has no standard day", "Copper's report is not Alta's report. Some resorts never say which 24 hours their number covers. For Winter Park our best guess, from nearby gauges, is that it ends about 5 am. We're still checking."],
      ["Never add the text", "Weather Service forecasts give snow in overlapping words, \"2 to 4 inches\" tonight and \"3 to 5\" tomorrow. Adding them up gives storms that never existed, so a program reads the grid underneath."],
      ["The water that runs out", "NBM's snow goes on for days, but since its May 2026 version its water runs far too low past 36 hours in the free feed we read. For a while that looked like a dry forecast."],
      ["Charts read by ruler", "Some of the best guidance exists only as a picture. A program finds the axis, counts pixels, and refuses to answer when the chart looks odd."],
      ["A broken app doesn't go up", "Every build opens the app's pages in a real browser. If one fails, the last good app stays. The 3D maps are checked just after."],
      ["Being a good guest", "Nearly every source is free and paid for by somebody else. So each run is fetched once, requests are spaced out, and sources are credited in the app."],
    ].map(([a, b]) => `<div><h3>${a}</h3><p>${b}</p></div>`).join("")}</div>`, "panel")}
    ${next("how-machine")}`;
  }

  /* ================= others ================= */
  function others() {
    const C = [
      ["", "This app", "OpenSnow", "Snow-Forecast.com", "National Weather Service"],
      ["Covers", "8 mountains", "Ski areas across North America and beyond, and any point on the map", "Resorts worldwide", "All of the US"],
      ["Made by", "One skier, AI models, free data", "A company with local forecasters who write every day", "A company, automatic", "Government forecasters in 122 local offices"],
      ["Snow comes from", "Blended start, corrected for each place, then judged storm by storm", `Its own AI model, PEAKS 2.0, plus forecasters. A 1.5-mile map, points to about 50 feet (${out("https://opensnow.com/news/post/new-peaks-20", "its post, December 2026")})`, `The American GFS model's water times 8 (${out("https://www.snow-forecast.com/pages/faq", "its FAQ")})`, "NBM, then a forecaster's hand"],
      ["Reach", "9 days in inches at every mountain, then a lean to day 15", "15 days, by the hour", `6 days free, 16 with membership (${out("https://www.snow-forecast.com/pages/membership", "its plans")})`, "7 days"],
      ["Range", "Low, most likely, high, and odds, on every number", "Ranges, and model comparison on a higher plan", "A single number", "Ranges and odds in winter storm products"],
      ["Shows its misses", "Every storm, kept in the app", `Some storms, in posts. Its model beats others on temperature, wind and precipitation, it says; no snowfall score yet`, "None that we found", "Agency-wide statistics"],
    ];
    return `${head("how-others", "Beside other forecasts", "This isn't a replacement for the big services. It leans on them. Here is what they do better, what we do differently, and what nobody can claim yet, from what each one publishes.")}
    ${band("Side by side", `<div class="scroll"><table class="tbl h-vs"><thead><tr>${C[0].map((x) => `<th>${x}</th>`).join("")}</tr></thead><tbody>${C.slice(1).map((r) => `<tr>${r.map((x, i) => (i ? `<td data-l="${C[0][i]}">${x}</td>` : `<th scope="row">${x}</th>`)).join("")}</tr>`).join("")}</tbody></table></div><p class="small">From public pages only, read December 28 and 29, 2026. Plans and features change.</p>`)}
    ${band("What they do better", `<div class="h-beliefs">${[
      ["Forecasters who live there", "OpenSnow's writers and the Weather Service's offices have watched these mountains for decades. We read them every morning, and credit them by name in the app. "],
      ["Everywhere else", "We know eight mountains. Going to Whistler, Hokkaido or Mount Bachelor? Use OpenSnow."],
      ["Far more checking of the weather itself", `OpenSnow says its newest model was compared on 10 million temperature, 8 million wind and 2 million precipitation forecasts. We have ${tally().n} finished storms.`],
      ["Your safety", "Avalanche centers and the Weather Service issue warnings. We repeat them, and never judge for ourselves."],
    ].map(([a, b]) => `<div><h3>${a}</h3><p>${b}</p></div>`).join("")}</div>`, "panel")}
    ${band("What we do differently", `<div class="h-beliefs">${[
      ["A decision, not a number", "GO, WATCH or SKIP, for one kind of skier, with the reason and what would change it."],
      ["A permanent scoreboard", "Every finished storm, against the models, in the same app that made the call. Including the bad ones."],
      ["Rules you could argue with", "Each correction has a test behind it with a date and a count. When one fails, it is written up here."],
      ["The mountain, tree by tree", "Expected snow by height, on ground sharp enough to find a chute. FATMAP was the closest thing to this. Strava " + out("https://techcrunch.com/2024/06/26/strava-to-shutter-3d-mapping-platform-fatmap-18-months-after-acquisition", "closed it in October 2024") + "."],
    ].map(([a, b]) => `<div><h3>${a}</h3><p>${b}</p></div>`).join("")}</div>`)}
    ${band("How OpenSnow grades a storm", `<div class="h-two">${fig("One five-day storm, scored by OpenSnow", rows([["Its range, 11 resorts added up", "", [{ lo: 67, hi: 150, c: D2, t: "67 to 150\"" }]], ["Its middle", "", [{ v: 108, c: D2, t: '108"' }]], ["Reported", "", [{ v: 133, c: B, t: '133"' }]]], 200, 50, '"'), { note: `${out("https://opensnow.com/news/post/forecast-verification-january-7-2026-5-day-snowfall", "OpenSnow's own review")} of its January 7, 2026 forecast. 10 of 11 resorts landed inside their range.` })}<div>${p("Credit where due: few forecasters publish anything like this. It is a good result, and the range did its job.", "Notice what adding up does, though. A resort 6\" too low and another 6\" too high cancel out, and the total looks perfect. That is why we score each mountain by itself and never by the total.", "Could we say we're better? No. Different storms, different resorts, and a few weeks against years. Comparing properly takes the same storms and the same stakes for a whole season. We've been logging that since December, and we don't read the side-by-side until February 10, 2027.")}</div></div>`, "panel")}
    ${next("how-others")}`;
  }

  /* ================= words ================= */
  const WORDS = [
    ["A", "AIFS", "The European center's AI model. It learned from decades of past weather and doesn't solve the physics."],
    ["B", "Base", "The settled depth of snow on the ground. A storm adds less to it than it drops, because snow packs down."],
    ["B", "Bias", "Missing the same way again and again. We lean low at Alta and high at A-Basin."],
    ["B", "Blender", "Free 3D software for films. It draws each mountain's big picture."],
    ["C", "CAIC", "Colorado Avalanche Information Center. It also runs its own 2 km weather model."],
    ["C", "Collins", "The stake at Alta that our Alta number is for, at about 9,660 feet."],
    ["D", "Density", "How much water is in the snow. 5% is feathers, 15% is work. The other way of saying snow ratio."],
    ["D", "Downscaling", "Taking a coarse model and working out what it means at one mountain's height."],
    ["E", "ECMWF", "The European weather center, and its models. Skiers call them \"the Euro\"."],
    ["E", "Ensemble", "The same model run dozens of times from slightly different starts. If the runs agree, trust it more. If they scatter, so should your plans."],
    ["F", "Flow", "Which way the wind blows a mile or two up. It decides which mountains get the snow."],
    ["G", "GEFS", "The American ensemble: 31 runs, four times a day."],
    ["G", "GO, WATCH, SKIP", "The call. GO: book it. WATCH: keep the days free. SKIP: not this one."],
    ["H", "HRRR", "Said \"her\". A US model that redraws the next 18 hours every hour, on a 3 km grid. The main ones run to 48."],
    ["I", "Interlodge", "At Alta and Snowbird, an order to stay indoors while avalanche crews work."],
    ["L", "Lead time", "How far ahead a forecast was made."],
    ["L", "Lidar", "A laser on an airplane that measures distance millions of times a flight. It sees the ground between the trees."],
    ["L", "Lognormal", "A lopsided bell curve that can't go below zero. Snow totals look like one."],
    ["M", "Mean miss", "Add up how far off each forecast was, ignoring direction, and divide by how many. Smaller is better."],
    ["M", "Method version", "m1 to m23 so far. Stamped on every forecast, so old and new ways are never graded as one."],
    ["N", "NBM", "National Blend of Models, the US Weather Service's mix of many models. The best free single answer, and the one we have to beat."],
    ["N", "NWS", "National Weather Service."],
    ["O", "Orographic", "Snow made by a mountain pushing wet air upward. Why Alta gets what Salt Lake doesn't."],
    ["P", "Percentile", "The 10th percentile is the number that only 1 in 10 outcomes falls under. Our low end is one."],
    ["P", "Plume", "All of an ensemble's runs drawn as lines on one chart. They spread out like smoke."],
    ["R", "RRFS", "NOAA's newest 3 km model. On trial here."],
    ["R", "Rendezvous Bowl", "The high stake at Jackson that our Jackson number is for. Teton Village gets about a third as much."],
    ["S", "Snow level", "The height where rain turns to snow."],
    ["S", "Snow ratio (SLR)", "Inches of snow from an inch of water. 10 is ordinary, 20 is a dream, 6 is cement."],
    ["S", "SNOTEL", "Automatic mountain stations that weigh the snow. They give the water in it, hour by hour, and they never sleep."],
    ["S", "Stake", "A marked post or board that someone wipes and reads each morning. The judge of our calls."],
    ["S", "SWE", "Snow water equivalent: what you'd have if you melted it."],
    ["U", "Upside down", "Dense snow on top of light snow. Same inches, much worse skiing."],
    ["U", "Upslope", "East wind pushing a storm against the plains side of the Rockies. Good for Denver's driveways, bad for Winter Park."],
    ["Z", "z, as in 12z", "World time, used for naming model runs. 12z is 5 am in Colorado in winter."],
  ];
  const words = () => `${head("how-words", "The words and letters", "Weather people and skiers both love an abbreviation. Here are the ones this app uses.")}
    <section class="band"><h2 class="h-sr">The list</h2><p class="h-find"><label>Find a word <input type="search" autocomplete="off"></label><output></output></p><dl class="h-words">${WORDS.map(([, w, t]) => `<div><dt>${w}</dt><dd>${t}</dd></div>`).join("")}</dl></section>${next("how-words")}`;

  /* a card on the overview opens the tests page on its own test */
  let to = null;
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-hto]");
    if (a) to = a.dataset.hto;
  });
  const testsAt = () => {
    if (to) {
      const t = to;
      setTimeout(() => document.querySelector(`.h-tally [data-hgo="${t}"]`)?.click(), 60);
    }
    to = null;
    return tests();
  };
  const FN = { "how-forecast": forecast, "how-models": models, "how-grading": grading, "how-tests": testsAt, "how-maps": maps, "how-ski": skiing, "how-machine": machine, "how-others": others, "how-words": words };
  window.HOW = { pages: { how: [overview, "", "How it works"], ...Object.fromEntries(CH.map(([h, t]) => [h, [FN[h], "", t]])) } };
})();
