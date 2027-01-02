/* The top of a mountain's page: a Blender picture of it, drawn once with no new snow, lifts or words in it, with our own numbers on it, and our snowfall in color when asked for (Aybars, Dec 28 and 30 2026).
   assets/peak/<name>-mountain.webp  the picture with its sky cut out, so the page's own sky sits behind it and the color runs right up to the ridge
   assets/peak/<name>-share.webp     every pixel's share of the stake's new snow, in thousandths, high byte in red, low byte in green, carried a few pixels past the ridge, then 0;
                                     blue is how much color the ground may take: 0 on the valley floor in front, which is made up
   assets/peak/<name>-cloudy.webp    the same view on a gray day, for the storm while it plays and a cloudy day after it; its alpha is how near the ground is
   assets/peak/<name>-t.webp         a small one for the button, where a page has several pictures
   assets/peak/<name>.json           what never changes: the named areas with their spots and shares of the stake's snow, the three a phone keeps on the picture (few; the first one's card spells out what its two numbers are), the base areas it leaves out (below), the largest share (most), the
                                     lifts' lines (of: whose it is, for a neighbor's), which way the picture looks, how much to lift the gray one, and the rise with height it was made with (rise)
                                     "-s" is a phone's size
   The numbers are data/bands.json's: our call for each storm, every 6 hours, its likely range and the wind up top (pipeline/app_bands.py), made with every update. The live 3D map
   (maps/index.html) reads the same ones and uses the same colors, so the two always agree, and a new call only changes one number here: nothing is drawn again in Blender.
   The shares follow height alone, by the live maps' own rise (pipeline/app_bands.json), so every storm uses the same ones. Wind drifting isn't in them. The color fades out past the live map's edge.
   Another mountain's files come from Blender's five in a minute: /mnt/project-files/app-v2/blender/page-scripts/page.py. pages.js calls PEAK.top() and PEAK.arrive(); with no WebGL 2, no picture or no bands.json the page has the top
   it had before. Styles: look.css. */
