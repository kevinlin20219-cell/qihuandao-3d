// 第二章的小动物会走动（用户 12-29 23:43）：鹿慢慢走、停下来吃草、抬头看人，小鹿跟着妈妈；兔子一蹦一蹦；松鼠跳下树桩转一圈再跳回去。
// 只有外观：没有碰撞，不影响玩法。路线由 tools/envart/ch2/animals.py 算好（避开树、石头、灌木、栅栏）。腿和脖子的弯动在着色器里算，每种动物一次绘制，和以前站着不动时一样多。
import * as THREE from 'three';
import { WALKS } from './ch2_animal_paths';

type Src = { mat: Float32Array; pos: Float32Array; cells: unknown[]; lod: { near: string[] } };
/** 引擎里要借用的几样（env_world.ts 的私有成员） */
type Host = { srcs: Src[]; geoMap: Map<string, THREE.BufferGeometry>; woodMat: THREE.Material | null; group: THREE.Group };
type A = { w: (typeof WALKS)[number]; len: number[]; L: number; stops: number[]; d: number; v: number; next: number; wait: number; eat: boolean; ph: number; yaw: number; head: number; turn: number; amt: number; hop: number; pit: number; im: THREE.InstancedMesh; i: number; seed: number };

/** 鹿的骨架：腿绕胯（.66 米高）摆，膝盖抬腿时弯；脖子从肩膀起一段段弯下去。g = [步子走到哪, 走得多大, 低头多少, 转头多少] */
const RIG = `attribute vec4 aGait; attribute float aLimb;
vec2 rot2(vec2 v, float a) { float c = cos(a), s = sin(a); return vec2(v.x * c - v.y * s, v.x * s + v.y * c); }
vec3 gait(vec3 p, vec4 g) {
  float leg = smoothstep(.80, .56, p.y), fr = step(-.06, p.z), lf = step(0., p.x), ph = 6.2832 * (g.x + (fr > .5 ? .25 : 0.) + (lf > .5 ? .5 : 0.));
  if (g.w > 5.) { float air = g.x, ft = smoothstep(.10, .02, p.y) * smoothstep(.05, .10, p.z);
    if (aLimb > .05) { float lag = p.x > 0. ? 1. : .86; if (aLimb > .15) p.yz = vec2(.024, -.092) + rot2(p.yz - vec2(.024, -.092), 1.85 * air * lag); p.yz = vec2(.112, -.052) + rot2(p.yz - vec2(.112, -.052), .95 * air * lag); }
    else p.y += air * .025 * smoothstep(.09, .03, p.y) * (1. - ft);
    p.z *= 1. + .14 * air; p.y += .05 * air * smoothstep(-.12, .12, p.z); p.z += air * .06 * ft; p.y += air * .035 * ft; p.y -= g.z * .06 * smoothstep(.02, .14, p.z) * smoothstep(.1, .3, p.y); return p; } /* 兔子、松鼠：g.x = 跳到多高 */
  vec2 hip = vec2(.74, fr > .5 ? .205 : -.30), knee = vec2(.40, fr > .5 ? .205 : -.41);
  float sw = sin(ph), up = max(0., cos(ph)); vec2 q = p.yz;
  q = knee + rot2(q - knee, -g.y * .85 * up * smoothstep(.45, .34, p.y)); q = hip + rot2(q - hip, -g.y * .36 * sw * leg); q.x += g.y * .035 * up * leg * (1. - fr * .2);
  p.yz = q; p.y += g.y * .010 * sin(12.566 * g.x) * (1. - leg);
  float nk = smoothstep(.84, 1.20, p.y + max(0., p.z - .30) * .5) * smoothstep(.12, .36, p.z); vec2 sh = vec2(.90, .20); { float dn = smoothstep(.2, 1.4, g.z) * smoothstep(-.25, .30, p.z) * smoothstep(.55, .85, p.y); p.y -= .17 * dn; p.x *= 1. + .10 * dn; } /* 吃草时肩膀跟着沉下去 */ float a = g.z * nk + g.y * .05 * sin(12.566 * g.x) * nk;
  p.yz = sh + rot2(p.yz - sh, a); float t = g.w * nk * (1. - .7 * smoothstep(.3, 1.2, g.z)), c = cos(t), s = sin(t); vec2 h = vec2(p.x, p.z - .30); p.x = h.x * c + h.y * s; p.z = .30 - h.x * s + h.y * c; return p; }`;

