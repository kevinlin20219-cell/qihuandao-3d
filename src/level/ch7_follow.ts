// 第七章的跟随：伙伴自己走过来，不瞬移、不叠在一起。平台、桥、小岛之间靠口子（LINKS）相连；大树干和大圆坑要绕着走。
import * as THREE from 'three';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import type { Ch7Play } from './chapter7_play';
import { LINKS, roomsAt, ROUNDS, type RoomId, type XZ } from './ch7_layout';

interface Mem { stuck: number; side: number; sideT: number; lost: number }
export class Follow {
  private mem = new Map<CharId, Mem>(); private crumbs: THREE.Vector3[] = []; private lead: CharId | null = null; private was = new Map<Actor, THREE.Vector3>();
  constructor(private P: Ch7Play) {}
  private open(r: RoomId) { return r.startsWith('b_') ? this.P.sh.isOpen(r.slice(2) as never) : true; }
  /** 直走会撞上大树干或圆坑时，先朝旁边绕 */
  private bend(a: THREE.Vector3, b: THREE.Vector3, room: RoomId): THREE.Vector3 {
    const o = ROUNDS.find((q) => q.room === room); if (!o) return b; const [cx, cz] = o.c, dx = b.x - a.x, dz = b.z - a.z, L2 = dx * dx + dz * dz; if (L2 < 1e-4) return b; const u = Math.max(0, Math.min(1, ((cx - a.x) * dx + (cz - a.z) * dz) / L2)), d = Math.hypot(a.x + dx * u - cx, a.z + dz * u - cz); if (d >= o.r - 0.05) return b;
    const pa = Math.atan2(a.x - cx, a.z - cz), pb = Math.atan2(b.x - cx, b.z - cz), t = Math.atan2(Math.sin(pb - pa), Math.cos(pb - pa)), s = pa + Math.sign(t || 1) * Math.min(0.6, Math.abs(t)), R = o.r + 0.45; return new THREE.Vector3(cx + Math.sin(s) * R, b.y, cz + Math.cos(s) * R);
  }
  /** 从 a 走到 b，眼下该朝哪里走；路还没通就返回 null（原地等） */
  via(a: THREE.Vector3, b: THREE.Vector3): { p: THREE.Vector3; same: boolean } | null {
    const A = roomsAt(a.x, a.z), B = roomsAt(b.x, b.z); if (!A.length || !B.length) return null; const both = A.find((r) => B.includes(r)); if (both) { const p = this.bend(a, b, both); return { p: p === b ? b.clone() : p, same: p === b }; }
    const from = new Map<RoomId, { prev: RoomId; k: number } | null>(A.map((r) => [r, null])), Q = [...A]; let hit: RoomId | null = null;
    while (Q.length && !hit) { const r = Q.shift()!; for (let k = 0; k < LINKS.length; k++) { const l = LINKS[k], o = l.a === r ? l.b : l.b === r ? l.a : null; if (!o || from.has(o) || !this.open(o)) continue; from.set(o, { prev: r, k }); if (B.includes(o)) { hit = o; break; } Q.push(o); } }
    if (!hit) return null; const path: number[] = []; let room: RoomId = hit, st = from.get(hit); while (st) { path.unshift(st.k); room = st.prev; st = from.get(st.prev); }
    for (const k of path) { const p = LINKS[k].at; if (Math.hypot(a.x - p[0], a.z - p[1]) > 0.9) return { p: this.bend(a, new THREE.Vector3(p[0], b.y, p[1]), room), same: false }; } return { p: b.clone(), same: false };
  }
  update(dt: number) {
    const P = this.P, g = P.g, L = g.leader, lp = P.local(L); if (this.lead !== g.active) { this.lead = g.active; this.crumbs = []; }
    const last = this.crumbs[this.crumbs.length - 1]; if (!last || last.distanceTo(lp) > 0.35) { this.crumbs.push(lp.clone()); if (this.crumbs.length > 90) this.crumbs.shift(); }
    const all = Object.values(g.actors); let n = 0;
    for (const a of g.followers()) {
      const id = a.def.id, p = P.local(a), m = this.mem.get(id) ?? { stuck: 0, side: 1, sideT: 0, lost: 0 }, wish = new THREE.Vector3(); this.mem.set(id, m); let speed = 0; if (P.isFlying(id)) continue;
      if (a.goal) { this.toGoal(a, p, m, wish, dt); speed = wish.lengthSq() ? (p.distanceTo(new THREE.Vector3(a.goal.x - P.O.x, p.y, a.goal.z - P.O.z)) > 5 ? a.def.run : a.def.walk) : 0; }
      else if (!P.waits(id)) {
        const i = n++, far = p.distanceTo(lp), keep = 1.3 + i * 0.6; let to: THREE.Vector3 | null = null, cut = false;
        if (far > keep) { const v = this.via(p, lp); if (v) { to = v.p; if (v.same) { let acc = 0; for (let k = this.crumbs.length - 1; k > 0 && acc < 1 + i * 0.6; k--) { acc += this.crumbs[k].distanceTo(this.crumbs[k - 1]); if (acc < far) to = this.crumbs[k - 1]; } } } else cut = true; }
        if (to) { const d = to.clone().sub(p); d.y = 0; if (d.length() > 0.2) { wish.copy(d.normalize()); speed = far > 3.4 + i * 0.6 ? a.def.run : a.def.walk; } }
        const v = Math.hypot(a.vel.x, a.vel.z), real = this.moved(a); if (speed && real < 0.25 * v + 0.05) m.stuck += dt; else m.stuck = Math.max(0, m.stuck - dt * 2);
        if (m.stuck > 0.5) { m.stuck = 0; m.sideT = 0.7; m.side = -m.side; } if (m.sideT > 0 && speed) { m.sideT -= dt; wish.set(wish.x * 0.35 - wish.z * m.side, 0, wish.z * 0.35 + wish.x * m.side).normalize(); }
        if (far > 7 && speed && !cut) m.lost += dt; else m.lost = 0; if (m.lost > 14) { m.lost = 0; const s = this.free(lp, all, a); if (s) P.place(id, s, a.yaw); }
      }
      wish.multiplyScalar(speed);
      if (!a.goal) for (const o of all) { if (o === a || P.isFlying(o.def.id) || !o.root.visible) continue; const q = P.local(o), dx = p.x - q.x, dz = p.z - q.z, d = Math.hypot(dx, dz); if (d < 0.62) { const k = (0.62 - d) * 3.2, u = d > 0.02 ? 1 / d : 0; wish.x += u ? dx * u * k : Math.cos(n * 2.1) * k; wish.z += u ? dz * u * k : Math.sin(n * 2.1) * k; } }
      a.pose = a.holding ? 'hold' : 'idle'; a.move(dt, wish, false);
    }
  }
  /** 朝自己的目标走一步；到了就站住。太久走不到就直接站过去（正常不会发生） */
  toGoal(a: Actor, p: THREE.Vector3, m: Mem | null, wish: THREE.Vector3, dt: number) {
    const P = this.P, id = a.def.id; m ??= this.mem.get(id) ?? { stuck: 0, side: 1, sideT: 0, lost: 0 }; this.mem.set(id, m); const g = new THREE.Vector3(a.goal!.x - P.O.x, 0, a.goal!.z - P.O.z), left = Math.hypot(g.x - p.x, g.z - p.z);
    if (left <= 0.25) { a.holding = true; m.lost = 0; return; } const v = this.via(p, g), d = (v ? v.p : g).clone().sub(p); d.y = 0; if (d.lengthSq() > 1e-4) { wish.copy(d.normalize()); this.detour(a, wish, dt); } m.lost += dt; if (m.lost > 16) { m.lost = 0; a.teleport(a.goal!.clone(), a.yaw); }
  }
  /** 被别人挡住就往旁边绕一下 */
  detour(a: Actor, dir: THREE.Vector3, dt: number) {
    const id = a.def.id, m = this.mem.get(id) ?? { stuck: 0, side: 1, sideT: 0, lost: 0 }; this.mem.set(id, m); if (this.moved(a) < 0.8) m.stuck += dt; else m.stuck = Math.max(0, m.stuck - dt * 2);
    if (m.stuck > 0.25) { m.stuck = 0; m.sideT = 0.6; m.side = -m.side; } if (m.sideT > 0) { m.sideT -= dt; dir.set(dir.x * 0.3 - dir.z * m.side, 0, dir.z * 0.3 + dir.x * m.side).normalize(); } return dir;
  }
  private moved(a: Actor) { const p = a.pos, w = this.was.get(a); this.was.set(a, p); return w ? Math.hypot(p.x - w.x, p.z - w.z) * 60 : 9; }
  private free(lp: THREE.Vector3, all: Actor[], me: Actor): XZ | null {
    const room = roomsAt(lp.x, lp.z, 0); if (!room.length) return null; let best: XZ | null = null, bd = 0.5;
    for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2, x = lp.x + Math.cos(a) * 1.4, z = lp.z + Math.sin(a) * 1.4; if (!room.some((r) => roomsAt(x, z, 0).includes(r))) continue; const d = Math.min(...all.filter((o) => o !== me).map((o) => { const q = this.P.local(o); return Math.hypot(q.x - x, q.z - z); })); if (d > bd) { bd = d; best = [x, z]; } } return best;
  }
}
