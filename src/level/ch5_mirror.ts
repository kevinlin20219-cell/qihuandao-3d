// 花湖的倒影：隔一帧从水面底下反着拍一张（半尺寸，只拍天空、远山、地形、大树和岸上的道具，不拍草和人），水面按投影取用。低画质不拍，退回倒影拍摄点那一套。
import * as THREE from 'three';
import type { Ch5World } from './ch5_world';

const LAYER = 3, Y = -.28;
export class Mirror {
  rt = new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, samples: 0, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); private cam = new THREE.PerspectiveCamera(); private n = 0; private lit = new WeakSet<THREE.Object3D>(); private size = new THREE.Vector2();
  constructor(private w: Ch5World, extra: (THREE.Object3D | null)[]) {
    this.cam.layers.set(LAYER); const re = /_(sky|hills_far|terrain|skt?[A-H][MF]?|gt?[KMN][MF]?|bigTF?|bigCF?|oak\w*|pine\w*|bam\w*)$/; w.group.traverse((o) => { if (re.test(o.name)) o.layers.enable(LAYER); }); for (const o of extra) o?.layers.enable(LAYER); w.mirror.tMir.value = this.rt.texture;
  }
  /** 返回这一帧有没有拍（拍过要让主镜头重新挑一遍草木） */
  shoot(R: THREE.WebGLRenderer, scene: THREE.Scene, c: THREE.PerspectiveCamera, O: THREE.Vector3): boolean {
    const w = this.w, z = c.position.z - O.z, on = !w.lite && z < 15 && z > -84 && c.position.y > Y + .2; if (!on) { if (!w.lite && z >= 15) { this.n = 0; w.mirror.uMir.value = 0; } if (w.lite) w.mirror.uMir.value = 0; return false; }
    if (w.mirror.uMir.value > .5 && this.n++ % 2) return false;
    const m = this.cam; m.fov = c.fov + 4; m.aspect = c.aspect; m.near = c.near; m.far = 1200; m.updateProjectionMatrix(); m.position.set(c.position.x, 2 * Y - c.position.y, c.position.z); const d = c.getWorldDirection(new THREE.Vector3()); m.up.set(0, 1, 0); m.lookAt(m.position.x + d.x, m.position.y - d.y, m.position.z + d.z); m.updateMatrixWorld(true);
    // 斜着的近裁面：水面以下的东西不进倒影
    { const pl = new THREE.Plane(new THREE.Vector3(0, 1, 0), -(Y + .02)).applyMatrix4(m.matrixWorldInverse), v = new THREE.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), P = m.projectionMatrix, e = P.elements, q = new THREE.Vector4((Math.sign(v.x) + e[8]) / e[0], (Math.sign(v.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); w.mirror.uMirM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(P).multiply(m.matrixWorldInverse); v.multiplyScalar(2 / v.dot(q)); e[2] = v.x; e[6] = v.y; e[10] = v.z + 1; e[14] = v.w; m.projectionMatrixInverse.copy(P).invert(); }
    R.getDrawingBufferSize(this.size); const W = Math.max(256, Math.min(900, this.size.x >> 1)), H = Math.max(160, Math.round(W * this.size.y / this.size.x)); if (this.rt.width !== W || this.rt.height !== H) this.rt.setSize(W, H);
    scene.traverse((o) => { if ((o as THREE.Light).isLight && !this.lit.has(o)) { this.lit.add(o); o.layers.enable(LAYER); } });
    w.cullMirror(m); const r0 = R.getRenderTarget(), au = R.shadowMap.autoUpdate, nu = R.shadowMap.needsUpdate, ac = R.autoClear, bg = scene.background; R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = false; R.autoClear = true; scene.background = null; R.setRenderTarget(this.rt); R.render(scene, m); R.setRenderTarget(r0); scene.background = bg; R.shadowMap.autoUpdate = au; R.shadowMap.needsUpdate = nu; R.autoClear = ac; w.mirror.uMir.value = 1; return true;
  }
  dispose() { this.rt.dispose(); }
}
