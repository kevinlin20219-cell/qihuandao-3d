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
/** 每个三角面从边的中点一分为四：面够细，收成球以后才真的圆，滚起来底下不会露空 */
function subdiv(g: THREE.BufferGeometry) {
  const I = g.index!.array, out = new THREE.BufferGeometry(), idx: number[] = [], mid = new Map<string, number>(), names = Object.keys(g.attributes), A = names.map((n) => { const a = g.attributes[n] as THREE.BufferAttribute, k = a.itemSize, d: number[] = []; for (let i = 0; i < a.count; i++) for (let e = 0; e < k; e++) d.push(a.getComponent(i, e)); return { k, d }; });
  const half = (a: number, b: number) => { const key = a < b ? `${a},${b}` : `${b},${a}`; let m = mid.get(key); if (m === undefined) { m = A[0].d.length / A[0].k; for (const { k, d } of A) for (let e = 0; e < k; e++) d.push((d[a * k + e] + d[b * k + e]) / 2); mid.set(key, m); } return m; };
  for (let t = 0; t < I.length; t += 3) { const [a, b, c] = [I[t], I[t + 1], I[t + 2]], x = half(a, b), y = half(b, c), z = half(c, a); idx.push(a, x, z, x, b, y, z, y, c, x, y, z); }
  names.forEach((n, i) => out.setAttribute(n, new THREE.Float32BufferAttribute(A[i].d, A[i].k))); out.setIndex(idx); return out;
}
/** 巨石：拿一块雕刻烘焙过的石头往球上收（要能滚），裂缝、石面和路边的石头是同一套 */
function boulderGeo(src: THREE.BufferGeometry, R: number) {
  const g = subdiv(subdiv(src)), p = g.attributes.position as THREE.BufferAttribute; g.computeBoundingBox(); const c = g.boundingBox!.getCenter(new THREE.Vector3()), h = g.boundingBox!.getSize(new THREE.Vector3()).multiplyScalar(.5), v = new THREE.Vector3(); let m = 0; const q: THREE.Vector3[] = [];
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).sub(c).divide(h); const l = v.length(); v.multiplyScalar(1 / l * (.95 + .05 * Math.min(l, 1.2))); m += v.length() / p.count; q.push(v.clone()); }
  q.forEach((u, i) => { u.multiplyScalar(R / m); p.setXYZ(i, u.x, u.y, u.z); }); p.needsUpdate = true; return g;
}
/** 踏石盘：一整块圆石，边缘磨圆，顶上刻一圈槽和一个箭头似的菱形；盖住原来的灰方盒 */
function plateGeo(R: number, H: number) {
  const n = 40, r = rng(31), ring = [[0, H], [.16, H], [.20, H - .012], [.24, H], [.60, H], [.635, H - .020], [.70, H - .020], [.735, H], [.90, H - .004], [.965, H - .022], [1, H - .06], [1.03, -.12]], P: THREE.Vector3[] = [], I: number[] = [], wob = Array.from({ length: n }, (_, i) => 1 + .012 * Math.sin(i * 1.7) + .010 * Math.sin(i * .63 + 2) + (r() - .5) * .012);
  ring.forEach(([k, y], j) => { for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, q = k * R * (j > 7 ? wob[i] : 1); P.push(new THREE.Vector3(Math.cos(a) * q, y + (j > 0 && j < 9 ? (r() - .5) * .003 : 0), Math.sin(a) * q)); } });
  for (let j = 0; j < ring.length - 1; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + (i + 1) % n; if (j) I.push(a, b, a + n); I.push(b, b + n, a + n); }
  return rockGeo(P, I, (v) => { const k = Math.hypot(v.x, v.z) / R; return (k > .625 && k < .71) || (k > .17 && k < .23) ? .42 : k > .97 ? .62 : .95; }, .05, .80);
}

