// 第七章的水：顺着沟流的水面（看得见沟底、两边有白沫、中间一条条水纹往前跑）、从沟口往外弯下去的落水、落点溅起来的水点。
// 每条水面都是一条沿折线走的带子：aE = (横着的位置 -1..1, 顺水走了多少米, 白沫, 落了多少 0..1)，uv.x = 半宽。着色器一行中间不能写 //。
import * as THREE from 'three';
import { FOG, NOISE, type Uni } from './ch7_mat';
import { GRID } from './ch7_wheel';

type P2 = [number, number];
export interface Fall { drop: number; v?: number; }
/** 沿折线做一条水面。a0 = 开头已经流了多少米；foam = 开头那一段的白沫；fall = 末尾弯下去落多高 */
export function stream(pts: P2[], hw: number, y: number, o: { a0?: number; foam?: number; fall?: Fall; step?: number } = {}) {
  const C: { x: number; z: number; tx: number; tz: number; m: number; s: number }[] = []; let s = o.a0 ?? 0; const st = o.step ?? 0.16, n = pts.length;
  const dir = (i: number): P2 => { const a = pts[i], b = pts[i + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[0] - a[0]) / L, (b[1] - a[1]) / L]; };
  for (let i = 0; i < n - 1; i++) { const [ax, az] = pts[i], [bx, bz] = pts[i + 1], L = Math.hypot(bx - ax, bz - az), d = dir(i), k = Math.max(1, Math.round(L / st)); for (let j = i ? 1 : 0; j <= k; j++) { let tx = d[0], tz = d[1], m = 1; if (j === k && i < n - 2) { const e = dir(i + 1), l = Math.hypot(d[0] + e[0], d[1] + e[1]) || 1; tx = (d[0] + e[0]) / l; tz = (d[1] + e[1]) / l; m = 1 / Math.max(0.3, tx * d[0] + tz * d[1]); } C.push({ x: ax + (bx - ax) * j / k, z: az + (bz - az) * j / k, tx, tz, m, s: s + L * j / k }); } s += L; }
  const X = [-1, -0.62, 0, 0.62, 1], P: number[] = [], N: number[] = [], E: number[] = [], H: number[] = [], I: number[] = [], row = (f: (x: number) => { p: number[]; n: number[]; e: number[] }) => { for (const x of X) { const q = f(x); P.push(...q.p); N.push(...q.n); E.push(...q.e); H.push(hw, 0); } };
  const s0 = o.a0 ?? 0; for (const c of C) row((x) => ({ p: [c.x - c.tz * hw * x * c.m, y - 0.006 * x * x, c.z + c.tx * hw * x * c.m], n: [0, 1, 0], e: [x, c.s, (o.foam ?? 0) * Math.max(0, 1 - (c.s - s0) / 0.42) + (o.fall ? 0.25 * Math.max(0, 1 - (s - c.s) / 0.12) : 0), 0] }));
  if (o.fall) { const c = C[C.length - 1], v = o.fall.v ?? 0.62, D = o.fall.drop, T = Math.sqrt(2 * D / 9.8), k = 11; for (let j = 1; j <= k; j++) { const u = j / k, t = T * u ** 0.8, h = t * v, d = 4.9 * t * t, nx = 9.8 * t, l = Math.hypot(nx, v), w = hw * (1 - 0.26 * Math.min(1, d / D * 2.2) + 0.30 * (d / D) ** 3); row((x) => ({ p: [c.x + c.tx * (h - 0.030 * x * x * u) - c.tz * w * x, y - 0.006 * x * x - d, c.z + c.tz * (h - 0.030 * x * x * u) + c.tx * w * x], n: [c.tx * nx / l - c.tz * x * 0.45, v / l, c.tz * nx / l + c.tx * x * 0.45], e: [x, s + t * 1.0, 0.25 * (1 - u) + 0.8 * Math.max(0, u - 0.72) / 0.28, d / D] })); } }
  const R = P.length / 15; for (let j = 0; j < R - 1; j++) for (let i = 0; i < 4; i++) { const a = j * 5 + i, b = a + 5; I.push(a, b, a + 1, a + 1, b, b + 1); }
  const g = new THREE.BufferGeometry(), at = (q: string, d: number[], k: number) => g.setAttribute(q, new THREE.Float32BufferAttribute(d, k)); at('position', P, 3); at('normal', N, 3); at('aE', E, 4); at('uv', H, 2); g.setIndex(I); return g;
}
/** 圆圆的一小池水：aE.x 从中间 0 到边上 1 */
export function pool(R: number, y: number) { const n = 22, P = [0, y, 0], N = [0, 1, 0], E = [0, 0, 0.5, 0], H = [R, 0], I: number[] = []; for (let i = 0; i <= n; i++) { const a = i / n * 6.2832; P.push(Math.cos(a) * R, y, Math.sin(a) * R); N.push(0, 1, 0); E.push(1, 0.6 + Math.sin(a) * 0.5, 0, 0); H.push(R, 0); if (i < n) I.push(0, i + 2, i + 1); } const g = new THREE.BufferGeometry(), at = (q: string, d: number[], k: number) => g.setAttribute(q, new THREE.Float32BufferAttribute(d, k)); at('position', P, 3); at('normal', N, 3); at('aE', E, 4); at('uv', H, 2); g.setIndex(I); return g; }

