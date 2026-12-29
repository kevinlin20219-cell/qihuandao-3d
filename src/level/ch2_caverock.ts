// 瀑布后山洞的样子：洞壁和地面是一整件雕好的模型（tools/envart/ch12/cave.py 出，光已经烘在顶点上：洞口天光、天窗弹开的光、左右两组灯各一份），
// 石头纹路、墙上的画（cave_tex.py 出）都在同一份着色里，一次画完。另有水潭、天窗的光柱、灰尘、发光的小蘑菇、从天窗垂下来的藤。
import * as THREE from 'three';
import binUrl from './tex12/cave.wasm?url';
import floorUrl from './tex12/cave_floor.webp?url';
import rockUrl from './tex12/cave_rock.webp?url';
import muralUrl from './tex12/mural.webp?url';
import { join as joinP, propMat, tex12 } from './ch1_props';
import { part } from './ch1_bench';
import { rng } from './ch2_props';
import { FLOWS } from './ch2_spots';

type V3 = [number, number, number];
/** 五盏灯挂在哪（和 cave.py 里的 LAMPS 一样，光是照着这个位置烘的） */
export const LAMPS: V3[] = [[3.45, 2.50, -2.75], [2.15, 3.42, -3.30], [.05, 3.78, -3.50], [-2.05, 3.42, -3.30], [-3.4, 2.50, -2.75]];
/** 天窗的光柱：从顶上的洞斜着照到小水车旁边 */
const BT = new THREE.Vector3(-1.30, 8.3, -1.87), BF = new THREE.Vector3(-.45, 0, -.62), BR = .82;
const SHROOM: [number, number, number, number][] = [[-4.95, .30, 2.10, 6], [4.75, .22, 2.35, 6], [-4.45, .22, -2.75, 5], [4.55, .22, -2.45, 5], [-5.05, .28, .30, 4]];
const LIT = `uniform float uK[5]; uniform vec3 uL[5]; uniform float uT, uB;
vec3 lampDir(vec3 p){ vec3 s = vec3(0., .001, 0.); for (int i = 0; i < 5; i++) { vec3 d = uL[i] - p; s += d * uK[i] / pow(dot(d, d) + .2, 1.5); } return s; }`;

