// 第一章的四处探索：花田、望远镜、鸟窝、松鼠，每处一块岛之碎片。不挡主线，不做也能通关。
// 碎片另外存一份（ch1_spots.ts 的 Keep）：通关会清掉本章存档，碎片不能跟着没了；从头再玩时，拿过的不再出现。
import * as THREE from 'three';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import { phrases } from '../ui2/chapter_ui';
import { pic, type Task } from '../ui2/ui2';
import type { BabyBird, GuideSquirrel, PalBird } from './ch1_animals';
import type { Ch1Extra } from './ch1_extra';
import { dapple, drape, fitHole, hole, nest, nestLimb, scope, shard } from './ch1_props';
import { Scope, SEEN } from './ch1_scope';
import { CHICK, FLOWER, GY, NEST, NEST_AT, SCOPE, SCOPE_AT, type XZ } from './ch1_spots';
import { reach, sit } from './ch3_pose';

type V3 = [number, number, number];
/** 松鼠带路：一站一站，最后钻进大古树背后的树根洞 */
const PATH: V3[] = [[-7.5, GY, -45.3], [-9.4, GY, -44.5], [-9.2, GY, -42.5], [-7.5, GY, -40.7], [-7.2, GY, -38.5]], HOLE: V3 = [-5.95, GY, -38.42], HOLE_AT: XZ = [-6.75, -37.95], TRUNK = new THREE.Vector3(21.35, 1.7, -2.19);
const V = (p: V3) => new THREE.Vector3(...p), ease = (k: number) => k * k * (3 - 2 * k), wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));

export class Ch1Side {
  private shards: { o: THREE.Group; at: THREE.Vector3; pop: number }[]; private sc = new Scope(); private lens = scope(); private bird = new THREE.Group(); private baby: BabyBird | null = null; private bowl = nest(); private limb: THREE.InstancedMesh | null = null; private hole = hole(); private sun = dapple(2.0);
  private sq: GuideSquirrel | null = null; private pal: PalBird | null = null; private scareT = 0; private waitT = 0; private lidK = 0; private closeT = -1; private holeK = 0;
  /** 小小鸟：在地上 → 派派捧着 → 坐在汤团肩上 → 放回窝里 */
  nestSt: 'ground' | 'hand' | 'ride' | 'put' | 'home' = 'ground'; private up = 0; private from = new THREE.Vector3(); private fk = 1; private palHid = 0;
  constructor(public x: Ch1Extra) {
    const R = x.root; this.shards = ([[FLOWER[0], .95, FLOWER[1]], [SCOPE[0] + .62, .95, SCOPE[1] + .62], [NEST[0], NEST[1] + .30, NEST[2]], [HOLE_AT[0] + .30, GY + .85, HOLE_AT[1] - .18]] as V3[]).map((p) => { const o = shard(); R.add(o); return { o, at: V(p), pop: 1 }; });
    this.lens.g.position.set(SCOPE[0], .05, SCOPE[1]); this.lens.g.rotation.y = Math.PI / 2 - .35; R.add(this.lens.g); x.g.ph.cylinder({ x: SCOPE[0], y: .7, z: SCOPE[1] }, .42, 1.4);
    this.bowl.position.set(...NEST); this.bird.position.set(CHICK[0], .06, CHICK[1]); this.hole.position.set(...HOLE); this.hole.rotation.y = Math.atan2(HOLE_AT[0] - HOLE[0], HOLE_AT[1] - HOLE[2]); this.sun.position.set(-6.95, GY + .010, -37.55); this.sun.rotation.y = .6; R.add(this.bowl, this.bird, this.hole, this.sun);
  }
  private get g() { return this.x.g; }
  private get s() { return this.x.s; }
  private act(id: CharId) { return this.g.actors[id]; }
  get open() { return !!this.sc.el; }
  get lock() { return this.open || this.nestSt === 'put' || (this.nestSt === 'ride' && this.up < .9); }
  get noSwitch() { return this.open || this.nestSt === 'ride' || this.nestSt === 'put'; }
  get slow() { return this.nestSt === 'ride' ? .52 : this.nestSt === 'hand' ? .72 : 1; }
  has(k: number) { return this.x.keep.shards.includes(k); }
  /** 石门开了才有这些；桥头那边要过了巨石 */
  private get out() { return this.g.gateOpen; }