export function water7(U: Uni, /** 树林里的小渠：清透的青绿，映的是树影不是蓝天，白条很淡 */ brook = false) {
  return new THREE.ShaderMaterial({ uniforms: U, defines: brook ? { BROOK: 1 } : {}, transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: `
attribute vec4 aE; varying vec3 vW, vN; varying vec4 vE; varying float vH; void main() { vE = aE; vH = uv.x; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }`, fragmentShader: `
uniform vec3 uSky, uSun, uHor, uMid, uLamp; uniform float uT; varying vec3 vW, vN; varying vec4 vE; varying float vH; ${FOG} ${NOISE}
float hgt(vec2 p) { return vn(p * vec2(12., 3.)) * .62 + vn(p * vec2(27., 7.) + 5.) * .38; }
void main() {
  vec3 V = cameraPosition - vW; float dv = length(V); V /= dv; float nk = 1. - smoothstep(7., 26., dv), F2 = smoothstep(.0, .12, vE.w), x = vE.x * vH, eb = (1. - abs(vE.x)) * vH, s = vE.y - uT * .92; vec2 p = vec2(x, s);
  float h0 = hgt(p), hx = hgt(p + vec2(.022, 0.)) - h0, hs = hgt(p + vec2(0., .06)) - h0; vec3 N0 = normalize(vN); if (!gl_FrontFacing) N0 = -N0;
  vec3 N = normalize(N0 + (F2 > .5 ? vec3(hx, hs * .4, hx) : vec3(hx, 0., hs)) * 1.7 * (.25 + .75 * nk)); float nv = max(dot(N, V), 0.), fr = .04 + .66 * pow(1. - nv, 3.); vec3 R = reflect(-V, N); if (R.y < 0.) R.y = -R.y;
  vec3 amb = uSky * .95 + uSun * .42 + .07, refl = mix(uHor, uMid, smoothstep(.02, .55, R.y)) * .92, body = mix(vec3(.035, .20, .30), vec3(.12, .46, .58), h0 * .7 + .12) * amb, foam = vec3(.84, .93, 1.) * (uSky * .88 + uSun * .60 + .07);

#ifdef BROOK
  float dp = smoothstep(.0, .30, eb); body = mix(vec3(.060, .078, .046), mix(vec3(.010, .064, .070), vec3(.028, .135, .130), h0 * .9), dp) * amb; refl = mix(vec3(.030, .070, .040) * amb, mix(uHor, uMid, .55) * .55, smoothstep(.45, .95, R.y + (vn(p * vec2(3., .9) + 8.) - .5) * .7));
#endif
  float st = smoothstep(.56, .84, vn(vec2(x * 34., s * 1.7)) * .62 + vn(vec2(x * 71. + 3., s * 3.9)) * .38) * .42, bank = smoothstep(.062, .004, eb + (vn(vec2(s * 9., vE.x * 1.7 + 3.)) - .42) * .075) * .72;
  float a = mix(.30, .60, smoothstep(.0, .12, eb)), f = max(bank, st * nk + .10 * (1. - nk)); f = max(f, vE.z * smoothstep(.40, .74, vn(vec2(x * 26., s * 8.)) * .7 + vE.z * .42));

#ifdef BROOK
  a = mix(.45, .84, smoothstep(.0, .26, eb)); f = max(f * .15, vE.z * .5 * smoothstep(.45, .8, vn(vec2(x * 26., s * 8.))));
#endif
  if (F2 > .0) { float q = vn(vec2(x * 38., s * 4.2)) * .6 + vn(vec2(x * 83., s * 9.)) * .4, ed = smoothstep(-.10, .22, (1. - abs(vE.x)) + (q - .62) * .8); f = mix(f, smoothstep(.36, .74, q + vE.w * .22) * .88, F2); a = mix(a, .56, F2) * mix(1., ed, F2); a *= 1. - smoothstep(.70, 1., vE.w) * smoothstep(.66, .34, q) * .8; f *= mix(1., ed, F2); }
  vec3 c = mix(body, refl, fr) + uSun * pow(max(dot(R, uL), 0.), 70.) * 1.5 * nk; float al = mix(a, 1., fr * .6); c = mix(c, foam, f); al = max(al, f * .94);
  gl_FragColor = vec4(fogged(c, vW), al);
}` });
}

