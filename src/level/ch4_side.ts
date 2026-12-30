// 第四章支线（用户 2026-12-26 要求加上）：种子图书馆、四块岛之碎片、可调喷水壶、穹顶三连弹；会合以后还能顺着藤滑回下面补找。
// 不挡主线：不做也能通关。剧情依据：大纲 v0.2 第四章「探索」、Codex 关卡稿第四章「探索与收尾」。
import * as THREE from 'three';
import { addPic, pic, type Task } from '../ui2/ui2';
import { seen, phrases } from '../ui2/chapter_ui';
import type { CharId } from '../data/characters';
import type { Ch4Play } from './chapter4_play';
import { FLOWERS, NURSERY, OUT, SIX, UP_Y, type XZ } from './ch4_layout';
import { Sneeze } from './ch4_sneeze';
import { Vine, VINE_G, VINE_N } from './ch4_vine';
import { Pop } from './ch4_pop';

export interface Side4Save { found: number[]; filed: number[]; shards: number[]; can: boolean; mode: number; fed: number[]; triple: boolean; tfails: number; seen: string[] }
export const FRESH_SIDE4 = (): Side4Save => ({ found: [], filed: [], shards: [], can: false, mode: 1, fed: [], triple: false, tfails: 0, seen: [] });

// ---------- 坐标（和别的机关都隔开 1.5 米以上） ----------
export const LIB: XZ = [23.25, 2.4], LEVER: XZ = [-14.55, 8.7], NOOK: XZ = [-10.75, 8.3], CAN: XZ = [12.95, 6.3], SLIDE: XZ = [-9.2, -12.7];
/** 顺着藤滑到花圃以后各站哪里：第一个是领队 */
const SLIDE_TO: XZ[] = [[-8.0, -3.4], [-8.9, -2.2], [-6.5, -3.1], [-8.5, -1.3], [-7.6, -1.0], [-9.0, -0.4]];
/** 弹回平台以后各站哪里：第一个是领队 */
const POP_TO: XZ[] = [[-7.0, -14.0], [-8.4, -14.3], [-7.3, -15.5], [-8.7, -15.6], [-5.9, -16.2], [-9.2, -14.9]];
export const TRI: XZ[] = [[-0.2, -21.7], [3.2, -20.6], [1.2, -17.7]], NEST: [number, number, number] = [5.6, 8.6, -20.4];
const SHARD0: XZ = [NURSERY[0] - 1.9, NURSERY[1] + 1.2];
/** 要浇水的六处：0 = 小苗（细雾） 1 = 花盆（花洒） 2 = 高处的花篮（水柱） */
export const THIRSTY: { at: XZ; kind: 0 | 1 | 2; y: number }[] = [{ at: [6.4, 23.1], kind: 0, y: 0 }, { at: [13.2, 9.6], kind: 1, y: 0 }, { at: [-4.4, 2.4], kind: 2, y: 3.5 }, { at: [-16.35, 22.6], kind: 0, y: UP_Y }, { at: [-11.7, 21.2], kind: 1, y: UP_Y }, { at: [-10.6, -13.7], kind: 2, y: UP_Y + 3.4 }];
export const MODES = ['细雾', '花洒', '水柱'];
/** 六颗种子：在哪里、怎么去远方（0 风 1 水 2 动物 3 自己弹）、捡到时谁说什么、佑佑认出来怎么说 */
export const SEEDS: { id: string; name: string; at: XZ; y: number; way: number; who: CharId; get: string; look: string; tell: string }[] = [
  { id: 'dan', name: '蒲公英', at: [-16, 28.3], y: UP_Y + 0.9, way: 0, who: 'jiaxun', get: '一把小白伞！下面挂着一颗种子。', look: '它有一把小白伞。', tell: '对！风一吹，小白伞就飞走了。' },
  { id: 'map', name: '枫树', at: [-16.3, 15.4], y: UP_Y + 0.9, way: 0, who: 'jiaxun', get: '这颗种子长着两片翅膀！', look: '它长着两片小翅膀。', tell: '对！它会转着圈，乘着风飞走。' },
  { id: 'coc', name: '椰子', at: [11.4, 18.5], y: 0.35, way: 1, who: 'jiashuo', get: '好大的种子！它还会漂！', look: '壳很轻，掉进水里会漂。', tell: '对！它能漂过大海，漂到别的岛。' },
  { id: 'bur', name: '苍耳', at: [-8.4, 18.4], y: 0.8, way: 2, who: 'jiashuo', get: '哎呀，它钩住我的衣服了！', look: '它全身都是小钩子。', tell: '对！它钩在动物的毛上，跟着走。' },
  { id: 'che', name: '樱桃', at: [-13.3, -14.2], y: UP_Y + 0.9, way: 2, who: 'jiaxun', get: '两颗红果子，里面有硬硬的核。', look: '果肉很甜，里面的核很硬。', tell: '对！小鸟吃了果子，把种子带走。' },
  { id: 'bal', name: '凤仙花', at: [9.1, -6.8], y: 0.8, way: 3, who: 'jiashuo', get: '这个果子鼓鼓的，一碰就会跳！', look: '果子鼓鼓的，一碰就裂开。', tell: '对！果子一裂开，种子就弹出去。' }];