export class Ch2Animals {
  private an: A[] = []; private ims: THREE.InstancedMesh[] = []; private own: { dispose(): void }[] = []; private t = 0;
  private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private e = new THREE.Euler(0, 0, 0, 'YXZ'); private P = new THREE.Vector3(); private S = new THREE.Vector3(); private o = new THREE.Vector3(); private o2 = new THREE.Vector3();
  constructor(world: unknown, tex: THREE.Texture) {
    const W = world as Host; if (!W.woodMat) { tex.dispose(); return; } tex.flipY = false; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; const kinds = ['deer', 'fawn', 'rabbit', 'rabbit_b', 'squir'] as const, rb = WALKS.filter((w) => w.k === 'rabbit');
    for (const s of W.srcs) if (kinds.some((k) => s.lod.near[0] === k)) s.cells = []; // 原来站着不动的那几只不画了
    const wm = W.woodMat as THREE.MeshLambertMaterial, gm = wm.clone() as THREE.MeshLambertMaterial; gm.shadowSide = wm.shadowSide; gm.map = tex; gm.alphaTest = 0; gm.alphaToCoverage = false; this.own.push(gm, tex);
    gm.customProgramCacheKey = () => 'ch2w_gait'; gm.onBeforeCompile = (s, r) => { wm.onBeforeCompile.call(wm, s, r); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + RIG).replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed = gait(transformed, aGait);'); };
    const sm = wm.clone() as THREE.MeshLambertMaterial; sm.shadowSide = wm.shadowSide; sm.customProgramCacheKey = gm.customProgramCacheKey; sm.onBeforeCompile = gm.onBeforeCompile; this.own.push(sm); // 松鼠还用原来的模型和贴图
    const dm = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); dm.customProgramCacheKey = () => 'ch2w_gaitD'; dm.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + RIG).replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed = gait(transformed, aGait);'); }; this.own.push(dm);
    for (const k of kinds) {
      const list = k.startsWith('rabbit') ? rb.filter((_, i) => (i % 3 === 1) === (k === 'rabbit')) : WALKS.filter((w) => w.k === k), g0 = W.geoMap.get(k); if (!g0 || !list.length) continue; const g = g0.clone(), vc = g.getAttribute('vcol'); this.own.push(g);
      if (vc) { const c = vc.clone(), l = new Float32Array(c.count); for (let i = 0; i < c.count; i++) { c.setY(i, 0); l[i] = k === 'squir' ? 0 : c.getW(i); if (k !== 'squir') c.setW(i, 0); } g.setAttribute('vcol', c); g.setAttribute('aLimb', new THREE.BufferAttribute(l, 1)); } // 身子不跟着风晃
      const old = k === 'squir'; g.setAttribute('aGait', new THREE.InstancedBufferAttribute(new Float32Array(list.length * 4), 4).setUsage(THREE.DynamicDrawUsage));
      const im = new THREE.InstancedMesh(g, old ? sm : gm, list.length); im.customDepthMaterial = dm; im.name = 'ch2w_walk_' + k; im.castShadow = im.receiveShadow = true; im.frustumCulled = false; im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.ims.push(im); W.group.add(im);
      list.forEach((w, i) => { const src = w.lead === undefined ? w : WALKS.filter((x) => x.k === 'deer')[w.lead], n = src.p.length, len = [0]; for (let j = 0; j < n; j++) { const a = src.p[j], b = src.p[(j + 1) % n]; len.push(len[j] + Math.hypot(a[0] - b[0], a[2] - b[2])); }
        const seed = i * 7.3 + (k === 'deer' ? 1 : 4); this.an.push({ w: { ...w, p: src.p }, len, L: len[n], stops: src.at.map((j) => len[j]), d: 0, v: 0, next: 1 % src.at.length, wait: 2 + (seed * 1.7) % 4, eat: i % 2 === 0, ph: seed % 1, yaw: 99, head: 0, turn: 0, amt: 0, hop: 0, pit: 0, im, i, seed }); });
    }
    this.update(0, null);
  }
  private at(a: A, d: number, o: THREE.Vector3) { d = ((d % a.L) + a.L) % a.L; let lo = 0, hi = a.w.p.length; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (a.len[m] <= d) lo = m; else hi = m; } const p = a.w.p[lo], r = a.w.p[(lo + 1) % a.w.p.length], k = (d - a.len[lo]) / Math.max(1e-4, a.len[lo + 1] - a.len[lo]); return o.set(p[0] + (r[0] - p[0]) * k, p[1] + (r[1] - p[1]) * k, p[2] + (r[2] - p[2]) * k); }
  private mum = new THREE.Vector3(); private off = new THREE.Vector2();
  private rnd(a: A) { a.seed = (a.seed * 16.807 + 3.1) % 97.3; return (a.seed * 7.13) % 1; }
  /** who = 领队在本章坐标里的位置：鹿看见人走近会停下来抬头看，兔子和松鼠会跑开 */
  update(dt: number, who: { x: number; z: number } | null) {
    dt = Math.min(dt, .1); this.t += dt; const lead = this.an.find((a) => a.w.k === 'deer');
    for (const a of this.an) {
      const deer = a.w.k === 'deer' || a.w.k === 'fawn', s = a.w.s; this.at(a, a.d, this.o); const near = who ? Math.hypot(who.x - this.o.x, who.z - this.o.z) : 99; let go = 0;
      if (a.w.lead !== undefined && lead) { const gap = (((lead.d - 1.7 - a.d) % a.L) + a.L) % a.L; go = gap > a.L / 2 ? 0 : Math.min(.95, Math.max(0, gap - .05) * 1.6 + (gap > .3 ? .25 : 0)); if (this.t < dt * 1.5) a.d = lead.d - 1.7; a.eat = lead.eat && Math.sin(this.t * .23) > -.3; }
      else if (a.wait > 0) { a.wait -= dt * (deer ? 1 : near < 3 ? 6 : 1); }
      else { const gap = (((a.stops[a.next] - a.d) % a.L) + a.L) % a.L, top = deer ? .62 : a.w.k === 'squir' ? 1.5 : near < 3 ? 2.1 : 1.05; go = Math.min(top, .12 + gap * 1.3);
        if (gap < .04 || gap > a.L - .3) { const G = a.w.g; a.eat = G ? G.includes(a.w.at[a.next]) : this.rnd(a) < .68; a.next = (a.next + 1) % a.stops.length; a.wait = a.w.k === 'squir' ? (a.next === 1 ? 7 + 6 * this.rnd(a) : .5 + 1.4 * this.rnd(a)) : deer ? 5 + 6 * this.rnd(a) : 1.2 + 4 * this.rnd(a); go = 0; }
        if (deer && near < 5.5) { go = 0; } } // 有人走近：站住看着他，走开了再接着走
      a.v += (go - a.v) * Math.min(1, dt * (deer ? 3 : 9)); if (a.v < .01) a.v = go; const mv = a.v * dt; a.d = (a.d + mv) % a.L; a.amt += ((a.v > .06 ? Math.min(1, .45 + a.v) : 0) - a.amt) * Math.min(1, dt * 5);
      this.at(a, a.d, this.o); this.at(a, a.d + (deer ? .34 : .18), this.o2); const want = Math.atan2(this.o2.x - this.o.x, this.o2.z - this.o.z); if (a.yaw > 90) a.yaw = want; let dy = Math.atan2(Math.sin(want - a.yaw), Math.cos(want - a.yaw)); if (a.v > .04 || go > 0) a.yaw += dy * Math.min(1, dt * (deer ? 2.6 : 9));
      if (deer) { // 步子跟着走过的路算，脚不打滑
        a.ph += mv / (s * .92); const still = a.v < .05, see = near < 7 && who, eat = still && a.eat && !see; a.head += ((eat ? 2.02 + .10 * Math.sin(this.t * 3.1 + a.i) : 0) - a.head) * Math.min(1, dt * 1.8);
        let tw = still && !eat ? .55 * Math.sin(this.t * .37 + a.i * 2) : 0; if (see) { dy = Math.atan2(who.x - this.o.x, who.z - this.o.z) - a.yaw; tw = Math.max(-1.1, Math.min(1.1, Math.atan2(Math.sin(dy), Math.cos(dy)))); } a.turn += (tw - a.turn) * Math.min(1, dt * 2.2);
        (a.im.geometry.getAttribute('aGait') as THREE.InstancedBufferAttribute).setXYZW(a.i, a.ph % 1, a.amt, a.head, a.turn);
        const slope = Math.atan2(this.o2.y - this.o.y, .34); a.pit += (-slope * .7 - a.pit) * Math.min(1, dt * 3); { const side = a.w.lead === undefined ? 0 : .34; this.P.set(this.o.x + Math.cos(a.yaw) * side, this.o.y - .045 * s, this.o.z - Math.sin(a.yaw) * side); }
        if (a === lead) this.mum.set(this.P.x, a.yaw, this.P.z); else if (a.w.lead !== undefined) { // 小鹿不和妈妈挤在一起：离妈妈的身子（一条线段）至少 .72 米
          const M = this.mum, hx = Math.sin(M.y), hz = Math.cos(M.y), dx = this.P.x - M.x, dz = this.P.z - M.z, k = Math.max(-.55, Math.min(.75, dx * hx + dz * hz)), ex = dx - hx * k, ez = dz - hz * k, r = Math.hypot(ex, ez), w = Math.max(0, .72 - r), sg = r > .05 ? 1 / r : 0, f = this.t < dt * 1.5 ? 1 : Math.min(1, dt * 2.5);
          this.off.x += ((sg ? ex * sg : hz) * w - this.off.x) * f; this.off.y += ((sg ? ez * sg : -hx) * w - this.off.y) * f; this.P.x += this.off.x; this.P.z += this.off.y; } this.e.set(a.pit, a.yaw, 0); this.S.setScalar(s);
      } else { // 一蹦一蹦：跳起来身子拉长、前面抬高，落地缩一下
        const st = a.w.k === 'squir' ? .30 : .42; if (a.v > .06 || a.hop % 1 > .04) a.hop += Math.max(mv, dt * .5) / st; else a.hop = 0; const h = a.hop % 1, air = Math.sin(Math.PI * h), sit = a.amt < .1 ? .012 * Math.sin(this.t * 5 + a.i * 2) : 0, up = Math.max(0, this.o2.y - this.o.y), nib = a.w.k === 'rabbit' && a.amt < .1 && a.eat ? .16 + .04 * Math.sin(this.t * 9) : 0;
        this.P.set(this.o.x, this.o.y + (a.w.k === 'squir' ? .07 : .12) * s * air + (a.amt > .1 ? up * .4 * air : 0), this.o.z); this.e.set(-Math.cos(Math.PI * h) * .30 * a.amt + nib * .5, a.yaw, 0); this.S.set(s, s * (1 + sit), s); (a.im.geometry.getAttribute('aGait') as THREE.InstancedBufferAttribute).setXYZW(a.i, air * a.amt, 0, nib * 4, 9); }
      this.q.setFromEuler(this.e); a.im.setMatrixAt(a.i, this.m.compose(this.P, this.q, this.S));
    }
    for (const im of this.ims) { im.instanceMatrix.needsUpdate = true; const g = im.geometry.getAttribute('aGait'); if (g) g.needsUpdate = true; }
  }
  dispose() { for (const im of this.ims) { im.removeFromParent(); im.dispose(); } for (const x of this.own) x.dispose(); this.ims = []; this.own = []; this.an = []; }
}
