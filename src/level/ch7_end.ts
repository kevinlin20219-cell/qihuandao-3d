// 全部旅途的结束动画（用户 2026-12-30）：树冠的灯点亮以后转场进来。
// 夜里八个人坐着看图案，镜头升起来 → 配着片尾曲里前六章的旋律，一处一处飞过去 → 天亮，大家在大树前道别 → 片名和谢谢你。
// 全程跟着音乐走（一小节 60/84*4 秒）；按两次 E 或点「跳过」可以跳过；存档在进来以前就存好了，中途关掉也不丢。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import { reach, sit, sitDrop } from './ch3_pose';
import { loadGLB } from '../assets';
import { EndProps } from './ch7_end_props';
import { ALL, CROWN, PHOTO, type XZ } from './ch7_layout';
import { face } from './ch7_pairs';
import type { Crown } from './ch7_crown';

type V3 = [number, number, number];
interface Shot { at: number; p0: V3; p1: V3; l0: V3; l1: V3; no?: string; name?: string; /** 在哪拍：天上的小岛、树顶往远处看、大树前面 */ w?: 'sky' | 'far' | 'land'; night?: boolean; snow?: boolean; sprout?: boolean; lake?: boolean; raft?: boolean; cast?: Cast[] }
/** 谁在这个镜头里。at = 站在岛上（go = 往哪走）；cam = 跟着镜头站在前景 [右, 下, 前]；set = 直接放在这个坐标 */
interface Cast { id: CharId; at?: XZ; go?: XZ; cam?: V3; set?: V3; /** 坐在木筏的哪个座位 */ seat?: CharId; look?: XZ; do?: 'wave' | 'point' | 'left' | 'right' }
const BAR = (60 / 84) * 4, C = CROWN.at, Y = CROWN.y, A = 4 * BAR, B = A + 12 * BAR, TITLE = B + 8 * BAR, STOP = TITLE + 3.4 * BAR;
/** 音乐：片尾曲的第 4–20 小节，再接第 36 小节到最后 */
export const CUTS: [number, number, number][] = [[0, 4 * BAR, 16 * BAR], [16 * BAR, 36 * BAR, 40]];
const at = (i: number) => A + i * 2 * BAR;
const SHOTS: Shot[] = [
  { at: 0, p0: [0.15, Y + 0.98, C[1] - 0.75], p1: [-0.15, Y + 1.04, C[1] - 1.05], l0: [-1.35, Y + 0.62, C[1] + 1.3], l1: [1.3, Y + 0.62, C[1] + 1.3] },
  { at: 5, p0: [0.4, Y + 3, C[1] + 12], p1: [1.2, Y + 4.4, C[1] + 18.5], l0: [0, Y + 6.8, C[1] - 16], l1: [2, Y + 11.6, C[1] - 24] },
  { at: at(0), p0: [5.6, 2.2, -14.2], p1: [7.6, 1.9, -13.2], l0: [10, 0.75, -20.8], l1: [12, 0.85, -19.2], no: '第一章', name: '幽林虹桥', w: 'sky', cast: [{ id: 'tangtuan', at: [9.4, -21.5], go: [14.6, -16.8] }, { id: 'hanhan', at: [7.2, -23.5], go: [12.6, -18.5] }, { id: 'paipai', at: [5.2, -25.4], go: [10.6, -20.4] }] },
  { at: at(1), p0: [32.6, 13.1, -38.6], p1: [32, 12.3, -39.6], l0: [28.6, 11.2, -52], l1: [29.4, 11.2, -45], no: '第二章', name: '激流飞筏', w: 'far', raft: true, cast: [{ id: 'youyou', seat: 'beibei' }, { id: 'paipai', seat: 'paipai' }] },
  { at: at(2), p0: [71, 34.2, -118], p1: [71.35, 34.35, -119], l0: [116, 42.2, -246], l1: [117, 43.6, -246], no: '第三章', name: '星湖点灯', w: 'far', night: true, lake: true, cast: [{ id: 'jiaxun', cam: [-1.25, -1.5, 3.3] }, { id: 'hanhan', cam: [1.3, -1.5, 3.4] }] },
  { at: at(3), p0: [-15.9, 2.2, -5.4], p1: [-16.6, 1.8, -6.2], l0: [-20.9, 0.7, -11.6], l1: [-20.7, 0.6, -10.9], no: '第四章', name: '琉璃花语', w: 'sky', sprout: true, cast: [{ id: 'youyou', at: [-18.7, -9], look: [-16.6, -6.2] }, { id: 'oudi', at: [-20.3, -9.9], look: [-16.6, -6.2] }] },
  { at: at(4), p0: [15.2, 2.3, -3.4], p1: [16.6, 1.9, -4.6], l0: [22, 2.1, -13.6], l1: [22.2, 2, -13.6], no: '第五章', name: '樱海和鸣', w: 'sky', cast: [{ id: 'beibei', at: [22.3, -8.6], look: [15, -5], do: 'wave' }, { id: 'paipai', at: [20.6, -9.6], look: [15, -5], do: 'wave' }] },
  { at: at(5), p0: [-16.2, 1.9, -40.4], p1: [-17.3, 1.25, -42.3], l0: [-19.2, 1.2, -47], l1: [-18.7, 0.5, -45.2], no: '第六章', name: '雪境寻源', w: 'sky', snow: true, cast: [{ id: 'jiaxun', at: [-18.85, -44.75], look: [-16.2, -41], do: 'left' }, { id: 'jiashuo', at: [-18.25, -44.55], look: [-16.2, -41], do: 'right' }] },
  { at: B, p0: [0.5, 1.0, PHOTO[1] - 4.3], p1: [0.3, 1.25, PHOTO[1] - 5.6], l0: [0.1, 1.0, PHOTO[1]], l1: [0.1, 1.35, PHOTO[1]], no: '第七章', name: '万叶重光', w: 'land' },
  { at: B + 3 * BAR, p0: [0.3, 1.3, PHOTO[1] - 5.7], p1: [0.6, 1.8, PHOTO[1] - 7.4], l0: [0.1, 1.38, PHOTO[1]], l1: [0.1, 2.1, PHOTO[1]], w: 'land' },
  { at: B + 11.6, p0: [44, 35, -112], p1: [44.5, 35.1, -112.8], l0: [106, 41, -246], l1: [106.6, 41.8, -246], w: 'far', cast: ALL.map((id, n) => ({ id, cam: [[-3.05, -2.2, -3.75, -1.55, 3.1, 3.75, 2.3, 1.6][n], -1.95, 5 + [0.1, 0.35, 0.3, 0, 0.35, 0.05, 0.1, 0][n]], do: id === 'jiashuo' ? 'point' : undefined }) as Cast) },
  { at: B + 15.6, p0: [0.6, 1.8, PHOTO[1] - 7.4], p1: [3.4, 6.4, PHOTO[1] - 17], l0: [0.1, 2.1, PHOTO[1]], l1: [0, 7.6, 60], w: 'land' },
];
const SAY: [number, CharId, string][] = [
  [2.2, 'youyou', '我们走了好远好远。'], [6.4, 'beibei', '一路上的歌，我都记得。'],
  [at(0) + 2, 'tangtuan', '吊桥接上了，我们就出发。'], [at(1) + 2, 'paipai', '河水好急，我们一起过河。'], [at(2) + 2, 'jiaxun', '湖那么黑，灯塔亮了。'], [at(3) + 2, 'youyou', '小种子，在这里发了芽。'], [at(4) + 2, 'beibei', '大树唱歌，我们一起唱。'], [at(5) + 2, 'jiashuo', '哥哥抓住了我的手。'],
  [B + 2.6, 'hanhan', '一个人做不到，八个人可以。'], [B + 8.6, 'oudi', '下次，我们去哪里玩？'], [B + 12, 'jiashuo', '去看看，远处那盏灯！'], [B + 16.4, 'paipai', '谢谢你，陪我们走到这里。'],
];
/** 道别时怎么站：和合影一样，高的在后面 */
const ROW: Record<CharId, XZ> = { tangtuan: [1.9, 0.75], hanhan: [0.65, 0.75], jiaxun: [-0.65, 0.75], paipai: [-1.9, 0.75], beibei: [2.5, -0.3], youyou: [1.25, -0.3], oudi: [0, -0.3], jiashuo: [-1.25, -0.3] };
const CSS = `#ch7end{position:fixed;inset:0;z-index:70;pointer-events:none;color:#fffaf0;font-family:"QHD Round","PingFang SC",sans-serif;--u:1}
#ch7end .b{position:absolute;left:0;right:0;height:9vh;background:#0c0a12;transition:transform 1.2s}#ch7end .b.t{top:0;transform:translateY(-100%)}#ch7end .b.d{bottom:0;transform:translateY(100%)}#ch7end.on .b{transform:none}
#ch7end .w{position:absolute;inset:0;background:#fff6e0;opacity:0}
#ch7end .n{position:absolute;left:6vw;top:15vh;text-shadow:0 2px 14px rgba(20,16,40,.75),0 0 3px rgba(20,16,40,.6);opacity:0;transform:translateX(-14px);transition:opacity .9s,transform 1.2s}#ch7end .n.s{opacity:1;transform:none}#ch7end .n i{display:block;font-style:normal;font-size:max(20px,3.2vh);letter-spacing:.35em;margin-bottom:.5vh}#ch7end .n b{font-size:max(38px,7.4vh);letter-spacing:.14em;font-weight:700}
#ch7end .s1{position:absolute;left:50%;bottom:11.5vh;transform:translateX(-50%);display:flex;align-items:center;gap:14px;padding:8px 26px 8px 10px;border-radius:40px;background:rgba(18,14,30,.62);font-size:max(20px,3.2vh);white-space:nowrap;opacity:0;transition:opacity .35s}#ch7end .s1.s{opacity:1}
#ch7end .z{position:absolute;inset:0;display:grid;place-content:center;justify-items:center;text-align:center;background:radial-gradient(circle at 50% 46%,rgba(30,22,48,.12),rgba(20,14,36,.24));opacity:0;transition:opacity 2s}#ch7end .z.s{opacity:1}
#ch7end .z h1{margin:0;font-size:max(64px,14vh);letter-spacing:.22em;text-indent:.22em;font-weight:700;color:#fff3cf;text-shadow:0 4px 26px rgba(255,190,80,.55),0 2px 6px rgba(40,24,10,.6)}#ch7end .z h2{margin:.6vh 0 2.6vh;font-size:max(22px,3.8vh);letter-spacing:.16em;font-weight:400}
#ch7end .z .f{display:flex;gap:max(8px,1.2vh);margin:0 0 2.4vh}#ch7end .z p{margin:0 0 .8vh;font-size:max(20px,3vh);letter-spacing:.06em}
#ch7end .r{display:flex;gap:14px;margin-top:3vh;opacity:0;transition:opacity .8s}#ch7end .r.s{opacity:1;pointer-events:auto}#ch7end button{pointer-events:auto;cursor:pointer;border:0;border-radius:30px;padding:12px 28px;font:700 max(18px,2.5vh) "QHD Round","PingFang SC",sans-serif;background:#fff3cf;color:#5a3a16}#ch7end button.alt{background:rgba(255,250,240,.2);color:#fffaf0}
#ch7end .k{position:absolute;right:3vw;top:1.6vh;padding:7px 18px;font-size:max(15px,2vh);background:rgba(255,250,240,.16);color:#fffaf0}
body.ch7film .ui,body.ch7film .qtools,body.ch7film #nmts,body.ch7film #nowk{visibility:hidden!important}`;

