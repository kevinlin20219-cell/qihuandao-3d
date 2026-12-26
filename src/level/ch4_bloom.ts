// 喷嚏花（大花）的外观。模型和贴图由 tools/envart/ch4/flower/ 做好（flower4.wasm、flower4.webp、flower4n.webp），这里只管上色、受光和表情。
// 花瓣的贴图只画了深浅和冷暖，颜色按粉、橙、紫三套色谱换；憋气、打喷嚏时的花瓣、眼皮、嘴、眉毛都在着色器里动，程度从花头的缩放推出来，不碰玩法。
import * as THREE from 'three';

/** 每朵花的色谱：最深、深、主色、亮、最亮（线性值），再加偏暖、偏冷时各通道加减多少 */
const RAMP: number[][][] = [
  [[.105, .004, .038], [.400, .016, .128], [.735, .088, .300], [.880, .300, .470], [.965, .670, .680], [.06, .50, -.22], [-.12, -.40, .45]],
  [[.110, .008, .006], [.460, .034, .012], [.850, .145, .026], [.945, .365, .072], [.965, .670, .270], [.04, .42, .10], [-.02, -.50, .60]],
  [[.040, .010, .120], [.165, .045, .360], [.340, .140, .620], [.540, .320, .800], [.815, .640, .930], [.42, .10, -.12], [-.40, .05, .22]],
];
/** 平时闭着多少：左眼、右眼（面对花看） */
const REST: [number, number][] = [[.0, .0], [.0, .0], [.0, 1]];
const VERT = `attribute vec4 vcol, aShut, aOpen; uniform vec4 uW; uniform vec2 uC; varying vec4 vC;
#include <common>`;
/** 顶点：花瓣绕着根部弯（憋气往上收、打喷嚏往后甩），脸按「闭眼」「张嘴」两组位移走 */
const MOVE = `
  vC = vcol; float pA = vcol.a * 255.; vec3 pQ = position; vec3 objectNormal = normal;
  if (pA > 215.) { float az = vcol.b * 6.2831853; vec2 d = vec2(sin(az), cos(az)); float fr = d.y * .5 + .5, k = vcol.g;
    float ar = .345 * (1.319 - k), ff = smoothstep(.55, .95, fr); /* 前面的瓣中段抬得多、瓣尖还往下垂，正面一直朝着镜头 */
    float an = k * (uW.x * mix(.24, ar, ff) + uW.y * mix(-.38, ar * .8, ff) + (sin(uW.z * 1.15 + az * 2. + uW.w) * .022 + sin(uW.z * 2.3 + az * 5.) * .008) * (1. - .75 * fr * fr) + sin(uW.z * 34. + az * 7.) * .022 * smoothstep(.75, 1., uW.x));
    float r = dot(pQ.xz, d) - .18, y = pQ.y + .14, c = cos(an), s = sin(an); pQ.xz += d * (r * c - y * s - r); pQ.y += r * s + y * c - y;
    float nr = dot(objectNormal.xz, d), ny = objectNormal.y; objectNormal.xz += d * (nr * c - ny * s - nr); objectNormal.y = nr * s + ny * c; }
  if (aShut.w < .99) { float c = position.x < 0. ? uC.x : uC.y; pQ += aShut.xyz * .25 * c + objectNormal * aShut.w * c * (1. - c); pQ += aOpen.xyz * .25 * min(1.12, uW.x + uW.y * 1.12); }
#ifdef USE_TANGENT
  vec3 objectTangent = vec3( tangent.xyz );
#endif`;
const FRAG = `uniform vec3 uR[7]; varying vec4 vC; float gThin, gWrap, gLit = 0.;
vec3 rampT(float t) { t = clamp(t, 0., 1.); return t < .28 ? mix(uR[0], uR[1], t / .28) : t < .56 ? mix(uR[1], uR[2], (t - .28) / .28) : t < .80 ? mix(uR[2], uR[3], (t - .56) / .24) : mix(uR[3], uR[4], (t - .80) / .20); }
#include <common>`;
/** 受光：花瓣和叶子薄，背光的一面透一点出来；绒面的明暗交界放软 */
const LIGHT = THREE.ShaderChunk.lights_lambert_pars_fragment.replace(/float dotNL = [\s\S]*?BRDF_Lambert\( material.diffuseColor \);/, `float nl = dot(geometryNormal, directLight.direction), f = saturate((nl + gWrap) / (1. + gWrap));
	reflectedLight.directDiffuse += directLight.color * (f * f * .35 + f * .65) * BRDF_Lambert(material.diffuseColor);
	reflectedLight.directDiffuse += directLight.color * gThin * saturate(-nl * .75 + .25) * BRDF_Lambert(material.diffuseColor * material.diffuseColor * 1.5 + material.diffuseColor * .12);`);

