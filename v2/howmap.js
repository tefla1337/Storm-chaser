/* How a map is made, told on one jump at Alta: the cards and what each one does. Some move the 3D scan (how3d.js), some lay our own live map over it, drawn from the same camera on the day it looked like that. Real data throughout; make/howscan/ has the scripts and the numbers. */
"use strict";
const HOWMAP = (() => {
  const GROUND = [[-5.82,3.92],[-5.76,3.86],[-5.59,3.79],[-5.27,3.58],[-5.19,3.46],[-5.0,3.46],[-4.7,3.12],[-4.61,3.06],[-4.5,2.98],[-4.43,3.0],[-4.02,2.7],[-3.92,2.61],[-3.88,2.59],[-3.43,2.34],[-3.32,2.2],[-3.3,2.12],[-2.87,1.92],[-2.76,1.8],[-2.54,1.67],[-2.3,1.48],[-2.19,1.42],[-1.95,1.28],[-1.71,1.06],[-1.59,1.1],[-1.41,0.91],[-1.36,1.12],[-0.82,0.58],[0.68,-0.54],[0.9,-0.75],[0.94,-0.76],[1.23,-0.89],[1.49,-1.03],[1.53,-1.16],[1.56,-1.18],[1.81,-1.35],[2.07,-1.62],[2.15,-1.6],[2.4,-1.78],[2.65,-2.02],[2.73,-2.0],[2.98,-2.2],[3.25,-2.48],[3.31,-2.59],[3.55,-2.75],[3.85,-2.94],[3.89,-3.02],[4.12,-3.08],[4.43,-3.48],[4.46,-3.36],[4.6,-3.62],[4.99,-3.9],[5.04,-3.85],[5.18,-4.12],[5.57,-4.32],[5.64,-4.27],[5.77,-4.58],[6.02,-4.81]],
    BUSH = [[-1.05,2.39],[-0.95,1.92],[-0.71,1.93],[-0.48,1.5],[-0.33,2.19],[-0.18,1.72],[-0.1,1.96],[0.14,0.7],[0.24,1.42],[0.4,1.53],[0.45,1.38],[0.74,0.67],[0.95,0.46]],
    SNOW = [[-6.0,4.97],[-5.0,3.99],[-4.0,3.5],[-3.0,3.03],[-2.0,2.05],[-1.0,1.57],[0.0,0.82],[1.0,0.03],[2.0,-0.75],[3.0,-1.58],[4.0,-2.14],[5.0,-2.98],[6.0,-3.88]],
    HEAT = [[37,37,37,37,37,38,37,37,37,40,42,44,46,48,49,51,52,58,67,76,86,95,104],[34,34,34,34,34,34,34,34,35,37,39,41,43,44,46,47,51,58,68,77,87,96,105],[32,31,31,31,31,31,31,31,32,34,36,38,40,41,43,46,51,59,69,79,88,97,105],[29,28,28,27,27,27,28,28,30,31,33,35,36,38,41,45,51,60,71,81,90,98,106],[27,26,25,24,24,24,24,26,27,28,30,32,33,35,39,45,52,63,74,84,92,100,106],[25,23,22,21,20,21,21,23,25,26,27,28,30,33,38,44,53,66,78,88,95,101,106],[22,20,19,18,17,18,19,20,22,23,24,25,28,32,37,44,55,70,82,90,96,101,106],[20,18,16,15,14,15,16,17,18,20,21,23,26,31,37,44,59,76,85,91,96,100,105],[19,16,14,13,12,13,13,14,15,16,18,21,24,29,36,46,67,80,86,90,95,99,103],[17,15,13,12,11,11,11,11,12,13,15,18,23,28,36,51,74,81,85,88,92,96,100],[17,14,13,12,11,10,10,10,10,10,11,14,19,26,32,51,76,79,83,86,90,94,98],[16,14,13,12,12,11,11,10,10,11,13,16,21,26,36,72,73,76,80,84,87,91,95],[15,14,13,13,12,12,12,12,13,15,19,23,28,35,45,60,68,73,78,81,85,89,93],[15,14,14,14,13,13,13,14,16,19,23,28,33,40,48,57,65,71,75,79,83,87,91],[15,15,14,14,14,14,15,16,19,22,27,31,37,44,50,58,65,70,74,78,82,85,89],[16,15,15,15,15,15,17,19,22,26,30,35,41,47,53,59,65,70,73,78,81,85,88],[16,16,16,16,16,17,19,21,25,29,34,39,44,50,55,61,66,70,74,77,81,84,87],[16,16,16,16,17,19,21,24,28,32,37,42,47,52,57,63,67,71,74,77,80,83,86],[16,16,17,17,19,21,24,27,31,35,39,44,49,54,59,64,67,71,74,77,80,83,85],[17,17,17,18,20,23,26,30,33,37,42,46,51,55,60,64,68,70,73,76,79,82,85],[17,18,18,20,22,25,28,32,35,39,43,48,52,56,61,64,67,70,73,75,78,81,84],[18,18,19,21,24,27,30,33,36,40,44,48,52,56,60,63,66,69,72,75,77,80,83],[18,19,21,23,25,28,31,34,37,41,44,48,52,55,59,62,65,68,71,74,77,79,82]]; // how badly the video frame fits with the camera there: every 4 m, x 1290 to 1378, y 3750 to 3838 (make/howscan/pose.py)
  const HITS=[[25.7,-26.1],[25.5,-26.1],[25.2,-25.9],[25.2,-26.1],[25.4,-26.2],[25.9,-26.7],[25.0,-26.0],[23.1,-24.7],[24.1,-25.5],[25.4,-26.5],[24.7,-26.1],[24.5,-26.0],[22.9,-24.6],[23.7,-25.5],[24.2,-25.9],[23.7,-25.6],[23.2,-25.2],[22.1,-24.3],[21.9,-24.0],[22.1,-24.4],[22.8,-25.0],[21.9,-24.3],[21.6,-24.0],[21.1,-23.4],[20.6,-23.1],[19.7,-22.6],[20.0,-22.8],[20.5,-23.1],[21.8,-24.4],[20.8,-23.6],[19.2,-22.2],[18.7,-21.8],[19.4,-22.4],[18.5,-21.7],[18.2,-21.5],[17.0,-20.6],[18.6,-21.9],[18.8,-22.1],[18.4,-21.9],[18.1,-21.7],[17.0,-20.7],[16.8,-20.5],[16.5,-20.2],[17.5,-21.4],[18.0,-21.8],[17.7,-21.7],[17.2,-21.2],[16.9,-20.9],[16.6,-20.6],[16.4,-20.4],[16.1,-20.1],[15.3,-19.3],[14.9,-19.1],[15.9,-20.1],[16.2,-20.3],[16.4,-20.6],[16.9,-21.1],[16.5,-20.8],[14.3,-18.7],[13.7,-18.1],[13.9,-18.5],[14.2,-18.8],[14.4,-19.0],[14.7,-19.2],[14.9,-19.4],[14.3,-19.0],[14.1,-19.1],[14.2,-19.2],[13.4,-18.6],[12.2,-17.1],[13.7,-18.9],[10.8,-16.1],[12.0,-17.1],[12.5,-17.8],[11.0,-16.4],[10.0,-15.4],[9.6,-15.1],[10.1,-15.6],[10.3,-15.9],[10.8,-16.4],[11.3,-16.8],[11.6,-17.0],[11.0,-16.7],[10.2,-15.9],[8.7,-14.3],[8.6,-14.0],[8.8,-14.3],[9.3,-15.1],[9.8,-15.6],[7.9,-13.1],[7.6,-12.8],[7.4,-12.5],[7.1,-12.2],[6.6,-11.8],[6.1,-11.4],[6.9,-11.9],[5.7,-11.1],[5.2,-10.6],[5.9,-11.2],[6.1,-11.0],[5.4,-10.6],[4.7,-10.4],[6.0,-10.5],[5.4,-10.4],[5.2,-10.3],[4.1,-9.0],[5.1,-10.2],[5.3,-10.3],[5.6,-10.4],[5.0,-10.1],[3.5,-8.2],[3.5,-8.1],[1.5,-2.0],[1.3,-1.7],[1.5,-2.2],[0.1,-0.5],[-0.1,-0.4],[-0.6,-0.0],[0.4,-0.1],[-1.3,0.4],[-0.5,0.2],[0.3,0.1],[0.0,0.2],[-1.6,0.5],[-1.2,0.5],[0.2,-0.1],[-0.0,0.2],[-0.6,0.5],[-1.1,0.6],[-1.4,0.8],[-0.9,0.6],[-0.7,0.5],[-0.9,0.6],[-1.2,0.7],[-1.4,0.8],[-1.4,0.8],[-1.6,0.9],[-1.8,1.0],[-3.5,1.9],[-3.7,1.9],[-4.1,2.0],[-2.4,1.3],[-2.1,1.2],[-1.9,1.1],[-2.1,1.2],[-3.9,2.1],[-4.4,2.2],[-4.4,2.5],[-4.7,2.5],[-4.9,2.5],[-5.0,2.7],[-4.0,2.7],[-5.3,2.9],[-5.6,2.9],[-5.8,3.0],[-5.9,3.2],[-3.9,2.6],[-4.3,2.7],[-6.4,3.4],[-5.3,3.2],[-5.1,3.1],[-5.5,3.3],[-6.5,3.6],[-6.7,3.7],[-6.5,3.8],[-7.7,4.4],[-6.3,3.9],[-6.1,3.8],[-6.2,3.9],[-7.0,4.3],[-8.0,4.7],[-8.2,4.8],[-8.5,5.0],[-7.4,4.7],[-7.4,4.8],[-8.2,5.0],[-7.8,5.0],[-8.1,5.1],[-8.3,5.2],[-8.6,5.3],[-9.2,5.8],[-7.7,4.9],[-9.0,5.7],[-10.4,6.7],[-10.2,6.7],[-9.2,5.9],[-8.4,5.5],[-10.7,6.9],[-11.1,7.2],[-10.6,7.0],[-9.2,5.9],[-8.9,5.8],[-8.7,5.6],[-9.7,6.2],[-10.9,7.2],[-11.5,7.8],[-11.2,7.5],[-10.3,6.5],[-10.5,7.6],[-10.1,6.7],[-9.5,6.0],[-5.2,3.2],[0.2,-0.7],[-0.9,0.3],[-2.3,1.3],[1.5,-2.0],[1.4,-2.2],[3.7,-8.4],[7.9,-13.3],[9.5,-15.4],[11.4,-16.6],[11.8,-16.8],[11.3,-16.8],[15.8,-19.9],[16.1,-20.0],[16.8,-20.5],[16.4,-20.3],[18.1,-21.6],[17.1,-21.2],[20.3,-23.0],[19.5,-22.5],[22.7,-24.4],[20.2,-23.2],[25.1,-25.9],[25.4,-26.1],[22.1,-24.6],[24.6,-26.1],[9.8,-15.2],[-0.9,0.6],[-0.5,0.5],[-11.5,7.7],[-11.8,8.2],[-6.3,3.5],[-6.7,3.8],[-1.6,0.9],[0.5,-0.6],[5.0,-10.6],[14.8,-19.2],[15.7,-19.7],[16.3,-20.4],[17.6,-21.4],[21.2,-23.5],[19.3,-22.4],[23.4,-25.0],[22.8,-24.7],[22.5,-24.6],[26.0,-26.7],[-11.8,8.2],[-9.3,6.0],[-4.7,2.5],[-5.0,2.8],[-1.0,0.3],[11.5,-16.8],[17.0,-20.6],[17.4,-21.2],[21.0,-24.0],[22.0,-24.5],[22.4,-24.8],[25.4,-26.0],[23.6,-25.5]],
    PLANTS=[[23.2,-24.9],[15.4,-19.7],[13.5,-18.0],[13.2,-17.8],[13.4,-18.6],[9.0,-7.7],[8.6,-13.6],[8.2,-9.2],[9.3,-8.1],[8.8,-7.7],[8.4,-13.4],[7.5,-6.6],[7.2,-4.8],[7.9,-6.7],[8.4,-8.0],[7.4,-6.4],[6.9,-3.2],[7.8,-4.5],[6.0,-3.5],[4.2,-7.4],[6.2,-3.4],[3.2,-3.3],[2.9,-3.0],[3.4,-5.8],[4.4,-8.7],[2.3,-2.6],[3.1,-3.5],[4.0,-6.7],[3.0,-5.5],[1.8,-2.3],[3.3,-5.5],[2.3,-2.6],[2.0,-2.4],[2.0,-2.3],[1.9,-2.2],[0.9,-0.4],[1.2,-0.8],[-0.2,0.1],[-2.2,1.2],[-1.9,1.0],[-2.4,3.0],[-2.2,2.4],[-3.0,2.6],[-3.5,4.3],[-3.0,6.2],[-2.8,2.8],[-3.3,4.3],[-3.6,4.3],[-2.8,2.8],[-2.9,2.3],[-3.3,6.7],[-4.8,2.7],[-3.7,6.7],[-3.2,6.0],[-4.0,4.8],[-3.9,3.5],[-5.2,3.2],[-6.0,3.7],[-7.3,4.4],[-6.5,4.1],[-8.6,5.2],[-9.2,5.9],[-9.4,6.2],[-9.9,6.5],[-9.8,10.0],[-10.6,11.5],[-11.2,11.6],[-10.4,11.7],[-10.2,9.7],[-10.7,9.7],[-11.8,10.8],[-11.9,10.9],[-9.6,6.5],[-9.6,6.3],[-7.0,4.5],[-3.7,6.5],[-3.2,4.0],[-3.9,3.4],[-0.7,0.2],[-3.4,3.5],[-3.8,3.4],[-2.6,2.5],[-2.3,2.1],[-1.8,1.1],[2.8,-3.5],[3.3,-5.5],[5.3,-10.6],[6.9,-11.9],[7.1,-3.3],[6.3,-10.7],[6.7,-1.9],[7.7,-1.2],[7.0,-11.3],[7.6,-2.0],[9.9,-1.3],[13.9,-18.8],[20.4,-22.9],[23.1,-24.6],[23.0,-24.7],[22.6,-24.5],[22.1,-24.4],[24.2,-25.5],[23.9,-25.6],[22.4,-24.7],[22.0,-24.2],[20.6,-23.3],[20.0,-22.9],[19.8,-22.6],[18.4,-21.9],[20.5,-23.0],[15.8,-20.2],[15.2,-19.8],[14.8,-19.4],[17.4,-20.9],[15.0,-19.4],[16.0,-19.8],[16.9,-20.6],[15.3,-19.2],[12.6,-17.5],[12.5,-17.3],[12.9,-17.5],[14.5,-18.8],[8.2,-12.9],[7.4,-5.9],[8.4,-11.4],[8.6,-13.4],[8.7,-13.4],[8.3,-9.4],[7.7,-6.4],[7.2,-5.9],[8.2,-7.5],[8.0,-9.3],[8.6,-13.4],[6.6,-6.0],[7.0,-2.2],[4.8,-9.8],[4.7,-10.2],[2.8,-3.5],[4.1,-7.2],[-1.2,0.8],[-2.7,3.9],[-1.4,1.6],[-2.7,2.4],[-6.3,4.2],[-4.0,6.9],[-3.7,6.6],[-3.4,4.1],[-2.0,2.7],[-5.4,3.1],[-6.9,4.5],[-7.6,4.9],[-5.1,2.8],[-9.2,6.0],[-9.9,9.6],[-10.6,7.8],[-10.8,10.8],[-10.8,12.5],[-10.1,6.6],[-9.9,9.8],[-9.4,6.1],[-9.0,5.9],[-7.3,4.2],[-5.7,3.4],[-4.8,2.9],[-3.1,1.9],[-3.4,7.7],[-2.4,2.4],[-2.1,1.2],[-1.4,2.2],[-1.6,1.0],[0.9,-0.7],[2.9,-3.0],[4.5,-8.2],[4.2,-7.4],[3.3,-5.4],[3.0,-4.0],[4.2,-6.5],[4.4,-8.9],[7.4,-4.8],[7.2,-0.8],[8.9,-13.5],[10.7,-2.9],[14.2,-18.9],[14.6,-19.2],[14.9,-19.4],[15.3,-19.6],[15.2,-19.8],[15.9,-20.3],[19.5,-22.4],[18.4,-21.7],[21.8,-24.3],[23.2,-25.0],[-11.1,13.2],[-9.6,6.1],[-10.7,9.7],[-9.6,6.2],[-8.0,4.8],[-4.3,2.5],[-3.0,4.0],[-4.0,5.8],[-4.4,5.8],[-2.0,2.7],[-1.7,0.9],[-2.1,2.2],[-0.8,0.4],[1.8,-2.1],[4.2,-8.9],[4.9,-8.6],[6.5,-1.9],[5.5,-10.4],[5.3,-8.7],[7.8,-1.4],[7.9,-4.7],[8.6,-7.8],[8.4,-6.0],[8.2,-0.8],[8.0,-7.5],[9.2,-14.4],[10.4,-15.7],[10.6,-2.9],[13.0,-17.6],[12.2,-17.2],[14.2,-19.0],[15.9,-20.1],[16.8,-20.9],[19.8,-22.7],[23.9,-25.3],[22.4,-24.7],[24.8,-26.1],[25.9,-26.7]],
    BARE=[[-12.0,9.4],[-11.0,7.6],[-10.0,6.4],[-9.0,5.7],[-8.0,4.9],[-7.0,4.2],[-6.0,3.5],[-5.0,2.9],[-4.0,2.3],[-3.0,1.7],[-2.0,1.0],[-1.0,0.5],[0.0,0.0],[1.0,-1.0],[2.0,-3.2],[3.0,-6.1],[4.0,-8.6],[5.0,-10.2],[6.0,-11.0],[7.0,-12.1],[8.0,-13.4],[9.0,-14.7],[10.0,-15.7],[11.0,-16.4],[12.0,-17.1],[13.0,-18.0],[14.0,-18.9],[15.0,-19.5],[16.0,-20.2],[17.0,-20.9],[18.0,-21.6],[19.0,-22.2],[20.0,-22.9],[21.0,-23.6],[22.0,-24.3],[23.0,-24.9],[24.0,-25.5],[25.0,-26.1],[26.0,-26.6]],
    SNOW1=[[-12.0,10.2],[-11.0,8.9],[-10.0,7.8],[-9.0,6.9],[-8.0,6.1],[-7.0,5.3],[-6.0,4.5],[-5.0,3.8],[-4.0,3.1],[-3.0,2.3],[-2.0,1.5],[-1.0,0.6],[0.0,-0.2],[1.0,-1.3],[2.0,-3.3],[3.0,-5.4],[4.0,-7.3],[5.0,-8.6],[6.0,-9.6],[7.0,-10.7],[8.0,-11.9],[9.0,-12.9],[10.0,-13.8],[11.0,-14.6],[12.0,-15.3],[13.0,-16.1],[14.0,-16.8],[15.0,-17.6],[16.0,-18.3],[17.0,-19.0],[18.0,-19.7],[19.0,-20.4],[20.0,-21.0],[21.0,-21.7],[22.0,-22.4],[23.0,-23.0],[24.0,-23.6],[25.0,-24.2],[26.0,-24.8]],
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
    return `<figure class="h-fig h-heat"><figcaption><h4>Where was the camera?</h4></figcaption><svg viewBox="0 0 ${n * s} ${n * s}" role="img" aria-label="529 possible camera positions tried. The best is beside the bush we marked; the lower bushes fit four times worse">${HEAT.map((r, j) => r.map((c, i) => `<rect x="${i * s}" y="${j * s}" width="${s - 1}" height="${s - 1}" fill="${col(c)}"><title>${1290 + i * 4}, ${3750 + j * 4}: ${c}</title></rect>`).join("")).join("")}${spot(1326.6, 3794, "Bush jump", 1)}${spot(1347, 3787, "Lower bushes", 1)}</svg><p class="h-key"><span><i style="--k:#ffa877"></i>Fits</span><span><i style="--k:#a85a35"></i>Poor</span><span><i style="--k:#452a1d"></i>No chance</span></p><p class="small">300 feet on a side, north up, one square every 13 feet. Color is the leftover error after the best possible aim, tilt and lens at that spot.</p></figure>`;
  };
  /* a cut down the fall line through the bush, true to scale */
  const cut = () => {
    const W = 560,
      H = 420,
      k = 41,
      X = (d) => W / 2 - 10 + d * k,
      Y = (z) => H / 2 - 4 - z * k * 0.86,
      at = ([d, z]) => `${X(d).toFixed(1)} ${Y(z).toFixed(1)}`;
    return `<figure class="h-fig h-cut"><figcaption><h4>A slice down the fall line, through the bush</h4></figcaption><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Laser hits on the ground, thirteen on the bush, and the usual February 1 snow surface, which covers about 32 of its 83 inches"><path d="M${SNOW.map(at).join("L")}L${at([6, -4.8])}L${at([-6, 4.1])}Z" fill="#dfeaf3" fill-opacity=".2"/><path d="M${SNOW.map(at).join("L")}" fill="none" stroke="#dfeaf3" stroke-width="2.5"/>${GROUND.map((p) => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="3.4" fill="#c89f80"/>`).join("")}${BUSH.map((p) => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="6.5" fill="#ffa877" stroke="#1d110b" stroke-width="1.5"/>`).join("")}<text x="${X(0.55)}" y="${Y(2.3)}" class="on">13 hits on the bush,</text><text x="${X(0.55)}" y="${Y(2.3) + 20}" class="on">the top one 6.9 feet up</text><text x="${W - 14}" y="${Y(-0.55)}" text-anchor="end">Snow, usual February 1</text><text x="${X(-5.7)}" y="${Y(1.7)}">Ground hits</text><text x="${X(-3.4)}" y="${Y(-1.5)}">No ground hits under it:</text><text x="${X(-3.4)}" y="${Y(-1.5) + 19}">the bush took them all</text><path d="M${X(-0.75)} ${Y(-1.32)}L${X(-0.1)} ${Y(-0.25)}" stroke="#dcc0af" stroke-width="1.5"/><path d="M${W - 26 - k * 3.048} ${H - 16}h${k * 3.048}" stroke="#fdf0e6" stroke-width="3"/><text x="${W - 26 - k * 1.524}" y="${H - 24}" text-anchor="middle">10 feet</text></svg><p class="small">Every return within about 4 feet of the line, one pass at 1:27 pm. The slope is 36 degrees.</p></figure>`;
  };

  /* the drop, true to scale: a slice down the way it's skied */
  const drop = () => {
    const W = 440,
      H = 420,
      k = 13.5,
      X = (d) => 126 + d * k,
      Y = (z) => 128 - z * k,
      at = ([d, z]) => `${X(d).toFixed(1)} ${Y(z).toFixed(1)}`,
      inside = ([d, z]) => d > -8.6 && d < 22.6 && z < 8.6 && z > -21,
      dot = (P, c, r) => P.filter(inside).map((p) => `<circle cx="${X(p[0]).toFixed(1)}" cy="${Y(p[1]).toFixed(1)}" r="${r}" fill="${c}"/>`).join(""),
      snow = SNOW1.filter(([d]) => d >= -9 && d <= 21);
    return `<figure class="h-fig h-cut h-drop"><figcaption><h4>A slice down the line, through the lip</h4></figcaption><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="A cut through the Diving Board: 37 feet down within 20 feet on bare rock, 31 with a usual February 1 snowpack"><path d="M${snow.map(at).join("L")}L${at([21, -21.4])}L${at([-9, -21.4])}Z" fill="#dfeaf3" fill-opacity=".14"/>${dot(PLANTS, "#5fae74", 2)}${dot(HITS, "#d8b194", 2.4)}<path d="M${snow.map(at).join("L")}" fill="none" stroke="#eef5fa" stroke-width="2.5"/>
      <path d="M${X(0)} ${Y(0)}H${X(6.1)}" stroke="#ffa877" stroke-width="2" stroke-dasharray="5 4"/><path d="M${X(6.1)} ${Y(0)}V${Y(-11.15)}" stroke="#ffa877" stroke-width="2.5"/><circle cx="${X(0)}" cy="${Y(0)}" r="6" fill="#ffa877" stroke="#1d110b" stroke-width="1.5"/>
      <text x="${X(0) + 2}" y="${Y(0) - 34}" class="on">The lip</text><path d="M${X(0)} ${Y(0) - 28}v20" stroke="#fff" stroke-width="1.5"/><text x="${X(6.1) + 9}" y="${Y(0) + 5}" class="on">20 feet out</text><text x="${X(6.1) + 9}" y="${Y(-5.2)}" class="on">37 feet down on rock,</text><text x="${X(6.1) + 9}" y="${Y(-5.2) + 21}" class="on">31 on February snow</text><text x="${X(12.6)}" y="${Y(-12.4)}">Snow, a usual</text><text x="${X(12.6)}" y="${Y(-12.4) + 19}">February 1</text><text x="${X(-8.4)}" y="${Y(-6)}">Brown: hits</text><text x="${X(-8.4)}" y="${Y(-6) + 19}">on the ground</text><text x="${X(-8.4)}" y="${Y(-6) + 46}">Green: hits</text><text x="${X(-8.4)}" y="${Y(-6) + 65}">on trees</text><path d="M${X(-8.4)} ${H - 12}h${k * 3.048}" stroke="#fdf0e6" stroke-width="3"/><text x="${X(-8.4) + k * 3.048 + 8}" y="${H - 7}">10 feet</text></svg><p class="small">Both surveys, every hit within 4 feet of a line heading 297 degrees, thinned for drawing.</p></figure>`;
  };

  /* name, gist, words, state, ms, start, labels: [x, y in map meters, meters over the snow, words, kind], shot: a picture of our live map from HOME */
  const HOME = { x: 1, y: 2, z: 126, d: 84.21, yaw: 138.67, pitch: -4.05, fov: 38, same: 1, hb: 0, hs: 1, snow: 1, rock: 1, cold: 1, trees: 1, snowy: 1, wide: 1 },
    BACK = { x: 2, y: 2, z: 124, d: 118, yaw: 140, pitch: -9 },
    OVER = { x: 4, y: 0, z: 124, d: 640, yaw: 0, pitch: -84, fov: 15.5 },
    SPOT = [5900.8, 2046.3],
    VIDEO = "https://www.youtube.com/watch?v=JgDQSUYX63U&t=5s",
    WAS = [
      ["map-1223", "Dec 23", "1:34 pm"],
      ["map-1224", "Dec 24", "8:13 pm"],
      ["map-1225", "Dec 25", "11:30 am"],
      ["map-1225n", "Dec 25", "10:37 pm"],
      ["map-1226", "Dec 26", "4:47 pm"],
      ["map-now", "Today", ""],
    ],
    STEPS = [
      {
        name: "The first map",
        gist: "December 23, 1:34 pm",
        shot: "map-1223",
        html: `<p>There's a jump at Alta called the Diving Board, a narrow rock beside the Supreme lift. This is our map of it the day we made the first one, and the jump's right in the middle of the picture. You can't tell, because there's nothing there.</p><p>What you're looking at is a height every 16 feet, our wind colors (blue catches snow, orange gets scraped) and a fat red stripe for the lift. Every picture of our map in this story is from this exact spot, 90 yards out from the lip.</p>${more("The workings", `<p>1,332 by 1,014 heights, 5 m apart, averaged down from the USGS laser ground. The heights were fine: over this square the median error against today's ground is 0.6 feet, and 9 in 10 points are within 2.1. The shape was the problem. It has the ground falling 28 feet in 20 feet at the jump, as one smooth ramp. It's 37, and most of that is a wall.</p>`)}`,
        state: { ...HOME },
        ms: 1600,
      },
      {
        name: "Five seconds with a laser",
        gist: "August 9, 2018, 10:03 am",
        html: `<p>So we went back to the raw scan. On August 9, 2018 a survey plane went over this square, about two football fields on a side, in 4.7 seconds. The dots land in the order it measured them, about half as fast.</p><p>501,886 of them came back. The trees are already in there, and the cliff, and the lift. None of it has a name yet.</p>${more("The workings", `<p>Survey: Utah Central QL1, 2018, flight line 3603, off the ${out("https://registry.opendata.aws/usgs-lidar/", "open USGS lidar archive on AWS")} (EPT, read by octree node). The square is 200 m on a side: 501,886 returns from 362,010 pulses, 9 pulses and 6.6 ground hits per square meter. We draw 66% of them, and all of them within 22 m of the jump. A second survey flew six lines over it on August 28 and September 9, 2023, for another 1,091,849 returns.</p><p>The archive holds every 2018 return here twice, same place, same nanosecond. We'd been quoting Alta at 27 pulses per square meter because of that, and caught it on December 29 while building this page. It's 9 to 22 depending where you stand (three squares checked). Averages don't care about doubles, so the ground didn't move.</p><p>Jackson has 32 to 44 and Copper 2 to 3. ${`<a href="#h-copper">How that goes at Copper</a>`} is further down.</p>`)}`,
        state: { ...BACK, a: 0, dots: 1, hs: 0, hb: 1, size: 0.34, min: 1.0 },
        ms: 9500,
        start: { reveal: 0 },
        clock: 1,
      },
      {
        name: "Sort the hits",
        gist: "52% ground, 48% everything else",
        html: `<p>The survey company sorts the hits into ground and not ground, and stops there. A spruce, a chair and the top of a boulder are all just "not ground".</p><p>A pulse is a foot or so across by the time it lands, so in a tree some of it stops at the top, some at a branch and some at the dirt. That's the darker green here, more than one return from one shot.</p><p>Now look for the orange ones, up in the air with nothing under them. Those are Supreme's chairs, on the day the plane went by.</p>${more("The workings", `<p>Class 2 (ground): 262,071 returns. Class 1 (unclassified): 239,815. 44% of returns come from a pulse that gave more than one. The 2023 file is sorted further, into low, middle and high plants, and some of the chairs are filed under plants.</p><p>The orange ones were picked out by rule: within 12 feet of the lift line, over 23 feet up and no more than 18 feet under the rope. That's 586 hits in 2018 and 1,552 in 2023 on chairs, ropes and three towers. The first rule had no rope in it and called the tall spruce beside the jump a chair, which a second model caught.</p>`)}`,
        state: { ...BACK, d: 104, yaw: 128, pitch: -4, z: 128, a: 0, dots: 1, kind: 1, hs: 0, hb: 1, size: 0.34, min: 1.0 },
        ms: 2600,
        labels: [[5900.6, 2046.6, 16.5, "Chair", "hot", 26, 1], [5970, 2075.5, 63, "Chair and tower", "hot", 30, 1]],
      },
      {
        name: "Down to bare ground",
        gist: "a height every 20 inches",
        html: `<p>Take off everything that isn't ground and fill between the hits. In this square the first map had 1,681 heights. This has 160,801.</p><p>Now there are ledges, a cat road, and a rock in the middle that sticks out. Everything else stands on this layer. If it's off, the snow, the steepness and the cliffs are off with it.</p>${more("The workings", `<p>Half-meter cells from the class 2 returns, best survey first and the other one where it has holes. The ground filter is made for forests and hills and throws away narrow rock on steep faces. At A-Basin it dropped a fin 10 feet wide called Granddad's, and we only found out from a video. So single returns on steep treeless ground get a second look now.</p><p>Jackson had the opposite problem. Its scan was flown May 29 and 30, 2021 with spring snow on it, so our "bare" ground had 11 feet of snow in Corbet's. A 2008 summer scan took that out.</p>`)}`,
        state: { ...BACK, d: 128, pitch: -14, hs: 0, hb: 1, bare: 1, dots: 0, kind: 1, off: 1, gnd: 0 },
        ms: 3400,
        start: { dots: 1, a: 1, gnd: 1 },
      },
      {
        name: "A day later",
        gist: "December 24, 8:13 pm",
        shot: "map-1224",
        html: `<p>By the next night the live map had the new ground, a snowpack and its first trees. Green cones, but each one's supposed to be a real tree at its real height. Hang on to that "supposed to".</p><p>There's rock now too, and it looks like a smudge. The lift's still paint on the snow, running straight up the cliff.</p>${more("The workings", `<p>The ground here is a height every 2 m by then, with squares that load as you zoom in. The rock is paint: any place steeper than about 50 degrees where the snow rule left under half a meter got a gray tint. 329 trees in this square.</p>`)}`,
        state: { ...HOME },
        ms: 2400,
      },
      {
        name: "Give the rock a back side",
        gist: "27,971 little faces",
        html: `<p>A height map holds one height per spot. That's fine for a slope and hopeless for a cliff: a wall turns into a ramp, and an overhang can't exist at all.</p><p>So steep rock gets built separately, straight from the laser hits, as a skin of small triangles that can lean out over itself. 7% of the rock in this square does. The sheet of ground steps out of the way behind it.</p>${more("The workings", `<p>Screened Poisson surface, octree depth 11, from the 2018 hits on steep ground, with 2023's added on walls over 58 degrees and in holes, the plants taken out, cut to where there are hits and thinned to about 4 triangles per square meter. 66 squares done this way at Jackson and Alta/Snowbird, about 80 seconds each. In this square: 7,050 square meters of face, 16% of it steeper than 75 degrees.</p><p>Checked by holding back 10% of the laser hits. Nine in ten of those land within 4 to 7 inches of the faces. Against the half-meter ground alone it's 21 to 26.</p><p>Those doubled hits matter here: a hit we held back often had its twin in the build. So on December 29 we built this square again with each hit once, five times with a different tenth held back. Nine in ten land within 6.2 inches, against 5.5 with the doubles. Alta's numbers were a bit under an inch too good. Jackson's scan has no doubles.</p><p>It took a second pass: the first one skipped 4% of the steep faces near black runs. A-Basin and Copper don't get this. We built A-Basin's East Wall and it came out no closer to the held-back hits than what we had, so it stayed off.</p>`)}`,
        state: { x: -1, y: 5, z: 122, d: 74, yaw: 128, pitch: -8, fov: 40, hs: 0, hb: 1, bare: 1, rock: 1 },
        ms: 3600,
        labels: [[...SPOT, 0.4, "Diving Board", "hot", 40]],
      },
      {
        name: "Christmas night",
        gist: "December 25, 10:37 pm",
        shot: "map-1225n",
        html: `<p>Same spot, same camera, and now the rock looks like rock. The trees had got their branches the night before.</p><p>The red stripe still goes right over the top of it.</p>${more("The workings", `<p>The faces are bare rock with no snow in them, so one file works for any depth. The page draws them under the snow and cuts the snow away where that depth leaves rock showing, or where it would have to stand steeper than about 57 degrees.</p><p>The 66 files for Jackson, Alta and Snowbird come to 95 MB packed. You only fetch the squares you're near.</p>`)}`,
        state: { ...HOME },
        ms: 2600,
      },
      {
        name: "Which rock is it?",
        gist: "21 candidates in this square alone",
        html: `<p>The Diving Board isn't on the trail map. What we had was a rough circle from somebody who skis it, and ${out(VIDEO, "a helmet video")}.</p><p>Orange is anywhere the ground falls 20 feet or more within 20 feet. That's 21 separate pieces in this one square and 2,024 of about that size across Alta and Snowbird. So a cliff in roughly the right place proves nothing.</p><p>The video does have one good clue in it: lift cables, right overhead. In the scan, Supreme's chairs pass over three of these.</p>${more("The workings", `<p>Drop at a point: its height minus the lowest ground within 6.1 m, on the half-meter bare ground. Pieces under 10 square meters aren't counted. The mountain-wide count is a slightly different cut, 21 feet or more within 26, on the usual February 1 snow.</p><p>The other ways we look: a drawing of the slope from above with runs and lifts, photos, trail descriptions, and people. For Big Kong at Snowbird a local's directions got us closer than three videos did, and it still has a question mark on the map.</p>`)}`,
        state: { ...OVER, hs: 0, hb: 1, drop: 1, ropes: 1 },
        ms: 3000,
        labels: [[5966, 2073.5, 57, "Supreme's ropes in the scan", "", 26, 1], [...SPOT, 1, "This one", "hot", 46]],
      },
      {
        name: "Move the lift",
        gist: "and then move it back",
        html: `<p>Our red line came off the free map everybody uses, and at the Diving Board it ran 43 feet to one side of the chairs in the scan. The cables in the video wouldn't have been overhead at all. So on December 26 we moved the lift onto the scan, 157 feet over at the worst spot.</p><p>The free map was right. Supreme used to have an 8 degree bend in it that was wearing out the chairs, so ${out("https://www.alta.com/stories/supreme-realignment", "Alta put it back up on a straight line")} in the summer of 2025. Our scans are from 2018 and 2023. We'd lined up perfectly with a lift that isn't there anymore, and it took us three days to catch it.</p><p>The old lift's still the clue we needed, though. The video went up in February 2025, before the move, so the cables over that skier's head are the ones in the scan.</p>${more("The workings", `<p>Red: OpenStreetMap's line, which we used until December 26 and went back to on December 29. Orange dots: every hit on a chair, rope or tower from both surveys. The two ropes hang 15 feet apart. The bent line ran 4801,1492 to 5249,1765 to 6154,2156 in map meters, and the chairs in this square sit right on it, which is why we believed it.</p><p>So now every lift's build year gets held against the date of its scan. That caught American Eagle and Timberline at Copper before they went the same way.</p><p>How high they hang was wrong too. Outside Jackson the live map strung each rope tight from one hump to the next. Over the Diving Board that was about 85 feet too high, and 58 of 85 lifts were more than 100 feet up somewhere. Since December 29 each lift has its own cable: 56 of 99 measured in the scans, 40 hung at usual heights off the towers on the free map, and 2 with no towers mapped at all. On lifts where we could check the usual heights, half were within 6 to 9 feet. The last one's Supreme, on its new line with the tower heights the old one had, because we haven't found a map of where its towers stand now.</p>`)}`,
        state: { ...OVER, ropes: 0.55, hs: 0, hb: 1, bare: 1, dots: 1, kind: 1, veg: 0, gnd: 0, only: 1, was: 1, min: 1.4, size: 0.3 },
        ms: 3400,
        labels: [[5922, 2042, 1, "Where it runs now", "lift", 30], [5965, 2074, 57, "The chairs in 2023", "hot", -34, 1], [...SPOT, 1, "Diving Board", "", -40]],
      },
      {
        name: "Read the trees again",
        gist: "18 of them were chairs",
        html: `<p>Putting the lift where the scan has it did show us what some of our trees were. Of the 329 here, 18 were its chairs, ropes and towers. The tallest was a lovely 87 foot spruce. They go.</p><p>Another 64 come back that we'd wiped to clear the red line. Some of those are probably stumps by now. The Forest Service figured about 212 trees would come down for the new line, and we don't have a scan since.</p><p>Then the whole square got reread with a better rule for trees on cliff edges. 532 now, and 355,089 over all of Alta and Snowbird, up from 209,660.</p>${more("The workings", `<p>A tree is a local top 8 feet or higher, with hits all the way down it, and thick enough that it isn't a sheet of rock. On steep ground it also needs most of its pulses to have split. A crown hanging out over a drop gets stood back on the lip it's rooted on.</p><p>Along the whole lift, 111 of our trees stood within 10 feet of the ropes in the scan. Eight do now, all under 14 feet, and those are real.</p><p>The live map still has 313 trees within 30 feet of the new line. The 212 is from the Forest Service's memo, by way of the ${out("https://sltrib.com/news/environment/2025/04/03/alta-ski-area-realign-supreme-lift", "Salt Lake Tribune")}. Which ones they cut, we can't tell yet.</p><p>A second model checked the new list and found trees on the far west side that were really from the far east: positions are stored in 16 bits, and past 6,553 meters they wrap around. It also found parked cars at Alta's lot reading as 10 foot spruces. Both fixed before it went live. Low clumps of 6 to 10 feet are still mostly missed.</p>`)}`,
        state: { ...BACK, d: 122, yaw: 140, pitch: -13, hs: 0, hb: 1, bare: 1, rock: 1, trees: 1, old: 0, gone: 1, hot: 1, ropes: 0.0 },
        ms: 5200,
        start: { old: 1, trees: 0, gone: 0, hot: 1, a: 1, bare: 1, dots: 0, was: 0 },
        two: { old: 1, trees: 0, gone: 0, hot: 1 },
      },
      {
        name: "Hold it up to a photo",
        gist: "August 30, 2024",
        html: `<p>The scan's from 2018, and trees fall over and get cut. So the list goes on top of a summer air photo from 2024. Every green pin is one of our trees.</p><p>You're looking for pins on bare rock, crowns with no pin, and anything on a road or a roof. Photos lean a few feet on ground this steep, so it's the pattern that has to fit.</p>${more("The workings", `<p>USDA NAIP, 0.6 m a pixel, four bands with near infrared. 93% of the 532 have something green (vegetation index over 0.2) within a meter. A random spot in this square does 47% of the time, because it's a treed slope, so on its own that's not much of a test. The second survey is the better one: away from buildings, at most places we looked, only 1 to 3% of the new trees weren't in the 2023 scan (17% at Sunnyside).</p>`)}`,
        state: { ...OVER, pitch: -78, hs: 0, hb: 1, photo: 1, trees: 1, pins: 1 },
        ms: 3000,
        start: { gone: 1, old: 0 },
      },
      {
        name: "Stand where the camera stood",
        gist: "nothing here but raw hits",
        html: `<p>This is the one that settled it. ${out(VIDEO, "Play the video")} and stop it at 9 seconds, just before takeoff. Then look at this: a pretend skier on our rock, facing the same way, and nothing drawn except raw laser hits.</p><p>A small tree close on the left, big ones right behind it and to the right, and the chairs hanging in line out ahead. And the rock drops away steepest at about 290 to 300 degrees, which is where the skier's pointed.</p><p>So the trees fit, the cables fit and the rock fits. A name goes on the map when three things like that line up. If it's only a good guess it gets a question mark, and there are some of those.</p>${more("The workings", `<p>Camera: map 5905.5, 2048.6, eyes 1.6 m over a 1.6 m snowpack, heading 299, tilted down 26 degrees. Four spots a few yards apart were drawn and compared with the frame by eye. Two 14 foot trees stand 25 feet from the lip, one to either side, and the right one is just outside this view. The big ones are 27 to 32 feet off and 34 to 55 feet tall. Hits within 16 feet of the camera are left out here, or a bush would fill the picture.</p><p>When a frame has a skyline in it we can do better than by eye. At The Wave, over at Snowbird, a solver found the camera from two ridgelines: 12 points matched to within 1 to 5 pixels, which puts it within about 30 feet side to side and 80 along the line of sight.</p><p>Video frames belong to whoever filmed them, so we link to the second and don't show them.</p>`)}`,
        state: { x: 5.5, y: 1.4, z: 131.6, d: 0, yaw: 299, pitch: -26, fov: 68, near: 5, both: 1, a: 0, dots: 1, kind: 1, hs: 0, hb: 1, size: 0.085, min: 2 },
        ms: 3800,
        labels: [[5893.2, 2047.2, 4, "14 foot tree"], [5895.2, 2038.2, 14, "55 foot tree"], [5886.2, 2042.7, 8, "Chair", "hot", 24, 1]],
      },
      {
        name: "Measure it",
        gist: "31 to 37 feet in 20 feet",
        html: `<p>How big is it? The video won't say and the internet rounds up. So: a slice through the lip, along the way it's skied.</p>${drop()}<p>37 feet of bare rock within 20 feet, 31 with a usual February snowpack, and on that snow it's 50 by the time you're 40 feet out. The map says 30 to 40.</p><p>This isn't always kind to us. Broom Closet at Snowbird went up as 30 to 40 feet and Big Kong as 30. Measured properly they're 45 to 50 and 45 to 55, and the map says so now.</p>${more("The workings", `<p>Lowest surface within 6.1 m of the lip, on the half-meter bare ground and on the usual February 1 snow. The rock's own faces agree with it to within inches here. The landing falls away at about 40 degrees on snow for the next 30 feet.</p><p>The heights on the map get read off the half-meter ground this same way, and it's on the list of checks before any new name goes up.</p>`)}`,
        state: { x: -5, y: 6, z: 121, d: 40, yaw: 42, pitch: -3, fov: 42, hs: 0, hb: 1, bare: 1, rock: 1, trees: 1 },
        ms: 3400,
        labels: [[...SPOT, 0.3, "The lip", "hot", 34]],
      },
      {
        name: "Make it February",
        gist: "65 inches at the snow station",
        html: `<p>Then the snow goes on. It doesn't go on evenly: hollows fill, humps get shaved, and steep rock won't hold it. In this square it's 58 to 80 inches over the middle half of the ground and close to nothing on the lip.</p><p>We got the rule out of a NASA flight, a laser over Snowbird on March 18, 2021 with the snow on. Take the summer scan away from it and you can see where every foot went.</p>${more("The workings", `<p>Depth: the middle value for February 1 at the snow station by Snowbird, 65 inches at 9,170 feet, more higher up. The map also has it as it was on December 24, when the station had 35.</p><p>Hollows fill and humps thin by an amount that grows with the depth, and less stays the steeper it gets. It was checked once on ground it hadn't seen, Cameron Pass in Colorado, flown a day later, where there wasn't enough ground over 44 degrees to test the steepest part. So the snow on the cliffs themselves is the shakiest thing in the picture.</p>`)}`,
        state: { ...HOME, same: 0, d: 96, pitch: -7, yaw: 134 },
        ms: 3600,
        start: { snowy: 0 },
      },
      {
        name: "Light, bark and dirt",
        gist: "December 26, 4:47 pm",
        shot: "map-1226",
        html: `<p>Same camera again, back on the live map. The stripe's gone, the trees are the reread ones, and there's color in the rock.</p><p>That color is measured. How dark each bit of rock is comes from how strongly the laser bounced off it, and the hue is from the summer photo. The trees are drawn from winter photos, by kind and by elevation, and the shadows are the sun's real position.</p><p>The grain on the rock and the ripples in the snow are made up, and kept under a foot wide on purpose, so you can't mistake one for something to ski off.</p>${more("The workings", `<p>Grain: Poly Haven scans (rock_face_03, rock_boulder_dry, snow_02), everything wider than about a foot filtered out. Shadows: a 4,096 pixel shadow map in three sizes, checked against rays marched over the heights at six spots. That check caught sunny bowls coming out shaded.</p><p>Our favorite bug: for two rounds the new rock looked exactly like the old rock on a real PC. The shader used 17 pictures at once. Windows allows 16, so it quietly refused to draw, and our test browser allows 32 so we never saw it.</p>`)}`,
        state: { ...HOME },
        ms: 2400,
      },
      {
        name: "On the map today",
        gist: "one of 55 named spots",
        shot: "map-now",
        film: "map-flight",
        html: `<p>And this is the live map as it is today. Zoom in on the Diving Board and that's what you get. The lift's back where it was on the 23rd, only now it's cables on towers. Press the pin and it tells you the size and plays the video from a few seconds before takeoff.</p><p>Go back through it:</p><div class="h-mwas" role="group" aria-label="Our map on other days">${WAS.map(([f, d, t], i) => `<button type="button" class="chip" data-was="${f}" aria-pressed="${i === WAS.length - 1}">${d}${t ? `<small>${t}</small>` : ""}</button>`).join("")}</div><p>There are 55 of these spots across the seven maps, next to 1,228 run lines and 101 lifts, on 2,265,355 trees.</p><p class="h-mgo"><a class="btn" href="#map-alta-scout">Open Alta in 3D</a><button type="button" class="chip" data-film>Fly in again</button></p>${more("The workings", `<p>Every picture here is the live page's own drawing at that day's version, from map 5845.5, 1984.9, 3,112 m up, looking at 5901, 2048 with a 38 degree lens. Names are laid on top. Most phones get the same ground and 3D rock, leave out small trees that stand next to a taller one, and skip the rock's color and grain, the haze and the live shadows. The ground is what you scout with, so that's what stays.</p><p>What it still can't do: the usual view is an average February 1 and not today's snow, the trees are from 2018 with whatever's been cut since still standing, and nobody has stood there with a tape measure.</p>`)}`,
        state: { ...HOME },
        ms: 2000,
      },
    ];

  const html = () => `<section class="band h-make" id="h-make"><div class="h-mhead"><div><h2>From a plane to a pin on the map</h2><p class="sub">One jump at Alta, the Diving Board, from the first map to the one that's up now. Press a card and the mountain beside it does what the card says. Drag to look around.</p></div><button type="button" class="x-all h-mall">${ICON}<span>Play it all</span></button></div>
  <div class="h-mpane"><div class="h-mstick"><p class="h-mnow"><b></b><span></span></p><div class="h-mframe"><img alt="" hidden><canvas role="img" aria-label="The Diving Board at Alta and the slope around it in 3D"></canvas><div class="h-mshot" aria-hidden="true"></div><div class="h-mlabels" aria-hidden="true"></div><p class="h-mwait" hidden></p></div><div class="h-mdots" role="group" aria-label="Steps">${STEPS.map((s, i) => `<button type="button" data-step="${i}" aria-label="${s.name}"></button>`).join("")}</div></div></div>
  <div class="h-mcards">${STEPS.map((s, i) => `<section class="h-mcard${i ? "" : " open"}" data-n="${i}"><h3><button type="button" class="x-tab" data-step="${i}" aria-expanded="${!i}"><b>${s.name}</b><span>${s.gist}</span></button></h3><div class="h-mroom"><div><div class="h-min">${s.html}${STEPS[i + 1] ? `<button type="button" class="x-onward" data-step="${i + 1}">Next: <b>${STEPS[i + 1].name}</b></button>` : ""}</div></div></div></section>`).join("")}</div></section>`;

  /* the harder one, further down the page: thin scan, no rock, only a video to go by */
  /* what we marked in the video at 0:14, in its 1193 x 672 picture: x, y, name, and where the name goes */
  const SAME = [[385, 98, "Station roof", "l"], [580, 95], [574, 146, "Sierra lift", "r"], [567, 175], [551, 154], [485, 172, "Edge of woods", "l"], [945, 300, "Big trees", "t"]],
    marks = (bush) => `<div class="h-marks" aria-hidden="true">${[...SAME, [...bush, "The bush", "r"]].map(([x, y, t, k]) => `<i style="left:${((x / 1193) * 100).toFixed(2)}%;top:${((y / 672) * 100).toFixed(2)}%">${t ? `<b class="${k}">${t}</b>` : ""}</i>`).join("")}</div>`,
    CLIP = "https://www.youtube.com/watch?v=qv0Pi2u4OUI&t=14s",
    sketch = `<svg viewBox="0 0 1193 672" preserveAspectRatio="none" aria-hidden="true"><path fill="#41536a" d="M0 0H1193V672H0z"/><path fill="#33465a" d="M330 92L470 60L640 20L780 0H1193V200H330z"/><path fill="#8fa1b5" d="M0 118L170 108L420 160L600 178L760 230L1193 330V672H0z"/><path fill="#1d2f2c" d="M0 66L150 84L330 98L480 150L485 176L330 160L150 148L0 142zM596 122L760 70L1193 30V330L1000 318L905 290L920 240L820 240L690 200L600 168z"/><path fill="#6d4a35" d="M362 88h46v16h-46z"/><path fill="none" stroke="#1d110b" stroke-width="3" d="M300 0L567 158L574 134L580 92M567 158V182M574 134V152"/></svg>`,
    look = () => `<div class="h-look"><figure class="h-fig"><figcaption><h4>The helmet video, at 0:14</h4></figcaption><div class="h-pic" data-clip>${sketch}${marks([800, 490])}<button type="button" class="x-onward" data-hclip>${ICON}<span>Play it from here</span></button></div><p class="small">A sketch of what we marked, until you press play. The video is ${out(CLIP, "gusbatcho's on YouTube")}.</p></figure>
    <figure class="h-fig"><figcaption><h4>Our map, from the same spot</h4></figcaption><div class="h-pic"><img src="assets/how-bush-eye.webp" alt="Our map of Sierra at Copper from the helmet camera's spot: the station roof, the lift, and the woods all fall in the rings marked in the video" width="1600" height="901" loading="lazy">${marks([630, 357])}</div><p class="small">The live map, bent to the camera's wide lens. The rings are where the video has them. Only the bush's is moved: we stood 9 feet further back up the hill to get it in, because with this much snow only its top sticks out.</p></figure></div>`;
  const copper = () => `<section class="band panel h-cop" id="h-copper"><h2>A harder one: the bush jump at Copper</h2><p class="sub">Copper's scan is ten years old and has 2 to 3 pulses per square meter, against 9 to 22 at Alta and 32 to 44 at Jackson. This one started with the video, not the laser.</p>
  ${look()}
  <div class="h-two h-even"><div><p>There's a jump on Sierra people call the bush jump, because from the chair it looks like a bush covered in snow. It's on no trail map. We had one ${out("https://www.youtube.com/watch?v=qv0Pi2u4OUI&t=14s", "29-second helmet video")} and a tip that it's "slightly off to the side" of Sierra.</p><p>So we worked out where the helmet was. Stop the video at 0:14 and mark what can't move: two lift towers, the bottom station, a roof, the edge of the woods on the left, a clump of trees and the big ones on the right. Then stand a pretend skier at every spot on the slope, aim the camera as well as it can be aimed, and measure how far off those seven things land.</p>${heat()}<p>Our first guess was the bushes a bit lower down, and they don't work. From there the big trees would already be behind you.</p></div>
  <div><p>Then we looked at what the laser had there. Thirteen hits. No rock, no lip, one bush just under 7 feet tall on an even slope of about 36 degrees.</p>${cut()}<p>It also explains why it takes a while to fill in. On a usual February 1 our snow is 32 inches deep there, less than half the bush.</p><p>We don't draw a cliff where there isn't one, so it's on the map as a jump with a note that it's snow on a bush.</p></div></div>
  <figure class="h-fig h-where"><figcaption><h4>Where that is on the map</h4></figcaption><div class="h-pic"><div><img src="assets/how-bush-map.webp" alt="Our map of the slope under Sierra at Copper, with the bush jump marked just left of the lift line as you look up" width="1600" height="633" loading="lazy"><div class="h-mlabels" aria-hidden="true"><span class="spot" style="left:49.8%;top:38.5%"><b>Bush jump</b></span><span class="lift" style="left:74%;top:41.1%"><b>Sierra</b></span></div></div></div><p class="small">Looking back up the hill from about 110 yards below. There are bigger trees all around it, and it's the little one that matters.</p></figure>
  ${more("The workings", `<p>Seven unknowns per spot (eye height, heading, tilt, roll, lens length, and how much of a fisheye it is), solved by least squares with a soft loss, each landmark weighted by how sharply it can be read: 4 pixels for a tower, 22 for the edge of the big trees. Prior: eyes 2.2 m over the snow, give or take 0.7. Best: 1322, 3790 in map meters, cost 9.5. Standing at the lower bushes it's 38. Two solves done separately landed 23 feet apart. Call the jump itself good to 12 feet or so. That best spot has one problem: from there the bush is out of the picture. The spot that puts it where the video has it, with everything else about as good, is 1325.4, 3793.8, at a cost of 10.6. Our picture beside the video is from 9 feet up the hill from that one.</p><p>Hits within 2 m of 1326.6, 3794 and more than half a meter off a plane fitted to the ground around it: 13, all from one pass, 0.9 to 2.1 m up, 11 of them single returns. In a scan this thin, three bushes in four that size leave no trace, so finding this one took some luck.</p><p>And one we can't place: there's a motorcycle jump somewhere in Upper Enchanted Forest that we've watched five videos for. It stays off.</p>`)}</section>`;

  /* names on: an orange diamond for a jump, a black one for a black run, as the live map has them */
  const PINS = { "map-now": [[0.489, 0.504, "Diving Board", "spot"], [0.283, 0.148, "Piney Glade", "spot run"]] };

  /* ---- the player ---- */
  let S = null, // the scene
    at = 0,
    all = 0, // the timer of "Play it all"
    then = 0, // the second half of a card that shows two things
    asked = false;
  const box = () => document.getElementById("h-make"),
    still = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
  function caption(s) {
    const el = box()?.querySelector(".h-mnow");
    if (!el) return;
    const k = STEPS[at];
    let b = k.name,
      t = k.gist;
    if (k.clock && s && s.reveal < 0.999) {
      const T = s.reveal * 4.7;
      b = `10:03:${(2 + T).toFixed(1).padStart(4, "0")} am`;
      t = `${Math.round(501886 * s.reveal).toLocaleString("en-US")} returns`;
    }
    el.firstChild.textContent = b;
    el.lastChild.textContent = t;
  }
  function tell(s, api) {
    const L = box()?.querySelector(".h-mlabels");
    if (!s) return fallback();
    caption(s);
    if (!L) return;
    if (STEPS[at].shot) return pins();
    const list = STEPS[at].labels || [];
    if (L.dataset.at !== String(at)) {
      L.dataset.at = at;
      L.innerHTML = list.map(([, , , t, k = ""]) => `<span class="${k}"><b>${t}</b></span>`).join("");
    }
    L.classList.toggle("off", api.busy() && !STEPS[at].clock); // names come once the camera is there
    const [W, H] = api.size,
      put = [];
    list.forEach(([mx, my, up, , , over = 20, high], i) => {
      const [x, y] = api.S(mx, my),
        bare = STEPS[at].state.hb,
        z = high ? up + api.height(...api.S(5900.8, 2046.3), api.D.gb) : (Math.abs(x) < 99 && Math.abs(y) < 99 ? api.height(x, y, bare ? api.D.gb : api.D.gs) : api.top(x, y)) + up,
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
  /* the live map's own pictures, laid over the scene. All of them were drawn from HOME, so one fades into the next and the scene under them lines up */
  let hold = 0;
  const srcOf = (f) => `assets/how3d/${f}.webp`;
  function lay(f, wait = 0) {
    const L = box()?.querySelector(".h-mshot");
    if (!L) return;
    clearTimeout(hold);
    if (!f) return (L.dataset.f = ""), L.classList.remove("on");
    const put = async () => {
      const im = new Image();
      im.alt = "";
      im.src = srcOf(f);
      await im.decode().catch(() => 0);
      if (L.dataset.f !== f) return;
      const up = L.classList.contains("on");
      if (!up) L.replaceChildren();
      L.append(im);
      im.getBoundingClientRect();
      im.classList.add("in");
      L.classList.add("on");
      setTimeout(() => [...L.children].slice(0, -1).forEach((o) => o.remove()), 900);
      pins();
    };
    L.dataset.f = f;
    hold = setTimeout(put, wait);
  }
  /* the flight in from the whole resort, over the last card's picture; without it the picture just comes */
  let reel = null;
  const load = (f) => (reel ||= Object.assign(document.createElement("video"), { muted: true, playsInline: true, preload: "auto", src: `assets/how3d/${f}.mp4` }));
  function film(f, rest) {
    const L = box()?.querySelector(".h-mshot");
    if (!L) return;
    clearTimeout(hold);
    const v = load(f),
      done = () => {
        if (L.dataset.f !== f) return;
        L.dataset.f = "";
        lay(rest);
      };
    L.dataset.f = f;
    pins();
    v.className = "";
    v.currentTime = 0;
    v.onended = v.onerror = done;
    const slow = setTimeout(done, 2500); // too slow a line: the picture instead
    v.onplaying = () => {
      clearTimeout(slow);
      if (L.dataset.f !== f) return;
      if (!L.classList.contains("on")) L.replaceChildren();
      L.append(v);
      v.getBoundingClientRect();
      v.classList.add("in");
      L.classList.add("on");
    };
    v.play().catch(done);
  }
  /* names on a picture: where they are in it, as fractions of its width and height */
  function pins() {
    const F = box()?.querySelector(".h-mframe"),
      L = F?.querySelector(".h-mlabels"),
      f = F?.querySelector(".h-mshot").dataset.f,
      list = (F?.querySelector(".h-mshot.on") && STEPS[at].shot && PINS[f]) || [];
    if (!L) return;
    L.classList.remove("off");
    if (L.dataset.at !== f + list.length) {
      L.dataset.at = f + list.length;
      L.innerHTML = list.map(([, , t, k]) => `<span class="${k}"><b>${t}</b></span>`).join("");
    }
    const W = F.clientWidth,
      H = F.clientHeight,
      w = Math.max(W, (H * 1680) / 1080),
      h = (w * 1080) / 1680;
    list.forEach(([x, y], i) => {
      const X = (x - 0.5) * w + W / 2,
        Y = (y - 0.5) * h + H / 2,
        el = L.children[i],
        half = el.firstChild.offsetWidth / 2;
      el.style.opacity = X > 8 && X < W - 8 && Y > 14 && Y < H ? 1 : 0;
      el.style.setProperty("--x", `${Math.min(W - half - 6, Math.max(half + 6, X))}px`);
      el.style.setProperty("--y", `${Y}px`);
      el.style.setProperty("--l", "0px");
    });
  }
  function fallback() {
    const b = box();
    if (!b) return;
    S = null;
    b.classList.add("still");
    const im = b.querySelector(".h-mframe > img");
    im.hidden = false;
    im.src = srcOf(STEPS[at].shot || `step-${at}`);
    im.alt = STEPS[at].name;
    b.querySelector(".h-mwait").hidden = true;
  }
  async function wake() {
    if (asked) return;
    asked = true;
    const b = box(),
      w = b.querySelector(".h-mwait");
    w.hidden = !!STEPS[at].shot; // the first card is a picture, there is nothing to wait for
    w.textContent = "Loading the scan, 2 MB";
    try {
      if (typeof DecompressionStream === "undefined") throw Error("no unpacking here");
      const D = await HOW3D.read();
      if (box() !== b) return (asked = false);
      S = HOW3D.scene(b.querySelector("canvas"), D, tell);
      if (!S) throw Error("no WebGL 2");
      window.HOWSCENE = S; // for the tests
      S.go(STEPS[at].state, 0, STEPS[at].start);
      new ResizeObserver(() => pins()).observe(b.querySelector(".h-mframe"));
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
    const k = STEPS[i],
      covered = b.querySelector(".h-mshot").classList.contains("on");
    clearTimeout(then);
    if (STEPS[i + 1]?.film && !still()) load(STEPS[i + 1].film); // on its way a card early
    if (k.film && by && !still() && !b.classList.contains("still")) film(k.film, k.shot);
    else lay(k.shot, !S || covered || still() ? 0 : Math.min(k.ms, 2600) - 250);
    b.querySelectorAll("[data-was]").forEach((c) => c.setAttribute("aria-pressed", c.dataset.was === k.shot));
    if (S && k.two && !still()) {
      S.go({ ...k.state, ...k.two }, 2600, k.start);
      then = setTimeout(() => S?.go(k.state, k.ms - 2600), 4200);
    } else if (S) S.go(k.state, still() || (covered && k.shot) ? 0 : k.ms, still() ? null : k.start);
    else if (b.classList.contains("still")) fallback();
    else wake();
    if (by) {
      /* the opened card's head to just under the bar, or under the picture on a narrow screen, once the one above it has folded */
      const cards = [...b.querySelectorAll(".h-mcard")],
        y0 = cards[0].getBoundingClientRect().top + scrollY + cards.slice(0, i).reduce((t, c) => t + c.querySelector(".x-tab").offsetHeight - 10, 0),
        narrow = matchMedia("(max-width: 1000px)").matches,
        pane = b.querySelector(".h-mpane").offsetHeight,
        gap = narrow ? pane + 6 : 84,
        end = y0 + cards.slice(i).reduce((t, c) => t + c.querySelector(".x-tab").offsetHeight - 10, 0) + cards[i].querySelector(".h-min").offsetHeight, // where the cards will stop
        most = narrow ? 1e9 : end - pane - 76, // any further and the picture slides under the bar
        to = Math.min(y0 - gap, most);
      if (narrow || scrollY > most || Math.abs(to - scrollY) > innerHeight * 0.45) scrollTo({ top: to, behavior: still() ? "auto" : "smooth" });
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
    const wait = Math.max(5200, STEPS[i].ms + 3200) + (STEPS[i].two ? 1600 : 0);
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
    if (s) return halt(), step(+s.dataset.step, 1);
    if (e.target.closest("[data-film]")) return halt(), film(STEPS[at].film, STEPS[at].shot);
    const w = e.target.closest("[data-was]");
    if (w) {
      halt();
      b.querySelectorAll("[data-was]").forEach((c) => c.setAttribute("aria-pressed", c === w));
      if (b.classList.contains("still")) b.querySelector(".h-mframe > img").src = srcOf(w.dataset.was);
      else lay(w.dataset.was);
    }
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
    lay(STEPS[0].shot);
    new IntersectionObserver((x, o) => x.some((q) => q.isIntersecting) && (o.disconnect(), wake()), { rootMargin: "200px" }).observe(b);
  }
  /* the helmet video plays in YouTube's own player, and only once it's asked for; where a page isn't let load one (or there's no signal) it opens on YouTube */
  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-hclip]");
    if (!b) return;
    const box = b.closest("[data-clip]"),
      was = box.innerHTML,
      f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/qv0Pi2u4OUI?start=14&autoplay=1&playsinline=1&rel=0";
    f.title = "Helmet video of the bush jump at Copper, from 0:14";
    f.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture";
    f.allowFullscreen = true;
    f.referrerPolicy = "strict-origin-when-cross-origin";
    const back = () => {
      box.innerHTML = was;
      box.querySelector("[data-hclip]").outerHTML = `<a class="x-onward" href="${CLIP}" target="_blank" rel="noopener">${ICON}<span>Open it on YouTube</span></a>`;
    };
    if (!navigator.onLine) return back();
    const stop = (v) => {
      if (!/youtube/.test(v.blockedURI)) return;
      document.removeEventListener("securitypolicyviolation", stop);
      if (f.isConnected) back();
    };
    document.addEventListener("securitypolicyviolation", stop);
    box.replaceChildren(f);
  });

  return { html: () => (queueMicrotask(arrive), html()), copper, more, step, STEPS };
})();
