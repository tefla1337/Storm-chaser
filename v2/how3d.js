/* The story of how a map is made, on #how-maps: Copper's Sierra from the raw laser returns to a jump on the live map, in one 3D scene that every card moves on.
   All of it is real data: the returns in the order the plane measured them, the national 10 m heights, our bare ground and snow, our trees, the summer photo (make/howscan/ builds the file).
   Nothing is tied to scrolling: a card opened by hand, or "Play it all", moves the scene; a drag turns it. No WebGL 2, or no signal: the card's still picture stays. */
"use strict";
const HOW3D = (() => {
  const AT = "assets/how3d/";
  /* ---- the file ---- */
  async function read() {
    const r = await fetch(AT + "sierra.bin");
    if (!r.ok) throw Error("scene " + r.status);
    const b = new Uint8Array(await r.arrayBuffer()),
      raw = b[0] === 0x1f ? new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()) : b; // a server may have unpacked it already
    const n = raw[0] | (raw[1] << 8) | (raw[2] << 16),
      H = JSON.parse(new TextDecoder().decode(raw.subarray(4, 4 + n)));
    let p = 4 + n;
    const wide = (len) => {
        const o = new Uint16Array(len);
        for (let i = 0, v = 0; i < len; i++) o[i] = v = (v + (raw[p + i] | (raw[p + len + i] << 8))) & 65535;
        p += 2 * len;
        return o;
      },
      thin = (len) => {
        const o = new Uint8Array(len);
        for (let i = 0, v = 0; i < len; i++) o[i] = v = (v + raw[p + i]) & 255;
        p += len;
        return o;
      },
      G = H.g * H.g;
    return { ...H, x: wide(H.n), y: wide(H.n), z: wide(H.n), t: wide(H.n), h: thin(H.n), k: thin(H.n), g10: wide(G), gb: wide(G), gs: wide(G), tx: wide(H.trees), ty: wide(H.trees), th: thin(H.trees), w: wide(H.wide[0] * H.wide[1]) };
  }

  /* ---- a little matrix work: column first, as WebGL wants. The scene's x runs east, y north, z up, in meters from the middle of the box ---- */
  const mul = (a, b) => {
    const o = new Float32Array(16);
    for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
    return o;
  };
  const RAD = Math.PI / 180;
  function camera(c, aspect) {
    const a = c.yaw * RAD,
      p = c.pitch * RAD,
      f = [Math.sin(a) * Math.cos(p), Math.cos(a) * Math.cos(p), Math.sin(p)],
      s = [Math.cos(a), -Math.sin(a), 0],
      u = [s[1] * f[2] - s[2] * f[1], s[2] * f[0] - s[0] * f[2], s[0] * f[1] - s[1] * f[0]],
      e = [c.x - f[0] * c.d, c.y - f[1] * c.d, c.z - f[2] * c.d],
      dot = (v) => -(v[0] * e[0] + v[1] * e[1] + v[2] * e[2]),
      view = [s[0], u[0], -f[0], 0, s[1], u[1], -f[1], 0, s[2], u[2], -f[2], 0, dot(s), dot(u), -dot(f), 1],
      fov = aspect < 1 ? 2 * Math.atan(Math.tan((c.fov * RAD) / 2) / Math.max(aspect, 0.6)) : c.fov * RAD, // a narrow frame looks wider up and down, so the sides stay in
      q = 1 / Math.tan(fov / 2),
      near = 0.6,
      far = 9000;
    return { m: mul([q / aspect, 0, 0, 0, 0, q, 0, 0, 0, 0, -(far + near) / (far - near), -1, 0, 0, (-2 * far * near) / (far - near), 0], view), eye: e, q };
  }

  const FOG = "vec3 haze(vec3 c,float d,float w){return mix(c,vec3(.44,.52,.61),w*(1.-exp(-max(d-300.,0.)*.00042)));}",
    SH = {
      ground: [
        `#version 300 es
layout(location=0) in vec2 p;layout(location=1) in vec3 h;uniform mat4 m;uniform vec3 mix3,eye;out vec2 uv;out float d;out vec2 w;
void main(){float z=dot(h,mix3);w=p;uv=vec2(p.x/640.+.5,.5-p.y/640.);vec3 q=vec3(p,z);d=distance(q,eye);gl_Position=m*vec4(q,1.);}`,
        `#version 300 es
precision highp float;in vec2 uv,w;in float d;uniform sampler2D bare,photo,snow;uniform vec3 tex;uniform float a,grid,fog;out vec4 o;${FOG}
void main(){vec3 c=texture(bare,uv).rgb*tex.x+texture(photo,uv).rgb*tex.y+texture(snow,uv).rgb*tex.z;
if(grid>.0){vec2 g=abs(fract(w/10.-.5)-.5)/fwidth(w/10.);float l=1.-min(min(g.x,g.y),1.);c=mix(c,mix(vec3(.30,.19,.13),vec3(1.,.66,.47),l*.75),grid);}
o=vec4(haze(c,d,fog),1.)*a;}`,
      ],
      wide: [
        `#version 300 es
layout(location=0) in vec3 p;layout(location=1) in vec2 t;uniform mat4 m;uniform vec3 eye;out vec2 uv;out float d;out vec2 w;void main(){uv=t;w=p.xy;d=distance(p,eye);gl_Position=m*vec4(p,1.);}`,
        `#version 300 es
precision highp float;in vec2 uv,w;in float d;uniform sampler2D pic;uniform float a;out vec4 o;${FOG}void main(){if(max(abs(w.x),abs(w.y))<316.)discard;o=vec4(haze(texture(pic,uv).rgb,d,1.),1.)*a;}`,
      ],
      dots: [
        `#version 300 es
layout(location=0) in vec3 p;layout(location=1) in float t;layout(location=2) in float h;layout(location=3) in float k;
uniform mat4 m;uniform vec3 eye;uniform float now,q,size,kind,veg,off,min,only;out vec4 c;out float fresh;
void main(){int f=int(k+.5);bool gr=(f&1)==1,many=(f&2)==2,bush=(f&16)==16,extra=(f&32)==32;vec3 a=p;float s=fract(t*913.7);
if(!gr)a.z+=off*(60.+160.*s)*off;gl_Position=m*vec4(a,1.);float d=distance(a,eye);gl_PointSize=clamp(size*q/d,min,26.);
float e=clamp((p.z-35.)/215.,0.,1.);vec3 up=mix(mix(vec3(.44,.22,.17),vec3(.86,.47,.27),smoothstep(0.,.5,e)),vec3(1.,.90,.72),smoothstep(.5,1.,e));
vec3 cl=gr?vec3(.78,.62,.50):many?vec3(.36,.76,.50):h>12.?vec3(.55,.86,.46):vec3(.40,.66,.86);
float li=gr?.42+.75*clamp(h/100.,0.,1.):.62+.45*clamp(h/18.,0.,1.);c=vec4(mix(up*(gr?li:1.12),cl*li,kind),gr?1.:veg*(1.-off));if(bush&&only>.0){c=vec4(1.,.62,.30,1.);gl_PointSize=max(gl_PointSize,mix(3.,11.,only));}else if(only>.0)c.a*=mix(1.,gr?.8:0.,only);
fresh=1.-smoothstep(0.,.012,now-t);if(t>now||(extra&&only<.5))gl_Position=vec4(9.,9.,9.,1.);if(fresh>0.)gl_PointSize*=1.+fresh;}`,
        `#version 300 es
precision mediump float;in vec4 c;in float fresh;uniform float a;out vec4 o;void main(){vec2 v=gl_PointCoord-.5;if(dot(v,v)>.25)discard;float s=c.a*a;if(s<.02)discard;o=vec4(mix(c.rgb,vec3(1.,.97,.88),fresh*.85),1.)*s;}`,
      ],
      tree: [
        `#version 300 es
layout(location=0) in vec3 v;layout(location=1) in vec4 t;uniform mat4 m;uniform vec3 eye;uniform float grow,snowy;out vec3 c;out float d;
void main(){float s=fract(t.x*.0137+t.y*.0291),g=clamp(grow*1.6-s*.6,0.,1.);g=g*g*(3.-2.*g);float r=max(.9,t.w*.17);vec3 p=vec3(t.xy+v.xy*r*g,t.z+v.z*t.w*g);d=distance(p,eye);
float l=.62+.38*dot(normalize(vec3(v.xy+vec2(.001),.35)),normalize(vec3(.5,-.45,.6)));c=mix(vec3(.13,.27,.19),mix(vec3(.10,.17,.16),vec3(.52,.60,.66),clamp(v.z*.35+.05,0.,1.)),snowy)*l*(.75+.5*s);gl_Position=g<.01?vec4(9.,9.,9.,1.):m*vec4(p,1.);}`,
        `#version 300 es
precision highp float;in vec3 c;in float d;uniform float fog;out vec4 o;${FOG}void main(){o=vec4(haze(c,d,fog),1.);}`,
      ],
      line: [
        `#version 300 es
layout(location=0) in vec3 p;uniform mat4 m;uniform vec2 px;layout(location=1) in vec4 e;out vec4 none;
void main(){vec4 a=m*vec4(p,1.),b=m*vec4(p+e.xyz*.5,1.);vec2 n=b.xy/max(b.w,.01)-a.xy/max(a.w,.01);n=normalize(n/px+vec2(1e-5));none=vec4(0.);a.xy+=vec2(-n.y,n.x)*px*e.w*a.w;a.z-=.0006*a.w;gl_Position=a;}`,
        `#version 300 es
precision mediump float;uniform vec4 c;out vec4 o;void main(){o=vec4(c.rgb,1.)*c.a;}`,
      ],
    };

  /* one scene on one canvas */
  function scene(canvas, D, tell) {
    const gl = canvas.getContext("webgl2", { antialias: true, premultipliedAlpha: true, powerPreference: "high-performance" });
    if (!gl) return null;
    const prog = Object.fromEntries(
      Object.entries(SH).map(([n, S]) => {
        const p = gl.createProgram();
        S.forEach((src, i) => {
          const s = gl.createShader(i ? gl.FRAGMENT_SHADER : gl.VERTEX_SHADER);
          gl.shaderSource(s, src);
          gl.compileShader(s);
          gl.attachShader(p, s);
          if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) throw Error(n + ": " + gl.getShaderInfoLog(s));
        });
        gl.linkProgram(p);
        const u = {};
        for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) {
          const a = gl.getActiveUniform(p, i);
          u[a.name] = gl.getUniformLocation(p, a.name);
        }
        return [n, { p, u }];
      })
    );
    const buf = (data, kind = gl.ARRAY_BUFFER) => {
        const b = gl.createBuffer();
        gl.bindBuffer(kind, b);
        gl.bufferData(kind, data, gl.STATIC_DRAW);
        return b;
      },
      attr = (i, n, type, norm, step, at, each = 0) => (gl.enableVertexAttribArray(i), gl.vertexAttribPointer(i, n, type, norm, step, at), gl.vertexAttribDivisor(i, each)),
      vao = (f) => {
        const v = gl.createVertexArray();
        gl.bindVertexArray(v);
        f();
        gl.bindVertexArray(null);
        return v;
      },
      sheet = (W, H, skip) => {
        const I = new Uint32Array((W - 1) * (H - 1) * 6);
        let n = 0;
        for (let j = 0; j < H - 1; j++)
          for (let i = 0; i < W - 1; i++) {
            const a = j * W + i;
            if (skip && (skip(a) || skip(a + 1) || skip(a + W) || skip(a + W + 1))) continue;
            I.set([a, a + W, a + 1, a + 1, a + W, a + W + 1], n);
            n += 6;
          }
        return I.subarray(0, n);
      };
    /* the box: 640 m on a side, its middle at 0, 0 */
    const g = D.g,
      Zb = (v) => v / 50,
      hill = new Float32Array(g * g * 5);
    for (let j = 0, i = 0; j < g; j++) for (let k = 0; k < g; k++, i++) hill.set([k * 2 - 320, 320 - j * 2, Zb(D.g10[i]), Zb(D.gb[i]), Zb(D.gs[i])], i * 5);
    const gi = sheet(g, g),
      ground = vao(() => {
        buf(hill);
        attr(0, 2, gl.FLOAT, false, 20, 0);
        attr(1, 3, gl.FLOAT, false, 20, 8);
        buf(gi, gl.ELEMENT_ARRAY_BUFFER);
      });
    const height = (x, y, A = D.gs) => {
      const a = Math.min(g - 1.001, Math.max(0, (x + 320) / 2)),
        b = Math.min(g - 1.001, Math.max(0, (320 - y) / 2)),
        i = a | 0,
        j = b | 0,
        q = (m, n) => A[(j + n) * g + i + m] / 50;
      return (q(0, 0) * (1 - a + i) + q(1, 0) * (a - i)) * (1 - b + j) + (q(0, 1) * (1 - a + i) + q(1, 1) * (a - i)) * (b - j);
    };
    /* from the map's own meters (x east, y south of its corner) to the scene's */
    const S = (x, y) => [x - D.box[0] - 320, 320 - (y - D.box[2])];
    const [ww, wh, ws] = D.wide,
      far = new Float32Array(ww * wh * 5);
    for (let j = 0, i = 0; j < wh; j++)
      for (let k = 0; k < ww; k++, i++) {
        const [x, y] = S(k * ws, j * ws);
        far.set([x, y, D.w[i] / 10 - D.zb, (k * ws) / 4660, (j * ws) / 5850], i * 5);
      }
    const wi = sheet(ww, wh, (a) => D.w[a] < 1000),
      wide = vao(() => {
        buf(far);
        attr(0, 3, gl.FLOAT, false, 20, 0);
        attr(1, 2, gl.FLOAT, false, 20, 12);
        buf(wi, gl.ELEMENT_ARRAY_BUFFER);
      });
    const wideAt = (x, y) => D.w[Math.min(wh - 1, Math.max(0, Math.round((320 - y + D.box[2]) / ws))) * ww + Math.min(ww - 1, Math.max(0, Math.round((x + 320 + D.box[0]) / ws)))] / 10 - D.zb;
    /* the returns; the bush's own are marked */
    /* how the ground faces the light there, so the bare dots show its shape */
    const lit = (x, y) => {
      const a = (height(x + 2, y, D.gb) - height(x - 2, y, D.gb)) / 4,
        b = (height(x, y + 2, D.gb) - height(x, y - 2, D.gb)) / 4;
      return Math.max(0.12, Math.min(1, (a * 0.75 - b * 0.35 + 0.72) / Math.hypot(1, a, b)));
    };
    const hits = [],
      pt = new Float32Array(D.n * 6),
      [bx, by] = S(1326.6, 3794);
    for (let i = 0; i < D.n; i++) {
      const x = D.x[i] / 100 - 320,
        y = 320 - D.y[i] / 100;
      let k = D.k[i];
      const far = Math.hypot(x - bx, y - by);
      if (!(k & 1) && far < 2 && D.h[i] > 4) (k |= 16), hits.push([x, y, D.z[i] / 100]);
      else if (far < 46 && ((i * 0.618034) % 1) > 0.37) k |= 32; // round the bush the file holds every return; from afar as many are drawn there as elsewhere
      pt.set([x, y, D.z[i] / 100, D.t[i] / 65535, D.h[i] / 10 + (k & 1 ? 100 * lit(x, y) : 0), k], i * 6);
    }
    const dots = vao(() => {
      buf(pt);
      attr(0, 3, gl.FLOAT, false, 24, 0);
      attr(1, 1, gl.FLOAT, false, 24, 12);
      attr(2, 1, gl.FLOAT, false, 24, 16);
      attr(3, 1, gl.FLOAT, false, 24, 20);
    });
    /* trees: one low cone, drawn once for each */
    const cone = [],
      N = 7;
    for (let i = 0; i < N; i++) {
      const a = (i / N) * 2 * Math.PI,
        b = ((i + 1) / N) * 2 * Math.PI;
      cone.push(Math.cos(a), Math.sin(a), 0.06, Math.cos(b), Math.sin(b), 0.06, 0, 0, 1);
    }
    const tr = new Float32Array(D.trees * 4);
    for (let i = 0; i < D.trees; i++) {
      const [x, y] = S(D.tx[i] / 10, D.ty[i] / 10);
      tr.set([x, y, i < D.near ? height(x, y, D.gb) - 0.2 : wideAt(x, y) - 1, D.th[i] / 5], i * 4);
    }
    const wood = vao(() => {
      buf(new Float32Array(cone));
      attr(0, 3, gl.FLOAT, false, 12, 0);
      buf(tr);
      attr(1, 4, gl.FLOAT, false, 16, 0, 1);
    });
    /* lines as thin ribbons: every point twice, to either side */
    const ribbon = (P, w) => {
      const o = [],
        I = [];
      P.forEach((p, i) => {
        const a = P[Math.max(0, i - 1)],
          b = P[Math.min(P.length - 1, i + 1)],
          l = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) || 1,
          d = [(b[0] - a[0]) / l, (b[1] - a[1]) / l, (b[2] - a[2]) / l];
        o.push(...p, ...d, w, ...p, ...d, -w);
        if (i) I.push(2 * i - 2, 2 * i - 1, 2 * i, 2 * i - 1, 2 * i + 1, 2 * i);
      });
      const n = I.length;
      return { n, v: vao(() => (buf(new Float32Array(o)), attr(0, 3, gl.FLOAT, false, 28, 0), attr(1, 4, gl.FLOAT, false, 28, 12), buf(new Uint16Array(I), gl.ELEMENT_ARRAY_BUFFER))) };
    };
    const TW = [[1205, 3931], [1228, 3902], [1259, 3864], [1307, 3806], [1391, 3700], [1476, 3592], [1530, 3524], [1605, 3431], [1665, 3355], [1718, 3289]],
      inBox = (x, y) => Math.abs(x) < 319 && Math.abs(y) < 319,
      top = (x, y) => (inBox(x, y) ? height(x, y) : wideAt(x, y)),
      cable = ribbon([[1193, 3943], ...TW, [1744, 3254]].map(([x, y]) => S(x, y)).map(([x, y]) => [x, y, top(x, y) + 9]), 1.6),
      stems = hits.map(([x, y, z]) => ribbon([[x, y, height(x, y, D.gb)], [x, y, z]], 0.8)),
      posts = TW.map(([x, y]) => S(x, y)).map(([x, y]) => ribbon([[x, y, top(x, y) - 1], [x, y, top(x, y) + 9.5]], 2));
    const tex = {},
      picture = (name, file) =>
        new Promise((ok) => {
          const im = new Image();
          im.onload = () => {
            const t = (tex[name] = gl.createTexture());
            gl.bindTexture(gl.TEXTURE_2D, t);
            gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
            gl.generateMipmap(gl.TEXTURE_2D);
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
            const ext = gl.getExtension("EXT_texture_filter_anisotropic");
            if (ext) gl.texParameterf(gl.TEXTURE_2D, ext.TEXTURE_MAX_ANISOTROPY_EXT, 4);
            want();
            ok();
          };
          im.onerror = ok;
          im.src = AT + file;
        });
    const ready = Promise.all([picture("bare", "sierra-bare.webp"), picture("photo", "sierra-photo.webp"), picture("snow", "sierra-snow.webp"), picture("wide", "sierra-wide.webp")]);

    let now = null, // the state drawn
      from = null,
      to = null,
      t0 = 0,
      long = 0,
      asked = 0,
      gone = false,
      turn = { yaw: 0, pitch: 0 };
    const flat = (s) => ({ x: 0, y: 0, z: 130, d: 900, yaw: 30, pitch: -28, fov: 42, reveal: 1, dots: 0, kind: 0, veg: 1, off: 0, size: 1.5, min: 1.2, only: 0, h10: 0, hb: 0, hs: 1, a: 1, grid: 0, bare: 0, photo: 0, snow: 1, trees: 0, snowy: 1, wide: 0, lift: 0, ...s });
    const ease = (k) => (k < 0.5 ? 4 * k * k * k : 1 - (-2 * k + 2) ** 3 / 2);
    function want() {
      if (!asked && !gone) asked = requestAnimationFrame(frame);
    }
    function frame(ms) {
      asked = 0;
      if (gone || !canvas.isConnected) return void (gone = true);
      if (to) {
        const k = long ? Math.min(1, (ms - t0) / long) : 1,
          e = ease(Math.min(1, long ? (ms - t0) / Math.min(long, 2600) : 1)); // the camera is there in 2.6 s; what the card shows may take longer
        for (const n in to) now[n] = n === "reveal" ? from[n] + (to[n] - from[n]) * k : from[n] + (to[n] - from[n]) * e;
        if (k < 1) want();
        else to = null;
      }
      draw();
      tell?.(now, api);
    }
    function draw() {
      const R = Math.min(devicePixelRatio || 1, 2),
        W = Math.round(canvas.clientWidth * R),
        H = Math.round(canvas.clientHeight * R);
      if (!W || !H || !now || gl.isContextLost()) return;
      if (canvas.width !== W || canvas.height !== H) (canvas.width = W), (canvas.height = H);
      const s = now,
        C = camera({ ...s, yaw: s.yaw + turn.yaw, pitch: Math.max(-88, Math.min(s.d > 5 ? -3 : 30, s.pitch + turn.pitch)) }, W / H);
      api.cam = C;
      api.size = [W / R, H / R];
      gl.viewport(0, 0, W, H);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST);
      gl.disable(gl.CULL_FACE);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      const use = (n) => {
        const { p, u } = prog[n];
        gl.useProgram(p);
        gl.uniformMatrix4fv(u.m, false, C.m);
        if (u.eye) gl.uniform3fv(u.eye, C.eye);
        return u;
      };
      if (s.wide > 0.01 && tex.wide) {
        const u = use("wide");
        gl.bindTexture(gl.TEXTURE_2D, tex.wide);
        gl.uniform1f(u.a, s.wide);
        gl.bindVertexArray(wide);
        gl.drawElements(gl.TRIANGLES, wi.length, gl.UNSIGNED_INT, 0);
      }
      if (s.a > 0.01) {
        const u = use("ground");
        ["bare", "photo", "snow"].forEach((n, i) => (gl.activeTexture(gl.TEXTURE0 + i), gl.bindTexture(gl.TEXTURE_2D, tex[n] || null), gl.uniform1i(u[n], i)));
        gl.activeTexture(gl.TEXTURE0);
        gl.uniform3f(u.mix3, s.h10, s.hb, s.hs);
        gl.uniform3f(u.tex, s.bare, s.photo, s.snow);
        gl.uniform1f(u.a, s.a);
        gl.uniform1f(u.grid, s.grid);
        gl.uniform1f(u.fog, s.wide);
        gl.bindVertexArray(ground);
        gl.enable(gl.POLYGON_OFFSET_FILL);
        gl.polygonOffset(1.5, 3);
        gl.drawElements(gl.TRIANGLES, gi.length, gl.UNSIGNED_INT, 0);
        gl.disable(gl.POLYGON_OFFSET_FILL);
      }
      if (s.trees > 0.01) {
        const u = use("tree");
        gl.uniform1f(u.grow, s.trees);
        gl.uniform1f(u.snowy, s.snowy);
        gl.uniform1f(u.fog, s.wide);
        gl.bindVertexArray(wood);
        gl.drawArraysInstanced(gl.TRIANGLES, 0, N * 3, s.wide > 0.01 ? D.trees : D.near);
      }
      if (s.dots > 0.01) {
        const u = use("dots");
        gl.uniform1f(u.now, s.reveal * 1.02);
        gl.uniform1f(u.q, (C.q * H) / 2);
        gl.uniform1f(u.size, s.size);
        gl.uniform1f(u.min, s.min * R);
        gl.uniform1f(u.kind, s.kind);
        gl.uniform1f(u.veg, s.veg);
        gl.uniform1f(u.off, s.off);
        gl.uniform1f(u.only, s.only);
        gl.uniform1f(u.a, s.dots);
        gl.bindVertexArray(dots);
        gl.drawArrays(gl.POINTS, 0, D.n);
      }
      if (s.lift > 0.01) {
        const u = use("line");
        gl.uniform2f(u.px, (2 * R) / W, (2 * R) / H);
        gl.uniform4f(u.c, 0.85, 0.16, 0.16, s.lift);
        for (const L of [cable, ...posts]) gl.bindVertexArray(L.v), gl.drawElements(gl.TRIANGLES, L.n, gl.UNSIGNED_SHORT, 0);
      }
      if (s.only > 0.01) {
        const u = use("line");
        gl.uniform2f(u.px, (2 * R) / W, (2 * R) / H);
        gl.uniform4f(u.c, 1, 0.66, 0.47, s.only * 0.75);
        for (const L of stems) gl.bindVertexArray(L.v), gl.drawElements(gl.TRIANGLES, L.n, gl.UNSIGNED_SHORT, 0);
      }
      gl.bindVertexArray(null);
    }
    canvas.addEventListener("webglcontextlost", (e) => (e.preventDefault(), (gone = true), tell?.(null, api)));
    /* a drag turns it; up and down on a touch screen still scrolls the page */
    let held = null;
    canvas.addEventListener("pointerdown", (e) => ((held = [e.clientX, e.clientY, turn.yaw, turn.pitch]), canvas.setPointerCapture(e.pointerId)));
    canvas.addEventListener("pointermove", (e) => {
      if (!held) return;
      const k = now?.d > 5 ? 1 : -0.4;
      turn = { yaw: held[2] + (e.clientX - held[0]) * 0.25 * k, pitch: e.pointerType === "mouse" ? held[3] - (e.clientY - held[1]) * 0.18 * k : held[3] };
      want();
    });
    for (const n of ["pointerup", "pointercancel"]) canvas.addEventListener(n, () => (held = null));
    new ResizeObserver(want).observe(canvas);
    const api = {
      ready,
      hits,
      S,
      top,
      height,
      /* go to a state in so many ms; "start" sets some values at once first */
      go(state, ms = 2200, start) {
        const next = flat(state);
        if (!now) now = { ...next, ...start };
        from = { ...now, ...start };
        from.yaw += turn.yaw; // go on from where a drag left it
        from.pitch += turn.pitch;
        while (from.yaw - next.yaw > 180) from.yaw -= 360;
        while (from.yaw - next.yaw < -180) from.yaw += 360;
        turn = { yaw: 0, pitch: 0 };
        to = next;
        now = { ...from };
        t0 = performance.now();
        long = ms;
        want();
      },
      /* where a point of the scene is on the canvas, or null behind the camera */
      at([x, y, z]) {
        const m = api.cam.m,
          w = m[3] * x + m[7] * y + m[11] * z + m[15];
        if (w < 0.5) return null;
        return [((m[0] * x + m[4] * y + m[8] * z + m[12]) / w + 1) * 0.5 * api.size[0], (1 - (m[1] * x + m[5] * y + m[9] * z + m[13]) / w) * 0.5 * api.size[1], w];
      },
      busy: () => !!to,
      stop: () => (gone = true),
      D,
    };
    return api;
  }
  return { read, scene };
})();
