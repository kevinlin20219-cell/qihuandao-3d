// 第一章新内容的小道具：圆木、方木、两堆木料、实验桌、望远镜、鸟窝、小小鸟、松果、树根洞、岛之碎片。
// 和桥头木盒同一种做法、同一张木纹图（ch1_bench.ts）：每件合成一个网格，整套只用一份材质，省绘制次数。
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { at, part, plank, woodTex, type C3 } from './ch1_bench';

let M: THREE.MeshLambertMaterial | null = null;
/** 整套道具共用的材质 */
export function propMat() {
  if (M) return M; M = new THREE.MeshLambertMaterial({ map: woodTex(), vertexColors: true, side: THREE.DoubleSide });
  M.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse += diffuseColor.rgb * .20;'); }; return M;
}
type G = THREE.BufferGeometry;
const join = (l: G[]) => { const g = mergeGeometries(l)!; l.forEach((q) => q.dispose()); return g; };
const mesh = (g: G, name: string, shadow = true) => { const m = new THREE.Mesh(g, propMat()); m.name = 'ch1x_' + name; m.castShadow = m.receiveShadow = shadow; return m; };
/** 圆柱、管子贴木纹：纹路顺着长的方向 */
function bark(g0: G, col: C3, seed: number, along: 'x' | 'y' = 'y') {
  const g = g0.index ? g0.toNonIndexed() : g0, uv = g.attributes.uv as THREE.BufferAttribute, c = new Float32Array(uv.count * 3);
  for (let i = 0; i < uv.count; i++) { const a = along === 'y' ? uv.getY(i) : uv.getX(i), b = along === 'y' ? uv.getX(i) : uv.getY(i); uv.setXY(i, .02 + ((seed * .37) % .2) + a * .48, ((seed * .61) % .3) + b * .66); c.set(col, i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g;
}
const flat = (g: G, col: C3) => part(g, 'white', col);
const BARK: C3 = [.60, .50, .42], CUT: C3 = [.95, .74, .46], DARK: C3 = [.66, .59, .51];

/** 圆木：横着躺（长边沿 x），两头看得见年轮 */
export const LOG_R = .12, LOG_L = 1.16;
export function logGeo(seed = 1, r = LOG_R, len = LOG_L): G {
  const l: G[] = [at(bark(new THREE.CylinderGeometry(r, r * .97, len, 12, 1, true), BARK, seed), 0, 0, 0, 0, 0, Math.PI / 2)];
  for (const s of [-1, 1]) for (const [k, col, o] of [[.985, CUT, 0], [.66, [.80, .58, .33], .002], [.52, [.93, .72, .44], .004], [.24, [.70, .47, .25], .006]] as [number, C3, number][]) l.push(at(flat(new THREE.CircleGeometry(r * k, 12), col), s * (len / 2 + o), 0, 0, 0, s * Math.PI / 2, 0));
  return join(l);
}
const beamGeo = (seed: number, a = .21, len = LOG_L) => plank(len, a, a, [1.02, .92, .76], seed, .016);
/** 会动的木头：几根合成一次画。逻辑里每根还是一个普通物体（只有位置），摆好以后用 put 抄过来 */
export class Sticks {
  im: THREE.InstancedMesh; private n = 0;
  constructor(round: boolean, max: number) { const m = this.im = new THREE.InstancedMesh(round ? logGeo(1) : beamGeo(2, .19), propMat(), max); m.castShadow = m.receiveShadow = true; m.name = round ? 'ch1x_logs' : 'ch1x_beams'; m.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1.5, -41), 13); m.count = 0; m.visible = false; }
  begin() { this.n = 0; }
  put(o: THREE.Object3D) { if (this.n >= this.im.instanceMatrix.count) return; o.updateMatrix(); this.im.setMatrixAt(this.n++, o.matrix); }
  end(on = true) { this.im.count = this.n; this.im.visible = on && this.n > 0; if (this.im.visible) this.im.instanceMatrix.needsUpdate = true; }
}
/** 一堆木料：下三、中二、上一，两边有挡桩，前面插一块小牌（圆 / 方） */
function pile(round: boolean, x: number, z: number, y: number, yaw: number) {
  const l: G[] = [], d = round ? LOG_R * 2 + .01 : .22; [[-1, 0], [0, 0], [1, 0], [-.5, 1], [.5, 1], [0, 2]].forEach(([a, b], i) => l.push(at(round ? logGeo(i + 1) : beamGeo(i + 1), (i % 3 - 1) * .03, d / 2 + b * d * (round ? .87 : 1), a * d)));
  for (const s of [-1, 1]) for (const e of [-1, 1]) l.push(at(plank(.07, .62, .07, DARK, 11 + s + e, .01), s * .36, .31, e * (d * 1.5 + .05)));
  l.push(at(plank(.06, .74, .06, DARK, 3, .008), .86, .37, d * 1.5), at(plank(.34, .28, .04, [1.05, .98, .86], 5, .01), .86, .80, d * 1.5));
  l.push(at(flat(round ? new THREE.CircleGeometry(.085, 20) : new THREE.PlaneGeometry(.15, .15), [.42, .24, .10]), .86, .80, d * 1.5 + .024));
  return at(join(l), x, y, z, 0, yaw, 0);
}
/** 实验的小木桌：一块小方石、一根橡皮筋、三根小圆木、三根小方木 */
function table(x: number, z: number, y: number, yaw: number) {
  const l: G[] = [], T = .60; for (let k = 0; k < 4; k++) l.push(at(plank(1.24, .05, .158, k % 2 ? [.90, .87, .82] : [1.03, 1, .95], k + 2), 0, T, -.243 + k * .162));
  for (const a of [-1, 1]) for (const b of [-1, 1]) l.push(at(plank(.075, T, .075, DARK, a + b * 2 + 5, .01), a * .53, T / 2, b * .25, b * .05, 0, -a * .05));
  l.push(at(plank(1.06, .05, .05, DARK, 7, .008), 0, .24, .23), at(plank(1.06, .05, .05, DARK, 8, .008), 0, .24, -.23));
  const top = T + .025; l.push(at(flat(new THREE.BoxGeometry(.20, .155, .20), [.40, .38, .34]), -.06, top + .078, -.04, 0, .1, 0), at(flat(new THREE.TorusGeometry(.10, .008, 5, 18), [.86, .34, .16]), .15, top + .01, -.02, Math.PI / 2, 0, .2));
  for (let k = 0; k < 3; k++) l.push(at(logGeo(k + 3, .022, .19), -.42, top + .022 + (k === 2 ? .038 : 0), .06 + (k === 2 ? 0 : (k - .5) * .046), 0, .15, 0), at(beamGeo(k + 6, .042, .19), .42, top + .021 + (k === 2 ? .042 : 0), .04 + (k === 2 ? 0 : (k - .5) * .046), 0, -.2, 0));
  return at(join(l), x, y, z, 0, yaw, 0);
}
/** 桥头不动的几样合成一件：两堆木料、实验桌 */
export function yard(o: { round: [number, number]; square: [number, number]; table: [number, number]; y: number }) { return mesh(join([pile(true, ...o.round, o.y, .35), pile(false, ...o.square, o.y, .15), table(...o.table, o.y, Math.PI + .12)]), 'yard'); }

