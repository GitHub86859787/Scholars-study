(async function () {
  const T = THREE, S = DATA.scene, b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer, cv = document.getElementById('c');
  const R = new T.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: !!window.TEST }); R.outputEncoding = T.LinearEncoding; R.setClearColor(0x000000);
  const tex = (src, o = {}) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); t.encoding = T.LinearEncoding; t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); t.flipY = false; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = src; });
  const sc = new T.Scene(), [at, rug, fl] = await Promise.all([tex(DATA.atlas), tex(DATA.rug), tex(DATA.floor)]);
  // 数据是 Z 朝上，换成 Y 朝上
  const q = new Uint16Array(b64(DATA.pos)), uv = new Uint16Array(b64(DATA.uv)), ix = new Uint32Array(b64(DATA.idx)), n = q.length / 3, P = new Float32Array(q.length), U = new Float32Array(uv.length), lo = DATA.lo, hi = DATA.hi;
  for (let i = 0; i < n; i++) { const p = [0, 1, 2].map(k => lo[k] + q[i * 3 + k] / 65535 * (hi[k] - lo[k])); P[i * 3] = p[0]; P[i * 3 + 1] = p[2]; P[i * 3 + 2] = -p[1]; U[i * 2] = uv[i * 2] / 65535; U[i * 2 + 1] = uv[i * 2 + 1] / 65535; }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('uv', new T.BufferAttribute(U, 2)); g.setIndex(new T.BufferAttribute(ix, 1));
  sc.add(new T.Mesh(g, new T.MeshBasicMaterial({ map: at, side: T.DoubleSide })));
  const flat = ([x0, x1, y0, y1], z, m) => { const f = new T.BufferGeometry(); f.setAttribute('position', new T.BufferAttribute(new Float32Array([x0, z, -y1, x1, z, -y1, x1, z, -y0, x0, z, -y0]), 3)); f.setAttribute('uv', new T.BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2)); f.setIndex([0, 3, 1, 1, 3, 2]); const o = new T.Mesh(f, m); sc.add(o); return o; };
  flat(S.floor, 0, new T.MeshBasicMaterial({ map: fl, side: T.DoubleSide, depthWrite: true })).renderOrder = -2; const r = flat(S.rug, .012, new T.MeshBasicMaterial({ map: rug, transparent: true, side: T.DoubleSide, depthWrite: false })); r.renderOrder = -1;
  sc.children[0].renderOrder = 1;
  // ---- 镜头：绕着看的点转 ----
  const c = S.cam, home = (() => { const C = [c.C[0], c.C[2], -c.C[1]], f = [0, -Math.sin(c.pitch), -Math.cos(c.pitch)], d = (C[1] - .6) / Math.sin(c.pitch); return { t: [C[0], .6, C[2] + f[2] * d], d, az: 0, el: c.pitch }; })();
  const FOCUS = { all: { ...home, t: [.42, .5, home.t[2] + .05], box: [4.75, 3.3] }, desk: { t: [0, .85, 0], d: 5, az: .5, el: .6, box: [2.3, 1.7] }, chair: { t: [-.45, .55, .85], d: 5, az: 1.25, el: .72, box: [1.35, 1.5] }, lamp: { t: [-.55, 1.05, -.42], d: 5, az: -.6, el: .3, box: [.6, .65] }, globe: { t: [1.98, .75, .55], d: 5, az: .9, el: .35, box: [1.05, 1.6] } };
  const cam = new T.PerspectiveCamera(30, 1, .05, 60), s = { ...FOCUS.all, z: 1 }; let goal = null, vaz = 0, vel = 0, need = true, idle = 0;
  const FOV = 2 * Math.atan(836 / c.f) * .62;
  function fit(o) { const a = innerWidth / innerHeight, k = Math.tan(FOV / 2) * 2; return Math.max(o.box[1] / k, o.box[0] / (k * a)); }
  function place() { const d = fit(s) * s.z, ce = Math.cos(s.el); cam.fov = FOV * 180 / Math.PI; cam.aspect = innerWidth / innerHeight; cam.position.set(s.t[0] + d * ce * Math.sin(s.az), s.t[1] + d * Math.sin(s.el), s.t[2] + d * ce * Math.cos(s.az)); cam.lookAt(...s.t); cam.updateProjectionMatrix(); }
  function size() { R.setPixelRatio(Math.min(devicePixelRatio || 1, 2.5)); R.setSize(innerWidth, innerHeight, false); need = true; } addEventListener('resize', size); size();
  function go(k) { const g = FOCUS[k]; let az = g.az; while (az - s.az > Math.PI) az -= 2 * Math.PI; while (az - s.az < -Math.PI) az += 2 * Math.PI; goal = { a: { ...s, t: [...s.t], box: [...s.box] }, b: { ...g, az, z: 1 }, t0: performance.now() }; vaz = vel = 0; document.querySelectorAll('nav button').forEach(b => b.classList.toggle('on', b.dataset.k === k)); spin = false; }
  let spin = false; const mix = (a, b, e) => a + (b - a) * e;
  function loop(t) {
    requestAnimationFrame(loop); if (goal) { let e = Math.min(1, (t - goal.t0) / 1100); const f = Math.max(0, e); e = f < .5 ? 4 * f ** 3 : 1 - (-2 * f + 2) ** 3 / 2; const { a, b } = goal; for (const k of ['az', 'el', 'z']) s[k] = mix(a[k], b[k], e); s.t = a.t.map((v, i) => mix(v, b.t[i], e)); s.box = a.box.map((v, i) => mix(v, b.box[i], e)); if (f >= 1) goal = null; need = true; }
    if (!P_.size && Math.abs(vaz) + Math.abs(vel) > 1e-4) { turn(vaz, vel); vaz *= .94; vel *= .94; } if (spin) { s.az += .0045; need = true; }
    if (need) { place(); R.render(sc, cam); need = false; }
  }
  const turn = (a, e) => { s.az += a; s.el = Math.max(.06, Math.min(1.45, s.el + e)); need = true; }, P_ = new Map(); let d0, z0, m0;
  const two = () => { const [a, b] = [...P_.values()]; return [Math.hypot(a.x - b.x, a.y - b.y), (a.x + b.x) / 2, (a.y + b.y) / 2]; };
  cv.addEventListener('pointerdown', e => { try { cv.setPointerCapture(e.pointerId); } catch (x) { } P_.set(e.pointerId, { x: e.clientX, y: e.clientY }); goal = null; spin = false; vaz = vel = 0; document.getElementById('hint').classList.add('off'); if (P_.size === 2) { const q = two(); d0 = q[0]; z0 = s.z; m0 = q; } });
  cv.addEventListener('pointermove', e => { const p = P_.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; if (P_.size === 1) { vaz = -dx * .0065; vel = dy * .005; turn(vaz, vel); } else if (P_.size === 2) { const q = two(); s.z = Math.max(.22, Math.min(1.7, z0 * d0 / Math.max(20, q[0]))); pan(q[1] - m0[1], q[2] - m0[2]); m0 = q; need = true; } });
  const pan = (dx, dy) => { const k = 2 * Math.tan(FOV / 2) * fit(s) * s.z / innerHeight, ca = Math.cos(s.az), sa = Math.sin(s.az), up = dy * k; s.t = [s.t[0] - dx * k * ca - up * sa * Math.sin(s.el), Math.max(0, Math.min(1.6, s.t[1] + up * Math.cos(s.el))), s.t[2] + dx * k * sa - up * ca * Math.sin(s.el)]; s.t[0] = Math.max(-2, Math.min(2.6, s.t[0])); s.t[2] = Math.max(-2, Math.min(2, s.t[2])); };
  const up = e => P_.delete(e.pointerId); cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('wheel', e => { e.preventDefault(); s.z = Math.max(.22, Math.min(1.7, s.z * Math.exp(e.deltaY * .001))); goal = null; need = true; }, { passive: false });
  document.querySelectorAll('nav button').forEach(b => b.onclick = () => { if (b.dataset.k === 'spin') { spin = !spin; goal = null; } else go(b.dataset.k); });
  window.V = { s, go, FOCUS, draw() { goal = null; place(); R.render(sc, cam); }, home, cam, R, sc,
    exact(w, h) { const o = new T.PerspectiveCamera(), n = .05, k = n / c.f; o.position.set(c.C[0], c.C[2], -c.C[1]); o.rotation.x = -c.pitch; o.updateMatrixWorld(); const x0 = 0, x1 = 941, y0 = 1000, y1 = 1600; o.projectionMatrix.makePerspective((x0 - c.px) * k, (x1 - c.px) * k, (c.py - y0) * k, (c.py - y1) * k, n, 60); o.projectionMatrixInverse.copy(o.projectionMatrix).invert(); R.setPixelRatio(1); R.setSize(w, h, false); R.render(sc, o); } };
  document.getElementById('load').remove(); requestAnimationFrame(loop);
})().catch(e => { document.getElementById('load').textContent = '没能打开：' + e.message; });