/** 落点溅起来的水：散开的小水点，加一层薄薄的水雾。全是朝着镜头的小圆片 */
export function splash7(U: Uni) {
  const n = 74, g = new THREE.InstancedBufferGeometry(), q = (i: number) => { const v = Math.sin(i * 91.3 + 1.7) * 4375.85; return v - Math.floor(v); }, A = new Float32Array(n * 4); for (let i = 0; i < n; i++) A.set([q(i), q(i + 200), q(i + 400), i < 62 ? q(i + 600) * 0.8 : 0.9 + q(i + 700) * 0.1], i * 4);
  g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aS', new THREE.InstancedBufferAttribute(A, 4)); g.instanceCount = n;
  const m = new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, vertexShader: `
attribute vec4 aS; uniform float uT; varying vec2 vQ; varying vec4 vI; varying vec3 vW; void main() { float k = step(.85, aS.w), vy = mix(.55, 1.55, aS.z * aS.z), T = mix(vy / 4.9, 1.5, k), u = fract(uT / T + aS.x), t = u * T, an = aS.y * 6.2832, r = mix(.02 + (.10 + .42 * fract(aS.w * 13.)) * t, .04 + .16 * u * aS.z, k), sz = mix(.0055 + .0105 * fract(aS.w * 7.), .07 + .15 * u, k);
  vec3 c = vec3(cos(an) * r, mix(vy * t - 4.9 * t * t, .03 + .16 * u, k), sin(an) * r); vec4 w = modelMatrix * vec4(c, 1.); w.xyz += (vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]) * position.x + vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]) * position.y * mix(1.5, 1., k)) * sz; vQ = position.xy; vI = vec4(k, u, aS.z, 0.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`, fragmentShader: `
uniform vec3 uSky, uSun; varying vec2 vQ; varying vec4 vI; varying vec3 vW; ${FOG}
void main() { float r = length(vQ); if (r > 1.) discard; float a = vI.x > .5 ? .15 * pow(1. - r, 1.5) * sin(3.1416 * vI.y) : .86 * smoothstep(1., .55, r) * smoothstep(1., .8, vI.y); vec3 c = vec3(.86, .94, 1.) * (uSky * .95 + uSun * .65 + .09) * (1. + .5 * (1. - vI.x) * smoothstep(.5, 0., length(vQ - vec2(-.3, .35)))); gl_FragColor = vec4(fogged(c, vW), a); }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 1; o.name = 'c7a_splash'; return o;
}

/* ---- 九块石台上的水：按水真正走的方向摆 ---- */
type D = 'U' | 'R' | 'D' | 'L'; const CY: D[] = ['U', 'R', 'D', 'L'], turnD = (d: D, k: number) => CY[(CY.indexOf(d) + k) & 3], OPP: Record<D, D> = { U: 'D', D: 'U', L: 'R', R: 'L' }, GO: Record<D, P2> = { U: [0, -1], D: [0, 1], L: [-1, 0], R: [1, 0] }, STEP: Record<D, [number, number]> = { U: [-1, 0], D: [1, 0], L: [0, -1], R: [0, 1] };
/** 石台上水面多高、沟半宽、从中心到接缝、到沟口、最后那只石嘴的口 */
export const WY = 1.098, WH2 = 0.127, EDGE = 0.8, LIP = 0.772, MOUTH = 0.93;
export interface Run { i: number; back: boolean; end: 'on' | 'exit' | 'dead'; n: number; out: D }
/** 水一块一块怎么走：back = 从第二个口进、第一个口出 */
export function route(rot: number[]): Run[] { const L: Run[] = []; let r = 0, c = 0, f: D = 'L'; for (;;) { const i = r * 3 + c; if (r < 0 || r > 2 || c < 0 || c > 2 || L.some((q) => q.i === i)) break; const k = rot[i] % 4, a: [D, D] = GRID[i] === 'I' ? [turnD('L', k), turnD('R', k)] : [turnD('U', k), turnD('R', k)]; if (!a.includes(f)) break; const back = a[1] === f, out = back ? a[0] : a[1]; if (L.length) L[L.length - 1].end = 'on'; L.push({ i, back, end: i === 8 && out === 'D' ? 'exit' : 'dead', n: L.length, out }); if (i === 8 && out === 'D') break; r += STEP[out][0]; c += STEP[out][1]; f = OPP[out]; } return L; }
/** 一块石台上的水面（石台自己的坐标，跟着石台一起转） */
export function slabWater(kind: 'I' | 'L', back: boolean, end: Run['end'], n: number) {
  const a: P2 = kind === 'I' ? [-1, 0] : [0, -1], b: P2 = [1, 0], [p, q] = back ? [b, a] : [a, b], far = end === 'on' ? EDGE : end === 'exit' ? MOUTH : LIP, pts: P2[] = kind === 'I' ? [[p[0] * EDGE, p[1] * EDGE], [q[0] * far, q[1] * far]] : [[p[0] * EDGE, p[1] * EDGE], [0, 0], [q[0] * far, q[1] * far]];
  return stream(pts, WH2, WY, { a0: n * 1.6, fall: end === 'on' ? undefined : { drop: end === 'exit' ? WY - 0.39 : WY - 0.05, v: end === 'exit' ? 0.62 : 0.40 } });
}
export { GO as WATER_GO };

/** 雪地水车那座岛上所有的水：进水、九块石台、落水、下面的石槽、水车底下的水 */
export class WheelWater {
  private key = ''; private geos = new Map<string, THREE.BufferGeometry>(); private sp: THREE.Mesh; private empty = new THREE.BufferGeometry(); private inlet?: THREE.Mesh; private runs: Run[] = [];
  constructor(private w: any, private mat: THREE.Material, private track: (o: any) => any, sky: THREE.Object3D, U: Uni, private rot: () => number[], blocks: (i: number) => P2, wheel: P2, props: THREE.Object3D[]) {
    const wet = w.lit[0][0].material, [ax, az] = blocks(0), [bx, bz] = blocks(8); track(this.empty); this.sp = splash7(U); track(this.sp.geometry); track(this.sp.material as THREE.Material); sky.add(this.sp); this.at = blocks;
    for (const L of w.lit as THREE.Mesh[][]) L.forEach((o, i) => { o.material = mat; o.position.set(0, 0, 0); o.scale.set(1, 1, 1); if (i) o.geometry = this.empty; });
    this.inlet = props.find((o) => (o as THREE.Mesh).isMesh && (o as THREE.Mesh).material === wet && Math.abs(o.position.y - 1.18) < 0.01) as THREE.Mesh | undefined; if (this.inlet) { this.inlet.material = mat; this.inlet.position.set(ax, 0, az); }
    // 下面那条石槽：落水 → 拐角 → 尽头掉进石头砌的地洞，从地底下流去小温室
    const lo = track(stream([[0, 1.04], [0, 2.05], [-3.45, 2.05]], 0.128, 0.39, { foam: 1, fall: { drop: 0.33, v: 0.5 } })), n0 = Math.round(1.01 / 0.16) * 24, cut = (a: number, n: number) => { const g = new THREE.BufferGeometry(); for (const k in lo.attributes) g.setAttribute(k, lo.getAttribute(k)); g.setIndex(lo.index); g.setDrawRange(a, n); return track(g); };
    (w.out as THREE.Mesh[]).forEach((o, i) => { o.material = mat; o.position.set(bx, 0, bz); o.scale.set(1, 1, 1); o.geometry = i ? cut(n0, Infinity) : cut(0, n0); });
    const tr = new THREE.Mesh(track(stream([[1.84, 0], [-1.84, 0]], 0.375, 0.385)), mat); tr.position.set(wheel[0], 0, wheel[1]); tr.name = 'c7a_trough'; sky.add(tr);
  }
  private at: (i: number) => P2;
  private geo(k: string, f: () => THREE.BufferGeometry) { let g = this.geos.get(k); if (!g) this.geos.set(k, (g = this.track(f()))); return g; }
  update(up: boolean) {
    const rot = this.rot(), key = rot.join(''); if (key !== this.key) {
      this.key = key; this.runs = route(rot); for (const r of this.runs) this.w.lit[r.i][0].geometry = this.geo(`${GRID[r.i]}${r.back}${r.end}${r.n % 4}`, () => slabWater(GRID[r.i] as 'I' | 'L', r.back, r.end, r.n % 4));
      if (this.inlet) { const dead = !this.runs.length; this.inlet.geometry = this.geo('in' + dead, () => stream([[-2.05, 0], [dead ? -0.72 : -0.8, 0]], 0.146, WY, { a0: -1.25, foam: 0.7, fall: dead ? { drop: WY - 0.05, v: 0.4 } : undefined })); }
    }
    // 水花跟着水流到头的地方走
    const l = this.runs[this.runs.length - 1], [x, z] = l ? this.at(l.i) : this.at(0), g: P2 = l ? GO[l.out] : [1, 0], on = l ? !!this.w.lit[l.i][0].visible : !!this.inlet?.visible, ex = l?.end === 'exit', d = l ? (ex ? MOUTH + 0.235 : LIP + 0.185) : -0.72 + 0.185; void up; this.sp.visible = on; if (on) this.sp.position.set(x + g[0] * d, ex ? 0.39 : 0.05, z + g[1] * d);
  }
}
