// 第一章的几件专用布景（只管外观，没有碰撞）：能滚的巨石、石门前的两块踏石盘、玩法道具的材质修整、脚边暗斑的登记。
// 12-26 按严格评审（claude/评审标准_v2.md）加的。石头用环境引擎的同一套石头材质，和路边的石头是同一种料。
import * as THREE from 'three';
import type { EnvWorld } from './ch1_envbase';
import type { Level } from './chapter1';
import { oldStump, propMat } from './ch1_props';
import { bridgeBoards, bridgeHaul, bridgeRopes, gateMortar, gateSign, vineCurtain } from './ch1_bridge';

const rng = (s: number) => () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
/** 带 vcol（R 明暗、G 风、B 礁石、A 类别）的石头几何：法线按面角度平滑，大棱保留 */
function rockGeo(P: THREE.Vector3[], I: number[], shade: (p: THREE.Vector3, n: THREE.Vector3) => number, a = 0, keep = .82) {
  const fn: THREE.Vector3[] = [], inc: number[][] = P.map(() => []); for (let t = 0; t < I.length; t += 3) { const [A, B, C] = [P[I[t]], P[I[t + 1]], P[I[t + 2]]]; fn.push(B.clone().sub(A).cross(C.clone().sub(A))); for (let e = 0; e < 3; e++) inc[I[t + e]].push(t / 3); }
  const fu = fn.map((n) => n.clone().normalize()), pos: number[] = [], nor: number[] = [], col: number[] = [], idx: number[] = [], key = new Map<string, number>();
  for (let t = 0; t < I.length; t += 3) for (let e = 0; e < 3; e++) { const v = I[t + e], n = new THREE.Vector3(); for (const f of inc[v]) if (fu[f].dot(fu[t / 3]) > keep) n.add(fn[f]); n.normalize(); const k = `${v}|${n.x.toFixed(2)}|${n.y.toFixed(2)}|${n.z.toFixed(2)}`; let i = key.get(k); if (i === undefined) { i = pos.length / 3; key.set(k, i); pos.push(P[v].x, P[v].y, P[v].z); nor.push(n.x, n.y, n.z); col.push(shade(P[v], n), 0, 0, a); } idx.push(i); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); g.setAttribute('vcol', new THREE.Float32BufferAttribute(col, 4)); g.setIndex(idx); return g;
}
/** 踏石盘：一整块圆石，边缘磨圆，顶上刻一圈槽和一个箭头似的菱形；盖住原来的灰方盒 */
function plateGeo(R: number, H: number) {
  const n = 40, r = rng(31), ring = [[0, H], [.16, H], [.20, H - .012], [.24, H], [.60, H], [.635, H - .020], [.70, H - .020], [.735, H], [.90, H - .004], [.965, H - .022], [1, H - .06], [1.03, -.12]], P: THREE.Vector3[] = [], I: number[] = [], wob = Array.from({ length: n }, (_, i) => 1 + .012 * Math.sin(i * 1.7) + .010 * Math.sin(i * .63 + 2) + (r() - .5) * .012);
  ring.forEach(([k, y], j) => { for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, q = k * R * (j > 7 ? wob[i] : 1); P.push(new THREE.Vector3(Math.cos(a) * q, y + (j > 0 && j < 9 ? (r() - .5) * .003 : 0), Math.sin(a) * q)); } });
  for (let j = 0; j < ring.length - 1; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + (i + 1) % n; if (j) I.push(a, b, a + n); I.push(b, b + n, a + n); }
  return rockGeo(P, I, (v) => { const k = Math.hypot(v.x, v.z) / R; return (k > .625 && k < .71) || (k > .17 && k < .23) ? .42 : k > .97 ? .62 : .95; }, .05, .80);
}