  // ---------- 碎片 ----------
  private shown(k: number): boolean { if (this.has(k) || !this.out) return false; const s = this.s; return k === 0 ? true : k === 1 ? s.base : k === 2 ? s.nest === 1 && this.nestSt === 'home' : s.sq === 5 && this.holeK >= 1; }
  private got(k: number) {
    const x = this.x, K = x.keep; if (K.shards.includes(k)) return; { const h = this.shards[k]; h.o.position.copy(h.at); h.o.scale.setScalar(1); this.g.leader.pickUp(h.o); } K.shards.push(k); x.saveKeep(); x.save(); x.sfx('shard'); const n = K.shards.length; this.g.ui.toast(`岛之碎片：找到 ${n} 块，一共 4 块`, 2.8);
    x.then(n % 2 ? 'hanhan' : 'tangtuan', ['是岛之碎片！先收好。', '又一块！和刚才那块能拼上。', '第三块！还缺一个角。', '四块都齐了！拼成一片叶子啦！'][n - 1], 2.6);
  }

  // ---------- 望远镜 ----------
  /** 站在望远镜旁边。旁边木桩上的铁钩更近时，先让他捡铁钩 */
  private atScope() { const x = this.x, p = this.g.leader.pos; return this.out && (x.near(SCOPE_AT, 1.35, .05) || x.near(SCOPE, 1.5, .05)) && !this.g.level.pickups.some((k) => k.visible && !k.taken && Math.hypot(p.x - k.pos.x, p.z - k.pos.z) < Math.min(1.6, Math.hypot(p.x - SCOPE[0], p.z - SCOPE[1]))); }
  private scopeE(): boolean {
    const x = this.x, s = this.s, id = this.g.active; if (!this.atScope()) return false;
    if (s.scope.length >= 3 && !s.base) { if (id !== 'tangtuan') { x.say(id, '石座能推开！可是好重。', 2); x.then('tangtuan', '换我来推。', 1.6); return true; } s.base = true; x.progress(); x.save(); x.sfx('stone'); this.g.leader.playOnce('skill_push_wave'); x.say('tangtuan', this.has(1) ? '推开了，下面空空的。' : '推开了！下面有东西在发光。', 2.4); return true; }
    this.sc.open(s.scope); this.g.ui.clearLines(); this.g.input.releaseLock?.(); x.once('scope', () => x.say('hanhan', '是老望远镜！看看远处有什么。', 2.4)); x.progress(); this.closeT = -1; return true;
  }
  private shut() { this.sc.close(); this.closeT = -1; const s = this.s, x = this.x; if (s.scope.length >= 3 && !s.base) x.say('tangtuan', '咦，石座是松的，能推开。', 2.4); }
  private look(dt: number) {
    const I = this.g.input, d = (a: string, b: string) => (I.down(a) || I.down(b) ? 1 : 0), x = this.x; const n = this.sc.update(dt, d('KeyD', 'ArrowRight') - d('KeyA', 'ArrowLeft'), d('KeyS', 'ArrowDown') - d('KeyW', 'ArrowUp'));
    if (n >= 0) {
      const s = this.s; s.scope.push(n); if (!x.keep.scope.includes(n)) x.keep.scope.push(n); x.saveKeep(); x.save(); x.progress(); x.sfx('found'); const L: [CharId, string][][] = [[['paipai', '河边有两个小人影！'], ['hanhan', '太远了，看不清是谁。']], [['tangtuan', '那边有座灯塔。'], ['paipai', '天都快黑了，它怎么不亮？']], [['hanhan', '有一间玻璃屋，在反光！'], ['tangtuan', '里面好像种着花。']]]; L[n].forEach(([w, t], i) => (i ? x.then(w, t, 2.2) : x.say(w, t, 2))); if (s.scope.length >= 3) this.closeT = 4.6;
    }
    if (this.closeT > 0 && (this.closeT -= dt) <= 0) this.shut(); else if (I.pressed('KeyE') && !this.fresh) this.shut(); this.fresh = false;
  }
  private fresh = false;