/** 望远镜：石座、三条木腿、铜镜筒（朝 -z）；lid = 能推开的石盖 */
export function scope() {
  const l: G[] = [], gold: C3 = [1.42, 1.02, .46], H = 1.02; l.push(at(flat(new THREE.CylinderGeometry(.40, .46, .16, 14), [.25, .24, .21]), 0, .08, 0));
  for (let k = 0; k < 3; k++) { const a = k * Math.PI * 2 / 3 + .5, b = new THREE.Vector3(Math.sin(a) * .34, .14, Math.cos(a) * .34), t = new THREE.Vector3(Math.sin(a) * .05, H, Math.cos(a) * .05), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), t.clone().sub(b).normalize()); l.push(plank(.055, t.distanceTo(b), .055, [.80, .62, .44], k + 1, .01).applyMatrix4(new THREE.Matrix4().compose(b.add(t).multiplyScalar(.5), q, new THREE.Vector3(1, 1, 1)))); }
  l.push(at(part(new THREE.CylinderGeometry(.085, .085, .10, 14), 'iron', gold), 0, H + .02, 0));
  const tube: G[] = [part(new THREE.CylinderGeometry(.095, .080, .58, 16, 1, true), 'iron', [1.10, .60, .34]), at(part(new THREE.CylinderGeometry(.062, .062, .34, 14, 1, true), 'iron', gold), 0, -.42, 0)];
  for (const [y, r] of [[.28, .105], [-.27, .092], [-.57, .070], [0, .094]] as const) tube.push(at(part(new THREE.TorusGeometry(r, .014, 6, 18), 'iron', gold), 0, y, 0, Math.PI / 2)); tube.push(at(flat(new THREE.CircleGeometry(.092, 16), [.42, .66, .78]), 0, .275, 0, -Math.PI / 2), at(flat(new THREE.CircleGeometry(.058, 14), [.05, .06, .07]), 0, -.588, 0, Math.PI / 2));
  l.push(at(join(tube), 0, H + .15, -.02, -Math.PI / 2 + .10, 0, 0));
  const g = new THREE.Group(); g.name = 'ch1x_scope'; const lid = mesh(at(flat(new THREE.CylinderGeometry(.30, .30, .07, 14), [.33, .315, .28]), 0, .195, 0), 'scope_lid'); g.add(mesh(join(l), 'scope_body'), lid); return { g, lid };
}

