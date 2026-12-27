// 第六章的跟随：伙伴自己走过来，不瞬移、不叠在一起。地方和地方之间靠口子（LINKS）相连：不在同一块时，先找出要经过哪几个口子，一个个走过去。
import * as THREE from 'three';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import type { Ch6Play } from './chapter6_play';
import { FOX_HOLE, LINKS, LOCK_HOLE, roomsAt, type RoomId, type XZ } from './ch6_layout';

interface Mem { stuck: number; side: number; sideT: number; lost: number }
/** 两个矮洞都只有一个口：进出都先走到洞口正前方 */
const holeOf = (x: number, z: number) => [FOX_HOLE, LOCK_HOLE].find((h) => x > h[0] && x < h[1] && z > h[2] - 0.3 && z < h[3] + 0.15);
const inside = (r: RoomId, x: number, z: number) => roomsAt(x, z, 0).includes(r);

export class Follow {
  private mem = new Map<CharId, Mem>(); private crumbs: THREE.Vector3[] = []; private lead: CharId | null = null; private was = new Map<Actor, THREE.Vector3>();
  constructor(private P: Ch6Play) {}
  /** 这块地方伙伴现在进不进得去：风口广场要等风停，门要开 */
  private open(r: RoomId) { const P = this.P, S = P.sh; return r === 'court' ? P.calm() : r === 'ramp1' ? S.isOpen('wheel1') : r === 'ramp2' ? S.isOpen('wheel2') : r === 'terrace' ? S.isOpen('court') || P.past('court') : r === 'bridge' ? S.isOpen('bridge') : r === 'pool' ? S.isOpen('door') : true; }
  /** 从 a 走到 b，眼下该朝哪里走；路还没通就返回 null（原地等） */
  via(a: THREE.Vector3, b: THREE.Vector3): { p: THREE.Vector3; same: boolean } | null {
    const A = roomsAt(a.x, a.z), B = roomsAt(b.x, b.z); if (!A.length || !B.length) return null; if (A.some((r) => B.includes(r))) { const ha = holeOf(a.x, a.z), hb = holeOf(b.x, b.z), h = hb ?? ha; if (h && ha !== hb) { const cx = (h[0] + h[1]) / 2, m = new THREE.Vector3(cx, b.y, h[3] + 0.8); if (ha || Math.abs(a.x - cx) > 0.4 || a.z < h[3]) return { p: m, same: false }; } return { p: b.clone(), same: true }; }
    const from = new Map<RoomId, { prev: RoomId; k: number } | null>(A.map((r) => [r, null])), Q = [...A]; let hit: RoomId | null = null;
    while (Q.length && !hit) { const r = Q.shift()!; for (let k = 0; k < LINKS.length; k++) { const l = LINKS[k], o = l.a === r ? l.b : l.b === r ? l.a : null; if (!o || from.has(o) || !this.open(o)) continue; from.set(o, { prev: r, k }); if (B.includes(o)) { hit = o; break; } Q.push(o); } }
    if (!hit) return null; let next = hit, st = from.get(hit)!; while (from.get(st.prev)) { next = st.prev; st = from.get(st.prev)!; }
    const { p, q } = LINKS[st.k], mx = (a.x + b.x) / 2, mz = (a.z + b.z) / 2, lx = q[0] - p[0], lz = q[1] - p[1], L2 = lx * lx + lz * lz, u = L2 ? Math.max(0, Math.min(1, ((mx - p[0]) * lx + (mz - p[1]) * lz) / L2)) : 0, g = new THREE.Vector3(p[0] + lx * u, b.y, p[1] + lz * u);
    if (Math.hypot(a.x - g.x, a.z - g.z) > 0.55 && !inside(next, a.x, a.z)) return { p: g, same: false };
    const mid = this.center(next, g); return { p: mid, same: false };
  }
  private center(r: RoomId, g: THREE.Vector3) { const o = new THREE.Vector3(); let n = 0; for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2, x = g.x + Math.cos(a) * 1.2, z = g.z + Math.sin(a) * 1.2; if (inside(r, x, z)) { o.x += x; o.z += z; n++; } } return n ? o.multiplyScalar(1 / n).setY(g.y) : g; }
  update(dt: number) {
    const P = this.P, g = P.g, L = g.leader, lp = P.local(L); if (this.lead !== g.active) { this.lead = g.active; this.crumbs = []; }
    const last = this.crumbs[this.crumbs.length - 1]; if (!last || last.distanceTo(lp) > 0.35) { this.crumbs.push(lp.clone()); if (this.crumbs.length > 90) this.crumbs.shift(); }
    const all = Object.values(g.actors); let n = 0;
    for (const a of g.followers()) {
      const id = a.def.id, p = P.local(a), m = this.mem.get(id) ?? { stuck: 0, side: 1, sideT: 0, lost: 0 }, wish = new THREE.Vector3(); this.mem.set(id, m); let speed = 0; const wait = P.waits(id);
      if (P.isFlying(id)) continue;
      if (a.goal) { const lg = new THREE.Vector3(a.goal.x - P.O.x, 0, a.goal.z - P.O.z), v = this.via(p, lg), to = v ? v.p : lg, d = to.clone().sub(p); d.y = 0; if (Math.hypot(lg.x - p.x, lg.z - p.z) > 0.25) { if (d.lengthSq() > 1e-4) wish.copy(d.normalize()); speed = Math.hypot(lg.x - p.x, lg.z - p.z) > 5 ? a.def.run : a.def.walk; if (speed && wish.lengthSq()) this.detour(a, wish, dt); m.lost += dt; if (m.lost > 16) { m.lost = 0; a.teleport(a.goal.clone(), a.yaw); } } else { a.holding = true; m.lost = 0; } }
      else if (!wait) {
        const i = n++, far = p.distanceTo(lp), keep = 1.3 + i * 0.6; let to: THREE.Vector3 | null = null, cut = false;
        if (far > keep) { const v = this.via(p, lp); if (v) { to = v.p; if (v.same) { let acc = 0; for (let k = this.crumbs.length - 1; k > 0 && acc < 1 + i * 0.6; k--) { acc += this.crumbs[k].distanceTo(this.crumbs[k - 1]); if (acc < far) to = this.crumbs[k - 1]; } } } else cut = true; }
        if (to) { const d = to.clone().sub(p); d.y = 0; if (d.length() > 0.2) { wish.copy(d.normalize()); speed = far > 3.4 + i * 0.6 ? a.def.run : a.def.walk; } }
        const v = Math.hypot(a.vel.x, a.vel.z), real = this.moved(a); if (speed && real < 0.25 * v + 0.05) m.stuck += dt; else m.stuck = Math.max(0, m.stuck - dt * 2);
        if (m.stuck > 0.5) { m.stuck = 0; m.sideT = 0.7; m.side = -m.side; } if (m.sideT > 0 && speed) { m.sideT -= dt; wish.set(wish.x * 0.35 - wish.z * m.side, 0, wish.z * 0.35 + wish.x * m.side).normalize(); }
        // 很久都走不过来（正常不会发生）：放到主角身边的空位。路没通是正常的等待，不算
        if (far > 7 && speed && !cut) m.lost += dt; else m.lost = 0; if (m.lost > 14) { m.lost = 0; const s = this.free(lp, all, a); if (s) P.place(id, s, a.yaw); }
      }
      wish.multiplyScalar(speed);
      if (!a.goal) for (const o of all) { if (o === a || P.isFlying(o.def.id) || !o.root.visible) continue; const q = P.local(o), dx = p.x - q.x, dz = p.z - q.z, d = Math.hypot(dx, dz); if (d < 0.62) { const k = (0.62 - d) * 3.2, u = d > 0.02 ? 1 / d : 0; wish.x += u ? dx * u * k : Math.cos(n * 2.1) * k; wish.z += u ? dz * u * k : Math.sin(n * 2.1) * k; } }
      this.dry(p, wish); a.pose = a.holding ? 'hold' : 'idle'; a.move(dt, wish, false);
    }
  }
  /** 不往水里走：再走一小步就出了岸，就换个方向；都不行就站住 */
  private dry(p: THREE.Vector3, w: THREE.Vector3) {
    const v = Math.hypot(w.x, w.z); if (v < 0.05 || !roomsAt(p.x, p.z, 0).length) return; const x = w.x / v, z = w.z / v, L = 0.34, ok = (a: number, b: number) => roomsAt(p.x + a * L, p.z + b * L, 0).some((r) => this.open(r)); if (ok(x, z)) return;
    for (const a of [0.7, -0.7, 1.3, -1.3, 2, -2]) { const c = Math.cos(a), s = Math.sin(a), nx = x * c - z * s, nz = x * s + z * c; if (ok(nx, nz)) { w.set(nx * v, 0, nz * v); return; } } w.set(0, 0, 0);
  }
  /** 另外四个人自己走路时，被别人挡住就往旁边绕一下 */
  detour(a: Actor, dir: THREE.Vector3, dt: number) {
    const id = a.def.id, m = this.mem.get(id) ?? { stuck: 0, side: 1, sideT: 0, lost: 0 }; this.mem.set(id, m); if (this.moved(a) < 0.8) m.stuck += dt; else m.stuck = Math.max(0, m.stuck - dt * 2);
    if (m.stuck > 0.25) { m.stuck = 0; m.sideT = 0.6; m.side = -m.side; } if (m.sideT > 0) { m.sideT -= dt; dir.set(dir.x * 0.3 - dir.z * m.side, 0, dir.z * 0.3 + dir.x * m.side).normalize(); } return dir;
  }
  private moved(a: Actor) { const p = a.pos, w = this.was.get(a); this.was.set(a, p); return w ? Math.hypot(p.x - w.x, p.z - w.z) * 60 : 9; }
  private free(lp: THREE.Vector3, all: Actor[], me: Actor): XZ | null {
    const room = roomsAt(lp.x, lp.z, 0); if (!room.length) return null; let best: XZ | null = null, bd = 0.5;
    for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2, x = lp.x + Math.cos(a) * 1.4, z = lp.z + Math.sin(a) * 1.4; if (!room.some((r) => inside(r, x, z))) continue; const d = Math.min(...all.filter((o) => o !== me).map((o) => { const q = this.P.local(o); return Math.hypot(q.x - x, q.z - z); })); if (d > bd) { bd = d; best = [x, z]; } } return best;
  }
}