  // ---------- 鸟窝 ----------
  private nestE(): boolean {
    const x = this.x, g = this.g, id = g.active, st = this.nestSt; if (!this.out || st === 'home' || st === 'put') return false;
    if (st === 'ground') { if (!x.near(CHICK, 1.5, .05)) return false; if (id !== 'paipai') { x.say(id, '它好小，我怕弄疼它。', 2); x.then('hanhan', '派派手最轻，让她来。', 2); return true; }
      this.nestSt = 'hand'; this.act('paipai').pickUp(null, { at: this.bird.position.clone(), keep: () => this.palm() }); this.from.copy(this.bird.position); this.fk = 0; x.progress(); x.sfx('pick'); x.say('paipai', '它只有绒毛，还飞不回去。', 2.2); x.then('hanhan', '你们看，窝就在那棵树上！', 2.2); return true; }
    if (st === 'hand') { if (id !== 'paipai') { x.say(id, '小小鸟在派派手里呢。', 1.8); return true; } if (!x.near(NEST_AT, 2.1, .05)) return false;
      x.blink(() => { const T = this.act('tangtuan'), P = this.act('paipai'); const x0 = NEST_AT[0] + 2.0, z0 = NEST_AT[1] - .95, w = Math.atan2(-2, .95); T.teleport(new THREE.Vector3(x0, .22, z0), w); P.teleport(new THREE.Vector3(x0, .5, z0), w); this.act('hanhan').teleport(new THREE.Vector3(x0 + .5, .22, z0 - 1.5), w); this.up = 0; this.nestSt = 'ride'; g.active = 'tangtuan'; g.crumbs = []; g.ui.party(g.squad, 'tangtuan'); const c = (window as any).__qhd?.cam; if (c) { c.yaw = Math.atan2(2, -.95); c.pitch = .16; } });
      x.say('paipai', '窝太高了，我够不着……', 1.8); x.then('tangtuan', '来，坐到我肩上！', 2); x.then('paipai', '慢一点……我有点怕。', 2.2); return true; }
    if (!x.near(NEST_AT, .62, .05)) return false; this.put(); return true;
  }
  /** 放回窝里：镜头抬到窝边 */
  private put() {
    const x = this.x, g = this.g, n = V(NEST), T = this.act('tangtuan'); this.nestSt = 'put'; this.from.copy(this.bird.position); this.fk = 0; x.progress(); T.yaw = Math.atan2(n.x - T.pos.x, n.z - T.pos.z); const d = new THREE.Vector3(Math.sin(T.yaw), 0, Math.cos(T.yaw)), r = new THREE.Vector3(d.z, 0, -d.x), p = n.clone().addScaledVector(d, -1.5).addScaledVector(r, 1.35).setY(2.75); x.say('paipai', '回家啦，别再掉下来哦。', 2.4);
    g.cinematic = { t: 0, dur: 3.6, from: p.clone().addScaledVector(d, -.5), to: p.clone(), look: n.clone().setY(2.05), onDone: () => {
      this.nestSt = 'home'; this.s.nest = 1; x.save(); x.blink(() => { const P = this.act('paipai'), t = T.pos; P.teleport(new THREE.Vector3(t.x - d.x * 1.0 + r.x * .8, t.y + .05, t.z - d.z * 1.0 + r.z * .8), T.yaw); this.up = 0; g.crumbs = []; this.hatch(); if (!this.has(2)) { x.say('paipai', '窝里有东西，在闪闪发光！', 2.2); this.got(2); } x.then('hanhan', '小鸟的哥哥也来啦，跟着我们！', 2.4); });
    } };
  }
  /** 会飞的小鸟哥哥，从窝边飞出来 */
  private hatch() { if (this.pal) return; const z = (window as any).__qhd?.ch1zoo; this.pal = z?.pal?.([NEST[0] - .3, NEST[1] + .35, NEST[2] - .3]) ?? null; if (this.pal) this.x.root.add(this.pal.mesh); }

