// 码头、小船、桨、两张实验台、星星木牌、帐篷的新美术（用户 12-30 00:12）。模型和贴图由 tools/envart/ch3/props3.py 生成；这里把布点表里旧的几件换掉，位置和朝向照旧，碰撞不变，绘制次数不变。
// 会动的几件（船、桨、木牌、松动的木板）由 ch3_art.ts 的 dress() 来拿：prop('boat3') 有新的就给新的。
import * as THREE from 'three';

type Host = { srcs: { mat: Float32Array; cells: unknown[]; lod: { near: string[] } }[]; geoMap: Map<string, THREE.BufferGeometry>; woodMat: THREE.Material | null; group: THREE.Group };
const FIXED = ['pierB', 'pierR', 'plat', 'table3', 'bench3', 'tent'];
// 木纹、绳子、布面凹凸：照贴图的明暗把朝向推一点点，近处才有，远了自动没有；近水的木头发黑
const BUMP = `
  { vec2 tx = vMapUv * vec2(2048., 1024.); float px = max(length(dFdx(tx)), length(dFdy(tx))), near = smoothstep(3.2, .9, px) * (vMapUv.x > .5 && vMapUv.y > .75 && vMapUv.y < .938 ? 0. : 1.); if (near > .0 && vC.b < .9) { float h = dot(texture2D(map, vMapUv).rgb, vec3(.33)); vec3 qx = dFdx(-vViewPosition), qy = dFdy(-vViewPosition), r1 = cross(qy, normal), r2 = cross(normal, qx); float dt = dot(qx, r1); vec3 gr = sign(dt) * (dFdx(h) * r1 + dFdy(h) * r2); normal = normalize(abs(dt) * normal - clamp(gr * .016, -abs(dt) * .55, abs(dt) * .55) * near); }
    diffuseColor.rgb *= mix(vec3(.46, .52, .56), vec3(1.), smoothstep(-.52, -.12, vWP.y)); }`;
export class Ch3Props {
  private own: { dispose(): void }[] = []; private ims: THREE.InstancedMesh[] = []; private dead = false; private mat: THREE.MeshLambertMaterial | null = null; private W: Host | null = null; private lid: THREE.MeshBasicMaterial | null = null;
  async load(world: unknown, url: string) {
    const W = world as Host, wm = W.woodMat as THREE.MeshLambertMaterial | null; if (!wm || !W.geoMap.get('n_pierB')) return;
    const t = await new THREE.TextureLoader().loadAsync(url).catch(() => null); if (!t) return; if (this.dead) { t.dispose(); return; } // 贴图没下到就留着旧的
    t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = wm.clone(); m.map = t; m.shadowSide = wm.shadowSide; m.alphaTest = 0; m.alphaToCoverage = false; m.customProgramCacheKey = () => 'ch3_props';
    m.onBeforeCompile = (s, r) => { wm.onBeforeCompile.call(wm, s, r); const N = 'vec3 nonPerturbedNormal = normal;'; s.fragmentShader = s.fragmentShader.replace(N, N + BUMP).replace(/if \(vMapUv\.x > \.875 && vMapUv\.y > \.5 && vMapUv\.y < \.75\) diffuseColor\.rgb \*= vec3\(\.42, \.44, \.50\);/, ''); };
    this.own.push(t, m); this.mat = m; this.W = W;
    for (const k of FIXED) { const s = W.srcs.find((x) => x.lod.near[0] === k), g = W.geoMap.get('n_' + k); if (!s || !g) continue; s.cells = [];
      const im = new THREE.InstancedMesh(g, m, 1); im.setMatrixAt(0, new THREE.Matrix4().fromArray(s.mat)); im.name = 'ch3w_n_' + k; im.castShadow = im.receiveShadow = true; im.computeBoundingSphere(); W.group.add(im); this.ims.push(im); }
  }
  get on() { return !!this.mat; }
  /** 会动的几件：没有新的就返回 null，调用的地方用旧的 */
  prop(name: string) { const g = this.W?.geoMap.get('n_' + name); if (!g || !this.mat) return null; const im = new THREE.InstancedMesh(g, this.mat, 1); im.setMatrixAt(0, new THREE.Matrix4()); im.name = 'ch3w_prop_n_' + name; im.castShadow = im.receiveShadow = true; im.frustumCulled = false; this.ims.push(im);
    const k = name === 'boat3' ? this.W!.geoMap.get('n_mask3') : null; if (k) { this.lid ??= new THREE.MeshBasicMaterial({ transparent: true, colorWrite: false, side: THREE.DoubleSide, fog: false }); if (!this.own.includes(this.lid)) this.own.push(this.lid); const o = new THREE.Mesh(k, this.lid); o.renderOrder = .5; o.name = 'ch3w_boat_lid'; o.frustumCulled = false; im.add(o); } // 船舱里的挡板：只写深度。湖水是半透明、最后画的，船歪了也不会从船里冒出来
    return im; }
  dispose() { this.dead = true; for (const im of this.ims) { im.removeFromParent(); im.dispose(); } for (const x of this.own) x.dispose(); this.ims = []; this.own = []; }
}
