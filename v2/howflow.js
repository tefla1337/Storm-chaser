/* The flow charts of "How it works", each box with the file, time or limit behind it. how.js (flow) draws them. A box: [id, name, small line, what happens there, kind].
   Sources: pipeline/SCAN.md and SCAN-EARLY.md, the headers of the scripts named, playbook/model-trust.md, pipeline/REVIEW.md, make/ on the storm-maps branch; v2/make/HOW.md says which. */
"use strict";
const HOWFLOWS = (() => {
  const { flow } = HOWDRAW;

  const system = () =>
    flow(
      [
        ["What comes in", [
          ["global", "Global ensembles", "ECMWF, GEFS, AIFS, AI GEFS, WeatherNext 2", "Five ensembles, 228 members in all counting the AI ones. The European and American set our numbers from two to nine days out. The AI ones tell us whether a storm is there and whether it's been steady from run to run. None of them starts a snow number by itself.", "src"],
          ["short", "Short range models", "HRRR, RRFS, CAIC WRF, 2 to 3 km", "HRRR runs every hour, and four times a day it goes to 48 hours. We use these for when it starts, when it peaks, how hard it blows, and for tomorrow morning's number. The avalanche center's model is read but not graded yet, so it doesn't move anything.", "src"],
          ["nbm", "NBM and the NWS grid", "2.5 km, read at each resort", "NBM is the National Weather Service's blend of dozens of models, and it's the one to beat. The NWS grid is what the local office's forecaster actually issued. We hold ours up against both.", "src"],
          ["people", "Forecasters", "5 NWS offices, OpenSnow, Wasatch Weather Weenies", "The discussions from Salt Lake, Riverton, Boulder, Grand Junction and Pocatello, the OpenSnow writers, and Jim Steenburgh's blog. When they think a model is wrong, that's worth more than another model.", "src"],
          ["ground", "Gauges and stakes", "SNOTEL, resort reports, 5 am", "What's actually on the ground. SNOTEL weighs the snow every hour, and the resort's stake is what every call gets graded on.", "src"],
        ]],
        ["Fetched and kept", [
          ["watch", "The watcher", "new_runs.py, every 4 min", "Looks at what ECMWF, NOAA, Open-Meteo and Utah have posted, compares it with what the app is showing, and starts whichever job is behind. It never writes anything itself, so if it dies the hourly jobs carry on."],
          ["lanes", "The data branches", "flow, plumes, obs, runs-2026-27", "Every fetch is boiled down to small text tables. The working copies keep seven days. The season archive keeps every run for good, because you can't grade a forecast you threw out.", "store"],
          ["archive", "21 to 47 past winters", "research-data, climo", "Alta's own daily record since 2004, SNOTEL, six winters of saved NBM, old European and American ensembles, and NOAA's reforecasts. This is what new ideas get tested on.", "store"],
        ]],
        ["The forecast", [
          ["setup", "Read the setup", "trough, jet, moisture, phases", "Where the trough is, where the jet is, where the moisture comes from, and what order it all arrives in. A warm front and the cold front behind it are two different snowfalls, so they get forecast separately."],
          ["num", "Set the number", "low, most likely, high", "Starts from a set place that depends on how far out the storm is, then moves for a named reason only. The chart on the Forecast page has every step."],
          ["ski", "Judge the skiing", "density, wind, light, lifts", "Sixteen inches at 8% with no wind and sixteen inches at 14% with 50 mph on top are the same number and not the same day."],
          ["call", "GO, WATCH or SKIP", "7 looks a day", "The one line that matters. Four of the seven looks usually change nothing, and that's fine.", "out"],
        ]],
        ["Shown and graded", [
          ["map", "Drawn on the mountain", "by height, every resort", "The number belongs to one stake. Snow at every other height is worked out from how that mountain has filled in past winters, then laid on the real terrain.", "out"],
          ["log", "The log", "forecasts.csv, add only", "Every number of ours goes in with the time, the method version and who wrote it. NBM, the NWS and both ensembles go in beside it for the same mornings.", "store"],
          ["score", "The scorer", "score_forecasts.py, no AI", "Plain code. It waits for the report, checks that it's the same stake over the same mornings, and works out the miss, the lean and whether it landed in the range."],
        ]],
        ["What we do with it", [
          ["idea", "Something looks off", "a miss, or a hunch", "Usually it's the same miss for the third time at the same mountain. Sometimes it's something skiers have always said."],
          ["test", "Test it on past winters", "rules written first", "The test, the winters and the passing mark are written down and reviewed before anybody opens the results."],
          ["rule", "Change the method", "m28 today", "If it holds up it goes in, and the version number goes up, so old forecasts aren't graded as if they'd known.", "out"],
        ]],
      ],
      ["global>watch", "short>watch", "nbm>watch", "people>setup", "ground>lanes", "watch>lanes", "lanes>setup", "lanes>num", "setup>num", "num>ski", "ski>call", "num>map", "num>log", "ground>score", "log>score", "score>idea", "archive>test", "idea>test", "test>rule:holds up", "rule>num"],
      { label: "The whole system, from model runs to grading and back", start: "num" }
    );

  const number = () =>
    flow(
      [
        ["A storm shows up", [
          ["storm", "3\" or more, at any of 7 stakes", "owed.py: NBM, NWS or a family", "A small program reads NBM, the Weather Service grid and both ensemble families before every update and lists each place that's owed a number. We don't get to quietly skip one we don't feel good about.", "src"],
          ["east", "East wind?", "GEFS mean, 700 mb over Steamboat, 350° to 180°", "The wind is averaged as a vector over the 24 hours of each morning's report. If it blows from anywhere between 350 degrees and 180, going round through east, that morning is flagged.", "ask"],
        ]],
        ["How far off is it", [
          ["when", "First morning it'd be on the report", "days after the run", "Everything hangs on this. HRRR is worth a lot tomorrow and doesn't exist for next Tuesday.", "ask"],
          ["warm", "Warm storm at Alta?", "−7 C or milder, 400 m over the stake", "Averaged over the storm's mornings and weighted by water, from the model's own temperature. Warm storms are where the 15-day chart ran 1.44 times too high.", "ask"],
          ["fall", "Already falling?", "first morning is on the report", "If the storm has started, we don't subtract what fell from what we said. That was tested, and it was the worst of the ways we tried.", "ask"],
        ]],
        ["Where the number starts", [
          ["left", "Newest NBM, mornings left", "rest_of_storm.py", "119 storms: off by 3.5\" this way, and by 5.5\" when we took our call less what fell. Even when a storm had already reached its number, another 6.1\" came on average."],
          ["three", "Average of three, four at Alta", "NBM + HRRR + Utah's RRFS chart, same run", "A plain average, no weights, for the next report at Alta, Jackson, Steamboat, A-Basin and Copper. Closer than NBM alone in 24 storms and farther in 5. Alta's has had the Weather Service grid in it too since December 30: on 246 past storm mornings, without the RRFS, adding it took the average miss from 3.67\" to 3.44\". The morning after that starts from NBM and that grid. The other mountains start from NBM."],
          ["mid", "Middle of two ensembles", "ECMWF 51 members, GEFS 31, 70/30 in Colorado", "Read off the Utah Snow Ensemble's chart, which draws both at the stake's height. We take the middle whether they agree or not, except in Colorado, where the European counts for 70% since December 30. GEFS alone did worse than the middle in 88 storms where they split, and ECMWF alone was about even with it."],
          ["chart", "The 15-day chart's middle", "Alta, Nov 18 to Apr 10", "Our own read of the same two ensembles, with the water raised to Alta's gauge and the snow ratio bent to match Alta's stake. Used when its middle is 5\" or more. For totals that begin January 4 or later."],
          ["tenth", "Utah's middle plus a tenth", "Jan 1 to Apr 10", "In a warm storm Alta goes back to Utah's chart. From January on, 65% of reports beat its middle, so it gets a tenth on top. The two months were picked after looking, and we wrote that down."],
          ["half", "Count half that morning", "Winter Park, 3 to 8 days out", "The ensembles' number for that one morning gets cut in half and the rest of the storm is left alone. NBM and what forecasters say are never cut."],
          ["word", "A word, with inches under it", "quieter, usual or snowier", "Past about ten mornings an amount for one day means very little. Colorado gets the word alone. Alta and Jackson keep inches under it, because there they held up."],
        ]],
        ["Argue with it", [
          ["move", "A named reason to move it", "rule card, gauge, newer run, forecaster", "For example: 700 mb wind from 280 to 340 degrees and −10 C or colder at Alta, where NBM has run low. \"The Euro is higher\" isn't a reason, since the Euro is already in there."],
          ["posts", "Lock it, then read the posts", "before_posts.py, the 9:35 am update", "Once the resort reports and the newer runs are in, our number and the reason for it get saved. Then we open OpenSnow and Jim Steenburgh. If a post changes our mind, the number moves, and we save what moved it and by how much. Started December 31, and we read the result once, on April 30.", "store"],
          ["range", "Set the range", "band_score.py --range", "From 4 to 9 days out the width comes from past winters. A 12\" call starts at 4 to 24\" four days ahead and 3 to 28\" a week ahead. In Colorado, 3 to 8 days out, it comes from what storms with a number like it actually brought, so the same 12\" at Steamboat starts at 5 to 19\". Closer in it's a judgment call, except tomorrow's number in Colorado, other than A-Basin's: 3\" at Copper starts at 2 to 7\"."],
        ]],
        ["Out it goes", [
          ["odds", "Likely band and odds", "lognormal, 5% steps", "Worked out from the three numbers by formula. Nobody gets to nudge them.", "out"],
          ["log", "Logged", "ml, lo, hi, m28, time", "Before the storm, next to the models' numbers for the same mornings. It can't be edited afterward, only added to.", "store"],
        ]],
      ],
      ["storm>when", "east>half:yes", "when>fall:started", "when>three:tomorrow", "when>mid:2 to 9 days", "when>warm:Alta", "when>word:10+ days", "fall>left:yes", "warm>chart:no", "warm>tenth:yes", "left>move", "three>move", "mid>move", "chart>move", "tenth>move", "half>move", "move>posts", "posts>range", "range>odds", "range>log"],
      { label: "How the snow number is chosen", start: "when" }
    );

  const life = () =>
    flow(
      [
        ["Before the storm", [
          ["write", "We write a number", "ml, lo, hi, first and last morning", "For example: Alta, December 21, 16\", 10 to 30\", for the reports of the 22nd and 23rd. It has to name its mornings, or there's nothing to grade."],
          ["row", "Row in the log", "live/forecasts.csv", "Date, time, place, mornings, the three numbers, how sure we are, the method version and which model wrote it. Rows get added and never edited. A change of mind later that day is a second row, marked as a revision.", "store"],
          ["riv", "Everyone else's rows", "NBM, NWS, ECMWF, GEFS", "The same stake and the same mornings, frozen as they stood when we wrote ours. If we let them update, we'd be racing against a newer forecast.", "store"],
        ]],
        ["The report", [
          ["rep", "The morning report", "reported.csv, 10 resorts", "Read off each resort's page after 9:30 am. Numbers a website estimated are marked and never count.", "src"],
          ["fix", "Resort corrects itself?", "adds a row, last one wins", "It happens. The correction goes in as a new row, the storm is scored again, and the old score stays in the ledger as revision one.", "ask"],
        ]],
        ["Can it be graded", [
          ["stake", "Same stake?", "obs.json says which", "Our Jackson number is for Rendezvous Bowl and the headline isn't, so it's graded on the Bowl. Steamboat goes by the summit.", "ask"],
          ["days", "Every morning in?", "no gaps, no 48 h totals", "If one morning is missing the row waits, or drops out. A 48-hour number is never split in two to make it fit.", "ask"],
          ["out", "Set aside, with the reason", "listed, not averaged", "It stays on the scorecard with why it couldn't be scored. That way you can see if we're losing the inconvenient ones.", "stop"],
        ]],
        ["The score", [
          ["one", "Miss, lean, in range", "forecast less reported", "How far off, which way, and whether it landed between low and high. The range is supposed to catch 8 in 10."],
          ["wide", "Interval score", "width + 10 × what it missed by", "This is how you stop a forecaster from saying 0 to 40 every time. You pay for a wide range, and you pay ten times over for every inch outside it."],
          ["vs", "Against NBM", "same rows only", "Who was closer, storm by storm, plus a separate count of the times we moved well away from NBM. Those are the ones where we actually did something."],
        ]],
        ["What we're allowed to say", [
          ["n", "How many?", "20 rows; 30 rows and 30 storms", "Under 20 rows the scorer prints a count and refuses to give a rate. A real reading takes 30 rows from 30 separate storms.", "ask"],
          ["cnt", "Counts only", "no claim", "Which is where most of ours still are in December.", "stop"],
          ["desc", "A description", "Feb 10 and Mar 10, 2027", "The dates were set ahead of time so nobody stops on a good week. Nothing in the method changes because of them.", "out"],
          ["read", "First real reading", "30 storms", "This is the one that can say we're better or worse than NBM. We'll put it up either way.", "out"],
        ]],
      ],
      ["write>row", "row>riv", "row>stake", "riv>stake", "rep>stake", "rep>fix", "fix>stake:yes", "stake>days:yes", "stake>out:no", "days>out:no", "days>one:yes", "one>wide", "wide>vs", "vs>n", "n>cnt:under 20", "n>desc:20 or more", "n>read:30 storms"],
      { label: "How one call is logged and graded", start: "wide" }
    );

  const trial = () =>
    flow(
      [
        ["Where it starts", [
          ["said", "Something skiers say", "\"northwest over-delivers\"", "Chairlift wisdom, a forecaster's rule of thumb, something in a paper. A lot of it is right. The trouble is telling which.", "src"],
          ["miss", "A miss that keeps happening", "the scorecard", "Alta coming in over our number three storms running, say. Three isn't proof of anything, but it's a reason to look.", "src"],
        ]],
        ["Written down first", [
          ["plan", "The test", "PLAN.md, numbered, dated", "Which winters, which forecasts, what counts as a storm, what the main number is and what it has to reach. 83 of these so far, some of them only a page and some of them ten."],
          ["count", "Count, don't look", "how many storms are there?", "We're allowed to count how many cases the test will have. If there are only nine, we find out before we've seen which way they lean."],
          ["rev", "A second model reviews it", "before the data is opened", "It gets the plan and the code and tries to break both. In one test it found two mistakes that would have shifted the answer.", "ask"],
          ["lock", "Locked", "commit hash in the write-up", "The rules and the code are saved before the first result, and the write-up says which saved version. A later change has to be owned up to in the text.", "store"],
        ]],
        ["Run once", [
          ["run", "Open the winters", "one read", "One run, no tuning. If we want to try something else after seeing it, that's a new test on winters that haven't been used."],
          ["block", "Shuffle the storms", "10,000 redraws, 10-day blocks", "Forecasts a day apart are mostly the same forecast. So whole ten-day stretches are drawn at random, 10,000 times, and the middle 95% of the answers is the range. A few tests used a different one, and say so. That stops one long storm from voting ten times."],
        ]],
        ["Does it pass", [
          ["zero", "Clear of no difference?", "usually a 95% range", "If the range includes zero, luck could have done it.", "ask"],
          ["size", "Big enough to matter?", "set in the plan", "A real difference of half an inch at eight days out isn't worth a moving part.", "ask"],
          ["each", "Every winter, or just one?", "one winter can't carry it", "One huge winter can make anything look true. We look at each one separately, and at older winters nobody had touched.", "ask"],
        ]],
        ["What happens to it", [
          ["dunno", "Can't tell", "written up", "Too few storms or too small a gap. It doesn't mean the idea is wrong, only that we can't show it.", "stop"],
          ["dead", "Doesn't go in", "and why", "It gets the same write-up as the ones that worked. Otherwise somebody has the same idea again in February.", "stop"],
          ["live", "On trial this winter", "graded after April 30", "Most of what passes goes in on trial: used, marked, and graded on storms that hadn't happened when it was written."],
          ["in", "In the method", "new version number", "And taken back out if the live record turns on it.", "out"],
        ]],
      ],
      ["said>plan", "miss>plan", "plan>count", "count>rev", "rev>lock:fixed", "lock>run", "run>block", "block>zero", "zero>dunno:no", "zero>size:yes", "size>dead:no", "size>each:yes", "each>dead:no", "each>live:yes", "live>in:holds up"],
      { label: "How an idea is tested", start: "block" }
    );

  const maps = () =>
    flow(
      [
        ["Flown and photographed", [
          ["lidar", "USGS laser scans", "2 to 44 pulses a m², 2016 to 2024", "Free, and enormous. Jackson was flown at 32 to 44 pulses a square meter and Copper at 2. Where the best scan has a hole, an older one fills it.", "src"],
          ["naip", "Air photos", "NAIP, 0.3 to 0.6 m, near infrared", "Flown in summer by the Department of Agriculture. The infrared band is the useful one: live trees light up and rock doesn't.", "src"],
          ["nasa", "NASA snow flights", "3 m and 0.5 m snow depth", "The same mountains flown bare and then with snow on them. Take one from the other and you've got the depth of every gully.", "src"],
          ["s2", "Satellite passes", "Sentinel-2, midwinter", "Shows which ridges stay blown bare in an ordinary January.", "src"],
        ]],
        ["Taken apart", [
          ["ground", "Bare ground", "ground5.py, every 0.5 m", "Class 2 returns only, in half-meter cells, in squares 768 m on a side. The survey's own filter throws out narrow rock on steep faces, so on treeless cliffs those hits go back in."],
          ["trees", "2,265,355 trees", "trees3.py, 3 to 148 ft", "The highest hit around, well above the ground, with nothing taller next to it."],
          ["junk", "Is it really a tree?", "9 m off lifts, green in the photo", "Out go chairs, towers, roofs, parked buses and boulders. On steep ground a tree has to stand 0.9 times taller than the ground drops within 2 m, or it's treated as rock.", "ask"],
          ["rock", "Rock in 3D", "105 squares, 5 maps", "A height map holds one height per spot, so it can't draw an overhang. On these squares the rock is built from the laser points themselves. Copper's and A-Basin's scans are too thin for it."],
        ]],
        ["Snowed on", [
          ["snow", "Lay the snowpack", "light11.py, light12.py, by depth", "Small hollows and bumps fill in more as it gets deeper, and less stays put the steeper it gets. Fitted to a NASA scan of Snowbird and checked at Cameron Pass."],
          ["sun", "Sun and shade", "8 am to 3 pm, by the hour", "The real sun for the date over half-meter ground, with every tree throwing its shadow. There's an overcast version too, and the forecast picks which one you see."],
          ["names", "Runs, lifts, local names", "1,228 + 101 + 55", "Runs from the resorts' trail maps, slid up to 15 m off a cliff if a line crossed one. The 55 spots are placed by video, photo and laser points."],
        ]],
        ["Checked", [
          ["held", "Against points held back", "9 in 10 within 4 to 11\"", "Some laser points were kept out of the build and measured afterward against the finished rock."],
          ["sat", "Against a satellite", "ICESat-2, Aug 27, 2020", "This is how we know the May snow came out of Jackson's ground: 5 feet off before, about 4 inches after."],
          ["eye", "Against photos, run by run", "86 crossings looked at", "Every spot where a run crossed a drop of 20 feet or more. 22 lines got moved.", "ask"],
        ]],
        ["On your screen", [
          ["today", "Today's forecast", "bands.json, every build", "Our number by height, and the wind by the hour from HRRR and NBM. The mountain is built once and the weather is laid on it fresh.", "src"],
          ["live", "The live map", "WebGL, 7 maps", "Two-meter ground on a phone and half a meter up close on a computer. Rock and trees are packed small enough that a phone holds about 38 frames a second on one steep chute.", "out"],
          ["pic", "The big picture", "Blender, 16-bit heights", "Rendered once from the same ground. Every pixel is stored with its height above the sea, so today's snow can be painted on it without drawing the mountain again.", "out"],
        ]],
      ],
      ["lidar>ground", "lidar>trees", "lidar>rock", "naip>junk", "trees>junk", "nasa>snow", "s2>snow", "ground>snow", "ground>sun", "junk>sun:yes", "rock>held", "snow>eye", "names>eye", "ground>sat", "sun>live", "held>live", "sat>live", "eye>live", "eye>pic", "today>live", "live>pic"],
      { label: "How the 3D maps are made", start: "ground" }
    );

  const early = () =>
    flow(
      [
        ["3:40 am", [
          ["gate", "Is there a GO for today?", "early_check.py", "It reads last night's calls. Most mornings the answer is no and the whole thing is over in a minute.", "ask"],
        ]],
        ["Look again", [
          ["gauge", "Gauges since 4 pm", "SNOTEL depth and water", "How much deeper it's got since the lifts closed. Never called new snow, because the gauge isn't the stake and snow settles.", "src"],
          ["hrs", "Snow still to come", "HRRR and NBM by the hour, 09z", "By 9, by noon, and when it tapers. Each model on its own, because an average of two different timings is a storm neither one has.", "src"],
          ["road", "The drive", "COtrip cameras, pavement sensors", "Floyd Hill, Herman Gulch, the tunnel, and the climb on the far side. A dark or iced-over camera is left out. It never guesses.", "src"],
          ["avy", "Avalanche danger", "CAIC, UAC, Bridger-Teton", "One line, straight from the center's own forecast.", "src"],
          ["hint", "Did it snow anyway?", "runs at ⅔ of 6\", or gauges high", "No GO, but the overnight runs or the gauges point at a mountain anyway. On four past winters this would have fired on 68 nights and been right on 40% of them, which we counted afterward. So it's not allowed to wake anyone. It only decides whether the stake is worth a look.", "ask"],
        ]],
        ["Decide", [
          ["stake", "Read the stake", "camera, by eye, whole inches", "The flat top of the snow, not the drift against the post. Not readable, wiped a minute ago, or no idea when it was cleared all count as no.", "ask"],
          ["fact", "Any new fact?", "closure, warning, bust", "A closed road, a new warning, or a storm that never came. A fresh model run on its own isn't enough to change the plan at 3:45 in the morning.", "ask"],
          ["near", "Is another one as good?", "within 1\" on gauges and both models", "If Copper is as good as Winter Park, the message says so, and which report to check before the turnoff at Empire.", "ask"],
        ]],
        ["By 3:55 am", [
          ["same", "GO, no change", "one short message", "About 40 words and a link, written to be read half asleep.", "out"],
          ["turn", "Switch, or stay home", "with the fact that did it", "The new plan goes first and the reason second.", "out"],
          ["ring", "Surprise snow", "the one thing that can wake you", "Within an inch or so of 6\" on the stake with nothing called the evening before.", "out"],
          ["none", "Silence", "most mornings", "No message at all.", "stop"],
        ]],
      ],
      ["gate>gauge:yes", "gate>hrs", "gate>road", "gate>avy", "gate>hint:no", "gauge>near", "gauge>stake", "hrs>near", "road>fact", "avy>fact", "gauge>fact", "hint>stake:look", "hint>none:no", "near>same", "fact>same:no", "fact>turn:yes", "stake>ring:big", "stake>none:not enough"],
      { label: "What the early morning check does", start: "hint" }
    );

  const jobs = () =>
    flow(
      [
        ["What starts things", [
          ["cron", "GitHub's own clock", "fires when it feels like it", "The schedule says hourly. From December 14 to 17, 6 of about 72 ran.", "src"],
          ["ext", "An outside clock", "hourly at :17", "A free timer service knocks on GitHub's door every hour. This one doesn't miss.", "src"],
          ["watch", "new_runs.py", "looks every 4 min, tries twice", "Knows what each center has posted, what we've stored and what the app is showing, and starts the first job in line that's behind."],
        ]],
        ["Fetchers", [
          ["flow", "flow", "5 ensembles, NBM, NWS, HRRR hours", "The big one. Eight places, 700 mb wind and temperature, water by member, and the NBM and NWS tables. It runs every hour and mostly finds nothing new."],
          ["early", "early_ens", "ECMWF's own files, 1.35 GB a run", "The European ensemble normally reaches us about 11 hours after its start. This reads ECMWF's raw files off Google as they post and has all 51 members in at 1:20, about three hours sooner. It downloads only the top of each field, down to our latitude, and decodes it twice with different junk after the cut. If any value differs, the cut was too short and it reads the whole thing."],
          ["plumes", "plumes, rrfs_save", "Utah's charts, 9 places", "Some of the best mountain guidance there is only comes as a picture. We find the axes, follow the lines by color, count pixels, and refuse if the chart looks odd."],
          ["obs", "obs, aspen_stations", "11 SNOTEL stations and sensors", "Depth and water by the hour. It gives up after six minutes and writes nothing if a piece is missing."],
        ]],
        ["Shelves", [
          ["shelf", "Data branches", "one commit, replaced each time", "Plain files in the same place as the code. Before any job writes, it has to prove it could read what's already there. An early version treated a failed download as \"nothing there yet\", which would have wiped the history.", "store"],
          ["season", "The season archive", "keep_runs.py, runs-2026-27", "Every run of every model we read, copied over before the seven-day shelf drops it. It only grows.", "store"],
        ]],
        ["Writers", [
          ["wait", "Wait for the run", "wait_runs.py, cutoff 5:15 am, 1:35 pm", "An update that starts before its run is in would be a day-old forecast with a new date on it."],
          ["upd", "The update", "Claude, 7 a day", "Reads the lot, sets the numbers, writes the words. Before it can save, a checker goes through what a careful person would forget."],
          ["score", "The scorer", "after each obs run", "Rebuilds the scorecard from the log and the reports."],
          ["app", "The app build", "app.yml, about 15 steps", "Maps, charts, storm-by-storm pages, then every page and mountain opened in a real browser."],
        ]],
        ["What you get", [
          ["ok", "Does every page open?", "app_open.py, Chrome", "Every page, no script errors, headings there, nothing stuck on loading.", "ask"],
          ["live", "It goes live", "saved on your phone too", "The page keeps a copy of itself, so it opens on a chairlift with no signal.", "out"],
          ["old", "The last good one stays", "and the old app stands in", "If the new app won't open, the one before it goes out instead.", "stop"],
          ["alarm", "Stale data alarm", "freshness, 3 times a day", "Rings if something that should have updated didn't.", "out"],
        ]],
      ],
      ["cron>flow", "ext>flow", "ext>plumes", "ext>obs", "watch>early", "watch>plumes", "watch>app", "flow>shelf", "early>shelf", "plumes>shelf", "obs>shelf", "shelf>season:copied", "shelf>wait", "wait>upd", "shelf>score", "season>upd", "upd>app", "score>app", "shelf>app", "app>ok", "ok>live:yes", "ok>old:no", "shelf>alarm"],
      { label: "Which program starts which", start: "early" }
    );

  const change = () =>
    flow(
      [
        ["Build", [
          ["ask", "A problem or an idea", "TODO.md, IMPROVE.md", "Or somebody says this chart is weird, which is how this one got redrawn.", "src"],
          ["build", "Build it", "on its own branch, with tests", "One AI model writes it. Nothing it does touches the live app yet."],
        ]],
        ["Machine checks", [
          ["unit", "807 tests", "about a minute", "Mostly there because something broke once.", "ask"],
          ["open", "Open every page", "3 phone widths, no signal, every map", "It fails if words land on top of other words, if a page slides sideways, or if a map comes up blank.", "ask"],
        ]],
        ["A second opinion", [
          ["rev", "A different model reviews", "told the goal, not the answer", "It works the main numbers out again with its own code. The same model checking itself tends to miss the same things twice."],
          ["err", "Anything wrong?", "one or two rounds of fixes", "Usually yes. This section had 25 numbers or claims corrected the first time around.", "ask"],
        ]],
        ["Try it for real", [
          ["dry", "Dry run", "this week's real storms", "A copy of the app, or a full update, with the change in it. A change to how a number is computed is also run over the saved past storms, old way and new way side by side."],
          ["kind", "Does it change a number, a call or the look?", "if in doubt, yes", "Fixes, notes and tests can go in on their own. Anything you'd notice can't.", "ask"],
        ]],
        ["In or out", [
          ["yes", "A person says yes", "what it does, what could go wrong", "In plain words, with how to undo it.", "ask"],
          ["merge", "Goes in", "method changes land once a month", "Changing the method starts the live record over, so from January those get batched.", "out"],
          ["no", "Doesn't", "and we keep the note", "", "stop"],
        ]],
      ],
      ["ask>build", "build>unit", "build>open", "unit>rev:pass", "open>rev:pass", "unit>build:fail", "rev>err", "err>build:yes", "err>dry:no", "dry>kind", "kind>merge:no", "kind>yes:yes", "yes>merge:yes", "yes>no:no"],
      { label: "How a change gets in", start: "rev" }
    );

  return { system, number, life, trial, maps, early, jobs, change };
})();