  // ---------- 松鼠 ----------
  /** 松果取出来了：松鼠出来看。返回 false = 已经带过路了 */
  squirrelComes() { if (this.s.sq > 0) return false; this.s.sq = 1; this.x.save(); return true; }
  private node = 0; private into = false;
  /** 任务卡、提示要不要说松鼠：还没还松果时，走近了才说，免得盖住主线 */
  private get nearSq() { const s = this.s; return s.sq >= 1 && s.sq <= 4 && !!this.sq && H2(this.g.leader.pos, this.sq.mesh.position) < (s.sq === 1 ? 2.6 : 5); }
  private spawn() { if (this.sq) return; const s = this.s, z = (window as any).__qhd?.ch1zoo; if (!z?.guide || s.sq < 1 || s.sq > 4) return; this.node = Math.max(0, s.sq - 1); this.sq = z.guide(PATH[this.node]); if (this.sq) this.x.root.add(this.sq.mesh); }
  private squirrelE(): boolean {
    const s = this.s, x = this.x, q = this.sq; if (s.sq !== 1 || !q || H2(this.g.leader.pos, q.mesh.position) > 2.1) return false; if (!s.cone) { x.say(this.g.active, '它在找松果呢。', 1.8); return true; }
    s.cone = false; const g = this.g; g.bag = g.bag.filter((i) => i !== 'pinecone'); g.ui.bag(g.bag.map((i) => g.hud1.item(i))); s.sq = 2; x.progress(); x.save(); x.sfx('drop'); x.say(g.active, '给你，这是你的松果。', 2); x.then('paipai', '它回头看我们……是要带路吗？', 2.4); q.eat = true; this.node = 0; this.waitT = 2.2; return true;
  }
  private squirrel(dt: number) {
    const s = this.s, x = this.x, g = this.g; if (s.sq >= 1 && s.sq <= 4) this.spawn(); if (s.sq === 5) { this.holeK = Math.min(1, this.holeK + dt * 1.4); if (this.sq) { this.sq.show = Math.max(0, this.sq.show - dt * 2.2); this.sq.guide(dt, 2.4); if (this.sq.show <= 0) this.sq.mesh.visible = false; } return; } const q = this.sq; if (!q) return;
    const L = g.leader, p = L.pos, d = H2(p, q.mesh.position), v = Math.hypot(L.vel.x, L.vel.z); q.face = p; this.waitT = Math.max(0, this.waitT - dt); if (this.waitT <= 0) q.eat = false;
    if (this.scareT > 0) { this.scareT -= dt; q.show = this.scareT > .5 ? Math.max(0, q.show - dt * 4) : Math.min(1, q.show + dt * 2.2); if (this.scareT <= 0) q.show = 1; q.guide(dt, 5); return; }
    if (v > L.def.walk * 1.25 && d < 4.4 && !q.to) { this.scareT = 2.6; x.err(); x.say('paipai', x.once('scare', () => 0) ? '跑太快，吓到它了。慢慢走。' : '嘘——慢慢走。', 2); q.guide(dt, 5); return; }
    if (s.sq >= 2 && this.waitT <= 0 && !q.to && !this.into && d < 3.1) { // 等人走近了，再跑下一站；最后一站就钻进洞里
      if (this.node < 4) { this.node++; q.to = V(PATH[this.node]); s.sq = Math.max(2, Math.min(4, this.node + 1)); x.progress(); x.save(); if (this.node === 1) x.once('lead', () => x.say('hanhan', '它停下来等我们，跟上！', 2)); } else { this.into = true; q.to = V(HOLE); }
    }
    if (this.into && H2(q.mesh.position, V(HOLE)) < .35) { this.into = false; s.sq = 5; x.progress(); x.save(); x.say('paipai', this.has(3) ? '它回家了。' : '树根下有个洞，里面在发光！', 2.4); } q.guide(dt, 2.9);
  }

