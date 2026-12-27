// 踢花瓣（用户 12-27 要的）：脚和足球扫过有落花的地方，花瓣扬起来、打着转落下；走过的地方花瓣被拨开，十来秒后慢慢又盖上。
// 地上有多少就扬起多少（用户 12-27 14:42）：厚的地方一大片，薄的地方一两片，没有花瓣的路上什么都不扬；刚踢过的地方已经空了，再踩也没有。
// 只是画面：不碰玩法、不挡路、不记存档。飞着的花瓣一次绘制；拨开的印子是跟着领队走的一张 16 米见方的小图，草坪和地面的着色器都看它。
import * as THREE from 'three';
import type { Ch5Play } from './chapter5_play';
import { floorY, ROADS } from './ch5_layout';
import { petalGeo } from './ch5_petals';
import type { Sakura } from './ch5_sakura';

const N = 480, G = 128, SPAN = 16, CS = SPAN / G, BACK = 14; // 花瓣个数、印子图的格数和边长、多少秒盖回去
interface Foot { x: number; y: number; z: number; acc: number }
export class Kick {
  private im: THREE.InstancedMesh; private geo = petalGeo(.027); private mat = new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide, emissive: 0x4a2a34 });
  private p = new Float32Array(N * 3); private v = new Float32Array(N * 3); private r = new Float32Array(N * 6); private s = new Float32Array(N * 4); private next = 0; private live = 0;
  private data = new Uint8Array(G * G * 4); private own = new Int32Array(G * G).fill(0x7fffffff); private tex: THREE.DataTexture; private fade = 0; private dirty = false;
  private feet = new WeakMap<THREE.Object3D, THREE.Object3D[]>(); private last = new Map<object, Foot>(); private air = new Map<string, number>();
  private M = new THREE.Matrix4(); private Q = new THREE.Quaternion(); private E = new THREE.Euler(); private V = new THREE.Vector3(); private S = new THREE.Vector3(); private C = new THREE.Color();
  /** 测试用：一共踢起过几片 */ count = 0;
  constructor(private P: Ch5Play, private sak: Sakura) {
    // 飞到镜头跟前的花瓣缩掉，不会有一大片糊在画面上
    this.mat.customProgramCacheKey = () => 'ch5kick'; this.mat.onBeforeCompile = (h) => { h.vertexShader = h.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed *= smoothstep(1.3, 2.8, length((modelViewMatrix * vec4(instanceMatrix[3].xyz, 1.)).xyz));'); };
    const im = this.im = new THREE.InstancedMesh(this.geo, this.mat, N); im.name = 'ch5_kick'; im.frustumCulled = false; im.visible = false; this.S.set(0, 0, 0); for (let i = 0; i < N; i++) { im.setMatrixAt(i, this.M.makeScale(0, 0, 0)); im.setColorAt(i, this.C.setHex(0xffc4d4)); } P.root.add(im);
    this.clear(); const t = this.tex = sak.wake; (t.image as { data: Uint8Array }).data = this.data; t.needsUpdate = true;
  }
  private clear() { const d = this.data; for (let i = 0; i < d.length; i += 4) { d[i] = 0; d[i + 1] = d[i + 2] = 128; d[i + 3] = 255; } }
  private now = 0; private when = new Float32Array(G * G).fill(-99);
  /** 这里现在有多少落花（0–1）：和地面画出来的一样多，刚踢开的扣掉；湖上只有正浮着的花瓣路算，长成树根桥以后就没有了 */
  private dens(x: number, z: number) { let k = this.sak.coverAt(x, z); if (floorY(x, z) > .02) k = 0; for (let n = 0; n < ROADS.length; n++) { const { a, b } = ROADS[n]; const dx = b[0] - a[0], dz = b[1] - a[1], L = dx * dx + dz * dz, u = ((x - a[0]) * dx + (z - a[1]) * dz) / L; if (u > .02 && u < .98 && Math.hypot(x - a[0] - dx * u, z - a[1] - dz * u) < 1.1) k = this.P.s.roads > n ? 0 : .5; } if (k > 0) { const c = (((Math.floor(z / CS) % G) + G) % G) * G + (((Math.floor(x / CS) % G) + G) % G); if (this.now - this.when[c] > .45) k *= 1 - Math.min(1, this.data[c * 4] / 200); } return k; }
  /** 扬起一片：在 (x, y, z)，速度 (vx, vy, vz)，f = 落到多高的地面，dk = 在树荫里暗多少 */
  private toss(x: number, y: number, z: number, vx: number, vy: number, vz: number, f: number, dk: number) {
    const i = this.next; this.next = (i + 1) % N; this.count++; const R = Math.random, p = this.p, v = this.v, r = this.r, s = this.s; p[i * 3] = x; p[i * 3 + 1] = y; p[i * 3 + 2] = z; v[i * 3] = vx; v[i * 3 + 1] = vy; v[i * 3 + 2] = vz;
    for (let k = 0; k < 3; k++) { r[i * 6 + k] = R() * 6.28; r[i * 6 + 3 + k] = (R() - .5) * 13; } s[i * 4] = .75 + R() * .65; s[i * 4 + 1] = 2.6 + R() * 2.6; s[i * 4 + 2] = f + .018 + R() * .03; s[i * 4 + 3] = 0;
    this.im.setColorAt(i, this.C.setHSL(.945 + R() * .02, .72, .76 + R() * .13).multiplyScalar(1 - .42 * dk)); if (this.im.instanceColor) this.im.instanceColor.needsUpdate = true; this.live = 6;
  }
  /** 把脚边半径 R 里的花瓣往外拨；(dx, dz) 是脚走的方向 */
  private stamp(x: number, z: number, R: number, dx: number, dz: number, w: number) {
    const i0 = Math.floor((x - R) / CS), i1 = Math.floor((x + R) / CS), j0 = Math.floor((z - R) / CS), j1 = Math.floor((z + R) / CS), d = this.data;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const ex = (i + .5) * CS - x, ez = (j + .5) * CS - z, q = Math.hypot(ex, ez); if (q > R) continue; const k = (((j % G) + G) % G) * G + (((i % G) + G) % G), o = k * 4, a = Math.min(1, (1 - q / R) * 2.4) * w * 255; if (d[o] < 24) this.when[k] = this.now; this.own[k] = i * 100003 + j;
      if (a > d[o]) { d[o] = a; const nx = ex + dx * .07, nz = ez + dz * .07, L = Math.hypot(nx, nz) || 1; d[o + 1] = 128 + nx / L * 120; d[o + 2] = 128 + nz / L * 120; this.dirty = true; }
    }
  }
  /** 一只脚（或者足球）这一帧从哪到哪 */
  private sweep(key: object, x: number, y: number, z: number, up: number, dt: number, ground: number, dk: number, R: number, rate: number) {
    const l = this.last.get(key); if (!l) { this.last.set(key, { x, y, z, acc: 0 }); return; } const dx = x - l.x, dz = z - l.z, m = Math.hypot(dx, dz), sp = m / dt; l.x = x; l.y = y; l.z = z; if (m > .6 || sp < .7 || up > .20) return;
    const D = this.dens(x, z); if (D < .05) return; const ux = dx / m, uz = dz / m; this.stamp(x, z, R, ux, uz, Math.min(1, .5 + D * 1.4)); l.acc += m * rate * 1.5 * D ** 1.25 * (sp > 3.6 ? 1.35 : 1); /* 薄薄一层只扬起一两片 */
    while (l.acc > 1) { l.acc -= 1; const q = Math.random, a = (q() - .5) * 1.9, c = Math.cos(a), n = Math.sin(a), f = Math.min(5, sp) * (.26 + q() * .36) + .30; this.toss(x + (q() - .5) * R * 1.3, ground + .03 + q() * .05, z + (q() - .5) * R * 1.3, (ux * c - uz * n) * f, .85 + q() * 1.25 + Math.min(5, sp) * .18, (uz * c + ux * n) * f, ground, dk); }
  }
  update(dt: number, shade: Record<string, number>, lite: boolean) {
    if (dt <= 0) return; dt = Math.min(dt, .05); this.now += dt; const P = this.P, O = P.O, L = P.local(), rate = lite ? 10 : 24; this.sak.wakeAt.set(L.x, L.z, 0, 0);
    for (const [id, a] of Object.entries(P.g.actors)) {
      const m = a.model as THREE.Object3D | null; if (!m || !a.root.visible) continue; const ax = a.pos.x - O.x, az = a.pos.z - O.z; if (Math.max(Math.abs(ax - L.x), Math.abs(az - L.z)) > 7) { this.air.delete(id); continue; }
      let f = this.feet.get(m); if (!f) { const F: THREE.Object3D[] = f = []; m.traverse((o) => { if ((o as THREE.Bone).isBone && /(Left|Right)Foot$/.test(o.name)) F.push(o); }); this.feet.set(m, f); }
      const e = a.root.matrixWorld.elements, h = a.def.height, dk = shade[id] ?? 0, y0 = this.air.get(id) ?? 0, y1 = a.pos.y; let top = Math.max(y0 - .4 * dt, y1); // 记住刚才跳得多高
      if (y0 - y1 > .22 && y1 < .06) { const D = this.dens(ax, az), n = D < .05 ? 0 : Math.round(D * (lite ? 22 : 50)); if (D > .05) this.stamp(ax, az, .60, 0, 0, Math.min(1, .4 + D)); for (let k = 0; k < n; k++) { const c = Math.random() * 6.28, v = .9 + Math.random() * 1.5; this.toss(ax + Math.cos(c) * .2, y1 + .04, az + Math.sin(c) * .2, Math.cos(c) * v, .9 + Math.random() * 1.5, Math.sin(c) * v, y1, dk); } top = y1; } this.air.set(id, top);
      for (const b of f) { const q = b.matrixWorld.elements, x = ax + q[12] - e[12] + Math.sin(a.yaw) * h * .05, z = az + q[14] - e[14] + Math.cos(a.yaw) * h * .05, up = Math.max(0, q[13] - e[13] - h * .075); this.sweep(b, x, y1 + up, z, up, dt, y1, dk, .27, rate); }
    }
    { const q = P.ball.pos; this.sweep(P.ball, q.x, q.y, q.z, Math.max(0, q.y - .20), dt, Math.max(0, q.y - .17), shade.oudi ?? 0, .20, rate * .7); }
    // 印子慢慢盖回去；领队走远以后，旧格子轮到新地方用，先清空
    if ((this.fade += dt) > BACK / 127) { this.fade = 0; const d = this.data, i0 = Math.floor(L.x / CS) - G / 2, j0 = Math.floor(L.z / CS) - G / 2; for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) { const k = j * G + i; if (!d[k * 4]) continue; const wi = i0 + (((i - i0) % G) + G) % G, wj = j0 + (((j - j0) % G) + G) % G; d[k * 4] = this.own[k] === wi * 100003 + wj ? Math.max(0, d[k * 4] - 2) : 0; this.dirty = true; } }
    if (this.dirty) { this.dirty = false; this.tex.needsUpdate = true; }
    this.im.visible = (this.live -= dt) > 0; if (!this.im.visible) return; const { p, v, r, s, M, Q, E, V, S } = this, dr = Math.exp(-2.3 * dt), dy = 1 - Math.exp(-2.5 * dt);
    for (let i = 0; i < N; i++) {
      const k = i * 3, a = i * 6, b = i * 4; if (s[b] === 0) continue; s[b + 3] += dt; const fly = p[k + 1] > s[b + 2] || v[k + 1] > 0, t = s[b + 3];
      if (fly) { v[k] *= dr; v[k + 2] *= dr; v[k + 1] += (-.62 - v[k + 1]) * dy; const w = Math.min(1, t) * .32; p[k] += (v[k] + Math.sin(t * 5.1 + i) * w) * dt; p[k + 1] += v[k + 1] * dt; p[k + 2] += (v[k + 2] + Math.cos(t * 4.3 + i * 1.7) * w) * dt; r[a] += r[a + 3] * dt; r[a + 1] += r[a + 4] * dt * .4; r[a + 2] += r[a + 5] * dt; if (p[k + 1] <= s[b + 2] && v[k + 1] < 0) { p[k + 1] = s[b + 2]; r[a] = (Math.random() - .5) * .5; r[a + 2] = (Math.random() - .5) * .5; } }
      else s[b + 1] -= dt; // 落地以后躺一会儿，再缩没
      const z = s[b] * Math.min(1, t * 9 + .35) * Math.min(1, s[b + 1] / .7); if (z <= 0) { s[b] = 0; this.im.setMatrixAt(i, M.makeScale(0, 0, 0)); continue; } this.im.setMatrixAt(i, M.compose(V.set(p[k], p[k + 1], p[k + 2]), Q.setFromEuler(E.set(r[a], r[a + 1], r[a + 2])), S.setScalar(z))); this.live = Math.max(this.live, .5);
    }
    this.im.instanceMatrix.needsUpdate = true;
  }
  dispose() { this.im.removeFromParent(); this.im.dispose(); this.geo.dispose(); this.mat.dispose(); this.last.clear(); }
}