/** 鸟窝：一圈圈细枝编的碗，架在从树干伸过来的枝杈上。原点在窝口中心 */
export function nest(trunk: THREE.Vector3) {
  const l: G[] = [], br: C3 = [.60, .42, .26]; [[.115, -.115], [.150, -.085], [.172, -.05], [.182, -.012]].forEach(([r, y], k) => { l.push(at(part(new THREE.TorusGeometry(r, .030, 6, 18), 'rope', k % 2 ? br : [.74, .54, .34], 7), 0, y, 0, Math.PI / 2)); });
  l.push(at(flat(new THREE.CircleGeometry(.16, 16), [.34, .23, .14]), 0, -.105, 0, -Math.PI / 2)); for (let k = 0; k < 11; k++) { const a = k * 2.4, r = .185; l.push(at(plank(.20 + (k % 3) * .05, .010, .010, [.70, .52, .36], k, .002), Math.cos(a) * r, -.03 - (k % 4) * .022, Math.sin(a) * r, 0, -a + Math.PI / 2 + .3, (k % 5 - 2) * .14)); }
  const tube = (P: [number, number, number][], r: number, s: number) => bark(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P.map((p) => new THREE.Vector3(...p))), 12, r, 7), [.50, .40, .33], s, 'x');
  const t = trunk; l.push(tube([[t.x, t.y - .55, t.z], [t.x * .62, t.y * .5 - .34, t.z * .62], [t.x * .2, -.20, t.z * .2], [-t.x * .28, -.15, -t.z * .28], [-t.x * .62, -.02, -t.z * .62]], .042, 2), tube([[t.x * .16, -.19, t.z * .16], [-t.z * .35, -.13, t.x * .35], [-t.z * .62, .02, t.x * .62]], .026, 4));
  return mesh(join(l), 'nest');
}
/** 没长毛的小小鸟：粉粉的、闭着眼、张着大嘴。脚在原点，脸朝 +z */
export function chick() {
  const skin: C3 = [.66, .34, .28], l: G[] = [], ball = (r: number, x: number, y: number, z: number, c: C3, sy = 1) => { const g = new THREE.SphereGeometry(r, 12, 9); g.scale(1, sy, 1); l.push(at(flat(g, c), x, y, z)); };
  ball(.075, 0, .075, 0, skin, .92); ball(.050, 0, .165, .035, skin); ball(.012, .033, .176, .066, [.16, .10, .14], .5); ball(.012, -.033, .176, .066, [.16, .10, .14], .5);
  l.push(at(flat(new THREE.ConeGeometry(.020, .055, 6), [.80, .50, .08]), 0, .182, .088, Math.PI / 2 - .55), at(flat(new THREE.ConeGeometry(.018, .050, 6), [.76, .42, .06]), 0, .152, .086, Math.PI / 2 + .45), at(flat(new THREE.SphereGeometry(.014, 8, 6), [.90, .26, .22]), 0, .166, .074));
  for (const s of [-1, 1]) l.push(at(flat(new THREE.ConeGeometry(.022, .075, 6), [.60, .29, .24]), s * .072, .085, -.012, .5, 0, s * 1.9)); for (let k = 0; k < 5; k++) l.push(at(plank(.004, .045, .004, [.72, .70, .68], k, .001), (k - 2) * .013, .222, .02, (k % 2 ? -1 : 1) * .3, 0, (k - 2) * -.22)); return mesh(join(l), 'chick', false);
}
/** 大松果：一层层鳞片。中心在原点，竖着，高约 0.24 */
export function cone() {
  const l: G[] = [], core = new THREE.SphereGeometry(.062, 10, 8); core.scale(1, 1.62, 1); l.push(flat(core, [.36, .20, .10]));
  for (let j = 0; j < 7; j++) { const v = j / 6, y = -.085 + v * .165, r = .066 * Math.sqrt(Math.max(.06, 1 - ((v - .36) / .72) ** 2)), n = 9 - Math.round(v * 3); for (let i = 0; i < n; i++) { const a = (i + (j % 2) * .5) / n * Math.PI * 2, g = new THREE.ConeGeometry(.026 - v * .007, .050, 4); g.scale(1, 1, .5); l.push(flat(g, j % 2 ? [.66, .40, .20] : [.76, .48, .25]).applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(Math.sin(a) * r, y, Math.cos(a) * r), new THREE.Quaternion().setFromEuler(new THREE.Euler(1.02 - v * .55, a, 0, 'YXZ')), new THREE.Vector3(1, 1, 1)))); } }
  return mesh(join(l), 'cone', false);
}
/** 大树根下的洞：黑黑的洞口 + 三条拱起来的树根。洞口朝 +z */
export function hole() {
  const l: G[] = [], c = new THREE.CircleGeometry(.36, 18, 0, Math.PI); c.scale(1, 1.12, 1); l.push(flat(c, [.035, .028, .022]));
  const root = (P: [number, number, number][], r: number, s: number) => l.push(bark(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P.map((p) => new THREE.Vector3(...p))), 12, r, 7), [.56, .44, .36], s, 'x'));
  root([[-.62, -.06, .22], [-.46, .20, .08], [-.22, .43, .02], [.10, .49, -.02], [.24, .62, -.14]], .070, 1); root([[.58, -.06, .26], [.45, .16, .10], [.30, .36, .02], [.02, .50, -.06]], .060, 3); root([[-.30, .40, .0], [-.42, .22, .16], [-.40, -.05, .34]], .040, 5); return mesh(join(l), 'hole');
}

