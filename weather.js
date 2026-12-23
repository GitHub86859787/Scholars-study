// 书房窗外的天气和时辰。
// 天空画在屋子后面单独一层画布上，从玻璃里透出来；下雨下雪时只重画窗户那一块，屋子不用跟着重画。
// 屋里的光（天光、日光照进来的格子影）由 walk3d.js 用这里给的数算。
window.Weather = (function () {
  const T = window.THREE, KEY = 'study_weather';
  const TIMES = ['day', 'dusk', 'night'], SKIES = ['clear', 'rain', 'snow'];
  // 天：顶、中、地平线；云：亮面、暗面、多少；远山、林子、近树、雾；日月光晕；星星
  // 屋里：amb 漫射、win 窗光、sun 直射、lamp 灯火
  const P = {
    day_clear: { top: [.20, .47, .80], midc: [.47, .71, .90], hor: [.93, .92, .82], cl: [1, .985, .94], cd: [.66, .74, .84], cov: .47, far: [.47, .60, .71], mid: [.33, .50, .36], near: [.15, .29, .17], mist: .34, glow: [1, .90, .66], star: 0, moon: 0, amb: [.66, .67, .68], win: [7.2, 7.6, 8.0], sun: [3.0, 2.5, 1.75], lamp: 0.62 },
    day_rain: { top: [.40, .46, .52], midc: [.54, .60, .64], hor: [.72, .75, .75], cl: [.74, .77, .79], cd: [.42, .47, .53], cov: .86, far: [.47, .54, .59], mid: [.29, .39, .36], near: [.12, .20, .17], mist: .6, glow: [0, 0, 0], star: 0, moon: 0, amb: [.27, .29, .32], win: [3.7, 4.15, 4.6], sun: [0, 0, 0], lamp: 0.86 },
    day_snow: { top: [.60, .67, .74], midc: [.74, .79, .84], hor: [.90, .91, .92], cl: [.93, .95, .97], cd: [.66, .71, .78], cov: .74, far: [.72, .77, .83], mid: [.62, .69, .74], near: [.30, .36, .41], mist: .5, glow: [0, 0, 0], star: 0, moon: 0, amb: [.46, .49, .53], win: [5.7, 6.3, 6.9], sun: [0, 0, 0], lamp: 0.72 },
    dusk_clear: { top: [.17, .25, .46], midc: [.72, .46, .48], hor: [1, .74, .42], cl: [1, .70, .46], cd: [.46, .34, .48], cov: .55, far: [.42, .35, .47], mid: [.24, .24, .32], near: [.09, .11, .16], mist: .34, glow: [1, .60, .26], star: .12, moon: 0, amb: [0.12, 0.088, 0.085], win: [3.0, 1.95, 1.45], sun: [3.1, 1.5, 0.58], lamp: 0.92 },
    dusk_rain: { top: [.17, .21, .30], midc: [.31, .32, .39], hor: [.55, .47, .44], cl: [.52, .46, .48], cd: [.21, .22, .30], cov: .88, far: [.27, .28, .35], mid: [.16, .19, .24], near: [.05, .08, .10], mist: .56, glow: [0, 0, 0], star: 0, moon: 0, amb: [0.045, 0.047, 0.057], win: [1.35, 1.35, 1.55], sun: [0, 0, 0], lamp: 0.97 },
    dusk_snow: { top: [.31, .35, .49], midc: [.53, .50, .60], hor: [.84, .70, .66], cl: [.83, .72, .74], cd: [.42, .42, .54], cov: .7, far: [.50, .50, .62], mid: [.41, .43, .55], near: [.17, .19, .28], mist: .5, glow: [0, 0, 0], star: 0, moon: 0, amb: [0.09, 0.083, 0.098], win: [2.2, 2.0, 2.3], sun: [0, 0, 0], lamp: 0.96 },
    night_clear: { top: [.075, .145, .29], midc: [.17, .285, .44], hor: [.60, .54, .44], cl: [.47, .52, .58], cd: [.12, .19, .30], cov: .42, far: [.13, .21, .31], mid: [.075, .145, .20], near: [.022, .065, .085], mist: .34, glow: [0, 0, 0], star: 1, moon: 1, amb: [0, 0, 0], win: [0.24, 0.36, 0.58], sun: [0.13, 0.2, 0.34], lamp: 1 },
    night_rain: { top: [.04, .065, .11], midc: [.085, .125, .185], hor: [.19, .215, .25], cl: [.20, .24, .30], cd: [.05, .075, .12], cov: .9, far: [.085, .12, .165], mid: [.045, .075, .10], near: [.012, .028, .04], mist: .5, glow: [0, 0, 0], star: 0, moon: 0, amb: [0, 0, 0], win: [.05, .075, .11], sun: [0, 0, 0], lamp: .94 },
    night_snow: { top: [.10, .15, .25], midc: [.19, .26, .38], hor: [.40, .43, .50], cl: [.40, .45, .54], cd: [.13, .18, .28], cov: .66, far: [.25, .32, .43], mid: [.19, .255, .35], near: [.05, .085, .135], mist: .46, glow: [0, 0, 0], star: 0, moon: 0, amb: [0.004, 0.006, 0.01], win: [0.34, 0.46, 0.66], sun: [0, 0, 0], lamp: 1 },
  };
  let time = 'night', sky = 'clear';
  try { const s = (localStorage.getItem(KEY) || '').split('_'); if (TIMES.includes(s[0]) && SKIES.includes(s[1])) [time, sky] = s; } catch (e) {}
  const full = () => ({ ...P[time + '_' + sky], rain: +(sky === 'rain'), snow: +(sky === 'snow') }), copy = p => { const o = {}; for (const k in p) o[k] = Array.isArray(p[k]) ? [...p[k]] : p[k]; return o; };
  let cur = copy(full()), from = null, to = null, t0 = 0, onchange = () => {};
  const mix = (a, b, e) => a + (b - a) * e;

  // ---------- 天空 ----------
  const VS = 'attribute vec2 p; uniform vec3 c0, cx, cy; varying vec3 d; void main(){ d = c0 + cx * p.x + cy * p.y; gl_Position = vec4(p, 0., 1.); }';
  const FS = `precision highp float; varying vec3 d; uniform vec3 E, W0, Tn, Nn; uniform float t, cov, mist, star, moon, rain, snow, px, fine; uniform vec3 top, midc, hor, cl, cd, far, mid, near, glow; uniform sampler2D land, cloud;
  float h1(float n){ return fract(sin(n * 91.3458) * 47453.5453); }
  float h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  // 玻璃上的水珠：小的待着不动，大的一顿一顿往下滑，后面拖一道水痕
  float bead(vec2 p, float s, float k){ vec2 g = p / s, i = floor(g), f = fract(g) - .5; float a = h2(i), b = h2(i + 7.7), c = h2(i + 3.1), life = fract(t * (.05 + .06 * c) + a), r = .32 * b * smoothstep(0., .25, life) * smoothstep(1., .8, life); vec2 o = (vec2(a, c) - .5) * .5; return step(k, b) * smoothstep(r, r * .15, length((f - o) * vec2(1., .82))); }
  float run(vec2 p, float w){ float i = floor(p.x / w), a = h1(i + w * 31.), b = h1(i * 1.7 + 4.); float T = t * (.10 + .16 * b) + a * 9., y = 3.7 - mod(T + .11 * sin(T * 9.) + .05 * sin(T * 23.), 4.2); float x = (fract(p.x / w) - .5) * w + (a - .5) * w * .5 + sin(p.y * 11. + a * 40.) * w * .09;
    float R = w * (.075 + .06 * b), q = p.y - y; float head = smoothstep(R, R * .2, length(vec2(x, q * (q > 0. ? .6 : 1.)))); float tail = step(0., q) * smoothstep(.75, 0., q) * smoothstep(R * .6, 0., abs(x)) * .28; return max(head, tail); }
  float wet(vec2 p){ return max(max(bead(p, .052, .5), bead(p + 5.3, .027, .5) * fine), max(run(p, .125), run(p + 1.9, .083))); }
  float streak(vec2 p, float w, float s, float n){ p.x += p.y * .10; float i = floor(p.x / w), a = h1(i + n), y = fract(p.y * .42 + t * s * (.85 + .3 * a) + a * 7.); return smoothstep(.5, .1, abs(fract(p.x / w) - .5) * 2.2) * smoothstep(.0, .10, y) * smoothstep(.24, .12, y) * step(.45, h1(i * 3.3 + n)); }
  float flake(vec2 p, float s, float v, float n){ p.y += t * v; p.x += sin(t * .5 + p.y * 1.7 + n) * .07; vec2 g = p / s, i = floor(g), f = fract(g) - .5; float a = h2(i + n), b = h2(i + n + 9.); vec2 o = (vec2(a, b) - .5) * .62; float r = .05 + .11 * h2(i + n + 2.); return step(.42, b) * smoothstep(r, r * .45, length(f - o)); }
  vec2 pane(vec3 r){ vec3 q = E + r * dot(W0 - E, Nn) / dot(r, Nn); return vec2(dot(q - W0, Tn), q.y); }
  // 窗外的景摆成半圆形的幕布，一层比一层远；人走动时近的动得多、远的动得少
  vec2 at(vec3 r, float D){ vec2 o = E.xz - (W0 + Tn * 1.13).xz; float a = dot(r.xz, r.xz), b = dot(o, r.xz), k = (-b + sqrt(max(0., b * b - a * (dot(o, o) - D * D)))) / a; vec2 q = o + r.xz * k; return vec2(atan(dot(q, Tn.xz), dot(q, Nn.xz)) * D, E.y + r.y * k); }
  vec4 layer(float sd, vec2 q, vec3 c, float g, float paper, vec2 pp){ float w = clamp(px * .9, .012, .12), m = smoothstep(.5 - w, .5 + w, sd); float ink = smoothstep(.5 + .13, .5, sd) * .26; vec3 o = c * (.86 + .28 * paper) * (1. - ink); o = mix(o, mix(hor, midc, .4), mist * g); return vec4(o, m); }
  void main(){
    vec3 r = normalize(d); if (dot(r, Nn) <= .02) { gl_FragColor = vec4(near, 1.); return; }
    vec2 g = pane(r); float wetness = 0., shine = 0.;
    if (rain > .01) { float a = wet(g), e = .0016, bx = wet(g + vec2(e, 0.)) - a, by = wet(g + vec2(0., e)) - a; vec2 n = vec2(bx, by) * rain; r = normalize(r + (Tn * n.x + vec3(0., 1., 0.) * n.y) * .34); shine = clamp((n.y - n.x) * .5, -.12, .3) ; wetness = a * rain; }
    vec2 q = at(r, 7.); float h = clamp((q.y - .2) / 5.2, 0., 1.);
    float paper = texture2D(cloud, q * vec2(.11, .22)).b;
    vec3 c = mix(hor, midc, smoothstep(0., .34, h)); c = mix(c, top, smoothstep(.26, 1., h)); c *= .95 + .10 * paper;
    if (star > .01) { vec2 s = q * 4.6, i = floor(s), f = fract(s) - .5; float a = h2(i), b = h2(i + 5.); f += (vec2(a, b) - .5) * .7; float R = .035 + .055 * b * b; c += star * smoothstep(.12, .5, h) * step(.42, a) * smoothstep(R, R * .3, length(f * vec2(1., .86))) * (.62 + .38 * sin(t * (1. + 2. * b) + a * 40.)) * vec3(.86, .93, 1.); }
    vec2 M = vec2(-3.7, 3.25); float dm = length(q - M);
    if (moon > .01) { c += moon * (vec3(.42, .50, .60) * exp(-dm * 1.5) * .8); float disc = smoothstep(.40, .375, dm), cr = texture2D(cloud, (q - M) * .32 + .3).r; c = mix(c, mix(vec3(.98, .95, .84), vec3(.78, .78, .74), smoothstep(.45, .8, cr) * .75), disc * moon); }
    c += glow * exp(-length((q - vec2(6.6, 2.1)) * vec2(.45, .8)) * .85) * .55;
    // 云：两层，慢慢飘
    vec3 k1 = texture2D(cloud, vec2(q.x * .062 + t * .0022, .62 - q.y * .10)).rgb, k2 = texture2D(cloud, vec2(q.x * .105 - t * .0036 + .37, .2 - q.y * .17)).rgb;
    float band = mix(smoothstep(.02, .22, h) * (1.1 - .35 * h), 1., smoothstep(.6, .9, cov));
    float d1 = smoothstep(1. - cov - .05, 1. - cov + .20, k1.r * band), d2 = smoothstep(1. - cov + .06, 1. - cov + .26, k2.r * band);
    c = mix(c, mix(cd, cl, smoothstep(.30, .74, k1.g * .75 + .25 * d1)), d1 * .92); c = mix(c, mix(cd, cl, smoothstep(.28, .7, k2.g)), d2 * .72);
    // 远山、林子、近处的树
    vec2 a = at(r, 4.2); vec4 L; L = layer(texture2D(land, vec2(a.x / 8. + .21, (2.5 - a.y * .9) / 4.)).r, a, far, smoothstep(1.7, .6, a.y) * 1.1, paper, a); c = mix(c, L.rgb, L.a);
    a = at(r, 2.5); L = layer(texture2D(land, vec2(a.x / 8. + .4, (2.5 - a.y) / 4.)).g, a, mid * (.88 + .3 * texture2D(cloud, a * vec2(.5, 1.)).r), smoothstep(.9, .2, a.y) * .55, paper, a); c = mix(c, L.rgb, L.a);
    if (snow > .01) c = mix(c, c + .12, snow * L.a * smoothstep(.55, .5, texture2D(land, vec2(a.x / 8. + .4, (2.44 - a.y) / 4.)).g));
    a = at(r, 1.7); L = layer(texture2D(land, vec2(a.x / 8. + .07, (2.5 - (a.y - .5) * .85) / 4.)).b, a, near * (.8 + .5 * texture2D(cloud, a * vec2(.8, 1.6)).r), 0., paper, a); c = mix(c, L.rgb, L.a);
    if (rain > .01) { float s = streak(at(r, 1.2), .021, 1.9, 1.) * .5 + streak(at(r, 1.9), .034, 1.5, 5.) * .42 + streak(at(r, 3.), .05, 1.2, 9.) * .36; c = mix(c, mix(cl, vec3(1.), .25), s * rain * .30); c += shine * (cl * .9 + .05); c *= 1. - wetness * .10; }
    if (snow > .01) { float s = max(flake(at(r, 1.2), .15, .34, 1.), max(flake(at(r, 1.8), .17, .30, 21.) * .85, max(flake(at(r, 2.8), .21, .27, 41.) * .7, flake(at(r, 4.6), .25, .24, 61.) * .55))); c = mix(c, mix(cl, vec3(1.), .6), s * snow * .9); }
    gl_FragColor = vec4(c, 1.);
  }`;
  let cv, gl, pr, U = {}, ready = false, last = 0, clock = 0;
  const F1 = ['cov', 'mist', 'star', 'moon', 'rain', 'snow'], F3 = ['top', 'midc', 'hor', 'cl', 'cd', 'far', 'mid', 'near', 'glow'];
  function tex(unit, img) { const x = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, x); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); for (const k of ['S', 'T']) gl.texParameteri(gl.TEXTURE_2D, gl['TEXTURE_WRAP_' + k], k === 'S' || unit ? gl.REPEAT : gl.CLAMP_TO_EDGE); }
  let imgs = null;
  function setup() {
    const sh = (k, s) => { const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
    pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr);
    U = {}; for (let i = 0, n = gl.getProgramParameter(pr, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(pr, i).name; U[a] = gl.getUniformLocation(pr, a); }
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); const a = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
    tex(0, imgs[0]); tex(1, imgs[1]); gl.uniform1i(U.land, 0); gl.uniform1i(U.cloud, 1); ready = true;
  }
  async function init(before, ver) {
    if (cv) return; cv = document.createElement('canvas'); cv.id = 'sky3d'; before.parentNode.insertBefore(cv, before);
    gl = cv.getContext('webgl', { alpha: false, antialias: false, depth: false }); if (!gl) throw new Error('没有第二块画布');
    const one = f => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = 'room/' + f + '?v=' + ver; }); imgs = await Promise.all([one('view_land.webp'), one('view_cloud.webp')]); setup();
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); ready = false; }); cv.addEventListener('webglcontextrestored', () => { setup(); onchange(); });
  }
  const W0 = [2.0955, 0, -2.6163], NN = [.91903, 0, -.39418], TN = [.39418, 0, .91903];   // 窗户那面墙：起点、朝外、沿墙往右
  const v = new T.Vector3(), a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3();
  // 窗户在屏幕上的范围；看不见就返回空
  function box(cam) {
    let x0 = 9, y0 = 9, x1 = -9, y1 = -9; const f = cam.matrixWorldInverse;
    for (const s of [.30, 1.95]) for (const z of [.55, 3.75]) for (const o of [-.1, .1]) { v.set(W0[0] + TN[0] * s + NN[0] * o, z, W0[2] + TN[2] * s + NN[2] * o); if (a.copy(v).applyMatrix4(f).z > -.12) return [-1, -1, 1, 1]; v.project(cam); x0 = Math.min(x0, v.x); y0 = Math.min(y0, v.y); x1 = Math.max(x1, v.x); y1 = Math.max(y1, v.y); }
    x0 = Math.max(-1, x0 - .04); y0 = Math.max(-1, y0 - .04); x1 = Math.min(1, x1 + .04); y1 = Math.min(1, y1 + .04); return x1 > x0 && y1 > y0 ? [x0, y0, x1, y1] : null;
  }
  // moved：屋子这一帧也重画了。没动的时候，雨雪一秒 30 帧，晴天的云和星星一秒 8 帧
  function draw(cam, now, moved, w, h, ratio) {
    if (!ready) return; const live = cur.rain > .01 || cur.snow > .01 ? 30 : 8; if (!moved && !to && now - last < 1000 / live - 3) return;
    const B = box(cam); if (!B) { last = now; return; }
    clock += Math.min(.1, (now - last) / 1000); last = now; const k = Math.min(ratio, 1.5), pw = Math.round(w * k), ph = Math.round(h * k); if (cv.width !== pw || cv.height !== ph) { cv.width = pw; cv.height = ph; }
    gl.viewport(0, 0, pw, ph); gl.enable(gl.SCISSOR_TEST); const sx = Math.floor((B[0] + 1) / 2 * pw), sy = Math.floor((B[1] + 1) / 2 * ph); gl.scissor(sx, sy, Math.ceil((B[2] + 1) / 2 * pw) - sx, Math.ceil((B[3] + 1) / 2 * ph) - sy);
    a.set(0, 0, .5).unproject(cam); b.set(1, 0, .5).unproject(cam).sub(a); c.set(0, 1, .5).unproject(cam).sub(a); a.sub(cam.position);
    const u3 = (n, x) => gl.uniform3f(U[n], x[0], x[1], x[2]); u3('c0', a.toArray()); u3('cx', b.toArray()); u3('cy', c.toArray()); u3('E', cam.position.toArray()); u3('W0', W0); u3('Tn', TN); u3('Nn', NN);
    const dist = Math.max(.6, v.set(2.62, 2, -1.4).distanceTo(cam.position)); gl.uniform1f(U.fine, Math.max(0, Math.min(1, (3.4 - dist) / 1.6)) * .8); gl.uniform1f(U.px, dist / (cam.projectionMatrix.elements[5] * ph / 2) * 256 / 24 * 1.4);
    gl.uniform1f(U.t, clock % 3600); for (const n of F1) gl.uniform1f(U[n], cur[n]); for (const n of F3) u3(n, cur[n]);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  // 换天气时慢慢过渡；返回真表示屋里的光也变了，要重画
  function step(now) {
    if (!to) return false; const f = Math.min(1, (now - t0) / 1400), e = f * f * (3 - 2 * f); for (const k in to) cur[k] = Array.isArray(to[k]) ? to[k].map((x, i) => mix(from[k][i], x, e)) : mix(from[k], to[k], e);
    if (f >= 1) to = null; return true;
  }
  function set(a, b) {
    time = a || time; sky = b || sky; try { localStorage.setItem(KEY, time + '_' + sky); } catch (e) {}
    from = copy(cur); to = full(); t0 = performance.now(); paint(); onchange();
  }

  // ---------- 按钮：只有图案，点开选时辰和天气 ----------
  const I = {
    day: '<circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.6M12 18.9v2.6M2.5 12h2.6M18.9 12h2.6M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M18.7 5.3l-1.8 1.8M7.1 16.9l-1.8 1.8"/>',
    dusk: '<path d="M2.5 18.5h19M6 15.2a6 6 0 0 1 12 0M12 3.5v3M3.8 9.2l2.2 1.6M20.2 9.2 18 10.8M7 21.5h10"/>',
    night: '<path d="M19.6 14.6A8 8 0 1 1 10 4.2a6.4 6.4 0 0 0 9.6 10.4z"/>',
    clear: '<path d="M9.4 20h7.8a3.3 3.3 0 0 0 .2-6.6 4.6 4.6 0 0 0-8.8-.6A3.7 3.7 0 0 0 9.4 20z"/><path d="M5.2 13.2a4.6 4.6 0 0 1 7.6-4.6M8.6 2.8v1.8M2.4 9h1.8M4.2 4.6l1.3 1.3M13 4.6l-1.3 1.3"/>',
    rain: '<path d="M7 14.5a4 4 0 0 1 .3-8 5 5 0 0 1 9.5 1.2 3.4 3.4 0 0 1 .2 6.8zM8.5 17.5l-1 3M12.5 17.5l-1 3M16.5 17.5l-1 3"/>',
    snow: '<path d="M12 3v18M4.2 7.5l15.6 9M19.8 7.5l-15.6 9M9.8 4.6 12 6.6l2.2-2M9.8 19.4l2.2-2 2.2 2M4.6 10.6l2.8-.9-.6-2.9M19.4 13.4l-2.8.9.6 2.9M19.4 10.6l-2.8-.9.6-2.9M4.6 13.4l2.8.9-.6 2.9"/>',
  }, NAME = { day: '白天', dusk: '黄昏', night: '晚上', clear: '晴', rain: '下雨', snow: '下雪' }, svg = k => '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">' + I[k] + '</svg>';
  let ui = null;
  function paint() { if (!ui) return; ui.querySelector('.wx-open').innerHTML = svg(sky === 'clear' ? time : sky); ui.querySelectorAll('[data-k]').forEach(x => x.classList.toggle('on', x.dataset.k === time || x.dataset.k === sky)); }
  function mount(root) {
    if (ui) return; ui = document.createElement('div'); ui.id = 'wx'; const row = a => '<div>' + a.map(k => '<button data-k="' + k + '" aria-label="' + NAME[k] + '" title="' + NAME[k] + '">' + svg(k) + '</button>').join('') + '</div>';
    ui.innerHTML = '<button class="wx-open" aria-label="天气"></button><div class="wx-box">' + row(TIMES) + row(SKIES) + '</div>'; root.appendChild(ui); paint();
    ui.addEventListener('click', e => { const x = e.target.closest('button'); if (!x) return; const k = x.dataset.k; if (!k) ui.classList.toggle('open'); else set(TIMES.includes(k) ? k : null, SKIES.includes(k) ? k : null); });
    document.addEventListener('pointerdown', e => { if (!ui.contains(e.target)) ui.classList.remove('open'); }, true);
  }
  return { init, draw, step, set, mount, open: () => ui && setTimeout(() => ui.classList.add('open'), 0), get cur() { return cur; }, get ready() { return ready; }, get name() { return time + '_' + sky; }, set onchange(f) { onchange = f; } };
})();
