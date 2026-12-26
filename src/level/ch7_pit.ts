// L4 前半：大圆坑。八个人顺着水渠走下来 → 大树不见了，在天上 → 大家乱拉一条根（没有口令），被大树带上了天。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import type { Ch7Play } from './chapter7_play';
import { ALL, PIT, ROOT, STELE, TREE_Y, type XZ } from './ch7_layout';
import type { Part, Step } from './ch7_state';

/** 佑佑带头，另外七个人自己跟着走 */
const REST: CharId[] = ['hanhan', 'tangtuan', 'paipai', 'beibei', 'oudi', 'jiaxun', 'jiashuo'];
const START: Record<string, XZ> = { youyou: [0, 79.6], hanhan: [-1.2, 81], tangtuan: [1.2, 81], paipai: [-2.3, 82], beibei: [2.3, 82], oudi: [-0.8, 82.6], jiaxun: [0.9, 82.8], jiashuo: [0, 83.2] };
export class Pit implements Part {
  stages: Part['stages'] = ['pit']; private t = 0; /** 小苗直直朝上：0 … 1 */ upK = 0; private upTo = 0; private ring: THREE.Mesh; private lamps: THREE.InstancedMesh; private o = new THREE.Object3D();
  constructor(private P: Ch7Play) { const g = new THREE.RingGeometry(0.75, 0.95, 32); g.rotateX(-Math.PI / 2); this.ring = P.mesh(g, P.glow(0xffb020, 0.85), ROOT[0], 0.03, ROOT[1], P.group('land')); this.lamps = new THREE.InstancedMesh(P.track(new THREE.SphereGeometry(0.075, 10, 8)), P.glow(0xffd257), 8); this.lamps.frustumCulled = false; P.root.add(this.lamps); }
  /** 八盏萤火灯：提在右手边，分到小岛之前一直亮着 */
  private light() { const P = this.P, on = P.s.stage === 'lead' || P.s.stage === 'pit' || P.s.stage === 'pairs'; this.lamps.visible = on; if (!on) return; ALL.forEach((id, i) => { const a = P.g.actors[id], p = P.local(a), h = a.def.height; this.o.position.set(p.x + Math.sin(a.yaw - 1.35) * 0.3, p.y + h * 0.36, p.z + Math.cos(a.yaw - 1.35) * 0.3); this.o.scale.setScalar(P.gone.has(id) ? 0 : 1); this.o.updateMatrix(); this.lamps.setMatrixAt(i, this.o.matrix); }); this.lamps.instanceMatrix.needsUpdate = true; }
  dispose() { this.lamps.dispose(); }
  restore() {
    const P = this.P, s = P.s; this.upK = this.upTo = 0; if (s.stage !== 'pit') return; P.sh.treeY(TREE_Y[0], true); for (const id of ALL) P.place(id, s.met ? [START[id][0], START[id][1] - 5.2] : START[id], Math.PI); P.sproutWho = 'youyou'; P.setSquad(['youyou'], 'youyou'); P.resetCam();
  }
  /** 从林间小路走出来（由 ch7_lead 调） */
  arrive() { this.P.look(0); this.t = 0; }
  update(dt: number) {
    const P = this.P, p = P.local(); if (P.busy) return; if (!P.s.met && p.z < 78.6) { this.meet(); return; }
    if ((this.t -= dt) <= 0) { this.t = 0.5; REST.forEach((id, i) => { const x = Math.max(-15, Math.min(15, p.x + (i % 2 ? 1.5 : -1.5) * (0.7 + (i >> 1) * 0.55))), z = Math.min(83, p.z + 0.7 + (i >> 1) * 0.8); if (P.dist([x, z], P.g.actors[id]) > 0.9 && Math.hypot(x - PIT[0], z - PIT[1]) > 7.4) P.send(id, [x, z]); }); }
  }
  /** 雾散了：树不见了，只剩一个大圆坑；小苗的叶子直直朝上 → 大家抬头，树在天上 */
  private meet() {
    const P = this.P, a: XZ = [0, 76.4]; P.g.ui.clearLines(); P.place('youyou', a, Math.PI); REST.forEach((id, i) => { P.place(id, [(i % 2 ? 1 : -1) * (1.1 + (i >> 1) * 0.85), 77.4 + (i >> 1) * 0.55], Math.PI); }); P.shot([4.5, 3.4, 79], [2.8, 3, 75.2], [0, -0.5, 62], 3.4);
    P.play([[0.2, () => P.now('hanhan', '大树呢？', 1.5)], [1.8, () => P.now('paipai', '只剩一个大圆坑……', 1.6)], [3.5, () => { P.shot([2.5, 1.3, 75.3], [1.9, 1.2, 75.4], [0, 1.02, 76.05], 4.2); P.now('youyou', '可是小苗说，就在这里。', 2); }], [5.2, () => { this.upTo = 1; P.snd.leaf(7); }], [5.7, () => P.now('youyou', '叶子……直直朝上了？', 2)], [7.8, () => { P.shot([2.6, 2, 75.5], [1.2, 1.6, 73.5], [0, 30, 60], 4.4); P.now('jiashuo', '哥哥，树在天上！', 2); }], [10, () => P.now('jiaxun', '它一点一点，越飘越高。', 2)], [12.1, () => { P.s.met = true; this.upTo = 0; P.save(); P.progress(); P.look(0); P.talk([['oudi', '有一条根，还够得着！', 2.2]]); }]]);
  }
  e() {
    const P = this.P; if (P.dist(STELE) < 2.3) { P.now('hanhan', '石碑上写着：', 1.4); P.then(null, '「一个人打不开的门，是留给朋友的。」', 3); P.progress(); return true; }
    if (!P.s.met || P.dist(ROOT) > 1.7) return false; this.lift(); return true;
  }
  /** 一个拉一个，挂成一串飘上去 */
  private lift() {
    const P = this.P, L: CharId[] = ['tangtuan', 'jiaxun', 'oudi', 'paipai', 'hanhan', 'beibei', 'youyou', 'jiashuo']; P.g.ui.clearLines(); P.clearPosts(); L.forEach((id, i) => P.place(id, [Math.sin(i * 1.7) * (0.6 + i * 0.16), 70 + (i % 3) * 0.7 + i * 0.12], Math.PI)); P.progress();
    P.shot([6.5, 2.4, 77.5], [7.5, 6.5, 78], [0, 3.4, 68], 7.4); P.snd.creak(); L.forEach((id, i) => P.fly(id, [Math.sin(i * 1.3) * 0.22, 14.4 - i * 1.32, 68.2], 5.6 - i * 0.32, 0, undefined, 1 + i * 0.32));
    P.play([[0.1, () => P.now('tangtuan', '我来拉！嘿——！', 1.2)], [1.2, () => P.now('jiaxun', '你怎么飘起来了！', 1.3)], [2.4, () => P.now('oudi', '抱住脚！抱住脚！', 1.3)], [3.7, () => { P.snd.creak(); P.now('hanhan', '等一下，我还没数呢！', 1.8); }], [5.5, () => P.now('jiashuo', '哇——我们飞起来了！', 1.8)], [6.9, () => P.g.ui.fade(true)], [7.5, () => { P.world('sky'); P.sh.shine(0, true); P.goto('pairs'); P.pairs.restore(); P.g.ui.fade(false); }]]);
  }
  anim(dt: number, t: number) { this.light(); this.upK += Math.max(-dt * 1.5, Math.min(dt * 1.1, this.upTo - this.upK)); const P = this.P; this.ring.visible = P.s.stage === 'pit' && P.s.met && !P.busy; this.ring.scale.setScalar(1 + Math.sin(t * 3) * 0.08); }
  step(): Step { return this.P.s.met ? 'root0' : 'walk'; }
  target(st: Step): XZ { return st === 'walk' ? [0, 74] : ROOT; }
  task(st: Step): Task { const P = this.P; return st === 'walk' ? { title: '把小苗带给大树', tip: '往岛中央走' } : { title: '大树飘到天上了', tip: P.dist(STELE) < 2.3 ? '看看石碑，按 [E]' : P.dist(ROOT) < 1.7 ? '抓住树根，按 [E]' : '走到垂下来的树根旁' }; }
  keys(k: [string, string][]) { const P = this.P; if (P.dist(STELE) < 2.3) k.push(['E', '看石碑']); else if (P.s.met && P.dist(ROOT) < 1.7) k.push(['E', '抓树根']); }
}
