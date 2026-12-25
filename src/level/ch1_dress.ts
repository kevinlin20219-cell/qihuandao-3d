// 第一章的几件专用布景（只管外观，没有碰撞）：能滚的巨石、石门前的两块踏石盘、玩法道具的材质修整、脚边暗斑的登记。
// 12-26 按严格评审（claude/评审标准_v2.md）加的。石头用环境引擎的同一套石头材质，和路边的石头是同一种料。
import * as THREE from 'three';
import type { EnvWorld } from './ch1_envbase';
import type { Level } from './chapter1';

const rng = (s: number) => () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
/** 带 vcol（R 明暗、G 风、B 礁石、A 类别）的石头几何：法线按面角度平滑，大棱保留 */
function rockGeo(P: THREE.Vector3[], I: number[], shade: (p: THREE.Vector3, n: THREE.Vector3) => number, a = 0, keep = .82) {
  const fn: THREE.Vector3[] = [], inc: number[][] = P.map(() => []); for (let t = 0; t < I.length; t += 3) { const [A, B, C] = [P[I[t]], P[I[t + 1]], P[I[t + 2]]]; fn.push(B.clone().sub(A).cross(C.clone().sub(A))); for (let e = 0; e < 3; e++) inc[I[t + e]].push(t / 3); }
  const fu = fn.map((n) => n.clone().normalize()), pos: number[] = [], nor: number[] = [], col: number[] = [], idx: number[] = [], key = new Map<string, number>();
  for (let t = 0; t < I.length; t += 3) for (let e = 0; e < 3; e++) { const v = I[t + e], n = new THREE.Vector3(); for (const f of inc[v]) if (fu[f].dot(fu[t / 3]) > keep) n.add(fn[f]); n.normalize(); const k = `${v}|${n.x.toFixed(2)}|${n.y.toFixed(2)}|${n.z.toFixed(2)}`; let i = key.get(k); if (i === undefined) { i = pos.length / 3; key.set(k, i); pos.push(P[v].x, P[v].y, P[v].z); nor.push(n.x, n.y, n.z); col.push(shade(P[v], n), 0, 0, a); } idx.push(i); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); g.setAttribute('vcol', new THREE.Float32BufferAttribute(col, 4)); g.setIndex(idx); return g;
}
/** 巨石：大致是个球（要能滚），表面切出一个个石面，两道裂缝、几处凹痕 */
function boulderGeo(R: number) {
  const s = new THREE.IcosahedronGeometry(1, 9), p = s.attributes.position, id = new Map<string, number>(), P: THREE.Vector3[] = [], I: number[] = [];
  for (let i = 0; i < p.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(p, i), k = v.toArray().map((x) => Math.round(x * 1e4)).join(); if (!id.has(k)) { id.set(k, P.length); P.push(v); } I.push(id.get(k)!); }
  const r = rng(97), cuts = Array.from({ length: 34 }, () => ({ n: new THREE.Vector3(r() * 2 - 1, r() * 2 - 1, r() * 2 - 1).normalize(), d: .885 + r() * .085 })), W = Array.from({ length: 6 }, (_, k) => ({ a: new THREE.Vector3(r() - .5, r() - .5, r() - .5).multiplyScalar(5 + k * 4), b: new THREE.Vector3(r() - .5, r() - .5, r() - .5).multiplyScalar(6 + k * 4), f: r() * 6 }));
  const crack = [new THREE.Vector3(.62, .55, .56).normalize(), new THREE.Vector3(-.35, .74, .57).normalize()], dep: number[] = [];
  for (const v of P) { const n0 = v.clone().normalize(); for (const c of cuts) { const e = v.dot(c.n) - c.d; if (e > 0) v.addScaledVector(c.n, -e * .94); } let h = 0; W.forEach((w, k) => { h += Math.sin(n0.dot(w.a) + w.f) * Math.sin(n0.dot(w.b) - w.f) / (1 + k * .7); }); v.addScaledVector(n0, h * .007);
    let d = 0; crack.forEach((c, k) => { const u = n0.dot(c) + .06 * Math.sin(n0.x * 9 + k * 2) + .035 * Math.sin(n0.y * 17 + k); d = Math.max(d, Math.exp(-((u / .030) ** 2)) * THREE.MathUtils.smoothstep(n0.dot(crack[1 - k]), -.75, .35)); }); v.addScaledVector(n0, -d * .055); dep.push(d); v.multiplyScalar(R); }
  const at = new Map(P.map((v, i) => [v, i])); return rockGeo(P, I, (v, n) => THREE.MathUtils.clamp(.80 + .22 * n.dot(v.clone().normalize()) - .35 - .62 * dep[at.get(v)!] + .30 * (v.length() / R - .92) * 6, .12, 1), 0, .90);
}
/** 踏石盘：一整块圆石，边缘磨圆，顶上刻一圈槽和一个箭头似的菱形；盖住原来的灰方盒 */
function plateGeo(R: number, H: number) {
  const n = 40, r = rng(31), ring = [[0, H], [.16, H], [.20, H - .012], [.24, H], [.60, H], [.635, H - .020], [.70, H - .020], [.735, H], [.90, H - .004], [.965, H - .022], [1, H - .06], [1.03, -.12]], P: THREE.Vector3[] = [], I: number[] = [], wob = Array.from({ length: n }, (_, i) => 1 + .012 * Math.sin(i * 1.7) + .010 * Math.sin(i * .63 + 2) + (r() - .5) * .012);
  ring.forEach(([k, y], j) => { for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, q = k * R * (j > 7 ? wob[i] : 1); P.push(new THREE.Vector3(Math.cos(a) * q, y + (j > 0 && j < 9 ? (r() - .5) * .003 : 0), Math.sin(a) * q)); } });
  for (let j = 0; j < ring.length - 1; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + (i + 1) % n; if (j) I.push(a, b, a + n); I.push(b, b + n, a + n); }
  return rockGeo(P, I, (v) => { const k = Math.hypot(v.x, v.z) / R; return (k > .625 && k < .71) || (k > .17 && k < .23) ? .30 : k > .97 ? .55 : .86 + .10 * Math.sin(v.x * 9) * Math.sin(v.z * 11); }, 0, .80);
}

