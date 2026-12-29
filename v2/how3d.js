/* The story of how a map is made, on #how-maps: the Diving Board at Alta from the raw laser returns to the finished map, in one 3D scene that every card moves on.
   All of it is real data: the returns in the order the plane measured them, our bare ground and snow, the live map's own rock faces, both tree lists, the summer photo (make/howscan/ builds the file).
   Some cards lay a picture of the live map over the scene, drawn from the same camera (howmap.js). Nothing is tied to scrolling: a card opened by hand, or "Play it all", moves the scene; a drag turns it. No WebGL 2, or no signal: the card's still picture stays. */
"use strict";
const HOW3D = (() => {
  const AT = "assets/how3d/";
  /* ---- the file ---- */
  async function read() {
    const r = await fetch(AT + "diving.bin");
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
      G = H.g * H.g,
      index = (len) => {
        const o = new Uint32Array(len);
        for (let i = 0, hi = 0; i < len; i++) {
          o[i] = hi - (raw[p + i] | (raw[p + len + i] << 8) | (raw[p + 2 * len + i] << 16));
          if (o[i] >= hi) hi = o[i] + 1;
        }
        p += 3 * len;
        return o;
      },
      T = H.old + H.now + H.far;
    return { ...H, x: wide(H.n), y: wide(H.n), z: wide(H.n), t: wide(H.n), h: thin(H.n), k: thin(H.n), gb: wide(G), gs: wide(G), mb: thin(G), ms: thin(G), rx: wide(H.rv), ry: wide(H.rv), rz: wide(H.rv), rt: thin(H.rv), ri: index(H.rf * 3), tx: wide(T), ty: wide(T), th: thin(T), tk: thin(T), w: wide(H.wide[0] * H.wide[1]) };
  }

  /* ---- a little matrix work: column first, as WebGL wants. The scene's x runs east, y north, z up, in meters from the middle of the box ---- */
  const mul = (a, b) => {
    const o = new Float32Array(16);
    for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
    return o;
  };
  const RAD = Math.PI / 180,
    WIDE = 1680 / 1080; // the shape of the live map's pictures
  function camera(c, aspect) {
    const a = c.yaw * RAD,
      p = c.pitch * RAD,
      f = [Math.sin(a) * Math.cos(p), Math.cos(a) * Math.cos(p), Math.sin(p)],
      s = [Math.cos(a), -Math.sin(a), 0],
      u = [s[1] * f[2] - s[2] * f[1], s[2] * f[0] - s[0] * f[2], s[0] * f[1] - s[1] * f[0]],
      e = [c.x - f[0] * c.d, c.y - f[1] * c.d, c.z - f[2] * c.d],
      dot = (v) => -(v[0] * e[0] + v[1] * e[1] + v[2] * e[2]),
      view = [s[0], u[0], -f[0], 0, s[1], u[1], -f[1], 0, s[2], u[2], -f[2], 0, dot(s), dot(u), -dot(f), 1],
      fov = 2 * Math.atan(Math.tan((c.fov * RAD) / 2) * (aspect > WIDE ? 1 + (WIDE / aspect - 1) * c.same : aspect < 1 ? 1 + (1 / Math.max(aspect, 0.6) - 1) * (1 - c.same) : 1)), // a narrow frame looks wider up and down, so the sides stay in; "same" keeps to what a picture of the live map shows in this frame
      q = 1 / Math.tan(fov / 2),
      near = 0.5,
      far = 9000;
    return { m: mul([q / aspect, 0, 0, 0, 0, q, 0, 0, 0, 0, -(far + near) / (far - near), -1, 0, 0, (-2 * far * near) / (far - near), 0], view), eye: e, q };
  }

  const FOG = "vec3 haze(vec3 c,float d,float w){return mix(c,vec3(.44,.52,.61),w*(1.-exp(-max(d-300.,0.)*.00042)));}",
    SH = {
      ground: [
        `#version 300 es
layout(location=0) in vec2 p;layout(location=1) in vec2 h;layout(location=2) in vec2 k;uniform mat4 m;uniform vec3 eye;uniform vec2 mix2;uniform float rock;out vec2 uv;out float d;
void main(){float z=dot(h,mix2)-1.3*rock*dot(k,mix2);uv=vec2(p.x/200.+.5,.5-p.y/200.);vec3 q=vec3(p,z);d=distance(q,eye);gl_Position=m*vec4(q,1.);}`,
        `#version 300 es
precision highp float;in vec2 uv;in float d;uniform sampler2D bare,drop,photo,snow;uniform vec4 tex;uniform float a,fog;out vec4 o;${FOG}
void main(){vec3 c=texture(bare,uv).rgb*tex.x+texture(drop,uv).rgb*tex.y+texture(photo,uv).rgb*tex.z+texture(snow,uv).rgb*tex.w;o=vec4(haze(c,d,fog),1.)*a;}`,
      ],
      rock: [
        `#version 300 es
layout(location=0) in vec3 p;layout(location=1) in vec3 n;layout(location=2) in float t;uniform mat4 m;uniform vec3 eye;out vec3 N;out float T,d;void main(){N=n;T=t;d=distance(p,eye);gl_Position=m*vec4(p,1.);}`,
        `#version 300 es
precision highp float;in vec3 N;in float T,d;uniform float a,fog,cold;out vec4 o;${FOG}
void main(){vec3 n=normalize(N);float l=.26+.80*max(dot(n,normalize(vec3(-.62,.42,.66))),0.)+.12*n.z;vec3 c=mix(vec3(.66,.53,.42),vec3(.50,.48,.47),cold)*l*(.62+.55*T);o=vec4(haze(c,d,fog),1.)*a;}`,
      ],
      wide: [
        `#version 300 es
layout(location=0) in vec3 p;layout(location=1) in vec2 t;uniform mat4 m;uniform vec3 eye;out vec2 uv;out float d;out vec2 w;void main(){uv=t;w=p.xy;d=distance(p,eye);gl_Position=m*vec4(p,1.);}`,
        `#version 300 es
precision highp float;in vec2 uv,w;in float d;uniform sampler2D pic;uniform float a;out vec4 o;${FOG}void main(){if(max(abs(w.x),abs(w.y))<98.)discard;o=vec4(haze(texture(pic,uv).rgb,d,1.),1.)*a;}`,
      ],
      dots: [
        `#version 300 es
layout(location=0) in vec3 p;layout(location=1) in float t;layout(location=2) in float h;layout(location=3) in float k;
uniform mat4 m;uniform vec3 eye;uniform float now,q,size,kind,veg,off,min,only,gnd,both,near;out vec4 c;out float fresh;
void main(){int f=int(k+.5);bool gr=(f&1)==1,many=(f&2)==2,lift=(f&4)==4,extra=(f&8)==8;vec3 a=p;float s=fract(t*913.7);
if(!gr)a.z+=off*(30.+90.*s)*off;gl_Position=m*vec4(a,1.);float d=distance(a,eye);gl_PointSize=clamp(size*q/d,min,22.);
float e=clamp((p.z-15.)/170.,0.,1.);vec3 up=mix(mix(vec3(.44,.22,.17),vec3(.86,.47,.27),smoothstep(0.,.5,e)),vec3(1.,.90,.72),smoothstep(.5,1.,e));
vec3 cl=gr?vec3(.80,.65,.53):lift?vec3(1.,.50,.26):many?vec3(.34,.72,.48):vec3(.52,.76,.42);
float li=gr?.40+.75*clamp(h/100.,0.,1.):lift?1.:.55+.5*clamp(h/18.,0.,1.);c=vec4(mix(up*(gr?.55+.6*clamp(h/100.,0.,1.):1.1),cl*li,kind),gr?gnd:lift?max(veg,only)*(1.-off):veg*(1.-off));
if(lift&&only>.0){c.rgb=mix(c.rgb,vec3(1.,.62,.30),only);gl_PointSize=max(gl_PointSize,mix(1.,4.5,only)*min);}
fresh=1.-smoothstep(0.,.012,now-t);if(t>now||d<near||(extra&&max(only,both)<.5))gl_Position=vec4(9.,9.,9.,1.);if(fresh>0.)gl_PointSize*=1.+fresh;}`,
        `#version 300 es
precision mediump float;in vec4 c;in float fresh;uniform float a;out vec4 o;void main(){vec2 v=gl_PointCoord-.5;if(dot(v,v)>.25)discard;float s=c.a*a;if(s<.02)discard;o=vec4(mix(c.rgb,vec3(1.,.97,.88),fresh*.85),1.)*s;}`,
      ],
      tree: [
        `#version 300 es
layout(location=0) in vec3 v;layout(location=1) in vec4 t;layout(location=2) in float k;uniform mat4 m;uniform vec3 eye;uniform float grow,snowy,hot,gone,pins;out vec3 c;out float d;
void main(){float s=fract(t.x*.137+t.y*.291),g=clamp(grow*1.6-s*.6,0.,1.);g=g*g*(3.-2.*g);if(k>.5)g*=1.-gone;float r=mix(max(.7,t.w*.15),.55,pins);vec3 p=vec3(t.xy+v.xy*r*g,t.z+v.z*t.w*g);d=distance(p,eye);
float l=.60+.40*dot(normalize(vec3(v.xy+vec2(.001),.35)),normalize(vec3(-.55,.35,.6)));vec3 q=mix(vec3(.13,.27,.18)*(.8+.5*v.z),mix(vec3(.09,.15,.14),vec3(.50,.57,.62),clamp(fract(v.z*3.7+s)*.55+v.z*.12,0.,1.)),snowy);c=mix(q*l*(.75+.5*s),vec3(.62,1.,.42),pins);if(k>.5)c=mix(c,vec3(1.,.44,.20)*(.75+.35*l),hot);gl_Position=g<.01?vec4(9.,9.,9.,1.):m*vec4(p,1.);}`,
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
    /* the square: 200 m on a side, its middle at 0, 0, a height every half meter */
    const g = D.g,
      HALF = 100,
      Zb = (v) => v / 200,
      hill = new Float32Array(g * g * 6);
    for (let j = 0, i = 0; j < g; j++) for (let k = 0; k < g; k++, i++) hill.set([k / 2 - HALF, HALF - j / 2, Zb(D.gb[i]), Zb(D.gs[i]), D.mb[i] / 255, D.ms[i] / 255], i * 6);
    const gi = sheet(g, g),
      ground = vao(() => {
        buf(hill);
        attr(0, 2, gl.FLOAT, false, 24, 0);
        attr(1, 2, gl.FLOAT, false, 24, 8);
        attr(2, 2, gl.FLOAT, false, 24, 16);
        buf(gi, gl.ELEMENT_ARRAY_BUFFER);
      });
    const height = (x, y, A = D.gs) => {
      const a = Math.min(g - 1.001, Math.max(0, (x + HALF) * 2)),
        b = Math.min(g - 1.001, Math.max(0, (HALF - y) * 2)),
        i = a | 0,
        j = b | 0,
        q = (m, n) => Zb(A[(j + n) * g + i + m]);
      return (q(0, 0) * (1 - a + i) + q(1, 0) * (a - i)) * (1 - b + j) + (q(0, 1) * (1 - a + i) + q(1, 1) * (a - i)) * (b - j);
    };
    /* from the map's own meters (x east, y south of its corner) to the scene's */
    const S = (x, y) => [x - D.box[0] - HALF, HALF - (y - D.box[2])];
    const [ww, wh, ws, wx, wy] = D.wide,
      far = new Float32Array(ww * wh * 5);
    for (let j = 0, i = 0; j < wh; j++)
      for (let k = 0; k < ww; k++, i++) {
        const [x, y] = S(wx + k * ws, wy + j * ws);
        far.set([x, y, D.w[i] / 10 - D.zb, k / (ww - 1), j / (wh - 1)], i * 5);
      }
    const wi = sheet(ww, wh),
      wide = vao(() => {
        buf(far);
        attr(0, 3, gl.FLOAT, false, 20, 0);
        attr(1, 2, gl.FLOAT, false, 20, 12);
        buf(wi, gl.ELEMENT_ARRAY_BUFFER);
      });
    const wideAt = (x, y) => D.w[Math.min(wh - 1, Math.max(0, Math.round((HALF - y + D.box[2] - wy) / ws))) * ww + Math.min(ww - 1, Math.max(0, Math.round((x + HALF + D.box[0] - wx) / ws)))] / 10 - D.zb;
    /* the rock's own faces, smooth from corner to corner */
    const rp = new Float32Array(D.rv * 7);
    for (let i = 0; i < D.rv; i++) rp.set([D.rx[i] / 200 - HALF, HALF - D.ry[i] / 200, D.rz[i] / 200, 0, 0, 0, D.rt[i] / 255], i * 7);
    for (let f = 0; f < D.ri.length; f += 3) {
      const [a, b, c] = [D.ri[f] * 7, D.ri[f + 1] * 7, D.ri[f + 2] * 7],
        u = [0, 1, 2].map((q) => rp[b + q] - rp[a + q]),
        v = [0, 1, 2].map((q) => rp[c + q] - rp[a + q]),
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
      for (const q of [a, b, c]) for (let r = 0; r < 3; r++) rp[q + 3 + r] += n[r];
    }
    let turned = 0;
    for (let i = 0; i < D.rv; i++) turned += rp[i * 7 + 5];
    if (turned < 0) for (let i = 0; i < D.rv; i++) for (let r = 3; r < 6; r++) rp[i * 7 + r] *= -1; // the faces are listed the other way round: up is up
    const rock = vao(() => {
      buf(rp);
      attr(0, 3, gl.FLOAT, false, 28, 0);
      attr(1, 3, gl.FLOAT, false, 28, 12);
      attr(2, 1, gl.FLOAT, false, 28, 24);
      buf(D.ri, gl.ELEMENT_ARRAY_BUFFER);
    });
    /* the returns, and how the ground faces the light there, so the bare dots show its shape */
    const lit = (x, y) => {
      const a = height(x + 0.7, y, D.gb) - height(x - 0.7, y, D.gb),
        b = height(x, y + 0.7, D.gb) - height(x, y - 0.7, D.gb);
      return Math.max(0.1, Math.min(1, (-a * 0.5 + b * 0.34 + 0.75) / Math.hypot(1, a / 1.4, b / 1.4)));
    };
    const pt = new Float32Array(D.n * 6);
    for (let i = 0; i < D.n; i++) {
      const x = D.x[i] / 200 - HALF,
        y = HALF - D.y[i] / 200,
        k = D.k[i];
      pt.set([x, y, D.z[i] / 200, D.t[i] / 65535, k & 1 ? 100 * lit(x, y) : D.h[i] / 6, k], i * 6);
    }
    const dots = vao(() => {
      buf(pt);
      attr(0, 3, gl.FLOAT, false, 24, 0);
      attr(1, 1, gl.FLOAT, false, 24, 12);
      attr(2, 1, gl.FLOAT, false, 24, 16);
      attr(3, 1, gl.FLOAT, false, 24, 20);
    });
    /* trees: four skirts of branches, drawn once for each. The list we had on December 24, the one on the map now, and now's beyond the square */
    const cone = [],
      N = 7;
    for (const [z0, z1, r] of [[0.04, 0.46, 1], [0.27, 0.66, 0.78], [0.5, 0.84, 0.54], [0.7, 1, 0.33]])
      for (let i = 0; i < N; i++) {
        const a = (i / N) * 2 * Math.PI + z0 * 5,
          b = ((i + 1) / N) * 2 * Math.PI + z0 * 5;
        cone.push(Math.cos(a) * r, Math.sin(a) * r, z0, Math.cos(b) * r, Math.sin(b) * r, z0, 0, 0, z1);
      }
    const cones = cone.length / 3,
      cb = buf(new Float32Array(cone)),
      wood = (from, n) => {
        const tr = new Float32Array(n * 5);
        for (let i = 0; i < n; i++) {
          const q = from + i,
            [x, y] = S(D.tx[q] / 10, D.ty[q] / 10);
          tr.set([x, y, Math.abs(x) < HALF && Math.abs(y) < HALF ? height(x, y, D.gb) - 0.2 : wideAt(x, y) - 1, D.th[q] / 5, D.tk[q]], i * 5);
        }
        return {
          n,
          v: vao(() => {
            gl.bindBuffer(gl.ARRAY_BUFFER, cb);
            attr(0, 3, gl.FLOAT, false, 12, 0);
            buf(tr);
            attr(1, 4, gl.FLOAT, false, 20, 0, 1);
            attr(2, 1, gl.FLOAT, false, 20, 16, 1);
          }),
        };
      },
      woods = { old: wood(0, D.old), trees: wood(D.old, D.now), wide: wood(D.old + D.now, D.far) };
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
    const top = (x, y) => (Math.abs(x) < HALF - 1 && Math.abs(y) < HALF - 1 ? height(x, y) : wideAt(x, y)),
      Z = (z) => z - D.zb,
      on = (P, up) => P.map(([x, y]) => [...S(x, y), height(...S(x, y), D.gb) + up]),
      /* Supreme from the free map's line, laid on the snow, as we had it until December 26. It is where the lift runs since 2025; `ropes` is the lift in the 2018 and 2023 scans */
      was = ribbon(on(Array.from({ length: 41 }, (_, i) => [5800 + i * 5, 1979 + (6 + i * 5) * 0.4917]), 1.2), 3),
      ropes = D.rope.map((R) => ribbon(R.map(([x, y, z]) => [...S(x, y), Z(z)]), 1.3)),
      posts = [7, 9, 11].map((i) => {
        const [a, b] = D.rope.map((R) => R[i]),
          [x, y] = S((a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
        return ribbon([[x, y, height(x, y, D.gb)], [x, y, Z(a[2])]], 2.4);
      }),
      arms = [7, 9, 11].map((i) => ribbon(D.rope.map((R) => [...S(R[i][0], R[i][1]), Z(R[i][2])]), 2));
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
    const ready = Promise.all(["bare", "drop", "photo", "snow", "wide"].map((n) => picture(n, `diving-${n}.webp`)));

    let now = null, // the state drawn
      from = null,
      to = null,
      t0 = 0,
      long = 0,
      asked = 0,
      gone = false,
      turn = { yaw: 0, pitch: 0 };
    const flat = (s) => ({ x: 0, y: 0, z: 125, d: 150, yaw: 139, pitch: -10, fov: 38, same: 0, reveal: 1, dots: 0, kind: 0, veg: 1, gnd: 1, off: 0, size: 0.3, min: 1.1, only: 0, both: 0, near: 0, hb: 0, hs: 1, a: 1, rock: 0, cold: 0, bare: 0, drop: 0, photo: 0, snow: 0, old: 0, hot: 0, gone: 0, trees: 0, pins: 0, snowy: 0, wide: 0, was: 0, ropes: 0, ...s });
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
        ["bare", "drop", "photo", "snow"].forEach((n, i) => (gl.activeTexture(gl.TEXTURE0 + i), gl.bindTexture(gl.TEXTURE_2D, tex[n] || null), gl.uniform1i(u[n], i)));
        gl.activeTexture(gl.TEXTURE0);
        gl.uniform2f(u.mix2, s.hb, s.hs);
        gl.uniform4f(u.tex, s.bare, s.drop, s.photo, s.snow);
        gl.uniform1f(u.rock, s.rock);
        gl.uniform1f(u.a, s.a);
        gl.uniform1f(u.fog, s.wide);
        gl.bindVertexArray(ground);
        gl.enable(gl.POLYGON_OFFSET_FILL);
        gl.polygonOffset(1, 2);
        gl.drawElements(gl.TRIANGLES, gi.length, gl.UNSIGNED_INT, 0);
        gl.disable(gl.POLYGON_OFFSET_FILL);
      }
      if (s.rock > 0.01) {
        const u = use("rock");
        gl.uniform1f(u.a, Math.min(1, s.rock * 1.5));
        gl.uniform1f(u.fog, s.wide);
        gl.uniform1f(u.cold, s.cold);
        gl.bindVertexArray(rock);
        gl.drawElements(gl.TRIANGLES, D.ri.length, gl.UNSIGNED_INT, 0);
      }
      for (const n of ["old", "trees", "wide"]) {
        const grow = n === "wide" ? s.wide * s.trees : s[n];
        if (grow < 0.01) continue;
        const u = use("tree");
        gl.uniform1f(u.grow, grow);
        gl.uniform1f(u.snowy, s.snowy);
        gl.uniform1f(u.hot, s.hot);
        gl.uniform1f(u.gone, s.gone);
        gl.uniform1f(u.pins, s.pins);
        gl.uniform1f(u.fog, s.wide);
        gl.bindVertexArray(woods[n].v);
        gl.drawArraysInstanced(gl.TRIANGLES, 0, cones, woods[n].n);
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
        gl.uniform1f(u.both, s.both);
        gl.uniform1f(u.near, s.near);
        gl.uniform1f(u.gnd, s.gnd);
        gl.uniform1f(u.a, s.dots);
        gl.bindVertexArray(dots);
        gl.drawArrays(gl.POINTS, 0, D.n);
      }
      for (const [a, c, list] of [[s.was, [0.86, 0.13, 0.15], [was]], [s.ropes, [1, 0.72, 0.42], [...ropes, ...posts, ...arms]]]) {
        if (a < 0.01) continue;
        const u = use("line");
        gl.uniform2f(u.px, (2 * R) / W, (2 * R) / H);
        gl.uniform4f(u.c, ...c, a);
        for (const L of list) gl.bindVertexArray(L.v), gl.drawElements(gl.TRIANGLES, L.n, gl.UNSIGNED_SHORT, 0);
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
