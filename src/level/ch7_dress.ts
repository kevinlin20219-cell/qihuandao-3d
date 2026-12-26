// 第七章：把做好的模型一件件挂到灰盒原来的位置上；会亮、会动的东西每帧跟着玩法的状态走。只读玩法的状态，不改。
import * as THREE from 'three';
import type { Ch7Art } from './ch7_art';
import type { Ch7Play } from './chapter7_play';
import { HUT, DOOR, ISLES, RACK, SIGN, TREE } from './ch7_layout';

const any = (x: unknown) => x as any;
/** 一片对折的叶子：小苗用 */
function leafGeo() {
  const n = 8, P: number[] = [], I: number[] = []; for (let i = 0; i <= n; i++) { const u = i / n, w = Math.sin(Math.PI * u ** 0.8) * 0.34 * (1 - u ** 6), y = Math.sin(u * 2.2) * 0.16 - u * u * 0.12; P.push(u * 1.15, y, 0, u * 1.15, y + w * 0.32, w, u * 1.15, y + w * 0.32, -w); if (i < n) { const a = i * 3; I.push(a, a + 1, a + 3, a + 1, a + 4, a + 3, a, a + 3, a + 2, a + 2, a + 3, a + 5); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
export function dress(A: Ch7Art, P: Ch7Play) {
  const sh = P.sh;
  // 大树、桥
  A.skin(sh.tree, [['trunk', 'solid'], ['fruit', 'solid'], ['crown', 'crown']], [sh.roots, sh.clod]); A.hide(...sh.lights, ...sh.seats);
  for (const k of ISLES) A.skin(sh.span(k), [['bridge_' + k, 'solid'], ['bridge_' + k + '_leaf', 'leaf']]);
  // 桥头的路牌：木牌立在地上，两面都有图
  if (A.has('signpost')) for (const k of ISLES) { const [x, z] = SIGN[k], s = P.sky.children.find((o) => (o as THREE.Sprite).isSprite && Math.hypot(o.position.x - x, o.position.z - z) < 0.01 && o.position.y > 1.5) as THREE.Sprite | undefined; if (!s) continue; s.visible = false; const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = Math.atan2(TREE[0] - x, TREE[1] - z); A.sky.add(g); A.mesh('signpost', 'solid', g); const pl = P.track(new THREE.PlaneGeometry(1.42, 0.71)), m = P.track(new THREE.MeshBasicMaterial({ map: s.material.map, transparent: true, color: 0xd9d3c4, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -24 })); for (const f of [1, -1]) { const o = new THREE.Mesh(pl, m); o.position.set(0, 1.52, f * 0.1); o.rotation.y = f > 0 ? 0 : Math.PI; g.add(o); } }
  // 小苗
  { const s = any(P.sprout), g = P.track(leafGeo()); s.leaves.forEach((o: THREE.Mesh) => { o.geometry = g; o.userData.k = 0.17; (o.material as THREE.Material).side = THREE.DoubleSide; }); if (A.has('pot7')) A.skin(s.pot, [['pot7', 'solid']])[0].position.y = -0.085; }
  // 地面：树根、树底的土、路灯、水渠、金叶子
  if (A.has('hangroot')) { const g = A.geo('hangroot'); for (const o of sh.roots.children) { (o as THREE.Mesh).geometry = g; (o as THREE.Mesh).material = A.M.solid; } A.hide(sh.clod); A.clod = A.mesh('clod', 'solid', sh.tree); }
  { const l = any(P.lead); if (A.has('land.solid_path')) { A.hide(...l.halo); for (const o of [l.mine, ...l.pools]) o.layers.disableAll(); l.pools.forEach((o: THREE.Object3D) => (o.visible = false)); }
    const wm = (x: number, y: number, z: number, sx: number, sz: number) => { const o = new THREE.Mesh(P.track(new THREE.BoxGeometry(sx, 0.05, sz)), A.M.water); o.position.set(x, y, z); A.land.add(o); }; wm(-6, 0.3, 83.4, 1.42, 8); wm(9.1, 0.26, 130.6, 0.36, 2); const d = any(P.dawn), g = P.track(leafGeo()); g.scale(0.55, 0.55, 0.55); g.translate(-0.3, 0, 0); d.leaves.geometry = g; d.leaves.material.side = THREE.DoubleSide; }
  // 每人手里的萤火灯：小一点、亮一点
  { const q = any(P.pit).lamps as THREE.InstancedMesh; q.geometry = P.track(new THREE.SphereGeometry(0.05, 10, 8)); (q.material as THREE.MeshBasicMaterial).color.setRGB(3.4, 2.1, 0.75); }
  // 苗床、滑下去的树根、小水壶
  if (A.has('slide')) { A.skin(any(P.ring).slide, [['slide', 'solid']]); const pl = any(P.plant); A.skin(pl.mound, [['mound', 'solid']]); A.skin(pl.pot, [['waterpot', 'solid']]); }
  // 雾
  { const m = any(P.mist), g = P.track(new THREE.SphereGeometry(1, 26, 18)); m.im.geometry = g; m.puffs.geometry = g; m.im.material = A.M.mist; m.puffs.material = A.M.puff; }
  // 小温室
  const g = any(P.isle.glass); if (A.has('gvine0')) { g.vines.forEach((o: THREE.Object3D, i: number) => { A.skin(o, [['gvine' + i, 'leaf']]); o.children.forEach((q) => { if ((q as THREE.Sprite).isSprite) { q.scale.setScalar(0.5); q.position.set(0, 0.42, 0.34); } }); }); A.hide(...P.sky.children.filter((o) => (o as THREE.Mesh).isMesh && Math.hypot(o.position.x + 23.4, o.position.z + 14.6) < 0.01 && Math.abs(o.position.y - 1.15) < 0.01)); g.pipeOn.material = A.M.water; g.water.material = A.M.water; A.hide(...P.sky.children.filter((o) => (o as THREE.Mesh).isMesh && Math.abs(o.position.x + 24.1) < 0.01 && Math.abs(o.position.y + 0.5) < 0.01)); void RACK; }
  // 雪地水车
  const w = any(P.isle.wheel); if (A.has('slab_I')) { w.blocks.forEach((o: THREE.Object3D, i: number) => { A.skin(o, [['LILLLIILL'[i] === 'I' ? 'slab_I' : 'slab_L', 'solid']], w.lit[i]); }); A.skin(w.rim, [['wheelrim', 'solid']]); const wet = w.lit[0][0].material; P.sky.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && m.material === wet) m.material = A.M.water; }); w.up.material = A.M.water; if (A.has('coil')) A.skin(w.bundle, [['coil', 'solid'], ['coil_leaf', 'leaf']]); }
  // 樱花石琴
  const c = any(P.isle.cherry); if (A.has('harp0')) { c.bars.forEach((o: THREE.Object3D, i: number) => { const [m] = A.skin(o, [['harp' + i, 'solid']]); m.position.y = -(0.45 + i * 0.08); }); c.tags3.forEach((o: THREE.Object3D) => (o.visible = false)); A.hide(c.blooms); c.twigs.forEach((g2: THREE.Object3D, i: number) => A.skin(g2, [['twig' + i, 'solid'], ['twig' + i + '_leaf', 'leaf']])); const [q] = A.skin(c.pulse, [['pulse', 'solid']]); q.position.y = -0.05; c.beam.material = A.M.beam; }
  // 齿轮小门
  const r = any(P.isle.gear); if (A.has('gdoor')) { const fr = r.leaf.parent as THREE.Object3D; A.skin(fr, [], [r.leaf]); fr.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.MeshBasicMaterial; if ((o as THREE.Mesh).isMesh && m.map) m.color.set(0xc9c1ae); }); A.skin(r.leaf, [['gdoor', 'solid']]); const f = Math.atan2(DOOR[0] - HUT[0], DOOR[1] - HUT[1]); void f; A.skin(r.skin, [['drumskin', 'solid']]); r.cogs.forEach((o: THREE.Object3D, i: number) => A.skin(o, [['cog' + i, 'solid']])); A.skin(r.lever, [['lever', 'solid']]); r.dials.forEach((o: THREE.Object3D) => { const h = A.mesh('dialring', 'solid', A.sky); h.position.copy(o.position); }); A.hide(...P.sky.children.filter((o) => (o as THREE.Mesh).material === r.lampM));
    // 齿轮前面的地：一块描了边的踏板，转的时候变红；停脚的地方是一圈脚印光
    const pad = P.tex((c) => { c.strokeStyle = '#fff'; c.lineWidth = 7; c.beginPath(); c.roundRect(12, 12, 232, 334, 26); c.stroke(); c.globalAlpha = 0.28; c.lineWidth = 3; c.beginPath(); c.roundRect(27, 27, 202, 304, 16); c.stroke(); c.save(); c.beginPath(); c.roundRect(12, 12, 232, 334, 26); c.clip(); c.globalAlpha = 0.16; c.lineWidth = 20; for (let i = -9; i < 9; i++) { c.beginPath(); c.moveTo(i * 44, 358); c.lineTo(i * 44 + 358, 0); c.stroke(); } c.restore(); c.globalAlpha = 0.5; c.translate(128, 179); c.lineWidth = 9; c.beginPath(); c.arc(0, 0, 34, 0, 7); c.stroke(); for (let k = 0; k < 8; k++) { c.rotate(Math.PI / 4); c.fillRect(-7, -54, 14, 18); } }, 256, 358);
    for (const m of r.okM as THREE.MeshBasicMaterial[]) { m.map = pad; m.needsUpdate = true; }
    const spot = P.tex((c) => { const g = c.createRadialGradient(64, 64, 10, 64, 64, 62); g.addColorStop(0, 'rgba(255,255,255,.55)'); g.addColorStop(0.72, 'rgba(255,255,255,.28)'); g.addColorStop(0.86, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); }, 128, 128);
    for (const o of P.sky.children) { const q = o as THREE.Mesh, m = q.material as THREE.MeshBasicMaterial; if (q.isMesh && q.geometry.type === 'CircleGeometry' && Math.abs(q.position.y - 0.025) < 1e-4 && m.transparent) { m.map = spot; m.opacity = 0.6; m.needsUpdate = true; } } }
}
const ease = new Float32Array(32);
export function live(A: Ch7Art, P: Ch7Play, dt: number, t: number) {
  const sh = P.sh, now = P.look7.jump, G = (i: number, k: number, v = 1.6) => { ease[i] = now ? k : ease[i] + Math.max(-dt * v, Math.min(dt * v, k - ease[i])); A.lamp(i, ease[i] * (1 + Math.sin(t * 2.3 + i * 1.7) * 0.05)); };
  A.U.uGold.value = sh.glow; G(0, P.look7.sky === 'gold' ? 0.35 : P.look7.sky === 'dawn' ? 0.55 : 0.6 + 0.4 * sh.glow); if (A.clod) A.clod.visible = sh.place === 'ground'; const dl = P.look7.sky === 'dawn' ? 0.6 : 1; ISLES.forEach((k, i) => { G(1 + i, sh.lit(k) ? dl : 0.12); G(5 + i, sh.isOpen(k) ? dl : 0.06); });
  G(14, sh.lit('glass') ? 1 : 0.45); G(15, P.s.half.gear >= 1 ? 1.2 : 0.05); G(16, 1); G(17, 1); G(18, 1);
  A.U.uDown.value = sh.place === 'ground' ? Math.max(0, 1 - sh.treeNow / 5) : 0; G(18, sh.farNow * 1.4); G(31, sh.place === 'ground' ? (P.look7.sky === 'gold' ? 0.3 : 0.75) : 0); G(13, 0.8); for (let i = 0; i < 3; i++) A.lamp(9 + i, Math.max(0.03, any(P.lead).glowK[i])); for (let i = 0; i < 8; i++) { const k = sh.seatNow(i); G(23 + i, k === 2 ? (P.look7.sky === 'gold' ? 0.16 : 0.6) : k === 1 ? 0.4 + Math.sin(t * 3 + i) * 0.15 : 0.03); }
  const c = any(P.isle.cherry); for (let i = 0; i < 3; i++) A.lamp(20 + i, 0.34 + Math.min(1.6, c.barM[i].emissiveIntensity * 1.6));
  // 主角手里的光：小路上亮一些，夜里淡淡一圈
  { const l = any(P.lead), me = P.local(), v = A.U.uMe.value as THREE.Vector4, lead = P.s.stage === 'lead', night = P.look7.sky === 'night'; const k = lead ? 0.85 * Math.min(1, l.mine.material.opacity * 1.6 + 0.25) : night ? 0.3 : 0; v.set(P.O.x + me.x, me.y + 1.05, P.O.z + me.z, now ? k : v.w + (k - v.w) * Math.min(1, dt * 3)); }
  // 树落下以后，土坨留在坑里；看不见的那一片先不画
  if (sh.place === 'ground') { const z = P.local().z, deep = z > 84, haze = P.look7.sky === 'haze' && !P.look7.jump; for (const o of A.land.children) { const n = o.name; if (n.endsWith('_deep')) o.visible = deep; else if (n.includes('_pit')) o.visible = !(haze && z > 122); else if (/far/.test(n)) o.visible = !(haze && z > 100); } }
  const m = any(P.mist); A.mistOp.value = m.mt.opacity; A.puffOp.value = m.pm.opacity;
}