  // ---------- 按键 ----------
  interact(): boolean { if (this.open) return true; const r = this.scopeE(); if (r) { this.fresh = this.open; return true; } return this.nestE() || this.squirrelE(); }
  eDo(): string {
    if (this.open) return '不看了'; if (!this.out) return ''; const x = this.x, s = this.s, g = this.g; if (this.atScope()) return s.scope.length >= 3 && !s.base ? '推开石座' : '看望远镜';
    if (this.nestSt === 'ground' && x.near(CHICK, 1.5, .05)) return '捧起小小鸟'; if (this.nestSt === 'hand' && g.active === 'paipai' && x.near(NEST_AT, 2.1, .05)) return '请汤团帮忙'; if (this.nestSt === 'ride' && x.near(NEST_AT, .62, .05)) return '放回窝里'; if (s.sq === 1 && s.cone && this.sq && H2(g.leader.pos, this.sq.mesh.position) < 2.1) return '把松果还给它'; return '';
  }
  keys(): [string, string][] | null { return this.open ? [['A D', '左右看'], ['W S', '上下看']] : this.nestSt === 'ride' ? [['W A S D', '慢慢走']] : null; }
  task(next: (id: CharId, go: string) => string): Task | null {
    const s = this.s, x = this.x; if (this.open) return { title: '望远镜', tip: s.scope.length >= 3 ? '三样都找到了！' : '移动镜头，找找远处', n: [s.scope.length, 3, '找到了'] };
    if (this.nestSt === 'hand') return { title: '送小小鸟回家', tip: x.near(NEST_AT, 2.1, .05) ? next('paipai', '按 [E] 请汤团帮忙') : '捧着它，走到鸟窝下面' }; if (this.nestSt === 'ride') return { title: '送小小鸟回家', tip: x.near(NEST_AT, .62, .05) ? '按 [E] 放回窝里' : '慢慢走到鸟窝正下面' };
    if (s.scope.length >= 3 && !s.base && x.near(SCOPE, 2.6, .05)) return { title: '石座能推开', tip: next('tangtuan', '按 [E] 推开石座') }; if (this.nestSt === 'ground' && this.out && x.near(CHICK, 2.4, .05)) return { title: '一只小小鸟', tip: next('paipai', '按 [E] 捧起它') };
    if (this.nearSq) return s.sq === 1 ? (s.cone ? { title: '小松鼠在看松果', tip: H2(this.g.leader.pos, this.sq.mesh.position) < 2.1 ? '按 [E] 还给它' : '慢慢走过去' } : null) : { title: '小松鼠在带路', tip: this.scareT > 0 ? '它躲起来了，等一等' : '慢慢走，别跑' }; return null;
  }
  hints(): [CharId, string][] | null {
    if (this.open) return [['hanhan', '左右两边，都看一看。'], ['paipai', '河边、湖上、花园里，都有东西。'], ['hanhan', '左下、正中间、右边，各有一样。']]; if (this.nestSt === 'hand') return [['paipai', '窝那么高，谁能帮我？'], ['hanhan', '汤团力气大，能托起派派。'], ['hanhan', '走到鸟窝那棵树下，按 E。']]; if (this.nestSt === 'ride') return [['paipai', '再走近一点点……'], ['tangtuan', '要走到鸟窝正下面。'], ['hanhan', '站到鸟窝正下面，按 E。']];
    const s = this.s; if (this.nearSq) return s.sq === 1 ? (s.cone ? [['paipai', '它一直盯着松果。'], ['hanhan', '松果是它的吧？还给它。'], ['hanhan', '慢慢走到松鼠旁边，按 E。']] : null) : [['paipai', '它怎么老是跑开？'], ['hanhan', '它怕我们跑。慢慢走。'], ['hanhan', '别按 Shift，慢慢跟着它。']]; return null;
  }
  spot(): V3 | null { if (this.nestSt === 'hand' || this.nestSt === 'ride') return [NEST[0], NEST[1], NEST[2]]; const q = this.sq; if (q && this.nearSq) return [q.mesh.position.x, GY + .3, q.mesh.position.z]; return null; }

