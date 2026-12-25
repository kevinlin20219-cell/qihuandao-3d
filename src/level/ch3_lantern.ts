// S3：萤火灯（空瓶 + 网 → 捉 3 团萤火虫）→ 足球带路找到欧弟 → 一脚踢开水泵盖。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch3Play } from './chapter3_play';
import { BALL_ROAD, FIREFLIES, KIT, OUDI, PUMP, PUMP_LID_Y, type XZ } from './ch3_layout';
import type { Part, Step } from './ch3_state';

const V = THREE.Vector3, OPEN: [[number, number, number], [number, number, number]] = [[1.2, 2.3, 46.8], [2.6, 1, 36]];
export class Lantern implements Part {
  stages: Part['stages'] = ['lantern', 'meet'];
  kit: THREE.Group; flies: THREE.Group[]; lid: THREE.Mesh; private leg = 0; private kicked = false; private lidT = 0; private met = false;
  constructor(private P: Ch3Play) {
    this.kit = new THREE.Group(); this.kit.position.set(KIT[0], 0, KIT[1]); P.root.add(this.kit);
    P.mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.36, 12), P.std(0xbfe6ea, 0x86c8d0), -0.25, 0.2, 0, this.kit); P.mesh(new THREE.ConeGeometry(0.26, 0.5, 12, 1, true), P.std(0xe8e2c8, 0x807a60), 0.3, 0.26, 0, this.kit); P.box(0.3, 0.55, 0.3, 0.05, 0.05, 0.9, 0x9a7446, 0, this.kit);
    const dot = P.track(new THREE.SphereGeometry(0.05, 6, 5)), gm = P.glow(0xe8ff8a);
    this.flies = FIREFLIES.map(([x, z]) => { const g = new THREE.Group(); g.position.set(x, 1.1, z); for (let i = 0; i < 9; i++) { const m = new THREE.Mesh(dot, gm); m.userData.k = i; g.add(m); } P.root.add(g); return g; });
    // 水泵：泵身、手柄、卡在高处的盖子
    P.box(PUMP[0], 0.6, PUMP[1], 1.1, 1.2, 0.9, 0x5a7d86); P.box(PUMP[0], 1.35, PUMP[1], 3.4, 0.12, 0.14, 0x9a7446); P.box(PUMP[0], 1.9, PUMP[1] + 0.2, 0.16, 1.6, 0.16, 0x6b7378); P.col(PUMP[0], 0.7, PUMP[1], 1.2, 1.4, 1);
    this.lid = P.box(PUMP[0], PUMP_LID_Y, PUMP[1] + 0.2, 0.9, 0.5, 0.3, 0xd8633a, 0x8a3010);
  }
  private get opened() { const st = this.P.s.stage; return st !== 'lantern' && st !== 'meet'; }
  restore() {
    const P = this.P, s = P.s; this.kit.visible = !s.kit; this.flies.forEach((f, i) => { f.visible = !s.flies.includes(i); });
    if (s.flies.length >= 3) P.sh.gates.dark.setOpen(true);
    if (this.opened) { this.lid.visible = false; P.ball.foot(); return; }
    if (s.stage === 'meet') { P.ball.rest(...BALL_ROAD[0]); return; }
    P.then('tangtuan', '湖那边怎么这么黑……灯塔没有亮。', 2.8); P.then('hanhan', '先把提灯点亮再走。营火旁边有空瓶子和网。', 3); P.then('paipai', '那边一闪一闪的……是萤火虫！', 2.6);
  }
  /** 开场机位：前面是火堆和伙伴，远处是黑着的灯塔。一走动、一转镜头就还回去 */
  private intro: [number, number, number] | null | undefined;
  private open() {
    const P = this.P, c = P.cam, p = P.local(); if (this.intro === null || !c) return; if (this.intro === undefined) { P.direct(...OPEN); this.intro = [p.x, p.z, c.yaw]; return; }
    if (P.s.kit || Math.hypot(p.x - this.intro[0], p.z - this.intro[1]) > .5 || Math.abs(c.yaw - this.intro[2]) > .12) { this.intro = null; return; } P.direct(...OPEN);
  }
  update() {
    const P = this.P, s = P.s, B = P.ball; if (s.stage === 'lantern') this.open(); if (s.stage !== 'meet') { if (P.local().z < 29.2) P.then('hanhan', '前面太黑了，先把提灯点亮再走。', 2.4, 'too_dark'); return; }
    // 球一段一段往坡下滚，停下来等人跟上
    if (s.note && !B.busy && !this.met) { const last = this.leg >= BALL_ROAD.length - 1, p = P.local(); if (!last && Math.hypot(p.x - B.pos.x, p.z - B.pos.z) < 4.2) { this.leg++; B.roll(...BALL_ROAD[this.leg]); P.progress(); } }
    if (!this.met && s.note && P.dist(OUDI) < 4) {
      this.met = true; B.foot(); P.setSquad([...P.g.squad, 'oudi'], P.g.active); P.progress();
      P.now('oudi', '你们真的来了！我把求救的纸条贴在球上踢出去的。', 3); P.then('oudi', '甲寻和甲溯被困在湖心小岛上，叶子路沉下去了！', 3); P.then('hanhan', '别急。那边有一台水泵，压水能不能让叶子浮起来？', 3); P.then('tangtuan', '泵的盖子卡在上面，我够不着……', 2.4); P.then('oudi', '看我的！', 1.4);
    }
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active;
    if (s.stage === 'lantern') {
      if (!s.kit && P.dist(KIT) < 1.7) { s.kit = true; this.kit.visible = false; P.sfx('pick'); P.now(w, '瓶子和网都有了，去捉萤火虫！', 2.2); P.save(); P.progress(); return true; }
      for (let i = 0; i < 3; i++) if (!s.flies.includes(i) && P.dist(FIREFLIES[i]) < 1.9) {
        if (!s.kit) { P.now(w, '用手捉不住……营火旁边有网和瓶子。', 2.2); P.err(); return true; }
        s.flies.push(i); this.flies[i].visible = false; P.progress(); const n = s.flies.length; P.sfx('fly', { n }); if (n === 3) P.sfx('lantern');
        P.now('paipai', n < 3 ? ['轻一点……进来了！灯亮一点了。', '又来了一群，它们喜欢这个瓶子。'][n - 1] : '好亮！等天亮了，我们就放它们回家。', 2.6);
        if (n === 3) { P.sh.gates.dark.setOpen(true); P.goto('meet'); P.then('tangtuan', '咦，什么东西滚过来了？', 2); P.ball.rest(4, 22); P.ball.roll(...BALL_ROAD[0]); } else P.save();
        return true;
      }
      return false;
    }
    if (!s.note && P.dist([P.ball.pos.x, P.ball.pos.z]) < 1.9 && !P.ball.busy) {
      s.note = true; P.sfx('paper'); P.save(); P.progress(); P.now('hanhan', '球上贴着纸条：「救命！往湖边走。——欧弟」', 3.2); P.then('tangtuan', '球自己顺着坡滚下去了，快跟上！', 2.2); return true;
    }
    if (this.met && P.dist(PUMP) < 2.6) { P.now(w, w === 'oudi' ? '走远一点，我按 Q 一脚就能踢到盖子！' : '盖子太高了，够不着……欧弟踢球准不准？', 2.4); P.err(); return true; }
    return false;
  }
  q() {
    const P = this.P; if (P.g.active !== 'oudi' || !this.met || this.kicked) return false;
    const d = P.dist(PUMP); if (d > 13) { P.now('oudi', '太远了，走近一点再踢。', 1.8); return true; } if (d < 1.8) { P.now('oudi', '太近了，往后退两步。', 1.8); return true; }
    this.kicked = true; P.g.leader.faceTo(P.W(...PUMP)); P.now('oudi', '走你！', 1.2);
    P.ball.kick(new V(PUMP[0], PUMP_LID_Y, PUMP[1] + 0.4), 0.7, 1.2, () => { P.sfx('clang', { at: PUMP }); this.lidT = 0.01; P.ball.kick(new V(PUMP[0] + 3, 0.17, PUMP[1] + 4), 0.6, 0.8, () => P.ball.foot()); P.now('tangtuan', '打中了！盖子掉下来了！', 2.2); P.goto('leaf'); P.leaves.begin(); });
    return true;
  }
  anim(dt: number, t: number) {
    this.flies.forEach((g, i) => { if (!g.visible) return; g.children.forEach((m) => { const k = m.userData.k as number; m.position.set(Math.sin(t * 0.9 + k * 2.1 + i) * 0.7, Math.sin(t * 1.4 + k * 1.3) * 0.45, Math.cos(t * 0.7 + k * 1.7 + i) * 0.7); m.scale.setScalar(0.6 + Math.abs(Math.sin(t * 2 + k)) * 0.9); }); });
    if (this.lidT > 0 && this.lid.visible) { this.lidT += dt; this.lid.position.y -= dt * (2 + this.lidT * 8); this.lid.position.z += dt * 1.5; this.lid.rotation.x += dt * 5; if (this.lid.position.y < -1) this.lid.visible = false; }
    const n = this.P.s.flies.length, L = this.P.night.lantern; L.distance = 6 + n * 1.6; L.intensity = (5 + n * 2.2) * (0.96 + Math.sin(t * 6) * 0.04);
  }
  step(): Step { const s = this.P.s; if (s.stage === 'lantern') return s.kit ? 'flies' : 'kit'; return !s.note ? 'note' : this.met ? 'lid' : 'follow'; }
  target(st: Step): XZ | null { const s = this.P.s; return st === 'kit' ? KIT : st === 'flies' ? FIREFLIES.find((_, i) => !s.flies.includes(i)) ?? null : st === 'note' ? [this.P.ball.pos.x, this.P.ball.pos.z] : st === 'follow' ? OUDI : PUMP; }
  task(st: Step): Task {
    const P = this.P, d = P.dist(PUMP);
    return ({ kit: { title: '捉萤火虫，点亮提灯', tip: '去营火旁拿瓶子和网，按 [E]' }, flies: { title: '捉萤火虫，点亮提灯', tip: '找一闪一闪的光点，按 [E]', n: [P.s.flies.length, 3, '萤火虫'] }, note: { title: '这是谁的球？', tip: '走到足球旁边，按 [E]' }, follow: { title: '跟着球走', tip: '球往湖边滚了，快跟上！' },
      lid: { title: '打开水泵的盖子', tip: P.next('oudi', d > 13 ? '先走近水泵' : d < 1.8 ? '往后退两步' : '对着水泵，按 [Q] 踢球') } } as Partial<Record<Step, Task>>)[st] ?? { title: '点亮提灯' };
  }
  keys(k: [string, string][]) {
    const P = this.P, s = P.s; if (P.g.active === 'oudi' && this.met) k.push(['Q', '踢球']);
    if (s.stage === 'lantern') { if (!s.kit ? P.dist(KIT) < 1.7 : FIREFLIES.some((f, i) => !s.flies.includes(i) && P.dist(f) < 1.9)) k.push(['E', s.kit ? '捉萤火虫' : '拿瓶子和网']); }
    else if (!s.note && P.dist([P.ball.pos.x, P.ball.pos.z]) < 1.9 && !P.ball.busy) k.push(['E', '看纸条']); else if (this.met && P.dist(PUMP) < 2.6) k.push(['E', '看看水泵']);
  }
}