"use strict";
window.PEAK = (() => {
/* Which mountains have pictures. live: the storm maps' name for it. stake: said where the number is made for another place's stake. from: the name bands.json has our call under, where that isn't live's (Highlands takes Snowmass's). pics: [its files' name, what its button says when a page has
   several, how far down the picture the ground still counts, where that isn't Jackson's]. All else a picture needs is in its own json, so another mountain takes its seven files and a line here */
const PEAKS = {
  JHRV: { live: "jackson", pics: [["jackson"]] },
  CLN: { live: "altabird", stake: "Alta's stake", pics: [["alta", "Alta"], ["snowbird", "Snowbird", 0.95], ["mineral", "Mineral Basin"]] },
  CABTP: { live: "winterpark", pics: [["winterpark", "Winter Park", 0.95], ["vasquez", "Vasquez Cirque", 0.95]] },
  CO070: { live: "copper", pics: [["copper", "Copper", 0.95], ["copperbowl", "Copper Bowl", 0.95]] },
  SMASS: { live: "highlands", from: "snowmass", stake: "Snowmass's stake", pics: [["highlands", "Aspen Highlands", 0.95]] },
  STORM: { live: "steamboat", pics: [["steamboat", "Steamboat", 0.95]] },
  SCEC2: { live: "abasin", pics: [["abasin", "A-Basin", 0.95], ["montezuma", "Montezuma", 0.95], ["beavers", "The Beavers", 0.95]] },
};
const VIEW = {}; // which of its pictures a page shows
const seen = (c) => {
  const P = PEAKS[c];
  if (!P) return null;
  const [pic, name, foot = 0.872] = P.pics[VIEW[c] || 0];
  return { ...P, pic, name, foot };
};
/* One scale for every storm and every mountain, so a color always means the same inches ("Radar", Aybars's pick, Dec 28 2026): where each band starts, in inches of new snow; the last has no end.
   The storm maps have the same two lists (EDGE and COLS in maps/index.html). */
const EDGES = [0, 3, 6, 10, 14, 18, 24],
  RADAR = ["#86b4d2", "#2464dc", "#17a06c", "#f2cb24", "#ef6b1f", "#b01530", "#641a8c"].map((c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)));
/* a phone gets smaller pictures (-s). The two layouts for small screens are look.css's: tall(), everything stacked, and flat(), a phone held sideways. */
const SLIM = matchMedia("(max-width: 700px), (max-height: 500px)").matches,
  SIZED = SLIM ? "-s" : "",
  asks = (q) => () => matchMedia(q).matches,
  tall = asks("(max-width: 1000px) and (orientation: portrait), (max-width: 700px) and (min-height: 501px)"),
  flat = asks("(max-height: 500px) and (orientation: landscape)"),
  small = () => tall() || flat();
let UNDO = []; // what to put away when the page is left
const later = (f) => UNDO.push(f);
/* drawn again with the page's charts, until this picture is put away */
const redraws = (f) => (draws.push(f), later(() => draws.includes(f) && draws.splice(draws.indexOf(f), 1)));
const bandSays = (i) => (i === EDGES.length - 1 ? `${EDGES[i]}"+` : i ? `${EDGES[i]}–${EDGES[i + 1]}"` : SLIM ? `0–${EDGES[1]}"` : `under ${EDGES[1]}"`);
const dark = (c) => c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11 <= 125; // takes white letters
/* The mountain opens bare, and the button beside the key lays the snowfall colors on it (Aybars, Dec 30 2026: the bands dropping on as a storm ended were jarring). As picked, for every mountain */
let PAINTED = false;
/* night and partly sunny are in the shader and stay at 0 */
const PEAKSHADER = `#version 300 es
precision highp float;
uniform sampler2D pic, ground;
uniform vec2 size;
uniform float inch, edges[8];
uniform int many;
uniform vec3 back;
uniform vec3 col[16];
uniform sampler2D cloudy;            /* the same view with no sun on it; all the weather comes from this one. Its alpha is how near the ground is */
uniform vec3 w;                      /* how partly sunny, cloudy and stormy it is */
uniform float got;                   /* 1 once that one is here */
uniform float clouds;                /* how much of the sky above the ridge is cloud */
uniform float foot, gain, night, drift, tick, side, tint, fall, blown, gale, lean;
out vec4 o;
float grit(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float puff(vec2 p) {
  float s = 0., k = .5;
  for (int i = 0; i < 4; i++, k *= .5, p = p * 2.03 + 7.) {
    vec2 a = floor(p), f = fract(p);
    f *= f * (3. - 2. * f);
    s += k * mix(mix(grit(a), grit(a + vec2(1, 0)), f.x), mix(grit(a + vec2(0, 1)), grit(a + 1.), f.x), f.y);
  }
  return s;
}
/* the finest snow, far off: one flake to a cell of a drifting grid, each with its own place, strength and flutter, each column at its own speed. d is in the screen's own pixels */
float fine(vec2 d, float cell, float speed, float wide, float much) {
  d.x += cell * 1.6 * sin(d.y / cell * .11 + tick * .45 + cell) - blown * size.y * speed / 26.;
  vec2 g = d / cell;
  float col = floor(g.x);
  g.y -= tick * speed / cell * (.65 + .8 * grit(vec2(col, cell))) + 9. * grit(vec2(cell, col));
  vec2 id = floor(g), h = vec2(grit(id + cell), grit(id.yx + 3.7 * cell));
  float q = grit(id + 11.3), n = q * 6.28;
  vec2 at = .5 + (h - .5) * .56 + .13 * vec2(sin(tick * (.8 + 1.4 * h.x) + n), cos(tick * (.6 + h.y) + n));
  float r = wide * (.62 + .75 * h.x * h.x), e = length(fract(g) - at) * cell;
  return step(q, much) * (1. - smoothstep(r - .55, r + .55, e)) * (.35 + .65 * h.y);
}
void main() {
  vec2 uv = vec2(gl_FragCoord.x / size.x, 1. - gl_FragCoord.y / size.y);
  vec4 q = texture(pic, uv);  /* already weighed by how much of the pixel is mountain */
  vec3 p = q.rgb / max(q.a, .004), shade = p;
  vec2 g = uv * vec2(textureSize(ground, 0)) - .5, f = fract(g);
  ivec2 i = ivec2(floor(g)), top = textureSize(ground, 0) - 1;
  float s = 0., land = 0., may = 0., lo = 1e9, hi = 0.;
  for (int y = 0; y < 2; y++) for (int x = 0; x < 2; x++) {
    vec3 c = texelFetch(ground, clamp(i + ivec2(x, y), ivec2(0), top), 0).rgb * 255.;
    float n = floor(c.r + .5) * 256. + floor(c.g + .5), k = (x == 1 ? f.x : 1. - f.x) * (y == 1 ? f.y : 1. - f.y);
    if (n > .5) { s += n * k; land += k; may += c.b / 255. * k; lo = min(lo, n); hi = max(hi, n); }
  }
  if (land > 0.) { s /= land; may /= land; }
  /* where a near ridge stands in front of a far one, take one side or the other, never an amount in between */
  if (hi - lo > 40.) s = s * 2. > lo + hi ? hi : lo;
  s /= 1000.;
  /* the weather goes on the bare picture, and the snowfall colors over it. Under the colors only light and dark are kept, as bright as on the clear picture */
  float dull = clamp(w.y + w.z + w.x * smoothstep(.44, .54, puff(uv * vec2(3.2, 2.4) + vec2(3. - drift * .6, 1.))), 0., 1.), veil = 0.;
  vec3 air = vec3(.60, .64, .71);   /* what falling snow far off looks like: the sky and the haze are the same stuff, so the ridge sinks into it */
  if (dull > 0.) {
    vec4 a = texture(cloudy, uv);
    a.rgb /= max(a.a, .2);
    float far = clamp((1. - a.a) / .784, 0., 1.), lum = dot(a.rgb, vec3(.3, .59, .11));
    /* trees carry snow in a storm: the darkest parts come up a little, and cool */
    float laden = w.z * .34 * (1. - smoothstep(.2, .62, lum));
    a.rgb = mix(a.rgb, vec3(.62, .65, .70), laden);
    lum = mix(lum, .64, laden);
    shade = mix(shade, vec3(lum * gain), dull);
    p = mix(p, a.rgb, dull);
    /* sun and shade from the clear picture stay in, so the ground keeps its shape */
    shade = mix(q.rgb / max(q.a, .004), vec3(dot(a.rgb, vec3(.3, .59, .11)) * gain), .5 * dull);
    p = mix(q.rgb / max(q.a, .004), mix(vec3(dot(shade, vec3(.3, .59, .11))), a.rgb, .45) * mix(vec3(.93, .95, .99), vec3(.76, .80, .885), w.z), dull);
    if (w.z > 0.) {
      /* curtains of snow blown across, thicker the farther you look, and thickest where the ridge meets the sky */
      float gust = puff(vec2(uv.x * 2.4 - tick * .05, uv.y * 1.1 + tick * .012)) * .7 + puff(vec2(uv.x * 6. - tick * .11, uv.y * 2.2)) * .3;
      veil = w.z * clamp(.16 + .75 * smoothstep(.38, .72, gust) * (.35 + .65 * far) + .3 * pow(far, 1.5), 0., .72) * (.3 + .7 * min(fall, 1.));
      veil = clamp(veil + w.z * max(fall - .8, 0.) * (.12 + .62 * smoothstep(.15, .85, far) * (.55 + .7 * gust)), 0., .93);
    }
  }
  p *= mix(vec3(1), vec3(.36, .42, .6), night);
  if (land > 0. && inch > 0. && tint > 0.) {
    float v = inch * s, wet = clamp(fwidth(v), 1e-3, .6);
    vec3 c = col[0];
    for (int i = 1; i < many; i++) {
      /* one band runs into the next over most of its width: a hard line would say more than our range does */
      float next = i + 1 < many ? edges[i + 1] : edges[i] + 6., wide = max(wet, .7 * min(edges[i] - edges[i - 1], next - edges[i]));
      c = mix(c, col[i], smoothstep(-.5, .5, (v - edges[i]) / wide));
    }
    may *= 1. - smoothstep(foot - .072, foot - .012, uv.y);
    /* the color goes into the snow and leaves the trees and rock as they are, and the picture's own light runs through it */
    float m = dot(shade, vec3(.3, .59, .11)), snow = smoothstep(.13, .36, m);
    vec3 lit = p * mix(vec3(1.), c * (1.12 + .2 * m), .6 * (.25 + .75 * snow));
    p = mix(p, lit, smoothstep(.02, 2.5, v) * may * tint);
  }
  p = mix(p, vec3(.70, .735, .795), veil);
  /* The sky: pale at the ridge, deeper up, and out into the page's own color at the top, so the far mountains don't end on a hard dark line (Aybars, Dec 30 2026) */
  vec3 sky = back;
  if (w.z < 1.) {
    if (q.a < 1.) {
      /* how close above the ridge this is: the mountain's own outline, blurred wide */
      float wide = 0.;
      for (int i = 0; i < 36; i++) {
        float a = float(i) * 2.39996, d = sqrt((float(i) + .5) / 36.);
        wide += textureLod(pic, uv + vec2(cos(a), sin(a)) * d * vec2(.12, .20) + vec2(0., .05), 6.4).a;
      }
      float near = smoothstep(.05, .95, wide / 36. * 1.3);
      /* cloud comes in torn sheets with blue between, then as one pale lid */
      float sheet = puff(vec2(uv.x * 3.2 + uv.y * 2., uv.y * 11.)) * .65 + puff(vec2(uv.x * 9., uv.y * 26. + 4.)) * .35;
      vec3 lid = mix(vec3(.40, .43, .48), vec3(.78, .80, .83), near) * (.90 + .2 * sheet);
      vec3 day = mix(mix(vec3(.17, .30, .46), vec3(.68, .79, .88), near), lid, clouds * mix(smoothstep(.62 - .5 * clouds, .82 - .5 * clouds, sheet), 1., smoothstep(.6, 1., clouds)));
      sky = mix(back, day * mix(vec3(1), vec3(.26, .31, .44), night), smoothstep(.0, .17, uv.y));
    }
    /* and the farther mountains take a little of it */
    float far = clamp((1. - textureLod(cloudy, uv, 1.).a) / .784, 0., 1.) * got;
    p = mix(p, mix(vec3(.66, .77, .87), vec3(.74, .76, .79), clouds), (1. - w.z) * (.22 + .1 * clouds) * far);
  }
  if (w.z > 0.) {
    float thick = .84 + .4 * puff(vec2(uv.x * 4. - tick * .06, uv.y * 6. + tick * .012));
    sky = mix(sky, mix(back, air * thick, smoothstep(.0, .24, uv.y)), w.z);
  }
  p = mix(sky, p, q.a);
  if (fall > 0.) {
    /* snow the wind lifts off the ridges: in the air just downwind of the skyline, in torn wisps that come and go */
    if (gale > 0.) {
      float line = 0., sum = 0., way = lean < 0. ? -1. : 1., far0 = textureLod(cloudy, uv, 2.).a, reach = .0038 + .0062 * min(gale, 1.25);
      for (int i = 0; i < 14; i++) {
        float k = (float(i) + .5) * reach, m = exp(-float(i) / 4.5);
        vec2 from = uv + vec2(-way * k, k * .34);
        /* a ridge upwind: the skyline against the sky, or a near ridge against ground well behind it */
        line += m * mix(textureLod(pic, from, 2.).a, smoothstep(.04, .13, textureLod(cloudy, from, 2.).a - far0), q.a);
        sum += m;
      }
      /* and what streams over the crest itself, so a plume has no hard foot where the mountain cuts it */
      float crest = (1. - textureLod(pic, uv + vec2(way * .004, -.010), 3.4).a) * q.a;
      line = max(smoothstep(.0, .85, line / sum), smoothstep(.06, .6, crest) * .6);
      vec2 t = vec2(uv.x * 1.78 * way - blown * way * 3., uv.y + uv.x * way * .10);
      /* long torn threads, stretched along the wind, let go from one stretch of ridge and then another */
      float where = puff(vec2(t.x * 4.6 + 3., tick * .10)), threads = puff(vec2(t.x * 7., t.y * 58.)) * .6 + puff(vec2(t.x * 21., t.y * 130. + 9.)) * .4, g1 = min(gale, 1.);
      float torn = smoothstep(.60 - .36 * g1, .82 - .20 * g1, where) * smoothstep(.26 - .06 * g1, .66 - .06 * g1, threads);
      p = mix(p, vec3(.95, .965, .985), (.35 + .6 * g1) * line * torn);
    }
    float S = clamp(size.y / 660., 1., 1.3) * (1. + .16 * max(fall - .8, 0.)), band = puff(vec2(uv.x * 3.4 - blown * .5, uv.y * 1.5 - tick * .05)), much = fall * (.12 + 1.15 * smoothstep(.22, .72, band));
    vec2 d = uv * size;
    vec2 e = d - vec2(.8, 1.) * S;
    float dark = fine(e + 31., 9. * S, 21. * S, .85 * S, much * .85) + fine(e + 77., 13. * S, 27. * S, 1.1 * S, much * .75);
    float f = .75 * fine(d, 6. * S, 15. * S, .66 * S, much) + .9 * fine(d + 31., 9. * S, 21. * S, .85 * S, much * .85) + fine(d + 77., 13. * S, 27. * S, 1.1 * S, much * .75);
    p = mix(p, p * vec3(.62, .66, .74), min(dark, 1.) * .6 * smoothstep(.05, .24, uv.y));
    p = mix(p, vec3(1), min(f, 1.) * smoothstep(.05, .24, uv.y));
  }
  /* the edges run out into the page, with a little grain so the dark parts don't band */
  float edge = mix(1., smoothstep(0., .22, uv.x), side) * (1. - smoothstep(foot - .112, foot + .078, uv.y));
  p = mix(back, p, edge) + (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) / 200.;
  o = vec4(p, 1.);
}`;
function peakGl(cv, P) {
  const gl = cv.getContext("webgl2", { alpha: false, antialias: false, preserveDrawingBuffer: true });
  if (!gl) return Promise.reject(Error("no WebGL 2"));
  const prog = gl.createProgram();
  for (const [kind, text] of [[gl.VERTEX_SHADER, "#version 300 es\nvoid main() { gl_Position = vec4(gl_VertexID == 1 ? 3 : -1, gl_VertexID == 2 ? 3 : -1, 0, 1); }"], [gl.FRAGMENT_SHADER, PEAKSHADER]]) {
    const s = gl.createShader(kind);
    gl.shaderSource(s, text);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) return Promise.reject(Error(gl.getShaderInfoLog(s)));
    gl.attachShader(prog, s);
  }
  gl.linkProgram(prog);
  gl.useProgram(prog);
  const at = (n) => gl.getUniformLocation(prog, n),
    rgb = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16) / 255),
    load = async (src, unit, name, soft) => {
      const im = new Image();
      im.src = src;
      await im.decode();
      gl.activeTexture(gl.TEXTURE0 + unit);
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !!soft);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
      if (soft) gl.generateMipmap(gl.TEXTURE_2D);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, soft ? gl.LINEAR_MIPMAP_LINEAR : gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, soft ? gl.LINEAR : gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.uniform1i(at(name), unit);
    };
  let asked = false,
    have = 0;
  gl.uniform1i(at("cloudy"), 2);
  /* the cloudy picture, once the clear one shows. then: draw again */
  const more = (then) => {
    if (asked) return;
    asked = true;
    load(`assets/peak/${P.pic}-cloudy${SIZED}.webp`, 2, "cloudy", true).then(() => ((have = 1), then()), (e) => console.warn("cloudy", e.message));
  };
  const draw = (inches, sky = CLEAR, lift = 1) => {
    const k0 = Math.min(SLIM ? 3 : 2, devicePixelRatio || 1),
      k = cv.near > 1 ? Math.max(k0, Math.min(k0 * cv.near, 3200 / cv.clientWidth)) : k0, // moved closer (where.js): sharp at that size too, up to what the picture holds
      bare = cv.bare || 0, // and without the dark sides that numbers and words stand on, 0 to 1
      w = Math.round(cv.clientWidth * k),
      h = Math.round(cv.clientHeight * k);
    if (!w) return;
    if (cv.width !== w || cv.height !== h) ((cv.width = w), (cv.height = h));
    gl.viewport(0, 0, w, h);
    gl.uniform2f(at("size"), w, h);
    gl.uniform3fv(at("back"), rgb(getComputedStyle(document.documentElement).getPropertyValue("--bg").trim()));
    gl.uniform1f(at("inch"), inches);
    gl.uniform1f(at("foot"), P.foot + ((cv.whole ? 1.2 : 0.925) - P.foot) * bare); // whole: its lower edge is out of sight, so it needn't run out into the page
    gl.uniform1fv(at("edges"), EDGES);
    gl.uniform3fv(at("w"), sky.w);
    gl.uniform1f(at("got"), have);
    gl.uniform1f(at("clouds"), sky.clouds || 0);
    gl.uniform1f(at("gain"), lift);
    gl.uniform1f(at("tick"), sky.tick || 0);
    gl.uniform1f(at("side"), tall() ? 0 : 1 - bare);
    gl.uniform1f(at("fall"), sky.flakes);
    gl.uniform1f(at("blown"), sky.blown || 0);
    gl.uniform1f(at("lean"), sky.wind);
    gl.uniform1f(at("gale"), sky.gale);
    gl.uniform1f(at("tint"), sky.tint || 0);
    gl.uniform1i(at("many"), RADAR.length);
    gl.uniform3fv(at("col"), RADAR.flatMap((c) => c.map((x) => x / 255)));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  return Promise.all([load(`assets/peak/${P.pic}-mountain${SIZED}.webp`, 0, "pic", true), load(`assets/peak/${P.pic}-share${SIZED}.webp`, 1, "ground", false)]).then(() => ({ draw, more, have: () => have }));
}

