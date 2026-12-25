// 第四章的跟随：伙伴自己走过来，不瞬移到主角身上，也不叠在一起。
// 温室分成几块长方形，块和块之间只有一个口子（门、楼梯、桥头）；不在同一块时先走到口子，在同一块时沿着主角走过的路跟。
import * as THREE from 'three';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import type { Ch4Play } from './chapter4_play';
import { STAIRS, UP_Y, WALK, type Rect, type XZ } from './ch4_layout';

const R = (id: string) => WALK.find((w) => w.id === id)!.xz;
/** 三条互相走不通的路线；at = 和下一块之间的口子 */
const CHAINS: { up: boolean; rooms: Rect[]; at: XZ[] }[] = [
  { up: false, rooms: [R('A_yard'), R('hall'), STAIRS, R('landing')], at: [[0, 36], [-5, 28], [-11, 28]] },
  { up: true, rooms: [R('landing'), R('west_bridge'), R('north_deck'), R('exit_road')], at: [[-15.5, 18], [-15.5, -12], [8, -18]] },
  { up: false, rooms: [R('garden'), R('seed_room')], at: [[14, 2]] },
];
const inR = (r: Rect, x: number, z: number, m = 0.3) => x > r[0] - m && x < r[1] + m && z > r[2] - m && z < r[3] + m;
interface Mem { stuck: number; side: number; sideT: number; lost: number }

export class Follow {
  private mem = new Map<CharId, Mem>(); private crumbs: THREE.Vector3[] = []; private lead: CharId | null = null;
  constructor(private P: Ch4Play) {}
  /** 从 a 走到 b，眼下该朝哪里走：同一块直接走，不同块先走到口子再过去一点 */
  private via(a: THREE.Vector3, b: THREE.Vector3): { p: THREE.Vector3; same: boolean } | null {
    for (const c of CHAINS) {
      const pick = (p: THREE.Vector3) => { const L = c.rooms.map((r, i) => (inR(r, p.x, p.z) ? i : -1)).filter((i) => i >= 0); return L.length && (!c.up || p.y > UP_Y - 1) ? L : null; }, A = pick(a), B = pick(b); if (!A || !B) continue;
      if (A.some((i) => B.includes(i))) return { p: b.clone(), same: true };
      const i = A[A.length - 1], j = B[0], d = j > i ? 1 : -1, from = d > 0 ? i : A[0], g = c.at[d > 0 ? from : from - 1], n = c.rooms[from + d], q = new THREE.Vector3(g[0], b.y, g[1]), mid = new THREE.Vector3(Math.max(n[0] + 0.5, Math.min(n[1] - 0.5, g[0])), b.y, Math.max(n[2] + 0.5, Math.min(n[3] - 0.5, g[1])));
      return { p: Math.hypot(a.x - q.x, a.z - q.z) < 0.7 || Math.abs(a.x - q.x) < 0.45 || Math.abs(a.z - q.z) < 0.45 ? mid : q, same: false };
    }
    return null;
  }
  update(dt: number) {
    const P = this.P, g = P.g, L = g.leader, lp = P.local(L); if (this.lead !== g.active) { this.lead = g.active; this.crumbs = []; }
    const last = this.crumbs[this.crumbs.length - 1]; if (!last || last.distanceTo(lp) > 0.35) { this.crumbs.push(lp.clone()); if (this.crumbs.length > 90) this.crumbs.shift(); }
    const F = g.followers(), all = Object.values(g.actors); let n = 0;
    for (const a of F) {
      const id = a.def.id, p = P.local(a), m = this.mem.get(id) ?? { stuck: 0, side: 1, sideT: 0, lost: 0 }, wish = new THREE.Vector3(); this.mem.set(id, m); let speed = 0;
      if (P.pins.has(id)) { a.move(dt, wish, false); continue; }
      if (a.goal) { const d = a.goal.clone().sub(a.pos); d.y = 0; if (d.length() > 0.25) { wish.copy(d.normalize()); speed = a.def.walk; } else a.holding = true; }
      else {
        const i = n++, far = p.distanceTo(lp), keep = 1.25 + i * 0.55; let to: THREE.Vector3 | null = null;
        if (far > keep) { const v = this.via(p, lp); if (v) { to = v.p; if (v.same) { let acc = 0; for (let k = this.crumbs.length - 1; k > 0 && acc < 1 + i * 0.6; k--) { acc += this.crumbs[k].distanceTo(this.crumbs[k - 1]); if (acc < far) to = this.crumbs[k - 1]; } } } }
        if (to) { const d = to.clone().sub(p); d.y = 0; if (d.length() > 0.2) { wish.copy(d.normalize()); speed = far > 3.4 + i * 0.6 ? a.def.run : a.def.walk; } }
        // 撞上桌子、柱子：往旁边绕一下
        const v = Math.hypot(a.vel.x, a.vel.z), real = this.moved(a); if (speed && real < 0.25 * v + 0.05) m.stuck += dt; else m.stuck = Math.max(0, m.stuck - dt * 2);
        if (m.stuck > 0.5) { m.stuck = 0; m.sideT = 0.7; m.side = -m.side; } if (m.sideT > 0 && speed) { m.sideT -= dt; wish.set(wish.x * 0.35 - wish.z * m.side, 0, wish.z * 0.35 + wish.x * m.side).normalize(); }
        // 很久都走不过来（正常不会发生）：放到主角身边的空位
        if (far > 7 && (speed || !to)) m.lost += dt; else m.lost = 0; if (m.lost > 14) { m.lost = 0; const s = this.free(lp, all, a); if (s) P.place(id, s, a.yaw); }
      }
      wish.multiplyScalar(speed);
      if (!a.goal) for (const o of all) { if (o === a || P.pins.has(o.def.id)) continue; const q = P.local(o), dx = p.x - q.x, dz = p.z - q.z, d = Math.hypot(dx, dz); if (d < 0.62 && Math.abs(p.y - q.y) < 1) { const k = (0.62 - d) * 3.2, u = d > 0.02 ? 1 / d : 0; wish.x += u ? dx * u * k : Math.cos(n * 2.1) * k; wish.z += u ? dz * u * k : Math.sin(n * 2.1) * k; } }
      a.pose = a.holding ? 'hold' : 'idle'; a.move(dt, wish, false);
    }
  }
  private was = new Map<Actor, THREE.Vector3>();
  private moved(a: Actor) { const p = a.pos, w = this.was.get(a); this.was.set(a, p); return w ? Math.hypot(p.x - w.x, p.z - w.z) * 60 : 9; }
  private free(lp: THREE.Vector3, all: Actor[], me: Actor): XZ | null {
    const room = WALK.filter((r) => inR(r.xz, lp.x, lp.z) && Math.abs(r.y - lp.y) < 1.2).map((r) => r.xz); if (!room.length) return null; let best: XZ | null = null, bd = 0.5;
    for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2, x = lp.x + Math.cos(a) * 1.4, z = lp.z + Math.sin(a) * 1.4; if (!room.some((r) => inR(r, x, z, -0.35))) continue; const d = Math.min(...all.filter((o) => o !== me).map((o) => { const q = this.P.local(o); return Math.hypot(q.x - x, q.z - z); })); if (d > bd) { bd = d; best = [x, z]; } } return best;
  }
}
