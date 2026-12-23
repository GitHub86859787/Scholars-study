(async function () {
  const T = THREE, S = DATA.scene, buf = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer, cv = document.getElementById('c'), $ = id => document.getElementById(id);
  const R = new T.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: !!window.TEST }); R.outputEncoding = T.LinearEncoding; R.setClearColor(0x000000);
  const tex = src => new Promise((ok, no) => { const i = new Image(); i.onload = async () => { let g = i; if (matchMedia('(pointer: coarse)').matches && i.width * i.height > 9e6) try { g = await createImageBitmap(i, { resizeWidth: Math.round(i.width * .72), resizeHeight: Math.round(i.height * .72), resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); } catch (e) {} const t = new T.Texture(g); t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); t.flipY = false; t.premultiplyAlpha = false; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = src; });
  const U = { k: { value: 1 }, hs: { value: new T.Vector4() } }, sc = new T.Scene(), groups = [];
  // 正对时每个点回到它在原图里的位置（k=1），转开后是真实透视（k=0）
  const mat = (map, side, blend) => new T.ShaderMaterial({ side, transparent: !!blend, depthWrite: !blend, uniforms: { map: { value: map }, k: U.k, hs: U.hs }, vertexShader: 'attribute vec2 home;attribute float hd;uniform float k;uniform vec4 hs;varying vec2 v;void main(){v=uv;vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.);vec2 h=(home-hs.xy)*hs.zw;p.xy=mix(p.xy,h*p.w,k);float d=max(.3,mix(p.w,hd,k));p.z=(projectionMatrix[3][2]/d-projectionMatrix[2][2])*p.w;gl_Position=p;}', fragmentShader: 'uniform sampler2D map;varying vec2 v;void main(){vec4 c=texture2D(map,v);' + (blend ? '' : 'if(c.a<.5)discard;c.a=1.;') + (S.gam ? 'c.rgb=pow(c.rgb,vec3(' + S.gam.toFixed(3) + '));' : '') + 'gl_FragColor=c;}' });
  const ts = {}; await Promise.all(Object.keys(DATA.tex).map(async k => ts[k] = await tex(DATA.tex[k])));
  const un = (b, lo, hi, m) => { const q = new Uint16Array(buf(b)), o = new Float32Array(q.length); for (let i = 0; i < q.length; i++) o[i] = lo[i % m] + q[i] / 65535 * (hi[i % m] - lo[i % m]); return o; };
  for (const M of DATA.mesh) {
    const p = un(M.pos, M.lo, M.hi, 3); for (let i = 0; i < p.length; i += 3) { const y = p[i + 1]; p[i + 1] = p[i + 2]; p[i + 2] = -y; }
    const pa = new T.BufferAttribute(p, 3), ua = new T.BufferAttribute(un(M.uv, [0, 0], [1, 1], 2), 2), ha = new T.BufferAttribute(un(M.hm, M.hlo, M.hhi, 2), 2), hd = new T.BufferAttribute(new Float32Array(buf(M.hd)), 1);
    for (const n in M.idx) { const g = new T.BufferGeometry(); g.setAttribute('position', pa); g.setAttribute('uv', ua); g.setAttribute('home', ha); g.setAttribute('hd', hd); g.setIndex(new T.BufferAttribute(new Uint32Array(buf(M.idx[n])), 1)); const w = S.walls[n], o = new T.Mesh(g, mat(ts[M.tex], w || M.one ? T.FrontSide : T.DoubleSide, M.blend)); o.frustumCulled = false; o.renderOrder = M.blend ? 2 : 1; sc.add(o); if (w) groups.push({ o, p: new T.Vector3(w.p[0], w.p[2], -w.p[1]), n: new T.Vector3(w.n[0], w.n[2], -w.n[1]) }); }
  }
  const c = S.cam, HOME = { t: [c.t[0], c.t[2], -c.t[1]], d: c.d, az: c.az, el: c.el, f: c.f, off: [0, 0], h: 1, box: c.box || [941, 1672], ctr: c.ctr || [470.5, 836] }, tall = innerWidth < innerHeight; if (tall && c.boxp) { HOME.box = c.boxp; HOME.ctr = c.ctrp; }
  const F = {}; for (const k in S.focus) { const f = S.focus[k]; F[k] = { ...f, t: [f.t[0], f.t[2], -f.t[1]], h: 0 }; } F.all = HOME;
  // 状态：看哪里 t、多远 d、角度 az/el、像素焦距 f（对应 box 框住的范围）、画面平移 off、缩放 z
  const cam = new T.PerspectiveCamera(30, 1, .25, 60), s = { ...HOME, t: [...HOME.t], off: [0, 0], z: 1 }; let goal = null, vaz = 0, vel = 0, need = true, vw = 1, vh = 1;
  const fit = () => (vw / vh > s.box[0] / s.box[1] ? vh / s.box[1] : vw / s.box[0]) * (s.h > .5 && vw < vh && !c.boxp ? Math.max(1, Math.min(1.12, Math.max(vw / s.box[0], vh / s.box[1]) / Math.min(vw / s.box[0], vh / s.box[1]))) : 1) / s.z;
  const smooth = x => x * x * (3 - 2 * x), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
  function place() {
    const q = fit(), a = s.az, e = s.el, ce = Math.cos(e), n = .25; cam.position.set(s.t[0] + s.d * ce * Math.sin(a), s.t[1] + s.d * Math.sin(e), s.t[2] + s.d * ce * Math.cos(a)); cam.lookAt(...s.t); cam.updateMatrixWorld();
    // 主点：s.ctr 是看的点在画面坐标里的位置
    const cx = s.ctr[0] - (s.pp ? s.pp[0] : s.ctr[0]), cy = s.ctr[1] - (s.pp ? s.pp[1] : s.ctr[1]), k = n / s.f, hw = vw / q / 2, hh = vh / q / 2, X = cx + s.off[0] / q, Y = cy + s.off[1] / q; cam.projectionMatrix.makePerspective((X - hw) * k, (X + hw) * k, (hh - Y) * k, (-hh - Y) * k, n, 60); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    const dev = Math.hypot(wrap(a - HOME.az), (e - HOME.el) * 1.2) / .42; U.k.value = s.h * smooth(Math.max(0, 1 - dev)); U.hs.value.set(s.ctr[0] + s.off[0] / q, s.ctr[1] + s.off[1] / q, 2 * q / vw, -2 * q / vh);
    const v = new T.Vector3(); for (const g of groups) g.o.visible = U.k.value > .3 || v.copy(cam.position).sub(g.p).dot(g.n) > .55;
  }
  HOME.pp = [c.px, c.py]; s.pp = [...HOME.pp]; for (const k in F) if (k !== 'all') { F[k].ctr = [0, 0]; F[k].pp = [0, 0]; F[k].off = [0, 0]; }
  function size() { vw = innerWidth; vh = innerHeight; R.setPixelRatio(Math.min(devicePixelRatio || 1, 2.5)); R.setSize(vw, vh, false); need = true; } addEventListener('resize', size); size();
  const cp = o => ({ ...o, t: [...o.t], off: [...o.off], box: [...o.box], ctr: [...o.ctr], pp: [...o.pp] }), mix = (a, b, e) => a + (b - a) * e;
  function go(k) { const g = cp(F[k]); g.z = 1; g.az = s.az + wrap(g.az - s.az); goal = { a: cp(s), b: g, t0: performance.now() }; vaz = vel = 0; document.querySelectorAll('nav button').forEach(b => b.classList.toggle('on', b.dataset.k === k)); }
  function loop(t) {
    requestAnimationFrame(loop);
    if (goal) { const f = Math.max(0, Math.min(1, (t - goal.t0) / 1300)), e = f < .5 ? 4 * f ** 3 : 1 - (2 - 2 * f) ** 3 / 2, { a, b } = goal; for (const k of ['az', 'el', 'h', 'z', 'd', 'f']) s[k] = mix(a[k], b[k], e); for (const k of ['t', 'off', 'box', 'ctr', 'pp']) s[k] = a[k].map((v, i) => mix(v, b[k][i], e)); if (f >= 1) goal = null; need = true; }
    if (!P.size && Math.abs(vaz) + Math.abs(vel) > 1e-4) { turn(vaz, vel); vaz *= .94; vel *= .94; }
    if (need) { place(); R.render(sc, cam); need = false; }
  }
  const turn = (a, e) => { s.az += a; s.el = Math.max(-.12, Math.min(1.45, s.el + e)); need = true; }, P = new Map(); let d0, z0, m0;
  const two = () => { const [a, b] = [...P.values()]; return [Math.hypot(a.x - b.x, a.y - b.y), (a.x + b.x) / 2, (a.y + b.y) / 2]; };
  const zoom = (z, x, y) => { z = Math.max(.14, Math.min(1.6, z)); const r = s.z / z, ax = x - vw / 2, ay = y - vh / 2; s.off = [(s.off[0] + ax) * r - ax, (s.off[1] + ay) * r - ay]; s.z = z; lim(); need = true; };
  const lim = () => { const q = 1 / s.z; s.off = [Math.max(-vw * q * .6, Math.min(vw * q * .6, s.off[0])), Math.max(-vh * q * .6, Math.min(vh * q * .6, s.off[1]))]; };
  cv.addEventListener('pointerdown', e => { try { cv.setPointerCapture(e.pointerId); } catch (x) { } P.set(e.pointerId, { x: e.clientX, y: e.clientY }); goal = null; vaz = vel = 0; $('hint').classList.add('off'); if (P.size === 2) { m0 = two(); d0 = m0[0]; z0 = s.z; } });
  cv.addEventListener('pointermove', e => { const p = P.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; if (P.size === 1) { const g = Math.min(1, .35 + .65 * s.z); vaz = -dx * .0062 * g; vel = dy * .0048 * g; turn(vaz, vel); } else if (P.size === 2) { const q = two(); s.off = [s.off[0] - q[1] + m0[1], s.off[1] - q[2] + m0[2]]; zoom(z0 * d0 / Math.max(20, q[0]), q[1], q[2]); m0 = q; } });
  const up = e => P.delete(e.pointerId); cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('wheel', e => { e.preventDefault(); goal = null; zoom(s.z * Math.exp(e.deltaY * .001), e.clientX, e.clientY); }, { passive: false });
  document.querySelectorAll('nav button').forEach(b => b.onclick = () => go(b.dataset.k));
  window.V = { s, F, U, go, set(o) { goal = null; vaz = vel = 0; Object.assign(s, cp({ ...s, ...o })); place(); R.render(sc, cam); }, R, cam, info: () => R.info.render };
  $('load').remove(); requestAnimationFrame(loop);
})().catch(e => { document.getElementById('load').textContent = '没能打开：' + e.message; });