const WAYS = ['风吹走', '水漂走', '动物带走', '自己弹走'];
const WAY_ART = ['<path d="M8 30h46a11 11 0 1 0-11-11M8 44h68a11 11 0 1 1-11 11M8 58h34a9 9 0 1 1-9 9" fill="none" stroke="#1f8699" stroke-width="6" stroke-linecap="round"/>', '<path d="M6 50q11-12 22 0t22 0 22 0 22 0M6 67q11-12 22 0t22 0 22 0 22 0" fill="none" stroke="#3a8fc0" stroke-width="6" stroke-linecap="round"/><ellipse cx="50" cy="36" rx="19" ry="15" fill="#8a5a34"/><path d="M36 30q14-10 28 0" stroke="#c99a66" stroke-width="4" fill="none"/>', '<path d="M22 60q-16 2-16-12 0-7 7-7 5 0 5 4-4 0-3 4 1 5 9 3z" fill="#8a5426"/><path d="M30 60h9v17h-10zM62 60h9v17h-10z" fill="#7d4a20"/><path d="M20 54q0-24 32-24 26 0 26 22 0 16-24 16H34q-14 0-14-14z" fill="#b87a40"/><path class="nf" d="M28 60q14 9 38 4 9-2 11-10 2 14-17 14H36q-10 0-8-8z" fill="#e3b27a"/><path d="M66 28l3-13 9 9z" fill="#8a5426"/><path d="M62 40q0-17 17-17 16 0 17 15 1 13-16 14-18 0-18-12z" fill="#c78a4c"/><path class="nf" d="M80 42q8-4 16-1 0 10-12 11-7-3-4-10z" fill="#f0cfa0"/><circle class="nf" cx="78" cy="34" r="3" fill="#14342a"/><circle class="nf" cx="79" cy="33" r="1" fill="#fff"/><circle cx="95" cy="39" r="3.200" fill="#4a2a14"/><path class="nf" d="M84 47q4 2 8 0" stroke="#8a5426" stroke-width="2" fill="none" stroke-linecap="round"/><g stroke="#5f7a2c" stroke-width="2.600" stroke-linecap="round"><path class="nf" d="M34 28v16M26 36h16M28 30l12 12M40 30L28 42M52 24v16M44 32h16M46 26l12 12M58 26L46 38"/></g><circle cx="34" cy="36" r="5" fill="#8fb04a"/><circle cx="52" cy="32" r="5" fill="#8fb04a"/>', '<path d="M34 72q-16-20 4-40 20-14 34 2 10 22-10 38z" fill="#7fb44a"/><path d="M40 62q8-18 26-26" stroke="#4f7a2c" stroke-width="4" fill="none"/><g fill="#8a4a24"><circle cx="86" cy="22" r="5"/><circle cx="94" cy="44" r="5"/><circle cx="70" cy="12" r="5"/><circle cx="16" cy="24" r="5"/></g><path d="M78 30l4-4M82 46l6-1M66 22l2-5M24 30l5 4" stroke="#cb3c18" stroke-width="4" stroke-linecap="round"/>'];
const SEED_ART: Record<string, string> = {
  dan: `<path d="M50 90V50" stroke="#a08a4a" stroke-width="3.500"/><path d="M50 92q-7-6-6-14 2-7 6-9 4 2 6 9 1 8-6 14z" fill="#8a5a34"/><path class="nf" d="M48 74v12" stroke="#c99a66" stroke-width="2" stroke-linecap="round"/><circle class="nf" cx="50" cy="38" r="33" fill="#eaf2ee"/>${Array.from({ length: 13 }, (_, i) => { const a = (-200 + i * 18.4) * Math.PI / 180, R = i % 2 ? 31 : 25, x = 50 + Math.cos(a) * R, y = 46 + Math.sin(a) * R * 1.15; return `<path class="nf" d="M50 50L${x.toFixed(1)} ${y.toFixed(1)}" stroke="#a9b8ae" stroke-width="1.600"/><path d="M${x.toFixed(1)} ${y.toFixed(1)}m-5 0h10m-8.500-3.500l7 7m0-7l-7 7m3.500-8.500v10" stroke="#fff" stroke-width="2" stroke-linecap="round" fill="none"/><circle class="nf" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="1.600" fill="#8a9a8e"/>`; }).join('')}`,
  map: '<path d="M46 56Q20 40 8 74q24 8 40-8z" fill="#d89a4a"/><path d="M54 56Q80 40 92 74q-24 8-40-8z" fill="#c8843a"/><path d="M44 60Q26 56 12 72M56 60q18-4 32 12" stroke="#8a5a24" stroke-width="2.500" fill="none"/><ellipse cx="44" cy="56" rx="9" ry="8" fill="#9a6a34"/><ellipse cx="57" cy="56" rx="9" ry="8" fill="#8a5a2a"/><path d="M50 50V24" stroke="#7a5a2a" stroke-width="4" stroke-linecap="round"/>',
  coc: '<ellipse cx="50" cy="52" rx="36" ry="32" fill="#8a5a34"/><path d="M20 42q30-20 60 0M18 56q32-14 64 0M26 70q24-10 48 0" stroke="#b98a5a" stroke-width="3" fill="none"/><g fill="#3d2616"><circle cx="42" cy="40" r="5"/><circle cx="58" cy="40" r="5"/><circle cx="50" cy="52" r="5"/></g>',
  bur: `<ellipse cx="50" cy="50" rx="20" ry="28" fill="#8f9a3c"/><g stroke="#6a7428" stroke-width="4" stroke-linecap="round" fill="none">${Array.from({ length: 14 }, (_, i) => { const a = (i / 14) * 6.283, x = 50 + Math.cos(a) * 20, y = 50 + Math.sin(a) * 28; return `<path d="M${x.toFixed(0)} ${y.toFixed(0)}l${(Math.cos(a) * 13).toFixed(0)} ${(Math.sin(a) * 12).toFixed(0)}"/>`; }).join('')}</g>`,
  che: '<path d="M34 62Q40 26 62 12M66 66Q64 34 62 12" stroke="#5f8a2c" stroke-width="4" fill="none"/><path d="M62 12q18-8 28 6-16 10-28-6z" fill="#6fae4a"/><circle cx="32" cy="70" r="17" fill="#d8302a"/><circle cx="68" cy="74" r="17" fill="#c02420"/><path d="M24 64q3-6 9-6M60 68q3-6 9-6" stroke="#ffb0a0" stroke-width="4" stroke-linecap="round" fill="none"/>',
  bal: '<path d="M50 10v14" stroke="#5f8a2c" stroke-width="5" stroke-linecap="round"/><path d="M50 22q26 14 22 42-6 24-22 28-16-4-22-28-4-28 22-42z" fill="#8fc45a"/><path d="M50 24v66M38 34q-6 28 6 54M62 34q6 28-6 54" stroke="#5f8a2c" stroke-width="3" fill="none"/>',
};
const seedSvg = (i: number, w = 130) => `<svg viewBox="0 0 100 100" width="${w}">${SEED_ART[SEEDS[i].id]}</svg>`;

interface Tri { phase: 'wait' | 'fly' | 'land' | 'flop' | 'up' | 'down'; k: number; t: number; id: CharId; ok: boolean; bad: '' | 'early' }
interface Shard { o: THREE.Group; at: THREE.Vector3 }
const DUR = [1.35, 1.6, 2.1], ARC = [2.6, 4.2, 3.4], WAIT = 1.7, DROPS = 150;