  // ---------- 每步 ----------
  /** 托着派派走：她的位置跟着汤团 */
  lead(a: Actor, dt: number) { if (this.nestSt !== 'ride' && this.nestSt !== 'put') return; const c = (window as any).__qhd?.cam; if (c && c.dist < 4.3) c.dist = Math.min(4.3, c.dist + dt * 2); this.up = Math.min(1, this.up + dt / 1.1); if (a.def.id === 'tangtuan') a.pose = 'idle'; }
  private seat(T: Actor) { const p = T.pos, k = ease(this.up); return new THREE.Vector3(p.x - Math.sin(T.yaw) * .25, p.y + .16 + .58 * k, p.z - Math.cos(T.yaw) * .25); }
  drive(a: Actor, dt: number): boolean { if (this.nestSt !== 'ride' && this.nestSt !== 'put') return false; if (a.def.id === 'paipai') { const T = this.act('tangtuan'); a.teleport(this.seat(T), T.yaw); a.pose = 'idle'; a.interWant = null; a.goal = null; return true; } if (this.nestSt === 'put') { a.move(dt, new THREE.Vector3(), false); a.pose = 'idle'; return true; } return false; }
  /** 树洞周围的树根用古树自己的材质：等第一章的环境装好了再长出来；环境换过一份就重做 */
  private roots: THREE.InstancedMesh | null = null; private rootT = 0;
  private growRoots(dt: number) { (this.sun.material as THREE.ShaderMaterial).uniforms.uT.value += dt; { const p = this.x.g.leader.pos; this.sun.visible = Math.hypot(p.x + 6.85, p.z + 37.75) < 32; }
    if ((this.rootT -= dt) > 0) return; this.rootT = 1.5; const Q = (window as any).__qhd, w = Q?.ch1env?.group ?? Q?.scene, wl = w?.getObjectByName('ch1w_willow') as THREE.InstancedMesh | undefined; if (wl?.geometry.attributes.vcol && this.limb?.userData.src !== wl.material) { if (this.limb) { this.limb.removeFromParent(); this.limb.geometry.dispose(); (this.limb.material as THREE.Material).dispose(); this.limb.dispose(); } this.limb = nestLimb(TRUNK.clone().sub(V(NEST)), V(NEST), wl); this.bowl.add(this.limb); }
    const e = w?.getObjectByName('ch1w_treeC_b') as THREE.InstancedMesh | undefined; if (!e || this.roots?.material === e.material) return;
    if (this.roots) { this.roots.removeFromParent(); this.roots.geometry.dispose(); this.roots.dispose(); } this.roots = fitHole(this.hole, e); drape(this.sun, w!); this.x.root.add(this.roots);
  }
  update(dt: number, t: number) { this.growRoots(dt);
    const x = this.x, g = this.g, s = this.s, ui = g.ui, p = g.leader.pos; if (this.open) this.look(dt); this.squirrel(dt);
    // 碎片：走近就捡
    this.shards.forEach((h, k) => { const on = this.shown(k) && k !== 2; h.o.visible = on; if (!on) { h.pop = 0; return; } h.pop += dt; h.o.scale.setScalar(Math.min(1, h.pop / .35)); h.o.position.set(h.at.x, h.at.y + Math.sin(t * 1.7 + k) * .07, h.at.z); h.o.rotation.y = t * 1.1 + k; if (h.pop > 1.3 && H2(p, h.at) < 1.2 && Math.abs(p.y - h.at.y + .95) < 1.4 && !this.open && !g.cinematic) this.got(k); /* 先亮一会儿，看清了再收 */ });
    this.lidK = Math.max(0, Math.min(1, this.lidK + (s.base ? dt * 1.6 : -9))); this.lens.lid.position.set(.52 * ease(this.lidK), -.06 * ease(this.lidK), 0);
    this.bowl.visible = this.bird.visible = this.out; this.chickPose(dt, t); if (this.nestSt === 'home' && s.nest === 1) { if (!this.pal) this.hatch(); if (!this.has(2) && !x.blinking && x.near(NEST_AT, 2.4, .05)) this.got(2); }
    if (this.nestSt === 'hand' && Math.hypot(p.x - NEST[0], p.z - NEST[2]) > 12) { this.nestSt = 'ground'; x.say('paipai', '走太远了，先放它回草地。', 2); }
    if (this.pal) { const P = this.act('paipai'), W = g.wind, bridge = g.stage === 5, hide = bridge && (W.phase !== 'calm' || (W.t < 1.0 && this.onBridge())), b = new THREE.Vector3(P.root.position.x - Math.sin(P.yaw) * .30, P.root.position.y + .92, P.root.position.z - Math.cos(P.yaw) * .30), v = Math.hypot(g.leader.vel.x, g.leader.vel.z); this.pal.follow(dt, p, g.leader.yaw, v, g.leader.def.height, hide ? { at: b } : null); if (hide && this.palHid === 0) { this.palHid = 1; x.once('palhide', () => ui.say('hanhan', '小鸟躲起来了！', 1.4, undefined, true)); } if (!hide) this.palHid = 0; }
    // 路过时伙伴提一句
    if (g.stage < 7 && this.out && !ui.busy() && !g.cinematic && !this.open && !x.lock) {
      if (!this.has(0) && Math.hypot(p.x - FLOWER[0], p.z - FLOWER[1]) < 7.5) x.once('flower', () => x.then('paipai', '花丛里有东西在闪！', 2)); else if (s.scope.length < 3 && x.near(SCOPE, 5, .05)) x.once('seescope', () => x.then('tangtuan', '悬崖边有一架老望远镜。', 2.2));
      else if (this.nestSt === 'ground' && Math.hypot(p.x - CHICK[0], p.z - CHICK[1]) < 10 && Math.hypot(p.x - CHICK[0], p.z - CHICK[1]) > 2.4) x.once('chirp', () => x.then('paipai', '你们听，有小鸟在叫！', 2.2));
    }
  }
  private onBridge() { const z = this.g.leader.pos.z, B = this.g.level.bridge; return z < B.startZ + .3 && z > B.endZ - .3; }
  /** 小小鸟在哪：地上扑腾、手心里、往窝里放 */
  private chickPose(dt: number, t: number) {
    const b = this.bird, st = this.nestSt; if (!this.baby) { this.baby = (window as any).__qhd?.ch1zoo?.baby?.() ?? null; if (this.baby) b.add(this.baby.mesh); } if (this.baby && b.visible) { this.baby.live(dt, st === 'ground' ? 'lost' : st === 'home' ? 'home' : 'held'); this.baby.mesh.castShadow = this.g.leader.pos.distanceTo(b.position) < 9; }
    this.fk = Math.min(1, this.fk + dt / (st === 'put' ? 1.6 : .45)); const hop = Math.abs(Math.sin(t * 5.2)) * (st === 'ground' ? .035 : .012);
    if (st === 'ground') { b.position.set(CHICK[0], .06 + hop, CHICK[1]); b.rotation.set(0, 2.6 + Math.sin(t * 1.4) * .5, Math.sin(t * 9) * .06); }
    else if (st === 'hand' || st === 'ride') { const P = this.act('paipai'), r = P.root.position, h = P.def.height, up = st === 'ride' ? h * .645 : h * .585, T = new THREE.Vector3(r.x + Math.sin(P.yaw) * .33, r.y + up + hop * .4, r.z + Math.cos(P.yaw) * .33); const q = st === 'hand' ? P.pick?.bring : null; if (q) { b.position.copy(q); this.fk = 1; } else if (this.fk < 1) b.position.lerpVectors(this.from, T, ease(this.fk)); else b.position.copy(T); b.rotation.set(0, P.yaw + Math.PI, 0); }
    else { const T = V(NEST); T.y -= .085; if (st === 'put' && this.fk < 1) { b.position.lerpVectors(this.from, T, ease(this.fk)); b.position.y += Math.sin(this.fk * Math.PI) * .16; } else b.position.copy(T).setY(T.y + hop); b.rotation.set(0, -2.3 + Math.sin(t * 1.1) * .4, 0); }
  }
  /** 小鸟捧在手心的位置 */
  private palm() { const P = this.act('paipai'), r = P.root.position; return new THREE.Vector3(r.x + Math.sin(P.yaw) * .33, r.y + P.def.height * .585, r.z + Math.cos(P.yaw) * .33); }
  /** 动画之后：捧鸟的手、坐在肩上的腿、扶着她的手 */
  bones(_dt: number, _t: number, keep: (a: Actor) => void) {
    const st = this.nestSt; if (st !== 'hand' && st !== 'ride' && st !== 'put') return; const P = this.act('paipai'), T = this.act('tangtuan'), b = this.bird.position; if (st !== 'hand') for (const a of [P, T]) { (a as unknown as { occT: number }).occT = 0; a.root.visible = true; } /* 两个人叠在一起，别被当成挡镜头的藏起来 */ if (P.model) { keep(P); if (st !== 'hand') { P.root.position.copy(this.seat(T)); P.root.rotation.y = P.yaw = T.yaw; sit(P); } const c = Math.cos(P.yaw), s = Math.sin(P.yaw); for (const q of [1, -1]) reach(P, q > 0 ? 'Left' : 'Right', new THREE.Vector3(b.x + c * q * .055 - s * .02, b.y - .005, b.z - s * q * .055 - c * .02)); }
    if (st !== 'hand' && T.model) { keep(T); const r = T.root.position, c = Math.cos(T.yaw), s = Math.sin(T.yaw), h = T.def.height; for (const q of [1, -1]) reach(T, q > 0 ? 'Left' : 'Right', new THREE.Vector3(r.x + s * .22 + c * q * .15, r.y + h * .60, r.z + c * .22 - s * q * .15)); }
  }