/* ---- our call, hour by hour ---- */
/* the storms of ours still to come, or still coming down, as the live map takes them (calls() on its page) */
const CALLS = (B, P) => (B?.maps?.[P.from || P.live]?.call || []).filter((w) => w.t?.length > 1 && w.t.length === w.so_far?.length && Date.parse(w.t.at(-1)) > Date.now()).map((w) => ({ ...w, T: w.t.map(Date.parse) }));
/* a storm's inches at the stake by a time */
const soFar = (w, t) => {
  const { T, so_far: S } = w;
  if (t <= T[0]) return 0;
  if (t >= T.at(-1)) return S.at(-1);
  const i = T.findIndex((x) => x >= t);
  return S[i - 1] + ((S[i] - S[i - 1]) * (t - T[i - 1])) / (T[i] - T[i - 1]);
};
const sum = (L, t) => L.reduce((n, w) => n + soFar(w, t), 0);
/* a storm goes by the name the rest of the app gives it, or by its days */
const nameOf = (w) => STORMS.map((s) => [shared({ first: s.from, last: s.to }, w), s]).sort((a, b) => b[0] - a[0]).find(([n]) => n > 0)?.[1].name || cap(w.days);
/* the wind up top at a time: the forecast's last before it, null where it has none */
const windAt = (L, t) => {
  const w = L.find((x) => t >= x.T[0] - HOUR && t <= x.T.at(-1) + HOUR),
    k = w?.wind ? w.T.findLastIndex((x) => x <= t + 60000) : -1;
  return w?.wind?.[Math.max(0, k)] || null;
};
/* how hard it snows, in inches an hour at the stake, averaged over six: four names and where each begins (Aybars, Dec 28 2026) */
const STRENGTHS = [["Light", 0], ["Steady", 0.25], ["Heavy", 0.75], ["Very heavy", 1.5]];
/* that rate as how thick the snow is drawn: 0 to 1.8, rising all the way */
const thick = (r) => {
  if (r < 0.015) return 0;
  const P = [[0, 0.12], [0.12, 0.26], [0.25, 0.45], [0.45, 0.72], [0.75, 1], [1.1, 1.32], [1.5, 1.52], [2, 1.8]],
    i = P.findIndex((q) => q[0] >= r);
  if (i < 0) return 1.8;
  const [a, u] = P[i - 1],
    [b, v] = P[i];
  return u + ((v - u) * (r - a)) / (b - a);
};
/* how much snow the wind lifts off the ridges: a hint at 15 mph up top, clear plumes from 25, strong ones from 35 (v2's own line for strong wind) */
const lifts = (mph) => {
  const P = [[8, 0], [15, 0.26], [25, 0.88], [35, 1.08], [50, 1.3]];
  if (mph <= 8) return 0;
  const i = P.findIndex((q) => q[0] >= mph);
  if (i < 0) return 1.25;
  return P[i - 1][1] + ((P[i][1] - P[i - 1][1]) * (mph - P[i - 1][0])) / (P[i][0] - P[i - 1][0]);
};
/* The weather on the picture: how hard our own number says it snows, averaged over six hours, and the wind up top. looks: which way the picture looks, in degrees */
const CLEAR = { w: [0, 0, 0], flakes: 0, wind: 0, gale: 0, clouds: 0 };
const ramp01 = (a, b, x) => ((x = Math.max(0, Math.min(1, (x - a) / (b - a)))), x * x * (3 - 2 * x));
function skyAt(L, t, looks) {
  const r = (sum(L, t + HOUR) - sum(L, t - HOUR)) / 2, // inches an hour
    wide = (sum(L, t + 3 * HOUR) - sum(L, t - 3 * HOUR)) / 6,
    blow = windAt(L, t),
    to = blow?.deg == null ? 0 : ((blow.deg + 180 - looks) * Math.PI) / 180;
  return {
    w: [0, 0, ramp01(0, 0.1, r)],
    flakes: thick(wide),
    wind: blow ? blow.mph * Math.sin(to) : 0, // across the picture, to the right
    gale: blow ? lifts(blow.mph) : 0,
    says: wide >= 0.02 ? `${STRENGTHS.findLast((k) => wide >= k[1])[0].toLowerCase()} snow` : "",
  };
}
/* How cloudy it is there, 0 to 1, or null where the forecast doesn't say (the Weather Service's, as in the days table). On a morning: its 8 am to 5 pm average, or past the table's end the hours around 10 am; at a time: its own hours */
const cloudAt = (c, t) => {
  const S = D.sites[c].steps || [],
    at = S.findLast((x) => Date.parse(x.t) <= t) || S[0],
    v = (at && t < Date.parse(at.t) + 6 * HOUR && at.sky?.filter((x) => x != null)) || []; // each step is six hours: past the last one nothing is known
  return v.length ? v.reduce((a, b) => a + b, 0) / v.length / 100 : null;
};
const cloudOn = (c, d) => {
  const x = D.sites[c].days?.find((x) => x.d === d)?.sky;
  return x == null ? cloudAt(c, at5(d) + 5 * HOUR) : x / 100;
};
/* as the days table says it (word in pipeline/app_days.py) */
const cloudWord = (x) => (x < 0.375 ? "sunny" : x < 0.625 ? "partly sunny" : x < 0.875 ? "mostly cloudy" : "cloudy");
/* The picture with no snow falling: blue above the ridge only where the forecast is clear, so the pause at a storm's end never promises a sunny morning (Aybars, Dec 30 2026). Under a full lid some of the sun's light stays on the slopes, or they go flat */
const calm = (cloud) => ((x) => ({ ...CLEAR, w: [0, 0.6 * ramp01(0.5, 0.95, x), 0], clouds: ramp01(0.25, 0.8, x) }))(cloud ?? 0.5);
/* how the wind leans the snow, from -1 to 1: the forecast's, coming and going in slow gusts */
const gust = (time, wind) => Math.max(-1, Math.min(1, wind / 30)) * (0.62 + 0.3 * Math.sin(time * 0.43) + 0.26 * Math.sin(time * 1.13 + 1.7) + 0.16 * Math.sin(time * 2.3 + 0.6));
/* The nearer snow, over the picture and under its names and numbers; the finest, far off, is in the shader (fine). Thousands of very small round flakes, one to three of the screen's own pixels across.
   What keeps it from looking like rain (Aybars, Dec 28: "blotchy rain", then "even slightly finer", "diversity"): no streaks, a slow fall, no two flakes alike, most of them tiny and few of them large, every one fluttering its own way, a few out of focus.
   It moves only while the player does, and holds still otherwise. */
