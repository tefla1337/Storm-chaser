/* How a map is made, told on one steep bit of Copper: the cards and what each one does to the scene (how3d.js draws it). Real data throughout; make/howscan/ has the scripts and the numbers. */
"use strict";
const HOWMAP = (() => {
  const GROUND = [[-5.82,3.92],[-5.76,3.86],[-5.59,3.79],[-5.27,3.58],[-5.19,3.46],[-5.0,3.46],[-4.7,3.12],[-4.61,3.06],[-4.5,2.98],[-4.43,3.0],[-4.02,2.7],[-3.92,2.61],[-3.88,2.59],[-3.43,2.34],[-3.32,2.2],[-3.3,2.12],[-2.87,1.92],[-2.76,1.8],[-2.54,1.67],[-2.3,1.48],[-2.19,1.42],[-1.95,1.28],[-1.71,1.06],[-1.59,1.1],[-1.41,0.91],[-1.36,1.12],[-0.82,0.58],[0.68,-0.54],[0.9,-0.75],[0.94,-0.76],[1.23,-0.89],[1.49,-1.03],[1.53,-1.16],[1.56,-1.18],[1.81,-1.35],[2.07,-1.62],[2.15,-1.6],[2.4,-1.78],[2.65,-2.02],[2.73,-2.0],[2.98,-2.2],[3.25,-2.48],[3.31,-2.59],[3.55,-2.75],[3.85,-2.94],[3.89,-3.02],[4.12,-3.08],[4.43,-3.48],[4.46,-3.36],[4.6,-3.62],[4.99,-3.9],[5.04,-3.85],[5.18,-4.12],[5.57,-4.32],[5.64,-4.27],[5.77,-4.58],[6.02,-4.81]],
    BUSH = [[-1.05,2.39],[-0.95,1.92],[-0.71,1.93],[-0.48,1.5],[-0.33,2.19],[-0.18,1.72],[-0.1,1.96],[0.14,0.7],[0.24,1.42],[0.4,1.53],[0.45,1.38],[0.74,0.67],[0.95,0.46]],
    SNOW = [[-6.0,4.97],[-5.0,3.99],[-4.0,3.5],[-3.0,3.03],[-2.0,2.05],[-1.0,1.57],[0.0,0.82],[1.0,0.03],[2.0,-0.75],[3.0,-1.58],[4.0,-2.14],[5.0,-2.98],[6.0,-3.88]],
    HEAT = [[37,37,37,37,37,38,37,37,37,40,42,44,46,48,49,51,52,58,67,76,86,95,104],[34,34,34,34,34,34,34,34,35,37,39,41,43,44,46,47,51,58,68,77,87,96,105],[32,31,31,31,31,31,31,31,32,34,36,38,40,41,43,46,51,59,69,79,88,97,105],[29,28,28,27,27,27,28,28,30,31,33,35,36,38,41,45,51,60,71,81,90,98,106],[27,26,25,24,24,24,24,26,27,28,30,32,33,35,39,45,52,63,74,84,92,100,106],[25,23,22,21,20,21,21,23,25,26,27,28,30,33,38,44,53,66,78,88,95,101,106],[22,20,19,18,17,18,19,20,22,23,24,25,28,32,37,44,55,70,82,90,96,101,106],[20,18,16,15,14,15,16,17,18,20,21,23,26,31,37,44,59,76,85,91,96,100,105],[19,16,14,13,12,13,13,14,15,16,18,21,24,29,36,46,67,80,86,90,95,99,103],[17,15,13,12,11,11,11,11,12,13,15,18,23,28,36,51,74,81,85,88,92,96,100],[17,14,13,12,11,10,10,10,10,10,11,14,19,26,32,51,76,79,83,86,90,94,98],[16,14,13,12,12,11,11,10,10,11,13,16,21,26,36,72,73,76,80,84,87,91,95],[15,14,13,13,12,12,12,12,13,15,19,23,28,35,45,60,68,73,78,81,85,89,93],[15,14,14,14,13,13,13,14,16,19,23,28,33,40,48,57,65,71,75,79,83,87,91],[15,15,14,14,14,14,15,16,19,22,27,31,37,44,50,58,65,70,74,78,82,85,89],[16,15,15,15,15,15,17,19,22,26,30,35,41,47,53,59,65,70,73,78,81,85,88],[16,16,16,16,16,17,19,21,25,29,34,39,44,50,55,61,66,70,74,77,81,84,87],[16,16,16,16,17,19,21,24,28,32,37,42,47,52,57,63,67,71,74,77,80,83,86],[16,16,17,17,19,21,24,27,31,35,39,44,49,54,59,64,67,71,74,77,80,83,85],[17,17,17,18,20,23,26,30,33,37,42,46,51,55,60,64,68,70,73,76,79,82,85],[17,18,18,20,22,25,28,32,35,39,43,48,52,56,61,64,67,70,73,75,78,81,84],[18,18,19,21,24,27,30,33,36,40,44,48,52,56,60,63,66,69,72,75,77,80,83],[18,19,21,23,25,28,31,34,37,41,44,48,52,55,59,62,65,68,71,74,77,79,82]]; // how badly the video frame fits with the camera there: every 4 m, x 1290 to 1378, y 3750 to 3838 (make/howscan/pose.py)
  const FT = 3.28084,
    ICON = `<svg viewBox="0 0 20 20" aria-hidden="true"><path class="p" d="M5 3l12 7-12 7z"/><path class="q" d="M4 3h4v14H4zM12 3h4v14h-4z"/></svg>`,
    more = (t, body) => `<details class="h-more"><summary>${t}</summary><div>${body}</div></details>`,
    out = (h, t) => `<a href="${h}" target="_blank" rel="noopener">${t}</a>`;

  /* where the video's camera could have been: dark fits, pale doesn't */
  const heat = () => {
    const n = HEAT.length,
      s = 15,
      X = (x) => ((x - 1288) / 4) * s,
      Y = (y) => ((y - 3748) / 4) * s,
      col = (c) => (c < 12 ? "#ffa877" : c < 16 ? "#e07f4c" : c < 24 ? "#a85a35" : c < 36 ? "#714029" : "#452a1d"),
      spot = (x, y, t, up) => `<circle cx="${X(x)}" cy="${Y(y)}" r="6" fill="none" stroke="#fff" stroke-width="2.5"/><text x="${X(x)}" y="${Y(y) + (up ? -13 : 25)}" text-anchor="middle" class="on">${t}</text>`;
    return `<figure class="h-fig h-heat"><figcaption><h4>Where was the camera?</h4></figcaption><svg viewBox="0 0 ${n * s} ${n * s}" role="img" aria-label="529 possible camera positions tried. The best is beside the bush we marked; the lower bushes fit four times worse">${HEAT.map((r, j) => r.map((c, i) => `<rect x="${i * s}" y="${j * s}" width="${s - 1}" height="${s - 1}" fill="${col(c)}"><title>${1290 + i * 4}, ${3750 + j * 4}: ${c}</title></rect>`).join("")).join("")}${spot(1326.6, 3794, "Bush jump", 1)}${spot(1347, 3787, "Lower bushes", 0)}</svg><p class="h-key"><span><i style="--k:#ffa877"></i>Fits</span><span><i style="--k:#a85a35"></i>Poor</span><span><i style="--k:#452a1d"></i>No chance</span></p><p class="small">300 feet on a side, north up, one square every 13 feet. Color is the leftover error after the best possible aim, tilt and lens at that spot.</p></figure>`;
  };
  /* a cut down the fall line through the bush, true to scale */
  const cut = () => {
    const W = 560,
      H = 420,
      k = 41,
      X = (d) => W / 2 - 10 + d * k,
      Y = (z) => H / 2 - 4 - z * k * 0.86,
      at = ([d, z]) => `${X(d).toFixed(1)} ${Y(z).toFixed(1)}`;
    return `<figure class="h-fig h-cut"><figcaption><h4>A slice down the fall line, through the bush</h4></figcaption><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Laser hits on the ground, thirteen on the bush, and the usual February 1 snow surface, which covers about 32 of its 83 inches"><path d="M${SNOW.map(at).join("L")}L${at([6, -4.8])}L${at([-6, 4.1])}Z" fill="#dfeaf3" fill-opacity=".2"/><path d="M${SNOW.map(at).join("L")}" fill="none" stroke="#dfeaf3" stroke-width="2.5"/>${GROUND.map((p) => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="3.4" fill="#c89f80"/>`).join("")}${BUSH.map((p) => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="6.5" fill="#ffa877" stroke="#1d110b" stroke-width="1.5"/>`).join("")}<text x="${X(0.55)}" y="${Y(2.3)}" class="on">13 hits on the bush,</text><text x="${X(0.55)}" y="${Y(2.3) + 20}" class="on">the top one 6.9 feet up</text><text x="${X(2.7)}" y="${Y(-0.55)}" >Snow, usual February 1</text><text x="${X(-5.7)}" y="${Y(1.7)}">Ground hits</text><text x="${X(-3.4)}" y="${Y(-1.5)}">No ground hits under it:</text><text x="${X(-3.4)}" y="${Y(-1.5) + 19}">the bush took them all</text><path d="M${X(-0.75)} ${Y(-1.32)}L${X(-0.1)} ${Y(-0.25)}" stroke="#dcc0af" stroke-width="1.5"/><path d="M${W - 26 - k * 3.048} ${H - 16}h${k * 3.048}" stroke="#fdf0e6" stroke-width="3"/><text x="${W - 26 - k * 1.524}" y="${H - 24}" text-anchor="middle">10 feet</text></svg><p class="small">Every return within about 4 feet of the line, one pass at 1:27 pm. The slope is 36 degrees.</p></figure>`;
  };

  /* name, gist, words, state, ms, start, labels: [x, y in map meters, meters over the snow, words, kind] */
  const UP = { x: 0, y: -10, z: 130, d: 880, yaw: 214, pitch: -30, fov: 42 },
    STEPS = [
      {
        name: "The free map",
        gist: "a point every 10 meters",
        html: `<p>This is Sierra, the high chair at Copper, looking uphill. It's the national elevation map, which is free and is what a lot of 3D maps stand on. There's one height every 10 meters.</p><p>The heights themselves are good. What's gone is everything smaller than a house: the rolls, the gullies, the bench halfway down. You can tell it's steep. You couldn't pick a line on it.</p>${more("The workings", `<p>USGS 3DEP, one third arc second, tile n40w107, resampled to a 10 m grid here. Against our own half-meter ground its median error on this square is 0.7 feet, and 9 in 10 points are within 2.1. So the loss is shape, not height: a 10 m grid can't hold anything narrower than about 20 m.</p>`)}`,
        state: { ...UP, h10: 1, hs: 0, snow: 0, grid: 1, snowy: 0 },
        ms: 1800,
      },
      {
        name: "Ten seconds with a laser",
        gist: "1.3 million returns, September 8, 2016",
        html: `<p>On September 8, 2016 a survey plane flew over Sierra twice, once at 1:17 in the afternoon and again at 1:27. It took 7 seconds the first time and 10 the second. On that second pass about 84,000 pulses a second landed in this square alone, and every one that bounced back was saved with its time.</p><p>The dots here land in the order the plane measured them, a bit faster than it flew.</p>${more("The workings", `<p>Survey: CO Central Western 2016, quality level 2, from the ${out("https://registry.opendata.aws/usgs-lidar/", "open USGS lidar archive on AWS")} (EPT, read by octree node). This square is 640 m on a side: 1,298,083 returns from 1,129,425 pulses, or 2.8 pulses per square meter. Flight lines 904 and 905, ground speed 81 to 84 m/s (about 185 mph), one heading south and one back north. We draw 22% of the returns, and all of them within 45 m of the bush.</p><p>Jackson's scan has 32 to 44 pulses per square meter and Alta's 27 or more. Copper's is ten years old and thin, which is why it's the hard case and why we're showing you this one.</p>`)}`,
        state: { ...UP, d: 860, yaw: 206, pitch: -34, a: 0, dots: 1, hs: 0, snow: 0, size: 1.5, min: 0.9 },
        ms: 11000,
        start: { reveal: 0 },
        clock: 1,
      },
      {
        name: "Sort the hits",
        gist: "70% ground, 30% everything else",
        html: `<p>The survey company sorts the hits into ground and not ground, and that's all you get. 389,371 of these are just "not ground". A spruce, a lift cable, a willow, the station roof and the top of a rock are all the same thing in the file.</p><p>One hint helps. A laser pulse has spread to a foot or two across by the time it lands, so in a tree part of it stops at the top, part at a branch and part at the dirt. Those are the green ones here, more than one return from one shot. Blue is a single return that isn't ground, and that's where the bushes, cables and dropped rock hide.</p>${more("The workings", `<p>Class 2 (ground): 908,712 returns. Class 1 (unclassified): 389,371. 77% of returns are the only one from their pulse; the most from one pulse here is 6.</p><p>The ground filter is built for forests and hills, so it throws away narrow rock on steep faces. At A-Basin, Granddad's is a fin 10 feet wide and every hit on it was filed as "not ground", so our ground and our cliff list had no rock there at all until we saw it in a video and put it back by hand. Since then the single returns on steep ground get a second look: the near-infrared photo tells rock from bushes.</p>`)}`,
        state: { ...UP, x: -60, y: -40, z: 120, d: 430, yaw: 232, pitch: -20, a: 0, dots: 1, kind: 1, hs: 0, snow: 0, size: 1.25, min: 0.9 },
        ms: 2600,
      },
      {
        name: "Pull the trees off",
        gist: "bare ground, every half meter",
        html: `<p>Lift off everything that isn't ground and fill the gaps between hits. Now there's a height every half meter instead of every ten, and you can see the bench, the gully that feeds it and the cat road cut across the bottom.</p><p>This is the layer everything else stands on. If it's wrong, the snow, the shade, the steepness and the cliffs are all wrong with it.</p>${more("The workings", `<p>Half-meter cells from class 2 returns, gridded per 768 m square, best survey first and an older one only where the best has holes. Mean gap between our ground and the raw ground hits here: 1 to 2 inches. Returns the filter dropped on treeless cliffs go back in by rule.</p><p>Ground hits per square meter: Copper 2, A-Basin 2 to 3, Winter Park 3, Highlands and Snowmass about 10, Steamboat 3 up high and about 10 lower, Alta and Snowbird 10 to 15, Jackson 17 to 19.</p>`)}`,
        state: { ...UP, x: -40, y: -60, d: 640, yaw: 222, pitch: -30, hs: 0, hb: 1, snow: 0, bare: 1, dots: 0.0, kind: 1, off: 1, size: 2.6, snowy: 0 },
        ms: 3200,
        start: { dots: 1, a: 1 },
      },
      {
        name: "Put the trees back",
        gist: "3,509 of them in this square",
        html: `<p>Then the trees go back one at a time, each in its own spot at its own height. A tree is the highest hit around, standing well above the ground, with nothing taller next to it.</p><p>That rule also finds chairlift towers, chairs, roofs and boulders, so most of the work is throwing things out. At Alta our line for the Supreme lift was up to 150 feet off, and for a while we had a row of nice spruces growing where the chairs hang.</p>${more("The workings", `<p>A tree is a local top between about 3 and 148 feet, in this box after a second read with bushes down to 3 feet near the jumps. Median height here is 37 feet, the tallest 99. Out: tops within 9 m of a lift line, on roads and lots, on roofs, and anything with under 15% green in a 7.5 m window in both the 2021 and 2023 infrared photos (704 trees at Copper).</p><p>On cliffs the highest hit over smoothed ground looks just like a small tree. So a tree has to stand 0.9 times taller than the ground drops within 2 m, or 1.6 times where the photo is among the least green quarter. That got rid of the forest we had planted on A-Basin's East Wall. The cost: on steep ground we also lose some real small trees, by eye perhaps a quarter to a half of the ones dropped there.</p><p>What a scan this thin can see, from thinning Alta's dense one on purpose: at 2 pulses per square meter you find 87% of trees over 30 feet, 47% of 8 to 16 footers, and 25% of bushes 4 to 8 feet tall.</p>`)}`,
        state: { ...UP, x: -40, y: -60, d: 640, yaw: 206, pitch: -26, hs: 0, hb: 1, snow: 0, bare: 1, trees: 1, snowy: 0 },
        ms: 3400,
      },
      {
        name: "Hold it up to a photo",
        gist: "August 31, 2023",
        html: `<p>The plane flew in 2016 and people keep cutting trees and building things. So the whole mountain gets laid under a summer air photo. Trees standing where there's now a roof or a road come out. Dots on bare rock come out. A crown with no dot goes on a list.</p><p>Seven years apart and from two different planes, they line up. Look at the shadows of the lift towers sitting right on the line.</p>${more("The workings", `<p>Photo: USDA NAIP, 0.3 m, flown August 31, 2023, four bands with near infrared. 47,000 trees were added on and around Copper's black and steeper runs after this check, on top of 312,000. A second model then tested 900 of the new ones against laser and infrared, and all 900 passed.</p><p>Photos lean a few meters on steep ground, because they're straightened with a coarser height map. So we judge the pattern and not single meters.</p>`)}`,
        state: { ...UP, x: -20, y: -20, d: 780, yaw: 206, pitch: -52, hs: 0, hb: 1, snow: 0, photo: 1, trees: 0.0, lift: 1, snowy: 0 },
        ms: 2600,
      },
      {
        name: "Make it February",
        gist: "38 inches at the snow station",
        html: `<p>Nobody skis a mountain in August. So the snowpack goes on, and it doesn't go on evenly. Wind strips the ribs and packs the gullies, steep rock sheds, and small bumps disappear.</p><p>We didn't guess at that. NASA has flown laser scans of some of these ranges in winter, so you can subtract summer from winter and see where the snow went. This is the usual February 1 depth, and the live map also has it as it was on December 24, when there was about half as much.</p>${more("The workings", `<p>Depth: the middle value for February 1 at the Copper Mountain SNOTEL (38 inches at 10,500 feet), more higher up, by a factor from stations at several heights. On this square it comes out at 39 to 48 inches over the middle half of the ground.</p><p>Shape: hollows are filled and humps shaved by an amount that grows with depth. That rule was fitted on NASA's flights over Highlands and Copper in April 2019 and first checked at A-Basin. Then we wrote down three pass marks and opened new scans. Deep snow at Snowbird, March 18, 2021: passed. Where it was deepest, hollows had filled 1.27 times as much as plain evening-out would do. The mark was 0.8 to 1.5 and our rule draws 1.1 to 1.2, on 43,500 hollow cells. Idaho in midwinter: couldn't say, 702 cells where we'd asked for 1,500, and what there was pointed to less filling than we draw. So thin-snow gullies may show more than our map has them.</p><p>Snow stays off ground over 48 degrees that drops 3 m or more. Ridges the wind keeps bare come from Sentinel-2 satellite passes of ordinary midwinters.</p>`)}`,
        state: { ...UP, x: -40, y: -60, z: 120, d: 760, yaw: 214, pitch: -22, trees: 1, wide: 1, lift: 1 },
        ms: 3000,
        start: { snowy: 0 },
      },
      {
        name: "Find the bush jump",
        gist: "7 landmarks, 529 places to stand",
        html: `<p>There's a jump on Sierra that people call the bush jump, because from the chair it looks like a bush covered in snow. It's on no trail map. We had one ${out("https://www.youtube.com/watch?v=qv0Pi2u4OUI&t=14s", "29-second helmet video")} and a tip that it's "slightly off to the side" of Sierra.</p><p>So we worked out where the skier's helmet was. Stop the video at 0:14 and mark what can't move: two lift towers, the bottom station, a roof, the edge of the woods on the left, a clump of trees and the big ones on the right. Then stand a pretend skier at every spot on the slope, aim the camera as well as it can be aimed, and measure how far off those seven things land.</p>${heat()}<p>The view beside this is drawn from our map, standing where the fit says. Press the video and compare. The other bushes, a bit lower down, were the first guess, and they don't work: from there the big trees would already be behind you.</p>${more("The workings", `<p>Seven unknowns per spot (eye height, heading, tilt, roll, lens length, and how much of a fisheye it is), solved by least squares with a soft loss, each landmark weighted by how sharply it can be read (4 pixels for a tower, 22 for the edge of the big trees). Prior: eyes 2.2 m over the snow, give or take 0.7.</p><p>Best: 1322, 3790 in map meters, cost 9.5. Standing at the lower bushes: 38. The first solve, with more care about the tree edges, had the gap at about ten times. This one was redone from scratch on December 29 with a plainer camera model, and its best spot is 23 feet from the first one's, which is where we stand for the view here. Call the jump itself good to 12 feet or so and not better.</p><p>A spot only gets a name on the map when at least three separate things line up. A good guess gets a question mark. Anything less stays off: there's a motorcycle jump somewhere in Upper Enchanted Forest that we've watched five videos for and can't place.</p>`)}`,
        state: { x: -118, y: -157, z: 195.6, d: 0, yaw: 46, pitch: -25, fov: 66, trees: 1, wide: 1, lift: 1 },
        ms: 3800,
        labels: [[1326.6, 3794, 0.8, "The bush", "hot"], [1391, 3700, 9, "Tower 5"], [1476, 3592, 9, "Tower 6"], [1430, 3377, 6, "Station roof"], [1744, 3254, 4, "Bottom station"], [1349, 3690, 9, "Edge of the woods"], [1347, 3799, 14, "The big trees"]],
      },
      {
        name: "Thirteen laser hits",
        gist: "what the jump really is",
        html: `<p>Here's the jump as the plane saw it: thirteen hits. No rock, no lip. One bush just under 7 feet tall on an even slope of about 36 degrees. The ground hits stop right under it because the branches caught everything.</p>${cut()}<p>That also explains why it takes a while to fill in. On a usual February 1 our snow is 32 inches deep there, which covers less than half the bush.</p><p>We don't draw a cliff where there isn't one. It's marked as a jump, with a note that it's snow on a bush.</p>${more("The workings", `<p>Hits within 2 m of 1326.6, 3794 and more than half a meter off a plane fitted to the ground hits around it: 13, all from flight line 905, 0.9 to 2.1 m up, 11 of them single returns. In a scan this thin, three bushes in four that size leave no trace, so finding this one took some luck. That's why the video came first and the laser second.</p><p>Height in the slice is above the ground at the bush. The slope reads 35 to 40 degrees depending on how wide a patch you fit.</p>`)}`,
        state: { x: -113, y: -153.6, z: 190.4, d: 11.5, yaw: 318, pitch: -9, fov: 40, hs: 0, hb: 1, snow: 0, bare: 1, a: 1, dots: 1, kind: 1, only: 1, size: 0.075, min: 1.6, snowy: 0 },
        ms: 3800,
        labels: [[1327, 3794.9, 2.1, "6.9 feet", "hot", 46]],
      },
      {
        name: "On the map",
        gist: "55 spots like it, seven maps",
        html: `<p>That's one pin. Tap it on the live map and it tells you what it is, how steep, when it fills in, and plays the video from the right second.</p><p>There are 55 of these spots across the seven maps, next to 1,228 run lines and 101 lifts, on 2,265,355 trees.</p><p><a class="btn" href="#map-copper">Open Copper in 3D</a></p>`,
        state: { ...UP, x: -60, y: -90, z: 150, d: 620, yaw: 222, pitch: -22, trees: 1, wide: 1, lift: 1 },
        ms: 3000,
        labels: [[1326.6, 3794, 3, "Bush jump", "pin"], [1276, 3868, 3, "Upper bush hit", "pin"], [1476, 3957, 3, "Onion Roll", "pin"], [1430, 3377, 14, "Sierra", "lift"]],
      },
    ];

  const html = () => `<section class="band h-make" id="h-make"><div class="h-mhead"><div><h2>From a plane to a pin on the map</h2><p class="sub">One steep corner of Copper, start to finish. Press a card and the mountain beside it does what the card says. Drag to look around.</p></div><button type="button" class="x-all h-mall">${ICON}<span>Play it all</span></button></div>
  <div class="h-mpane"><div class="h-mstick"><p class="h-mnow"><b></b><span></span></p><div class="h-mframe"><img alt="" hidden><canvas role="img" aria-label="The slope under Copper's Sierra lift in 3D"></canvas><div class="h-mlabels" aria-hidden="true"></div><p class="h-mwait" hidden></p></div><div class="h-mdots" role="group" aria-label="Steps">${STEPS.map((s, i) => `<button type="button" data-step="${i}" aria-label="${s.name}"></button>`).join("")}</div></div></div>
  <div class="h-mcards">${STEPS.map((s, i) => `<section class="h-mcard${i ? "" : " open"}" data-n="${i}"><h3><button type="button" class="x-tab" data-step="${i}" aria-expanded="${!i}"><b>${s.name}</b><span>${s.gist}</span></button></h3><div class="h-mroom"><div><div class="h-min">${s.html}${STEPS[i + 1] ? `<button type="button" class="x-onward" data-step="${i + 1}">Next: <b>${STEPS[i + 1].name}</b></button>` : ""}</div></div></div></section>`).join("")}</div></section>`;

  /* ---- the player ---- */
  let S = null, // the scene
    at = 0,
    all = 0, // the timer of "Play it all"
    asked = false;
  const box = () => document.getElementById("h-make"),
    still = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
  const TOTAL = [324231, 973852, 7.46, 10.1];
  function caption(s) {
    const el = box()?.querySelector(".h-mnow");
    if (!el) return;
    const k = STEPS[at];
    let b = k.name,
      t = k.gist;
    if (k.clock && s) {
      const T = Math.min(1, s.reveal) * S.D.T,
        two = T > TOTAL[2],
        sec = two ? 27 * 60 + 31.1 + (T - TOTAL[2]) : 17 * 60 + 54.1 + T,
        got = Math.round(two ? TOTAL[0] + TOTAL[1] * Math.min(1, (T - TOTAL[2]) / TOTAL[3]) : (TOTAL[0] * T) / TOTAL[2]);
      b = `1:${Math.floor(sec / 60)}:${String(Math.floor(sec % 60)).padStart(2, "0")} pm`;
      t = `${two ? "second" : "first"} pass, ${got.toLocaleString("en-US")} returns`;
    }
    el.firstChild.textContent = b;
    el.lastChild.textContent = t;
  }
  function tell(s, api) {
    const L = box()?.querySelector(".h-mlabels");
    if (!s) return fallback();
    caption(s);
    if (!L) return;
    const list = STEPS[at].labels || [];
    if (L.dataset.at !== String(at)) {
      L.dataset.at = at;
      L.innerHTML = list.map(([, , , t, k = ""]) => `<span class="${k}"><b>${t}</b></span>`).join("");
    }
    const [W, H] = api.size,
      put = [];
    list.forEach(([mx, my, up, , , over = 20], i) => {
      const [x, y] = api.S(mx, my),
        bare = STEPS[at].state.hb,
        z = (Math.abs(x) < 319 && Math.abs(y) < 319 ? api.height(x, y, bare ? api.D.gb : api.D.gs) : api.top(x, y)) + up,
        p = api.at([x, y, z]),
        el = L.children[i],
        on = p && p[0] > 4 && p[0] < W - 4 && p[1] > 4 && p[1] < H + 30;
      el.style.opacity = on ? 1 : 0;
      if (!on) return;
      const w = el.firstChild.offsetWidth;
      let ly = Math.min(H - 34, Math.max(24, p[1] - over)),
        lx = Math.min(W - w / 2 - 6, Math.max(w / 2 + 6, p[0]));
      for (let g = 0; g < 9 && put.some((q) => Math.abs(q[0] - lx) < (q[2] + w) / 2 + 8 && Math.abs(q[1] - ly) < 26); g++) ly -= 13;
      ly = Math.max(16, ly);
      put.push([lx, ly, w]);
      el.style.setProperty("--x", `${lx}px`);
      el.style.setProperty("--y", `${ly}px`);
      el.style.setProperty("--l", `${Math.max(0, p[1] - ly - 12)}px`);
      el.style.setProperty("--dx", `${p[0] - lx}px`);
    });
  }
  function fallback(why) {
    const b = box();
    if (!b) return;
    S = null;
    b.classList.add("still");
    const im = b.querySelector(".h-mframe img");
    im.hidden = false;
    im.src = `assets/how3d/step-${at}.webp`;
    im.alt = STEPS[at].name;
    b.querySelector(".h-mwait").hidden = true;
  }
  async function wake() {
    if (asked) return;
    asked = true;
    const b = box(),
      w = b.querySelector(".h-mwait");
    w.hidden = false;
    w.textContent = "Loading the scan, 2 MB";
    try {
      if (typeof DecompressionStream === "undefined") throw Error("no unpacking here");
      const D = await HOW3D.read();
      if (box() !== b) return (asked = false);
      S = HOW3D.scene(b.querySelector("canvas"), D, tell);
      if (!S) throw Error("no WebGL 2");
      window.HOWSCENE = S; // for the tests
      S.go(STEPS[at].state, 0, STEPS[at].start);
      await S.ready;
      w.hidden = true;
      if (STEPS[at].start) step(at);
    } catch (e) {
      console.info("the 3D story shows its pictures:", e.message);
      if (box() === b) fallback();
    }
  }
  function step(i, by) {
    const b = box();
    if (!b) return;
    at = i;
    b.querySelectorAll(".h-mcard").forEach((c, n) => {
      const on = n === i;
      c.classList.toggle("open", on);
      c.querySelector(".x-tab").setAttribute("aria-expanded", on);
    });
    b.querySelectorAll(".h-mdots button").forEach((d, n) => (d.classList.toggle("on", n === i), d.classList.toggle("been", n < i)));
    caption();
    const k = STEPS[i];
    if (S) S.go(k.state, still() ? 0 : k.ms, still() ? null : k.start);
    else if (b.classList.contains("still")) fallback();
    else wake();
    if (by) {
      /* the opened card's head to just under the bar, or under the picture on a narrow screen, once the one above it has folded */
      const cards = [...b.querySelectorAll(".h-mcard")],
        y0 = cards[0].getBoundingClientRect().top + scrollY + cards.slice(0, i).reduce((t, c) => t + c.querySelector(".x-tab").offsetHeight - 10, 0),
        narrow = matchMedia("(max-width: 1000px)").matches,
        gap = narrow ? b.querySelector(".h-mpane").offsetHeight + 6 : 84;
      if (narrow || Math.abs(y0 - gap - scrollY) > innerHeight * 0.45) scrollTo({ top: y0 - gap, behavior: still() ? "auto" : "smooth" });
    }
  }
  function halt() {
    clearTimeout(all);
    all = 0;
    const p = box()?.querySelector(".h-mall");
    if (p) p.classList.remove("on"), (p.lastChild.textContent = "Play it all");
  }
  function run(i) {
    step(i, 1);
    const wait = Math.max(5200, STEPS[i].ms + 3200);
    all = STEPS[i + 1] && box() ? setTimeout(() => (box() ? run(i + 1) : (all = 0)), wait) : 0;
    if (!all) setTimeout(halt, 200);
  }
  document.addEventListener("click", (e) => {
    const b = box();
    if (!b || !b.contains(e.target)) return;
    if (e.target.closest(".h-mall")) {
      if (all) return halt();
      const p = b.querySelector(".h-mall");
      p.classList.add("on");
      p.lastChild.textContent = "Pause";
      return run(at >= STEPS.length - 1 ? 0 : at);
    }
    const s = e.target.closest("[data-step]");
    if (s) halt(), step(+s.dataset.step, 1);
  });
  /* the scan is 2 MB, so it is fetched when the story is near the screen, not with the page */
  function arrive() {
    halt();
    S?.stop();
    S = null;
    at = 0;
    asked = false;
    const b = box();
    if (!b) return;
    b.querySelector(".h-mdots button").classList.add("on");
    caption();
    new IntersectionObserver((x, o) => x.some((q) => q.isIntersecting) && (o.disconnect(), wake()), { rootMargin: "200px" }).observe(b);
  }
  return { html: () => (queueMicrotask(arrive), html()), more, step, STEPS };
})();