  // ---------- 读档、笔记 ----------
  /** 去别的章：望远镜关掉，托举停下 */
  leave() { if (this.open) this.sc.close(); this.closeT = -1; this.up = 0; this.into = false; this.scareT = this.waitT = 0; if (this.pal) { this.pal.mesh.removeFromParent(); this.pal = null; } }
  restore() { const s = this.s; this.nestSt = s.nest ? 'home' : 'ground'; this.lidK = s.base ? 1 : 0; this.holeK = s.sq === 5 ? 1 : 0; if (this.sq) { this.sq.mesh.removeFromParent(); this.sq = null; } if (s.cone && !this.g.bag.includes('pinecone')) { this.g.bag.push('pinecone'); this.g.ui.bag(this.g.bag.map((i) => this.g.hud1.item(i))); } }
  /** 笔记第 2 页：四格碎片拼成一片叶子、望远镜里看到的三样 */
  html() {
    const n = this.x.keep.shards, sc = this.x.keep.scope, tip = n.length === 4 ? '四块拼成了一片叶子！' : !n.includes(0) ? '花丛里有东西在闪。' : !n.includes(1) ? '悬崖边的望远镜，看看远处。' : !n.includes(2) ? '岔路口，听见小鸟在叫。' : '绞盘里的松果，是谁的？', row = (p: string, name: string, k: number, all: number, t: string) => `<div class="col">${pic(p)}<div><b>${name}</b><span class="pp2" role="img" aria-label="${k}/${all}">${Array.from({ length: all }, (_, i) => `<i class="${i < k ? 'on' : ''}"></i>`).join('')}</span><div>${phrases(t)}</div></div></div>`;
    return row('gem', '岛之碎片', n.length, 4, tip) + `<div style="text-align:center;margin:2px 0 8px">${leafSvg(n)}</div>` + row('scope', '望远镜里看到的', sc.length, 3, sc.length ? SEEN.filter((_, i) => sc.includes(i)).map((q) => q.name).join('、') + (sc.length < 3 ? '……还有别的。' : '。') : '望远镜在悬崖边。') + row('nest', '小小鸟', this.s.nest, 1, this.s.nest ? '回到窝里了，哥哥跟着我们。' : '荆棘丛那边，有小鸟在叫。') + row('squirrel', '小松鼠', this.s.sq === 5 ? 1 : 0, 1, this.s.sq === 5 ? '松果还给它了。' : this.s.sq ? '跟着它，慢慢走。' : '过了巨石，也许会遇到它。');
  }
}
const H2 = (p: THREE.Vector3, q: THREE.Vector3) => Math.hypot(p.x - q.x, p.z - q.z);
/** 一片叶子分成四块，找到的上色 */
export function leafSvg(got: number[], w = 168) {
  const cut = ['M-10-10H84L74 34l14 12-10 18-90 8z', 'M84-10H190V62l-34-6-18 12-24-10-36 6 10-18-14-12z', 'M-10 72l88-8 6 24-12 14 8 40H-10z', 'M190 62v80H80l-8-40 12-14-6-24 36-6 24 10 18-12z'], col = [['#5cc3d6', '#8fdbe6'], ['#4fb6a8', '#8fe0d0'], ['#63c08a', '#a4e2b6'], ['#7cc36a', '#bde8a0']], leaf = 'M12 122C2 58 46 8 168 10c4 74-36 122-122 116l-22 12c-6 2-10-2-8-8z';
  return `<svg viewBox="0 0 180 142" width="${w}"><defs><clipPath id="lf4"><path d="${leaf}"/></clipPath></defs><path d="${leaf}" fill="#f3e6c4" stroke="#b9a778" stroke-width="2.500" stroke-dasharray="6 5"/><g clip-path="url(#lf4)">${cut.map((d, i) => (got.includes(i) ? `<path d="${d}" fill="${col[i][0]}" stroke="#fffef8" stroke-width="3" stroke-linejoin="round"/>` : `<path d="${d}" fill="none" stroke="#cdbb8c" stroke-width="2" stroke-dasharray="5 5"/>`)).join('')}<path d="M24 128C54 86 96 50 150 26M70 84l-6-30M96 62l0-30M84 72l34 14M112 52l30 8" class="nf" fill="none" stroke="#fffef8" stroke-width="4" stroke-linecap="round" opacity=".7"/></g><path d="${leaf}" fill="none" stroke="#2f6b5c" stroke-width="${got.length === 4 ? 4 : 0}" stroke-linejoin="round"/></svg>`;
}