export class CaveRock {
  o = new THREE.Group(); ready = false; rockTex: THREE.Texture; private owned: { dispose(): void }[] = [];
  constructor(private U: Record<string, THREE.IUniform>) {
    const rk = tex12(rockUrl, false), fl = tex12(floorUrl, false), mu = tex12(muralUrl, true); for (const t of [rk, fl]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; } mu.anisotropy = 8; this.rockTex = rk; const hd = new THREE.TextureLoader().load('models/hero_v1/hero_rock_d.webp'); hd.wrapS = hd.wrapT = THREE.RepeatWrapping; hd.anisotropy = 8; this.owned.push(hd); U.tHD = { value: hd }; Object.assign(U, { uB: { value: 1 }, tRock: { value: rk }, tFloor: { value: fl }, tMural: { value: mu }, uG: { value: SHROOM.map((q) => new THREE.Vector3(q[0], q[1], q[2])) } });
    this.owned.push(rk, fl, mu); this.beam(); this.pools(); this.shrooms(); this.vines(); void this.load();
  }
  private put(g: THREE.BufferGeometry, m: THREE.Material, name: string, order = 0) { const o = new THREE.Mesh(g, m); o.name = name; o.renderOrder = order; this.o.add(o); this.owned.push(g); if (m !== propMat()) this.owned.push(m); return o; }
  dispose() { this.gone = true; for (const q of this.owned) q.dispose(); this.owned = []; }
  private gone = false; private pool: THREE.Mesh | null = null;
  /** 水潭每一点离底多深：从洞的模型上量 */
  private depths(P: Float32Array) {
    const g = this.pool!.geometry, p = g.attributes.position as THREE.BufferAttribute, d = g.attributes.dep as THREE.BufferAttribute, H = new Map<number, number[]>(), S = .16, K = (x: number, z: number) => Math.floor(x / S) * 1000 + Math.floor(z / S); for (let i = 0; i < P.length; i += 3) if (P[i + 1] < .5) { const k = K(P[i], P[i + 2]), l = H.get(k); if (l) l.push(i); else H.set(k, [i]); }
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); let w = 0, y = 0; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const j of H.get(K(x + a * S, z + b * S)) ?? []) { const q = (P[j] - x) ** 2 + (P[j + 2] - z) ** 2, e = 1 / (q * q + 1e-5); w += e; y += e * P[j + 1]; } let r = 9; FLOWS.forEach(([a, b], k) => { const R = [1.02, 1.22, 1.82][k]; r = Math.min(r, Math.hypot((x - a - Math.sign(a) * .25) / R, (z - b) * 1.1 / R)); }); const e = Math.max(0, Math.min(1, (r - .78) / .22)); d.setX(i, (w > 0 ? -.055 - y / w : .10) - .10 * e * e * (3 - 2 * e)); } d.needsUpdate = true;
  }
  private async load() {
    const r = await fetch(binUrl); if (!r.ok) throw new Error('cave.wasm ' + r.status); const b = await r.arrayBuffer(); if (this.gone) return; const [nv, ni] = new Uint32Array(b, 0, 2), Q = new Int16Array(b, 8, nv * 4), P = new Float32Array(nv * 3); for (let i = 0; i < nv; i++) { P[i * 3] = Q[i * 4] / 3600; P[i * 3 + 1] = Q[i * 4 + 1] / 3600; P[i * 3 + 2] = Q[i * 4 + 2] / 3600; }
    let o = 8 + nv * 8; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(b, o, nv * 4), 4, true)); o += nv * 4; g.setAttribute('li', new THREE.BufferAttribute(new Uint8Array(b, o, nv * 4), 4, true)); o += nv * 4; g.setAttribute('mt', new THREE.BufferAttribute(new Uint8Array(b, o, nv * 4), 4, true)); o += nv * 4; g.setIndex(new THREE.BufferAttribute(new Uint16Array(b, o, ni), 1)); g.computeBoundingSphere();
    const rock = this.rock(); this.put(g, rock, 'ch2x_shell'); this.put(this.rims(g), rock, 'ch2x_rims'); this.depths(P); this.ready = true;
  }
  /** 水潭边上围一圈石头：大小、朝向打散，半截埋在地里；光从旁边的洞壁模型上取，和洞里一起亮 */
  private rims(shell: THREE.BufferGeometry) {
    const q = rng(77), P = shell.attributes.position as THREE.BufferAttribute, L = shell.attributes.li as THREE.BufferAttribute, pos: number[] = [], nor: number[] = [], li: number[] = [], mt: number[] = []; const v = new THREE.Vector3(), low: number[] = []; for (let i = 0; i < P.count; i++) if (P.getY(i) < .35 && P.getY(i) > -.02) low.push(i);
    FLOWS.forEach(([a, b], k) => { const R = [1.02, 1.22, 1.82][k], cx = a + Math.sign(a) * .25, n = [13, 15, 21][k]; for (let j = 0; j < n; j++) { const t = (j + (q() - .5) * .55) / n * 6.283, open = Math.cos(t - Math.atan2(1.2 - b, -a)) > .55; /* 朝洞中间的一边只放矮石头，不挡木架 */ const s = (open ? .10 : .16) + q() * (open ? .07 : .17), x = cx + Math.cos(t) * (R * .93 + s * .3), z = b + Math.sin(t) * (R / 1.1 * .93 + s * .3), yaw = q() * 6.28, sx = s * (1.1 + q() * .6), sy = s * (.55 + q() * .35), sz = s * (.8 + q() * .4), id = q(), wet = .45 + q() * .4, ms = q() < .35 ? .75 : .15;
      const g: THREE.BufferGeometry = new THREE.IcosahedronGeometry(1, 3); const p = g.attributes.position as THREE.BufferAttribute, cut = Array.from({ length: 9 }, () => new THREE.Vector3(q() - .5, q() * .8 - .2, q() - .5).normalize()), cd = cut.map(() => .66 + q() * .22); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); for (let c = 0; c < 9; c++) { const o = v.dot(cut[c]) - cd[c]; if (o > 0) v.addScaledVector(cut[c], -o * .92); } p.setXYZ(i, v.x * sx, v.y * sy, v.z * sz); } g.computeVertexNormals(); g.rotateY(yaw); let best = -1, bd = 1e9; for (const i of low) { const d = (P.getX(i) - x) ** 2 + (P.getZ(i) - z) ** 2; if (d < bd) { bd = d; best = i; } }
      const N = g.attributes.normal, l4 = best < 0 ? [.4, .2, .2, .2] : [L.getX(best), L.getY(best), L.getZ(best), L.getW(best)]; for (let i = 0; i < p.count; i++) { const y = p.getY(i) + sy * .30, up = N.getY(i), sh = .72 + .28 * Math.max(0, Math.min(1, y / (sy * .9))), e = sh * (.88 + .22 * Math.max(0, up)); pos.push(p.getX(i) + x, y - .02, p.getZ(i) + z); nor.push(N.getX(i), N.getY(i), N.getZ(i)); li.push(...l4.map((c) => Math.min(1, Math.max(c, .16) * 1.08 * e))); mt.push(wet * Math.max(0, 1 - y / sy), ms * Math.max(0, up), .30 + .55 * Math.max(0, Math.min(1, y / sy)), id); } g.dispose(); } });
    const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); o.setAttribute('li', new THREE.Float32BufferAttribute(li, 4)); o.setAttribute('mt', new THREE.Float32BufferAttribute(mt, 4)); return o;
  }
  /** 石头、地面、墙上的画。li = 四份烘好的光；mt = 湿、苔藓、凹凸、每块石头自己的深浅 */
  private rock() {
    return new THREE.ShaderMaterial({ uniforms: this.U, vertexShader: 'attribute vec4 li, mt; varying vec3 vP, vN, vE; varying vec4 vL, vM; void main(){ vP = position; vN = normal.xyz; vL = li * li; vM = mt; vE = cameraPosition - (modelMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `varying vec3 vP, vN, vE; varying vec4 vL, vM; uniform vec4 uTorch, uAct[8]; uniform vec3 uG[5]; uniform sampler2D tRock, tFloor, tMural, tHD;
${LIT}
// 把圆滚滚的石头削成一面一面：整个洞一组朝向（像天然石头的劈裂面），取最近的那面；e = 离棱边多近
vec3 facet(vec3 g, float id, out float e){ float b1 = -2., b2 = -2.; vec3 r = g, r2 = g; for (int i = 0; i < 18; i++) { float k = float(i) + .5, y = 1. - k / 9., q = sqrt(1. - y * y), a = k * 2.39996 + id * 41.; vec3 d = normalize(vec3(cos(a) * q, y, sin(a) * q) + .34 * sin(vec3(k * 3.1, k * 5.7, k * 7.3) + id * 60.)); float t = dot(g, d); if (t > b1) { b2 = b1; r2 = r; b1 = t; r = d; } else if (t > b2) { b2 = t; r2 = d; } } e = 1. - smoothstep(.0, .085, b1 - b2); return normalize(mix(r, r2, .5 * e)); }
void main(){ vec3 g = normalize(vN), w = pow(abs(g), vec3(6.)); w /= w.x + w.y + w.z; vec3 P = vP; /* 不能按石头编号错开：编号在两块石头之间是渐变的，会把石纹扭成一圈圈木纹 */
 float fl = smoothstep(.62, .86, g.y) * smoothstep(.34, .10, vP.y);
 vec3 rx = texture2D(tRock, P.zy * .55, -.7).rgb, ry = texture2D(tRock, P.xz * .55, -.7).rgb, rz = texture2D(tRock, P.xy * .55, -.7).rgb, f1 = texture2D(tFloor, vP.xz * .47, -.6).rgb, f2 = texture2D(tFloor, vP.zx * .173 + .37).rgb;
 ry = mix(ry, vec3(mix(f1.rg, f2.rg, .32), f1.b * .72 + f2.b * .28), fl); float h = rx.b * w.x + ry.b * w.y + rz.b * w.z;
 vec3 sl = vec3(0., rx.g * 2. - 1., rx.r * 2. - 1.) * w.x + vec3(ry.r * 2. - 1., 0., ry.g * 2. - 1.) * w.y + vec3(rz.r * 2. - 1., rz.g * 2. - 1., 0.) * w.z;
 { float nr = smoothstep(26., 10., length(vE)) * (1. - fl), pl0 = step(vP.z, -3.0) * step(abs(vP.x), 4.6) * step(vP.y, 4.) * smoothstep(.5, .8, g.z); if (nr > 0.) { vec3 T = P * .70; vec4 a1 = texture2D(tHD, vec2(T.z, -T.y) + .21), a2 = texture2D(tHD, T.xz + .47), a3 = texture2D(tHD, vec2(T.x, -T.y) + .69); h = clamp(h * mix(1., .55, nr) + .225 * nr + ((a1.b * w.x + a2.b * w.y + a3.b * w.z) - .5) * .72 * nr * (1. - .6 * pl0), 0., 1.); a1.rg = a1.rg * 2. - 1.; a2.rg = a2.rg * 2. - 1.; a3.rg = a3.rg * 2. - 1.; sl = sl * mix(1., .45, nr) + vec3(a3.r * w.z + a2.r * w.y, a1.g * w.x + a3.g * w.z, a1.r * w.x - a2.g * w.y) * 1.25 * nr; } } // 近处的石面：通用精修石头的小凿面和细裂纹
 float big = texture2D(tRock, P.xy * .055 + P.zz * vec2(.043, .021)).b, mid = texture2D(tFloor, P.zy * .11 + P.xx * vec2(.07, .03)).b, wet = vM.x, cav = vM.z;
 // 画：正面一大幅，两边斜墙各一幅；颜料掉在缝里的少，凸起的地方多
 vec4 pg = vec4(0.); float pl = 0.; { float ax = abs(vP.x), u = (ax - 4.42) * .73 + (vP.z + 3.30) * .68; vec2 q = vec2((vP.x + 3.1) / 6.2, (vP.y - .30) / 3.3), e = vec2(sign(vP.x) * u / 2.1 + .5, (vP.y - .42) / 2.1); vec2 dx = dFdx(q), dy = dFdy(q), ex = dFdx(e), ey = dFdy(e);
  if (vP.z < -2.2 && g.z > .1) { if (q.x > .003 && q.x < .997 && q.y > .003 && q.y < .997 && vP.z < -3.75) pg = textureGrad(tMural, q * vec2(.75, 1.), dx * vec2(.75, 1.), dy * vec2(.75, 1.)); else if (ax > 3.3 && e.x > .01 && e.x < .99 && e.y > .01 && e.y < .99) pg = textureGrad(tMural, vec2(.75 + e.x * .25, (vP.x < 0. ? .5 : 0.) + e.y * .5), ex * vec2(.25, .5), ey * vec2(.25, .5)); } pg.a *= mix(.74, 1., smoothstep(.10, .34, h)) * mix(.7, 1., smoothstep(.15, .40, cav)); pg.a *= mix(.62, 1., clamp((uK[0] + uK[1] + uK[2] + uK[3] + uK[4]) * .2 + uTorch.w * smoothstep(1.05, .55, distance(vP.xy, uTorch.xy)), 0., 1.)); vec2 jt = (vec2(mid, big) - .5) * .16, qq = q + jt, ee = e + jt * 1.6, m1 = smoothstep(vec2(-.10, -.12), vec2(.14, .20), qq) * smoothstep(vec2(1.10, 1.12), vec2(.86, .80), qq), m2 = smoothstep(vec2(-.04), vec2(.42), ee) * smoothstep(vec2(1.04), vec2(.58), ee); if (ax > 3.3 && vP.z > -3.75) pg.a *= smoothstep(.0, .10, min(min(ee.x, 1. - ee.x), min(ee.y, 1. - ee.y)) + (h - .5) * .12); pl = max(m1.x * m1.y * step(vP.z, -3.6), m2.x * m2.y * .62 * step(3.0, ax) * step(vP.z, -1.9)) *  smoothstep(.2, .5, g.z); pl = smoothstep(.10, .85, pl * (.55 + 1.1 * mid) * (.75 + .5 * h)); }
 float fe, fk = (1. - fl) * (1. - .85 * pl); vec3 fg = facet(g, .37, fe); vec3 n = normalize(mix(g, fg, .70 * fk) + sl * mix(.80, .75, fl) * (1. - .45 * pl)); fe *= fk;
 vec3 a = mix(vec3(.265, .215, .170), mix(vec3(.385, .318, .245), vec3(.53, .455, .355), smoothstep(.45, .95, h)), smoothstep(.02, .50, h)); a = mix(a, vec3(.545, .468, .358) * (.84 + .26 * h), pl * .62); a *= mix(vec3(.80, .90, 1.02), vec3(1.10, .99, .86), smoothstep(.30, .72, big)) * (.90 + .20 * vM.w) * mix(.92, 1.06, mid);
 float bd = sin((vP.y + vP.x * .10 + vP.z * .06) * 9. + big * 7.); a = mix(a, a * vec3(1.16, .86, .68), smoothstep(.55, .95, bd) * .45 * (1. - fl));
 a = mix(a, mix(vec3(.200, .158, .118), mix(vec3(.295, .238, .178), vec3(.43, .375, .30), smoothstep(.45, .92, h)), smoothstep(.02, .45, h)) * (.78 + .44 * mid) * mix(vec3(.86, .95, 1.05), vec3(1.06, 1., .9), big), fl);
 a *= mix(mix(.66, .30, fl), 1.05, smoothstep(.08, .56, cav)) * (1. + .16 * smoothstep(.62, .92, cav) * (1. - fl)); a *= mix(mix(vec3(.60, .64, .74), vec3(.74, .75, .80), smoothstep(5., 1., vP.y)), vec3(1.), max(fl, smoothstep(.05, .5, pl))); a *= 1. + .16 * smoothstep(.3, .8, pl); /* 洞壁、洞顶收暗一档，碎石的亮边不抢；画那几面墙亮一点，一眼先看到画 */ a *= 1. - .22 * smoothstep(.06, -.05, vP.y) * smoothstep(.10, .5, wet); float ms = smoothstep(.34, .62, vM.y * (.50 + .85 * mid) + (h - .5) * .30); a = mix(a, mix(vec3(.035, .060, .014), vec3(.20, .28, .070), h) * (.75 + .5 * big), ms);
 float ww = clamp(wet * 1.25 - (h - .5) * .35 * step(.02, wet), 0., 1.); a *= 1. - .50 * ww; a = mix(a, pow(pg.rgb, vec3(1.22)) * (.74 + .30 * h), pg.a * .97);
 a *= 1. - .20 * fk * (1. - smoothstep(-.4, .5, fg.y)); // 棱上磨亮一线，朝下的面压一点
 // 光：烘好的四份乘上各自的亮度，再按凹凸微调
 float kr = (uK[0] + uK[1] + uK[2] * .5) / 2.5, kl = (uK[4] + uK[3] + uK[2] * .5) / 2.5, kk = (kr + kl) * .5; vec3 D = normalize(vec3(0., .28, 1.)), ld = lampDir(vP), V = normalize(vE); float lm = length(ld); vec3 ln = ld / lm;
 float fd = clamp((dot(n, D) + .55) / (dot(g, D) + .55 + .08), .45, 1.7), fm = clamp((dot(n, ln) + .35) / (max(dot(g, ln), -.1) + .42), .35, 1.9);
 vec3 L = vec3(.50, .74, 1.02) * vL.x * 1.25 * fd * mix(1., .75, kk) + vec3(.66, .84, 1.) * vL.y * 1.10 * uB * mix(1., .55, kk) + (vL.z * kr + vL.w * kl) * 2.25 * vec3(1.18, .74, .39) * fm * mix(1., .80, pl) + vec3(.034, .046, .064) * (.75 + .25 * n.y) + vec3(.075, .046, .026) * kk;
 // 天窗直射的一块光，边上有藤叶的影子
 { float t = (8.3 - vP.y) / 8.3; vec3 ax = vec3(${(BF.x - BT.x).toFixed(3)}, -8.3, ${(BF.z - BT.z).toFixed(3)}), c = vec3(${BT.x}, 8.3, ${BT.z}) + ax * t; vec2 q = vP.xz - c.xz; float r = length(q) / (${BR} * (.62 + .38 * t)), lf = texture2D(tFloor, q * .19 + vec2(sin(uT * .5) * .006, .2)).b; L += vec3(1.02, 1.10, 1.02) * uB * 1.5 * smoothstep(1.02, .70, r + (lf - .5) * .55) * mix(.42, 1., smoothstep(.30, .52, lf)) * max(0., dot(n, normalize(-ax))) * step(vP.y, 4.0); }
 { vec3 d = vec3(${BF.x.toFixed(2)}, 1.4, ${BF.z.toFixed(2)}) - vP; float r = dot(d, d); L += vec3(.60, .70, .74) * uB * (1. - .85 * kk) * (1.50 / (1. + r * .11)) * clamp(dot(n, normalize(d)) * .6 + .5, 0., 1.); } // 天窗那块亮地往四周反出来的光：没点灯时石板、洞壁朝里的一面分得出来
 for (int i = 0; i < 5; i++) { vec3 d = uG[i] - vP; float r = dot(d, d); L += vec3(.05, .62, .56) * .30 * (.75 + .25 * sin(uT * 1.1 + float(i) * 2.)) * exp(-r * 3.2); }
 float tq = uTorch.w * smoothstep(1.05, .55, distance(vP.xy, uTorch.xy)) * smoothstep(1.6, .4, abs(vP.z - uTorch.z)); L += vec3(1.5, 1.35, 1.0) * tq;
 for (int i = 0; i < 8; i++) { float d = distance(vP.xz, uAct[i].xy) / uAct[i].z; L *= 1. - uAct[i].w * smoothstep(1., .12, d) * fl; }
 L = L / (1. + max(0., dot(L, vec3(.33)) - .62) * .62);
 // 湿石头的反光
 vec3 S = vec3(0.); float gl = clamp(ww * .9 + .10 * fl + .05, 0., 1.) * (.4 + .9 * h); { vec3 H1 = normalize(ln + V), H2 = normalize(D + V); S += vec3(1., .66, .34) * min(1.6, lm * 1.6) * (pow(max(0., dot(n, H1)), 46.) * 1.2 + pow(max(0., dot(n, H1)), 12.) * .16) * gl * smoothstep(.0, .10, vL.z * kr + vL.w * kl); S += vec3(.42, .66, .92) * vL.x * (pow(max(0., dot(n, H2)), 22.) * .9 + pow(1. - max(0., dot(n, V)), 4.) * .55) * gl; }
 gl_FragColor = vec4(a * L + S * (1. - pg.a * .7), 1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` });
  }
  /** 三个水潭：深浅不一的绿水，落水的地方一圈圈往外荡，映着灯光 */
  private pools() {
    const l: THREE.BufferGeometry[] = []; FLOWS.forEach(([a, b], k) => { const R = [1.02, 1.22, 1.82][k], g = new THREE.PlaneGeometry(2, 2, 44, 44); g.rotateX(-Math.PI / 2); g.scale(R, 1, R / 1.1); g.translate(a + Math.sign(a) * .25, -.055, b); const n = g.attributes.position.count, q = new Float32Array(n * 3), fx = a + [-.10, -.12, .16][k]; for (let i = 0; i < n; i++) q.set([fx, b, [.35, .60, 1][k]], i * 3); g.setAttribute('normal', new THREE.BufferAttribute(q, 3)); l.push(g); });
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: this.U, vertexShader: 'attribute float dep; varying vec3 vP, vE, vF; varying float vR; void main(){ vP = position; vF = normal; vR = dep; vE = cameraPosition - (modelMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `varying vec3 vP, vE, vF; varying float vR; uniform sampler2D tRock, tFloor;
${LIT}
void main(){ vec2 d = vP.xz - vF.xy; float r = length(d) + .001, k = vF.z; vec3 a1 = texture2D(tRock, vP.xz * .55 + vec2(uT * .021, uT * .033)).rgb, a2 = texture2D(tRock, vP.zx * .83 - vec2(uT * .027, uT * .018)).rgb; vec2 rp = d / r * sin(r * 24. - uT * 7.5) * .34 * exp(-r * 1.1) * k + (a1.rg + a2.rg - 1.) * .42; vec3 n = normalize(vec3(rp.x, 1., rp.y)), V = normalize(vE), R = reflect(-V, n);
 float kk = (uK[0] + uK[1] + uK[2] + uK[3] + uK[4]) * .2, fr = .06 + .94 * pow(1. - max(0., dot(n, V)), 4.), sh = vR + .034 + (texture2D(tFloor, vP.xz * .5).b - .5) * .022, dp = smoothstep(.0, .13, sh); vec3 c = mix(vec3(.17, .30, .235), vec3(.010, .082, .104), dp) * (vec3(.62, .78, .86) + vec3(.75, .62, .46) * kk * .80);
 // 倒影：上面是暗的洞顶，朝镜头这边亮（洞口），灯是一颗颗暖光
 vec3 S = mix(vec3(.030, .042, .055) + vec3(.12, .085, .055) * kk, vec3(.20, .33, .44), smoothstep(-.1, .9, R.z) * .55); for (int i = 0; i < 5; i++) { vec3 q = normalize(uL[i] - vP); float s = max(0., dot(R, q)); S += vec3(1., .66, .32) * uK[i] * (pow(s, 110.) * 5. + pow(s, 14.) * .16); } { vec3 q = normalize(vec3(${BT.x.toFixed(2)}, 8.3, ${BT.z.toFixed(2)}) - vP); float s = max(0., dot(R, q)); S += vec3(.62, .86, 1.) * uB * (pow(s, 60.) * 2.4 + pow(s, 9.) * .22); } S += vec3(.22, .36, .42) * uB * (1. - .7 * kk) * smoothstep(.10, .26, n.x * .6 + n.z); c = mix(c, S, clamp(fr * 1.2 + .10, 0., .62));
 float an = atan(d.y, d.x) * .15915, fo = textureLod(tFloor, vec2(an * 2., r * .42 - uT * .11), 1.5).b * .6 + textureLod(tFloor, vec2(an * 5. + .3, r * .95 - uT * .19), 1.5).b * .4, f = smoothstep(.95 * k + .10, .06, r + (fo - .5) * .55) * smoothstep(.36, .60, fo + .25 * k * exp(-r * 3.)) + smoothstep(.10, .0, abs(fract(r * 2.1 - uT * .55) - .5) - .02 + r * .06) * .16 * k * exp(-r * .9); f = max(f, smoothstep(.030, .012, abs(sh - .022 - .012 * sin(uT * 1.1 + an * 18.))) * .28); c = mix(c, vec3(.62, .74, .78) * (.34 + .62 * kk + .12), clamp(f, 0., 1.) * .88);
 gl_FragColor = vec4(c, smoothstep(.0, .035, sh) * mix(.30, .95, dp));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` }); const pm = this.put(((): THREE.BufferGeometry => { const o = joinRaw(l); l.forEach((g) => g.dispose()); return o; })(), m, 'ch2x_pools', 2); pm.geometry.setAttribute('dep', new THREE.BufferAttribute(new Float32Array(pm.geometry.attributes.position.count), 1)); this.pool = pm;
  }
  /** 天窗的光柱和里面飘着的灰尘 */
  private beam() {
    const N = 28, H = 14, P: number[] = [], A: number[] = [], I: number[] = [], D = BF.clone().sub(BT), v = new THREE.Vector3(), n = new THREE.Vector3(); for (let j = 0; j <= H; j++) { const y = 5.5 - 5.52 * j / H, t = (8.3 - y) / 8.3, r = BR * (.62 + .38 * t) * .97; v.copy(BT).addScaledVector(D, t); for (let i = 0; i <= N; i++) { const a = i / N * 6.28319; n.set(Math.cos(a), 0, Math.sin(a)); P.push(v.x + n.x * r, y, v.z + n.z * r); A.push(n.x, j / H, n.z); if (j && i) { const b = j * (N + 1) + i; I.push(b, b - 1, b - N - 1, b - 1, b - N - 2, b - N - 1); } } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('nn', new THREE.Float32BufferAttribute(A, 3)); g.setIndex(I);
    this.put(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: this.U, vertexShader: 'attribute vec3 nn; varying vec3 vN, vE, vP; varying float vJ; void main(){ vN = vec3(nn.x, 0., nn.z); vJ = nn.y; vP = position; vE = cameraPosition - (modelMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `varying vec3 vN, vE, vP; varying float vJ; uniform sampler2D tFloor;
${LIT}
void main(){ vec3 e = normalize(vec3(vE.x, 0., vE.z)); float f = pow(abs(dot(normalize(vN), e)), 1.8), s = textureLod(tFloor, vec2(atan(vN.z, vN.x) * .15915 * 2., vP.y * .012 + uT * .006), 2.).b, kk = (uK[0] + uK[1] + uK[2] + uK[3] + uK[4]) * .2; gl_FragColor = vec4(vec3(.52, .72, .82) * f * (.55 + .9 * s) * .135 * uB * mix(1., .45, kk) * smoothstep(0., .18, vJ) * smoothstep(1., .55, vJ * .85), 1.); }` }), 'ch2x_beam', 6);
    const q = rng(5), M = 46, p = new Float32Array(M * 3), z = new Float32Array(M * 2); for (let i = 0; i < M; i++) { const y = .1 + q() * 4.2, t = (8.3 - y) / 8.3, a = q() * 6.283, r = Math.sqrt(q()) * BR * .85; v.copy(BT).addScaledVector(D, t); p.set([v.x + Math.cos(a) * r, y, v.z + Math.sin(a) * r], i * 3); z.set([q() * 6.28, .5 + q()], i * 2); } const d = new THREE.BufferGeometry(); d.setAttribute('position', new THREE.BufferAttribute(p, 3)); d.setAttribute('ph', new THREE.BufferAttribute(z, 2));
    const o = new THREE.Points(d, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: this.U, vertexShader: 'attribute vec2 ph; uniform float uT; varying float vA; void main(){ vec3 p = position + vec3(sin(uT * .31 * ph.y + ph.x), sin(uT * .23 * ph.y + ph.x * 2.) * 1.4, cos(uT * .27 * ph.y + ph.x)) * .16; vA = .5 + .5 * sin(uT * ph.y + ph.x * 3.); vec4 mv = modelViewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * mv; gl_PointSize = (12. + 12. * ph.y) / -mv.z; }', fragmentShader: 'varying float vA; uniform float uB; void main(){ float r = length(gl_PointCoord * 2. - 1.); gl_FragColor = vec4(vec3(.75, .88, .85) * smoothstep(1., .1, r) * vA * .55 * uB, 1.); }' })); o.name = 'ch2x_dust'; o.renderOrder = 7; o.frustumCulled = false; this.o.add(o); this.owned.push(d, o.material);
  }
  /** 发蓝绿光的小蘑菇，一丛一丛，长在石头根边 */
  private shrooms() {
    const q = rng(23), P: number[] = [], C: number[] = [], I: number[] = [], NN = 10; for (const [x, y, z, n] of SHROOM) for (let i = 0; i < n; i++) { const a = q() * 6.28, d = q() * .26, h = .10 + q() * .17, R = .042 + q() * .050, X = x + Math.cos(a) * d, Z = z + Math.sin(a) * d, lx = Math.cos(a) * h * .30, lz = Math.sin(a) * h * .30, prof: [number, number, number][] = [[.20, -.12, .16], [.15, .55, .30], [.16, .84, .55], [.62, .80, 1.25], [1.0, .74, 1.0], [.96, .82, .62], [.70, 1.02, .50], [.36, 1.14, .66], [0, 1.18, .85]], b = P.length / 3; prof.forEach(([r, v, k], j) => { for (let m = 0; m < NN; m++) { const t = m / NN * 6.28318, u = Math.max(0, v); P.push(X + lx * u * u + Math.cos(t) * r * R, y - .14 + v * h + (r > .3 ? (v - .8) * (R - .05) : 0), Z + lz * u * u + Math.sin(t) * r * R); C.push(.10 * k, .78 * k, .70 * k); if (j) { const e = (m + 1) % NN; I.push(b + (j - 1) * NN + m, b + j * NN + m, b + (j - 1) * NN + e, b + (j - 1) * NN + e, b + j * NN + m, b + j * NN + e); } } }); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); this.put(g, new THREE.MeshBasicMaterial({ vertexColors: true, fog: false }), 'ch2x_shrooms');
  }
  /** 从天窗垂下来的藤：细茎、两边小叶子 */
  private vines() {
    const q = rng(31), l: THREE.BufferGeometry[] = []; for (let i = 0; i < 9; i++) { const a = i / 9 * 6.28 + q() * .4, x = -1.02 + Math.cos(a) * .60, z = -1.50 + Math.sin(a) * .58, L = 1.0 + q() * .75, sx = (q() - .5) * .22, sz = (q() - .5) * .22, y0 = 5.85, cv = new THREE.CatmullRomCurve3([0, .33, .66, 1].map((t) => new THREE.Vector3(x + sx * Math.sin(t * 3) + (q() - .5) * .05, y0 - L * t, z + sz * Math.sin(t * 2.4)))); l.push(part(new THREE.TubeGeometry(cv, 14, .011, 4), 'white', [.10, .14, .045]));
      for (let k = 1; k < L / .062; k++) { const c = cv.getPointAt(Math.min(1, k * .062 / L)), s = .045 + q() * .035, e = new THREE.CircleGeometry(s, 5); e.scale(.62, 1, 1); e.translate(0, -s * .9, 0); e.rotateX(-.5 - q() * .6); e.rotateY((k % 2 ? 0 : Math.PI) + q() * 1.6); e.translate(c.x, c.y, c.z); const w = .7 + q() * .7, b = part(e, 'white', [.16 * w, .30 * w, .07 * w]); l.push(b); } }
    const o = this.put(joinP(l), propMat(), 'ch2x_vines'); o.castShadow = false;
  }
}
function joinRaw(l: THREE.BufferGeometry[]) { const P: number[] = [], N: number[] = [], U: number[] = [], I: number[] = []; for (const g of l) { const b = P.length / 3; P.push(...(g.attributes.position.array as Float32Array)); N.push(...(g.attributes.normal.array as Float32Array)); U.push(...(g.attributes.uv.array as Float32Array)); for (const i of g.index!.array as Uint16Array) I.push(i + b); } const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); o.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); o.setIndex(I); return o; }