export class Side4 {
  seeds: THREE.Group[] = []; jars: THREE.Group[] = []; shards: Shard[] = []; tri: Sneeze[]; plants: { dry: THREE.Group; ok: THREE.Group; k: number }[] = []; can = new THREE.Group(); door = new THREE.Group(); bar_ = new THREE.Group();
  /** 三朵花长出来没有（0–1） */
  grow = 0; run: Tri | null = null; private spray: { t: number; k: number; mode: number } | null = null; private near = 0; private drops: THREE.Points; private dv: THREE.Vector3[] = []; private dl: number[] = []; private bow: THREE.Mesh; private mote: THREE.Mesh; private petals: THREE.InstancedMesh; private petalT = 99; private doorK = 0;
  /** 滑藤（ch4_vine.ts） */ vine: Vine; /** 花弹人（ch4_pop.ts） */ pop: Pop;
  constructor(private P: Ch4Play) {
    this.vine = new Vine(P); this.pop = new Pop(P); addPic({ jar: '<path d="M14 11h20v5l4 5v14c0 2-2 3-4 3H14c-2 0-4-1-4-3V21l4-5z" fill="#dff0ee" stroke="#5f7a78" stroke-width="2"/><path d="M12 5h24v7H12z" fill="#c98f4e"/><path d="M24 20c5 3 6 8 5 11-1 3-3 4-5 4s-4-1-5-4c-1-3 0-8 5-11z" fill="#8a5526"/>', can: '<path d="M14 14h20l2 22H12z" fill="#3f9a8c"/><path d="M34 20l10-9M41 8l6 6" stroke="#2d7468" stroke-width="4" stroke-linecap="round" fill="none"/><path d="M14 17C4 17 4 31 13 31" fill="none" stroke="#2d7468" stroke-width="4"/>', bounce: '<g fill="#f08ab4"><ellipse cx="12" cy="33" rx="9" ry="4"/><ellipse cx="36" cy="33" rx="9" ry="4"/></g><ellipse cx="24" cy="31" rx="10" ry="6" fill="#ffc838"/><path d="M24 22V6m-7 7l7-7 7 7" stroke="#cb3c18" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' });
    const hold = (o: THREE.Object3D) => { P.root.add(o); return o; };
    // 六颗种子：灰盒是小球，正式模型由 ch4_art.ts 换上
    const SC = [0xf4f0e0, 0xd89a4a, 0x8a5a34, 0x8f9a3c, 0xd8302a, 0x8fc45a]; SEEDS.forEach((s, i) => { const g = new THREE.Group(); hold(g); g.name = 'ch4_seed_' + s.id; P.mesh(new THREE.SphereGeometry(0.2, 12, 8), P.std(SC[i], SC[i], 0.2), 0, 0, 0, g); g.position.set(s.at[0], s.y, s.at[1]); this.seeds.push(g); });
    // 种子图书馆：两层小木架，六只玻璃罐
    P.box(LIB[0], 0.75, LIB[1], 0.55, 1.5, 2, 0x9a6a3c); P.col(LIB[0], 0.75, LIB[1], 0.6, 1.5, 2.1); for (let i = 0; i < 6; i++) { const g = new THREE.Group(); hold(g); g.position.set(LIB[0] - 0.12, i < 3 ? 1.24 : 0.72, LIB[1] - 0.62 + (i % 3) * 0.62); this.jars.push(g); }
    // 四块碎片
    const cg = P.track(new THREE.OctahedronGeometry(0.2, 0)), cm = P.track(new THREE.MeshStandardMaterial({ color: 0x9ff0e0, emissive: 0x35d0c0, emissiveIntensity: 1.1, roughness: 0.25, metalness: 0.1, flatShading: true })), ring = P.track(new THREE.TorusGeometry(0.36, 0.018, 6, 36)), rm = P.glow(0xbffff0, 0.55);
    for (const [x, y, z] of [[SHARD0[0], 0.95, SHARD0[1]], [LIB[0] - 0.9, 1.3, LIB[1] + 1.45], [NOOK[0] + 0.32, 0.85, NOOK[1]], [NEST[0], NEST[1] + 1, NEST[2]]] as const) { const o = new THREE.Group(), a = new THREE.Mesh(cg, cm), b = new THREE.Mesh(cg, cm), r = new THREE.Mesh(ring, rm); a.scale.set(0.8, 1.45, 0.42); b.scale.set(0.4, 0.75, 0.24); b.position.set(0.17, -0.1, 0.04); b.rotation.z = -0.5; r.rotation.x = Math.PI / 2; r.position.y = -0.34; o.add(a, b, r); P.keep(o); hold(o); this.shards.push({ o, at: new THREE.Vector3(x, y, z) }); }
    // 暗格：上面的拉杆、下面的小铁门
    this.bar_.position.set(LEVER[0], UP_Y + 0.75, LEVER[1]); hold(this.bar_); P.box(LEVER[0], UP_Y + 0.4, LEVER[1], 0.3, 0.8, 0.3, 0x5a6a6c); P.box(0, 0.4, 0, 0.08, 0.8, 0.08, 0xd84a3a, 0x5a1408, this.bar_); P.col(LEVER[0] + 0.4, UP_Y + 0.5, LEVER[1], 1.1, 1, 0.3, false); /* 一直接到栏杆：中间留缝的话人会被挤进去卡住 */
    this.door.position.set(NOOK[0] + 0.02, 0.2, NOOK[1] - 0.45); hold(this.door); P.box(0, 0.55, 0.45, 0.08, 1.1, 0.9, 0x6b7378, 0, this.door);
    // 喷水壶、六处蔫了的花
    this.can.position.set(CAN[0], 0.62, CAN[1]); hold(this.can); P.box(0, 0, 0, 0.3, 0.34, 0.24, 0x3f9a8c, 0, this.can); P.box(CAN[0], 0.22, CAN[1], 0.5, 0.44, 0.5, 0x9a6a3c); P.col(CAN[0], 0.3, CAN[1], 0.5, 0.6, 0.5);
    for (const q of THIRSTY) { const dry = new THREE.Group(), ok = new THREE.Group(); for (const g of [dry, ok]) { g.position.set(q.at[0], q.y, q.at[1]); hold(g); } P.box(0, 0.5, 0, 0.5, 0.3, 0.5, 0x9a8a4a, 0, dry); P.box(0, 0.65, 0, 0.6, 0.6, 0.6, 0xe88ab0, 0x5a1a34, ok); if (q.kind < 2) P.col(q.at[0], q.y + 0.35, q.at[1], 0.7, 0.7, 0.7); else P.col(q.at[0] + 0.62, (q.y > 5 ? UP_Y : 0) + 1, q.at[1], 0.4, 2, 0.4); this.plants.push({ dry, ok, k: 0 }); }
    // 水珠、彩虹
    { const g = P.track(new THREE.BufferGeometry()); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(DROPS * 3).fill(-99), 3)); const cv = document.createElement('canvas'); cv.width = cv.height = 32; const c = cv.getContext('2d')!, gr = c.createRadialGradient(16, 14, 2, 16, 16, 15); gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.45, 'rgba(190,236,250,.9)'); gr.addColorStop(1, 'rgba(120,200,230,0)'); c.fillStyle = gr; c.fillRect(0, 0, 32, 32); this.tex = new THREE.CanvasTexture(cv); this.drops = new THREE.Points(g, P.track(new THREE.PointsMaterial({ map: this.tex, size: 0.1, transparent: true, depthWrite: false }))); this.drops.frustumCulled = false; this.drops.visible = false; this.drops.renderOrder = 12; hold(this.drops); for (let i = 0; i < DROPS; i++) { this.dv.push(new THREE.Vector3()); this.dl.push(0); } }
    { const g = P.track(new THREE.RingGeometry(0.95, 1.25, 48, 6, 0.12, Math.PI - 0.24)), p = g.attributes.position as THREE.BufferAttribute, col = new Float32Array(p.count * 3), C = [0x8a5cff, 0x3f8cff, 0x35d07a, 0xffe14a, 0xff9a3a, 0xff4a4a, 0xff4a4a].map((h) => new THREE.Color(h)); for (let i = 0; i < p.count; i++) { const c = C[Math.round((Math.hypot(p.getX(i), p.getY(i)) - 0.95) / 0.05)] ?? C[0]; col.set([c.r, c.g, c.b], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(col, 3)); this.bow = new THREE.Mesh(g, P.track(new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }))); this.bow.renderOrder = 13; this.bow.visible = false; hold(this.bow); }
    // 三连弹：三朵花和瞭望台（会合、叫醒机器人以后才长出来）
    this.tri = TRI.map((q) => new Sneeze(P, q, 1.05, UP_Y)); for (const f of this.tri) f.g.visible = false;
    { const [x, y, z] = NEST; P.box(x, y - 0.1, z, 2.8, 0.2, 2.8, 0xa9784a); P.col(x, y - 0.1, z, 2.8, 0.2, 2.8, false); for (const s of [-1, 1]) { P.col(x + s * 1.35, y + 0.6, z, 0.1, 1.2, 2.8, false); P.col(x, y + 0.6, z + s * 1.35, 2.8, 1.2, 0.1, false); } }
    for (const [[x, y, z], h] of [[VINE_G.b, 1.5], [VINE_N.b, 1.4]] as const) P.col(x, y - h / 2 + 0.1, z, 0.2, h, 0.2, false); // 绑藤的两根木桩
    // 光之叶：叫醒机器人以后，能感应附近的碎片
    { const s = new THREE.Shape(); s.moveTo(0, -0.2); s.quadraticCurveTo(0.2, -0.02, 0, 0.26); s.quadraticCurveTo(-0.2, -0.02, 0, -0.2); this.mote = new THREE.Mesh(P.track(new THREE.ShapeGeometry(s, 10)), P.track(new THREE.MeshBasicMaterial({ color: new THREE.Color(1.05, 0.80, 0.16), side: THREE.DoubleSide, transparent: true, opacity: 0.95 }))); this.mote.visible = false; hold(this.mote); }
    // 种子集齐：满屋子飘花瓣
    { const s = new THREE.Shape(); s.moveTo(0, -0.09); s.quadraticCurveTo(0.09, 0, 0, 0.1); s.quadraticCurveTo(-0.09, 0, 0, -0.09); this.petals = new THREE.InstancedMesh(P.track(new THREE.ShapeGeometry(s, 5)), P.track(new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide, emissive: 0x4a2030 })), 260); const C = [0xf7a8c8, 0xffd36a, 0xffffff, 0xf08a6a]; for (let i = 0; i < 260; i++) this.petals.setColorAt(i, new THREE.Color(C[i % 4])); this.petals.frustumCulled = false; this.petals.visible = false; hold(this.petals); }
  }
  private tex: THREE.CanvasTexture;
  private get s() { return this.P.s.side; }
  /** 叫醒机器人以后：大家都在上面，可以慢慢逛 */
  private get late() { const s = this.P.s; return s.stage === 'sing' && s.sung; }
  private get below() { return this.P.local().y < 1.5; }
  /** 正在喷水、弹来弹去、滑藤：不能走动 */
  get hold() { return !!this.spray || this.vine.lead || this.pop.lead || (!!this.run && this.run.phase !== 'up'); }
  private get off() { const P = this.P, st = P.s.stage; return P.robot.inside || st === 'gate' || st === 'flood' || st === 'done'; }
  private once(k: string) { if (this.s.seen.includes(k)) return false; this.s.seen.push(k); this.P.save(); return true; }
  private here(id: CharId) { return this.P.g.squad.includes(id); }

  // ---------- 碎片 ----------
  private got(k: number) {
    const P = this.P, s = this.s; if (s.shards.includes(k)) return; P.g.leader.pickUp(this.shards[k].o); s.shards.push(k); P.save(); P.progress(); P.sfx('shard'); const n = s.shards.length; P.g.ui.toast(`岛之碎片：找到 ${n} 块，一共 4 块`, 2.6);
    P.then(n % 2 ? 'hanhan' : 'tangtuan', ['是岛之碎片！先收好。', '又一块！和刚才那块能拼上。', '第三块！还缺一个角。', '四块都齐了！拼成一片叶子啦！'][n - 1], 2.6); this.all();
  }
  private all() { const s = this.s; if (s.shards.length === 4 && s.filed.length === 6 && s.fed.length === 6 && s.triple && this.once('all')) { this.P.then('hanhan', '温室的秘密，全都找到啦！', 2.6); this.P.g.ui.toast('温室里的秘密，全都找到了！', 4); } }
  shardOn(k: number) { const P = this.P, s = this.s; if (s.shards.includes(k) || this.off) return false; return k === 0 ? P.past('valves') : k === 1 ? s.filed.length === 6 : k === 2 ? this.doorK > 0.6 : this.grow > 0.5; }

  // ---------- 种子图书馆 ----------
  private library(msg = '') {
    const P = this.P, s = this.s, i = s.found.find((x) => !s.filed.includes(x)); P.progress();
    if (i === undefined) { P.closePanel(); const n = 6 - s.filed.length; if (n) P.now('youyou', s.filed.length ? '还有空罐子呢，再到处找找！' : '六只空罐子，等着六颗不一样的种子。', 2.8); else P.now('youyou', '六颗都认全了！它们都会去旅行。', 2.4); return; }
    const S = SEEDS[i]; P.g.ui.clearLines(); if (!msg) { P.sfx('page'); P.now('youyou', `这是${S.name}的种子！`, 2); }
    P.panel(`种子图书馆 · ${s.filed.length + 1}/6 ${S.name}`, `<p class="q">${msg || '它怎么去远方旅行？'}</p><div class="fig ask sd">${seedSvg(i)}</div>${seen(S.look)}<div class="cards" style="grid-template-columns:repeat(4,1fr)">${WAYS.map((t, k) => `<button data-a="w${k}"><kbd class="kn">${k + 1}</kbd><svg viewBox="0 0 100 86">${WAY_ART[k]}</svg><span>${t}</span></button>`).join('')}</div><div class="row end"><button class="alt" data-a="close">等一下再说</button></div>`, { close: () => P.closePanel(), ...Object.fromEntries(WAYS.map((_, k) => ['w' + k, () => {
      if (k !== S.way) { P.sfx('soft'); this.library(['它没有翅膀，也没有小伞。', '它掉进水里，就沉下去了。', '动物不吃它，也钩不住毛。', '它不会自己裂开。'][k] + '再想想！'); return; }
      s.filed.push(i); P.save(); P.sfx('right'); P.closePanel(); P.now('youyou', S.tell, 2.8); P.g.ui.toast(`种子图书馆：${s.filed.length} 颗，一共 6 颗`, 2.2);
      if (s.filed.length === 6) { this.petalT = 0; P.sfx('win'); P.then('youyou', '集齐了！种在营地里，会开满花的。', 2.8); P.then('beibei', '好多花瓣……架子后面有东西在闪！', 2.6); this.all(); }
    }])) });
  }
  // ---------- 喷水壶 ----------
  private plant() { if (!this.s.can && this.s.seen.includes('dry')) return -1; const P = this.P; return THIRSTY.findIndex((q, i) => !this.s.fed.includes(i) && Math.abs(P.local().y - (q.y > 5 || q.kind !== 2 ? (q.y >= UP_Y ? UP_Y : 0) : 0)) < 1.6 && P.dist(q.at) < (q.kind === 2 ? 2.4 : 1.95)); }
  private water(k: number) {
    const P = this.P; this.spray = { t: 0, k, mode: this.s.mode }; const a = P.g.leader; if (k >= 0) a.faceTo(P.W(...THIRSTY[k].at)); P.sfx(['spray_mist', 'spray_rain', 'spray_jet'][this.s.mode]); P.progress(); this.dl.fill(0);
  }
  private watered(k: number, mode: number) {
    const P = this.P, s = this.s, q = THIRSTY[k];
    if (mode !== q.kind) { P.sfx('soft'); const T = [['', '水点太大了，小苗直摇头。', '水太猛了，小苗会倒的！'], ['雾太细了，土还是干干的。', '', '水柱把土冲出一个坑！'], ['雾飘不上去，它太高了。', '够不着，水都落下来了。', '']][q.kind][mode]; P.now('beibei', T, 2.2); P.then('beibei', '换一种水试试。', 1.8, 'side_q'); return; }
    s.fed.push(k); P.save(); P.sfx('bloom'); if (mode === 0) { this.bow.visible = true; this.bowT = 0; this.bow.position.set(q.at[0], q.y + 1.0, q.at[1]); } const n = s.fed.length; P.g.ui.toast(n === 6 ? '六处花都喝饱水了！' : `喝饱水的花：${n} 处，一共 6 处`, 2.2);
    P.now('beibei', q.kind === 0 ? '细细的雾，小苗最喜欢。看，彩虹！' : q.kind === 1 ? '土喝饱了，花也抬起头了。' : '水柱够得着！它开花了。', 2.4); if (n === 6) { P.then('beibei', '六处都开花了。我们也是小园丁啦！', 2.6); this.all(); }
  }
  private bowT = 9;
  // ---------- 滑藤、弹回来 ----------
  /** 领队抓住藤滑到花圃，镜头跟着；别的伙伴一个接一个跟下来（守着岗位的不动），派派和佑佑从外面绕到种子库 */
  private slide() {
    const P = this.P, w = P.g.active, ids = [w, ...P.g.squad.filter((id) => id !== w && !OUT.includes(id) && !P.posts.has(id))]; P.now('oudi', '抓紧藤条——滑下去喽！', 1.8); P.g.crumbs = [];
    this.vine.go(VINE_G, ids, SLIDE_TO, 0.85, () => { OUT.forEach((id, i) => P.place(id, [21.9, 1.2 + i * 2.4], Math.PI / 2)); P.g.crumbs = []; });
  }
  /** 站上喷嚏花，一个喷嚏弹回北平台；派派和佑佑从外面跑上来会合 */
  private bounceUp() {
    const P = this.P, w = P.g.active, ids = [w, ...P.g.squad.filter((id) => id !== w && !OUT.includes(id) && !P.posts.has(id))]; P.now('oudi', '一个接一个，弹回上面去！', 1.8); P.g.crumbs = []; OUT.forEach((id, i) => P.place(id, [3 + i * 1.2, -14.4], -Math.PI / 2));
    this.pop.go(ids, POP_TO, 1.75, () => { P.g.crumbs = []; OUT.forEach((id, i) => P.send(id, [-4.4 + i * 1.1, -16])); });
  }
  // ---------- 穹顶三连弹 ----------
  private triPost(at: XZ) { return [...this.P.posts].find(([, p]) => Math.hypot(p.at[0] - at[0], p.at[1] - at[1]) < 0.3)?.[0]; }
  private stand(k: number): XZ { const q = TRI[k]; return [q[0] + (k === 1 ? 1.25 : -1.25), q[1] + 0.5]; }
  private get win() { return this.s.tfails >= 3 ? 0.8 : 0.45; }
  private triE(): boolean {
    const P = this.P, w = P.g.active; if (!this.late || this.grow < 1 || this.pop.any) return false; const up = this.run?.phase === 'up';
    if (up) { this.down(); return true; }
    const d = TRI.map((q) => P.dist(q)), k = d.indexOf(Math.min(...d)); if (d[k] > 2) return false; const on = TRI.map((_, i) => this.triPost(this.stand(i))), miss = on.findIndex((x) => !x);
    if (miss < 0) { this.start(); return true; }
    if (P.posts.has(w)) return false; const j = on[k] ? miss : k, at = this.stand(j); P.post(w, { at, pose: 'push', look: TRI[j] }); P.progress(); P.sfx('step_w'); P.now(w, '这朵花交给我！', 1.6); const nx = P.g.squad.find((id) => !P.posts.has(id)); if (nx) P.sw(nx);
    if (on.filter(Boolean).length === 2) P.then('hanhan', '三朵花都有人挠了！现在这个人，走到花旁边。', 3); return true;
  }
  private start() { const P = this.P, w = P.g.active, f = this.tri[0]; if (P.posts.has(w)) { const nx = P.g.squad.find((id) => !P.posts.has(id)); if (nx) P.sw(nx); } const id = P.g.active; this.run = { phase: 'wait', k: 0, t: 0, id, ok: false, bad: '' }; P.pins.set(id, { p: P.W(TRI[0][0], TRI[0][1], f.top), yaw: 0 }); P.g.ui.clearLines(); P.now('oudi', '每次花鼓到最大，就按 F！连着三次！', 2.4); }
  private leap(k: number) {
    const P = this.P, R = this.run!; this.tri[k].burst(1); P.sfx('sneeze', { n: k + 1 }); P.pins.delete(R.id); R.phase = 'fly'; R.k = k; R.t = 0; R.ok = false; R.bad = ''; P.now(null, ['（阿嚏！）', '（阿——嚏！）', '（阿————嚏！！）'][k], 1.1);
    const to = k < 2 ? P.sh.world(TRI[k + 1][0], this.tri[k + 1].top, TRI[k + 1][1]) : P.sh.world(NEST[0] - 0.3, NEST[1] + 0.05, NEST[2] + 0.4); P.flyTo(R.id, to, DUR[k], ARC[k], () => { if (k === 2) this.arrive(); else { R.phase = 'land'; P.pins.set(R.id, { p: to, yaw: 0 }); } });
  }
  private flop() { const P = this.P, R = this.run!; this.tri[Math.min(2, R.k + (R.phase === 'wait' ? 0 : 1))].burst(0.3); P.sfx('soft'); this.s.tfails++; P.save(); P.pins.delete(R.id); const early = R.bad === 'early'; R.phase = 'flop'; P.fly(R.id, [1.2, -19.6], 0.8, 0.9, () => { this.run = null; P.now(R.id, early ? '早了一点点。再来！' : '晚了一点点。再来！', 1.8); if (this.s.tfails === 3) P.then('oudi', '我们挠慢一点，等你！', 2); }); }
  private arrive() {
    const P = this.P, R = this.run!; R.phase = 'up'; P.sfx('win'); P.g.actors[R.id].playOnce?.('cheer'); const first = !this.s.triple; this.s.triple = true; P.save(); P.progress(); P.bar(null, 0);
    if (first) { P.shot([-1.5, 9.2, -13.5], [-4, 11.5, -10], [5.4, 9.6, -20.6], 4.2); P.now(null, '（弹到了穹顶下面的瞭望台！）', 2.4); P.then('oudi', '三连弹！我们做到啦！', 2.2); P.then('youyou', '上面看得见整座岛吧？', 2); P.then('paipai', '听，远处那片林子里有风铃声。', 2.8); }
    this.all();
  }
  private down() { const P = this.P, R = this.run!; R.phase = 'down'; P.clearPosts(); if (P.g.active !== R.id) P.sw(R.id); this.vine.go(VINE_N, [R.id], [[3.3, -13.4]], 0.7, () => { this.run = null; }); }

  /** 正在三连弹：F 归这里管（主流程这时锁着别的键） */
  grab(key: 'F' | 'E'): boolean {
    const R = this.run; if (!R || R.phase === 'up') return false; if (key === 'E') { if (R.phase === 'wait') { this.P.pins.delete(R.id); this.P.place(R.id, [1.2, -19.6]); this.run = null; } return true; }
    if (R.phase === 'wait') { if (R.t > WAIT - this.win) this.leap(0); else this.P.now(null, '花还没鼓到最大', 0.8); return true; }
    if (R.phase === 'fly' && R.k < 2) { if (R.t > DUR[R.k] - this.win) R.ok = true; else if (R.t > 0.35) R.bad = 'early'; } else if (R.phase === 'land') this.leap(R.k + 1); return true;
  }
  private triTick(dt: number) {
    const P = this.P, R = this.run; if (!R) return; R.t += dt;
    if (R.phase === 'wait') { const u = R.t / WAIT, now = R.t > WAIT - this.win; P.bar(now ? '阿嚏！快按！' : '花在鼓气：阿……', Math.min(1, u), R.id, 'F', now); if (R.t > WAIT + this.win + 0.3) { R.t = 0; this.tri[0].burst(0.25); } }
    else if (R.phase === 'fly' && R.k < 2) { const now = R.t > DUR[R.k] - this.win && !R.ok; P.bar(R.ok ? '好！接着弹！' : now ? '阿嚏！快按！' : '飞起来啦！准备……', Math.min(1, R.t / DUR[R.k]), R.id, 'F', now); }
    else if (R.phase === 'land') { if (R.ok) this.leap(R.k + 1); else if (R.bad || R.t > DUR[R.k] + this.win) this.flop(); }
    else if (R.phase === 'flop' || R.phase === 'down') P.bar(null, 0); else if (R.phase === 'up' && P.local(P.g.actors[R.id]).y < 6) this.run = null;
  }

  // ---------- 按键 ----------
  e(): boolean {
    const P = this.P; if (this.off || this.hold) return this.hold;
    if (this.triE()) return true;
    if (P.past('valves') && this.below && P.dist(LIB) < 1.9) { this.library(); return true; }
    { const k = this.plant(); if (k >= 0) { if (!this.s.can) { this.once('dry'); P.now('beibei', '花都蔫了……哪里有喷水壶呢？', 2.4); } else this.water(k); return true; } }
    if (P.local().y > 2 && P.dist(LEVER) < 1.4 && !this.s.shards.includes(2)) {
      const w = P.g.active; if (P.posts.has(w)) { P.now(w, '我拉住了！快让下面的人去拿！', 1.8); return true; } const o = this.triPost([LEVER[0] - 0.7, LEVER[1]]); if (o) return true;
      P.post(w, { at: [LEVER[0] - 0.7, LEVER[1]], pose: 'hold', look: LEVER }); P.progress(); P.sfx('lever'); P.now(w, '我拉住这根杆子！', 1.6); P.then('jiaxun', P.past('valves') ? '下面的小铁门开了！谁去拿？' : '下面有扇小铁门在动……可是水还太高。', 2.8); return true;
    }
    if (this.below && P.dist(NOOK) < 1.5 && !this.s.shards.includes(2)) { if (this.shardOn(2)) this.got(2); else P.now('jiashuo', P.past('valves') ? '小铁门关着。上面好像有根杆子连着它。' : '小铁门泡在水里，打不开。', 2.8); return true; }
    if (this.late && !this.below && P.dist(SLIDE) < 1.5) { if (!this.pop.any) this.slide(); return true; }
    if (this.late && this.below && FLOWERS.some((f) => P.dist(f) < 2.8)) { if (!this.vine.any && !this.pop.any) this.bounceUp(); return true; } // 后面的人还没滑完，先等等
    return false;
  }
  /** 手里有壶、旁边没有别的事：随便喷着玩 */
  free(): boolean { if (!this.s.can || this.off || this.hold || this.P.busy) return false; this.water(-1); return true; }
  q(): boolean { const P = this.P; if (this.off || this.hold) return this.hold; if (this.s.can && this.plant() >= 0) { this.s.mode = (this.s.mode + 1) % 3; P.save(); P.sfx('tick'); P.g.ui.toast(`喷水壶：${MODES[this.s.mode]}`, 1.2); return true; } return false; }
  keys(k: [string, string][]) {
    const P = this.P, R = this.run; if (this.off) return; if (R) { if (R.phase !== 'up') k.length = 0; /* 站在花上不能走，只留 F */ if (R.phase === 'up') k.push(['E', '滑下去']); else if (R.phase !== 'flop' && R.phase !== 'down') k.push(['F', '挠花']); return; }
    const p = this.plant(); if (p >= 0) { if (this.s.can) k.push(['Q', `换成${MODES[(this.s.mode + 1) % 3]}`], ['E', `用${MODES[this.s.mode]}浇水`]); else k.push(['E', '看看花']); return; }
    if (P.past('valves') && this.below && P.dist(LIB) < 1.9) k.push(['E', '种子图书馆']);
    else if (P.local().y > 2 && P.dist(LEVER) < 1.4 && !this.s.shards.includes(2) && !P.posts.has(P.g.active)) k.push(['E', '拉住杆子']);
    else if (this.below && P.dist(NOOK) < 1.5 && !this.s.shards.includes(2)) k.push(['E', this.shardOn(2) ? '拿碎片' : '看看铁门']);
    else if (this.late && !this.below && !this.pop.any && P.dist(SLIDE) < 1.5) k.push(['E', '滑到下面']); else if (this.late && this.below && !this.vine.any && FLOWERS.some((f) => P.dist(f) < 2.8)) k.push(['E', '弹回上面']);
    else if (this.late && this.grow >= 1 && !this.below && TRI.some((q) => P.dist(q) < 2) && !P.posts.has(P.g.active)) k.push(['E', TRI.every((_, i) => this.triPost(this.stand(i))) ? '站到花上' : '守这朵花']);
  }
  /** 三连弹时按键条上的 F 什么时候亮 */
  fNow(): boolean | null { const R = this.run; return !R || R.phase === 'up' ? null : R.phase === 'wait' ? R.t > WAIT - this.win : R.phase === 'fly' ? R.k < 2 && !R.ok && R.t > DUR[R.k] - this.win : R.phase === 'land'; }
  /** 三连弹、在下面补找时，任务卡换成支线的 */
  task(): Task | null {
    const P = this.P; if (this.off || !this.late) return null; const R = this.run; if (R) return R.phase === 'up' ? { title: '穹顶瞭望台', tip: this.s.shards.includes(3) ? '按 [E] 滑下去' : '拿到碎片，再按 [E] 滑下去' } : { title: '穹顶三连弹', tip: '每次花鼓到最大，就按 [F]', n: [R.phase === 'wait' ? 0 : R.k + 1, 3, '弹'] };
    const n = TRI.filter((_, i) => this.triPost(this.stand(i))).length; if (n) return { title: '穹顶三连弹', tip: n < 3 ? '换个人，走到花旁按 [E]' : '走到花旁，按 [E] 站上去', n: [n, 3, '守花'] };
    return this.below ? { title: '在下面找一找', tip: '走到大粉花旁，按 [E] 弹回上面' } : null;
  }

  // ---------- 每帧 ----------
  update(dt: number, t: number) {
    const P = this.P, s = this.s, ui = P.g.ui;
    this.triTick(dt); this.look(dt, t); if (this.off) return;
    if (this.late && this.grow < 1) { this.grow = Math.min(1, this.grow + dt * 0.5); if (this.grow >= 1 && this.once('tri')) { P.then('youyou', '机器人浇了浇水……地上长出三朵喷嚏花！', 3); P.then('oudi', '三个人守三朵花，就能一直弹到穹顶！', 3); P.then('hanhan', '想回下面找找，就走到藤条那里滑下去。', 3); } }
    if (this.spray || P.panelOpen || P.busy) return; const p = P.local();
    SEEDS.forEach((q, i) => { if (!s.found.includes(i) && P.dist(q.at) < 1.4 && Math.abs(p.y + 0.6 - q.y) < 1.4) { P.g.leader.pickUp(this.seeds[i]); s.found.push(i); P.save(); P.progress(); P.sfx('pick'); P.now(q.who, q.get, 2.4); ui.toast(`找到一颗种子，一共 6 颗，找到 ${s.found.length} 颗`, 2.2); if (s.found.length === 1) P.then('hanhan', '种子库里有一排空罐子。都带过去吧！', 2.8); } });
    if (!s.can && P.past('drain') && p.y < 1.5 && P.dist(CAN) < 1.6) { s.can = true; P.save(); P.sfx('pick'); P.now('jiashuo', '一把喷水壶！壶嘴还能转三档。', 2.4); P.then('beibei', '有细雾、花洒和水柱。按 Q 就能换。', 2.8); }
    for (const k of [0, 1, 3]) { const h = this.shards[k]; if (this.shardOn(k) && P.dist([h.at.x, h.at.z]) < (k === 3 ? 1.5 : 1.15) && Math.abs(p.y - h.at.y + 0.6) < 1.4) this.got(k); }
    if ((this.near -= dt) <= 0 && !ui.busy()) { this.near = 0.5;
      if (!s.found.length && SEEDS.some((q, i) => !s.found.includes(i) && P.dist(q.at) < 5 && Math.abs(p.y + 0.6 - q.y) < 1.6) && this.once('seed')) P.then(this.here('jiashuo') ? 'jiashuo' : 'jiaxun', '那边有个小东西在发亮！', 2);
      else if (P.past('valves') && p.y < 1.5 && P.dist(LIB) < 5 && this.once('lib')) P.then('youyou', '这是种子图书馆！罐子上写着六个名字。', 2.8);
      else if (!s.can && !s.seen.includes('dry') && this.plant() >= 0 && this.once('dry')) P.then('beibei', '花都蔫了……哪里有喷水壶呢？', 2.4);
      else if (P.past('valves') && this.shardOn(0) && P.dist(SHARD0) < 6 && p.y < 1.5 && this.once('s0')) P.then('beibei', '苗床边上，有东西一闪一闪的。', 2.2); }
  }
  private look(dt: number, t: number) {
    const P = this.P, s = this.s, vis = !P.robot.inside, st = P.s.stage;
    this.seeds.forEach((g, i) => { const q = SEEDS[i], f = s.filed.includes(i), got = s.found.includes(i); g.visible = vis && (!got || f) && st !== 'gate' && st !== 'flood'; if (f) { const j = this.jars[i].position; g.position.copy(j); g.scale.setScalar(0.42); g.rotation.y = 0.6; } else { const w = i === 2 ? Math.max(0.18, P.sh.waterY + 0.08) : q.y; g.position.set(q.at[0], w + Math.sin(t * 1.6 + i) * (i === 2 ? 0.03 : 0.07), q.at[1]); g.scale.setScalar(1.15); g.rotation.y = t * 0.8 + i; } });
    const held = this.triPost([LEVER[0] - 0.7, LEVER[1]]); this.doorK += (((held && P.manned(held) && P.past('valves')) || s.shards.includes(2) ? 1 : 0) - this.doorK) * Math.min(1, dt * 3); this.door.rotation.y = -this.doorK * 1.5; this.bar_.rotation.z = (held ? 1 : 0) * 0.7;
    this.shards.forEach((h, k) => { h.o.visible = vis && this.shardOn(k); if (h.o.visible) { h.o.position.set(h.at.x, h.at.y + Math.sin(t * 1.7 + k) * 0.06, h.at.z); h.o.rotation.y = t * 1.1 + k; } });
    this.plants.forEach((p, i) => { const on = s.fed.includes(i); p.k += ((on ? 1 : 0) - p.k) * Math.min(1, dt * 2.4); const e = p.k; p.dry.visible = vis && e < 0.6; p.ok.visible = vis && e > 0.05; p.dry.scale.set(1, Math.max(0.05, 1 - e * 1.5), 1); const b = e + Math.sin(Math.min(1, e) * Math.PI) * 0.18; p.ok.scale.setScalar(Math.max(0.01, b)); });
    // 喷水壶：没拿时放在木箱上；喷水时在手里
    { const a = P.g.leader, S = this.spray; this.can.visible = vis && (!s.can ? P.past('drain') : !!S); if (S) { const q = P.local(a), y = a.yaw; this.can.position.set(q.x + Math.sin(y) * 0.42 - Math.cos(y) * 0.16, q.y + 0.66, q.z + Math.cos(y) * 0.42 + Math.sin(y) * 0.16); this.can.rotation.y = y - Math.PI / 2; } else if (!s.can) { this.can.position.set(CAN[0], 0.62 + Math.abs(Math.sin(t * 2)) * 0.03, CAN[1]); this.can.rotation.y = 2.4; } }
    this.tickSpray(dt);
    // 彩虹朝着镜头
    if (this.bow.visible) { this.bowT += dt; const c = (window as any).__qhd?.camera as THREE.Camera | undefined, O = P.sh.world(0, 0, 0); if (c) this.bow.rotation.y = Math.atan2(c.position.x - O.x - this.bow.position.x, c.position.z - O.z - this.bow.position.z); (this.bow.material as THREE.MeshBasicMaterial).opacity = Math.min(1, this.bowT * 1.5) * Math.max(0, 1 - (this.bowT - 3) / 1.5) * 0.55; if (this.bowT > 4.6) this.bow.visible = false; }
    // 三朵花：长出来、鼓起来
    this.tri.forEach((f, i) => { const g = Math.max(0, Math.min(1, this.grow * 1.6 - i * 0.3)); f.g.visible = vis && g > 0.02; f.g.scale.setScalar(Math.max(0.01, g + Math.sin(g * Math.PI) * 0.15)); const R = this.run, k = R ? (R.phase === 'wait' ? (i === 0 ? R.t / WAIT : 0) : (R.phase === 'fly' || R.phase === 'land') && i === R.k + 1 ? R.t / DUR[R.k] : 0) : 0; f.t = k ? 2.4 * Math.min(1.05, k) : -0.6; f.anim(dt); });
    // 光之叶：朝着最近的碎片飘
    { const p = P.local(); let best = -1, bd = 14; if (this.late && !this.hold && !P.busy) for (const k of [0, 1, 2, 3]) if (!s.shards.includes(k) && (k !== 1 || s.filed.length === 6)) { const h = this.shards[k].at, d = Math.hypot(h.x - p.x, h.z - p.z); if (d < bd) { bd = d; best = k; } } const m = this.mote; m.visible = vis && best >= 0; if (m.visible) { const h = this.shards[best].at, a = Math.atan2(h.x - p.x, h.z - p.z), b = 1 + Math.max(0, Math.sin(t * (3 + 40 / (bd + 3)))) * 0.45; m.position.lerp(new THREE.Vector3(p.x + Math.sin(a) * 0.75, p.y + 1.75 + Math.sin(t * 2) * 0.06, p.z + Math.cos(a) * 0.75), Math.min(1, dt * 5)); m.rotation.set(0.9, a, 0); m.scale.setScalar(b * 0.42); } }
    // 飘花瓣
    if (this.petalT < 12) { this.petalT += dt; this.petals.visible = vis; const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), S = new THREE.Vector3(), k = Math.min(1, this.petalT) * Math.max(0, Math.min(1, (12 - this.petalT) / 2)); for (let i = 0; i < 260; i++) { const a = i * 2.399, r = Math.sqrt(i / 260) * 9, u = (this.petalT * (0.10 + (i % 7) * 0.012) + (i * 0.618) % 1) % 1; V.set(LIB[0] - 7 + Math.cos(a + this.petalT * 0.2) * r, 6 - u * 6, LIB[1] + Math.sin(a + this.petalT * 0.2) * r * 0.62); Q.setFromEuler(E.set(t * 1.7 + i, i, t * 1.3 + i * 2)); this.petals.setMatrixAt(i, M.compose(V, Q, S.setScalar(k * 1.2))); } this.petals.instanceMatrix.needsUpdate = true; } else this.petals.visible = false;
  }
  private tickSpray(dt: number) {
    const S = this.spray, A = this.drops.geometry.attributes.position as THREE.BufferAttribute; let live = false;
    if (S) {
      S.t += dt; const P = this.P, a = P.g.leader, c = this.can.position, y = a.yaw, f = new THREE.Vector3(Math.sin(y), 0, Math.cos(y)), o = new THREE.Vector3(c.x + f.x * 0.3, c.y + 0.16, c.z + f.z * 0.3), rate = [150, 170, 120][S.mode] * dt;
      if (S.t < 1.25) for (let n = Math.floor(rate + Math.random()), i = 0; n > 0 && i < DROPS; i++) if (this.dl[i] <= 0) { n--; const j = () => Math.random() - 0.5; if (S.mode === 0) { this.dv[i].set(f.x * 1.6 + j() * 1.3, 0.5 + j() * 0.9, f.z * 1.6 + j() * 1.3); this.dl[i] = 0.9; } else if (S.mode === 1) { this.dv[i].set(f.x * 1.9 + j() * 1.1, 1.3 + j() * 0.5, f.z * 1.9 + j() * 1.1); this.dl[i] = 0.75; } else { const hi = S.k >= 0 && THIRSTY[S.k].kind === 2, d = hi ? Math.max(0.6, P.dist(THIRSTY[S.k].at)) : 3, vy = hi ? 7.6 : 3.4; this.dv[i].set(f.x * d * (hi ? 1.55 : 1.2) + j() * 0.12, vy + j() * 0.2, f.z * d * (hi ? 1.55 : 1.2) + j() * 0.12); this.dl[i] = hi ? 0.95 : 0.8; } A.setXYZ(i, o.x, o.y, o.z); }
      if (S.t > 1.7) { this.spray = null; if (S.k >= 0) this.watered(S.k, S.mode); }
      (this.drops.material as THREE.PointsMaterial).size = [0.05, 0.1, 0.13][S.mode];
    }
    for (let i = 0; i < DROPS; i++) if (this.dl[i] > 0) { live = true; this.dl[i] -= dt; const v = this.dv[i]; v.y -= (this.s.mode === 0 ? 0.8 : 9.8) * dt; if (this.dl[i] <= 0) A.setXYZ(i, 0, -99, 0); else A.setXYZ(i, A.getX(i) + v.x * dt, A.getY(i) + v.y * dt, A.getZ(i) + v.z * dt); }
    this.drops.visible = live; if (live) A.needsUpdate = true;
  }
  /** 读档：摆成存档里的样子 */
  restore() { const s = this.s; if (this.late) this.grow = s.seen.includes('tri') ? 1 : 0; this.plants.forEach((p, i) => { p.k = s.fed.includes(i) ? 1 : 0; }); if (s.shards.includes(2)) this.doorK = 1; this.run = null; }
  /** 笔记第 3 页用 */
  html() {
    const s = this.s, n = s.shards, row = (p: string, name: string, got: number, all: number, tip: string) => `<div class="col">${pic(p)}<div><b>${name}</b><span class="pp2" role="img" aria-label="${got}/${all}">${Array.from({ length: all }, (_, i) => `<i class="${i < got ? 'on' : ''}"></i>`).join('')}</span><div>${phrases(tip)}</div></div></div>`;
    return row('jar', '种子图书馆', s.filed.length, 6, s.filed.length === 6 ? '六颗都认全了！' : s.found.length === 6 ? '都带到种子库的罐子那里。' : '上面有 3 颗，下面有 3 颗。') + row('can', '喷水壶', s.fed.length, 6, s.fed.length === 6 ? '六处都开花了！' : s.can ? '小苗、花盆、高花篮，要用不同的水。' : '水退了一些，花圃边上能找到壶。')
      + row('gem', '岛之碎片', n.length, 4, !n.includes(0) ? '苗床边上有一块。' : !n.includes(1) ? '种子图书馆集齐了，会出现一块。' : !n.includes(2) ? '一个人拉杆子，另一个人去铁门。' : !n.includes(3) ? '最高的那块，在穹顶下面。' : '四块都齐了！') + row('bounce', '穹顶三连弹', s.triple ? 1 : 0, 1, s.triple ? '弹到瞭望台了！' : '叫醒机器人以后，再来找三朵花。');
  }
  dispose() { this.vine.dispose(); this.pop.dispose(); this.run = null; this.petals.dispose(); this.tex.dispose(); }
}