export class Ending {
  on = false; talking = false; /** 测试用：说过的话 */ said: string[] = []; private t = 0; private el: HTMLElement | null = null; private css: HTMLElement | null = null; private shot = -1; private line = -1; private hush = 0; private ask = 0; private stage = 0; private leaf: THREE.Sprite; private look = new THREE.Vector3(); /** 雪境那一段的雪 */ private snow: THREE.Points; private v = new THREE.Vector3(); private l = new THREE.Vector3();
  constructor(private K: Crown) {
    const P = K.P; this.props = new EndProps(P); const m = P.track(new THREE.SpriteMaterial({ map: P.tex((c) => { const g = c.createRadialGradient(64, 64, 2, 64, 64, 62); g.addColorStop(0, 'rgba(255,240,170,.85)'); g.addColorStop(0.35, 'rgba(255,205,90,.28)'); g.addColorStop(1, 'rgba(255,190,70,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); c.translate(64, 64); c.rotate(0.6); c.fillStyle = '#ffe27a'; c.strokeStyle = '#fff8dc'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(0, -30); c.quadraticCurveTo(20, -6, 0, 28); c.quadraticCurveTo(-20, -6, 0, -30); c.fill(); c.stroke(); c.beginPath(); c.moveTo(0, -24); c.lineTo(0, 34); c.stroke(); }, 128, 128), transparent: true, depthWrite: false, depthTest: false, fog: false }));
    this.leaf = new THREE.Sprite(m); this.leaf.visible = false; this.leaf.renderOrder = 20; P.group('land').add(this.leaf);
    const N = 420, p = new Float32Array(N * 3); for (let n = 0; n < N; n++) { const h = (k: number) => { const x = Math.sin(n * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); }; p[n * 3] = -23.5 + h(1) * 11; p[n * 3 + 1] = -1 + h(2) * 7; p[n * 3 + 2] = -51 + h(3) * 11; }
    const geo = P.track(new THREE.BufferGeometry()); geo.setAttribute('position', new THREE.BufferAttribute(p, 3)); this.snow = new THREE.Points(geo, P.track(new THREE.PointsMaterial({ color: 0xffffff, size: 0.075, map: P.tex((c) => { const g = c.createRadialGradient(16, 16, 1, 16, 16, 15); g.addColorStop(0, '#fff'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 32, 32); }, 32, 32), transparent: true, depthWrite: false, fog: false }))); this.snow.frustumCulled = false; this.snow.visible = false; P.group('sky').add(this.snow);
  }
  /** 回顾里用的木筏、湖面、水花 */ private props: EndProps; preload() { void this.props.load(loadGLB); }
  /** 树顶上往外看：河里的木筏 */ rest(on: boolean, t: number) { this.props.rest(on && !(this.on && !SHOTS[Math.max(0, this.shot)].raft), t); }
  private q(s: string) { return this.el!.querySelector(s) as HTMLElement; }
  start() {
    const P = this.K.P; this.preload(); this.on = true; this.t = 0; this.shot = this.line = -1; this.stage = 0; this.said = []; P.g.ui.clearLines(); P.g.ui.fade(false); P.snd.film(CUTS); document.body.classList.add('ch7film');
    this.el?.remove(); if (!this.css) { this.css = document.createElement('style'); this.css.textContent = CSS; document.head.appendChild(this.css); }
    const d = (this.el = document.createElement('div')), solo = document.documentElement.dataset.ch7solo; d.id = 'ch7end';
    d.innerHTML = `<div class="w"></div><div class="b t"></div><div class="b d"></div><div class="n"><i></i><b></b></div><div class="s1"><span></span><em style="font-style:normal"></em></div><div class="z"><h1>奇幻岛</h1><h2>艺窝孩子的冒险之旅！</h2><div class="f">${ALL.map((id) => face(id, 56)).join('')}</div><p>整个旅途，到这里就结束啦。</p><p>谢谢你，陪八个孩子走到最后。</p><div class="r"><button data-a="stay">继续逛逛</button><button class="alt" data-a="again">再看一遍</button>${solo ? '' : '<button class="alt" data-h="map">回到地图</button>'}</div></div><button class="k" data-a="skip">跳过</button>`;
    d.addEventListener('click', (e) => { const a = (e.target as HTMLElement).dataset.a; if (a === 'skip') this.skip(); else if (a === 'stay') this.finish(); else if (a === 'again') this.again(); }); document.body.appendChild(d); requestAnimationFrame(() => d.classList.add('on'));
  }
  private again() { this.stage = 0; this.K.film(); }
  /** 按 E：先问一句，再按一次才跳过；片名出来以后就是「继续逛逛」 */
  key() { if (this.t > STOP) { this.finish(); return; } if (this.t > TITLE) return; if (this.ask > 0) { this.skip(); return; } this.ask = 3; this.q('.k').textContent = '再按一次 E，就跳过'; }
  private skip() { if (this.t >= TITLE) return; this.t = TITLE; this.q('.s1').classList.remove('s'); this.K.P.snd.film([[0, 44 * BAR, 40]]); }
  private finish() { if (!this.on) return; this.close(); this.K.filmOver(); }
  close() { this.soft(false); this.K.P.sproutAt = 'off'; this.sprig(false); this.on = this.talking = false; this.leaf.visible = this.snow.visible = false; this.props.show(false, false); this.el?.remove(); this.el = null; document.body.classList.remove('ch7film'); this.K.P.snd.film(null); }
  dispose() { if (this.on) this.close(); this.props.dispose(); this.css?.remove(); this.css = null; }
  /** 天亮：八个人回到地面，在大树前面站好，朝着镜头 */
  /** 换到第 i 个镜头：换地方、换天色、摆人 */
  private enter(i: number) {
    const P = this.K.P, S = SHOTS[i]; this.soft(true); this.stage = 0; P.sproutAt = S.sprout ? 'arms' : 'off'; this.sprig(!!S.sprout); if (S.lake) { const b = this.base(S); this.props.shore(b.x, b.y - 1.5, b.z); this.props.show(false, true); } if (S.sprout) P.sproutWho = 'youyou'; this.snow.visible = !!S.snow; this.props.show(!!S.raft, !!S.lake); if (!S.w) return; if (S.w === 'land') { this.morning(); return; }
    this.K.scene(S.w!); P.look7.set(S.night ? 'night' : 'gold', true); for (const c of S.cast ?? []) if (c.at) { const to = c.go ?? c.look!; if (c.go) P.post(c.id, { at: c.go, pose: 'idle' }); else P.post(c.id, { at: c.at, pose: 'idle', look: c.look! }); P.place(c.id, c.at, Math.atan2(to[0] - c.at[0], to[1] - c.at[1])); P.g.actors[c.id].holding = !c.go; }
  }
  /** 开头近看脸的那一段：微笑的嘴线很细，贴图取得太锐会断成一粒一粒，这几秒里取柔一点；过了就还原 */
  private soft(on: boolean) {
    if (!on) { for (const [m, k] of this.swapped) m.material = k; this.swapped.clear(); return; } if (this.swapped.size) return;
    for (const id of ALL) this.K.P.g.actors[id].model?.traverse((o) => { const m = o as THREE.Mesh, k = m.material as THREE.MeshStandardMaterial; if (!m.isMesh || !k?.isMeshStandardMaterial || !k.userData.crisp) return; let c = this.softs.get(k); if (!c) { c = this.K.P.track(k.clone()); c.onBeforeCompile = (s, r) => { k.onBeforeCompile(s, r); s.fragmentShader = s.fragmentShader.replace('+ -0.600, 0., 1.500)', '+ 0.700, 0., 2.500)').replace('(a - b) * 0.600', '(a - b) * 0.1'); }; c.customProgramCacheKey = () => k.customProgramCacheKey() + '|ch7end'; this.softs.set(k, c); } this.swapped.set(m, k); m.material = c; });
  }
  private softs = new Map<THREE.Material, THREE.MeshStandardMaterial>(); private swapped = new Map<THREE.Mesh, THREE.Material>();
  private morning() { const P = this.K.P; this.stage = 1; this.K.scene('land'); for (const id of ALL) { const p: XZ = [PHOTO[0] + ROW[id][0], PHOTO[1] + ROW[id][1]]; P.post(id, { at: p, pose: 'idle', look: [p[0] * 0.8, PHOTO[1] - 6.6] }); P.place(id, p, Math.PI); P.g.actors[id].holding = true; } }
  update(dt: number) {
    if (!this.on || !this.el) return; const P = this.K.P; this.t += dt; const t = this.t; if (this.ask > 0 && (this.ask -= dt) <= 0) this.q('.k').textContent = '跳过';
    let i = 0; while (i + 1 < SHOTS.length && t >= SHOTS[i + 1].at) i++; const S = SHOTS[i], end = SHOTS[i + 1]?.at ?? STOP + 6, u = Math.min(1, (t - S.at) / (end - S.at)), e = i === 1 || i === SHOTS.length - 1 ? u * u * (3 - 2 * u) : u;
    if (i !== this.shot) { this.shot = i; this.enter(i); const n = this.q('.n'); n.classList.remove('s'); if (S.name) { n.querySelector('i')!.textContent = S.no!; n.querySelector('b')!.textContent = S.name; } }
    this.q('.n').classList.toggle('s', !!S.name && t - S.at > 0.35 && end - t > 0.8 && t < S.at + 6); { const f = i ? Math.max(0, 1 - (t - S.at) / 0.55) : 0, g = i < SHOTS.length - 1 ? Math.max(0, 1 - (end - t) / 0.4) : 0; this.q('.w').style.opacity = String(Math.max(f, g)); }
    this.v.fromArray(S.p0).lerp(this.l.fromArray(S.p1), e); const v = this.v.clone(), l = new THREE.Vector3().fromArray(S.l0).lerp(this.l.fromArray(S.l1), e); this.props.update(dt, t, u, v); P.view(v, l, 0); this.look.copy(l); if (this.snow.visible) { const a = this.snow.geometry.attributes.position as THREE.BufferAttribute; for (let n = 0; n < a.count; n++) { let y = a.getY(n) - dt * (0.55 + (n % 7) * 0.07); if (y < -1) y += 7; a.setY(n, y); a.setX(n, a.getX(n) + Math.sin(t + n) * dt * 0.18); } a.needsUpdate = true; }
    { const f = l.clone().sub(v).normalize(), r = new THREE.Vector3(-f.z, 0, f.x).normalize(), k = !!S.no && S.w !== 'land'; this.leaf.visible = k; { const p = this.leaf.parent !== P.group(P.sh.place === 'sky' ? 'sky' : 'land'); if (p) P.group(P.sh.place === 'sky' ? 'sky' : 'land').add(this.leaf); } if (k) { const x = (u - 0.5) * 6.4 * (i % 2 ? 1 : -1); this.leaf.position.copy(v).addScaledVector(f, 7).addScaledVector(r, x); this.leaf.position.y += 1.7 + Math.sin(u * 5 + i) * 0.35; this.leaf.scale.setScalar(1.1 + Math.sin(t * 3) * 0.06); this.leaf.material.rotation = Math.sin(t * 1.7) * 0.6; } }
    while (this.line + 1 < SAY.length && t >= SAY[this.line + 1][0]) { const [w0, who, text] = SAY[++this.line]; if (t - w0 > 2 || t >= TITLE) continue; const d = (window as any).__qhdLines?.speak(who, text) || 2.4; this.said.push(who + '|' + text); this.hush = Math.max(2.2, d + 0.5); const s = this.q('.s1'); s.querySelector('span')!.innerHTML = face(who, 46); s.querySelector('em')!.textContent = text; s.classList.add('s'); }
    if (this.hush > 0 && (this.hush -= dt) <= 0) this.q('.s1').classList.remove('s'); this.talking = this.hush > 0.3 && t < TITLE; if (t >= TITLE) { this.q('.z').classList.add('s'); this.q('.k').style.display = 'none'; } this.q('.r').classList.toggle('s', t >= STOP);
  }
  /** 刚发芽的小苗：短短一截、两片叶子，不挡脸；过了就还原 */
  private sprig(on: boolean) { const P = this.K.P; P.sprout.set(on ? 2 : P.leavesNow(), true); P.sprout.stretch(on ? 0.3 : 1); }
  /** 前景的人站哪：按镜头开始的位置算，镜头往前推的时候人不跟着滑 */
  private base(S: Shot, right = 0, fwd = 3.3) { const v = new THREE.Vector3().fromArray(S.p0), f = new THREE.Vector3().fromArray(S.l0).sub(v).setY(0).normalize(); return v.addScaledVector(f, fwd).add(new THREE.Vector3(-f.z, 0, f.x).multiplyScalar(right)); }
  /** 回顾里的人：站到镜头要的地方，再摆手 */
  private act() {
    const P = this.K.P, S = SHOTS[Math.max(0, this.shot)], O = P.O, f = this.l.copy(this.look).sub(this.v), g = new THREE.Vector3(f.x, 0, f.z).normalize(), r = new THREE.Vector3(-g.z, 0, g.x);
    if (S.sprout) P.sprout.stretch(0.3);   // 每帧都会被大圆坑那段改回去，所以这里每帧再压一次
    if (S.cast) for (const id of ALL) if (!S.cast.some((c) => c.id === id)) P.g.actors[id].root.position.y -= 90;   // 没安排在这个镜头里的人先挪出画面（真正的位置不动）
    for (const c of S.cast ?? []) {
      const a = P.g.actors[c.id], h = a.def.height, q = a.root.position; a.root.visible = true; let yaw = a.yaw;
      if (c.cam) { q.copy(this.base(S, c.cam[0], c.cam[2])).add(O); q.y += c.cam[1] + (S.lake ? 0 : (1.3 - h) * 0.5); yaw = Math.atan2(g.x, g.z); a.root.rotation.y = yaw; }
      if (c.set) { q.set(O.x + c.set[0], c.set[1], O.z + c.set[2]); yaw = Math.atan2(c.look![0] - c.set[0], c.look![1] - c.set[2]); a.root.rotation.y = yaw; }
      if (c.seat) { const m = this.props.seat(c.seat); if (m) { q.set(O.x + m.x, m.y - sitDrop(a) - 0.12, O.z + m.z); yaw = this.props.yaw; a.root.rotation.y = yaw; const y0 = a.yaw; P.keepPose(c.id); a.yaw = yaw; sit(a); { const f = new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw)), sd = new THREE.Vector3(f.z, 0, -f.x); a.model?.updateWorldMatrix(true, true); { const k = c.id === 'youyou' ? 1 : -1, w = Math.sin(this.t * 3.4) * 0.07; reach(a, k > 0 ? 'Left' : 'Right', q.clone().addScaledVector(sd, k * 0.36).addScaledVector(f, 0.24 + w).setY(O.y + m.y + 0.38)); } } a.yaw = y0; } else a.root.visible = false; }
      if (!c.do || !a.model) continue; P.keepPose(c.id); a.model.updateWorldMatrix(true, true); const F = new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw)), L = new THREE.Vector3(F.z, 0, -F.x), T = q.clone(), w = Math.sin(this.t * 5 + h * 9);
      if (c.do === 'wave') reach(a, 'Left', T.addScaledVector(L, h * (0.32 + w * 0.08)).addScaledVector(F, 0.1).setY(q.y + h * 1.06));
      else if (c.do === 'point') reach(a, 'Left', T.addScaledVector(L, h * 0.1).addScaledVector(F, h * 0.6).setY(q.y + h * 0.92));
      else { const o = P.g.actors[S.cast!.find((x) => x !== c)!.id].root.position; reach(a, o.clone().sub(q).dot(L) > 0 ? 'Left' : 'Right', T.lerp(o, c.id === 'jiaxun' ? 0.5 : 0.56).setY(q.y + 0.73).addScaledVector(F, 0.12)); }
    }
  }
  /** 道别时大家挥手；骨头要在动画之后再掰 */
  late() {
    if (!this.on) return; if (!this.stage) { this.act(); return; } const P = this.K.P; ALL.forEach((id, i) => { const a = P.g.actors[id], h = a.def.height, w = Math.sin(this.t * 5.2 + i * 1.3), s = i % 2 ? 1 : -1; if (!a.model) return; P.keepPose(id); a.model.updateWorldMatrix(true, true); const c = Math.cos(a.yaw), n = Math.sin(a.yaw); reach(a, s > 0 ? 'Left' : 'Right', new THREE.Vector3(a.root.position.x + c * s * h * (0.3 + w * 0.09) + n * 0.1, a.root.position.y + h * (1.08 - Math.abs(w) * 0.03), a.root.position.z - n * s * h * (0.3 + w * 0.09) + c * 0.1)); });
  }
}