function flakes(cv) {
  const x = cv.getContext("2d"),
    rnd = (a, b) => a + (b - a) * Math.random(),
    MOST = SLIM ? 9000 : 14000,
    all = Array.from({ length: MOST }, (_, k) => {
      const big = Math.random() ** 4.5, // most near 0
        wide = 1 + 2.1 * big;
      return { k: k / MOST, x: Math.random(), y: Math.random(), r: wide / 2, vy: (0.034 + 0.085 * big ** 0.6) * rnd(0.65, 1.45), side: rnd(-0.4, 0.4), sway: rnd(0.15, 0.95), s: rnd(0, 6.28), w: rnd(0.4, 1.9), q: Math.random(), lit: rnd(0.45, 1) + 0.25 * big, soft: big > 0.2 || (big > 0.08 && Math.random() < 0.2), big };
    });
  let ready = "",
    time = 0;
  return (much, wind, dt) => {
    const w = cv.clientWidth,
      h = cv.clientHeight,
      k = Math.min(3, devicePixelRatio || 1);
    if (!w) return;
    if (ready !== `${w} ${h}`) ((ready = `${w} ${h}`), (cv.width = w * k), (cv.height = h * k));
    x.setTransform(k, 0, 0, k, 0, 0);
    x.clearRect(0, 0, w, h);
    if (much < 0.01) return;
    dt *= 0.85 + 0.25 * much; // heavy snow falls a little faster
    time += dt;
    const size = (0.31 + (0.4 * h) / 760) * (1 + 0.2 * Math.max(0, much - 0.8)),
      n = Math.min(1, (w * h) / (size * size * 46) / MOST * much),
      lean = gust(time, wind),
      T = time * 0.3,
      /* a larger flake over the page's dark edges looks like a star, so they keep to the picture's bright middle */
      side = tall() ? () => 1 : (u) => ramp01(0.16, 0.32, u),
      shy = (u, v) => ramp01(0.12, 0.28, v) * (1 - ramp01(0.68, 0.84, v)) * side(u),
      pots = Array.from({ length: 5 }, () => new Path2D()), // four strengths, and the soft ones
      dot = (pot, a, b, c) => (c * k < 0.9 ? pot.rect(a - c, b - c, 2 * c, 2 * c) : (pot.moveTo(a + c, b), pot.arc(a, b, c, 0, 6.2832)));
    for (const f of all) {
      if (f.k > n) continue;
      const beat = Math.sin(time * f.w + f.s);
      f.y += dt * f.vy * (1 + 0.28 * beat * f.sway);
      f.x += (dt * f.vy * h * (lean + f.side * 0.6 + f.sway * Math.cos(time * f.w * 0.8 + f.s * 2))) / w;
      if (f.y > 1.02) ((f.y -= 1.04), (f.x = Math.random()));
      f.x -= Math.floor(f.x);
      /* thicker and thinner curtains, crossing slowly */
      const u = (f.x * w) / h,
        thick = 0.78 + 0.3 * Math.sin(u * 2.9 - T * 1.2 + 1.7 * Math.sin(f.y * 2.4 + T)) + 0.2 * Math.sin(u * 6.7 + f.y * 3 - T * 2.1),
        on = Math.min(1, (thick - f.q * 0.95) * 4) * ramp01(0.05, 0.24, f.y) * f.lit * (f.big < 0.08 ? 1 : shy(f.x, f.y));
      if (on < 0.12) continue;
      const a = f.x * w,
        b = f.y * h,
        c = Math.max(f.r * size, 0.5 / k);
      if (f.soft) (dot(pots[4], a, b, c * 1.3), dot(pots[4], a, b, c * 1), dot(pots[4], a, b, c * 0.7), dot(pots[4], a, b, c * 0.4));
      else dot(pots[Math.min(3, Math.floor(on * 4))], a, b, c);
    }
    /* a hair of shade under each flake, so white shows on white ground and against the bright sky */
    x.fillStyle = "#26304a";
    x.setTransform(k, 0, 0, k, 0.6 * size * k, 0.8 * size * k);
    [0.1, 0.2, 0.32, 0.44].forEach((o, i) => ((x.globalAlpha = o), x.fill(pots[i])));
    x.setTransform(k, 0, 0, k, 0, 0);
    x.fillStyle = "#fff";
    [0.32, 0.56, 0.8, 1, 0.3].forEach((o, i) => ((x.globalAlpha = o), x.fill(pots[i])));
    x.globalAlpha = 1;
  };
}
/* where an amount may move to, nearest first: up to 26 of the screen's pixels */
const NUDGES = Array.from({ length: 27 * 27 }, (_, i) => [((i % 27) - 13) * 2, (Math.floor(i / 27) - 13) * 2]).filter(([x, y]) => Math.hypot(x, y) <= 26).sort((a, b) => Math.hypot(...a) - Math.hypot(...b));
/* Each lift's name (small on a phone) goes to the first free spot along its own lift, clear of the amounts and of each other. One that finds none is left off. */
function placeLifts(box, lifts) {
  const view = box.querySelector(".view"),
    W = view.clientWidth,
    H = view.clientHeight,
    o = view.getBoundingClientRect(),
    low = tall() ? 0.93 : 1 - Math.max(0, o.bottom - box.querySelector(".deck").getBoundingClientRect().top) / H; // clear of the player
  /* amounts that would print over one another: the ones a phone keeps come first, and each takes the nearest free place, never far from its own. One with none waits for a larger screen; a phone has it in the list below */
  const kept = [...box.querySelectorAll(flat() ? ".to3d button, .deck > *" : small() ? ".to3d button" : ".to3d > *")].map((x) => x.getBoundingClientRect()).filter((r) => r.width), // on a phone held sideways the player lies over the picture
    hits = (r, dx, dy) => kept.some((q) => r.left + dx < q.right + 2 && r.right + dx > q.left - 2 && r.top + dy < q.bottom + 1 && r.bottom + dy > q.top - 1) || r.left + dx < 3 || r.right + dx > innerWidth - 3;
  for (const e of [...view.querySelectorAll(".spot.few"), ...view.querySelectorAll(".spot:not(.few)")]) {
    e.style.translate = "";
    const R = [...e.children].map((x) => x.getBoundingClientRect()).filter((r) => r.width),
      go = NUDGES.find(([dx, dy]) => !R.some((r) => hits(r, dx, dy)));
    e.classList.toggle("crowd", !go);
    box.querySelector(`.others [data-n="${CSS.escape(e.dataset.n)}"]`)?.classList.toggle("back", !go);
    if (!go) continue;
    if (go[0] || go[1]) e.style.translate = `${go[0]}px ${go[1]}px`;
    kept.push(...R.map((r) => new DOMRect(r.left + go[0], r.top + go[1], r.width, r.height)));
  }
  const full = [...view.querySelectorAll(".spot"), ...(small() ? [] : box.querySelectorAll(".to3d, .cap"))].flatMap((e) => [...e.children]).map((e) => e.getBoundingClientRect()).filter((r) => r.width).map((r) => [r.left - o.left, r.top - o.top, r.right - o.left, r.bottom - o.top]);
  const tags = [...view.querySelectorAll(".names span")].map((e) => ((e.hidden = false), { e, w: e.offsetWidth, h: e.offsetHeight, line: lifts[e.dataset.lift].line }));
  tags.sort((a, b) => a.e.classList.contains("next") - b.e.classList.contains("next") || !!lifts[b.e.dataset.lift].big - !!lifts[a.e.dataset.lift].big || b.w - a.w); // a neighbor's lift never takes the place of one of its own
  for (const { e, w, h, line } of tags) {
    const [a, z] = [line[0], line.at(-1)].map(([x, y]) => [(x * W) / 100, (y * H) / 100]),
      at = (t) => {
        const i = t * (line.length - 1),
          j = Math.min(line.length - 2, Math.floor(i)),
          f = i - j;
        return [((line[j][0] + (line[j + 1][0] - line[j][0]) * f) * W) / 100, ((line[j][1] + (line[j + 1][1] - line[j][1]) * f) * H) / 100];
      };
    let best = null;
    for (const t of [0.5, 0.42, 0.58, 0.34, 0.66, 0.26, 0.74, 0.18, 0.82, 0.08, 0.92])
      for (const s of [0, 0.3, -0.3, 0.5, -0.5]) {
        const [x, y] = at(t),
          r = [x - w / 2 + s * w, y - h / 2, x + w / 2 + s * w, y + h / 2],
          cost = Math.abs(t - 0.5) + Math.abs(s) * 0.7;
        if (r[0] < 3 || r[2] > W - 3 || r[1] < 0 || r[3] > H * low) continue;
        if (full.some((q) => r[0] < q[2] + 2 && r[2] > q[0] - 2 && r[1] < q[3] + 1.5 && r[3] > q[1] - 1.5)) continue;
        if (!best || cost < best.cost) best = { cost, r };
      }
    if (small() && e.classList.contains("next")) best = null; // a phone has no room for a neighbor's
    e.hidden = !best;
    if (!best) continue;
    full.push(best.r);
    e.style.left = `${(50 * (best.r[0] + best.r[2])) / W}%`;
    e.style.top = `${(50 * (best.r[1] + best.r[3])) / H}%`;
  }
}

