// 第二章「挑漂木」（两岸配合，主线）：四根大木头叠着卡住了水闸，要先拿最上面的。哪根在最上面，一岸看不全：
// 派派在这边看（两处）、北北在对岸摸（一处）、佑佑读古碑（先上后下），合起来只有一种先后。四根的拉法都不一样。拉错了只是晃一晃，不扣东西。
import * as THREE from 'three';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import { pic, type Task } from '../ui2/ui2';
import { Mark } from './ch1_bench';
import { gripRope, squat } from './ch3_pose';
import { BRACE, LEVER } from './chapter2_rescue_kit';
import type { Ch2Extra } from './ch2_extra';
import { barkTex, logGeo, logLen, Ropes, stakes, PROPS_UNDER } from './ch2_props';
import { BTN_E, BTN_W, FEEL, LOGS, OVER, SEE, STAKES, STELE, type V3, type XZ } from './ch2_spots';

/** 一道浪：横跨河面的一条水脊，尖上翻白沫 */
function wave() {
  const g = new THREE.PlaneGeometry(10.6, 3.4, 48, 14); g.rotateX(-Math.PI / 2); const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uA: { value: 0 }, uT: { value: 0 } }, vertexShader: 'varying vec2 vP; varying float vH; uniform float uA, uT; void main(){ vec3 p = position; float c = .22 * sin(p.x * .9 + uT * .7) + .10 * sin(p.x * 2.3 - uT), z = p.z - c, h = exp(-z * z * (z > 0. ? 5.5 : 1.3)); h *= smoothstep(5.3, 3.9, abs(p.x)); vH = h; vP = vec2(p.x, z); p.y += h * uA * .46; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.); }',
    fragmentShader: 'varying vec2 vP; varying float vH; uniform float uA, uT; float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hh(i), hh(i + vec2(1., 0.)), f.x), mix(hh(i + vec2(0., 1.)), hh(i + vec2(1., 1.)), f.x), f.y); } void main(){ float k = n(vP * vec2(3.2, 5.) + vec2(0., uT * 1.6)) * .6 + n(vP * vec2(8., 11.) - vec2(uT, 0.)) * .4, foam = smoothstep(.62, .86, vH + (k - .5) * .7) , a = smoothstep(.10, .55, vH); vec3 c = mix(vec3(.13, .47, .55), vec3(.42, .76, .80), smoothstep(-.2, .5, vP.y) * vH); c = mix(c, vec3(.95, .99, .98), foam); gl_FragColor = vec4(c, max(a * .82, foam * .95) * smoothstep(.02, .35, uA));\n#include <colorspace_fragment>\n}' });
  const o = new THREE.Mesh(g, m); o.name = 'ch2x_wave'; o.renderOrder = 2; o.frustumCulled = false; return o;
}
const ease = (k: number) => k * k * (3 - 2 * k), X = new THREE.Vector3(1, 0, 0), BEAT = 1.5, WAVE = 3.0;
interface Log { m: THREE.Object3D; /** 0 = 卡在水里，1 = 已经拿走躺好 */ k: number; to: number; speed: number; wob: number }
type NextFn = (id: CharId, go: string) => string;

