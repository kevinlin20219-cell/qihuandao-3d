// L12：天亮了。光之叶回到树上，整座岛一处一处亮起来 → 笔记石、旧合影 → 八个人合影（能重拍、能存成图片）→ 八张片尾卡片 → 通关后随便逛，还能回天上滑树根。
import * as THREE from 'three';
import { CHARS, type CharId } from '../data/characters';
import { option, type Task } from '../ui2/ui2';
import type { Ch7Play } from './chapter7_play';
import { ALL, CAMERA, CROWN, FRONT, NOTE, PHOTO, PIT, SEATS, SEAT_OF, SLIDE, type XZ } from './ch7_layout';
import type { Part, Step } from './ch7_state';
import { face } from './ch7_pairs';
import { reach } from './ch3_pose';

/** 在哪里拍：地面上，还是树顶上（支线） */
interface Spot { c: XZ; f: 1 | -1; cam: [number, number, number]; look: [number, number, number] }
const SPOTS: Record<'ground' | 'crown', Spot> = { ground: { c: PHOTO, f: 1, cam: [PHOTO[0] + 0.5, 0.95, PHOTO[1] - 5.8], look: [PHOTO[0] + 0.25, 2.7, PHOTO[1]] }, crown: { c: [CROWN.at[0], CROWN.at[1] - 1.1], f: -1, cam: [0.3, CROWN.y + 1.75, CROWN.at[1] + 3.35], look: [0, CROWN.y + 1.05, CROWN.at[1] - 1.1] } };
const FOUR: CharId[] = ['tangtuan', 'paipai', 'hanhan', 'jiaxun'];
/** 合影站位：高的在后面，矮的在前面；背后是金色的大树 */
const LINE: Record<CharId, XZ> = { tangtuan: [1.75, 0.75], hanhan: [0.6, 0.75], jiaxun: [-0.6, 0.75], paipai: [-1.75, 0.75], beibei: [2.3, -0.3], youyou: [1.15, -0.3], oudi: [0, -0.3], jiashuo: [-1.15, -0.3] };
/** 片尾：每人在前面某一章最亮的那一刻 */
export const END: [CharId, string, string][] = [['tangtuan', '第四章', '「我抬不动，你们帮帮我。」'], ['hanhan', '第七章', '「准备好了吗？」'], ['paipai', '第七章', '「它只是太累了。」'], ['youyou', '第六章', '「少一个人，就不算到。」'], ['beibei', '第五章', '「大树在唱歌，你们听。」'], ['oudi', '第三章', '「我来踢！」'], ['jiaxun', '第六章', '「抓住了，弟弟！」'], ['jiashuo', '第四章', '「我是小小检修员！」']];
export class Dawn implements Part {
  stages: Part['stages'] = ['done']; private leaves: THREE.InstancedMesh; private fly = -1; private far = 0; private mode: 'free' | 'pose' | 'count' | 'shot' = 'free'; private poseK = 0; private spot: 'ground' | 'crown' = 'ground'; private cnt = 0; private img = ''; private hands: THREE.Mesh; tour = false; private M = new THREE.Object3D(); private flash = 0;
  constructor(private P: Ch7Play) {
    const g = P.track(new THREE.SphereGeometry(0.22, 8, 6)); this.leaves = new THREE.InstancedMesh(g, P.glow(0xffe07a), 8); this.leaves.frustumCulled = false; this.leaves.visible = false; P.group('land').add(this.leaves); this.hands = P.mesh(new THREE.TorusGeometry(0.5, 0.03, 6, 20), P.glow(0xffd257, 0.9), NOTE[0], 0.08, NOTE[1]); this.hands.rotation.x = Math.PI / 2;
  }
  restore() {
    const P = this.P, s = P.s; this.mode = 'free'; this.spot = 'ground'; this.tour = false; P.side.restore(); this.far = s.dawn ? 1 : 0; P.sh.far(this.far); if (s.stage !== 'done') return; P.root.position.y = 0; P.clearPosts(); P.world('ground'); P.sproutAt = 'off'; P.sh.treeY(0, true); SEAT_OF.forEach((_, i) => P.sh.seat(i, 2)); 
    if (!s.dawn) { P.setSquad(FOUR, 'tangtuan'); this.rise(); return; } P.sh.shine(1, true); this.line(); P.setSquad(FOUR, 'tangtuan'); P.resetCam(); if (s.over) { if (s.side.sky) this.move(true); return; } P.then('hanhan', s.stone ? '来，一起拍张照吧！' : '树根那边，好像有一块石头。', 2.4);
  }
  /** 大家散开站在树前面 */
  private line() { const P = this.P; FOUR.forEach((id, i) => P.place(id, [[0, 53.6], [1.3, 54], [-1.3, 54], [-0.4, 55.2]][i] as XZ, Math.PI)); (['youyou', 'beibei', 'oudi', 'jiashuo'] as CharId[]).forEach((id, i) => P.place(id, [[-2.5, 52.6], [2.6, 52.7], [3.5, 51.5], [-3.4, 51.3]][i] as XZ, i % 2 ? -2 : 2)); }
  /** 太阳出来：光之叶飞回树上，全岛亮起来 */
  private rise() {
    const P = this.P, s = P.s; P.g.ui.clearLines(); this.fly = 0; P.snd.glow(); P.shot([10, 2.6, 76], [13, 5.4, 82], [0, 9, 62], 6); P.play([[0.4, () => P.now('beibei', '光之叶，自己飞起来了！', 2)], [3, () => { P.sh.shine(1); P.now('jiashuo', '它们回到树上了！', 1.8); }], [5.9, () => { this.far = 0.01; P.snd.glow(); P.shot([0, 30, 104], [6, 26, 98], [10, 8, 20], 7.8); P.now('jiaxun', '灯塔亮了！温室亮了！', 2.2); }], [8.6, () => P.now('youyou', '樱花林，雪山……全都亮了！', 2.4)], [11, () => P.now('youyou', '小苗也在，就长在大树旁边！', 2.4)], [13.6, () => { this.line(); P.shot([1.8, 1.5, 49.6], [0.6, 1.5, 49.2], [0, 1.1, 54], 3); P.now('hanhan', '天亮了。', 1.8); }], [16.5, () => { s.dawn = true; P.save(); this.restore(); }]]);
  }
  private readStone() {
    const P = this.P, s = P.s; P.panel('最后一块笔记石', `<p class="q">「如果你们读到这里，说明你们是一起来的。」</p><p>这些字，和羊皮书上的一样。</p><div class="row end"><button data-a="turn">看看石头背面</button></div>`, { turn: () => { P.panel('石头背面', `<p class="q">八个小手印，和一张旧合影。</p>${oldPhoto()}<div class="row end"><button data-a="ok">把手放上去比一比</button></div>`, { ok: () => { P.closePanel(); s.stone = true; P.save(); P.progress(); P.talk([['jiashuo', '这个人好像我爸爸！', 2.2], ['jiaxun', '你看谁都像爸爸。', 1.8], ['oudi', '哈哈哈哈！', 1.2], ['paipai', '嘘，小云还在我帽子上睡呢。', 2.4], ['youyou', '以前也有八个人，来过这里。', 2.4], ['jiaxun', '我们也拍一张吧。我去拿掌机！', 2.4]]); } }, 'fine'); } }, 'fine');
  }
  e() {
    const P = this.P, s = P.s; if (s.stage !== 'done') return false; if (this.mode === 'free' && P.side.e()) return true; if (P.side.busy) return false; if (this.tour) { if (P.dist(SLIDE) < 2) { this.goTour(false); return true; } return false; } if (P.dist(NOTE) < 2) { this.readStone(); return true; } if (P.dist(CAMERA) < 2) { if (!s.stone) { P.now(P.g.active, '先看看树根那边的石头吧。', 2); return true; } this.pose(); return true; }
    if (s.over && P.dist(PIT) < 9.6) { this.goTour(true); return true; } return false;
  }
  q() { return this.mode === 'free' && this.P.side.q(); }
  key() { return this.mode === 'free' && this.P.side.key(); }
  /** 身边有什么能按 E 的（支线要用） */
  near(): 'slide' | 'stone' | 'camera' | 'tree' | null { const P = this.P; if (this.tour) return P.dist(SLIDE) < 2 ? 'slide' : null; return P.dist(NOTE) < 2 ? 'stone' : P.dist(CAMERA) < 2 ? 'camera' : P.dist(PIT) < 9.6 ? 'tree' : null; }
  /** 换到天上、地面：站好位置 */
  private move(up: boolean) { const P = this.P; this.tour = up; P.s.side.sky = up; P.save(); P.world(up ? 'sky' : 'ground'); P.sh.shine(1, true); if (up) { P.gather(ALL, { ...FRONT, youyou: [-4.4, -20.7], beibei: [-4.9, -22.6], oudi: [5.6, -24.6] }); P.sproutAt = 'bed'; } else { P.sh.treeY(0, true); this.line(); P.sproutAt = 'off'; } P.setSquad(FOUR, FOUR[0]); P.resetCam(); P.look7.set('gold', true); }
  /** 从树顶滑下来 */
  land() { this.move(false); }
  /** 拍一张：在哪里 */
  shoot(at: 'ground' | 'crown') { this.spot = at; this.pose(); }
  /** 通关以后：回天上逛一圈，再滑下来 */
  private goTour(up: boolean) { const P = this.P; P.g.ui.fade(true); P.g.ui.clearLines(); P.snd.creak(); if (P.side.light) P.side.toggle(); P.play([[0.7, () => { this.move(up); P.g.ui.fade(false); P.then(up ? 'oudi' : 'jiashuo', up ? '再滑一次！再滑一次！' : '哇——好快！', 2); }]]); }
  // ---- 合影 ----
  private pose() { const P = this.P, T = ['大家一起跳起来', '举高双手', '站得整整齐齐']; P.g.ui.clearLines(); for (const id of ALL) { const { c, f } = SPOTS[this.spot], at: XZ = [c[0] + LINE[id][0] * f, c[1] + LINE[id][1] * f]; P.post(id, { at, pose: 'idle', look: [at[0] * 0.8, c[1] - 6.6 * f] }); P.place(id, at, f > 0 ? Math.PI : 0); P.g.actors[id].holding = true; } this.mode = 'pose'; P.panel('一起拍张照', `<p class="q">大家想怎么站？</p>${T.map((t, i) => option('p' + i, i + 1, t)).join('')}`, { ...Object.fromEntries(T.map((_, i) => ['p' + i, () => { this.poseK = i; P.closePanel(); this.mode = 'count'; this.cnt = 0; if (this.spot === 'crown') P.now('jiaxun', '我把掌机放在栏杆上了！', 1.8); else P.now('jiaxun', '我把掌机放在石头上了！', 1.8); P.then('jiaxun', '倒数三下，按 F！', 1.8); }])), close: () => { P.closePanel(); this.mode = 'free'; P.clearPosts(); } }, 'fine'); }
  f() { const P = this.P; if (this.mode !== 'count' || this.cnt > 0) return false; P.g.ui.clearLines(); this.cnt = 0.01; P.play([[0, () => { P.now('jiaxun', '三！', 0.8); P.snd.beat(false); }], [0.85, () => { P.now('jiaxun', '二！', 0.8); P.snd.beat(false); }], [1.7, () => { P.now('jiaxun', '一！', 0.8); P.snd.beat(true); }], [2.5, () => { P.g.ui.clearLines(); this.mode = 'shot'; }]]); return true; }
  /** 把这一帧画下来，变成照片 */
  private snap() {
    const P = this.P, q = (window as any).__qhd; P.snd.shutter(); this.flash = 0.3; try { if (q?.composer && !(window as any).__qhdNoRender) { q.composer.render(); const src = q.renderer.domElement as HTMLCanvasElement, cv = document.createElement('canvas'); cv.width = 960; cv.height = 640; const c = cv.getContext('2d')!; c.fillStyle = '#fffdf5'; c.fillRect(0, 0, 960, 640); const w = 912, h = 540, r = Math.max(w / src.width, h / src.height); c.save(); c.beginPath(); c.rect(24, 24, w, h); c.clip(); c.drawImage(src, 24 + (w - src.width * r) / 2, 24 + (h - src.height * r) / 2, src.width * r, src.height * r); c.restore(); c.fillStyle = '#6b4c3a'; c.font = '700 34px "QHD Round", sans-serif'; c.textAlign = 'center'; c.fillText('奇幻岛　八个人，一个也不少', 480, 612); this.img = cv.toDataURL('image/jpeg', 0.9); } } catch { this.img = ''; }
    this.mode = 'free'; this.cnt = 0; if (this.spot === 'crown') P.s.side.pic = true; else P.s.photo = true; P.save(); this.album();
  }
  private album(saved = false) { const P = this.P; P.panel('拍好了！', `<div class="fig" style="text-align:center">${this.img ? `<img alt="八个人的合影" src="${this.img}" style="max-width:100%;max-height:calc(300px*var(--u));border-radius:6px">` : '<p class="q">咔嚓！大家都笑了。</p>'}</div>${saved ? '<p class="sm">没有存下来？在照片上按右键，选「存储图像」。</p>' : ''}<div class="row end"><button class="alt" data-a="again">再拍一张</button>${this.img ? '<button class="alt" data-a="save">存成图片</button>' : ''}<button data-a="ok">就要这张</button></div>`, { again: () => { P.closePanel(); this.pose(); }, save: () => { const a = document.createElement('a'); a.href = this.img; a.download = '奇幻岛合影.jpg'; document.body.appendChild(a); a.click(); a.remove(); this.album(true); }, ok: () => { if (this.spot === 'ground') { this.cards(0); return; } P.closePanel(); P.clearPosts(); P.progress(); P.then('paipai', '木台中间，有一个圆圆的孔。', 2.2); P.then('jiashuo', '投影灯，正好放得进去！', 2.2); } }, 'fine'); }
  /** 片尾：八张卡片，一次四张 */
  private cards(p: number) { const P = this.P, L = END.slice(p * 4, p * 4 + 4); P.panel('奇幻岛的八个人', `<div class="cards tx" style="grid-template-columns:repeat(2,1fr)">${L.map(([id, ch, t]) => `<div class="nt" style="display:flex;align-items:center;gap:calc(12px*var(--u));font-size:calc(18px*var(--u))">${face(id, 58)}<span><b>${CHARS[id].name}</b>　${ch}<br>${t}</span></div>`).join('')}</div><div class="row end"><button data-a="next">${p ? '谢谢你们' : '还有四个人'}</button></div>`, { next: () => { if (!p) { this.cards(1); return; } P.closePanel(); P.clearPosts(); P.s.over = true; P.save(); P.progress(); P.result(); } }, 'fine'); }
  update(dt: number, t = 0) {
    const P = this.P; if (this.mode === 'free') P.side.update(dt, t); if (this.mode === 'count' || this.mode === 'shot') { const q = SPOTS[this.spot]; P.view(new THREE.Vector3(...q.cam), new THREE.Vector3(...q.look)); if (this.mode === 'shot') this.cnt += dt; } this.flash = Math.max(0, this.flash - dt);
  }
  late() { const P = this.P; if (P.s.stage !== 'done') return; P.side.late(); if (this.mode === 'count' || this.mode === 'shot') for (const id of ALL) { const a = P.g.actors[id], h = a.def.height; if (this.poseK === 0 && this.mode === 'shot') a.root.position.y += this.lift; if (this.poseK < 2 && this.cnt > 0 && a.model) { P.keepPose(id); a.model.updateWorldMatrix(true, true); for (const s of [-1, 1] as const) { const c = Math.cos(a.yaw), n = Math.sin(a.yaw); reach(a, s > 0 ? 'Left' : 'Right', new THREE.Vector3(a.root.position.x + c * s * h * 0.3 + n * 0.06, a.root.position.y + h * 1.12, a.root.position.z - n * s * h * 0.3 + c * 0.06)); } } } if (this.mode === 'shot' && this.cnt > 0.12) this.snap(); }
  /** 拍照那一下大家跳多高 */
  get lift() { return this.mode === 'shot' && this.poseK === 0 ? 0.26 : 0; }
  locked() { return this.mode !== 'free' || this.P.side.locked(); }
  help(st: Step) { this.P.side.help(st); }
  /** 别的段落里，走到东西旁边按 E 没有用时：什么也不发生 */
  free() { const P = this.P; if (P.s.stage === 'done') return; const T: Partial<Record<CharId, string>> = { oudi: '这里没有东西。', jiashuo: '这里没有机关。' }; if (!P.g.ui.busy()) P.now(P.g.active, T[P.g.active] ?? '这里没有要做的事。', 1.2); }
  anim(dt: number, t: number) {
    const P = this.P, s = P.s; P.side.anim(dt, t); if (this.far > 0 && this.far < 1) { this.far = Math.min(1, this.far + dt * 0.16); P.sh.far(this.far); } this.hands.visible = s.stage === 'done' && s.dawn && !s.stone; this.hands.scale.setScalar(1.5 + Math.sin(t * 3) * 0.1);
    this.leaves.visible = this.fly >= 0 && P.sh.place === 'ground'; if (this.fly >= 0) { this.fly += dt * 0.27; SEATS.forEach((q, i) => { const u = Math.max(0, Math.min(1, this.fly * 1.5 - i * 0.06)), e = u * u * (3 - 2 * u), a = i * 0.785 + e * 5, r = 9.2 * (1 - e) + 2.4; this.M.position.set(PIT[0] + Math.sin(a + 0.39) * r * (1 - e) + (q[0] - PIT[0]) * 0.1 * e, 1.4 + e * 17, PIT[1] + Math.cos(a + 0.39) * r * (1 - e)); this.M.scale.setScalar(u >= 1 ? 0.01 : 1.2 + Math.sin(t * 5 + i) * 0.2); this.M.updateMatrix(); this.leaves.setMatrixAt(i, this.M.matrix); }); this.leaves.instanceMatrix.needsUpdate = true; if (this.fly > 1.2) this.fly = -1; }
  }
  step(): Step { const s = this.P.s; return !s.dawn ? 'watch' : this.mode === 'count' ? 'd_photo' : !s.stone ? 'd_stone' : !s.over ? 'd_photo' : this.P.side.step(); }
  target(st: Step): XZ | null { return st === 'd_stone' ? NOTE : st === 'd_photo' ? CAMERA : this.P.side.target(st); }
  task(st: Step): Task {
    const P = this.P; if (st === 'watch' && !P.side.busy) return { title: '天亮了', tip: '看看我们的岛' }; if (this.mode === 'count') return { title: '一起拍张照', tip: '倒数拍照，按 [F]' }; if (st === 'd_stone') return { title: '树根下有一块石头', tip: P.dist(NOTE) < 2 ? '看看石头，按 [E]' : '走到大树根旁边' }; if (st === 'd_photo') return { title: '一起拍张照', tip: P.dist(CAMERA) < 2 ? '放好掌机，按 [E]' : '走到平平的石头旁' };
    { const T = P.side.task(st); if (T) return T; } return this.tour ? { title: '在天上逛逛', tip: P.dist(SLIDE) < 2 ? '从树根滑下去，按 [E]' : '想回去，就走到弯树根旁' } : { title: '奇幻岛亮了', tip: P.dist(PIT) < 9.6 ? '爬上大树看看，按 [E]' : '随便走走吧' };
  }
  fNow() { return this.mode === 'count' && this.cnt === 0; }
  keys(k: [string, string][]) { const P = this.P, s = P.s; if (this.mode === 'count') { k.push(['F', '倒数']); return; } if (this.mode === 'free') { const n = k.length; P.side.keys(k); if (P.side.busy || k.slice(n).some(([a, b]) => a === 'E' && b !== '换图案')) return; } if (this.tour) { if (P.dist(SLIDE) < 2) k.push(['E', '滑下去']); return; } if (P.dist(NOTE) < 2) k.push(['E', '看石头']); else if (P.dist(CAMERA) < 2) k.push(['E', '拍照']); else if (s.over && P.dist(PIT) < 9.6) k.push(['E', '爬上大树']); }
}
/** 旧合影：八个孩子站在同一个地方，脸已经看不清了 */
const oldPhoto = () => `<div class="fig"><svg viewBox="0 0 300 170" width="300"><rect x="6" y="6" width="288" height="158" rx="4" fill="#e9dcc0" stroke="#b59a6a" stroke-width="4"/><rect x="18" y="18" width="264" height="122" fill="#cdb98f"/><path d="M150 26c44 0 74 18 74 40s-34 30-74 30-74-8-74-30 30-40 74-40z" fill="#b19a68"/><path d="M142 90h16v36h-16z" fill="#8f7748"/>${[...Array(8)].map((_, i) => { const x = 48 + i * 29, h = [44, 36, 40, 33, 38, 34, 42, 30][i]; return `<g fill="#8a7347"><circle cx="${x}" cy="${134 - h}" r="8.500" fill="#d9c79c"/><path d="M${x - 9} 138v-${h - 14}q9-9 18 0v${h - 14}z"/></g>`; }).join('')}<path d="M20 20l40 26M240 18l38 34" stroke="#e9dcc0" stroke-width="2" opacity=".6"/></svg></div>`;