/* ---- the page's own part ---- */
const canDraw = () => {
  try {
    return !!document.createElement("canvas").getContext("webgl2");
  } catch {
    return false;
  }
};
let WAS = "", // the top it takes the place of
  GROUND = ""; // and what it says is on the ground
/* The frame, at once: the picture, the name and what's on the ground. The numbers go in when data/bands.json has come (fill). was: the top the page has without this */
function top(c, was, ground) {
  const P = seen(c),
    s = D.sites[c];
  if (!P || OLD || !canDraw()) return was; // an older update's numbers aren't in bands.json
  WAS = was;
  GROUND = ground;
  const sees = window.WHERE?.button(P.pic) || ""; // New snow, or Where to ski (where.js)
  return `<section class="summit${window.WHERE?.up() ? " where" : ""}" data-c="${c}" style="--foot:${P.foot}"><div class="view"><img src="assets/peak/${P.pic}-mountain${SIZED}.webp" alt="" width="2880" height="1620"><canvas role="img" aria-label="${esc(P.name || full(c))}, with the new snow we expect at its best-known runs"></canvas><svg class="lifts" viewBox="0 0 1600 900" aria-hidden="true"></svg><canvas class="flakes" aria-hidden="true"></canvas><div class="names" aria-hidden="true"></div><div class="crests" aria-hidden="true"></div></div>
  <div class="live" inert></div><div class="to3d"><div class="x-seg" role="group" aria-label="Picture or live map"><button type="button" data-to="pic" aria-pressed="true">Picture</button><button type="button" data-to="map" aria-pressed="false"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1.5 17.5 5.7v8.6L10 18.5 2.5 14.3V5.7zM2.5 5.7 10 10l7.5-4.3M10 10v8.5"/></svg>Live 3D map</button></div><p aria-live="polite">${small() ? "" : "Or click the mountain"}</p></div><p class="over"><b>${esc(P.name || full(c))}</b><span></span><i class="ramp"></i></p>
  <div class="cap"><h1>${esc(full(c)).replace(/\S+-\S+/g, `<span class="whole">$&</span>`)}</h1><p class="base">${ground}</p>${window.STORY?.here(c) || ""}${sees}${P.pics.length > 1 ? `<div class="turns" role="group" aria-label="Which side of the mountain">${P.pics.map(([pic, name], i) => `<button type="button" data-view="${i}" aria-pressed="${i === (VIEW[c] || 0)}"><img src="assets/peak/${pic}-t.webp" alt="" width="240" height="135"><span>${esc(name)}</span></button>`).join("")}</div>` : ""}</div><div class="deck"></div></section>`;
}
const full = (c) => (c === "SMASS" ? "Aspen Highlands" : both(D.sites[c]));
/* Another side of the same mountain: a new picture in the same frame, with the storm that was picked */
let PICKED = null; // the storm to open on: kept while its page is turning, dropped by leave()
function turnTo(box, c, i) {
  if (i === (VIEW[c] || 0)) return;
  const was = WAS,
    ground = GROUND,
    storm = box.querySelector('.which [aria-pressed="true"]')?.dataset.storm ?? PICKED; // pressed again before the last one was up: what was picked before
  leave(true);
  stopClock();
  CLOCK.subs = [];
  VIEW[c] = i;
  PICKED = storm;
  box.outerHTML = top(c, was, ground);
  arrive();
  document.querySelector(`.turns [data-view="${i}"]`)?.focus({ preventScroll: true });
}
/* What the player adds: the big number, the storms to play, a line about the day, the amounts, the player and the key */
function fill(box, P, L, info, B) {
  const all = L.reduce((n, w) => n + w.in, 0),
    spot = (tag, more, [n, x, y, share]) => `<${tag} class="spot${more}${tag === "p" && n === info.few[0] ? " told" : ""}"${tag === "p" ? ` style="left:${x}%;top:${y}%"` : ""} data-share="${share}" data-n="${esc(n)}"><b></b><span>${esc(n)}</span></${tag}>`;
  box.querySelector(".view").insertAdjacentHTML("beforeend", info.areas.map((a) => spot("p", info.few.includes(a[0]) ? " few" : "", a)).join(""));
  box.querySelector(".cap").insertAdjacentHTML(
    "beforeend",
    `<p class="much"><b></b><span>at ${P.stake || "the stake"}<small></small></span></p>${info.below ? `<ul class="below">${info.below.map(([n, share]) => `<li data-share="${share}"><b></b><span>${esc(n)}<small>below the picture</small></span></li>`).join("")}</ul>` : ""}
  <div class="which" role="group" aria-label="Play a storm"${L.length > 1 ? "" : " hidden"}>${L.map((w, i) => `<button type="button" data-storm="${i}" aria-pressed="false">${ICON}<b>${g(w.in)}"</b><span>${esc(nameOf(w)).replace(/ storm$/, "<i> storm</i>")}</span></button>`).join("")}${L.length > 1 ? `<button type="button" data-storm="all" aria-pressed="false">${ICON}<b>${g(all)}"</b><span>${L.length > 2 ? "All of them" : "Both"}</span></button>` : ""}</div>
  <p class="say" aria-live="off"></p><ul class="others">${info.areas.map((a) => spot("li", info.few.includes(a[0]) ? " few" : "", a)).join("")}</ul>`,
  );
  box.querySelector(".deck").innerHTML = `${timeline()}<p class="mapkey"><span class="ramp"></span><button type="button" class="paint" aria-pressed="${PAINTED}">Color the mountain</button><span class="whose">Big numbers are our most likely, or what has fallen so far while a storm plays. The smaller ones are our likely range for the whole storm. <em></em>Our number at ${P.stake || "the stake"}, spread over the mountain by height${B.maps[P.live]?.curve ? ", from 26 winters of snow measured at four heights here" : ", the way its winters add up"}. Wind drifting isn't in it. ${P.from ? "" : "The live 3D map uses the same numbers and colors. "}The mountain is a drawing. Base area © OpenStreetMap contributors.</span></p>`;
}
/* One thing to know about the day the clock is on: how the snow falling then will ski, and the wind if it's snowing. At the end, the biggest morning. */
function saysAt(c, L, t, end) {
  const got = (d) => sum(L, at5(d)) - sum(L, at5(plus(d, -1))), // on that morning's report
    kind = (d) => {
      const { slr, word } = quality(c, d);
      return slr ? ` ${cap(word)} snow, ${slr}:1.` : "";
    };
  /* a morning's inches as the rest of the page has them (line() in pages.js), so that no two places on it disagree by a rounding */
  const inches = (d) => {
    const m = coming(c, d);
    return m?.src === "ours" ? m.v : Math.round(got(d));
  };
  if (t >= end) {
    const days = [];
    for (const w of L) for (let d = w.first; d <= w.last; d = plus(d, 1)) days.push({ d, v: inches(d) });
    const best = biggest(days),
      kinds = [...new Set(best.map((x) => kind(x.d)))];
    return best.length ? `<b>Biggest morning${best.length > 1 ? "s" : ""}: ${saidBig(best, fullDay)}</b>${kinds.length > 1 ? "" : kinds[0]}` : "";
  }
  const today = mtDay(t - 5 * HOUR), // the day that began at 5 am
    next = plus(today, 1);
  if (inches(next) < 0.5) return `<b>${got(next) > 0.05 ? `Less than ${got(next) < 0.5 ? "half " : ""}an inch` : `No new snow`} for ${fullDay(next)}'s report</b>`;
  const five = (v) => Math.round(v / 5) * 5,
    wind = quality(c, today).wind,
    calmer = L.flatMap((w) => (w.wind || []).map((x, i) => [w.T[i], x?.mph])).find(([at, v]) => v != null && at > at5(today) + 6 * HOUR && at < at5(next) && five(v) <= wind * 0.65);
  return `<b>${g(inches(next))}" for ${fullDay(next)}'s report</b>${kind(next)}${wind == null ? "" : ` Wind up top near ${wind} mph at 11 AM${calmer ? `, down to about ${five(calmer[1])} by ${mt(new Date(calmer[0]), { hour: "numeric" })}` : ""}.`}`;
}
/* The live map sits behind the picture, at the picture's own angle, and starts loading as soon as the page is still, so switching is only a fade.
   On a phone or with data saving on it waits for the tap (about 22 MB). ask() gives the inches to show; stop() stills the storm. */
