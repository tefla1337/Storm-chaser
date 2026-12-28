/* Measure a drop: two clicks on the map, read off the surface as it is drawn, 3D rock included (stage.py adds the line to the ground's shader that gives a dot's place instead of its color).
   From the Jackson test copy of "Make desktop maps look more real" (Dec 26 2026), for all mountains. A phone, or a browser that can't read such a picture, gets the ground's height instead. */
MEASURE = (() => {
  let A = null, B = null, rt = null;
  const sv = document.createElementNS("http://www.w3.org/2000/svg", "svg"), S = { on: 0 };
  Object.assign(sv.style, { position: "absolute", inset: 0, width: "100%", height: "100%", pointerEvents: "none", zIndex: 2 });
  box.append(sv);
  function probe(px, py) {
    const low = () => { const h = hit(px, py); return h ? [h[0], hAt(...h), h[1]] : null; };
    if (PHONE || !R3.capabilities.isWebGL2 || !R3.getContext().getExtension("EXT_color_buffer_float")) return low();
    rt ??= new THREE.WebGLRenderTarget(1, 1, { type: THREE.FloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    const hid = [], old = R3.getRenderTarget(), w = box.clientWidth, h = box.clientHeight, ca = R3.getClearAlpha(), was = LU.lk.value.w, b = new Float32Array(4);
    scene.traverse((o) => { if (o !== scene && o.visible && (o.isPoints || o.isInstancedMesh || o.renderOrder == -9 || o.userData.cab)) { hid.push(o); o.visible = false; } });
    try {
      LU.lk.value.w = 2;
      cam.setViewOffset(w, h, px - 0.5, py - 0.5, 1, 1);
      R3.setRenderTarget(rt);
      R3.setClearAlpha(0);
      R3.clear();
      RAW(scene, cam);
      R3.readRenderTargetPixels(rt, 0, 0, 1, 1, b);
    } finally {
      cam.clearViewOffset();
      cam.updateProjectionMatrix();
      LU.lk.value.w = was;
      R3.setClearAlpha(ca);
      R3.setRenderTarget(old);
      hid.forEach((o) => (o.visible = true));
    }
    return b[3] > 0.5 ? [b[0], b[1], b[2]] : low();
  }
  /* steepness of the snow over about 25 feet round a spot, and the way it falls */
  const lean = (x, z, r) => { const a = (hAt(x + r, z) - hAt(x - r, z)) / 2 / r, b = (hAt(x, z + r) - hAt(x, z - r)) / 2 / r, g = Math.hypot(a, b); return [(Math.atan(g) * 180) / Math.PI, -a / (g || 1), -b / (g || 1)]; };
  function calc(a, b) {
    const [T, L] = a[1] >= b[1] ? [a, b] : [b, a], dx = L[0] - T[0], dz = L[2] - T[2], h = Math.hypot(dx, dz), v = T[1] - L[1],
      u = h > 0.7 ? [dx / h, dz / h] : lean(L[0], L[2], 4).slice(1),
      e = Math.max(4, h * 0.35), side = [];
    for (let i = 0; i <= 120; i++) { const k = -e + ((h + 2 * e + 4) * i) / 120; side.push([k * FT, hAt(T[0] + u[0] * k, T[2] + u[1] * k) * FT]); }
    return { drop: v * FT, out: h * FT, straight: Math.hypot(v, h) * FT, angle: (Math.atan2(v, Math.max(h, 0.01)) * 180) / Math.PI, landing: lean(L[0] + u[0] * 5, L[2] + u[1] * 5, 3)[0], top: T[1] * FT, foot: L[1] * FT, side };
  }
  const pj = (p) => { const v = new THREE.Vector3(...p).project(cam); return v.z < 1 ? [((v.x + 1) * box.clientWidth) / 2, ((1 - v.y) * box.clientHeight) / 2] : null; };
  S.draw = () => {
    if (!S.on || !A) return sv.childElementCount && (sv.innerHTML = "");
    const a = pj(A), b = B && pj(B);
    sv.innerHTML = (a && b ? `<path d="M${a}L${b}" stroke="#111" stroke-width="5"/><path d="M${a}L${b}" stroke="#ffd400" stroke-width="2.5"/>` : "") + [a, b].map((p) => (p ? `<circle cx="${p[0]}" cy="${p[1]}" r="6" fill="#ffd400" stroke="#111" stroke-width="2"/>` : "")).join("");
  };
  S.set = (v) => { S.on = +v; A = B = null; box.style.cursor = v ? "crosshair" : ""; S.draw(); };
  S.tap = (p) => {
    const q = probe(...p);
    if (!q) return;
    if (!A || B) [A, B] = [q, null];
    else B = q;
    S.draw();
    parent.postMessage({ stage: { measure: B ? calc(A, B) : { one: 1 } } }, "*");
  };
  return S;
})();
