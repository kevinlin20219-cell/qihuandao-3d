// L10：佑佑种下幼苗。先回头数人：七个，少了甲溯 → 跑回桥头接他 → 八个人到齐，第八片叶子长出来 → 挖坑、放苗、一人一捧土、浇水。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import type { Ch7Play } from './chapter7_play';
import { ALL, BED, LATE, ROUND, TREE, type XZ } from './ch7_layout';
import type { Part, Step } from './ch7_state';

const CN = '一二三四五六七八'; /** 数人的先后；佑佑自己最后数 */
const COUNT: CharId[] = ['tangtuan', 'hanhan', 'paipai', 'beibei', 'oudi', 'jiaxun', 'youyou'];
/** 一人一捧土，每人一句 */
export const SOIL: [CharId, string][] = [['tangtuan', '我以前总想一个人推。'], ['hanhan', '我会先问你们，准备好没有。'], ['paipai', '我还是怕黑。可是我会走过去。'], ['beibei', '它喜欢听歌。'], ['oudi', '我给它想了八百个名字！'], ['jiaxun', '我弟弟提的水，一滴没洒。'], ['jiashuo', '哥哥，我洒了一点点……'], ['youyou', '旅行树，你到家了。']];
export class Plant implements Part {
  stages: Part['stages'] = ['plant']; private hole: THREE.Mesh; private mound: THREE.Mesh; private pot: THREE.Group; private dig = 0; private wet = 0; private veins: THREE.Mesh[] = []; private vein = 0; private ringM: THREE.Mesh; private wetT = 0; private full = false; private shown = false;
  constructor(private P: Ch7Play) {
    const [x, z] = BED; P.still(P.mesh(new THREE.CylinderGeometry(1.1, 1.2, 0.1, 28), P.std(0x6f4c33), x, 0.04, z)); for (let i = 0; i < 12; i++) { const a = (i / 12) * 6.283; P.still(P.mesh(new THREE.DodecahedronGeometry(0.17, 0), P.std(0x9aa39c), x + Math.sin(a) * 1.18, 0.1, z + Math.cos(a) * 1.18)); }
    this.hole = P.mesh(new THREE.CircleGeometry(0.4, 22), P.glow(0x2f2118), x, 0.1, z); this.hole.rotation.x = -Math.PI / 2; this.mound = P.mesh(new THREE.SphereGeometry(0.52, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), P.std(0x7a5638), x, 0.08, z); this.ringM = P.mesh((() => { const g = new THREE.RingGeometry(1.35, 1.52, 40); g.rotateX(-Math.PI / 2); return g; })(), P.glow(0xffb020, 0.8), x, 0.04, z);
    // 甲溯抱着的水壶
    this.pot = new THREE.Group(); P.root.add(this.pot); P.mesh(new THREE.CylinderGeometry(0.13, 0.15, 0.24, 12), P.std(0x3f9ad4), 0, 0.12, 0, this.pot); P.mesh(new THREE.TorusGeometry(0.1, 0.02, 6, 14), P.std(0x59656e), 0, 0.26, 0, this.pot);
    // 小苗的根连到大树：几道光
    for (let i = 0; i < 5; i++) { const a = (i - 2) * 0.24, L = 4.4, o = P.mesh(new THREE.BoxGeometry(0.1, 0.05, L), P.glow(0xffd257, 0.95), x + Math.sin(a) * L * 0.5, 0.06, z - Math.cos(a) * L * 0.5); o.rotation.y = -a; this.veins.push(o); }
  }
  restore() {
    const P = this.P, s = P.s; this.dig = this.wet = 0; this.full = false; this.vein = P.past('plant') ? 1 : 0; if (s.stage !== 'plant') return; if (s.pstep === 2) s.pstep = 1; P.world('sky'); P.clearPosts(); P.g.ui.clearLines(); for (const id of ALL) P.g.actors[id].goal = null;
    P.gather(ALL, ROUND); if (s.pstep < 3) P.place('jiashuo', LATE, -0.8); P.place('youyou', ROUND.youyou, Math.PI); P.sproutAt = s.pstep >= 5 ? 'bed' : 'arms'; P.sprout.bare(s.pstep >= 5); P.sprout.set(P.leavesNow(), true); P.setSquad(['youyou'], 'youyou'); P.resetCam(); for (const id of ALL) if (id !== 'youyou' && (id !== 'jiashuo' || s.pstep >= 3)) P.g.actors[id].faceTo(P.W(...BED));
    if (s.pstep === 0) P.then('youyou', '这里有一个圆圆的苗床！', 2);
  }
  private at() { return this.P.dist(BED) < 2.3; }
  private count() {
    const P = this.P, s = P.s, Y = P.g.actors.youyou; P.g.ui.clearLines(); Y.faceTo(P.W(BED[0], BED[1])); P.shot([1.5, 1.5, -18.6], [1.3, 1.45, -18.9], [0, 0.75, -21.5], 2.6); const L: [number, () => void][] = [[0.2, () => P.now('youyou', '等等。我先数一数。', 2)]]; let t = 2.6;
    COUNT.forEach((id, i) => { L.push([t, () => { const a = P.local(P.g.actors[id]), h = P.g.actors[id].def.height, me = id === 'youyou', d = new THREE.Vector3(a.x - BED[0], 0, a.z - BED[1]).normalize(); Y.faceTo(me ? P.W(BED[0], BED[1]) : P.g.actors[id].pos); P.shot([a.x - d.x * 2.1 + 0.4, h + 0.25, a.z - d.z * 2.1], [a.x - d.x * 1.9 + 0.3, h + 0.2, a.z - d.z * 1.9], [a.x, h * 0.78, a.z], 0.74); P.now('youyou', `${CN[i]}${i === 6 ? '……' : '。'}`, 0.72); P.snd.leaf(i); }]); t += 0.72; });
    L.push([t + 0.1, () => { P.shot([1.4, 1.35, -19.2], [1.2, 1.3, -19.5], [0, 0.8, -21.4], 5.4); P.now('youyou', '七个人，七片叶子。', 2); }], [t + 2.1, () => P.now('youyou', '少了一个……是甲溯！', 1.8)], [t + 3.9, () => P.now('youyou', '少一个人，就不算到。', 1.8)], [t + 5.6, () => { s.pstep = 1; P.save(); P.progress(); P.look(Math.atan2(-(LATE[0] - 0), -(LATE[1] + 21))); P.then('jiaxun', '他在齿轮小门的桥头！', 2); }]); P.play(L);
  }
  e() {
    const P = this.P, s = P.s; if (!this.at()) return false; if (s.pstep === 0) { this.count(); return true; } if (s.pstep === 1) { P.now('youyou', '还少一个人呢，先去接他。', 1.8); return true; }
    if (s.pstep === 4) { s.pstep = 5; P.sproutAt = 'bed'; P.sprout.bare(true); P.save(); P.progress(); P.snd.puff(); P.now('youyou', '根朝下，放稳。', 1.6); P.then('youyou', '大家一起来，一人一捧土！', 2.2); return true; }
    if (s.pstep === 5 && !P.busy) { this.scoop(); return true; } return s.pstep === 3 || s.pstep === 6;
  }
  private scoop() {
    const P = this.P, s = P.s, [id, t] = SOIL[s.soil], a = P.g.actors[id]; a.faceTo(P.W(...BED)); P.g.ui.clearLines(); this.scooper = id; P.play([[0.1, () => { P.snd.puff(); P.now(id, t, 2.1); }], [0.9, () => { s.soil++; P.save(); P.progress(); }], [2, () => { this.scooper = null; if (s.soil >= 8) { s.pstep = 6; P.save(); P.progress(); P.then('jiashuo', '水来了！我抱稳了！', 1.8); } }]]);
  }
  private scooper: CharId | null = null;
  update(dt: number) {
    const P = this.P, s = P.s; if (P.busy || P.panelOpen) return;
    if (s.pstep === 1 && P.dist([P.local(P.g.actors.jiashuo).x, P.local(P.g.actors.jiashuo).z]) < 1.8) { s.pstep = 2; P.progress(); P.snd.good(); P.setSquad(['youyou', 'jiashuo'], 'youyou'); P.talk([['jiashuo', '水壶好重，我走得慢……', 2], ['youyou', '不急。我们一起提。', 1.8]]); return; }
    if (s.pstep === 2 && this.at() && P.dist(BED, P.g.actors.jiashuo) < 4.4) { this.eight(); return; }
    if (s.pstep === 3 && this.at()) { const on = P.down('KeyE') && P.g.active === 'youyou'; if (on) { this.dig += dt / 1.7; if (Math.floor(this.dig * 5) !== Math.floor((this.dig - dt / 1.7) * 5)) P.snd.puff(); } if (this.dig > 0.01) { P.bar('挖一个小坑', this.dig, 'youyou', 'E'); this.shown = true; } if (this.dig >= 1) { this.off(); s.pstep = 4; P.save(); P.progress(); P.now('youyou', '挖好了，刚刚好。', 1.6); } }
    if (s.pstep === 6 && this.at()) { const on = P.down('KeyE') && P.g.active === 'youyou' && !this.full; if (on) { this.wet = Math.min(1, this.wet + dt * 0.3); if ((this.wetT -= dt) <= 0) { this.wetT = 1.1; P.snd.water({ at: BED, vol: 0.5 }); } } const good = this.wet >= 0.55 && this.wet <= 0.85; if (this.full) { this.wet = Math.max(0.42, this.wet - dt * 0.25); if (this.wet <= 0.44) this.full = false; }
      P.bar(this.full ? '多了，等土喝一会儿' : good ? '刚刚好，松手！' : '浇一点水', this.wet, 'youyou', 'E', good && on); this.shown = true; if (this.wet > 0.88 && !this.full) { this.full = true; P.err(); P.now('jiashuo', '多啦多啦！等它喝一会儿。', 2); } else if (good && !on && !this.full) { this.off(); this.grow(); } }
  }
  private off() { if (this.shown) { this.P.bar(null); this.shown = false; } }
  private eight() {
    const P = this.P, s = P.s; P.g.ui.clearLines(); P.setSquad(['youyou'], 'youyou'); P.send('jiashuo', ROUND.jiashuo); P.place('youyou', ROUND.youyou, Math.PI); P.shot([1.6, 1.4, -24.6], [1.1, 1.2, -23.6], [0, 0.85, -20.9], 4.6); P.play([[0.5, () => P.now('youyou', '八！', 1.3)], [1.7, () => { s.pstep = 3; P.sprout.set(8); P.snd.leaf(7); P.save(); P.progress(); P.bag(); P.now('beibei', '第八片叶子，长出来了！', 2); }], [3.6, () => P.now('youyou', '八个人都到了。现在种！', 2)]]);
  }
  /** 种好了：根发光，连到大树，大树动了一下 */
  private grow() {
    const P = this.P; P.g.ui.clearLines(); this.vein = 0.01; P.snd.glow(); P.shot([4.2, 1.7, -18.4], [5.6, 3.4, -15], [0, 2.4, -26], 6.4); P.play([[0.3, () => P.now('youyou', '不多，也不少。', 1.6)], [2, () => P.now('paipai', '它的根……在发光！', 1.8)], [3.6, () => { P.sh.shine(0.35); P.snd.thud(); P.now('tangtuan', '大树动了一下！', 1.8); }], [5.6, () => P.now('beibei', '它听见我们了。', 1.6)], [6.6, () => { P.goto('ring'); P.ring.restore(); }]]);
  }
  late() { const P = this.P; if (P.s.stage !== 'plant') return; if (this.scooper) P.low.add(this.scooper); if (P.s.pstep === 3 && this.dig > 0.02 && P.down('KeyE') && this.at()) P.low.add('youyou'); }
  anim(dt: number, t: number) {
    const P = this.P, s = P.s, on = s.stage === 'plant', past = P.past('plant'); this.hole.visible = on && s.pstep >= 3 && s.soil < 6 && (s.pstep > 3 || this.dig > 0.1); this.hole.scale.setScalar(s.pstep > 3 ? 1 : Math.max(0.1, this.dig)); this.mound.visible = past || (on && s.soil > 0); const k = past ? 1 : s.soil / 8; this.mound.scale.set(0.4 + k * 0.6, 0.25 + k * 0.35, 0.4 + k * 0.6); this.ringM.visible = on && !this.at() && s.pstep !== 1 && !P.busy; this.ringM.scale.setScalar(1 + Math.sin(t * 3) * 0.05);
    if (this.vein > 0) this.vein = Math.min(1, this.vein + dt * 0.35); this.veins.forEach((o, i) => { const u = Math.max(0, Math.min(1, this.vein * 1.5 - i * 0.08)), a = (i - 2) * 0.24; o.visible = u > 0.02; o.scale.z = Math.max(0.01, u); o.position.set(BED[0] + Math.sin(a) * 2.2 * u, 0.06, BED[1] - Math.cos(a) * 2.2 * u); });
    const show = on || (s.stage === 'walk' && false); this.pot.visible = show; if (show) { const w = s.pstep === 6 && this.at() && P.down('KeyE') ? 'youyou' : 'jiashuo', a = P.g.actors[w], p = P.local(a); this.pot.position.set(p.x + Math.sin(a.yaw) * 0.25, p.y + a.def.height * (w === 'youyou' ? 0.62 : 0.36), p.z + Math.cos(a.yaw) * 0.25); this.pot.rotation.set(w === 'youyou' ? 0.7 : 0, a.yaw, 0, 'YXZ'); } void TREE;
  }
  step(): Step { return (['y_count', 'y_fetch', 'y_back', 'y_dig', 'y_put', 'y_soil', 'y_water'] as Step[])[this.P.s.pstep]; }
  target(st: Step): XZ | null { return st === 'y_fetch' ? LATE : BED; }
  task(st: Step): Task {
    const s = this.P.s, at = this.at(), go = (t: string) => (at ? t : '走到圆圆的苗床旁'); if (st === 'y_count') return { title: '种下幼苗', tip: go('按 [E] 回头数一数人') }; if (st === 'y_fetch') return { title: '还少一个人', tip: '跑到桥头去接甲溯' }; if (st === 'y_back') return { title: '和甲溯一起回来', tip: '慢慢走，回到苗床' };
    if (st === 'y_dig') return { title: '种下幼苗', tip: go('按住 [E] 挖一个坑') }; if (st === 'y_put') return { title: '种下幼苗', tip: go('按 [E] 把小苗放进去') }; if (st === 'y_soil') return { title: '一人一捧土', tip: go('按 [E] 请下一个人来'), n: [s.soil, 8, '捧土'] }; return { title: '浇水，不多也不少', tip: go('按住 [E]，横条变红就松手') };
  }
  keys(k: [string, string][]) { const st = this.step(); if (!this.at()) return; const T: Partial<Record<Step, string>> = { y_count: '数一数', y_dig: '按住挖', y_put: '放进去', y_soil: '下一个', y_water: '按住浇' }; if (T[st]) k.push(['E', T[st]!]); }
  help(st: Step) { if (st === 'y_fetch') this.P.look(Math.atan2(-(LATE[0] - this.P.local().x), -(LATE[1] - this.P.local().z))); }
}