/** 石门上的吊牌：原来的字缺笔画。字不变，换成笔画完整、大一点的字重画一遍 */
function plaque(scene: THREE.Object3D, w: EnvWorld, level: Level) {
  const b = scene.getObjectByName('VIS_plaque_backing') as THREE.Mesh | undefined; if (!b) return; const c = document.createElement('canvas'); c.width = 1024; c.height = 340; const g = c.getContext('2d')!, t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const draw = () => { const r = rng(77); g.fillStyle = '#c9b48c'; g.fillRect(0, 0, 1024, 340); for (let i = 0; i < 260; i++) { g.fillStyle = r() < .5 ? 'rgba(120,88,48,.06)' : 'rgba(255,240,205,.08)'; g.fillRect(r() * 1024, r() * 340, 60 + r() * 320, 1 + r() * 3); } const e = g.createLinearGradient(0, 0, 0, 340); e.addColorStop(0, 'rgba(70,46,22,.30)'); e.addColorStop(.12, 'rgba(70,46,22,0)'); e.addColorStop(.88, 'rgba(70,46,22,0)'); e.addColorStop(1, 'rgba(70,46,22,.36)'); g.fillStyle = e; g.fillRect(0, 0, 1024, 340);
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '700 116px "QHD Round","PingFang SC","Microsoft YaHei",sans-serif'; for (const [s, y] of [['一个人打不开的门', 100], ['是留给朋友的', 242]] as const) { g.fillStyle = 'rgba(255,244,214,.75)'; g.fillText(s, 514, y + 4); g.fillStyle = '#3b2714'; g.fillText(s, 512, y); } t.needsUpdate = true; };
  draw(); document.fonts?.load('700 116px "QHD Round"', '一个人打不开的门是留给朋友的').then(draw, () => {});
  b.geometry.computeBoundingBox(); const q = b.geometry.boundingBox!.clone().applyMatrix4(b.matrixWorld), m = new THREE.Mesh(new THREE.PlaneGeometry((q.max.x - q.min.x) * .94, (q.max.y - q.min.y) * .84), new THREE.MeshLambertMaterial({ map: t, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: .30 })); m.position.set((q.min.x + q.max.x) / 2, (q.min.y + q.max.y) / 2, q.max.z + .012); m.name = 'ch1w_plaque'; m.receiveShadow = true; w.group.add(m);
  // 显隐还是归玩法管（门开了字才出来）：把新字交给它，原来那行缺笔画的字收起来
  const G = level.gate, old = scene.getObjectByName('TEXT_friendship'); if (old) old.visible = false; G.text = m; m.visible = G.open >= .98;
}
/** 藤帘后面垫一层柔和的绿影：从叶缝里看过去不再是一块块灰白。藤帘拨开以后跟着消失 */
function veil(level: Level, w: EnvWorld) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(7.6, 5.2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uA: { value: 1 } }, vertexShader: 'varying vec2 vU; void main(){ vU = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 vU; uniform float uA; void main(){ float n = sin(vU.x * 13.) * sin(vU.y * 9. + vU.x * 5.) * .5 + sin(vU.x * 31. + vU.y * 17.) * .25; float a = smoothstep(1., .55, abs(vU.x)) * smoothstep(1., .45, abs(vU.y)); vec3 c = mix(vec3(.085, .150, .060), vec3(.260, .330, .120), smoothstep(-.7, .9, vU.y + n * .5)); gl_FragColor = vec4(c, a * .88 * uA);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' }));
  m.position.copy(level.vine.pos).add(new THREE.Vector3(0, 2.2, -1.15)); m.position.x = 0; m.name = 'ch1w_veil'; m.renderOrder = 3; m.onBeforeRender = () => { const u = (m.material as THREE.ShaderMaterial).uniforms.uA; u.value = Math.max(0, u.value + (level.vine.collider ? .04 : -.03)); u.value = Math.min(1, u.value); if (!level.vine.collider && u.value <= 0) m.visible = false; }; w.group.add(m);
}

export function dress(w: EnvWorld, scene: THREE.Object3D, level: Level, skip: Set<THREE.Object3D>) {
  const one = (g: THREE.BufferGeometry, m: THREE.Material, name: string) => { const im = new THREE.InstancedMesh(g, m, 1); im.setMatrixAt(0, new THREE.Matrix4()); im.castShadow = im.receiveShadow = true; im.name = 'ch1w_' + name; im.frustumCulled = false; return im; };
  // 玩法道具：影子去网点、桥头木桩的裂纹改成木头自己的颜色（原来是一道道黑锯齿）
  { const seen = new Set<THREE.Material>(), walk = (o: THREE.Object3D) => { if (o === w.group || skip.has(o)) return; one1(o); o.children.forEach(walk); }, one1 = (o: THREE.Object3D) => { const m = o as THREE.Mesh; if (!m.isMesh || !m.receiveShadow && !m.castShadow) return; for (const k of ([] as THREE.Material[]).concat(m.material ?? [])) if (!seen.has(k) && ((k as THREE.MeshStandardMaterial).isMeshStandardMaterial || (k as THREE.MeshLambertMaterial).isMeshLambertMaterial) && !w.owns(k)) { seen.add(k); w.softProp(k); } }; walk(scene); }
  const haulM = new THREE.MeshStandardMaterial({ color: new THREE.Color(.36, .24, .12), emissive: new THREE.Color(.10, .066, .032), roughness: .95, flatShading: true }); for (const n of ['VIS_bridge_haul_L', 'VIS_bridge_haul_R', 'VIS_bridge_rope_1', 'VIS_bridge_rope_-1']) { const m = scene.getObjectByName(n) as THREE.Mesh | undefined; if (m) { m.receiveShadow = false; m.material = haulM; } } // 细绳上的影子是一串黑点；牵引绳的法线是坏的（右边那根几乎全黑、下沿一串黑点），改用按屏幕算面的材质
  plaque(scene, w, level); veil(level, w);
  // 巨石：挂在玩法那颗球下面，跟着滚
  { const b = level.boulder.mesh; b.traverse((o) => { if (o !== b && (o as THREE.Mesh).isMesh) o.visible = false; }); const im = one(boulderGeo(w.geo('blockB')!, level.boulder.radius * 1.03), w.rollRock(), 'boulder'); im.frustumCulled = true; im.geometry.computeBoundingSphere(); b.add(im); const s = b.getWorldScale(new THREE.Vector3()); im.scale.setScalar(1 / s.x); im.position.y = -.09 / s.x; }
  // 石门前两块踏石
  { const g = plateGeo(.86, .128); for (const p of level.gate.pads) { const im = one(g, w.rockMat!, 'plate'); im.position.set(p.pos.x, 0, p.pos.z); im.frustumCulled = true; g.computeBoundingSphere(); w.group.add(im); } for (const v of level.gate.padVis) v.visible = false; }
}
