// 园丁机器人（第四章）的外观。模型和贴图由 tools/envart/ch4/robot/ 做好（robot4.wasm、robot4.webp、robot4n.webp），这里只管受光。
// 贴图的透明通道记的是光泽：0 哑光（锈、青苔、橡胶），中间是漆面，接近 1 是铜和铁。反光是算出来的一片温室：上面天光、中间绿、下面木地板，不用环境贴图。
import * as THREE from 'three';

const FRAG = `uniform vec3 uSunW; uniform float uGlow; varying vec4 vC; float gG;
vec3 envR(vec3 r, float ro) { float w = mix(.05, .55, ro); vec3 c = mix(vec3(.150, .092, .048), vec3(.30, .40, .27), smoothstep(-.08 - w, .04 + w, r.y)); c = mix(c, vec3(.66, .84, .96), smoothstep(.16 - w * .5, .50 + w, r.y));
  float az = atan(r.x, r.z), b = smoothstep(.90 - ro * .5, 1., abs(cos(az * 6.))) * smoothstep(.12, .3, r.y) * (1. - ro); return c * (1. - .45 * b) + vec3(1., .86, .58) * (pow(max(dot(r, uSunW), 0.), mix(420., 14., sqrt(ro))) * mix(2.6, .55, sqrt(ro))); }
#include <common>`;
export class BotKit {
  private geo = new Map<string, THREE.BufferGeometry>(); private res: { dispose(): void }[] = []; readonly mat: THREE.MeshLambertMaterial; /** 小窗和指示灯亮不亮：0–1 */ glow = { value: 1 }; private pairs: [THREE.Mesh, THREE.Mesh][] = []; private far = false;
  private constructor(map: THREE.Texture, nor: THREE.Texture, buf: ArrayBuffer, sun: THREE.Vector3) {
    map.flipY = nor.flipY = false; map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 6; nor.anisotropy = 2; const hl = new Uint32Array(buf, 0, 1)[0], H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))) as Record<string, [number, number, number]>;
    for (const [k, [off, nv, ni]] of Object.entries(H)) { let p = 4 + hl + off; const g = new THREE.BufferGeometry(), cut = (n: number) => buf.slice(p, p += n), at = (n: string, a: THREE.TypedArray, z: number, norm: boolean) => g.setAttribute(n, new THREE.BufferAttribute(a, z, norm)); at('position', new Float32Array(cut(nv * 12)), 3, false); at('normal', new Int8Array(cut(nv * 4)), 4, true); at('uv', new Uint16Array(cut(nv * 4)), 2, true); at('vcol', new Uint8Array(cut(nv * 4)), 4, true); g.setIndex(new THREE.BufferAttribute(new Uint16Array(cut(ni * 2)), 1)); g.computeBoundingSphere(); this.geo.set(k, g); this.res.push(g); }
    const m = this.mat = new THREE.MeshLambertMaterial({ map, normalMap: nor }); m.normalScale.set(1, 1); this.res.push(map, nor, m); m.customProgramCacheKey = () => 'ch4bot';
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, { uSunW: { value: sun }, uGlow: this.glow }); s.vertexShader = s.vertexShader.replace('#include <common>', 'attribute vec4 vcol; varying vec4 vC;\n#include <common>').replace('#include <begin_vertex>', '#include <begin_vertex>\n  vC = vcol;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', FRAG).replace('#include <map_fragment>', '#include <map_fragment>\n  gG = sampledDiffuseColor.a; diffuseColor.a = 1.;').replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
  { vec3 vd = normalize(vViewPosition), nw = inverseTransformDirection(normal, viewMatrix), vw = inverseTransformDirection(vd, viewMatrix); float nv = saturate(dot(normal, vd)), met = smoothstep(.62, .80, gG), coat = smoothstep(.15, .48, gG) * (1. - met), ro = met > .5 ? mix(.55, .16, smoothstep(.68, .95, gG)) : mix(.6, .22, smoothstep(.2, .55, gG)); vec3 alb = diffuseColor.rgb;
    float lit = clamp(dot(reflectedLight.directDiffuse, vec3(.4)) / max(dot(alb, vec3(.4)), .01), 0., 1.); vec3 R = reflect(-vw, nw); vec3 e = envR(R, ro); e = mix(e * .55, e, lit) * vC.r;
    reflectedLight.indirectDiffuse *= vC.r; reflectedLight.directDiffuse *= mix(.55, 1., vC.r); float df = 1. - .50 * met; reflectedLight.directDiffuse *= df; reflectedLight.indirectDiffuse *= df;
    totalEmissiveRadiance += e * (met * (alb * 1.30 + .03) + coat * (.035 + .40 * pow(1. - nv, 4.))); totalEmissiveRadiance += alb * vC.b * uGlow * 1.15; }`);
    };
  }
  static async load(base: string, sun: THREE.Vector3): Promise<BotKit> {
    const L = new THREE.TextureLoader(), again = <T>(f: () => Promise<T>, k = 2): Promise<T> => f().catch((e) => { if (k <= 0) throw e; return new Promise((ok) => setTimeout(ok, 600)).then(() => again(f, k - 1)); });
    const [m, n, b] = await Promise.all([again(() => L.loadAsync(base + 'robot4.webp')), again(() => L.loadAsync(base + 'robot4n.webp')), again(() => fetch(base + 'robot4.wasm').then((r) => { if (!r.ok) throw new Error('robot4 ' + r.status); return r.arrayBuffer(); }))]); return new BotKit(m, n, b, sun);
  }
  /** 挂一件（bot 机身、arm 水枪、lid 舱盖）：近处精模、远处简模，两个里只画一个 */
  put(name: 'bot' | 'arm' | 'lid', to: THREE.Object3D) { const [a, b] = [name, name + '_f'].map((k) => { const o = new THREE.Mesh(this.geo.get(k)!, this.mat); o.name = 'ch4_bot_' + k; o.castShadow = o.receiveShadow = true; to.add(o); return o; }); b.visible = false; this.pairs.push([a, b]); return a; }
  /** 离镜头多远（米）换简模 */
  lod(d: number) { const f = d > (this.far ? 15 : 17); if (f === this.far) return; this.far = f; for (const [a, b] of this.pairs) { a.visible = !f; b.visible = f; } }
  dispose() { for (const r of this.res) r.dispose(); }
}
