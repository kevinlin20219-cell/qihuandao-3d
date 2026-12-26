// Y9：小岛二。一只特别大的鼓肚兽停不下来地拍肚皮，盖住了琴声。涵涵教大家：按住鼓面，声音就停（实验二）→ 最胆小的派派走过去，把手轻轻按在它肚皮上。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Task } from '../ui2/ui2';
import type { Ch5Play } from './chapter5_play';
import { BIG, HUG, TABLE2, type XZ } from './ch5_layout';
import type { Part, Step } from './ch5_state';
import { Beast } from './ch5_beast';
import { petalGeo } from './ch5_petals';
import { skinTest } from './ch5_tests';

export class DrumIsle implements Part {
  stages: Part['stages'] = ['drum']; big: Beast; drum = new THREE.Group(); private skin: THREE.Mesh; private petals: THREE.Mesh[] = []; private hold = 0; private solid: RAPIER.Collider | null = null; private hop = 0; private hopK = 0;
  constructor(private P: Ch5Play) {
    this.big = new Beast(P, BIG, 1.9, -1.02); this.big.hears = false; P.beasts.push(this.big);
    P.root.add(this.drum); P.mesh(new THREE.CylinderGeometry(0.42, 0.36, 0.5, 18), P.std(0xb5493a), 0, 0.55, 0, this.drum); this.skin = P.mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.04, 18), P.std(0xf3e3c0), 0, 0.82, 0, this.drum); for (let i = 0; i < 3; i++) { const a = i * 2.1; P.box(Math.cos(a) * 0.3, 0.16, Math.sin(a) * 0.3, 0.07, 0.34, 0.07, 0x6b4a34, 0, this.drum); }
    P.merge(this.drum, this.skin);
    const pg = petalGeo(0.042); pg.name = 'tiny5'; for (let i = 0; i < 9; i++) { const a = i * 0.698 + 0.2, q = 0.265 + 0.045 * (i % 2), m = P.mesh(pg, P.glow(0xe2608a), Math.cos(a) * q, 0.85, Math.sin(a) * q, this.drum); m.rotation.y = i * 2.4; this.petals.push(m); } /* 实验用的散花瓣：撒在鼓面印的那朵花外面一圈，不和它叠在一起 */
  }
  restore() { const P = this.P, s = P.s; this.big.put(BIG, s.calm ? 'calm' : s.stage === 'drum' ? 'thump' : 'sleep'); this.big.hears = false; P.harp.covered = s.stage === 'drum' && !s.calm; P.uncol(this.solid); this.solid = P.past('path3') ? null : P.col(BIG[0], 0.8, BIG[1], 1.5, 1.6, 1.5, 0.55); this.drum.position.set(TABLE2[0], 0, TABLE2[1]); }
  /** 敲一下小鼓：花瓣跳多高 */
  private tap(i: number) { const P = this.P; this.hop = i === 2 ? 0.18 : 0.6; this.hopK = [0.12, 0.42, 0.3][i]; if (i === 2) { P.snd.drum({ at: TABLE2 }, false); setTimeout(() => P.snd.mute({ at: TABLE2 }), 150); } else P.snd.drum({ at: TABLE2, vol: i ? 1.2 : 0.35 }, false); P.fx.ring(TABLE2[0], TABLE2[1], 1, { k: [0.5, 1.2, 0.3][i], y: 0.9 }); }
  update(dt: number) {
    const P = this.P, s = P.s; if (!s.skin.done || s.calm || P.busy) return; const on = P.g.active === 'paipai' && P.dist(HUG) < 1.5 && P.g.input.down('KeyE');
    this.hold = Math.max(0, this.hold + (on ? dt : -dt * 0.8)); if (this.hold > 0) P.bar(on ? '轻轻按住它的肚皮' : '按住，别松手', this.hold / 3, 'paipai', 'E', !on); else if (!P.quietBar) P.bar(null);
    if (on) P.g.leader.faceTo(P.W(BIG[0], BIG[1])); if (this.hold >= 3) this.quiet();
  }
  private quiet() {
    const P = this.P, s = P.s; this.hold = 0; P.bar(null); s.calm = true; this.big.mode = 'calm'; P.harp.covered = false; P.snd.mute({ at: BIG }); P.g.ui.clearLines(); P.save(); P.progress(); P.shot([-9.8, 1.9, -44.9], [-9, 1.6, -45.4], [-5.3, 0.9, -47.6], 5.2);
    P.now(null, '（咚咚声越来越小……停了。）', 2.2); P.play([[2.2, () => { P.snd.yawn({ at: BIG }); P.now(null, '（它打了一个大哈欠，靠着派派睡着了。）', 2.4); }], [4.9, () => { P.goto('path3'); P.now('paipai', '它不是要吵我们，是停不下来。', 2.6); P.talk([['paipai', '别叫它噪音兽了，叫「鼓肚兽」吧。', 2.8], ['hanhan', '派派，你刚才好勇敢。', 2], ['oudi', 'Listen！琴声又听得见了！', 2]]); }]]);
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active; if (P.harp.resume()) return true;
    if (P.dist(TABLE2) < 1.9 && !s.skin.done) { P.now('hanhan', '敲一下，再用手一按。鼓手都会这一招。', 2.6); skinTest(P, (i) => this.tap(i), () => { P.snd.good(); P.now('hanhan', '鼓面不动，就没有声音了！', 2.2); P.talk([['oudi', '它的肚皮……不就是一面鼓吗？', 2.4], ['paipai', '……我去试试。', 1.8]]); }); return true; }
    if (P.dist(HUG) < 1.9) { if (!s.skin.done) { P.now(w, '它自己也停不下来。先看看那面小鼓吧。', 2.6); P.err(); } else if (w !== 'paipai') { P.now(w, w === 'hanhan' ? '派派说她想试试，让她来。' : '派派的手最轻，让她来吧。', 2.2); P.err(); } return true; } return false;
  }
  /** 别的阶段里，走到它旁边按 E */
  free() { const P = this.P; if (!P.s.calm || P.past('path3') || P.dist(BIG) > 2) return false; P.now(P.g.active, '嘘……它 sleeping 了。', 1.8); return true; }
  freeKeys(_k: [string, string][]) { /* 睡着的鼓肚兽只是看看，不写进按键条 */ }
  anim(dt: number) { this.hop = Math.max(0, this.hop - dt); const u = this.hop > 0 ? Math.abs(Math.sin(this.hop * 16)) * this.hopK : 0; this.petals.forEach((p, i) => { p.position.y = 0.85 + u * (0.6 + (i % 4) * 0.15); }); this.skin.position.y = 0.82 + Math.sin(this.hop * 60) * 0.012 * Math.min(1, this.hop * 5); }
  step(): Step { const s = this.P.s; return s.calm ? 'watch' : s.skin.done ? 'hug' : 'skin'; }
  target(st: Step): XZ | null { return st === 'hug' ? HUG : TABLE2; }
  task(st: Step): Task { const P = this.P; return st === 'skin' ? { title: '怎么让鼓声停下来', tip: P.dist(TABLE2) < 1.9 ? '按 [E] 试试小鼓' : '走到小鼓旁边' } : { title: '让它安静下来', tip: P.next('paipai', P.dist(HUG) < 1.5 ? '按住 [E]，轻轻按它的肚皮' : '走到它面前') }; }
  keys(k: [string, string][]) { const P = this.P, s = P.s; if (!s.skin.done && P.dist(TABLE2) < 1.9) k.push(['E', '试小鼓']); if (s.skin.done && !s.calm && P.g.active === 'paipai' && P.dist(HUG) < 1.5) k.push(['E', '按住肚皮']); }
}
