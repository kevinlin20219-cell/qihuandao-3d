// 苔花：鹿林里引苔鹿低头的两丛花（level.lures）。青苔垫上开着发微光的浅绿白花；苔花合上的那几秒（deerState.cool）花瓣真的收拢，张开时再开。
// 只有外观：位置、圈、判定都是 chapter1.ts 的，这里只读。两丛合成一个网格，多一次绘制。
import * as THREE from 'three';
import type { Level } from './chapter1';

export function mossFlowers(level: Level) {
  let sd = 7; const R = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
  const P: number[] = [], N: number[] = [], C: number[] = [], F: number[] = [], K: number[] = [], I: number[] = [];
  // F = 这朵花的花心（花瓣绕着它收拢），K = [是不是花瓣, 发光多少, 随风摆多少]
  const v = (p: THREE.Vector3, n: THREE.Vector3, c: number[], f: THREE.Vector3, k: number[]) => { P.push(p.x, p.y, p.z); N.push(n.x, n.y, n.z); C.push(...c); F.push(f.x, f.y, f.z); K.push(...k); return P.length / 3 - 1; };
  const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z), up = V(0, 1, 0);
  const cushion = (x: number, y: number, z: number, r: number, h: number) => { // 一垫青苔：不圆、有疙瘩，边上深、顶上亮
    const n = 12, m = 5, b = P.length / 3, ph = R() * 6, hue = R();
    for (let j = 0; j <= m; j++) for (let i = 0; i < n; i++) {
      const a = i / n * Math.PI * 2, t = j / m, q = Math.cos(t * Math.PI / 2) * r * (1 + .16 * Math.sin(a * 3 + ph) + .08 * Math.sin(a * 7 + ph * 2)), bump = 1 + (R() - .5) * .22, y0 = Math.sin(t * Math.PI / 2) * h * bump, l = .42 + .75 * t + (R() - .5) * .26;
      v(V(x + Math.cos(a) * q, y - .012 + y0, z + Math.sin(a) * q), V(Math.cos(a) * (1 - t), .45 + t, Math.sin(a) * (1 - t)).normalize(), [(.150 + .060 * hue) * l, (.245 + .03 * hue) * l, .040 * l], V(0, 0, 0), [-1, 0, 0]);
    }
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = b + j * n + i, c = b + j * n + (i + 1) % n; I.push(a, a + n, c, c, a + n, c + n); }
  };
  const flower = (x: number, y: number, z: number, h: number, s: number, lean: THREE.Vector3) => {
    const top = V(x, y + h, z).addScaledVector(lean, h * .45), ax = up.clone().addScaledVector(lean, .7).normalize(), u = V(1, 0, 0).cross(ax).normalize(), w = ax.clone().cross(u), z0 = V(0, 0, 0);
    for (let k = 0; k < 3; k++) { // 花茎
      const a = k * 2.094, b = a + 2.094, d = u.clone().multiplyScalar(Math.cos(a)).addScaledVector(w, Math.sin(a)), e = u.clone().multiplyScalar(Math.cos(b)).addScaledVector(w, Math.sin(b)), n = d.clone().add(e).normalize(), o = V(x, y, z), g = [.07, .15, .035], q = [.13, .25, .07];
      const i0 = v(o.clone().addScaledVector(d, .010), n, g, z0, [0, 0, 0]), i1 = v(o.clone().addScaledVector(e, .010), n, g, z0, [0, 0, 0]), i2 = v(top.clone().addScaledVector(e, .007), n, q, z0, [0, 0, 1]), i3 = v(top.clone().addScaledVector(d, .007), n, q, z0, [0, 0, 1]); I.push(i0, i1, i2, i0, i2, i3);
    }
    const n = 6, t0 = R() * 6;
    for (let ly = 0; ly < 2; ly++) for (let i = 0; i < n; i++) { // 两层花瓣，外层大、里层小
      const a = t0 + (i + ly * .5) / n * Math.PI * 2, L = s * (ly ? .64 : 1), d = u.clone().multiplyScalar(Math.cos(a)).addScaledVector(w, Math.sin(a)), e = ax.clone().cross(d), wd = L * .33, lift = ly ? .34 : .12, nn = ax.clone().addScaledVector(d, -.25).normalize();
      const pt = (r: number, o: number, y1: number) => top.clone().addScaledVector(d, L * r).addScaledVector(e, wd * o).addScaledVector(ax, L * (y1 + lift * r));
      const root = [.17, .32, .07], mid = [.36, .50, .25], tip = [.52, .60, .43], q0 = v(pt(.05, 0, .02), nn, root, top, [1, .55, 1]), q1 = v(pt(.55, 1, .05), nn.clone().addScaledVector(e, .3).normalize(), mid, top, [1, .32, 1]), q2 = v(pt(.55, -1, .05), nn.clone().addScaledVector(e, -.3).normalize(), mid, top, [1, .32, 1]), q3 = v(pt(1, 0, .10), nn, tip, top, [1, .22, 1]), q4 = v(pt(.55, 0, -.03), nn, mid, top, [1, .36, 1]);
      I.push(q0, q4, q1, q0, q2, q4, q1, q4, q3, q4, q2, q3);
    }
    const c0 = v(top.clone().addScaledVector(ax, s * .30), ax, [.95, .82, .22], top, [0, 1, 1]), ring: number[] = []; // 花心：一粒暖黄的光
    for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; ring.push(v(top.clone().addScaledVector(u, Math.cos(a) * s * .17).addScaledVector(w, Math.sin(a) * s * .17).addScaledVector(ax, s * .10), ax, [.80, .62, .10], top, [0, .8, 1])); }
    for (let i = 0; i < 7; i++) I.push(c0, ring[i], ring[(i + 1) % 7]);
  };
  for (const l of level.lures) {
    const { x, y, z } = l.pos;
    // 光圈画在 0.55–0.75 米，那一圈空出来：里面一丛矮的，外面一圈高的
    for (let i = 0; i < 30; i++) { const a = i * 2.4 + R() * .5, r = .43 * Math.sqrt((i + .5) / 30); cushion(x + Math.cos(a) * r, y + .012, z + Math.sin(a) * r, .065 + .055 * R(), .025 + .03 * R()); }
    for (let i = 0; i < 74; i++) { const a = i * 2.39996, r = .84 + .30 * Math.pow(R(), 1.3); cushion(x + Math.cos(a) * r, y + .005, z + Math.sin(a) * r, (.055 + .075 * R()) * (1.25 - (r - .84)), .035 + .055 * R()); }
    for (let i = 0; i < 8; i++) { const a = i * .785 + R() * .5, r = .26 + .14 * R(); flower(x + Math.cos(a) * r, y + .03, z + Math.sin(a) * r, .07 + .06 * R(), .080, V(Math.cos(a) * .5, 0, Math.sin(a) * .5)); }
    for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2 + (R() - .5) * .3, r = .93 + (R() - .5) * .24; flower(x + Math.cos(a) * r, y + .05, z + Math.sin(a) * r, .12 + .22 * R(), .085 + .055 * R(), V(Math.cos(a) * .45, 0, Math.sin(a) * .45)); }
  }
  const g = new THREE.BufferGeometry(); for (const [n, a, s] of [['position', P, 3], ['normal', N, 3], ['color', C, 3], ['aF', F, 3], ['aK', K, 3]] as [string, number[], number][]) g.setAttribute(n, new THREE.Float32BufferAttribute(a, s)); g.setIndex(I);
  const U = { uT: { value: 0 }, uO: { value: 1 } }, m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aF, aK; uniform float uT, uO; varying float vGl, vMs; varying vec3 vMP;').replace('#include <begin_vertex>', `#include <begin_vertex>
  vGl = aK.y; vMs = aK.x < -.5 ? 1. : 0.; vMP = position; if (aK.x > .5) { vec3 d = position - aF; float r = length(d.xz); transformed = aF; transformed.xz += d.xz * mix(.40, 1., uO); transformed.y = aF.y + d.y + r * mix(.80, 0., uO); } /* 合拢：花瓣往中间收、立起来 */
  transformed.xz += aK.z * vec2(sin(uT * 1.5 + aF.x * 3.), cos(uT * 1.2 + aF.z * 3.)) * .008;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform float uT, uO; varying float vGl, vMs; varying vec3 vMP;
  float mh(vec3 p) { p = fract(p * .3183 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
  float mn(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(mh(i), mh(i + vec3(1, 0, 0)), f.x), mix(mh(i + vec3(0, 1, 0)), mh(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(mh(i + vec3(0, 0, 1)), mh(i + vec3(1, 0, 1)), f.x), mix(mh(i + vec3(0, 1, 1)), mh(i + vec3(1, 1, 1)), f.x), f.y), f.z); }`)
    .replace('#include <color_fragment>', `#include <color_fragment>
  if (vMs > .5) { float a = mn(vMP * 95.), b = mn(vMP * 38. + 7.), c = mn(vMP * 11. + 3.); diffuseColor.rgb *= (.48 + .95 * a * a + .35 * b) * mix(vec3(.80, .92, 1.), vec3(1.25, 1.10, .80), c); } /* 青苔的绒毛：细颗粒深浅，不是光滑的叶子 */`).replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance += vColor.rgb * vec3(.62, .82, .48) * vGl * mix(.18, 1., uO) * (.88 + .12 * sin(uT * 2.2));');
  };
  m.customProgramCacheKey = () => 'ch1moss';
  const o = new THREE.Mesh(g, m); o.name = 'ch1w_mossflower'; o.receiveShadow = true;
  const tick = (dt: number) => { U.uT.value += dt; const D = level.deerState, to = D.cool > 0 && !D.freed ? 0 : 1; U.uO.value += (to - U.uO.value) * Math.min(1, dt * (to ? 2.2 : 5)); o.visible = true; };
  return { o, tick };
}