/** 岛之碎片：和第三、四章同一块水晶。这里是大白天，颜色深一点、个头大一点，不然混在草里看不见 */
export function shard() {
  const cm = new THREE.MeshStandardMaterial({ color: 0x2fd0cf, emissive: 0x0fb4c4, emissiveIntensity: .75, roughness: .25, metalness: .1, flatShading: true }), geo = new THREE.OctahedronGeometry(.26, 0), a = geo.clone().scale(.8, 1.45, .42), b = geo.clone().scale(.4, .75, .24).applyMatrix4(new THREE.Matrix4().makeRotationZ(-.5)).translate(.22, -.13, .05);
  const o = new THREE.Group(), r = new THREE.Mesh(new THREE.TorusGeometry(.44, .022, 6, 32), new THREE.MeshBasicMaterial({ color: 0xffe08a, transparent: true, opacity: .9 })), m = new THREE.Mesh(mergeGeometries([a, b])!, cm); r.rotation.x = 1.25; m.name = 'ch1x_shard'; o.add(m, r); o.visible = false; return o;
}
/** 地上的提示：圆木该放在哪（一条黄色的长圆片） */
export function slotMark() {
  const w = LOG_L + .10, h = .40, s = new THREE.Shape(), r = h / 2; s.moveTo(-w / 2 + r, -r); s.lineTo(w / 2 - r, -r); s.absarc(w / 2 - r, 0, r, -Math.PI / 2, Math.PI / 2, false); s.lineTo(-w / 2 + r, r); s.absarc(-w / 2 + r, 0, r, Math.PI / 2, Math.PI * 1.5, false);
  const g = new THREE.ShapeGeometry(s, 10); g.rotateX(-Math.PI / 2); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0xffd45a, transparent: true, opacity: .6, depthWrite: false, side: THREE.DoubleSide })); m.renderOrder = 7; m.name = 'ch1x_slot'; m.visible = false; return m;
}
/** 拐弯时画在地上的箭头：石头会往哪走。turn = 一共转多少弧度（往右为正） */
export function arrow(turn: number, len: number) {
  const N = 14, P: number[] = [], I: number[] = []; let x = 0, z = 0, a = 0; const ds = len / N, put = (w: number) => { P.push(x - Math.cos(a) * w, 0, z + Math.sin(a) * w, x + Math.cos(a) * w, 0, z - Math.sin(a) * w); };
  for (let i = 0; i <= N; i++) { put(.10); if (i < N) { a -= turn / N / 2; x += Math.sin(a) * ds; z += Math.cos(a) * ds; a -= turn / N / 2; const k = i * 2; I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }
  const b = P.length / 3; put(.27); x += Math.sin(a) * .38; z += Math.cos(a) * .38; P.push(x, 0, z); I.push(b, b + 1, b + 2); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0xffd45a, transparent: true, opacity: .85, depthWrite: false, side: THREE.DoubleSide })); m.renderOrder = 7; m.name = 'ch1x_arrow'; m.visible = false; return m;
}
