// 立体房间：画面是原图的像素，按 tools/room/relief.py 算出的远近展开成立体模型。
// 站在原位看，和原图逐像素一致；拖动时镜头真的在屋里移动，近处的东西动得多、远处动得少。
(function () {
  const T = THREE, CFG = window.ROOM3D_CONFIG;
  let renderer, canvas, active = null, raf = 0, last = 0, hooks = {}, paused = false; const rooms = {}, vel = { x: 0, y: 0 };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t;
  function supported() { try { return !!(window.THREE && document.createElement('canvas').getContext('webgl2')); } catch (e) { return false; } }

  function init(host, h) {
    hooks = h; canvas = document.createElement('canvas'); canvas.id = 'room3d'; host.prepend(canvas);
    renderer = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); renderer.outputEncoding = T.LinearEncoding; renderer.autoClear = false; renderer.sortObjects = true;
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); cancelAnimationFrame(raf); raf = 0; hooks.fail && hooks.fail(); });
    bind(); addEventListener('resize', resize); document.addEventListener('visibilitychange', () => { if (!document.hidden) wake(); }); resize();
  }
  function resize() { renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 3)); renderer.setSize(innerWidth, innerHeight, false); if (active) { const k = active.view; snap(active, k); wake(); } }

  function tex(file) {
    return new Promise((ok, no) => new T.TextureLoader().load('room/' + file, t => { t.encoding = T.LinearEncoding; t.generateMipmaps = false; t.minFilter = t.magFilter = T.LinearFilter; t.premultiplyAlpha = true; hooks.tick && hooks.tick(); ok(t); }, undefined, () => no(new Error('图层 ' + file))));
  }
  // 放大时保持原图的像素边缘，又不会因为镜头移动而闪烁
  const VERT = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }';
  const SAMPLE = `uniform sampler2D map; uniform vec2 size; varying vec2 vUv;
    vec4 pick(){ vec2 p = vUv * size, s = floor(p + .5); p = s + clamp((p - s) / max(fwidth(p), 1e-4), -.5, .5); return texture2D(map, p / size); }`;

  async function load(name) {
    if (rooms[name]) return rooms[name];
    const get = async (f, k) => { const r = await fetch('room/' + f); if (!r.ok) throw new Error(f + ' ' + r.status); hooks.tick && hooks.tick(); return r[k](); };
    const [J, bin] = await Promise.all([get(name + '.json', 'json'), get(name + '.bin', 'arrayBuffer')]);
    const texs = await Promise.all(J.layers.map(l => tex(l.tex)));
    const R = { name, cfg: CFG[name], J, scene: new T.Scene(), cam: new T.Camera(), layers: [], glow: [] };
    J.layers.forEach((l, n) => {
      const nx = l.nx, ny = l.ny, c = (nx + 1) * (ny + 1), q = new Uint16Array(bin, l.off, c), P = new Float32Array(c * 3), U = new Float32Array(c * 2), I = new Uint32Array(nx * ny * 6);
      for (let j = 0, k = 0; j <= ny; j++) for (let i = 0; i <= nx; i++, k++) {
        const X = l.x + l.w * i / nx, Y = l.y + l.h * j / ny, d = 65535 / q[k]; P[k * 3] = (X - J.x0) * d / J.f; P[k * 3 + 1] = (J.y0 - Y) * d / J.f; P[k * 3 + 2] = -d; U[k * 2] = i / nx; U[k * 2 + 1] = 1 - j / ny;
      }
      for (let j = 0, k = 0; j < ny; j++) for (let i = 0; i < nx; i++) { if (l.ring && l.x + l.w * i / nx > 6 && l.x + l.w * (i + 1) / nx < J.W - 6 && l.y + l.h * j / ny > 6 && l.y + l.h * (j + 1) / ny < J.H - 6) continue; const a = j * (nx + 1) + i, b = a + nx + 1; I[k++] = a; I[k++] = b; I[k++] = a + 1; I[k++] = b; I[k++] = b + 1; I[k++] = a + 1; }
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('uv', new T.BufferAttribute(U, 2)); g.setIndex(new T.BufferAttribute(I, 1));
      const un = { map: { value: texs[n] }, size: { value: new T.Vector2(l.w, l.h) }, id: { value: n + 1 }, box: { value: new T.Vector4(l.x, l.y, l.w, l.h) } };
      const see = l.tex.endsWith('.jpg'), m = new T.ShaderMaterial({ uniforms: un, vertexShader: VERT, fragmentShader: SAMPLE + 'void main(){ vec4 c = pick(); if (c.a < .004) discard; gl_FragColor = c; }', side: T.DoubleSide, transparent: true, depthTest: true, depthWrite: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor });
      m.extensions.derivatives = true;
      // 点选用：红=第几层，绿蓝透明=在原图中的坐标（各 12 位）
      const idm = new T.ShaderMaterial({ uniforms: un, vertexShader: VERT, fragmentShader: 'uniform sampler2D map; uniform float id; uniform vec4 box; varying vec2 vUv; void main(){ if (texture2D(map, vUv).a < .5) discard; vec2 p = floor(clamp(box.xy + vec2(vUv.x, 1. - vUv.y) * box.zw + 700., 0., 4095.)); gl_FragColor = vec4(id, floor(p.x / 16.), mod(p.x, 16.) * 16. + floor(p.y / 256.), mod(p.y, 256.)) / 255.; }', side: T.DoubleSide, blending: T.NoBlending });
      const o = new T.Mesh(g, m); o.frustumCulled = false; o.renderOrder = n; o.userData = { m, idm, tex: texs[n] }; o.name = l.name; o.visible = !l.hide; o.onBeforeRender = r => r.clearDepth(); R.scene.add(o); R.layers.push(o);   // 层与层按原图的前后次序叠放，层内按真实远近遮挡
    });
    glows(R); R.view = null; rooms[name] = R; return R;
  }
  // 灯火：只在原有的火光上轻轻起伏
  function glows(R) {
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,190,100,1)'); g.addColorStop(.35, 'rgba(255,140,50,.32)'); g.addColorStop(1, 'rgba(255,110,30,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); const t = new T.CanvasTexture(c);
    const { x0, y0, f } = R.J; (R.cfg.lights || []).forEach(([X, Y, d, r], i) => { const s = new T.Sprite(new T.SpriteMaterial({ map: t, blending: T.AdditiveBlending, transparent: true, depthTest: false, depthWrite: false, opacity: 0 })); s.position.set((X - x0) * d / f, (y0 - Y) * d / f, -d); s.scale.setScalar(2 * r * d / f); s.renderOrder = 900; s.userData.f = i * 2.7; R.scene.add(s); R.glow.push(s); });
  }

  // ---------- 镜头 ----------
  // 视角 = 原图上的一个取景框 + 眼睛离原位的偏移。全景取整幅图；走近时取景框缩到那件东西，眼睛也真的往前走
  function frame(R, key) {
    const J = R.J, a = innerWidth / innerHeight, c = R.cfg, v = key ? c.views[key] : null;
    if (!v) { let W = J.W, H = W / a; if (c.fit === 'height' ? true : H < J.H) { H = J.H; W = H * a; } if (c.fit === 'height' && W > J.W) { const m = Math.min(1, J.W * 1.25 / W); W *= m; H *= m; } return { key: undefined, cx: W < J.W && c.start ? clamp(c.start, W / 2, J.W - W / 2) : J.W / 2, cy: J.H / 2, W, D: c.depth, ex: 0, ey: 0, ez: 0 }; }
    const [x1, y1, x2, y2] = v.box, W = Math.max(x2 - x1, (y2 - y1) * a) * 1.06, D = v.d, X = ((x1 + x2) / 2 - J.x0) * D / J.f, Y = (J.y0 - (y1 + y2) / 2) * D / J.f; return { key, cx: (x1 + x2) / 2, cy: (y1 + y2) / 2, W, D, ex: X * .22, ey: Y * .12, ez: D * .22 };
  }
  function snap(R, key) { R.view = key; R.cur = frame(R, key); R.off = { u: 0, v: 0, px: 0, py: 0, z: 1 }; R.tw = null; }
  function range(R) { const J = R.J, c = R.cur, W = c.W * R.off.z, H = W / (innerWidth / innerHeight), far = c.key === undefined; const sx = far ? Math.max(0, (J.W - W) / 2) : W * .35, sy = far ? Math.max(0, (J.H - H) / 2) : H * .25; return far ? [-sx - (c.cx - J.W / 2), sx - (c.cx - J.W / 2), -sy, sy] : [-sx, sx, -sy, sy]; }
  function move(R, dx, dy) {   // dx,dy：手指移动占屏幕的比例
    const o = R.off, c = R.cur, W = c.W * o.z, H = W / (innerWidth / innerHeight), [a, b, p, q] = range(R); o.px = clamp(o.px - dx * W, a, b); o.py = clamp(o.py - dy * H, p, q); const k = b - a > c.W ? .5 : 1.5; o.u = clamp(o.u - dx * k, -1, 1); o.v = clamp(o.v + dy * 1.2, -1, 1);
  }
  function go(R, key, ms) {
    if (!ms || !R.cur) { snap(R, key); return Promise.resolve(); }
    const from = { ...eye(R, performance.now()) }, to = frame(R, key); R.off = { u: 0, v: 0, px: 0, py: 0, z: 1 }; R.view = key; vel.x = vel.y = 0; return new Promise(ok => { R.tw = { t0: performance.now(), ms, from, to, ok }; wake(); });
  }
  function eye(R, t) {
    if (R.tw) { const k = Math.min(1, (performance.now() - R.tw.t0) / R.tw.ms), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2, a = R.tw.from, b = R.tw.to, c = R.cur = { ...b }; for (const n of ['cx', 'cy', 'D', 'ex', 'ey', 'ez']) c[n] = mix(a[n], b[n], e); c.W = Math.exp(mix(Math.log(a.W), Math.log(b.W), e)); if (k >= 1) { const ok = R.tw.ok; R.tw = null; R.cur = b; ok(); } return c; }
    const c = R.cur, o = R.off, s = R.cfg.sway * (c.key === undefined ? 1 : .55), b = still ? 0 : .045; return { ...c, cx: c.cx + o.px, cy: c.cy + o.py, W: c.W * o.z, ex: c.ex + s * (o.u + b * Math.sin(t * .00041)), ey: c.ey + s * .45 * (o.v + b * Math.sin(t * .00029)), ez: c.ez + (1 - o.z) * c.D * .15 };
  }
  let still = false;
  function place(R, t) {
    const J = R.J, c = eye(R, t), H = c.W / (innerWidth / innerHeight), k = c.D / J.f, dz = c.D - c.ez, n = .05, fx = X => ((X - J.x0) * k - c.ex) / dz * n, fy = Y => ((J.y0 - Y) * k - c.ey) / dz * n;
    R.cam.position.set(c.ex, c.ey, -c.ez); R.cam.updateMatrixWorld(true); R.cam.matrixWorldInverse.copy(R.cam.matrixWorld).invert(); R.cam.projectionMatrix.makePerspective(fx(c.cx - c.W / 2), fx(c.cx + c.W / 2), fy(c.cy - H / 2), fy(c.cy + H / 2), n, 60); R.cam.projectionMatrixInverse.copy(R.cam.projectionMatrix).invert();
  }
  function draw(R, t) { place(R, t); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(R.scene, R.cam); }
  let slow = 0, frames = 0, ratio = 3;
  function loop(t) {
    raf = 0; if (!active || document.hidden || paused) return; const R = active, dt = t - last; last = t;
    if (!down && (vel.x || vel.y)) { move(R, vel.x, vel.y); vel.x *= .93; vel.y *= .93; if (Math.abs(vel.x) + Math.abs(vel.y) < 1e-4) vel.x = vel.y = 0; }
    R.glow.forEach(s => { const f = s.userData.f; s.material.opacity = still ? 0 : .10 + .07 * Math.sin(t * .009 + f * 3) + .05 * Math.sin(t * .021 + f) + .04 * Math.sin(t * .0037 + f); });
    draw(R, t);
    if (dt < 500 && ++frames > 40) { slow = slow * .95 + (dt > 30 ? .05 : 0); ratio = Math.min(ratio, devicePixelRatio || 1); if (slow > .6 && ratio > 1) { ratio = Math.max(1, ratio * .75); slow = 0; frames = 0; renderer.setPixelRatio(ratio); renderer.setSize(innerWidth, innerHeight, false); } }   // 手机跟不上时降一点清晰度，保证顺滑
    raf = requestAnimationFrame(loop);
  }
  function wake() { if (!raf && active && !paused) { last = performance.now(); raf = requestAnimationFrame(loop); } }

  // ---------- 手势 ----------
  let down = false;
  function bind() {
    const P = new Map(); let sx, sy, lx, ly, moved, d0, z0, t0; canvas.style.touchAction = 'none'; const two = () => { const [a, b] = [...P.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
    const zoom = z => { active.off.z = clamp(z, active.cur.key === undefined ? .28 : .4, 1); move(active, 0, 0); wake(); };
    canvas.addEventListener('pointerdown', e => { if (!active) return; try { canvas.setPointerCapture(e.pointerId); } catch (x) {} P.set(e.pointerId, { x: e.clientX, y: e.clientY }); down = true; vel.x = vel.y = 0; if (P.size === 1) { sx = lx = e.clientX; sy = ly = e.clientY; moved = false; t0 = performance.now(); } else if (P.size === 2) { d0 = two(); z0 = active.off.z; moved = true; } wake(); });
    canvas.addEventListener('pointermove', e => {
      const p = P.get(e.pointerId); if (!p || !active) return; p.x = e.clientX; p.y = e.clientY; if (active.tw) return; if (P.size === 2) { zoom(z0 * d0 / Math.max(20, two())); return; }
      if (Math.hypot(e.clientX - sx, e.clientY - sy) > 8) moved = true; if (!moved) return; const a = (e.clientX - lx) / innerWidth, b = (e.clientY - ly) / innerHeight; move(active, a, b); vel.x = a * .6; vel.y = b * .6; lx = e.clientX; ly = e.clientY;
    });
    const up = e => { if (!P.has(e.pointerId)) return; P.delete(e.pointerId); if (P.size === 1) { const q = [...P.values()][0]; lx = q.x; ly = q.y; } if (P.size) return; down = false; if (active && !moved && e.type === 'pointerup' && !active.tw) { const h = pick(e.clientX, e.clientY); hooks.tap && hooks.tap(active.name, h, performance.now() - t0); } };
    canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up); canvas.addEventListener('wheel', e => { e.preventDefault(); if (active && !active.tw) zoom(active.off.z * Math.exp(e.deltaY * .001)); }, { passive: false });
  }
  // 手指点到的是原图上的哪一点、哪一层；px 是屏幕 1 点相当于原图多少像素
  let rt; const buf = new Uint8Array(4);
  function pick(x, y) {
    const R = active; if (!rt) rt = new T.WebGLRenderTarget(1, 1, { minFilter: T.NearestFilter, magFilter: T.NearestFilter }); place(R, performance.now()); const M = R.cam.projectionMatrix.clone(), S = new T.Matrix4().set(innerWidth, 0, 0, -(x / innerWidth * 2 - 1) * innerWidth, 0, innerHeight, 0, -(1 - y / innerHeight * 2) * innerHeight, 0, 0, 1, 0, 0, 0, 0, 1);
    R.cam.projectionMatrix.premultiply(S); R.layers.forEach(o => o.material = o.userData.idm); R.glow.forEach(s => s.visible = false); renderer.setRenderTarget(rt); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(R.scene, R.cam); renderer.readRenderTargetPixels(rt, 0, 0, 1, 1, buf); renderer.setRenderTarget(null); R.layers.forEach(o => o.material = o.userData.m); R.glow.forEach(s => s.visible = true); R.cam.projectionMatrix.copy(M);
    if (!buf[0]) return null; const c = eye(R, performance.now()); return { layer: R.J.layers[buf[0] - 1].name, x: buf[1] * 16 + (buf[2] >> 4) - 700 + .5, y: (buf[2] & 15) * 256 + buf[3] - 700 + .5, px: c.W / innerWidth };
  }

  window.Room3D = {
    supported, init, load, pick,
    async show(name) { const R = await load(name); active = R; snap(R, undefined); wake(); return R; },
    goto(key, ms) { return go(active, key || undefined, ms === undefined ? 1100 : ms); },
    get active() { return active; }, get view() { return active ? active.view : undefined; },
    showLayer(name, on) { active.layers.filter(o => o.name === name).forEach(o => o.visible = on); wake(); },
    pause(v) { paused = v; if (!v) wake(); }, freeze(v) { still = v; }, drawNow() { draw(active, 0); },
    stats: () => ({ calls: renderer.info.render.calls, tris: renderer.info.render.triangles, ratio: renderer.getPixelRatio() }),
  };
})();