/** 脸和绒毛上的影子淡一点：额头不出现脏脏的一块 */
const BEGIN = THREE.ShaderChunk.lights_fragment_begin.replace(/\? getShadow\(/g, '? gLit + (1. - gLit) * getShadow(');

type U = { value: any };
/** 打喷嚏喷出来的花粉：一颗颗金色小粒，从鼻子前面往前上方冲出去，慢下来，飘落。uS：开始后几秒、多响 */
const SPRAY_V = `attribute vec4 aR; uniform vec4 uS; varying vec3 vCo; varying float vS;
void main() { float t = max(0., uS.x - aR.w * .10), k = uS.y, li = clamp(t / (.75 + aR.w * .65), 0., 1.), e = (1. - exp(-t * 3.4)) / 3.4; vec3 v = normalize(vec3(position.x * .95, .62 + position.y * .60, .72 + position.z * .50)) * (3.4 + 3.6 * aR.x) * (.35 + .65 * k);
  vec3 p = vec3(position.x * .10, .16, .42) + v * e + vec3(sin(t * 4. + aR.y * 40.) * .05, -.42 * t * t, cos(t * 3.3 + aR.x * 50.) * .05) * min(1., t * 2.); vec4 mv = modelViewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * mv; vS = (t <= 0. || li >= 1. || aR.z > k * 1.1) ? 0. : (1. - li * li) * smoothstep(0., .04, t);
  gl_PointSize = vS * (.009 + .019 * aR.y * aR.y) * length(modelMatrix[1].xyz) * projectionMatrix[1][1] * uS.z / -mv.z; vCo = mix(vec3(.62, .22, .012), vec3(.90, .50, .070), aR.x); if (vS <= 0.) gl_Position = vec4(2., 2., 2., 1.); }`;
const SPRAY_F = `varying vec3 vCo; varying float vS; void main() { vec2 q = gl_PointCoord * 2. - 1.; float r = dot(q, q); if (r > 1.) discard; gl_FragColor = vec4(vCo * (.62 + .55 * smoothstep(.9, -.6, dot(q, vec2(.5, .75)))), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
export class BloomLook {
  /** 跟着花头胀缩、转向镜头的部分 */
  head = new THREE.Group(); base: THREE.Mesh; private near: THREE.Mesh[]; private far: THREE.Mesh; private w = new THREE.Vector4(); private c = new THREE.Vector2(); private blink = 2; private seed: number; private blow = 0; private s = new THREE.Vector4(9, 0, 900, 0); private spray: THREE.Points;
  constructor(geo: Map<string, THREE.BufferGeometry>, mat: THREE.Material & { userData: Record<string, U> }, dust: THREE.BufferGeometry, dm: THREE.ShaderMaterial, readonly size: number, private v: number) {
    dm.uniforms.uS = { value: this.s }; this.spray = new THREE.Points(dust, dm); this.spray.name = 'ch4_bloom_spray'; this.spray.scale.setScalar(size); this.spray.visible = false; this.spray.frustumCulled = false; this.head.add(this.spray);
    const mesh = (n: string, to?: THREE.Object3D) => { const o = new THREE.Mesh(geo.get(n)!, mat); o.name = 'ch4_bloom_' + n; o.scale.setScalar(size); o.castShadow = n !== 'base'; o.receiveShadow = true; to?.add(o); return o; };
    this.near = [mesh('bloom', this.head), mesh('face', this.head)]; this.far = mesh('far', this.head); this.far.visible = false; this.base = mesh('base'); this.base.position.y = .42 * size; mat.userData.uW.value = this.w; mat.userData.uC.value = this.c; this.seed = v * 2.7; this.w.w = this.seed;
  }
  /** t 秒；dist 离镜头多远；sx 玩法给花头的横向缩放（大于 1 在憋气，小于 1 在打喷嚏）；blow、force 第几个喷嚏、多响；px 画面高（像素） */
  update(dt: number, t: number, dist: number, sx: number, blow = 0, force = 0, px = 900) {
    if (blow !== this.blow) { this.blow = blow; this.s.set(0, force, px, 0); } this.s.x += dt; this.spray.visible = this.s.x < 1.7 && dist < 40;
    const near = dist < (this.far.visible ? 11 : 12.5) * this.size, W = this.w; for (const o of this.near) o.visible = near; this.base.visible = near; this.far.visible = !near;
    const I = Math.min(1, Math.max(0, (sx - 1) / .28)), E = Math.min(1, Math.max(0, (1 - sx) / .25)); W.set(I, E, t, this.seed); if (!near) return;
    this.blink -= dt; if (this.blink < -.16) this.blink = 1.6 + ((t * 7.13 + this.seed) % 1) * 3.2; const b = this.blink < 0 ? Math.sin(-this.blink / .16 * Math.PI) : 0, s = (x: number) => { const k = Math.min(1, Math.max(0, (x - .42) / .43)); return k * k * (3 - 2 * k); };
    const q = Math.max(s(I), Math.min(1, E * 1.6)), R = REST[this.v % 3]; this.c.set(Math.max(R[0], b, q), Math.max(R[1], b, q));
  }
}
export class BloomKit {
  private geo: Map<string, THREE.BufferGeometry>[] = []; private res: { dispose(): void }[] = []; private dust = new THREE.BufferGeometry();
  private constructor(private map: THREE.Texture, private nor: THREE.Texture, buf: ArrayBuffer) {
    map.flipY = nor.flipY = false; map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 4; nor.anisotropy = 2; this.res.push(map, nor, this.dust);
    { const n = 90, r = (i: number, k: number) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); }; this.dust.setAttribute('position', new THREE.BufferAttribute(Float32Array.from({ length: n * 3 }, (_, i) => r(i, 1) * 2 - 1), 3)); this.dust.setAttribute('aR', new THREE.BufferAttribute(Float32Array.from({ length: n * 4 }, (_, i) => r(i, 2)), 4)); }
    const hl = new Uint32Array(buf, 0, 1)[0], H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))) as Record<string, [number, number, number, number]>;
    // 第二套是左右镜像：两朵挨着的花不是同一个样子
    for (const flip of [false, true]) { const G = new Map<string, THREE.BufferGeometry>(); this.geo.push(G);
      for (const [k, [off, nv, ni, mo]] of Object.entries(H)) { let p = 4 + hl + off; const g = new THREE.BufferGeometry(), cut = (n: number) => buf.slice(p, p += n), at = (n: string, a: THREE.TypedArray, z: number, norm: boolean, sg = 0) => { if (flip && sg) for (let i = 0; i < a.length; i += z) a[i] = -a[i]; g.setAttribute(n, new THREE.BufferAttribute(a, z, norm)); };
        at('position', new Float32Array(cut(nv * 12)), 3, false, 1); at('normal', new Int8Array(cut(nv * 4)), 4, true, 1); at('uv', new Uint16Array(cut(nv * 4)), 2, true); const c = new Uint8Array(cut(nv * 4)); if (flip) for (let i = 2; i < c.length; i += 4) c[i] = (256 - c[i]) & 255; at('vcol', c, 4, true);
        if (mo) { at('aShut', new Int16Array(cut(nv * 8)), 4, true, 1); at('aOpen', new Int16Array(cut(nv * 8)), 4, true, 1); }
        const ix = new Uint16Array(cut(ni * 2)); if (flip) for (let i = 0; i < ni; i += 3) { const a = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = a; } g.setIndex(new THREE.BufferAttribute(ix, 1)); g.computeBoundingSphere(); g.boundingSphere!.radius *= 1.25; this.res.push(g); G.set(k, g); } }
  }
  /** base：本章资源目录；网络抖动时自动重试两次 */
  static async load(base: string): Promise<BloomKit> {
    const L = new THREE.TextureLoader(), again = <T>(f: () => Promise<T>, k = 2): Promise<T> => f().catch((e) => { if (k <= 0) throw e; return new Promise((ok) => setTimeout(ok, 600)).then(() => again(f, k - 1)); });
    const [m, n, b] = await Promise.all([again(() => L.loadAsync(base + 'flower4.webp')), again(() => L.loadAsync(base + 'flower4n.webp')), again(() => fetch(base + 'flower4.wasm').then((r) => { if (!r.ok) throw new Error('flower4 ' + r.status); return r.arrayBuffer(); }))]); return new BloomKit(m, n, b);
  }
  make(size: number, v: number) {
    const m = new THREE.MeshLambertMaterial({ map: this.map, normalMap: this.nor, side: THREE.DoubleSide }), u: Record<string, U> = { uW: { value: null }, uC: { value: null }, uR: { value: RAMP[v % 3].map((c) => new THREE.Vector3(...c)) } }; m.shadowSide = THREE.DoubleSide; m.normalScale.set(1, 1); Object.assign(m.userData, u); this.res.push(m);
    m.customProgramCacheKey = () => 'ch4bloom'; m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, u);
      s.vertexShader = s.vertexShader.replace('#include <common>', VERT).replace('#include <beginnormal_vertex>', MOVE).replace('#include <begin_vertex>', 'vec3 transformed = pQ;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', FRAG).replace('#include <lights_lambert_pars_fragment>', LIGHT).replace('#include <lights_fragment_begin>', BEGIN).replace('#include <map_fragment>', `#include <map_fragment>
  float pA = vC.a * 255.; gLit = pA > 40. && pA < 80. ? .50 : 0.; gThin = pA > 215. ? mix(.25, .75, vC.g) : pA > 120. ? .45 : 0.; gWrap = pA > 215. ? .18 : pA > 90. && pA < 110. ? .45 : pA > 50. && pA < 80. ? .40 : .10;
  if (pA > 215.) { vec3 q = diffuseColor.rgb; float tn = q.g, hs = clamp((q.r - q.b) * 2., -1., 1.); if (pA < 232.) tn -= .09; if (!gl_FrontFacing) tn = tn * .70 + .14; /* 背面淡一些 */ diffuseColor.rgb = max(vec3(.004), rampT(tn) * (1. + (hs > 0. ? uR[5] * hs : uR[6] * -hs))); }`)
        .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
  { float ao = vC.r, rim = pow(1. - saturate(abs(dot(normal, normalize(vViewPosition)))), 3.); bool soft = pA > 50. && pA < 110. || pA > 215.; vec3 ab = mix(vec3(ao * ao), sqrt(max(diffuseColor.rgb, vec3(0.))), .45 * (1. - ao) * ao); /* 暗处带一点自己的颜色：瓣缝里是深粉，不是黑 */
    reflectedLight.indirectDiffuse *= mix(vec3(ao), ab, .5) * 1.10; reflectedLight.directDiffuse *= mix(.42, 1., smoothstep(.05, .62, ao)); if (soft) reflectedLight.indirectDiffuse += diffuseColor.rgb * rim * .16 * ao; if (pA < 40.) totalEmissiveRadiance += diffuseColor.rgb * .16; else if (pA < 110.) { reflectedLight.indirectDiffuse *= vec3(1.16, 1.0, .80); totalEmissiveRadiance += diffuseColor.rgb * vec3(.115, .070, .030) * ao; } /* 黄色在影子里要偏橙，不能发绿 */ }`);
    };
    const dm = new THREE.ShaderMaterial({ vertexShader: SPRAY_V, fragmentShader: SPRAY_F }); this.res.push(dm); return new BloomLook(this.geo[v % 2], m as never, this.dust, dm, size, v);
  }
  dispose() { for (const r of this.res) r.dispose(); }
}
