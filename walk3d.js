// 书房和藏品室：真正的立体模型（tools/desk 生成），贴的是按原图重画、补过细节的画。
// 两间房共用一个画布和一套走动、点选的程序；各自的尺寸、家具、展品写在 SPEC 里。
// 正对时每一点都落在原图的位置上；转开以后是真实透视。
// 加载失败时退回 room3d.js 里的旧版房间。
(function () {
  const T = window.THREE, old = window.Room3D;
  if (!T || !old) return;
  // R、cv：共用的画布；G：正在看的这间房；S_：这间房的 SPEC
  let hooks = {}, host, R, cv, G = null, S_ = null, on = false, paused = false, oldReady = false; const rooms = {}, coarse = matchMedia('(pointer: coarse)').matches;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, e) => a + (b - a) * e, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
  // 展品在房间里的位置（米）：左右、前后（0 是后墙，负数朝外）、高；要看清的宽和高；从哪一侧看
  const GITEM = {
    flag: [-3.56, -.35, 1.5, .8, 1.9, .3], microscope: [-2.62, -.38, 1.1, .6, .7, .25], bottles: [-2.1, -.15, 1.66, .8, .95, .15],
    diorama_oxygen: [-1.12, -.3, 1.22, .85, .85, .12], diorama_cambrian: [-.24, -.3, 1.22, .85, .85, .12], diorama_dinosaur: [.64, -.3, 1.22, .85, .85, -.12], diorama_agriculture: [1.47, -.3, 1.22, .85, .85, -.12],
    shell: [2.45, -.27, 1.52, .45, .5, .15], knife_coin: [2.9, -.27, 1.55, .4, .5, .15], copper_coin: [3.35, -.27, 1.55, .4, .5, 0], gold_coin: [3.79, -.27, 1.55, .4, .5, -.12], paper_money: [4.22, -.27, 1.52, .5, .5, -.15],
    warfare: [3.3, -.34, .76, 1.25, .7, -.1], mona_lisa: [2.78, -.05, 2.72, .8, .95, 0], cave_painting: [3.92, -.05, 2.72, 1.25, 1, 0], flying_machine: [.5, -1, 2.72, 2.4, 1, .35],
    crown: [4.68, -.75, 1.42, .4, .5, -.7], telescope: [4.6, -.8, .88, .45, .55, -.7], thinker: [4.47, -1.42, .92, .5, .65, -.6], arch: [-3.9, -1.25, 1.45, 1.3, 1.6, 1.1],
  };
  const EYE = 1.68;
  // 人能站的地方：家具前沿以外、四面墙以内。E 是 [左右, 高, 前后]，前后是正数朝外
  const front = x => x > 3.75 ? -2.05 : -.95;
  const SPEC = {
    gallery: {
      tex: ['room', 'item'], low: .55, high: 2.7, top: 2.6, dip: .1, wide: 2.6, far: 7, items: () => GITEM, 
      inside(E) { E[0] = clamp(E[0], -3.45, 4.4); E[2] = clamp(E[2], -front(E[0]), 6.9); },
      out: E => E[2] > 6.88, faceOut: 0, enter: p => [clamp(p.wall ? p.wall[0] : 0, -3, 3.6), -4.6],
      floor: (X, Y) => X > -3.9 && X < 4.7 && Y > -7.3 && Y < front(X) + .35,
      side: (E, v, o) => {
        if (v.z < 0) { const X = E.x - v.x * E.z / v.z; if (X > -3.95 && X < 4.8) o.wall = [X, -1.9]; }
        if (v.x < 0) { const t = (-3.9 - E.x) / v.x, Y = -(E.z + v.z * t), h = E.y + v.y * t; o.door = Y < -.25 && Y > -1.9 && h > -.05 && h < 2.75; }   // 拱门的门洞
      },
    },
    study: {
      tex: ['room', 'paper', 'item'], low: .5, high: 3.3, top: 3.6, dip: .16, wide: 1, far: 5, items: () => G.S.items,
      // 墙：地面的多边形往里收；桌椅、地球仪、沙发：绕开走
      inside(E) {
        for (let n = 0; n < 3; n++) {
          for (const [a, b, c, d] of BLOCK) { const x = E[0], y = -E[2]; if (x > a && x < c && y > b && y < d) { const m = [x - a, c - x, y - b, d - y], i = m.indexOf(Math.min(...m)); if (i < 2) E[0] = i ? c : a; else E[2] = -(i === 3 ? d : b); } }
          for (const [x, y, q] of ROUND) { const dx = E[0] - x, dy = -E[2] - y, l = Math.hypot(dx, dy) || 1e-3; if (l < q) { E[0] = x + dx / l * q; E[2] = -(y + dy / l * q); } }
          const P = G.S.plan, k = P.length; for (let i = 0; i < k; i++) { const [ax, ay] = P[i], [bx, by] = P[(i + 1) % k], l = Math.hypot(bx - ax, by - ay), nx = (by - ay) / l, ny = -(bx - ax) / l, t = (E[0] - ax) * nx + (-E[2] - ay) * ny - .24; if (t < 0) { E[0] -= nx * t; E[2] += ny * t; } }
        }
      },
      out: E => E[2] > 1.76, faceOut: 0, enter: p => p.wall && p.wall[1] > 1.2 ? [clamp(p.wall[0], -1.3, 1.1), 1.15] : p.floor && p.floor[0] > 1.2 ? [1.42, .1] : [-1.42, .1],
      floor: (X, Y) => inPlan(X, Y),
      side: (E, v, o) => {
        let best = 1e9; for (const n in G.S.walls) { const w = G.S.walls[n]; if (n === 'ceil') continue; const nx = w.n[0], nz = -w.n[1], d = v.x * nx + v.z * nz; if (d >= -1e-6) continue; const t = ((w.p[0] - E.x) * nx + (-w.p[1] - E.z) * nz) / d; if (t <= 0 || t > best) continue; const X = E.x + v.x * t, Y = -(E.z + v.z * t), h = E.y + v.y * t; if (h < 0 || h > 3.95 || !inPlan(X + w.n[0] * .02, Y + w.n[1] * .02)) continue; best = t; o.wall = [X + w.n[0] * .95, Y + w.n[1] * .95]; o.door = n === 'front' && X > -.5 && X < 1.25 && h < 3; }
      },
    },
  };
  const BLOCK = [[-1.16, -.88, 1.16, .9], [-1.1, -1.42, .5, -.3]], ROUND = [[2.08, -.75, .6], [1.78, 1.72, .56]];
  const inPlan = (x, y) => { const P = G.S.plan, k = P.length; for (let i = 0; i < k; i++) { const [ax, ay] = P[i], [bx, by] = P[(i + 1) % k]; if ((x - ax) * (by - ay) - (y - ay) * (bx - ax) < 0) return false; } return true; };
  const inside = E => { S_.inside(E); E[1] = clamp(E[1], S_.low, S_.high); return E; };

  const VERT = 'attribute vec2 home; attribute float hd; uniform float k; uniform vec4 hs; varying vec2 v; varying vec2 hv; varying float wz; void main(){ v = uv; hv = home; wz = position.z; vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.); vec2 h = (home - hs.xy) * hs.zw; p.xy = mix(p.xy, h * p.w, k); float d = max(.3, mix(p.w, hd, k)); p.z = (projectionMatrix[3][2] / d - projectionMatrix[2][2]) * p.w; gl_Position = p; }';
  // 书房的光：原画自带的灯火 ＋ 从花窗进来的天光、日光。玻璃的地方留空，透出后面那层天空
  const GLASS = [.00048828, .57194852, .53735352, .6477317], WX = window.Weather;   // 花窗在贴图里的位置（tools/desk/glass.py 会打印）
  const VERT2 = VERT.replace('varying float wz;', 'varying float wz; varying vec3 wp;').replace('wz = position.z;', 'wz = position.z; wp = position;');
  const lit = win => 'uniform sampler2D map, glass, shade; uniform vec4 rect; uniform vec3 amb, win, sun, sd, eye; uniform float lamp; uniform mat4 sm; varying vec2 v; varying vec3 wp;' +
    'float dep(vec2 p){ return dot(texture2D(shade, p), vec4(1., 1./255., 1./65025., 1./16581375.)); }' +
    'void main(){ vec4 c = texture2D(map, v); if (c.a < .5) discard; vec3 b = pow(c.rgb, vec3(GAM)); float m = 0.;' +
    (win ? 'vec2 g = (v - rect.xy) / (rect.zw - rect.xy); if (g.x > 0. && g.x < 1. && g.y > 0. && g.y < 1.) { m = smoothstep(.25, .75, texture2D(glass, g).r); float q = max(0., b.b - max(b.r, b.g * .92)); b -= vec3(-.25, .1, 1.) * q; }' : '') +
    'vec3 dx = dFdx(wp), dy = dFdy(wp), N = normalize(cross(dx, dy) + 1e-9), V = eye - wp; if (dot(N, V) < 0.) N = -N;' +
    'vec3 L = vec3(2.617, 2.05, -1.4) - wp; float d2 = dot(L, L); L /= sqrt(d2); float k = (.72 * max(0., dot(N, L)) + .28 * (.5 + .5 * dot(N, L))) * (.25 + .75 * max(0., dot(L, vec3(.919, 0., -.394)))) / (1.6 + d2);' +
    'float s = 0.; if (dot(sun, sun) > 1e-4) { vec4 q = sm * vec4(wp + N * .012, 1.); vec3 p = q.xyz * .5 + .5; float nl = max(0., dot(N, sd)); if (nl > 0. && p.x > .002 && p.x < .998 && p.y > .002 && p.y < .998) { for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) s += step(p.z - .0022, dep(p.xy + vec2(i, j) * TEXEL)); s *= nl / 9.; } }' +
    // 画里的暗部带着夜色，提亮时把底色还原出来，黄味收一点
    'float y = dot(b, vec3(.3, .59, .11)); vec3 a = b * (pow(y + .004, -.42)); a = mix(vec3(dot(a, vec3(.3, .59, .11))), a, .86) * vec3(.95, 1., 1.06);' +
    'vec3 o = b * lamp + a * (amb + win * k * .42 + sun * s * .62); o = o / (1. + max(vec3(0.), o - .72) * .8); gl_FragColor = vec4(o * (1. - m), 1. - m); }';
  const DEEP = win => 'uniform sampler2D map, glass; uniform vec4 rect; varying vec2 v; void main(){ if (texture2D(map, v).a < .5) discard;' + (win ? 'vec2 g = (v - rect.xy) / (rect.zw - rect.xy); if (g.x > 0. && g.x < 1. && g.y > 0. && g.y < 1. && texture2D(glass, g).r > .5) discard;' : '') + 'vec4 e = fract(gl_FragCoord.z * vec4(1., 255., 65025., 16581375.)); gl_FragColor = e - e.yzww * vec4(1./255., 1./255., 1./255., 0.); }';
  const SUN = new T.Vector3(.70, .56, -.45).normalize();
  // 日光的影子：站在太阳那里看一眼屋子，记下最先挡住光的东西。屋子不会动，所以只要算一次
  function sunlight(g) {
    if (g.shadow) return; const n = coarse ? 1536 : 2048, rt = new T.WebGLRenderTarget(n, n, { minFilter: T.NearestFilter, magFilter: T.NearestFilter }), c = new T.OrthographicCamera(-1.75, 1.75, 1.75, -1.75, .1, 13), at = new T.Vector3(2.617, 2.05, -1.4);
    c.position.copy(at).addScaledVector(SUN, 5); c.lookAt(at); c.updateMatrixWorld(); c.updateProjectionMatrix(); const was = g.all.map(o => o.visible); g.all.forEach(o => { o.visible = true; o.material = o.userData.deep; });
    R.setRenderTarget(rt); R.setClearColor(0xffffff, 1); R.clear(); R.render(g.sc, c); R.setRenderTarget(null); R.setClearColor(0, 1); g.all.forEach((o, i) => { o.visible = was[i]; o.material = o.userData.m; });
    g.shadow = rt; g.L.shade.value = rt.texture; g.L.sm.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse);
  }
  function light(g) { const w = WX.cur, L = g.L; for (const k of ['amb', 'win', 'sun']) L[k].value.set(...w[k]); L.lamp.value = w.lamp; if (w.sun[0] > .001) sunlight(g); }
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
  function canvas() {
    if (R) return; cv = document.createElement('canvas'); cv.id = 'gallery3d'; host.prepend(cv);
    R = new T.WebGLRenderer({ canvas: cv, antialias: true, alpha: true, powerPreference: 'high-performance' }); R.outputEncoding = T.LinearEncoding; R.setClearColor(0x000000, 1);
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); lost = setTimeout(() => { for (const n in SPEC) SPEC[n].broken = true; hooks.fail && hooks.fail(); }, 4000); });
    cv.addEventListener('webglcontextrestored', () => { clearTimeout(lost); need = true; wake(); });
    bind(); addEventListener('resize', () => { if (!G) return; size(); if (G.goal) { G.goal.ok(); G.goal = null; } if (G.view === undefined) G.s = home(); else G.s.box = lens(); need = true; wake(); }); document.addEventListener('visibilitychange', () => { need = true; wake(); });
  }
  let lost = 0;
  const VER = (window.ROOM3D_CONFIG || {}).ver || '1';   // 房间文件的版本：换了模型或贴图就改 room3d_config.js 里的 ver
  const get = async (f, k) => { const r = await fetch('room/' + f + '?v=' + VER); if (!r.ok) throw new Error(f + ' ' + r.status); const o = await r[k](); hooks.tick && hooks.tick(); return o; };
  // 模型文件取压缩过的（小一半多），太旧的浏览器不会解压，就取原文件
  const ZIP = 'DecompressionStream' in window, unzip = b => { const u = new Uint8Array(b); return ZIP && u[0] === 31 && u[1] === 139 ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b; };
  const files = n => [n + '3d.json', n + '3d.bin' + (ZIP ? '.gz' : ''), ...SPEC[n].tex.map(t => n + '3d_' + t + (coarse ? '_m' : '') + '.webp')];
  async function build(NAME) {
    const sp = SPEC[NAME], F = files(NAME), img = async f => { const b = await get(f, 'blob'); try { return await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); } catch (e) { return new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = URL.createObjectURL(b); }); } };
    const [J, bin, ...im] = await Promise.all([get(F[0], 'json'), get(F[1], 'arrayBuffer').then(unzip), ...F.slice(2).map(img)]), S = J.scene; canvas();
    if (Math.max(...im.map(a => a.height)) > R.capabilities.maxTextureSize) throw new Error('贴图超过这台设备的上限');
    const tx = i => { const t = new T.Texture(i); t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); t.flipY = false; t.premultiplyAlpha = false; t.needsUpdate = true; return t; }, ts = {}; sp.tex.forEach((t, i) => ts[t] = tx(im[i]));
    const lamps = NAME === 'study' && WX, gls = lamps && await img('study3d_glass.png'), L = lamps && { glass: { value: Object.assign(tx(gls), { anisotropy: 4 }) }, rect: { value: new T.Vector4(...GLASS) }, shade: { value: null }, sm: { value: new T.Matrix4() }, sd: { value: SUN }, eye: { value: new T.Vector3() }, lamp: { value: 1 }, amb: { value: new T.Vector3() }, win: { value: new T.Vector3() }, sun: { value: new T.Vector3() } };
    const U = { k: { value: 1 }, hs: { value: new T.Vector4() } }, sc = new T.Scene(), groups = [], all = [];
    const un = (o, n, lo, hi, m) => { const q = new Uint16Array(bin, o, n * m), r = new Float32Array(n * m); for (let i = 0; i < r.length; i++) r[i] = lo[i % m] + q[i] / 65535 * (hi[i % m] - lo[i % m]); return r; };
    for (const M of J.mesh) {
      const p = un(M.pos, M.n, M.lo, M.hi, 3); for (let i = 0; i < p.length; i += 3) { const y = p[i + 1]; p[i + 1] = p[i + 2]; p[i + 2] = -y; }
      const at = { position: new T.BufferAttribute(p, 3), uv: new T.BufferAttribute(un(M.uv, M.n, [0, 0], [1, 1], 2), 2), home: new T.BufferAttribute(un(M.hm, M.n, M.hlo, M.hhi, 2), 2), hd: new T.BufferAttribute(new Float32Array(bin, M.hd, M.n), 1) };
      for (const n in M.idx) {
        const g = new T.BufferGeometry(); for (const k in at) g.setAttribute(k, at[k]); g.setIndex(new T.BufferAttribute(new Uint32Array(bin, M.idx[n][1], M.idx[n][0]), 1));
        const w = S.walls[n], un = { map: { value: ts[M.tex] }, k: U.k, hs: U.hs }, side = w ? T.FrontSide : T.DoubleSide;
        const m = new T.ShaderMaterial({ side, uniforms: un, vertexShader: VERT, fragmentShader: 'uniform sampler2D map; varying vec2 v; varying float wz; void main(){ vec4 c = texture2D(map, v); if (c.a < .5' + (NAME === 'gallery' && n === 'right' ? ' || wz > 2.12' : '') + ') discard; gl_FragColor = vec4(pow(c.rgb, vec3(' + S.gam.toFixed(3) + ')), 1.); }' });
        if (lamps) { Object.assign(un, L); m.vertexShader = VERT2; m.fragmentShader = lit(M.tex === 'room').replace('GAM', S.gam.toFixed(3)).replace('TEXEL', coarse ? '.00075' : '.0006'); m.blending = T.NoBlending; m.extensions.derivatives = true; }
        // 点选用：把“这一点在原图的哪里”画出来（各 12 位）
        const id = new T.ShaderMaterial({ side, uniforms: un, vertexShader: VERT, blending: T.NoBlending, fragmentShader: 'uniform sampler2D map; varying vec2 v; varying vec2 hv; void main(){ if (texture2D(map, v).a < .5) discard; vec2 p = floor(clamp(hv + 700., 0., 4095.)); gl_FragColor = vec4(255., floor(p.x / 16.), mod(p.x, 16.) * 16. + floor(p.y / 256.), mod(p.y, 256.)) / 255.; }' });
        const o = new T.Mesh(g, m); o.frustumCulled = false; o.userData = { m, id, deep: lamps && new T.ShaderMaterial({ side: T.DoubleSide, uniforms: un, blending: T.NoBlending, vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: DEEP(M.tex === 'room') }) }; sc.add(o); all.push(o); if (n === 'front') groups.push(o);
        if (NAME === 'gallery' && n === 'ceil') { const m2 = m.clone(); m2.side = T.DoubleSide; m2.uniforms = { map: { value: ts.room }, k: { value: 0 }, hs: U.hs }; const o2 = new T.Mesh(g, m2); o2.scale.z = -1; o2.position.z = 7.4; o2.frustumCulled = false; o2.userData = { m: m2, id: BLANK }; sc.add(o2); all.push(o2); }
      }
    }
    if (NAME === 'gallery') behind(S, ts.room, sc, all, U);
    if (lamps) { await WX.init(cv, VER); WX.onchange = () => { need = true; wake(); }; }
    const c = S.cam;
    const g = { NAME, L, ts, S, U, sc, groups, all, W: c.box[0], H: c.box[1], cam: new T.PerspectiveCamera(30, 1, .25, 60), home: { t: [c.t[0], c.t[2], -c.t[1]], d: c.d, az: c.az, el: c.el, f: c.f, off: [0, 0], h: 1, z: 1, pp: [c.px, c.py] }, wide: c, view: undefined, goal: null, extra: 0 };
    return g;
  }
  const orbit = s => { const ce = Math.cos(s.el), t = G.home.t, d = G.home.d; return [t[0] + d * ce * Math.sin(s.az), t[1] + d * Math.sin(s.el), t[2] + d * ce * Math.cos(s.az)]; };
  // 横屏的书房：原图是竖的，铺不满，所以总览就站在屋里、门前看过去
  // 总览时镜头最多抬到 S_.top 这么高：永远在天花板下面，看不到屋顶上面去
  const roof = () => Math.max(G.home.el, Math.asin(clamp((S_.top - G.home.t[1]) / G.home.d, -1, 1)));
  const roomy = () => G.NAME === 'study' && innerWidth >= innerHeight;
  const home = () => { if (roomy()) return stand([.3, 2.45, 1.85], 0, .3); const tall = innerWidth < innerHeight, c = G.wide; return cp({ sh: 0, az: G.home.az, el: G.home.el, f: c.f, off: [0, 0], h: 1, z: 1, pp: G.home.pp, E: orbit(G.home), box: tall ? c.boxp : c.box, ctr: tall ? c.ctrp : c.ctr }); };
  const cp = o => ({ ...o, E: [...o.E], off: [...o.off], box: [...o.box], ctr: [...o.ctr], pp: [...o.pp] });
  // 走动时的眼睛：竖屏上下看得宽一些，横屏接近人眼
  const vfov = () => innerWidth < innerHeight ? 1.25 : .98, lens = () => [1, 2200 * Math.tan(vfov() / 2)];
  const stand = (E, az, el, z, lean) => ({ sh: 0, E: lean ? [...E] : inside([...E]), az, el, f: 1100, off: [0, 0], h: 0, z: z || 1, pp: [0, 0], ctr: [0, 0], box: lens() });
  // 站到一件展品面前：眼睛对着它，远近按它的大小来；走不到那么近的，就凝神细看（镜头收拢）
  function face(key) {
    const I = S_.items()[key], tv = Math.tan(vfov() / 2), th = tv * innerWidth / innerHeight;
    if (Array.isArray(I)) {
      const [x, y, z, w, h, a] = I, want = 1.2 * Math.max(w / 2 / th, h / 2 / tv), high = z > 2.3, e = high ? w > 2 ? 1.7 : 2.45 : clamp(z + .4, 1.05, 1.7);
      const flat = Math.sqrt(Math.max(high ? w > 2 ? 5 : 2.2 : .2, want * want - (e - z) * (e - z))), E = inside([x + flat * Math.sin(a), e, -y + flat * Math.cos(a)]), dx = E[0] - x, dz = E[2] + y, D = Math.hypot(dx, dz);
      return stand(E, Math.atan2(dx, dz), Math.atan2(e - z, D), clamp(want / Math.hypot(D, e - z), .3, 1));
    }
    // 书房：顺着这件东西的正面方向退开；桌上的东西俯身去看
    const [x, y, z] = I.at, n = I.n, want = 1.12 * Math.max(I.w / 2 / th, I.h / 2 / tv), D = clamp(want, .42, I.lean ? 2.1 : 2.6); let E = [x + n[0] * D, clamp(z + n[2] * D, .55, 3.3), -(y + n[1] * D)]; if (!I.lean) E = inside(E);
    const dx = E[0] - x, dz = E[2] + y, f = Math.hypot(dx, dz), b = stand(E, Math.atan2(dx, dz), Math.atan2(E[1] - z, f), clamp(want / Math.hypot(f, E[1] - z), .3, 1), I.lean); return b;
  }

  let vw = 1, vh = 1, need = true, raf = 0, vx = 0, vy = 0, ratio = 2.5, slow = 0, last = 0;
  function size() { vw = innerWidth; vh = innerHeight; R.setPixelRatio(Math.min(devicePixelRatio || 1, ratio)); R.setSize(vw, vh, false); need = true; wake(); }
  const fit = () => { const s = G.s; return (vw / vh > s.box[0] / s.box[1] ? vh / s.box[1] : vw / s.box[0]) / s.z; };
  function place() {
    const s = G.s, q = fit(), a = s.az, e = s.el, ce = Math.cos(e), n = .25, cam = G.cam; if (G.view === undefined && !G.goal && !roomy()) { s.sh = .5 * (s.off[0] / q) * S_.far / s.f; s.E = orbit(s); s.E[0] += s.sh; } const b = s.bob || 0; cam.position.set(s.E[0], s.E[1] + b, s.E[2]); cam.lookAt(s.E[0] - ce * Math.sin(a), s.E[1] + b - Math.sin(e), s.E[2] - ce * Math.cos(a)); cam.updateMatrixWorld();
    const X = s.ctr[0] - s.pp[0] + s.off[0] / q - s.sh * s.f / S_.far, Y = s.ctr[1] - s.pp[1] + s.off[1] / q, k = n / s.f, hw = vw / q / 2, hh = vh / q / 2; cam.projectionMatrix.makePerspective((X - hw) * k, (X + hw) * k, (hh - Y) * k, (-hh - Y) * k, n, 60); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    const dev = Math.max(0, 1 - Math.hypot(wrap(a - G.home.az), (e - G.home.el) * 1.2, s.sh * .5) / .42); G.U.k.value = s.h * dev * dev * (3 - 2 * dev); G.U.hs.value.set(s.ctr[0] + s.off[0] / q, s.ctr[1] + s.off[1] / q, 2 * q / vw, -2 * q / vh);
    for (const g of G.groups) g.visible = cam.position.z < 2.05;   // 朝外那面墙：人在屋里才有
  }
  function loop(t) {
    raf = 0; if (!on || paused || document.hidden) return; const s = G.s, dt = t - last; last = t;
    if (G.goal) {
      const { a, b, t0, ms, steps, ok } = G.goal, f = clamp((t - t0) / ms, 0, 1), e = f * f * (3 - 2 * f); for (const k of ['az', 'el', 'z', 'f', 'sh']) s[k] = mix(a[k], b[k], e); for (const k of ['E', 'off', 'box', 'ctr', 'pp']) s[k] = a[k].map((v, i) => mix(v, b[k][i], e));
      s.h = b.h ? b.h * clamp((f - .7) / .3, 0, 1) : a.h * clamp(1 - f / .3, 0, 1); s.bob = .022 * Math.sin(f * Math.PI) * Math.sin(e * steps * Math.PI * 2);   // 走路时一步一步的轻微起伏
      if (G.goal.way) { const [x, z] = along(G.goal.way, e); s.E[0] = x; s.E[2] = z; } else if (!b.h && !a.h && G.NAME === 'gallery') inside(s.E); need = true; if (f >= 1) { s.bob = 0; G.goal = null; ok(); }
    }
    if (!P.size && Math.abs(vx) + Math.abs(vy) > .05) { drag(vx, vy); vx *= .9; vy *= .9; }
    const drew = need; if (G.L && WX.step(t)) need = true;
    if (need) { place(); if (G.L) { G.L.eye.value.copy(G.cam.position); light(G); } R.render(G.sc, G.cam); need = false; if (dt < 300) { slow = slow * .95 + (dt > 34 ? .05 : 0); if (slow > .6 && ratio > 1.25) { ratio *= .8; slow = 0; size(); } } }
    if (G.L) WX.draw(G.cam, t, drew, vw, vh, R.getPixelRatio());
    raf = requestAnimationFrame(loop);
  }
  // 绕开家具的路线：起点、终点之间穿过桌子时，从最近的桌角绕过去，再把拐弯磨圆
  function route(A, B) {
    if (G.NAME !== 'study') return null; const boxes = BLOCK.map(([a, b, c, d]) => [a - .02, -d - .02, c + .02, -b + .02]), hit = (p, q) => { for (let i = 1; i < 40; i++) { const x = mix(p[0], q[0], i / 40), z = mix(p[1], q[1], i / 40); if (boxes.some(b => x > b[0] + .05 && x < b[2] - .05 && z > b[1] + .05 && z < b[3] - .05)) return true; } return false; };
    if (!hit(A, B)) return null; const N = [A, [-1.34, -1.06], [1.34, -1.06], [1.34, .5], [.78, 1.6], [-1.32, 1.6], B], D = N.map(() => 1e9), from = [], done = []; D[0] = 0;
    for (;;) { let k = -1; D.forEach((d, i) => { if (!done[i] && d < 1e9 && (k < 0 || d < D[k])) k = i; }); if (k < 0) return null; if (k === N.length - 1) break; done[k] = 1; N.forEach((q, i) => { if (done[i] || k && i < N.length - 1 && hit(N[k], q)) return; const lean = hit(N[k], q) ? 2.5 : 1, d = D[k] + Math.hypot(q[0] - N[k][0], q[1] - N[k][1]) * lean; if (d < D[i]) { D[i] = d; from[i] = k; } }); }
    let P = []; for (let k = N.length - 1; k !== undefined; k = from[k]) P.unshift(N[k]); if (P.length < 3) return null;
    for (let n = 0; n < 3; n++) { const Q = [P[0]]; for (let i = 0; i < P.length - 1; i++) Q.push([mix(P[i][0], P[i + 1][0], .25), mix(P[i][1], P[i + 1][1], .25)], [mix(P[i][0], P[i + 1][0], .75), mix(P[i][1], P[i + 1][1], .75)]); Q.push(P[P.length - 1]); P = Q; }
    const L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); return { P, L, len: L[L.length - 1] };
  }
  function along(w, e) { const d = e * w.len; let i = 1; while (i < w.L.length - 1 && w.L[i] < d) i++; const t = clamp((d - w.L[i - 1]) / Math.max(1e-6, w.L[i] - w.L[i - 1]), 0, 1); return [mix(w.P[i - 1][0], w.P[i][0], t), mix(w.P[i - 1][1], w.P[i][1], t)]; }
  function wake() { if (!raf && on && !paused) { last = performance.now(); raf = requestAnimationFrame(loop); } }

  // 全景：左右拖是沿着房间走，走到头再拖就是转身；走近以后：拖动就是绕着看
  const P = new Map();
  function drag(dx, dy) {
    const s = G.s, g = Math.min(1, .35 + .65 * s.z); need = true;
    if (G.view !== undefined || roomy()) { const k = vfov() / vh * 1.15 * s.z; s.az += dx * k; s.el = clamp(s.el - dy * k, -1.3, 1.3); return; }   // 走进来以后：拖动就是转头
    if (G.view === undefined) {
      const q = fit(), half = vw / q / 2, x = -dx / q, pos = s.ctr[0] + s.off[0] / q, lo = half - 30, hi = G.W - half + 30;
      if (hi > lo) s.off[0] += (clamp(pos + x, Math.min(lo, pos), Math.max(hi, pos)) - pos) * q;   // 画面装不下整间屋子：沿着展柜横着走，从拱门一直到右角
      else { G.extra = clamp(G.extra + x * q * .0045, -.3, .3); s.az = G.home.az + G.extra; }      // 横屏全景：左右侧身看
    }
    s.el = clamp(s.el + dy * .004 * g * (Math.abs(dy) < Math.abs(dx) ? .25 : 1), G.home.el - S_.dip, roof());
  }
  // 往前（r>1）或往后迈步；前面有柜子挡住时改为凑近细看
  function step(r, x0, y0) {
    const s = G.s, m = Math.log(r) * 2.4; need = true; if (G.view === undefined) { if (m < 0) return; hooks.view && hooks.view(true); }
    if (m < 0 && s.z < 1) { s.z = Math.min(1, s.z / r); return; }
    if (m > 0 && x0 !== undefined) { const t = Math.min(1, m * .8), k = 2 * Math.tan(vfov() / 2) * s.z / vh; s.az -= Math.atan((x0 - vw / 2) * k) * t; s.el = clamp(s.el + Math.atan((y0 - vh / 2) * k) * t, -1.15, 1.15); }   // 朝手指所在的东西走
    const x = s.E[0], z = s.E[2]; s.E[0] -= Math.sin(s.az) * m; s.E[2] -= Math.cos(s.az) * m; const out = m < 0 && S_.out(s.E); ease(s, x, z);
    const went = Math.hypot(s.E[0] - x, s.E[2] - z); if (m > 0 && went < m * .35) s.z = Math.max(Math.min(s.z, .45), s.z / r); else s.E[1] = mix(s.E[1], EYE, Math.min(1, went * .5));
    G.view = 'walk'; if (out && Math.abs(wrap(s.az)) < .9) leave(null);   // 退到门口再退，就回到全景
  }
  // 从俯身看桌面的姿势离开时，慢慢退回能站的地方，不猛地一跳
  function ease(s) { const a = [...s.E]; inside(s.E); const d = Math.hypot(a[0] - s.E[0], a[2] - s.E[2]); if (d > .12) for (const i of [0, 2]) s.E[i] = mix(a[i], s.E[i], .12 / d); }
  function side(dx, dy) { const s = G.s, k = .0042 * s.z; s.E[0] -= Math.cos(s.az) * dx * k; s.E[2] += Math.sin(s.az) * dx * k; s.E[1] += dy * k * .7; ease(s); if (G.view === undefined) hooks.view && hooks.view(true); G.view = 'walk'; need = true; }
  const leave = to => { hooks.view && hooks.view(!!to); go(to); };
  const enter = (x, y) => { const p = ray(x, y); leave(S_.enter(p)); };
  function bind() {
    let d0, z0, m0, sx, sy, moved, t0; cv.style.touchAction = 'none';
    const two = () => { const [a, b] = [...P.values()]; return [Math.hypot(a.x - b.x, a.y - b.y), (a.x + b.x) / 2, (a.y + b.y) / 2]; };
    const zoom = (z, x, y) => { if (z < .88) return enter(x, y); const s = G.s, q0 = fit(), max = Math.min(S_.wide, vw < vh ? 2.6 : 1.3); s.z = clamp(z, 1, max); const q = fit(); s.off = [s.off[0] * q / q0, s.off[1] * q / q0]; need = true; };
    cv.addEventListener('pointerdown', e => { try { cv.setPointerCapture(e.pointerId); } catch (x) {} P.set(e.pointerId, { x: e.clientX, y: e.clientY }); vx = vy = 0; if (P.size === 1) { sx = e.clientX; sy = e.clientY; moved = false; t0 = performance.now(); } else if (P.size === 2) { m0 = two(); d0 = m0[0]; z0 = G.s.z; moved = true; } wake(); });
    cv.addEventListener('pointermove', e => {
      const p = P.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; if (G.goal) { if (P.size === 2) { m0 = two(); d0 = m0[0]; z0 = 1; } return; }
      if (P.size === 1) { if (!moved && Math.hypot(p.x - sx, p.y - sy) < 8) return; moved = true; vx = clamp(vx * .5 + dx * .5, -24, 24); vy = clamp(vy * .5 + dy * .5, -24, 24); drag(dx, dy); }
      else if (P.size === 2) { const q = two(); if (G.view === undefined && !roomy()) zoom(z0 * d0 / Math.max(20, q[0]), q[1], q[2]); else { step(Math.max(20, q[0]) / Math.max(20, m0[0]), q[1], q[2]); if (!G.goal) side(q[1] - m0[1], q[2] - m0[2]); } m0 = q; }
    });
    const up = e => { if (!P.delete(e.pointerId) || P.size) return; if (!moved && e.type === 'pointerup' && !G.goal) { const h = pick(e.clientX, e.clientY); hooks.tap && hooks.tap(G.NAME, h, performance.now() - t0); } };
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('wheel', e => { e.preventDefault(); if (G.goal) return; const r = Math.exp(clamp(e.deltaY, -120, 120) * .0012); if (G.view === undefined && !roomy()) zoom(G.s.z * r, e.clientX, e.clientY); else step(1 / r, e.clientX, e.clientY); }, { passive: false });
  }
  // 手指指向的地板位置和后墙位置
  function ray(x, y) {
    place(); const E = G.cam.position, v = new T.Vector3(x / vw * 2 - 1, 1 - y / vh * 2, .5).unproject(G.cam).sub(E), o = {};
    if (v.y < 0) { const t = -E.y / v.y, X = E.x + v.x * t, Y = -(E.z + v.z * t); if (S_.floor(X, Y)) o.floor = [X, Y]; }
    S_.side(E, v, o);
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
    G.view = k ? Array.isArray(k) ? 'walk' : k : undefined; G.extra = 0; vx = vy = 0; if (ms === 0) { const o = G.goal; G.goal = null; if (o) o.ok(); G.s = b; need = true; return Promise.resolve(); }
    s.az = b.az + wrap(s.az - b.az); if (G.goal) G.goal.ok(); const way = b.h || s.h ? null : route([s.E[0], s.E[2]], [b.E[0], b.E[2]]), m = way ? way.len : Math.hypot(b.E[0] - s.E[0], b.E[2] - s.E[2]); return new Promise(ok => { G.goal = { a: cp(s), b, way, t0: performance.now(), ms: clamp(800 + m * 380, 900, 3200), steps: Math.round(m / .75), ok }; need = true; wake(); });
  }
  // 已经站在这件展品面前了吗
  function near(k) { if (G.view === k) return true; if (G.view === undefined || !S_.items()[k]) return false; const E = face(k).E, s = G.s; return Math.hypot(E[0] - s.E[0], E[2] - s.E[2]) < .8; }
  // 这一点（原图坐标）落在书房哪件东西上：海报、便条、书、窗……小的优先
  function spot(x, y) {
    const I = S_.items(); let best = null, area = 1e9; if (G.NAME !== 'study') return null;
    for (const k in I) for (const q of I[k].q || []) { let c = false, a = 0; for (let i = 0, j = q.length - 1; i < q.length; j = i++) { const [x1, y1] = q[i], [x2, y2] = q[j]; a += x2 * y1 - x1 * y2; if ((y1 > y) !== (y2 > y) && x < (x2 - x1) * (y - y1) / (y2 - y1) + x1) c = !c; } a = Math.abs(a) / 2; if (c && a < area) { best = k; area = a; } }
    return best;
  }
  const oldInit = () => { if (!oldReady) { oldReady = true; old.init(host, hooks); } };
  const load = n => rooms[n] || (rooms[n] = build(n).catch(e => { console.warn('新版房间没有加载成功，改用旧版', n, e); SPEC[n].broken = true; delete rooms[n]; oldInit(); return old.load(n); }));
  // 手机内存小：离开的那间房把显存让出来，回来时从缓存重新装
  function free(n) { const p = rooms[n]; if (!p) return; delete rooms[n]; p.then(g => { if (!g || !g.all) return; for (const o of g.all) { o.geometry.dispose(); o.userData.m.dispose(); if (o.userData.id !== BLANK) o.userData.id.dispose(); } for (const t in g.ts) { const i = g.ts[t].image; g.ts[t].dispose(); i && i.close && i.close(); } }); }
  const ok3 = n => SPEC[n] && !SPEC[n].broken, mine = () => on && !!G;

  window.Room3D = {
    ...old, near, spot,
    init(h, k) { host = h; hooks = k; },
    load(n) { return ok3(n) ? coarse && G && G.NAME !== n ? Promise.all(files(n).map(f => fetch('room/' + f + '?v=' + VER).then(r => r.blob()))) : load(n) : (oldInit(), old.load(n)); },
    async show(n) {
      if (ok3(n)) {
        if (coarse && G && G.NAME !== n) { const was = G.NAME; on = false; cancelAnimationFrame(raf); raf = 0; G = null; free(was); }
        const g = await load(n);
        if (ok3(n)) { G = g; S_ = SPEC[n]; if (!G.s) { size(); G.s = home(); place(); R.compile(G.sc, G.cam); } on = true; paused = false; if (oldReady) old.pause(true); document.body.classList.add('gallery3d'); size(); await go(null, 0); wake(); return; }
      }
      on = false; document.body.classList.remove('gallery3d'); oldInit(); old.pause(false); return old.show(n);
    },
    goto(k, ms) { return mine() ? go(k, ms) : old.goto(k, ms); },
    pause(v) { if (!mine()) return oldReady ? old.pause(v) : undefined; paused = v; if (!v) { need = true; wake(); } },
    pick(x, y) { return mine() ? pick(x, y) : old.pick(x, y); },
    get model() { return mine(); }, get view() { return mine() ? G.view : old.view; }, get active() { return mine() ? G : old.active; }, get ITEM() { return mine() ? S_.items() : null; },
    stats: () => mine() ? { tris: R.info.render.triangles, ratio: R.getPixelRatio() } : old.stats(),
  };
})();
