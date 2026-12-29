// 苔花：鹿林里引苔鹿低头的两丛花（level.lures）。一片绒绒的青苔上开着浅绿白的小花；苔花合上的那几秒（deerState.cool）花瓣真的收成花苞，张开时再开。
// 只有外观：位置、圈、判定都是 chapter1.ts 的，这里只读。两丛合成一个网格，多一次绘制。
import * as THREE from 'three';
import type { Level } from './chapter1';

export function mossFlowers(level: Level) {
  let sd = 7; const R = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
  const P: number[] = [], N: number[] = [], C: number[] = [], S: number[] = [], K: number[] = [], I: number[] = [];
  // S = 合拢时这个点在哪；K = [种类：-1 青苔 0 茎叶 1 花, 青苔是第几层 / 花发光多少, 青苔多密 / 随风摆多少]
  const v = (p: THREE.Vector3, n: THREE.Vector3, c: number[], k: number[], s = p) => { P.push(p.x, p.y, p.z); N.push(n.x, n.y, n.z); C.push(...c); S.push(s.x, s.y, s.z); K.push(...k); return P.length / 3 - 1; };
  const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), up = V(0, 1, 0), mix = (a: number[], b: number[], t: number) => a.map((q, i) => q + (b[i] - q) * t), ss = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  // 青苔：一整片高低起伏的垫子（一个个小鼓包连在一起），叠几层壳画出绒毛
  const LAY = 6, STEP = .042, moss = (cx: number, cy: number, cz: number) => {
    const dome: number[][] = []; for (let i = 0; i < 170; i++) { const a = R() * 6.283, r = Math.sqrt(R()) * 1.5; dome.push([Math.cos(a) * r, Math.sin(a) * r, .09 + .13 * R(), .5 + .5 * R()]); }
    const ph = R() * 6, rim = (a: number) => 1.20 + .13 * Math.sin(a * 2 + ph) + .08 * Math.sin(a * 5 + ph * 2) + .05 * Math.sin(a * 9 + ph);
    const den = (x: number, z: number) => { const r = Math.hypot(x, z), a = Math.atan2(z, x), out = ss(.765, .84, r) * (1 - ss(rim(a) - .46, rim(a) + .08, r)), nz = .5 + .22 * Math.sin(x * 11 + ph) * Math.cos(z * 9 - ph) + .16 * Math.sin(x * 21 - z * 13 + ph * 2) + .12 * Math.sin(z * 27 + x * 17), inn = ss(.60, 1.05, nz * .30 + r * .95 + .55 * Math.cos(a - ph)) * (1 - ss(.47, .53, r)); return Math.max(out, inn); }; // 光圈那一环（0.55–0.75）空着
    const hgt = (x: number, z: number) => { let h = 0; for (const d of dome) { const q = 1 - ((x - d[0]) ** 2 + (z - d[1]) ** 2) / (d[2] * d[2]); if (q > 0) h = Math.max(h, Math.sqrt(q) * d[2] * d[3]); } const m = den(x, z); return (.012 + h * .44 * (Math.hypot(x, z) < .6 ? .5 : 1)) * Math.sqrt(m); };
    const n = Math.ceil(2.9 / STEP), id = new Map<number, number>();
    for (let l = 0; l < LAY; l++) {
      id.clear(); const at = (i: number, j: number) => { const k = i * 1000 + j, o = id.get(k); if (o !== undefined) return o; const x = -1.45 + i * STEP, z = -1.45 + j * STEP, h = hgt(x, z), e = .03, nn = V(hgt(x - e, z) - hgt(x + e, z), 2 * e, hgt(x, z - e) - hgt(x, z + e)).normalize(), t = l / (LAY - 1), q = V(cx + x, cy + h, cz + z).addScaledVector(nn, .024 * t); const w = v(q, nn, [Math.min(1, h * 13), 0, 0], [-1, t, den(x, z)]); id.set(k, w); return w; };
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const x = -1.45 + (i + .5) * STEP, z = -1.45 + (j + .5) * STEP; if (den(x, z) < .01) continue; const a = at(i, j), b = at(i + 1, j), c = at(i, j + 1), d = at(i + 1, j + 1); I.push(a, c, b, b, c, d); }
    }
    return hgt;
  };
  const basis = (ax: THREE.Vector3) => { const u = V(1, 0, .01).cross(ax).normalize(); return [u, ax.clone().cross(u)]; };
  const stem = (o: THREE.Vector3, t: THREE.Vector3, r: number, c0: number[], c1: number[]) => { // 弯一点的细茎
    const bow = V(t.x - o.x, 0, t.z - o.z).multiplyScalar(-.35), n = 4, b: number[] = [];
    for (let j = 0; j <= n; j++) { const q = j / n, p = o.clone().lerp(t, q).addScaledVector(bow, 4 * q * (1 - q) * .5); for (let i = 0; i < 3; i++) { const a = i * 2.094, d = V(Math.cos(a), 0, Math.sin(a)); b.push(v(p.clone().addScaledVector(d, r * (1 - .35 * q)), d.clone().addScaledVector(up, .6).normalize(), mix(c0, c1, q), [0, 0, q])); } }
    for (let j = 0; j < n; j++) for (let i = 0; i < 3; i++) { const a = b[j * 3 + i], c = b[j * 3 + (i + 1) % 3], d = b[j * 3 + 3 + i], e = b[j * 3 + 3 + (i + 1) % 3]; I.push(a, d, c, c, d, e); }
  };
  // 一片花瓣或叶子：圆头、中间凹、往外翻；op / cl = 张开和合拢时的弯度
  const blade = (o: THREE.Vector3, ax: THREE.Vector3, d: THREE.Vector3, L: number, W: number, op: number[], cl: number[], col: (r: number, e: number) => number[], k: number[], notch: number) => {
    const e = ax.clone().cross(d), nr = 5, nc = 4, b: number[] = [];
    const at = (r: number, q: number, [a0, a1, cup]: number[]) => { let x = 0, y = 0; const m = 8; for (let i = 0; i < m; i++) { const t = a0 + (a1 - a0) * (i + .5) / m * r; x += Math.cos(t) * r / m; y += Math.sin(t) * r / m; } const w = W * Math.pow(Math.sin(Math.PI * Math.min(.93, .10 + .80 * Math.pow(r, .85))), .75), l = 1 - notch * (1 - Math.abs(q)) * ss(.7, 1, r); return o.clone().addScaledVector(d, L * x * l - (cup > .5 ? .35 * w * q * q : 0)).addScaledVector(ax, L * y * l + cup * w * q * q * .55).addScaledVector(e, w * q * (cup > .5 ? .72 : 1)); };
    for (let j = 0; j <= nr; j++) for (let i = 0; i <= nc; i++) { const r = j / nr, q = i / nc * 2 - 1; b.push(v(at(r, q, op), ax.clone().addScaledVector(d, -.35 * Math.sin(op[0] + (op[1] - op[0]) * r)).addScaledVector(e, -q * .30).addScaledVector(up, .5).normalize(), col(r, Math.abs(q)), k, at(r, q, cl))); }
    for (let j = 0; j < nr; j++) for (let i = 0; i < nc; i++) { const a = b[j * (nc + 1) + i], c = a + 1, f = a + nc + 1, g = f + 1; I.push(a, f, c, c, f, g); }
  };
  const flower = (o: THREE.Vector3, h: number, s: number, lean: THREE.Vector3, bud: boolean) => {
    const t = o.clone().addScaledVector(up, h).addScaledVector(lean, h * .5), ax = up.clone().addScaledVector(lean, .55 + .5 * R()).normalize(), [u, w] = basis(ax), n = R() < .25 ? 6 : 5, t0 = R() * 6, warm = R(), lum = .78 + .26 * R();
    stem(o, t, .0052, [.05, .11, .022], [.17, .29, .08]);
    const cl = [1.62, 1.12 + .9, .85], op = bud ? [1.45, 1.7, .8] : [.62 + .25 * R(), -.12 - .3 * R(), .22];
    for (let i = 0; i < n; i++) { const a = t0 + i / n * 6.283 + (R() - .5) * .16, d = u.clone().multiplyScalar(Math.cos(a)).addScaledVector(w, Math.sin(a)); blade(t, ax, d, s * (.92 + .16 * R()), s * .385, op, cl, (r, e) => mix(mix([.13, .29, .035], [.38, .49, .20], ss(0, .55, r)), mix([.72, .70, .54], [.76, .66, .54], warm), ss(.18, .66, r) * (.72 + .28 * e)).map((q) => q * lum * (i % 2 ? .86 : 1) * (1 - .16 * ss(.8, 1, r) * e)), [1, .10, 1], .10); }
    for (let i = 0; i < 3; i++) { const a = t0 + .5 + i * 2.094, d = u.clone().multiplyScalar(Math.cos(a)).addScaledVector(w, Math.sin(a)); blade(t.clone().addScaledVector(ax, -.004), ax, d, s * .42, s * .15, [.3, .1, .1], [1.5, 1.5, .6], () => [.12, .23, .05], [0, 0, 1], 0); } // 花萼
    if (!bud) for (let i = 0; i < 9; i++) { const a = i * 2.4, q = s * .23 * Math.sqrt((i + .4) / 9), c = t.clone().addScaledVector(u, Math.cos(a) * q).addScaledVector(w, Math.sin(a) * q).addScaledVector(ax, s * (.20 - .6 * q)), z = s * .062, g = [.88, .58, .10], k = [1, .30, 1], sh = t.clone().addScaledVector(ax, s * .12), tp = v(c.clone().addScaledVector(ax, z * 1.5), ax, [1, .78, .25], k, sh), r3 = [0, 1, 2].map((j) => v(c.clone().addScaledVector(u, Math.cos(j * 2.094) * z).addScaledVector(w, Math.sin(j * 2.094) * z), ax, g, k, sh)); I.push(tp, r3[0], r3[1], tp, r3[1], r3[2], tp, r3[2], r3[0]); } // 一小撮金色花蕊，合拢时藏进去
  };
  const clover = (o: THREE.Vector3, h: number, s: number, lean: THREE.Vector3) => { // 三片圆叶，贴着青苔
    const t = o.clone().addScaledVector(up, h).addScaledVector(lean, h * .7), ax = up.clone().addScaledVector(lean, .35).normalize(), [u, w] = basis(ax), t0 = R() * 6, l = .75 + .5 * R();
    stem(o, t, .0035, [.05, .10, .02], [.10, .19, .04]);
    for (let i = 0; i < 3; i++) { const a = t0 + i * 2.094, d = u.clone().multiplyScalar(Math.cos(a)).addScaledVector(w, Math.sin(a)); blade(t, ax, d, s, s * .50, [.25, -.35, -.18], [.25, -.35, -.18], (r, e) => mix([.075, .145, .020], [.17, .28, .040], .25 + .5 * r + .25 * e).map((q) => q * l), [0, 0, .6], .16); }
  };
  for (const lu of level.lures) {
    const { x, y, z } = lu.pos, hg = moss(x, y + .004, z), g = () => R() + R() + R() - 1.5, on = (a: number, r: number) => V(x + Math.cos(a) * r, y + hg(Math.cos(a) * r, Math.sin(a) * r), z + Math.sin(a) * r), out = (a: number, k: number) => V(Math.cos(a) * k + (R() - .5) * .5, 0, Math.sin(a) * k + (R() - .5) * .5 + .55); /* 稍微朝路口歪，走过来看得见花面 */
    // 外圈：几簇大小不一的，簇和簇之间露出青苔；里面只有贴地的几朵小的
    for (let i = 0; i < 1500; i++) { const a = R() * 6.283, r = 1.12 + .95 * Math.sqrt(R()), k = ss(1.0, 1.7, r), o = V(x + Math.cos(a) * r, y - .01, z + Math.sin(a) * r), t = R() * 6.283, h = (.05 + .11 * R()) * (.55 + 1.1 * k), d = V(Math.cos(t), 0, Math.sin(t)), e = V(-d.z, 0, d.x).multiplyScalar(.006 + .004 * R()), n = d.clone().multiplyScalar(.3).add(up).normalize(), q = R(), c0 = [.10, .175, .018], c1 = mix([.21, .33, .032], [.36, .39, .05], q), md = o.clone().addScaledVector(up, h * .62).addScaledVector(d, h * .22), tp = o.clone().addScaledVector(up, h).addScaledVector(d, h * .42), b = [v(o.clone().add(e), n, c0, [0, 0, 0]), v(o.clone().sub(e), n, c0, [0, 0, 0]), v(md.clone().addScaledVector(e, .75), n, mix(c0, c1, .6), [0, 0, .5]), v(md.clone().addScaledVector(e, -.75), n, mix(c0, c1, .6), [0, 0, .5]), v(tp, n, c1, [0, 0, 1.2])]; I.push(b[0], b[1], b[2], b[2], b[1], b[3], b[2], b[3], b[4]); }
    for (let i = 0; i < 9; i++) { const a = i * 2.4 + R(), r = 1.35 + .5 * R(); flower(V(x + Math.cos(a) * r, y, z + Math.sin(a) * r), .05 + .06 * R(), .026 + .012 * R(), out(a, .2), R() < .3); }
    let a0 = R() * 6; for (const [gap, n, sp] of [[.95, 18, .21], [.78, 5, .08], [1.06, 21, .23], [.80, 4, .07], [1.02, 13, .16], [.70, 6, .09], [1.0, 17, .20]]) {
      a0 += gap; const had: number[][] = []; for (let i = 0; i < n; i++) { const q = i / n; let a = 0, r = 0, k = 0; do { a = a0 + g() * sp * (1 + k * .03); r = Math.min(1.24, Math.max(.83, 1.0 + g() * .17)); } while (had.some((o) => Math.hypot(Math.cos(a) * r - o[0], Math.sin(a) * r - o[1]) < .118 - .03 * q) && k++ < 40); had.push([Math.cos(a) * r, Math.sin(a) * r]); flower(on(a, r), (.20 - .13 * q) * (.8 + .4 * R()), .094 - .044 * q + .012 * R(), out(a, .35), R() < .16); }
      for (let i = 0; i < n * 2.6; i++) { const a = a0 + g() * sp * 1.25, r = Math.min(1.26, Math.max(.80, 1.0 + g() * .19)); clover(on(a, r), .04 + .09 * R(), .030 + .020 * R(), out(a, .3)); }
    }
    for (let i = 0; i < 40; i++) { const a = i * 2.4 + R(), r = .08 + .36 * Math.sqrt(R()); if (hg(Math.cos(a) * r, Math.sin(a) * r) > .018 && i % 2 < 1) flower(on(a, r), .03 + .04 * R(), .044 + .016 * R(), out(a, .4), R() < .2); }
    for (let i = 0; i < 16; i++) { const a = i * 2.4 + R(), r = .06 + .36 * Math.sqrt(R()); if (hg(Math.cos(a) * r, Math.sin(a) * r) > .016) clover(on(a, r), .018 + .025 * R(), .022 + .010 * R(), out(a, .3)); }
  }
  const g = new THREE.BufferGeometry(); for (const [n, a] of [['position', P], ['normal', N], ['color', C], ['aS', S], ['aK', K]] as [string, number[]][]) g.setAttribute(n, new THREE.Float32BufferAttribute(a, 3)); g.setIndex(I);
  const U = { uT: { value: 0 }, uO: { value: 1 } }, m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aS, aK; uniform float uT, uO; varying vec3 vK, vMP;').replace('#include <begin_vertex>', `#include <begin_vertex>
  vK = aK; vMP = position; if (aK.x > -.5) { transformed = mix(aS, position, uO); transformed.xz += aK.z * vec2(sin(uT * 1.5 + position.x * 5.), cos(uT * 1.2 + position.z * 5.)) * .006; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform float uT, uO; varying vec3 vK, vMP;
  float mh(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float mn(vec2 x) { vec2 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mh(i), mh(i + vec2(1, 0)), f.x), mix(mh(i + vec2(0, 1)), mh(i + vec2(1, 1)), f.x), f.y); }`)
    .replace('#include <color_fragment>', `
  if (vK.x < -.5) { /* 青苔的绒毛：每一格一小撮，越往上的壳越细；根上暗、尖上亮 */
    vec2 q = vMP.xz * 105., c = floor(q); float t = vK.y, far = smoothstep(.45, 1.1, max(fwidth(q.x), fwidth(q.y))), r = mh(c), l = .22 + .78 * r * (.55 + .75 * mn(vMP.xz * 31.)); vec2 o = fract(q) - .5 - (vec2(mh(c + 7.), mh(c + 19.)) - .5) * .5;
    float edge = vK.z - .42 * mn(vMP.xz * 13.) - .34 * r; if (edge < .0) discard;
    if (t > .01 && (t > l || length(o) > .62 * (1. - .75 * t / l) + .25 * far)) discard;
    float b = mn(vMP.xz * 5.), d = mn(vMP.xz * 17. + 9.); vec3 lo = mix(vec3(.17, .25, .03), vec3(.050, .098, .014), smoothstep(.3, .9, vK.z)), hi = mix(vec3(.170, .285, .034), vec3(.330, .370, .050), b); 
    diffuseColor.rgb = mix(lo, hi, mix(t, .55, far) * (.75 + .5 * r)) * (.62 + .55 * vColor.r) * (.80 + .4 * d);
  } else diffuseColor.rgb *= vColor;`).replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n  normal = normalize(vNormal); /* 薄的花叶两面一样亮，背面不翻过去变黑 */').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  if (vK.x > .5) totalEmissiveRadiance += diffuseColor.rgb * vec3(.80, 1., .70) * vK.y * mix(3.2, 1., uO) * (.9 + .1 * sin(uT * 2.2)); /* 花瓣薄，透一点光 */');
  };
  m.customProgramCacheKey = () => 'ch1moss2';
  const o = new THREE.Mesh(g, m); o.name = 'ch1w_mossflower'; o.receiveShadow = true;
  const tick = (dt: number) => { U.uT.value += dt; const D = level.deerState, to = D.cool > 0 && !D.freed ? 0 : 1; U.uO.value += (to - U.uO.value) * Math.min(1, dt * (to ? 2.2 : 5)); o.visible = true; };
  return { o, tick };
}