/** 藤帘后面垫一层柔和的绿影：从叶缝里看过去不再是一块块灰白。藤帘拨开以后跟着消失 */
function veil(level: Level, w: EnvWorld) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(6.6, 6.0), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uA: { value: 1 } }, vertexShader: 'varying vec2 vU; varying float vD; void main(){ vU = uv * 2. - 1.; vec4 q = modelViewMatrix * vec4(position, 1.); vD = -q.z; gl_Position = projectionMatrix * q; }', fragmentShader: 'varying vec2 vU; varying float vD; uniform float uA; float hs(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5); } float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hs(i), hs(i + vec2(1., 0.)), f.x), mix(hs(i + vec2(0., 1.)), hs(i + vec2(1., 1.)), f.x), f.y); } void main(){ float n = sin(vU.x * 13.) * sin(vU.y * 9. + vU.x * 5.) * .5 + sin(vU.x * 31. + vU.y * 17.) * .25; float fr = smoothstep(30., 45., vD), a = smoothstep(1., mix(.25, .78, fr), length(vec2(vU.x, max(vU.y, 0.)) + n * .07 * (1. - fr))) * smoothstep(1., .55, -vU.y * (1. - fr)); float y0 = vU.y * .5 + .5; vec3 c = mix(vec3(.085, .125, .040), vec3(.260, .300, .110), smoothstep(.0, 1., y0 + n * .25)); c = mix(c, vec3(.120, .165, .075), fr); { /* 远看：拱门两边垂着的藤叶剪影，中间留一个不规则的口子 */ float w1 = vn(vU * vec2(5., 3.)) * .6 + vn(vU * vec2(13., 6.) + 7.) * .4 - .5, w2 = vn(vU * vec2(26., 9.) + 3.) - .5, rr = length(vec2(vU.x * 1.10, max(vU.y, 0.) * 1.22)) + w1 * .10; float w3 = vn(vec2(vU.x * 15., vU.y * 1.3 + 4.)) * .65 + vn(vec2(vU.x * 34., vU.y * 2.6)) * .35 - .5, in1 = smoothstep(.98, .90, rr) * smoothstep(-.10, .06, vU.y + .78 + w3 * .55), f2 = smoothstep(-.12, .10, rr - .62 + w1 * .5 + w2 * .18); vec3 cf = mix(vec3(.120, .155, .060), vec3(.225, .265, .105), smoothstep(-.35, .35, w1 + w2 * .5 + vU.y * .2)); a = mix(a * a * .66 * (.8 + .4 * n), in1 * mix(.84, .95, f2), fr); c = mix(c, mix(mix(vec3(.340, .355, .185), vec3(.200, .240, .105), smoothstep(-.9, .3, vU.y + w1 * .5)) * (1. + w3 * 1.5), cf * (1. + w3 * .9), f2), fr); } gl_FragColor = vec4(c, a * uA); // 后面垫几层藤的剪影：远看、从背面看也是一帘藤，不是一块绿板\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' }));
  m.position.copy(level.vine.pos).add(new THREE.Vector3(0, 2.7, -1.15)); m.position.x = 0; m.name = 'ch1w_veil'; m.renderOrder = 3; m.onBeforeRender = (_r, _s, cam) => { m.position.z = level.vine.pos.z + (cam.matrixWorld.elements[14] > level.vine.pos.z ? -1.0 : cam.matrixWorld.elements[14] < level.vine.pos.z - 30 ? -1.0 : .9); m.updateMatrixWorld(); m.modelViewMatrix.multiplyMatrices(cam.matrixWorldInverse, m.matrixWorld); const u = (m.material as THREE.ShaderMaterial).uniforms.uA; const fr = Math.abs(cam.matrixWorld.elements[14] - level.vine.pos.z) > 30; u.value = level.vine.collider ? Math.min(1, u.value + .04) : fr ? 1. : Math.max(0, u.value - .03); /* 藤帘拨开以后：走近看是空的；从河对岸远远望过来，门洞里留一团林子的暗影，不是一块发白的方片 */ }; w.group.add(m);
}

