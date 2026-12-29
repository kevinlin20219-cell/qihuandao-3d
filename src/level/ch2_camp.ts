// 营地的帐篷和野餐毯（用户 12-29 23:43「太简陋，需要美化」）。模型和贴图由 tools/envart/ch2/camp.py 生成；这里把布点表里旧的两件换掉，位置和朝向照旧，碰撞不变，绘制次数也不变。
import * as THREE from 'three';

type Host = { srcs: { mat: Float32Array; cells: unknown[]; lod: { near: string[] } }[]; geoMap: Map<string, THREE.BufferGeometry>; woodMat: THREE.Material | null; group: THREE.Group };
export class Ch2Camp {
  private own: { dispose(): void }[] = []; private ims: THREE.InstancedMesh[] = []; private dead = false;
  async load(world: unknown, url: string) {
    const W = world as Host, wm = W.woodMat as THREE.MeshLambertMaterial | null; if (!wm || !W.geoMap.get('campTent')) return;
    const t = await new THREE.TextureLoader().loadAsync(url).catch(() => null); if (!t) return; if (this.dead) { t.dispose(); return; } // 贴图没下到就留着旧的
    t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const m = wm.clone(); m.map = t; m.shadowSide = wm.shadowSide; m.alphaTest = 0; m.alphaToCoverage = false; m.customProgramCacheKey = () => 'ch2w_camp'; m.onBeforeCompile = (s, r) => wm.onBeforeCompile.call(wm, s, r); this.own.push(t, m);
    for (const [k, n] of [['tent', 'campTent'], ['rug', 'campPic']] as const) { const s = W.srcs.find((x) => x.lod.near[0] === k), g = W.geoMap.get(n); if (!s || !g) continue; s.cells = [];
      const im = new THREE.InstancedMesh(g, m, 1); im.setMatrixAt(0, new THREE.Matrix4().fromArray(s.mat)); im.name = 'ch2w_' + n; im.castShadow = im.receiveShadow = true; im.computeBoundingSphere(); W.group.add(im); this.ims.push(im); }
  }
  dispose() { this.dead = true; for (const im of this.ims) { im.removeFromParent(); im.dispose(); } for (const x of this.own) x.dispose(); this.ims = []; this.own = []; }
}
