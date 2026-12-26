/* Crisp colour steps for rain and snow, drawn on the graphics card: smooth edges at any size, and fast enough to move. */
"use strict";
const SHADER = `#version 300 es
precision highp float;
precision highp sampler2D;
uniform sampler2D pos, A, B, shade;
uniform float f, scale, light, lim[24];
uniform int n;
uniform vec4 col[72];
uniform ivec2 grid;
uniform int H;
out vec4 o;
/* Mitchell-Netravali: rounds the grid's corners off without spreading the edges, as a plain blur would. */
vec4 near(float t) {
  vec4 x = vec4(1. + t, t, 1. - t, 2. - t), y = x * x, z = y * x;
  vec4 mid = (7. * z - 12. * y + 16. / 3.) / 6., far = (-7. / 3. * z + 12. * y - 20. * x + 32. / 3.) / 6.;
  return vec4(far.x, mid.y, mid.z, far.w);
}
vec3 read(sampler2D s, vec2 p) {
  ivec2 i = ivec2(floor(p));
  vec4 a = near(p.x - float(i.x)), b = near(p.y - float(i.y));
  vec3 t = vec3(0);
  for (int y = 0; y < 4; y++)
    for (int x = 0; x < 4; x++)
      t += a[x] * b[y] * texelFetch(s, clamp(i + ivec2(x - 1, y - 1), ivec2(0), grid - 1), 0).rgb;
  return t;
}
/* 0 or 1, but for the one pixel an edge runs through */
float past(float v, float edge) {
  return clamp((v - edge) / max(fwidth(v), 1e-5) + .5, 0., 1.);
}
void main() {
  ivec2 px = ivec2(int(gl_FragCoord.x), H - 1 - int(gl_FragCoord.y));
  vec2 p = texelFetch(pos, px, 0).rg;
  vec3 q = read(A, p);
  if (f > 0.) q = mix(q, read(B, p), f);
  float v = q.r * scale, snow = past(q.g, .5), ice = past(q.b, .5);
  vec4 c[3];
  for (int k = 0; k < 3; k++) {
    c[k] = vec4(col[k * 24].rgb, 0);
    for (int i = 0; i < n; i++) c[k] = mix(c[k], col[k * 24 + i], past(v, lim[i]));
  }
  vec4 r = mix(mix(c[0], c[1], snow), c[2], ice);
  if (p.x < -.5 || p.y < -.5 || p.x > float(grid.x) - .5 || p.y > float(grid.y) - .5) r.a = 0.;
  r.rgb = clamp(r.rgb * (1. + light * (texelFetch(shade, px, 0).r * 255. / 128. - 1.)), 0., 1.);
  o = vec4(r.rgb * r.a, r.a);
}`;
let gpu = null;
function startGpu() {
  const canvas = document.createElement("canvas"),
    gl = canvas.getContext("webgl2", { alpha: true, antialias: false });
  if (!gl) throw Error("this map needs WebGL 2");
  const prog = gl.createProgram();
  for (const [kind, text] of [
    [gl.VERTEX_SHADER, "#version 300 es\nvoid main() { gl_Position = vec4(gl_VertexID == 1 ? 3 : -1, gl_VertexID == 2 ? 3 : -1, 0, 1); }"],
    [gl.FRAGMENT_SHADER, SHADER],
  ]) {
    const s = gl.createShader(kind);
    gl.shaderSource(s, text);
    gl.compileShader(s);
    gl.attachShader(prog, s);
  }
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(prog) || "the colours couldn't be drawn");
  gl.useProgram(prog);
  gl.bindVertexArray(gl.createVertexArray());
  const at = {},
    held = {};
  for (const [i, name] of ["pos", "A", "B", "shade"].entries()) {
    held[name] = { tex: gl.createTexture() };
    gl.activeTexture(gl.TEXTURE0 + i);
    gl.bindTexture(gl.TEXTURE_2D, held[name].tex);
    for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST);
    for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE);
    gl.uniform1i(gl.getUniformLocation(prog, name), i);
    held[name].unit = gl.TEXTURE0 + i;
  }
  for (const name of ["f", "scale", "light", "lim", "n", "col", "grid", "H"]) at[name] = gl.getUniformLocation(prog, name);
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  canvas.addEventListener("webglcontextlost", () => (gpu = null));
  return { canvas, gl, at, held };
}
/* A W x H canvas with the colours on it, good until the next call.
   pos: each pixel's place in the grid {gx, gy}. a, b: the field, as {v, nx, ny} (one number a point) or a picture (red the number, green
   snow, blue ice), and how far (f) from a to b. scale: what a picture's red of 1 stands for. steps: [[lowest value, ...one colour a kind]],
   kinds in the order rain, snow, ice; a colour is a hex, or [hex, strength]. shade: the ground's light, a canvas of the same size. */
function bands({ W, H, pos, a, b = a, f = 0, scale = 1, steps, shade, light = 0.8 }) {
  gpu ||= startGpu();
  const { canvas, gl, at, held } = gpu;
  if (canvas.width !== W || canvas.height !== H) Object.assign(canvas, { width: W, height: H });
  gl.viewport(0, 0, W, H);
  const put = (name, what, load) => {
    if (held[name].what === what) return;
    held[name].what = what;
    gl.activeTexture(held[name].unit);
    load();
  };
  put("pos", pos, () => {
    const p = new Float32Array(2 * W * H);
    for (let i = 0; i < W * H; i++) {
      p[2 * i] = pos.gx[i];
      p[2 * i + 1] = pos.gy[i];
    }
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG32F, W, H, 0, gl.RG, gl.FLOAT, p);
  });
  put("shade", shade, () => gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, shade));
  for (const [name, z] of [
    ["A", a],
    ["B", b],
  ])
    put(name, z, () =>
      z.v
        ? gl.texImage2D(gl.TEXTURE_2D, 0, gl.R32F, z.nx, z.ny, 0, gl.RED, gl.FLOAT, z.v)
        : gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, z),
    );
  const kinds = steps[0].length - 1,
    lim = new Float32Array(24),
    col = new Float32Array(72 * 4);
  steps.forEach(([v, ...c], i) => {
    lim[i] = v;
    for (let k = 0; k < 3; k++) {
      const [hex, strength] = [c[Math.min(k, kinds - 1)]].flat();
      col.set([...rgb(hex).map((x) => x / 255), strength ?? 1], 4 * (24 * k + i));
    }
  });
  gl.uniform1f(at.f, f);
  gl.uniform1f(at.scale, scale);
  gl.uniform1f(at.light, light);
  gl.uniform1fv(at.lim, lim);
  gl.uniform1i(at.n, steps.length);
  gl.uniform4fv(at.col, col);
  gl.uniform2i(at.grid, a.nx || a.width, a.ny || a.height);
  gl.uniform1i(at.H, H);
  gl.clearColor(0, 0, 0, 0);
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
  return canvas;
}