export function dress(w: EnvWorld, gray: THREE.Object3D, level: Level) {
  const one = (g: THREE.BufferGeometry, m: THREE.Material, name: string) => { const im = new THREE.InstancedMesh(g, m, 1); im.setMatrixAt(0, new THREE.Matrix4()); im.castShadow = im.receiveShadow = true; im.name = 'ch1w_' + name; im.frustumCulled = false; return im; };
  // 玩法道具：影子去网点、桥头木桩的裂纹改成木头自己的颜色（原来是一道道黑锯齿）
  { const seen = new Set<THREE.Material>(); gray.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh || !m.receiveShadow && !m.castShadow) return; for (const k of ([] as THREE.Material[]).concat(m.material ?? [])) if (!seen.has(k) && ((k as THREE.MeshStandardMaterial).isMeshStandardMaterial || (k as THREE.MeshLambertMaterial).isMeshLambertMaterial) && !w.owns(k)) { seen.add(k); w.softProp(k); } }); }
  // 巨石：挂在玩法那颗球下面，跟着滚
  { const b = level.boulder.mesh; b.traverse((o) => { if (o !== b && (o as THREE.Mesh).isMesh) o.visible = false; }); const im = one(boulderGeo(level.boulder.radius * 1.01), w.rollRock(), 'boulder'); im.frustumCulled = true; im.geometry.computeBoundingSphere(); b.add(im); const s = b.getWorldScale(new THREE.Vector3()); im.scale.setScalar(1 / s.x); }
  // 石门前两块踏石
  { const g = plateGeo(.86, .128); for (const p of level.gate.pads) { const im = one(g, w.rockMat!, 'plate'); im.position.set(p.pos.x, 0, p.pos.z); im.frustumCulled = true; g.computeBoundingSphere(); w.group.add(im); } for (const v of level.gate.padVis) v.visible = false; }
}