export class Jam {
  private bm: THREE.BatchedMesh;
  logs: Log[]; private ropes = new Ropes(48); private tex = barkTex(); private mat: THREE.MeshStandardMaterial; private marks: Mark[]; private see: Mark[]; private crest: THREE.Mesh; private stakeM: THREE.Mesh;
  /** 正在拉哪根：t 计时，hits 对上几次，miss 没对上几次，v 倒着走拖了多少 */ act: { log: number; t: number; hits: number; miss: number; v: number; told: boolean } | null = null;
  /** 第四根：两边的绳子有没有人抓好 */ post = { west: false, east: false }; private call: { t: number; beat: number } | null = null; private wait = 0; private duck: THREE.Object3D | null = null; private duckT = 0; private solid = [false, false, false, false];
  constructor(private x: Ch2Extra) {
    this.mat = new THREE.MeshStandardMaterial({ ...this.tex, vertexColors: true, roughness: .94 }); this.mat.normalScale.set(1.25, 1.25); x.own(this.tex.map, this.tex.normalMap, this.mat, this.ropes);
    { // 四根木头合成一次画（各自还能动）
      const gs = LOGS.map((d, i) => logGeo(i, logLen(i), d.r)), b = this.bm = new THREE.BatchedMesh(4, gs.reduce((n, g) => n + g.attributes.position.count, 0), 0, this.mat); b.name = 'ch2x_logs'; b.castShadow = b.receiveShadow = true; b.frustumCulled = false; b.sortObjects = false; for (const g of gs) { b.addInstance(b.addGeometry(g)); g.dispose(); } x.own(b); x.root.add(b); }
    this.logs = LOGS.map(() => ({ m: new THREE.Object3D(), k: 0, to: 0, speed: 1, wob: 0 }));
    this.stakeM = stakes(); x.own(this.stakeM.geometry); x.root.add(this.stakeM, this.ropes.im);
    this.marks = STAKES.map(() => new Mark(x.root)); this.see = [0, 1, 2].map(() => new Mark(x.root));
    this.crest = wave(); this.crest.visible = false; x.own(this.crest.geometry, this.crest.material as THREE.Material); x.root.add(this.crest);
  }
  private get s() { return this.x.s; }
  private get P() { return this.x.P; }
  /** 木头还没拿光 */
  get on() { return this.P.s.stage === 'spotted' && this.s.got < 4; }
  get done() { return this.s.got >= 4; }
  get lock() { return !!this.act || !!this.call || this.wait > 0; }
  get counting() { return !!this.call; }
  leave() { this.act = null; this.call = null; this.post.west = this.post.east = false; }
  /** 读档：拿走的木头直接躺好 */
  restore() { this.act = null; this.call = null; this.wait = 0; this.post.west = this.post.east = false; this.logs.forEach((l, i) => { l.k = l.to = i < this.s.got ? 1 : 0; if (l.k) this.collide(i); }); this.place(0, 0); }
  dress(prop: (n: string, k: 'leaf' | 'rock' | 'wood' | 'hero') => THREE.Object3D | null) { const st = prop('rockF', 'hero') as THREE.InstancedMesh | null; if (st) { const im = new THREE.InstancedMesh(st.geometry, st.material, PROPS_UNDER.length), q = new THREE.Quaternion(); PROPS_UNDER.forEach(([x, y, z, s, k, r], i) => im.setMatrixAt(i, new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), r), new THREE.Vector3(s, k, s)))); im.name = 'ch2x_under'; im.castShadow = im.receiveShadow = true; im.computeBoundingSphere(); this.x.root.add(im); this.x.own(im); } const d = prop('duckS', 'wood'); if (d) { this.duck = d; d.visible = false; d.scale.setScalar(1.5); this.x.root.add(d); } }

  // ---------- 木头摆在哪 ----------
  private at(i: number, t: number): { c: THREE.Vector3; d: THREE.Vector3 } {
    const D = LOGS[i], L = this.logs[i], k = ease(L.k), a = new THREE.Vector3(...D.a), b = new THREE.Vector3(...D.b), A = new THREE.Vector3(...D.toA), B = new THREE.Vector3(...D.toB), c = a.clone().add(b).multiplyScalar(.5).lerp(A.clone().add(B).multiplyScalar(.5), k), d0 = b.sub(a).normalize(), d1 = B.sub(A).normalize(), y0 = Math.atan2(d0.x, d0.z), y1 = Math.atan2(d1.x, d1.z), dy = Math.atan2(Math.sin(y1 - y0), Math.cos(y1 - y0)), p = Math.asin(d0.y) * (1 - k) + Math.asin(d1.y) * k, y = y0 + dy * k;
    const wet = i === 3 ? 1 : 1 - Math.min(1, L.k * 2.2), on = this.act?.log === i; c.y += (i === 3 ? 0 : Math.sin(k * Math.PI) * .30) + wet * (.030 * Math.sin(t * 1.15 + i * 1.7) + (on && i === 2 ? .34 * this.swell(t) : 0)); const w = L.wob > 0 ? Math.sin(L.wob * 34) * .030 * L.wob : 0, q = p + wet * .012 * Math.sin(t * .9 + i) + w;
    return { c, d: new THREE.Vector3(Math.sin(y + w) * Math.cos(q), Math.sin(q), Math.cos(y + w) * Math.cos(q)) };
  }
  private place(dt: number, t: number) {
    this.logs.forEach((l, i) => { l.wob = Math.max(0, l.wob - dt * 1.3); const d = l.to - l.k; if (Math.abs(d) > 1e-4) { l.k += Math.sign(d) * Math.min(Math.abs(d), dt * l.speed); if (l.k >= 1 && !this.solid[i]) this.collide(i); } const { c, d: v } = this.at(i, t); l.m.position.copy(c); l.m.quaternion.setFromUnitVectors(X, v); l.m.updateMatrix(); this.bm.setMatrixAt(i, l.m.matrix); });
    if (this.duck) { const L = this.logs[3], show = L.k > .72; this.duck.visible = show; if (show) { this.duckT = Math.min(1, this.duckT + dt / .9); const { c, d: v } = this.at(3, t), u = this.duckT, h = Math.sin(u * Math.PI) * .55, side = (1 - ease(u)) * 1.6; this.duck.position.set(c.x + v.x * 1.2 + side, c.y + LOGS[3].r * .80 + h, c.z + v.z * 1.2); this.duck.rotation.y = 1.1 + .35 * Math.sin(t * .5); } }
  }
  /** 上了岸的木头挡得住人（漂在水边的那根不用） */
  private collide(i: number) { if (i === 3 || this.solid[i]) return; this.solid[i] = true; const { toA: a, toB: b, r } = LOGS[i]; this.x.box([(a[0] + b[0]) / 2, r, (a[2] + b[2]) / 2], [r * 1.7, r * 2, logLen(i)], Math.atan2(b[0] - a[0], b[2] - a[2])); this.x.clear((a[0] + b[0]) / 2, (a[2] + b[2]) / 2, r + .35, logLen(i) / 2 + .3, Math.atan2(b[0] - a[0], b[2] - a[2])); }
  /** 一阵一阵的浪：0–1 */
  private swell(_t: number) { const A = this.act; return A && A.log === 2 ? Math.pow(Math.max(0, Math.sin(A.t / WAVE * Math.PI * 2 - .9)), 1.4) : 0; }
  /** 绳子系在木头哪一头（世界坐标系外的本章坐标） */
  private tip(i: number, side: 'west' | 'east', t: number) { const { c, d } = this.at(i, t), h = logLen(i) / 2 - .35, s = i === 3 && side === 'east' ? 1 : -1; return c.addScaledVector(d, s * h).add(new THREE.Vector3(0, LOGS[i].r * .7, 0)); }

  // ---------- 站在哪根绳桩旁边 ----------
  private stake() { return STAKES.findIndex((k) => k.log >= this.s.got && this.x.near(k.at, 1.5)); }
  /** 站在古碑前面：旁边就有一根绳桩，谁近听谁的 */
  private get atStele() { const x = this.x, k = this.stake(); return x.near(STELE, 2.45) && (k < 0 || x.distTo(STELE) < x.distTo(STAKES[k].at)); }
  private top(i: number) { return i === this.s.got; }

  // ---------- 按键 ----------
  /** E */
  interact(): boolean {
    const x = this.x, id = x.id, s = this.s; if (!this.on) return false; if (this.lock) return true;
    if (x.near([BRACE.x, BRACE.z], 1.6)) { if (id !== 'tangtuan') return false; if (s.seen) { x.say('tangtuan', '还是顶不动。先把木头拉走。', 2.2); return true; } this.discover(); return true; }
    if (x.near([LEVER.x, LEVER.z], 1.6)) { if (id !== 'youyou') return false; x.say('youyou', '拉杆扳不动，水闸卡住了。', 2.2); if (!s.seen) x.then('youyou', '让汤团顶一顶水闸试试。', 2.2); else x.then('youyou', '先去上游，把木头拉走。', 2.2); return true; }
    if (this.atStele) {
      if (id !== 'youyou') { x.say(id, '碑上有字。让佑佑来读。', 2); return true; } s.seen = true; const first = !s.clue[2]; s.clue[2] = 1; x.g.leader.playOnce('inspect_mechanism'); x.say('youyou', '「先拿上面的，再拿下面的。」', 3); if (first) x.then('beibei', '最上面的，是哪一根呀？', 2.2); this.know(first); return true;
    }
    const k = this.stake(); if (k < 0) return false; this.pull(k); return true;
  }
  /** Q：派派看由 update 接着管（要举着放大镜）；北北摸 */
  skill(): boolean {
    const x = this.x, id = x.id; if (!this.on || id !== 'beibei') return false; if (this.lock) return true;
    if (!x.near(FEEL, 3.6)) { x.say('beibei', this.s.seen ? '这里摸不到木头。去上游的河边。' : '这里没什么特别的。', 2); if (this.s.seen) x.err(); return true; }
    this.s.seen = true; const first = !this.s.clue[1]; this.s.clue[1] = 1; x.g.leader.interactOnce('crouch_grab_rope'); const [cx, cz] = OVER[1][2];
    x.film([{ p: [6.3, 2.5, -31.4], q: [5.7, 2.1, -30.6], l: [cx, .35, cz], d: 2.8, f: () => x.say('beibei', '红皮木，压着白桦木。', 2.6) }], () => { if (first) { if (!this.s.clue[0]) x.then('youyou', '剩下的，要请对岸的派派看。', 2.2); this.know(true); } }); return true;
  }
  /** F：喊口令拉最后一根 */
  callF(): boolean {
    const x = this.x, P = this.P, id = x.id; if (!this.on) return false; if (this.lock) return true; const cap: CharId = P.team === 'west' ? 'hanhan' : 'youyou';
    if (id !== cap) return false; if (!this.s.seen) { x.say(cap, '先让汤团顶一顶水闸。', 2); return true; } if (this.s.got < 3) { x.say(cap, '先把木头拉走，水闸才动得了。', 2.4); return true; }
    if (!this.post.west || !this.post.east) { x.say(cap, !this.post.west ? '汤团还没抓好绳子。' : '北北还没抓好绳子。', 2.4); x.err(); return true; } this.call = { t: 0, beat: 0 }; return true;
  }
  /** 三条线索都齐了，或者又多了一条 */
  private know(first: boolean) { const x = this.x, s = this.s; if (!first) return; x.progress(); x.save(); if (s.clue.every((v) => v) && s.got === 0) x.then('hanhan', '线索都有了，排一排先后！', 2.4); }
  /** 汤团顶闸门：顶不动，镜头转到上游 */
  private discover() {
    const x = this.x; this.s.seen = true; x.g.leader.playOnce('skill_push_wave'); x.say('tangtuan', '嘿——水闸顶不动！', 1.8); this.wait = 1.6; x.later(1.5, () => { x.film([{ p: [-3.4, 5.4, -17.5], q: [-2.2, 4.8, -20.2], l: [0, .2, -28.5], d: 3.0, f: () => x.say('hanhan', '上游有木头，把水闸卡住了！', 2.8) }, { p: [4.6, 5.0, -36.2], q: [3.6, 4.4, -35.2], l: [-.5, 0, -28.0], d: 2.8, f: () => x.say('youyou', '好几根，横七竖八叠在一起！', 2.6) }], () => { x.say('hanhan', '得一根一根拉走。先拉哪根呢？', 2.6); x.then('hanhan', '两边都去看一看，分头找线索。', 2.4); }); }); x.progress(); x.save();
  }

  // ---------- 四种拉法 ----------
  private pull(k: number) {
    const x = this.x, i = STAKES[k].log, id = x.id, L = this.logs[i]; this.s.seen = true;
    if (!this.top(i)) { L.wob = 1; x.g.leader.interactOnce('crouch_grab_rope'); x.say(id, '拉不动，木头只晃了晃。', 1.8); x.then(id === 'hanhan' ? 'tangtuan' : 'hanhan', '上面还压着一根呢。', 2); x.err(); return; }
    if (i === 1 && id !== 'tangtuan') { x.say(id, '好重！让汤团来拉。', 2); x.err(); return; }
    if (i === 3) {
      const west = STAKES[k].side === 'west'; if (west && id !== 'tangtuan') { x.say(id, '这根最重，让汤团来抓。', 2); x.err(); return; } if (!west && id !== 'beibei') { x.say(id, '我来喊口令，北北抓绳子。', 2); x.err(); return; }
      const a = x.g.leader, side = west ? 'west' : 'east'; this.post[side] = true; const w = this.spot(k, 0); a.goal = x.W(w[0], w[1]); a.holding = true; a.teleport(x.W(w[0], w[1]), west ? Math.PI / 2 : -Math.PI / 2); x.say(id, west ? '抓好了！等你们喊口令。' : '我也抓好了，听口令。', 2); x.progress();
      if (this.post.west && this.post.east) x.then(west ? 'hanhan' : 'youyou', '两边都抓好了，一起数！', 2.2); else x.then('hanhan', west ? '对岸也要有人抓。北北，靠你了！' : '这边也要抓好。汤团，来！', 2.4); return;
    }
    this.act = { log: i, t: 0, hits: 0, miss: 0, v: 0, told: false }; x.progress(); this.team(k, 0);
    if (i === 0) x.say('youyou', '北北，跟着拍子，一起拉！', 2); else if (i === 1) x.say('tangtuan', '抓紧了。我倒着走，把它拖上来！', 2.4); else x.say('youyou', '太沉了。等浪把它抬起来再拉！', 2.6);
  }
  /** 拉绳子的人站在哪：n = 第几个人，back = 往后退了几米 */
  private spot(k: number, n: number, back = 0): XZ { const { at: [x, z], side } = STAKES[k], d = side === 'west' ? -1 : 1; return [x + d * (.62 + n * 1.0 + back), z + n * .12]; }
  private team(k: number, back: number) { const x = this.x, w = STAKES[k].side === 'west', L: CharId[] = w ? ['tangtuan'] : x.id === 'beibei' ? ['beibei', 'youyou'] : ['youyou', 'beibei']; L.forEach((id, n) => { const a = x.g.actors[id]; if (!a) return; const p = this.spot(k, n, back); a.goal = null; a.holding = false; a.teleport(x.W(p[0], p[1]), w ? Math.PI / 2 : -Math.PI / 2); }); let n = 0; for (const id of x.g.squad) { const a = x.g.actors[id]; if (!a || L.includes(id)) continue; const [sx, sz] = STAKES[k].at, q: XZ = [sx - 1.7 - n * 1.2, sz - 2.3 - n++ * .25]; if (!a.goal || x.distTo(q, a) > .6) a.teleport(x.W(q[0], q[1]), Math.PI * .35); a.goal = x.W(q[0], q[1]); a.holding = true; } }
  private hit() { const A = this.act!, L = this.logs[A.log]; A.hits++; A.miss = 0; L.wob = .5; L.to = A.hits * .055; L.speed = .16; this.x.sfx('pull'); }
  /** 拉的时候每一步 */
  private pulling(dt: number) {
    const A = this.act!, x = this.x, I = x.g.input, ui = x.g.ui; A.t += dt; const k = STAKES.findIndex((q) => q.log === A.log);
    if (A.log === 0) {
      const v = (A.t % BEAT) / BEAT, lo = A.miss >= 3 ? .50 : .70, now = v >= lo && A.t > BEAT * .5; ui.gauge('youyou', now ? '拉！' : '听拍子，横条变红再拉', v, 'F', now);
      if (I.pressed('KeyF') || I.pressed('KeyE')) { if (now) { this.hit(); A.t = 0; x.say(A.hits % 2 ? 'beibei' : 'youyou', ['嘿——哟！', '动了，再来！', '上来啦！'][A.hits - 1], 1.2); if (A.hits >= 3) this.finish(0); } else if (A.t > .25) { A.miss++; x.err(); if (!A.told) { A.told = true; x.say('youyou', '早了一点。等横条变红。', 1.8); } } }
      this.team(k, A.hits * .28); x.direct([11.7, 2.5, -36.0], [6.2, .62, -32.0]);
    } else if (A.log === 2) {
      const h = this.swell(0), now = h > (A.miss >= 3 ? .45 : .66); ui.gauge('youyou', now ? '浪来了，拉！' : '等浪把木头抬起来', h, 'F', now);
      if (I.pressed('KeyF') || I.pressed('KeyE')) { if (now) { this.hit(); A.t = WAVE * .72; x.say(A.hits % 2 ? 'youyou' : 'beibei', ['就是现在，拉！', '它跟着浪上来了！'][A.hits - 1], 1.4); if (A.hits >= 2) this.finish(2); } else if (A.t > .4) { A.miss++; x.err(); this.logs[2].wob = .4; if (!A.told) { A.told = true; x.say('beibei', '木头还低着，拉不动。等浪来。', 2); } } }
      this.team(k, A.hits * .3); x.direct([12.0, 2.7, -34.6], [3.8, .2, -28.6]);
    } else if (A.log === 1) {
      const go = I.down('KeyS') || I.down('ArrowDown'), back = I.down('KeyW') || I.down('ArrowUp'); if (go) A.v = Math.min(1, A.v + dt / 4.4); if (A.v > .02) A.told = true; this.logs[1].to = .32 * Math.sqrt(A.v); this.logs[1].speed = 1; ui.gauge('tangtuan', back && !go ? '往后退，才拉得动' : A.told ? '接着退，别松手' : '按住 S，往后退着拉', A.v, 'S', false);
      const T = x.g.actors.tangtuan, p = this.spot(k, 0, A.v * 3.4); T.teleport(x.W(p[0], p[1]), Math.PI / 2); this.step = go ? this.step + dt : this.step; x.direct([-10.6, 2.9, -23.2], [-6.0 - A.v * 2, .4, -29.8]); if (A.v >= 1) this.finish(1);
    }
  }
  private step = 0;
  /** 数拍：两边同时拉 */
  private calling(dt: number) {
    const C = this.call!, x = this.x, P = this.P, ui = x.g.ui, cap: CharId = P.team === 'west' ? 'hanhan' : 'youyou', win = this.miss >= 2 ? 1.3 : .75; C.t += dt;
    while (C.beat < 3 && C.t >= C.beat * .9) { ui.shout({ who: cap, words: ['3', '2', '1'], step: .9, win, key: 'E', again: 'F', tip: '数到 1，两边一起拉', now: '现在拉！' }, C.beat); C.beat++; }
    const hit = x.g.input.pressed('KeyE'), over = C.t > 1.8 + win; if (hit && C.t >= 1.8 && !over) { ui.countEnd('ok'); this.call = null; this.finish(3); return; }
    if (hit || over) { ui.countEnd('miss'); this.call = null; this.miss++; x.err(); this.logs[3].wob = .8; x.say(cap, hit ? '早了一点，没对齐。再来！' : '慢了一点，没对齐。再来！', 2.2); }
    x.direct([.3, 4.5, -36.8], [0, .1, -26.6]);
  }
  private miss = 0;
  private finish(i: number) {
    const x = this.x, s = this.s, L = this.logs[i]; this.act = null; x.g.ui.gauge(null, null); s.got = i + 1; L.to = i === 3 ? 1 : .5; L.speed = i === 3 ? .30 : .55; L.wob = .6; x.progress(); x.save(); x.sfx('splash'); for (const id of x.g.squad) { const a = x.g.actors[id]; if (a) { a.lockYaw = false; a.goal = null; a.holding = false; } }
    if (i < 3) { this.wait = 1.1; x.later(.35, () => x.blink(() => { L.k = L.to = 1; this.collide(i); this.home(i); })); } // 上岸的那一段黑一下屏，免得木头从石碑、人身上滑过去
    if (i === 0) { x.then('beibei', '青苔木上岸了！', 1.8); x.then('hanhan', '第一根！下一根是哪根？', 2.2); }
    if (i === 1) { x.then('tangtuan', '呼——拖上来了！', 1.8); if (!x.has(2)) x.then('paipai', '木头的树洞里，有东西在闪！', 2.4); }
    if (i === 2) { x.then('youyou', '浪也来帮忙了！', 1.8); x.then('hanhan', '只剩一根，两边一起拉！', 2.2); }
    if (i === 3) {
      this.post.west = this.post.east = false; for (const id of ['tangtuan', 'beibei'] as CharId[]) { const a = x.g.actors[id]; if (a) { a.goal = null; a.holding = false; } }
      x.film([{ p: [.3, 4.5, -36.8], q: [2.0, 3.8, -36.0], l: [-1.4, 0, -27.8], d: 3.0, f: () => x.say('hanhan', '大枯木让开了！', 2) }, { p: [.4, 1.9, -27.2], q: [-.4, 1.6, -28.2], l: [-4.4, .1, -30.4], d: 3.0, f: () => x.say('beibei', '小鸭子坐上去了！', 2.4) }], () => { x.say('youyou', '水闸不卡了！', 1.8); x.then('tangtuan', '我再去顶一次水闸！', 2.2); });
    }
  }

  /** 拉完以后，几个人站开一点 */
  private home(i: number) { const x = this.x, side = i === 1 ? -1 : 1, z = STAKES.find((q) => q.log === i)!.at[1]; x.g.squad.forEach((id, n) => { const a = x.g.actors[id], me = id === x.id ? 0 : n + 1; if (a) a.teleport(x.W(side * (8.6 + (me ? .5 + (n % 2) * .8 : 0)), z + (me ? (n % 2 ? 1.0 : -.9) : 0)), -side * Math.PI / 2); }); x.g.crumbs = []; }

  // ---------- 每一步 ----------
  /** 走完以后：抓着绳子的人站住；走开就算松手 */
  after() {
    const x = this.x; if (!this.on) return; for (const [side, id] of [['west', 'tangtuan'], ['east', 'beibei']] as const) {
      if (!this.post[side]) continue; const a = x.g.actors[id], k = STAKES.findIndex((q) => q.log === 3 && q.side === side), w = this.spot(k, 0); if (!a) continue;
      if (x.id !== id) { a.goal = x.W(w[0], w[1]); a.holding = true; if (x.distTo(w, a) > .12) a.teleport(x.W(w[0], w[1]), a.yaw); } /* 换人、换小队都不松手 */ else if (x.distTo(w, a) > 1.2) { this.post[side] = false; a.goal = null; a.holding = false; x.say(id, '我松开绳子了。', 1.6); continue; }
      a.yaw = side === 'west' ? Math.PI / 2 : -Math.PI / 2;
    }
  }
  update(dt: number, t: number) {
    const x = this.x, s = this.s, g = x.g, on = this.on; this.wait = Math.max(0, this.wait - dt); this.place(dt, t);
    if (on && !s.seen && !g.cinematic && (x.near(SEE, 7) || x.near(FEEL, 6))) { s.seen = true; x.save(); x.say(x.P.team === 'west' ? 'hanhan' : 'youyou', '木头叠在一起，把水闸卡住了！', 2.6); x.then('hanhan', '要一根一根拉走。先拉哪根？', 2.4); }
    if (on && x.id === 'paipai' && g.observing && !this.lock && !g.cinematic && x.near(SEE, 5.2) && !this.looked) { this.looked = true; const first = !s.clue[0]; s.clue[0] = 1; s.seen = true; const [a, b] = [OVER[0][2], OVER[2][2]]; g.ui.clearLines();
      x.film([{ p: [-6.4, 2.5, -31.8], q: [-5.7, 2.1, -31.0], l: [a[0], .45, a[1]], d: 2.8, f: () => x.say('paipai', '青苔木，压着红皮木。', 2.6) }, { p: [.9, 3.2, -30.2], q: [.2, 2.6, -29.2], l: [b[0], .15, b[1]], d: 2.8, f: () => x.say('paipai', '白桦木，压着大枯木。', 2.6) }], () => { g.observing = false; g.ui.observe(false); if (first) { if (!s.clue[1]) x.then('hanhan', '还有一处，要请北北摸一摸。', 2.4); this.know(true); } }); }
    if (!g.observing) this.looked = false;
    if (this.act) this.pulling(dt); if (this.call) this.calling(dt);
    // 浪：只在等浪那根的时候有
    { const on2 = this.act?.log === 2; this.crest.visible = !!on2; if (on2) { const u = (this.act!.t / WAVE + .22) % 1, U = (this.crest.material as THREE.ShaderMaterial).uniforms; this.crest.position.set(0, -.36, -36 + u * 11.5); U.uA.value = Math.sin(Math.min(1, Math.max(0, u * 1.06)) * Math.PI); U.uT.value = t; } }
    { const c = x.cam, near = !c || c.z - x.origin.z < 12; this.stakeM.visible = near; if (near) this.lines(t); else this.ropes.im.visible = false; } this.tagsOn(dt);
  }
  private looked = false;
  /** 绳子：从木桩（或者拉绳人的手里）到木头 */
  private hand = new Map<CharId, THREE.Vector3>();
  private lines(t: number) {
    const R = this.ropes, x = this.x; R.begin(); STAKES.forEach((k, n) => { const L = this.logs[k.log]; if (L.k > (k.log === 3 ? .10 : .985) || (k.log === 3 && this.s.got > 3)) return; const tip = this.tip(k.log, k.side, t), d = k.side === 'west' ? 1 : -1, post = new THREE.Vector3(k.at[0] + d * .18, .72, k.at[1]), who: CharId | null = this.act?.log === k.log ? (k.side === 'west' ? 'tangtuan' : this.x.id === 'beibei' ? 'beibei' : 'youyou') : k.log === 3 && this.post[k.side] ? (k.side === 'west' ? 'tangtuan' : 'beibei') : null, h = who ? this.hand.get(who) : null;
      if (L.k > .06 && !who) { R.add(tip, post, .02); return; } if (!h) { R.add(tip, post, .16); return; } R.add(tip, h, 0); { const a = this.x.g.actors[who!], o = this.x.loc(a), z = Math.sign(h.z - o.z || 1) || 1, V = (x: number, y: number, e: number) => new THREE.Vector3(o.x - d * x, y, o.z + z * e); /* 绳尾从手里垂到身边的地上，弯着拖在草里，不穿过身体 */ R.curve([h, V(-.27, h.y - .05, .12), V(-.27, h.y - .22, .22), V(-.20, .16, .32), V(-.06, .03, .42), V(.18, .015, .58), V(.46, .01, .70), V(.72, -.02, .80)]); } void n; }); R.end(); void x;
  }
  /** 头顶的纸片标记：每根绳桩一个（画着是哪种木头），线索没找到的地方也有一个 */
  private tagsOn(dt: number) {
    const x = this.x, s = this.s, cam = x.cam, on = this.on && s.seen && !x.g.cinematic && !this.lock && !x.P.panelOpen; if (!cam) return;
    STAKES.forEach((k, n) => { const m = this.marks[n]; m.show = on && k.log >= s.got && k.side === x.P.team && x.distTo(k.at) < 15 && !(k.log === 3 && this.post[k.side]); if (m.show) m.setPic(LOGS[k.log].pic, pic(LOGS[k.log].pic), k.at[0], 1.75, k.at[1]); m.tick(dt, x.camLocal(cam)); });
    ([[SEE, 'paipai', 'west', 'glass'], [FEEL, 'beibei', 'east', 'palm'], [STELE, 'youyou', 'east', 'stele']] as [XZ, CharId, string, string][]).forEach(([q, , side, p], n) => { const m = this.see[n]; m.show = on && !s.clue[n] && side === x.P.team; if (m.show) m.setPic(p, pic(p), q[0] + (n === 0 ? 1.4 : n === 1 ? -1.2 : 0), n === 2 ? 2.35 : 2.0, q[1]); m.tick(dt, x.camLocal(cam)); });
  }
  /** 动画之后：拉绳子的手、往后仰的身子 */
  bones(_dt: number, t: number, keep: (a: Actor) => void) {
    this.hand.clear(); if (!this.on && this.wait <= 0) return; const x = this.x, A = this.act, L: [CharId, number][] = []; if (A) { if (A.log === 1) L.push(['tangtuan', 0]); else L.push([x.id === 'beibei' ? 'beibei' : 'youyou', 0], [x.id === 'beibei' ? 'youyou' : 'beibei', 1]); } if (this.post.west) L.push(['tangtuan', 0]); if (this.post.east) L.push(['beibei', 0]);
    for (const [id, n] of L) { const a = x.g.actors[id]; if (!a) continue; const h = a.def.height, sy = Math.sin(a.yaw), cy = Math.cos(a.yaw), pull = A?.log === 1 ? .10 + .05 * Math.sin(this.step * 9) : A ? .08 * Math.max(0, 1 - A.t * 3) : this.call ? .03 : 0, p = a.root.position, c = new THREE.Vector3(p.x + sy * (.40 - pull), p.y + h * .52, p.z + cy * (.40 - pull)); if (a.model) { keep(a); squat(a, h * .05, -.20 - pull * 1.6, -.2, .7); gripRope(a, c); } const O = x.origin; if (n === 0) this.hand.set(id, new THREE.Vector3(c.x - O.x, c.y - O.y, c.z - O.z)); }
    void t;
  }

  // ---------- 任务卡、提示、按键条 ----------
  eDo(): string {
    const x = this.x, id = x.id; if (!this.on) return ''; if (this.call) return '拉'; if (this.lock) return ''; if (this.atStele && id === 'youyou') return '读碑上的字'; if (!this.s.seen && id === 'tangtuan' && x.near([BRACE.x, BRACE.z], 1.6)) return '顶住撑杆';
    const k = this.stake(); if (k < 0) return ''; const i = STAKES[k].log; if (i === 3 && (this.post[STAKES[k].side] || !this.top(3))) return this.top(3) ? '' : '拉' + LOGS[i].name; if (i === 3) return id === (STAKES[k].side === 'west' ? 'tangtuan' : 'beibei') ? '抓住绳子' : ''; return '拉' + LOGS[i].name;
  }
  fDo(): string { return this.on && this.s.got === 3 && this.post.west && this.post.east && !this.lock && this.x.id === (this.P.team === 'west' ? 'hanhan' : 'youyou') ? '喊口令' : ''; }
  task(next: NextFn): Task | null {
    const s = this.s, x = this.x, P = this.P; if (!this.on || !s.seen) return null; const n: [number, number, string] = [s.got, 4, '拉走的木头'], A = this.act, L = (done: boolean, text: string, who: CharId) => ({ done, text, who });
    if (A) return A.log === 0 ? { title: '拉青苔木', tip: '横条变红，就按 [F]', n: [A.hits, 3, '拉动了'] } : A.log === 2 ? { title: '拉白桦木', tip: '浪抬起木头，就按 [F]', n: [A.hits, 2, '拉动了'] } : { title: '拉红皮木', tip: '按住 [S]，往后退着拉' };
    if (s.got === 3) { const cap: CharId = P.team === 'west' ? 'hanhan' : 'youyou'; return { title: '两边一起拉大枯木', n, list: [L(this.post.west, '汤团抓住绳子', 'tangtuan'), L(this.post.east, '北北抓住绳子', 'beibei')], tip: this.call ? '数到 1，就按 [E]' : this.post.west && this.post.east ? next(cap, '按 [F] 喊口令') : (P.team === 'east' ? !this.post.east : this.post.west) ? next('beibei', '走到绳桩旁，按 [E]') : next('tangtuan', '走到绳桩旁，按 [E]') }; }
    const all = s.clue.every((v) => v), k = this.stake(); if (!all && s.got === 0) return { title: '木头卡住了水闸', n, list: [L(!!s.clue[0], '派派看木头', 'paipai'), L(!!s.clue[1], '北北摸木头', 'beibei'), L(!!s.clue[2], '佑佑读古碑', 'youyou')], tip: this.clueTip(next) };
    return { title: '先拉哪一根？', n, tip: k >= 0 ? `按 [E] 拉${LOGS[STAKES[k].log].name}` : '找最上面的那根，去拉它的绳子' };
  }
  /** 还差哪条线索：先说现在这一队能做的 */
  private clueTip(next: NextFn) { const s = this.s, x = this.x, east = x.P.team === 'east', order = east ? [1, 2, 0] : [0, 1, 2], k = order.find((i) => !s.clue[i]) ?? 0; return k === 0 ? next('paipai', x.near(SEE, 5.2) ? '按 [Q] 看看木头' : '去上游的河边，看木头') : k === 1 ? next('beibei', x.near(FEEL, 3.6) ? '按 [Q] 摸一摸木头' : '去上游的河边，摸木头') : next('youyou', this.atStele ? '按 [E] 读碑上的字' : '去上游，读那块古碑'); }
  stepName(): string | null { const s = this.s; if (!this.on || !s.seen) return null; if (s.got === 0 && !s.clue.every((v) => v)) { const east = this.P.team === 'east', k = (east ? [1, 2, 0] : [0, 1, 2]).find((i) => !s.clue[i])!; return ['jam_see', 'jam_feel', 'jam_read'][k]; } return 'jam_pull' + s.got; }
  spotOf(st: string): V3 | null { const f = (q: XZ): V3 => [q[0], 0, q[1]], k = +st.slice(-1); if (st === 'jam_see') return f(SEE); if (st === 'jam_feel') return f(FEEL); if (st === 'jam_read') return f(STELE); if (st.startsWith('jam_pull')) { const L = STAKES.filter((q) => q.log === k), q = L.find((z) => z.side === this.P.team) ?? L[0]; return q ? f(q.at) : null; } return null; }
}