function peakLive(box, P, { ask, stop }) {
  const slot = box.querySelector(".live"),
    view = box.querySelector(".view"),
    [pic, map] = box.querySelectorAll(".to3d button"),
    hint = box.querySelector(".to3d p"),
    tag = box.querySelector(".over span"),
    first = hint.textContent;
  let frame = null,
    ready = false,
    wanted = false,
    sent = "", // the storm it was last asked for
    on = "", // the one it shows
    awake = false, // it has drawn itself since it was last hidden
    late = 0,
    fly = 0,
    theirs = false, // it shows a model's snow, not ours
    old = false, // the storm maps there are can't do this yet
    angled = null; // they can open at this picture's own angle; if not, the map opens its usual way, the size of its frame, without the flight in
  const sees = () => {
    try {
      const has = [...frame.contentDocument.scripts].map((x) => x.textContent.match(/const PIC=\{.*/)?.[0]).find(Boolean);
      angled = !!has?.match(new RegExp(`[{,]\\s*["']?${P.pic}["']?\\s*:`));
    } catch {
      angled = false;
    }
    if (!angled) box.querySelector(".over b").textContent = full(box.dataset.c); // the whole mountain, not this side of it
    return angled;
  };
  const elsewhere = () => (location.hash = `#map-${P.live}`);
  /* in braces, giving nothing back: called last from a timer, Safari would otherwise forget that this page sent it, and the map only listens to its page */
  const say = (m) => {
      frame?.contentWindow?.postMessage(m, "*");
    },
    /* the map redraws its colors only when the storm is another one, and does it behind the picture as soon as one is picked */
    snow = () => {
      const { storm } = ask();
      if (storm === sent) return;
      on = "";
      say({ type: "map-set", storm: (sent = storm), at: "" });
    };
  const tell = (more) => {
    if (!box.isConnected || !frame) return;
    const a = slot.getBoundingClientRect(),
      b = (angled ?? sees() ? view : slot).getBoundingClientRect();
    /* room: how far in from each side its own buttons stay, clear of ours */
    say({ type: "map-frame", room: tall() ? [10, 10, 10, 10] : flat() ? [66, 14, 12, 14] : [112, 28, 16, 28], box: [b.left - a.left, b.top - a.top, b.width, b.height], bg: getComputedStyle(box).backgroundColor.match(/[\d.]+/g).map(Number), ...more });
  };
  /* the map's compass, the size and with the needle our own map page gives it (make/stage.py): by itself it is a large empty circle until there is wind to show */
  const compass = (doc) => {
    const c = doc?.getElementById("comp"),
      needle = () => {
        const g = c.querySelector("g");
        if (g && !g.querySelector("path")) g.insertAdjacentHTML("beforeend", '<path d="M0-19L7 2H-7Z" fill="#fff"/><path d="M0 23L7 2H-7Z" fill="#fff" opacity=".35"/>');
      };
    if (!c) return;
    c.style.width = c.style.height = "56px";
    needle();
    new MutationObserver(needle).observe(c, { childList: true });
  };
  const load = () => {
    if (frame || !box.isConnected) return;
    frame = document.createElement("iframe");
    frame.title = "Live 3D map";
    frame.src = `maps/index.html?m=${P.live}&panel=1&view=picture&show=snow&storm=${ask().storm}${P.pics.length > 1 ? `&pic=${P.pic}` : ""}`;
    /* storm maps from before they could open at a picture's angle: the button leads to the mountain's own map page instead */
    frame.onload = () => {
      let knows = true;
      try {
        knows = [...frame.contentDocument.scripts].some((s) => s.textContent.includes("map-enter"));
      } catch {}
      if (knows) return compass(frame.contentDocument);
      frame.remove();
      old = true;
      if (wanted) elsewhere();
    };
    slot.append(frame);
  };
  const show = () => {
    clearTimeout(late);
    box.classList.remove("waiting");
    box.classList.add("open");
    slot.inert = false;
    pic.setAttribute("aria-pressed", "false");
    map.setAttribute("aria-pressed", "true");
    if (document.activeElement === document.body) map.focus({ preventScroll: true }); // so that Escape is heard
    hint.textContent = small() ? (theirs ? "A model's snow, not our forecast" : "Drag to turn, pinch to zoom") : "Drag to move, right-drag to turn, scroll to zoom";
    /* two answers can open it, but it flies in once: the map is over the picture by then, at the picture's own angle, and carries on into the mountain from there */
    if (angled) fly ||= setTimeout(() => say({ type: "map-enter" }), 200);
  };
  const open = () => {
    if (wanted) return;
    if (old) return elsewhere();
    wanted = true;
    stop();
    if (small()) (scrollTo({ top: 0, behavior: "instant" }), fit());
    const q = ask();
    tag.textContent = q.words;
    box.querySelector(".over .ramp").innerHTML = box.querySelector(".mapkey .ramp")?.innerHTML || "";
    load();
    tell({ awake: 1 });
    if (ready) snow();
    if (on && awake) return show();
    box.classList.add("waiting");
    box.classList.remove("lost");
    hint.textContent = small() ? "Loading the 3D map, 22 MB" : "Getting the live map ready";
    patience(45000);
  };
  const patience = (ms) => {
    clearTimeout(late);
    late = setTimeout(() => {
      wanted = false;
      box.classList.remove("waiting");
      box.classList.add("lost");
      hint.textContent = "The live map didn't load. Try again";
      frame?.remove();
      frame = null;
      ready = awake = false;
      sent = on = "";
    }, ms);
  };
  const shut = () => {
    if (!wanted) return;
    wanted = false;
    clearTimeout(late);
    clearTimeout(fly);
    fly = 0;
    box.classList.remove("waiting");
    hint.textContent = first;
    pic.setAttribute("aria-pressed", "true");
    map.setAttribute("aria-pressed", "false");
    if (!box.classList.contains("open")) return sleep();
    say({ type: "map-home" });
    late = setTimeout(hide, 2500); // the picture comes back even if the map never answers
  };
  const sleep = () => {
    awake = false;
    tell({ awake: 0 });
  };
  const hide = () => {
    if (wanted) return;
    clearTimeout(late);
    box.classList.remove("open");
    slot.inert = true;
    setTimeout(() => wanted || sleep(), 600);
  };
  const hear = (e) => {
    if (!box.isConnected) return void removeEventListener("message", hear);
    if (!frame || e.source !== frame.contentWindow) return;
    const m = e.data?.type;
    if (m === "map-hello") (sees(), tell({ awake: wanted ? 1 : 0 }));
    if (wanted && !box.classList.contains("open") && (m === "map-hello" || m === "map-ready")) patience(120000); // it is coming, on a slow line
    if (m === "map-ready") {
      ready = true;
      snow();
    }
    if (m === "map-set-done") {
      box.dataset.live = "ready";
      on = sent;
      /* the storm it really shows: not the one asked for once that one is over, and none of ours when it shows a model */
      if (e.data.storm !== undefined) tag.textContent = ask(e.data.storm).words;
      theirs = e.data.storm !== undefined && ask(e.data.storm).storm === "none" && ask().storm !== "none"; // our number is on the page, a model's on the map: a phone, which has no line over the map, says so on it
      box.classList.toggle("theirs", theirs);
      if (wanted && awake) show();
    }
    if (m === "map-frame-done") {
      awake = !!e.data.awake;
      if (wanted && awake && on) show();
    }
    if (m === "map-out") (shut(), pic.focus());
    if (m === "map-home-done") hide();
  };
  addEventListener("message", hear);
  later(() => (removeEventListener("message", hear), clearTimeout(late), clearTimeout(fly)));
  /* on a phone held upright the map takes everything under the headline, down to the menu; sideways, the whole screen */
  const fit = () => {
    if (small()) {
      const up = tall(),
        top = view.offsetTop,
        nav = up ? document.querySelector("#nav")?.offsetHeight || 0 : 0;
      box.style.setProperty("--vt", `${top}px`);
      slot.style.top = up ? `${top}px` : 0;
      slot.style.height = up ? `${Math.max(view.offsetHeight, innerHeight - nav - top - (box.getBoundingClientRect().top + scrollY) - 8)}px` : "100%";
    }
    else slot.style.top = slot.style.height = "";
    tell();
  };
  const look = new ResizeObserver(() => (box.isConnected ? fit() : look.disconnect()));
  look.observe(box);
  later(() => look.disconnect());
  pic.onclick = shut;
  map.onclick = open;
  view.onclick = () => small() || open();
  box.addEventListener("keydown", (e) => e.key === "Escape" && shut());
  const early = () => {
    if (!box.isConnected || frame || old) return;
    if (CLOCK.timer || document.hidden) return setTimeout(early, 1500);
    window.requestIdleCallback ? requestIdleCallback(load, { timeout: 1500 }) : load();
  };
  if (!matchMedia("(pointer: coarse)").matches && innerWidth > 860 && !small() && !navigator.connection?.saveData) setTimeout(early, 900);
  box.addEventListener("storm", () => ready && snow());
  map.onpointerenter = (e) => e.pointerType === "mouse" && !old && load();
}
/* Called once the page is in the document. Anything missing, and the page gets the top it had before. */
async function arrive() {
  const box = $(".summit");
  if (!box) return;
  const back = (why) => {
    if (!box.isConnected) return;
    const was = WAS;
    leave();
    delete VIEW[box.dataset.c]; // back on this page, its first picture is tried again
    console.warn("the picture:", why?.message || why);
    stopClock();
    CLOCK.subs = [];
    box.outerHTML = was;
    document.querySelectorAll(".up-high, .a-tease").forEach((e) => e.removeAttribute("hidden"));
  };
  try {
    const c = box.dataset.c,
      P = seen(c),
      nav = document.querySelector("#nav"),
      /* the room it has on a screen: what's above it, and the menu when that is fixed along the bottom */
      above = () => {
        if (!box.isConnected) return;
        box.style.setProperty("--above", `${Math.round(box.getBoundingClientRect().top + scrollY)}px`);
        box.style.setProperty("--below", `${getComputedStyle(nav).position === "fixed" ? nav.offsetHeight : 0}px`);
      },
      drawing = peakGl(box.querySelector("canvas[role=img]"), P);
    above();
    box.querySelectorAll(".turns button").forEach((b) => (b.onclick = () => turnTo(box, c, +b.dataset.view)));
    const heads = new ResizeObserver(above);
    heads.observe(document.querySelector("header"));
    heads.observe(nav);
    later(() => heads.disconnect());
    drawing.catch(() => {}); // heard below
    const [B, info] = await Promise.all([getJSON("data/bands.json"), getJSON(`assets/peak/${P.pic}.json`)]);
    if (!box.isConnected) return;
    const L = CALLS(B, P);
    if (!L.length && (!B.maps?.[P.from || P.live]?.call || D.sites[c].calls.some((k) => k.last >= firstMorning() && k.ml > 0))) throw Error("our call isn't in bands.json");
    /* bands.json can be left from an update before this one: its numbers must be the page's own */
    const same = (w, k) => k.first === w.first && k.last === w.last && k.ml === w.in,
      ours = D.sites[c].calls.flatMap((k) => [k, k.rest, ...(k.added || [])]).filter(Boolean),
      due = D.sites[c].calls.flatMap((k) => [k.rest || k, ...(k.added || []).filter((a) => a.first > (k.rest || k).last)]).filter((k) => k.ml && k.lo != null && k.hi != null); // what windows() in pipeline/app_bands.py puts there
    if (L.some((w) => !ours.some((k) => same(w, k))) || due.some((k) => !B.maps[P.from || P.live].call.some((w) => same(w, k)))) throw Error("bands.json holds an older call");
    box.away = !!window.WHERE?.up();
    wireLifts(box, info);
    L.length ? play(box, c, P, L, info, drawing, B) : quiet(box, P, drawing, info);
    if (window.WHERE) later(WHERE.arrive(box, { pic: P.pic, pics: P.pics, info, ...box.where, settle: () => ((box.away = false), box.unplaced && ((box.unplaced = false), placeLifts(box, info.lifts))), turn: (i) => turnTo(box, c, i) }));
    await drawing;
  } catch (e) {
    back(e);
  }
}
const wireLifts = (box, info) => {
  box.querySelector(".lifts").innerHTML = Object.values(info.lifts).map(({ line: L, of }) => ((d) => `<path class="under${of ? " next" : ""}" d="${d}"/><path${of ? ' class="next"' : ""} d="${d}"/>${[L[0], L.at(-1)].map(([x, y]) => `<rect x="${x * 16 - 3}" y="${y * 9 - 3}" width="6" height="6"/>`).join("")}`)(`M${L.map(([x, y]) => `${(x * 16).toFixed(1)} ${(y * 9).toFixed(1)}`).join("L")}`)).join("");
  box.querySelector(".names").innerHTML = Object.entries(info.lifts).map(([n, { of }]) => `<span data-lift="${esc(n)}"${of ? ' class="next"' : ""}>${of ? `${esc(of)}: ` : ""}${esc(n)}</span>`).join("");
  box.querySelector(".crests").innerHTML = (info.crests || []).map(([n, x, y]) => `<span style="left:${x}%;top:${y}%">${esc(n)}</span>`).join("");
  const spots = new ResizeObserver(() => box.isConnected && (box.away ? (box.unplaced = true) : placeLifts(box, info.lifts))); // away: under "Where to ski" the picture is moved and these are off, and they find their places when it is back
  spots.observe(box.querySelector(".view"));
  later(() => spots.disconnect());
};
/* no storm of ours ahead: the mountain as it is, and the way into the live map */
function quiet(box, P, drawing, info) {
  box.classList.add("quiet");
  box.querySelector(".cap").insertAdjacentHTML("beforeend", `<p class="say"><b>No storm in our forecast here yet.</b> The snow we expect goes on this picture when there is one.</p>`);
  let paint = null,
    day = null;
  const again = () => {
    const sky = calm(day ? cloudOn(box.dataset.c, day) : cloudAt(box.dataset.c, Date.now()));
    paint?.draw(0, { ...sky, w: sky.w.map((x) => x * paint.have()) }, info.lift);
  };
  box.where = { hold() {}, sky: (d) => ((day = d), again()), redraw: again, room: roomFor(box) };
  redraws(again);
  drawn(box, P, drawing, (d) => ((paint = d), again(), d?.more(again)));
  peakLive(box, P, { stop() {}, ask: () => ({ storm: "none", words: "No storm in our forecast here yet" }) });
}
/* The drawing, once it's there, and again after the browser took its memory back (phones do, for a page put away); until then the plain picture shows. ready(null): it is gone */
function drawn(box, P, drawing, ready) {
  const cv = box.querySelector("canvas[role=img]"),
    up = (d) => {
      if (!box.isConnected) return;
      ready(d);
      box.classList.add("ready");
      box.classList.remove("plain");
    },
    lost = (e) => {
      e.preventDefault();
      ready(null);
      box.classList.remove("ready");
      box.classList.add("plain");
    },
    found = () => peakGl(cv, P).then(up, (e) => console.warn(e.message));
  cv.addEventListener("webglcontextlost", lost);
  cv.addEventListener("webglcontextrestored", found);
  later(() => {
    cv.removeEventListener("webglcontextlost", lost);
    cv.removeEventListener("webglcontextrestored", found);
    cv.getContext("webgl2")?.getExtension("WEBGL_lose_context")?.loseContext();
  });
  drawing.then(up, () => {});
}
/* The left column and the player never meet: the section is as tall as the two need. It only grows, so nothing moves while a storm plays. */
function roomFor(box) {
  const [cap, deck] = [box.querySelector(".cap"), box.querySelector(".deck")];
  let most = 0,
    room = "";
  /* true when it needs more than it has. "Where to ski" (where.js) has no player under it, and its own height */
  const more = () => {
      if (!box.isConnected || small()) return false;
      const where = box.classList.contains("where"),
        now = `${innerWidth} ${innerHeight} ${where}`;
      if (room !== now) ((room = now), (most = 0));
      const need = cap.offsetTop + cap.offsetHeight + (where ? 0 : deck.offsetHeight) + 30;
      return need > most && !!(most = need);
    },
    give = () => box.style.setProperty("--need", `${most}px`),
    see = new ResizeObserver(() => more() && requestAnimationFrame(give)); // a frame later: Safari logs an error when one observer's change wakes another
  see.observe(cap);
  see.observe(deck);
  later(() => see.disconnect());
  return () => more() && give();
}
/* What our card for this storm says beside its number: it's partly on the ground (left), or the number is only for what is still to come (before: toCome() in charts.js). As on the rows under the picture */
const under = (c, w) => {
  const k = D.sites[c].calls.find((x) => x.last >= w.first && x.first <= w.last);
  return !k ? {} : k.before ? { more: true } : k.left && !k.left.gap && k.left.in < w.in ? { got: k.left.got, more: false, rest: k.left.in } : {};
};
function play(box, c, P, L, info, drawing, B) {
  CLOCK.min = Math.min(Date.parse(D.made), L[0].T[0]);
  CLOCK.max = Math.max(...L.map((w) => w.T.at(-1)));
  CLOCK.t = CLOCK.max;
  fill(box, P, L, info, B);
  const cv = box.querySelector("canvas[role=img]"),
    much = box.querySelector(".much"),
    say = box.querySelector(".say"),
    ramp = box.querySelector(".mapkey .ramp"),
    spots = [...box.querySelectorAll(".spot, .below li")],
    skies = box.querySelector(".whose em"),
    tinter = box.querySelector(".paint"),
    picks = [...box.querySelectorAll(".which button")],
    still = matchMedia("(prefers-reduced-motion: reduce)").matches,
    fall = flakes(box.querySelector(".flakes"));
  let paint = null,
    inch = 0,
    now = null, // the weather on the picture
    rest = CLEAR, // the one it has while nothing plays
    goal = CLEAR, // and the one it is on its way to
    frame = 0,
    was = 0,
    only = null, // one storm's place in L, or null for all of them
    said = "",
    ski = null, // the day it says where to ski, which the sky is then for
    SAID = {};
  /* A color stands for a band our number is inside: at exactly 14" the top of the mountain is still 10 to 14". The live map draws no band that is reached by less than a quarter inch (calm() on its page). */
  const most = info.most,
    banded = (v) => {
      const e = EDGES.findLast((x) => x && v * most >= x);
      return e && v * most < e + 0.25 ? (e - 0.05) / most : v;
    };
  const mine = () => (only == null ? L : [L[only]]),
    edge = () => (only == null ? [CLOCK.min, CLOCK.max] : [L[only].T[0], L[only].T.at(-1)]);
  /* The whole scale, with the colors this storm doesn't reach dimmed: one key from its first hour to its last */
  const key = () => {
    const high = banded(sum(mine(), edge()[1])) * most;
    ramp.innerHTML = RADAR.map((k, i) => `<i${EDGES[i] >= high ? ' class="off"' : ""} style="background:rgb(${k});color:${dark(k) ? "#fff" : "#13211d"}">${bandSays(i)}</i>`).join("");
  };
  const put = (t) => {
    const v = sum(mine(), t),
      [, end] = edge(),
      done = t >= end,
      w = mine().length === 1 ? mine()[0] : null;
    inch = v;
    /* the whole storm, once it's over, stands under the sky forecast for the day of its last report; on the way there, the weather of the hour */
    const last = ski || mine().at(-1).last,
      cloud = cloudOn(c, last);
    rest = calm(done ? cloud : cloudAt(c, t));
    goal = done ? rest : skyAt(mine(), t, info.looks_toward ?? 0);
    if (!done) goal = { ...goal, clouds: rest.clouds, w: [0, rest.w[1] * (1 - goal.w[2]), goal.w[2]] };
    skies.textContent = cloud == null ? "" : `Sky as forecast for ${fullDay(last)}: ${cloudWord(cloud)}. `;
    much.querySelector("b").innerHTML = `${whole(v)}<u>"</u>`;
    const u = w && done ? under(c, w) : {},
      begun = !w && done && mine().map((x) => under(c, x)).find((x) => x.more || x.rest != null); // several storms, the first already falling
    much.querySelector("span").firstChild.textContent = `${!done ? "so far" : u.more ? "most likely still to come" : "most likely"} at ${P.stake || "the stake"}`;
    much.querySelector("small").textContent = !done ? `by ${clockSays(t)}${goal.says ? `, ${goal.says}` : ""}` : w?.likely ? `Likely ${g(w.likely[0])} to ${g(w.likely[1])}", ${days2(w.first, w.last)} reports${u.rest != null ? `. ${g(u.got)}" is reported, ${g(u.rest)}" isn't yet` : ""}` : `in all, ${days2(mine()[0].first, mine().at(-1).last)} reports${begun ? (begun.more ? ", still to come" : `. ${g(begun.got)}" of it is reported`) : ""}`;
    /* its words change once a day, and working them out is slow, so each day's are kept */
    const day = `${done ? "end" : mtDay(t - 5 * HOUR)} ${only}`;
    if (day !== said) say.innerHTML = SAID[day] ??= saysAt(c, mine(), t, end);
    said = day;
    spots.forEach((e) => {
      const f = +e.dataset.share,
        b = e.firstElementChild,
        one = RADAR[EDGES.findLastIndex((x) => banded(v) * f >= x)];
      /* Our most likely number, which counts up while the storm plays, over our call's own range for the whole storm, carried up and down the mountain by the same shares: nothing is swapped when it ends (Aybars, Dec 30 2026).
         The tab down the side is the number's color. All the storms together have no range of ours */
      const [lo, hi] = w?.likely ? w.likely.map((x) => Math.round(x * f)) : [],
        range = hi > lo ? `${lo}–${hi}"` : "";
      b.style.setProperty("--one", `rgb(${one})`);
      if (b.dataset.range !== range) {
        b.dataset.range = range;
        b.innerHTML = `<i class="n"></i>${range && `<small></small><i class="r">${range}</i>`}`;
      }
      b.firstElementChild.textContent = `${whole(v * f)}"`;
      if (range) b.children[1].textContent = done ? "most likely" : "so far"; // on the one card that spells it out (told, in look.css)
    });
    picks.forEach((b) => b.classList.toggle("playing", !!CLOCK.timer && b.getAttribute("aria-pressed") === "true" && !done));
    redraw();
  };
  const redraw = () => frame || ((was = 0), (frame = requestAnimationFrame(turn)));
  /* one frame: the light follows the clock with a short lag, so a change in the weather passes softly however fast the player runs */
  const turn = (ms) => {
    frame = 0;
    if (!cv.isConnected) return;
    const dt = was ? Math.min(0.08, (ms - was) / 1000) : 0.016,
      k = still ? 1 : 1 - Math.exp(-dt / 0.28),
      aim = CLOCK.timer ? goal : rest, // the snow clears as soon as it stops
      have = paint?.have() ?? 0,
      go = (a, b) => (Math.abs(b - a) < 0.004 ? b : a + (b - a) * k),
      tint = !PAINTED || ski ? 0 : CLOCK.timer && goal.w[2] > 0.3 ? 0.6 : 1,
      runs = CLOCK.timer && !still;
    was = ms;
    now ??= { ...rest, w: [0, 0, 0], tint }; // it opens under its own sky
    now = { tint: go(now.tint, tint), clouds: go(now.clouds, aim.clouds), w: now.w.map((a, i) => go(a, aim.w[i] * have)), flakes: go(now.flakes, aim.flakes), gale: go(now.gale, aim.gale), wind: aim === rest ? now.wind : aim.wind, tick: (now.tick || 0) + (runs ? dt : 0), blown: (now.blown || 0) + (runs ? dt * 0.055 * gust(now.tick || 0, aim.wind || now.wind) : 0) };
    paint?.draw(banded(inch), now, info.lift);
    fall(now.flakes, now.wind, runs ? dt : 0);
    const there = now.tint === tint && now.gale === aim.gale && now.flakes === aim.flakes && now.clouds === aim.clouds && now.w.every((a, i) => a === aim.w[i] * have);
    if (CLOCK.timer || !there) frame = requestAnimationFrame(turn);
  };
  tinter.onclick = () => {
    tinter.setAttribute("aria-pressed", (PAINTED = !PAINTED));
    put(CLOCK.t);
  };
  const stopped = () => picks.forEach((b) => b.classList.remove("playing"));
  const choose = (b) => {
    only = b.dataset.storm === "all" ? null : +b.dataset.storm;
    picks.forEach((x) => x.setAttribute("aria-pressed", x === b));
    key();
    box.dispatchEvent(new Event("storm"));
  };
  picks.forEach(
    (b) =>
      (b.onclick = () => {
        const same = b.getAttribute("aria-pressed") === "true",
          going = !!CLOCK.timer;
        stopClock();
        stopped();
        if (same && going) return;
        if (!same) choose(b);
        const [a, z] = edge();
        /* playing all of them starts just before the first snow, not in the dry days ahead of it */
        const first = only == null ? Math.max(a, L[0].T[0] - 5 * HOUR) : a;
        if (!same || CLOCK.t >= z - HOUR || CLOCK.t < first) setClock(first, "part");
        playClock(5, z, () => (stopped(), put(CLOCK.t)));
      }),
  );
  CLOCK.subs.push(put);
  redraws(() => put(CLOCK.t));
  wireTimeline(5);
  /* on a page with several pictures the storm picked stays picked */
  const kept = picks.find((b) => b.dataset.storm === PICKED);
  const picked = () => picks.find((b) => b.getAttribute("aria-pressed") === "true"),
    first = kept || picks[Math.max(0, L.findIndex((w) => w.in >= Math.max(...L.map((x) => x.in)) / 2))]; // open on the next storm, past any that is small beside a later one: its range is our own. Both together have none of ours, so they show only the most likely amounts
  box.querySelector(".playit").onclick = () => picked().click(); // the big Play goes on with whatever is picked
  peakLive(box, P, {
    stop: () => {
      if (CLOCK.timer) stopClock();
      stopped();
      if (only == null) choose(picks[L.reduce((a, w, i) => (w.in > L[a].in ? i : a), 0)]); // the live map shows one storm of ours at a time: the bigger one
      setClock(edge()[1], "part");
    },
    /* the storm picked, or the one the map says it shows */
    ask: (id) => {
      const w = id === undefined ? L[only ?? 0] : L.find((x) => x.first === id);
      if (!w) return { storm: "none", words: "A model's snow, not our forecast" };
      return { storm: w.first, words: `${w.likely ? `${g(w.likely[0])}–${g(w.likely[1])}` : g(w.in)}" at ${P.stake || "the stake"}, ${nameOf(w)}` };
    },
  });
  box.where = {
    hold: () => {
      if (CLOCK.timer) stopClock();
      stopped();
      setClock(edge()[1], "part");
    },
    sky: (d) => ((ski = d), put(CLOCK.t)),
    redraw,
    room: roomFor(box),
  };
  choose(first);
  setClock(edge()[1], "start");
  drawn(box, P, drawing, (d) => {
    paint = d;
    put(CLOCK.t);
    d?.more(() => put(CLOCK.t));
  });
}
function leave(turning) {
  for (const f of UNDO.splice(0)) f();
  window.WHERE?.left(turning === true);
  WAS = "";
  PICKED = null;
}
const ALL = Object.values(PEAKS).map((x) => x.pics.map(([pic]) => pic));
return { pics: ALL.flat(), buttons: ALL.filter((x) => x.length > 1).flat(), top, arrive, leave }; // pics and buttons: what live.js saves on a phone
})();
