// 藏品室：真正的立体模型（tools/desk 生成），贴的是按原图重画、补过细节的画。
// 正对时每一点都落在原图的位置上；转开以后是真实透视。
// 加载失败时退回 room3d.js 里的旧版藏品室。
(function () {
  const T = THREE, old = window.Room3D, NAME = 'gallery', CFG = window.ROOM3D_CONFIG[NAME];
  if (!T || !old) return;
  let hooks = {}, host, R, cv, G = null, loading = null, on = false, broken = false, paused = false;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, e) => a + (b - a) * e, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
  // 展品在房间里的位置（米）：左右、前后（0 是后墙，负数朝外）、高；要看清的宽和高；从哪一侧看
  const ITEM = {
    flag: [-3.56, -.35, 1.5, .8, 1.9, .3], microscope: [-2.62, -.38, 1.1, .6, .7, .25], bottles: [-2.1, -.15, 1.66, .8, .95, .15],
    diorama_oxygen: [-1.12, -.3, 1.22, .85, .85, .12], diorama_cambrian: [-.24, -.3, 1.22, .85, .85, .12], diorama_dinosaur: [.64, -.3, 1.22, .85, .85, -.12], diorama_agriculture: [1.47, -.3, 1.22, .85, .85, -.12],
    shell: [2.45, -.27, 1.52, .45, .5, .15], knife_coin: [2.9, -.27, 1.55, .4, .5, .15], copper_coin: [3.35, -.27, 1.55, .4, .5, 0], gold_coin: [3.79, -.27, 1.55, .4, .5, -.12], paper_money: [4.22, -.27, 1.52, .5, .5, -.15],
    warfare: [3.3, -.34, .76, 1.25, .7, -.1], mona_lisa: [2.78, -.05, 2.72, .8, .95, 0], cave_painting: [3.92, -.05, 2.72, 1.25, 1, 0], flying_machine: [.5, -1, 2.72, 2.4, 1, .35],
    crown: [4.68, -.75, 1.42, .4, .5, -.7], telescope: [4.6, -.8, .88, .45, .55, -.7], thinker: [4.47, -1.42, .92, .5, .65, -.6], arch: [-3.9, -1.25, 1.45, 1.3, 1.6, 1.1],
  };
  // 人能站的地方：家具前沿以外、四面墙以内
  const EYE = 1.68, X0 = -3.45, X1 = 4.4, Y0 = -6.9, front = x => x > 3.75 ? -2.05 : -.95;
  const inside = E => { E[0] = clamp(E[0], X0, X1); E[2] = clamp(E[2], -front(E[0]), -Y0); E[1] = clamp(E[1], .55, 2.7); return E; };

  const VERT = 'attribute vec2 home; attribute float hd; uniform float k; uniform vec4 hs; varying vec2 v; varying vec2 hv; varying float wz; void main(){ v = uv; hv = home; wz = position.z; vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.); vec2 h = (home - hs.xy) * hs.zw; p.xy = mix(p.xy, h * p.w, k); float d = max(.3, mix(p.w, hd, k)); p.z = (projectionMatrix[3][2] / d - projectionMatrix[2][2]) * p.w; gl_Position = p; }';
  const BLANK = new T.ShaderMaterial({ side: T.DoubleSide, blending: T.NoBlending, fragmentShader: 'void main(){ gl_FragColor = vec4(0.); }' });
  // 原图没画到的半间屋子（身后和两侧）：用原图画出来的墙板和地板来回对折铺过去，接缝处渐隐
  function behind(S, map, sc, all, U) {
    const L = -3.98, Rr = 4.86, N = 7.4, H = 3.62, put = (kind, pts) => {   // pts：一圈四边形 [[x,前后,高,q0,q1,不透明度]×4]
      const f = S.fold[kind], P = [], Q = [], A = []; for (const q of pts) for (const i of [0, 1, 2, 0, 2, 3]) { const v = q[i]; P.push(v[0], v[2], v[1]); Q.push(v[3], v[4]); A.push(v[5]); }
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('q', new T.Float32BufferAttribute(Q, 2)); g.setAttribute('a', new T.Float32BufferAttribute(A, 1));
      const m = new T.ShaderMaterial({ side: T.DoubleSide, transparent: true, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2, uniforms: { map: { value: map }, u: { value: new T.Vector3(...f.u) }, w: { value: new T.Vector3(...f.v) }, box: { value: new T.Vector4(...f.box) } },
        vertexShader: 'attribute vec2 q; attribute float a; varying vec2 v; varying float o; void main(){ v = q; o = a; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
        fragmentShader: 'uniform sampler2D map; uniform vec3 u, w; uniform vec4 box; varying vec2 v; varying float o; void main(){ vec2 s = box.zw - box.xy, t = (v - box.xy) / s, f = abs(mod(t - 1., 2.) - 1.); vec3 p = vec3(box.xy + f * s, 1.); vec2 e = vec2(dot(u, p), dot(w, p)); vec2 dx = dFdx(v), dy = dFdy(v); vec4 c = texture2DGradEXT(map, e, vec2(dot(u.xy, dx), dot(w.xy, dx)), vec2(dot(u.xy, dy), dot(w.xy, dy))); gl_FragColor = vec4(pow(c.rgb, vec3(' + S.gam.toFixed(3) + ')) * ' + f.dim + ', o); }' });
      m.extensions.derivatives = m.extensions.shaderTextureLOD = true; const o = new T.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 5; o.userData = { m, id: BLANK }; sc.add(o); all.push(o);
    };
    const wall = (x0, z0, x1, z1, s0, s1, a0) => [[x0, z0, 0, s0, 0, a0], [x1, z1, 0, s1, 0, 1], [x1, z1, H, s1, H, 1], [x0, z0, H, s0, H, a0]];
    put('wall', [wall(L, N, Rr, N, -N + L, -N + Rr, 1), wall(L, 3.1, L, 3.7, -3.1, -3.7, 0), wall(L, 3.7, L, N, -3.7, -N, 1), wall(Rr, 1.7, Rr, 2.1, -1.7, -2.1, 0), wall(Rr, 2.1, Rr, N, -2.3, -N, 1)]);
    // 地板：原图画面以外的部分。画面左右边缘在地上是两条斜线
    const e = .006, xl = z => Math.max(L, -860 / 1100 * (7 - z)), xr = z => Math.min(Rr, 914 / 1100 * (7 - z)), F = [], v = (x, z, a) => [x, z, e, x, -z, a];
    for (let i = 0; i < 12; i++) { const a = 1.1 + i * .16, b = a + .16; for (const [f, W, sg] of [[xl, L, 1], [xr, Rr, -1]]) { const A = f(a), B = f(b), g = .3 * sg, lim = (x) => sg > 0 ? Math.max(x, W) : Math.min(x, W); F.push([v(A, a, 0), v(B, b, 0), v(lim(B - g), b, Math.min(1, Math.abs(lim(B - g) - B) / .3)), v(lim(A - g), a, Math.min(1, Math.abs(lim(A - g) - A) / .3))], [v(lim(A - g), a, 1), v(lim(B - g), b, 1), v(W, b, 1), v(W, a, 1)]); } }
    const p = xl(3.02), q = xr(3.02); F.push([v(L, 3.02, 1), v(p, 3.02, 0), v(p, 3.4, 1), v(L, 3.4, 1)], [v(p, 3.02, 0), v(q, 3.02, 0), v(q, 3.4, 1), v(p, 3.4, 1)], [v(q, 3.02, 0), v(Rr, 3.02, 1), v(Rr, 3.4, 1), v(q, 3.4, 1)], [v(L, 3.4, 1), v(Rr, 3.4, 1), v(Rr, N, 1), v(L, N, 1)]); put('floor', F);
  }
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
        const m = new T.ShaderMaterial({ side, uniforms: un, vertexShader: VERT, fragmentShader: 'uniform sampler2D map; varying vec2 v; varying float wz; void main(){ vec4 c = texture2D(map, v); if (c.a < .5' + (n === 'right' ? ' || wz > 2.12' : '') + ') discard; gl_FragColor = vec4(pow(c.rgb, vec3(' + S.gam.toFixed(3) + ')), 1.); }' });
        // 点选用：把“这一点在原图的哪里”画出来（各 12 位）
        const id = new T.ShaderMaterial({ side, uniforms: un, vertexShader: VERT, blending: T.NoBlending, fragmentShader: 'uniform sampler2D map; varying vec2 v; varying vec2 hv; void main(){ if (texture2D(map, v).a < .5) discard; vec2 p = floor(clamp(hv + 700., 0., 4095.)); gl_FragColor = vec4(255., floor(p.x / 16.), mod(p.x, 16.) * 16. + floor(p.y / 256.), mod(p.y, 256.)) / 255.; }' });
        const o = new T.Mesh(g, m); o.frustumCulled = false; o.userData = { m, id }; sc.add(o); all.push(o);
        if (n === 'ceil') { const m2 = m.clone(); m2.side = T.DoubleSide; m2.uniforms = { map: { value: ts.room }, k: { value: 0 }, hs: U.hs }; const o2 = new T.Mesh(g, m2); o2.scale.z = -1; o2.position.z = 7.4; o2.frustumCulled = false; o2.userData = { m: m2, id: BLANK }; sc.add(o2); all.push(o2); }
      }
    }
    behind(S, ts.room, sc, all, U);
    const c = S.cam;
    G = { S, U, sc, groups, all, W: c.box[0], H: c.box[1], cam: new T.PerspectiveCamera(30, 1, .25, 60), home: { t: [c.t[0], c.t[2], -c.t[1]], d: c.d, az: c.az, el: c.el, f: c.f, off: [0, 0], h: 1, z: 1, pp: [c.px, c.py] }, wide: c, view: undefined, goal: null, extra: 0 };
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); G.lost = setTimeout(() => { broken = true; hooks.fail && hooks.fail(); }, 4000); });
    cv.addEventListener('webglcontextrestored', () => { clearTimeout(G.lost); need = true; });
    bind(); addEventListener('resize', () => { size(); if (G.goal) { G.goal.ok(); G.goal = null; } if (G.view === undefined) G.s = home(); else G.s.box = lens(); need = true; wake(); }); document.addEventListener('visibilitychange', () => { need = true; wake(); }); size(); G.s = home(); place(); R.compile(sc, G.cam);
  }
  const orbit = s => { const ce = Math.cos(s.el), t = G.home.t, d = G.home.d; return [t[0] + d * ce * Math.sin(s.az), t[1] + d * Math.sin(s.el), t[2] + d * ce * Math.cos(s.az)]; };
  const home = () => { const tall = innerWidth < innerHeight, c = G.wide; return cp({ sh: 0, az: G.home.az, el: G.home.el, f: c.f, off: [0, 0], h: 1, z: 1, pp: G.home.pp, E: orbit(G.home), box: tall ? c.boxp : c.box, ctr: tall ? c.ctrp : c.ctr }); };
  const cp = o => ({ ...o, E: [...o.E], off: [...o.off], box: [...o.box], ctr: [...o.ctr], pp: [...o.pp] });
  // 走动时的眼睛：竖屏上下看得宽一些，横屏接近人眼
  const vfov = () => innerWidth < innerHeight ? 1.25 : .98, lens = () => [1, 2200 * Math.tan(vfov() / 2)];
  const stand = (E, az, el, z) => ({ sh: 0, E: inside([...E]), az, el, f: 1100, off: [0, 0], h: 0, z: z || 1, pp: [0, 0], ctr: [0, 0], box: lens() });
  // 站到一件展品面前：眼睛对着它，远近按它的大小来；走不到那么近的，就凝神细看（镜头收拢）
  function face(key) {
    const [x, y, z, w, h, a] = ITEM[key], tv = Math.tan(vfov() / 2), th = tv * innerWidth / innerHeight, want = 1.2 * Math.max(w / 2 / th, h / 2 / tv), high = z > 2.3, e = high ? w > 2 ? 1.7 : 2.45 : clamp(z + .4, 1.05, 1.7);
    const flat = Math.sqrt(Math.max(high ? w > 2 ? 5 : 2.2 : .2, want * want - (e - z) * (e - z))), E = inside([x + flat * Math.sin(a), e, -y + flat * Math.cos(a)]), dx = E[0] - x, dz = E[2] + y, D = Math.hypot(dx, dz);
    return stand(E, Math.atan2(dx, dz), Math.atan2(e - z, D), clamp(want / Math.hypot(D, e - z), .3, 1));
  }

  let vw = 1, vh = 1, need = true, raf = 0, vx = 0, vy = 0, ratio = 2.5, slow = 0, last = 0;
  function size() { vw = innerWidth; vh = innerHeight; R.setPixelRatio(Math.min(devicePixelRatio || 1, ratio)); R.setSize(vw, vh, false); need = true; wake(); }
  const fit = () => { const s = G.s; return (vw / vh > s.box[0] / s.box[1] ? vh / s.box[1] : vw / s.box[0]) / s.z; };
  function place() {
    const s = G.s, q = fit(), a = s.az, e = s.el, ce = Math.cos(e), n = .25, cam = G.cam; if (G.view === undefined && !G.goal) { s.sh = .5 * (s.off[0] / q) * 7 / s.f; s.E = orbit(s); s.E[0] += s.sh; } const b = s.bob || 0; cam.position.set(s.E[0], s.E[1] + b, s.E[2]); cam.lookAt(s.E[0] - ce * Math.sin(a), s.E[1] + b - Math.sin(e), s.E[2] - ce * Math.cos(a)); cam.updateMatrixWorld();
    const X = s.ctr[0] - s.pp[0] + s.off[0] / q - s.sh * s.f / 7, Y = s.ctr[1] - s.pp[1] + s.off[1] / q, k = n / s.f, hw = vw / q / 2, hh = vh / q / 2; cam.projectionMatrix.makePerspective((X - hw) * k, (X + hw) * k, (hh - Y) * k, (-hh - Y) * k, n, 60); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    const dev = Math.max(0, 1 - Math.hypot(wrap(a - G.home.az), (e - G.home.el) * 1.2, s.sh * .5) / .42); G.U.k.value = s.h * dev * dev * (3 - 2 * dev); G.U.hs.value.set(s.ctr[0] + s.off[0] / q, s.ctr[1] + s.off[1] / q, 2 * q / vw, -2 * q / vh);
    const v = new T.Vector3(); for (const g of G.groups) g.o.visible = G.U.k.value > .3 || v.copy(cam.position).sub(g.p).dot(g.n) > .55;
  }
  function loop(t) {
    raf = 0; if (!on || paused || document.hidden) return; const s = G.s, dt = t - last; last = t;
    if (G.goal) {
      const { a, b, t0, ms, steps, ok } = G.goal, f = clamp((t - t0) / ms, 0, 1), e = f * f * (3 - 2 * f); for (const k of ['az', 'el', 'z', 'f', 'sh']) s[k] = mix(a[k], b[k], e); for (const k of ['E', 'off', 'box', 'ctr', 'pp']) s[k] = a[k].map((v, i) => mix(v, b[k][i], e));
      s.h = b.h ? b.h * clamp((f - .7) / .3, 0, 1) : a.h * clamp(1 - f / .3, 0, 1); s.bob = .022 * Math.sin(f * Math.PI) * Math.sin(e * steps * Math.PI * 2);   // 走路时一步一步的轻微起伏
      if (!b.h && !a.h) inside(s.E); need = true; if (f >= 1) { s.bob = 0; G.goal = null; ok(); }
    }
    if (!P.size && Math.abs(vx) + Math.abs(vy) > .05) { drag(vx, vy); vx *= .9; vy *= .9; }
    if (need) { place(); R.render(G.sc, G.cam); need = false; if (dt < 300) { slow = slow * .95 + (dt > 34 ? .05 : 0); if (slow > .6 && ratio > 1.25) { ratio *= .8; slow = 0; size(); } } }
    raf = requestAnimationFrame(loop);
  }
  function wake() { if (!raf && on && !paused) { last = performance.now(); raf = requestAnimationFrame(loop); } }

  // 全景：左右拖是沿着房间走，走到头再拖就是转身；走近以后：拖动就是绕着看
  const P = new Map();
  function drag(dx, dy) {
    const s = G.s, g = Math.min(1, .35 + .65 * s.z); need = true;
    if (G.view !== undefined) { const k = vfov() / vh * 1.15 * s.z; s.az += dx * k; s.el = clamp(s.el - dy * k, -1.15, 1.15); return; }   // 走进来以后：拖动就是转头
    if (G.view === undefined) {
      const q = fit(), half = vw / q / 2, x = -dx / q, pos = s.ctr[0] + s.off[0] / q, lo = half - 30, hi = G.W - half + 30;
      if (hi > lo) s.off[0] += (clamp(pos + x, Math.min(lo, pos), Math.max(hi, pos)) - pos) * q;   // 画面装不下整间屋子：沿着展柜横着走，从拱门一直到右角
      else { G.extra = clamp(G.extra + x * q * .0045, -.3, .3); s.az = G.home.az + G.extra; }      // 横屏全景：左右侧身看
    }
    s.el = clamp(s.el + dy * .004 * g * (Math.abs(dy) < Math.abs(dx) ? .25 : 1), G.home.el - .1, G.home.el + .32);
  }
  // 往前（r>1）或往后迈步；前面有柜子挡住时改为凑近细看
  function step(r, x0, y0) {
    const s = G.s, m = Math.log(r) * 2.4; need = true;
    if (m < 0 && s.z < 1) { s.z = Math.min(1, s.z / r); return; }
    if (m > 0 && x0 !== undefined) { const t = Math.min(1, m * .8), k = 2 * Math.tan(vfov() / 2) * s.z / vh; s.az -= Math.atan((x0 - vw / 2) * k) * t; s.el = clamp(s.el + Math.atan((y0 - vh / 2) * k) * t, -1.15, 1.15); }   // 朝手指所在的东西走
    const x = s.E[0], z = s.E[2]; s.E[0] -= Math.sin(s.az) * m; s.E[2] -= Math.cos(s.az) * m; const out = m < 0 && s.E[2] > -Y0 - .02; inside(s.E);
    const went = Math.hypot(s.E[0] - x, s.E[2] - z); if (m > 0 && went < m * .35) s.z = Math.max(Math.min(s.z, .45), s.z / r); else s.E[1] = mix(s.E[1], EYE, Math.min(1, went * .5));
    G.view = 'walk'; if (out && Math.abs(wrap(s.az)) < .9) leave(null);   // 退到门口再退，就回到全景
  }
  function side(dx, dy) { const s = G.s, k = .0042 * s.z; s.E[0] -= Math.cos(s.az) * dx * k; s.E[2] += Math.sin(s.az) * dx * k; s.E[1] += dy * k * .7; inside(s.E); G.view = 'walk'; need = true; }
  const leave = to => { hooks.view && hooks.view(!!to); go(to); };
  const enter = (x, y) => { const p = ray(x, y); leave([clamp(p.wall ? p.wall[0] : 0, -3, 3.6), -4.6]); };
  function bind() {
    let d0, z0, m0, sx, sy, moved, t0; cv.style.touchAction = 'none';
    const two = () => { const [a, b] = [...P.values()]; return [Math.hypot(a.x - b.x, a.y - b.y), (a.x + b.x) / 2, (a.y + b.y) / 2]; };
    const zoom = (z, x, y) => { if (z < .88) return enter(x, y); const s = G.s, q0 = fit(), max = vw < vh ? 2.6 : 1.3; s.z = clamp(z, 1, max); const q = fit(); s.off = [s.off[0] * q / q0, s.off[1] * q / q0]; need = true; };
    cv.addEventListener('pointerdown', e => { try { cv.setPointerCapture(e.pointerId); } catch (x) {} P.set(e.pointerId, { x: e.clientX, y: e.clientY }); vx = vy = 0; if (P.size === 1) { sx = e.clientX; sy = e.clientY; moved = false; t0 = performance.now(); } else if (P.size === 2) { m0 = two(); d0 = m0[0]; z0 = G.s.z; moved = true; } wake(); });
    cv.addEventListener('pointermove', e => {
      const p = P.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; if (G.goal) { if (P.size === 2) { m0 = two(); d0 = m0[0]; z0 = 1; } return; }
      if (P.size === 1) { if (!moved && Math.hypot(p.x - sx, p.y - sy) < 8) return; moved = true; vx = clamp(vx * .5 + dx * .5, -24, 24); vy = clamp(vy * .5 + dy * .5, -24, 24); drag(dx, dy); }
      else if (P.size === 2) { const q = two(); if (G.view === undefined) zoom(z0 * d0 / Math.max(20, q[0]), q[1], q[2]); else { step(Math.max(20, q[0]) / Math.max(20, m0[0]), q[1], q[2]); if (!G.goal) side(q[1] - m0[1], q[2] - m0[2]); } m0 = q; }
    });
    const up = e => { if (!P.delete(e.pointerId) || P.size) return; if (!moved && e.type === 'pointerup' && !G.goal) { const h = pick(e.clientX, e.clientY); hooks.tap && hooks.tap(NAME, h, performance.now() - t0); } };
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('wheel', e => { e.preventDefault(); if (G.goal) return; const r = Math.exp(clamp(e.deltaY, -120, 120) * .0012); if (G.view === undefined) zoom(G.s.z * r, e.clientX, e.clientY); else step(1 / r, e.clientX, e.clientY); }, { passive: false });
  }
  // 手指指向的地板位置和后墙位置
  function ray(x, y) {
    place(); const E = G.cam.position, v = new T.Vector3(x / vw * 2 - 1, 1 - y / vh * 2, .5).unproject(G.cam).sub(E), o = {};
    if (v.y < 0) { const t = -E.y / v.y, X = E.x + v.x * t, Y = -(E.z + v.z * t); if (X > -3.9 && X < 4.7 && Y > -7.3 && Y < front(X) + .35) o.floor = [X, Y]; }
    if (v.z < 0) { const X = E.x - v.x * E.z / v.z; if (X > -3.95 && X < 4.8) o.wall = [X, -1.9]; }
    if (v.x < 0) { const t = (-3.9 - E.x) / v.x, Y = -(E.z + v.z * t), h = E.y + v.y * t; o.door = Y < -.25 && Y > -1.9 && h > -.05 && h < 2.75; }   // 拱门的门洞
    return o;
  }
  let rt; const buf = new Uint8Array(4);
  function pick(x, y) {
    const go = ray(x, y); if (!rt) rt = new T.WebGLRenderTarget(1, 1, { minFilter: T.NearestFilter, magFilter: T.NearestFilter }); place(); const M = G.cam.projectionMatrix, hs = G.U.hs.value, cx = x / vw * 2 - 1, cy = 1 - y / vh * 2;
    // 把手指下那一个点放大到整张 1×1 的画布：真实透视和“原图位置”两套坐标都要跟着变
    const keep = M.clone(), h0 = hs.clone(); M.premultiply(new T.Matrix4().set(vw, 0, 0, -cx * vw, 0, vh, 0, -cy * vh, 0, 0, 1, 0, 0, 0, 0, 1)); hs.set(h0.x + cx / h0.z, h0.y + cy / h0.w, h0.z * vw, h0.w * vh);
    G.all.forEach(o => o.material = o.userData.id); R.setRenderTarget(rt); R.setClearColor(0, 0); R.clear(); R.render(G.sc, G.cam); R.readRenderTargetPixels(rt, 0, 0, 1, 1, buf); R.setRenderTarget(null); R.setClearColor(0, 1); G.all.forEach(o => o.material = o.userData.m); M.copy(keep); hs.copy(h0); need = true;
    return buf[0] ? { ...go, x: buf[1] * 16 + (buf[2] >> 4) - 700 + .5, y: (buf[2] & 15) * 256 + buf[3] - 700 + .5, px: 1 / fit() } : { ...go, x: -9999, y: -9999, px: 1 / fit() };
  }
  // k：展品的名字、地板上的一点 [左右, 前后]，或空（回全景）
  function go(k, ms) {
    let b; const s = G.s;
    if (!k) b = home(); else if (Array.isArray(k)) { const E = inside([k[0], EYE, -k[1]]), dx = E[0] - s.E[0], dz = E[2] - s.E[2], far = Math.hypot(dx, dz) > 1.2 && G.view !== undefined; b = stand(E, G.view === undefined ? 0 : far ? Math.atan2(-dx, -dz) : s.az, clamp(s.el, -.12, .2)); } else b = face(k);
    G.view = k ? Array.isArray(k) ? 'walk' : k : undefined; G.extra = 0; vx = vy = 0; if (ms === 0) { G.s = b; need = true; return Promise.resolve(); }
    s.az = b.az + wrap(s.az - b.az); if (G.goal) G.goal.ok(); const m = Math.hypot(b.E[0] - s.E[0], b.E[2] - s.E[2]); return new Promise(ok => { G.goal = { a: cp(s), b, t0: performance.now(), ms: clamp(800 + m * 380, 900, 3200), steps: Math.round(m / .75), ok }; need = true; wake(); });
  }
  // 已经站在这件展品面前了吗
  function near(k) { if (G.view === k) return true; if (G.view === undefined || !ITEM[k]) return false; const E = face(k).E, s = G.s; return Math.hypot(E[0] - s.E[0], E[2] - s.E[2]) < .8; }
  const load = () => loading || (loading = build().catch(e => { console.warn('新藏品室没有加载成功，改用旧版', e); broken = true; if (cv) cv.remove(); return old.load(NAME); }));
  const mine = () => on && !broken;

  window.Room3D = {
    ...old, ITEM, near,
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
