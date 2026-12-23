// 藏品室：真正的立体模型（tools/desk 生成），贴的是按原图重画、补过细节的画。
// 正对时每一点都落在原图的位置上；转开以后是真实透视。
// 加载失败时退回 room3d.js 里的旧版藏品室。
(function () {
  const T = THREE, old = window.Room3D, NAME = 'gallery', CFG = window.ROOM3D_CONFIG[NAME];
  if (!T || !old) return;
  let hooks = {}, host, R, cv, G = null, loading = null, on = false, broken = false, paused = false;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, e) => a + (b - a) * e, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
  // 点到哪件东西，就走到哪个位置
  const PLACE = { flag: 'table', microscope: 'table', bottles: 'table', diorama_oxygen: 'tanks', diorama_cambrian: 'tanks', diorama_dinosaur: 'tanks', diorama_agriculture: 'tanks', shell: 'cabinet', knife_coin: 'cabinet', copper_coin: 'cabinet', gold_coin: 'cabinet', paper_money: 'cabinet', warfare: 'war', mona_lisa: 'art', cave_painting: 'art', flying_machine: 'flying', crown: 'corner', telescope: 'corner', thinker: 'corner' };
  const zone = (x, y) => x > 215 && x < 600 && y > 260 && y < 690 ? 'table' : x >= 600 && x < 1186 && y > 300 && y < 690 ? 'tanks' : x >= 1186 && x < 1625 && y > 300 && y < 460 ? 'cabinet' : x >= 1186 && x < 1625 && y >= 460 && y < 690 ? 'war' : x >= 1625 && y > 340 ? 'corner' : null;

  const VERT = 'attribute vec2 home; attribute float hd; uniform float k; uniform vec4 hs; varying vec2 v; varying vec2 hv; void main(){ v = uv; hv = home; vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.); vec2 h = (home - hs.xy) * hs.zw; p.xy = mix(p.xy, h * p.w, k); float d = max(.3, mix(p.w, hd, k)); p.z = (projectionMatrix[3][2] / d - projectionMatrix[2][2]) * p.w; gl_Position = p; }';
  async function build() {
    const get = async (f, k) => { const r = await fetch('room/' + f); if (!r.ok) throw new Error(f + ' ' + r.status); return r[k](); };
    const small = matchMedia('(pointer: coarse)').matches ? '_m' : '', img = async t => { const b = await get('gallery3d_' + t + small + '.webp', 'blob'); try { return await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); } catch (e) { return new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = URL.createObjectURL(b); }); } };
    const [J, bin, a, b] = await Promise.all([get('gallery3d.json', 'json'), get('gallery3d.bin', 'arrayBuffer'), img('room'), img('item')]), S = J.scene;
    cv = document.createElement('canvas'); cv.id = 'gallery3d'; host.prepend(cv);
    R = new T.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' }); R.outputEncoding = T.LinearEncoding; R.setClearColor(0x000000);
    if (Math.max(a.height, b.height) > R.capabilities.maxTextureSize) throw new Error('贴图超过这台设备的上限');
    const tx = i => { const t = new T.Texture(i); t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); t.flipY = false; t.premultiplyAlpha = false; t.needsUpdate = true; return t; }, ts = { room: tx(a), item: tx(b) };
    const U = { k: { value: 1 }, hs: { value: new T.Vector4() } }, sc = new T.Scene(), groups = [], all = [];
    const un = (o, n, lo, hi, m) => { const q = new Uint16Array(bin, o, n * m), r = new Float32Array(n * m); for (let i = 0; i < r.length; i++) r[i] = lo[i % m] + q[i] / 65535 * (hi[i % m] - lo[i % m]); return r; };
    for (const M of J.mesh) {
      const p = un(M.pos, M.n, M.lo, M.hi, 3); for (let i = 0; i < p.length; i += 3) { const y = p[i + 1]; p[i + 1] = p[i + 2]; p[i + 2] = -y; }
      const at = { position: new T.BufferAttribute(p, 3), uv: new T.BufferAttribute(un(M.uv, M.n, [0, 0], [1, 1], 2), 2), home: new T.BufferAttribute(un(M.hm, M.n, M.hlo, M.hhi, 2), 2), hd: new T.BufferAttribute(new Float32Array(bin, M.hd, M.n), 1) };
      for (const n in M.idx) {
        const g = new T.BufferGeometry(); for (const k in at) g.setAttribute(k, at[k]); g.setIndex(new T.BufferAttribute(new Uint32Array(bin, M.idx[n][1], M.idx[n][0]), 1));
        const w = S.walls[n], un = { map: { value: ts[M.tex] }, k: U.k, hs: U.hs }, side = w ? T.FrontSide : T.DoubleSide;
        const m = new T.ShaderMaterial({ side, uniforms: un, vertexShader: VERT, fragmentShader: 'uniform sampler2D map; varying vec2 v; void main(){ vec4 c = texture2D(map, v); if (c.a < .5) discard; gl_FragColor = vec4(pow(c.rgb, vec3(' + S.gam.toFixed(3) + ')), 1.); }' });
        // 点选用：把“这一点在原图的哪里”画出来（各 12 位）
        const id = new T.ShaderMaterial({ side, uniforms: un, vertexShader: VERT, blending: T.NoBlending, fragmentShader: 'uniform sampler2D map; varying vec2 v; varying vec2 hv; void main(){ if (texture2D(map, v).a < .5) discard; vec2 p = floor(clamp(hv + 700., 0., 4095.)); gl_FragColor = vec4(255., floor(p.x / 16.), mod(p.x, 16.) * 16. + floor(p.y / 256.), mod(p.y, 256.)) / 255.; }' });
        const o = new T.Mesh(g, m); o.frustumCulled = false; o.userData = { m, id }; sc.add(o); all.push(o); if (w) groups.push({ o, p: new T.Vector3(w.p[0], w.p[2], -w.p[1]), n: new T.Vector3(w.n[0], w.n[2], -w.n[1]) });
      }
    }
    const c = S.cam, F = {}; for (const k in S.focus) { const f = S.focus[k]; F[k] = { ...f, t: [f.t[0], f.t[2], -f.t[1]], h: 0, ctr: [0, 0], pp: [0, 0], off: [0, 0], z: 1 }; }
    G = { S, U, sc, groups, all, F, W: c.box[0], H: c.box[1], cam: new T.PerspectiveCamera(30, 1, .25, 60), home: { t: [c.t[0], c.t[2], -c.t[1]], d: c.d, az: c.az, el: c.el, f: c.f, off: [0, 0], h: 1, z: 1, pp: [c.px, c.py] }, wide: c, view: undefined, goal: null, extra: 0 };
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); G.lost = setTimeout(() => { broken = true; hooks.fail && hooks.fail(); }, 4000); });
    cv.addEventListener('webglcontextrestored', () => { clearTimeout(G.lost); need = true; });
    bind(); addEventListener('resize', () => { size(); if (G.view === undefined) G.s = home(); }); document.addEventListener('visibilitychange', () => { need = true; wake(); }); size(); G.s = home(); place(); R.compile(sc, G.cam);
  }
  const home = () => { const tall = innerWidth < innerHeight, c = G.wide; return cp({ ...G.home, box: tall ? c.boxp : c.box, ctr: tall ? c.ctrp : c.ctr }); };
  const cp = o => ({ ...o, t: [...o.t], off: [...o.off], box: [...o.box], ctr: [...o.ctr], pp: [...o.pp] });

  let vw = 1, vh = 1, need = true, raf = 0, vx = 0, vy = 0, ratio = 2.5, slow = 0, last = 0;
  function size() { vw = innerWidth; vh = innerHeight; R.setPixelRatio(Math.min(devicePixelRatio || 1, ratio)); R.setSize(vw, vh, false); need = true; wake(); }
  const fit = () => { const s = G.s; return (vw / vh > s.box[0] / s.box[1] ? vh / s.box[1] : vw / s.box[0]) / s.z; };
  function place() {
    const s = G.s, q = fit(), a = s.az, e = s.el, ce = Math.cos(e), n = .25, cam = G.cam; cam.position.set(s.t[0] + s.d * ce * Math.sin(a), s.t[1] + s.d * Math.sin(e), s.t[2] + s.d * ce * Math.cos(a)); cam.lookAt(...s.t); cam.updateMatrixWorld();
    const X = s.ctr[0] - s.pp[0] + s.off[0] / q, Y = s.ctr[1] - s.pp[1] + s.off[1] / q, k = n / s.f, hw = vw / q / 2, hh = vh / q / 2; cam.projectionMatrix.makePerspective((X - hw) * k, (X + hw) * k, (hh - Y) * k, (-hh - Y) * k, n, 60); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    const dev = Math.max(0, 1 - Math.hypot(wrap(a - G.home.az), (e - G.home.el) * 1.2) / .42); G.U.k.value = s.h * dev * dev * (3 - 2 * dev); G.U.hs.value.set(s.ctr[0] + s.off[0] / q, s.ctr[1] + s.off[1] / q, 2 * q / vw, -2 * q / vh);
    const v = new T.Vector3(); for (const g of G.groups) g.o.visible = G.U.k.value > .3 || v.copy(cam.position).sub(g.p).dot(g.n) > .55;
  }
  function loop(t) {
    raf = 0; if (!on || paused || document.hidden) return; const s = G.s, dt = t - last; last = t;
    if (G.goal) { const { a, b, t0, ok } = G.goal, f = clamp((t - t0) / 1300, 0, 1), e = f < .5 ? 4 * f ** 3 : 1 - (2 - 2 * f) ** 3 / 2; for (const k of ['az', 'el', 'h', 'z', 'd', 'f']) s[k] = mix(a[k], b[k], e); for (const k of ['t', 'off', 'box', 'ctr', 'pp']) s[k] = a[k].map((v, i) => mix(v, b[k][i], e)); need = true; if (f >= 1) { G.goal = null; ok(); } }
    if (!P.size && Math.abs(vx) + Math.abs(vy) > .05) { drag(vx, vy); vx *= .9; vy *= .9; }
    if (need) { place(); R.render(G.sc, G.cam); need = false; if (dt < 300) { slow = slow * .95 + (dt > 34 ? .05 : 0); if (slow > .6 && ratio > 1.25) { ratio *= .8; slow = 0; size(); } } }
    raf = requestAnimationFrame(loop);
  }
  function wake() { if (!raf && on && !paused) { last = performance.now(); raf = requestAnimationFrame(loop); } }

  // 全景：左右拖是沿着房间走，走到头再拖就是转身；走近以后：拖动就是绕着看
  const P = new Map();
  function drag(dx, dy) {
    const s = G.s, g = Math.min(1, .35 + .65 * s.z); need = true;
    if (G.view === undefined) {
      const most = vw > vh ? .15 : .3, q = fit(), half = vw / q / 2, lo = Math.min(half, G.W / 2), hi = Math.max(G.W - half, G.W / 2), pos = s.ctr[0] + s.off[0] / q; let x = -dx / q;
      if (G.extra && Math.sign(x) !== Math.sign(G.extra)) { const r = G.extra + x * q * .0062; if (Math.sign(r) === Math.sign(G.extra)) { G.extra = r; x = 0; } else G.extra = 0; }
      const to = clamp(pos + x, Math.min(lo, pos), Math.max(hi, pos)); s.off[0] += (to - pos) * q; G.extra = clamp(G.extra + (x - (to - pos)) * q * .0045, -most, most);
      const lean = hi - lo > 1 ? .1 * clamp((to - (lo + hi) / 2) / ((hi - lo) / 2), -1, 1) * s.z : 0; s.az = G.home.az + G.extra + lean * Math.min(1, Math.abs(to - G.wide.ctrp[0]) / 200);
    } else { const f = G.F[G.view]; s.az = clamp(s.az - dx * .005 * g, f.az - .8, f.az + .8); }
    const e0 = G.view === undefined ? G.home.el : G.F[G.view].el; s.el = clamp(s.el + dy * .004 * g * (G.view === undefined && Math.abs(dy) < Math.abs(dx) ? .25 : 1), G.view === undefined ? e0 - .1 : Math.max(-.12, e0 - .3), e0 + (G.view === undefined ? .32 : .6));
  }
  function bind() {
    let d0, z0, m0, sx, sy, moved, t0; cv.style.touchAction = 'none';
    const two = () => { const [a, b] = [...P.values()]; return [Math.hypot(a.x - b.x, a.y - b.y), (a.x + b.x) / 2, (a.y + b.y) / 2]; };
    const zoom = (z, x, y) => { const s = G.s; z = clamp(z, .14, 1.6); const r = s.z / z, ax = x - vw / 2, ay = y - vh / 2; s.off = [(s.off[0] + ax) * r - ax, (s.off[1] + ay) * r - ay]; s.z = z; const q = fit(), h = s.h > .5, mx = h ? G.W * q * .5 : vw / z * .6, my = h ? G.H * q * .5 : vh / z * .6; s.off = [clamp(s.off[0], -mx, mx), clamp(s.off[1], -my, my)]; need = true; };
    cv.addEventListener('pointerdown', e => { try { cv.setPointerCapture(e.pointerId); } catch (x) {} P.set(e.pointerId, { x: e.clientX, y: e.clientY }); vx = vy = 0; if (P.size === 1) { sx = e.clientX; sy = e.clientY; moved = false; t0 = performance.now(); } else if (P.size === 2) { m0 = two(); d0 = m0[0]; z0 = G.s.z; moved = true; } wake(); });
    cv.addEventListener('pointermove', e => {
      const p = P.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; if (G.goal) return;
      if (P.size === 1) { if (!moved && Math.hypot(p.x - sx, p.y - sy) < 8) return; moved = true; vx = clamp(vx * .5 + dx * .5, -24, 24); vy = clamp(vy * .5 + dy * .5, -24, 24); drag(dx, dy); }
      else if (P.size === 2) { const q = two(); G.s.off = [G.s.off[0] - q[1] + m0[1], G.s.off[1] - q[2] + m0[2]]; zoom(z0 * d0 / Math.max(20, q[0]), q[1], q[2]); m0 = q; }
    });
    const up = e => { if (!P.delete(e.pointerId) || P.size) return; if (!moved && e.type === 'pointerup' && !G.goal) { const h = pick(e.clientX, e.clientY); hooks.tap && hooks.tap(NAME, h, performance.now() - t0); } };
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('wheel', e => { e.preventDefault(); if (!G.goal) zoom(G.s.z * Math.exp(e.deltaY * .001), e.clientX, e.clientY); }, { passive: false });
  }
  let rt; const buf = new Uint8Array(4);
  function pick(x, y) {
    if (!rt) rt = new T.WebGLRenderTarget(1, 1, { minFilter: T.NearestFilter, magFilter: T.NearestFilter }); place(); const M = G.cam.projectionMatrix, hs = G.U.hs.value, cx = x / vw * 2 - 1, cy = 1 - y / vh * 2;
    // 把手指下那一个点放大到整张 1×1 的画布：真实透视和“原图位置”两套坐标都要跟着变
    const keep = M.clone(), h0 = hs.clone(); M.premultiply(new T.Matrix4().set(vw, 0, 0, -cx * vw, 0, vh, 0, -cy * vh, 0, 0, 1, 0, 0, 0, 0, 1)); hs.set(h0.x + cx / h0.z, h0.y + cy / h0.w, h0.z * vw, h0.w * vh);
    G.all.forEach(o => o.material = o.userData.id); R.setRenderTarget(rt); R.setClearColor(0, 0); R.clear(); R.render(G.sc, G.cam); R.readRenderTargetPixels(rt, 0, 0, 1, 1, buf); R.setRenderTarget(null); R.setClearColor(0, 1); G.all.forEach(o => o.material = o.userData.m); M.copy(keep); hs.copy(h0); need = true;
    return buf[0] ? { x: buf[1] * 16 + (buf[2] >> 4) - 700 + .5, y: (buf[2] & 15) * 256 + buf[3] - 700 + .5, px: 1 / fit() } : null;
  }
  function go(k, ms) {
    const b = k ? cp(G.F[k]) : home(); G.view = k || undefined; G.extra = 0; vx = vy = 0; G.s.az = wrap(G.s.az); if (ms === 0) { G.s = b; need = true; return Promise.resolve(); }
    if (G.goal) G.goal.ok(); return new Promise(ok => { G.goal = { a: cp(G.s), b, t0: performance.now(), ok }; need = true; wake(); });
  }
  const load = () => loading || (loading = build().catch(e => { console.warn('新藏品室没有加载成功，改用旧版', e); broken = true; if (cv) cv.remove(); return old.load(NAME); }));
  const mine = () => on && !broken;

  window.Room3D = {
    ...old, PLACE, zone,
    init(h, k) { host = h; hooks = k; old.init(h, k); },
    load(n) { return n === NAME && !broken ? load() : old.load(n); },
    async show(n) { if (n === NAME && !broken) { await load(); if (!broken) { on = true; paused = false; old.pause(true); document.body.classList.add('gallery3d'); size(); await go(null, 0); wake(); return; } } on = false; document.body.classList.remove('gallery3d'); old.pause(false); return old.show(n); },
    goto(k, ms) { return mine() ? go(k, ms) : old.goto(k, ms); },
    pause(v) { if (!mine()) return old.pause(v); paused = v; if (!v) { need = true; wake(); } },
    pick(x, y) { return mine() ? pick(x, y) : old.pick(x, y); },
    get model() { return mine(); }, get view() { return mine() ? G.view : old.view; }, get active() { return mine() ? G : old.active; },
    stats: () => mine() ? { tris: R.info.render.triangles, ratio: R.getPixelRatio() } : old.stats(),
  };
})();