/** 石门左墙最上面两层：探出来的长石条往里收，墙头成了一级一级塌下来的样子（只动看得见的模型，碰撞另有一份） */
function gateEnd(scene: THREE.Object3D) {
  const v = new THREE.Vector3(), iM = new THREE.Matrix4(); scene.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh || !/^VIS_(weathered_masonry_wings|soft_broken_wing_caps|soft_moss_top_rim|growth_)/.test(m.name) || m.userData.gateEnd) return; m.userData.gateEnd = true; m.updateWorldMatrix(true, false); iM.copy(m.matrixWorld).invert();
    const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); if (v.x > -4.45 || v.x < -5.6 || v.y < 2.02) continue; const k = v.y < 2.71 ? .84 : v.y < 3.2 ? .50 : .34; v.x = -4.45 + (v.x + 4.45) * k; v.applyMatrix4(iM); p.setXYZ(i, v.x, v.y, v.z); } p.needsUpdate = true; });
}
export function dress(w: EnvWorld, scene: THREE.Object3D, level: Level, skip: Set<THREE.Object3D>, sun: THREE.Vector3) {
  const one = (g: THREE.BufferGeometry, m: THREE.Material, name: string) => { const im = new THREE.InstancedMesh(g, m, 1); im.setMatrixAt(0, new THREE.Matrix4()); im.castShadow = im.receiveShadow = true; im.name = 'ch1w_' + name; im.frustumCulled = false; return im; };
  // 玩法道具：影子去网点、桥头木桩的裂纹改成木头自己的颜色（原来是一道道黑锯齿）
  { const seen = new Set<THREE.Material>(), walk = (o: THREE.Object3D) => { if (o === w.group || skip.has(o)) return; one1(o); o.children.forEach(walk); }, one1 = (o: THREE.Object3D) => { const m = o as THREE.Mesh; if (!m.isMesh || !m.receiveShadow && !m.castShadow) return; for (const k of ([] as THREE.Material[]).concat(m.material ?? [])) if (!seen.has(k) && ((k as THREE.MeshStandardMaterial).isMeshStandardMaterial || (k as THREE.MeshLambertMaterial).isMeshLambertMaterial) && !w.owns(k)) { seen.add(k); w.softProp(k); } }; walk(scene); }
  gateSign(scene, w.group, level, sun); w.softProp(gateMortar(w.group).material as THREE.Material); bridgeRopes(level, sun); bridgeHaul(scene, level, sun); bridgeBoards(level); vineCurtain(level); veil(level, w);
  // 巨石：挂在玩法那颗球下面，跟着滚
  { const b = level.boulder.mesh; b.traverse((o) => { if (o !== b && (o as THREE.Mesh).isMesh) o.visible = false; }); const im = one(w.geo('bould')!.clone().scale(level.boulder.radius * 1.02, level.boulder.radius * 1.02, level.boulder.radius * 1.02), w.rollRock(), 'boulder'); im.frustumCulled = true; im.geometry.computeBoundingSphere(); b.add(im); const s = b.getWorldScale(new THREE.Vector3()); im.scale.setScalar(1 / s.x); im.position.y = -.05 / s.x; }
  { const o = scene.getObjectByName('VIS_old_stump') as THREE.Mesh | undefined; if (o?.isMesh) { o.geometry = oldStump(); o.material = propMat(); o.castShadow = o.receiveShadow = true; } }   // 西边小路尽头挂铁钩的木桩
  gateEnd(scene);
  // 石门前两块踏石
  { const g = plateGeo(.86, .128); for (const p of level.gate.pads) { const im = one(g, w.rockMat!, 'plate'); im.position.set(p.pos.x, 0, p.pos.z); im.frustumCulled = true; g.computeBoundingSphere(); w.group.add(im); } for (const v of level.gate.padVis) v.visible = false; }
}
