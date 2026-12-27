// 第五章的道具材质：模型每个顶点带颜色、遮蔽和材质编号（tools/envart/ch5/kit5.py 里那 16 种），木纹、石纹、竹子、朱漆、纸、毛……都在这里画；光照和环境引擎同一套，道具和草木在一个光里。
import * as THREE from 'three';

type U = Record<string, THREE.IUniform>;
type Sh = { vertexShader: string; fragmentShader: string; uniforms: Record<string, THREE.IUniform> };
export interface KitEnv { U: U; T: U; cloud: string; amb: string; soft: (s: Sh, k?: number) => void; ambient: (ao: string, cs?: string) => string; sky: [string, string] }
/** 一份能单独发亮、改色的材质：glow = 颜色和亮度（毛皮上当染色用），mul = 整体乘一个颜色 */
export interface KitMat { m: THREE.MeshPhongMaterial; glow: THREE.Vector4; mul: THREE.Color; /** 毛有几层 */ lay: { value: number } }

export class Kit {
  private geo = new Map<string, THREE.BufferGeometry>(); private mats: THREE.Material[] = []; private meshes: THREE.InstancedMesh[] = []; readonly base: KitMat; private furT = { value: 0 };
  constructor(buf: ArrayBuffer, private E: KitEnv) { this.add(buf); this.base = this.mat(); }
  /** 再装一包道具（支线的 side5） */
  add(buf: ArrayBuffer) {
    const hl = new Uint32Array(buf, 0, 1)[0], H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))) as Record<string, [number, number, number]>;
    for (const [k, [off, nv, ni]] of Object.entries(H)) {
      let p = 4 + hl + off; const g = new THREE.BufferGeometry(), at = (n: string, A: THREE.TypedArray, sz: number, norm: boolean) => { g.setAttribute(n, new THREE.BufferAttribute(A, sz, norm)); };
      at('position', new Float32Array(buf.slice(p, p += nv * 12)), 3, false); at('normal', new Int8Array(buf.slice(p, p += nv * 4)), 4, true); at('uv', new Uint16Array(buf.slice(p, p += nv * 4)), 2, true); at('kcol', new Uint8Array(buf.slice(p, p += nv * 4)), 4, true); at('kmat', new Uint8Array(buf.slice(p, p += nv * 4)), 4, true);
      g.setIndex(new THREE.BufferAttribute(new Uint16Array(buf.slice(p, p += ni * 2)), 1)); g.computeBoundingSphere(); this.geo.set(k, g);
    }
  }
  mat(o: { fur?: number; glass?: boolean } = {}): KitMat {
    const E = this.E, fur = o.fur ?? 0, m = new THREE.MeshPhongMaterial({ color: 0xffffff, ...(o.glass ? { transparent: true, opacity: .42, depthWrite: false, side: THREE.DoubleSide } : {}) }), glow = new THREE.Vector4(1, .72, .38, 0), mul = new THREE.Color(1, 1, 1), lay = { value: 9 }; this.mats.push(m); m.shadowSide = THREE.BackSide;
    m.customProgramCacheKey = () => 'ch5kit' + (fur ? 'fur' + fur : '') + (o.glass ? 'g' : '');
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, E.U, E.T, { uGlow: { value: glow }, uMul: { value: mul }, uLay: lay }); E.soft(s);
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 kcol, kmat; varying vec4 vK, vM; varying vec3 vWP, vOP, vON; varying vec2 vU; varying float vCS, vSh; uniform sampler2D tD1; uniform float uT; uniform vec2 uO; uniform vec4 uGlow; uniform float uLay; ${E.cloud}`)
        .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normal.xyz;')
        .replace('#include <begin_vertex>', `#include <begin_vertex>\nvK = kcol; vM = kmat; vU = uv * 32.; vOP = position; vON = normal.xyz; vSh = 0.;
  if (kmat.a > .01) { transformed.x += kmat.a * (.05 * sin(uT * 1.7 + position.x * 1.3 + position.z) + .02 * sin(uT * 4.1 + position.y * 5.)); transformed.z += kmat.a * .06 * sin(uT * 1.3 + position.x * 2.1); }
  ${fur ? `vSh = float(${fur === 2 ? 'gl_InstanceID >> 1' : 'gl_InstanceID'}) / max(1., uLay - 1.); if (kmat.b > .02 && kmat.b < .1 && (kmat.b > .045) != (uGlow.w > .5)) transformed = vec3(0., .5, 0.); { float fl = .058 * kmat.b; transformed += normal.xyz * fl * vSh + vec3(.010 * sin(uT * 1.1 + position.y * 9.), -.45, 0.) * fl * vSh * vSh; }` : ''}`)
        .replace('#include <project_vertex>', `#include <project_vertex>\n{ vec4 w5 = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\n w5 = instanceMatrix * w5;\n#endif\n vWP = (modelMatrix * w5).xyz - vec3(uO.x, 0., uO.y); vCS = cloudS(tD1, vWP.xz, uT); }`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vK, vM; varying vec3 vWP, vOP, vON; varying vec2 vU; varying float vCS, vSh; ${E.amb} uniform sampler2D tMat, tD0, tD1; uniform vec3 uSun, uSunC, uMul; uniform vec4 uGlow; float kH = .5, kB = 0., kS = .05, kP = 18.; int kI = 0; vec3 kSC = vec3(1.); vec4 K5, M5;
float hs3(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }`)
        .replace('#include <map_fragment>', `K5 = clamp(vK, 0., 1.); M5 = clamp(vM, 0., 1.); /* 细三角形在抗锯齿时会把颜色外推成负数，开方就坏掉整个画面 */ kI = int(M5.r * 255. + .5); vec3 c = pow(K5.rgb, vec3(2.2)) * uMul; float va = M5.b; vec3 nO = vON / max(length(vON), 1e-4), w3 = pow(abs(nO) + 1e-3, vec3(4.)); w3 /= w3.x + w3.y + w3.z; vec3 q = vOP, nW = inverseTransformDirection(normalize(vNormal), viewMatrix);
  #define TRI(T, ch, s) (texture2D(T, q.zy * s).ch * w3.x + texture2D(T, q.xz * s).ch * w3.y + texture2D(T, q.xy * s).ch * w3.z)
  float fw7 = max(fwidth(vU.x), fwidth(vU.y)), fk7 = smoothstep(.16, .03, fw7); /* 一个像素跨过多少纹路：太密就淡掉 */
  if (kI == 1) { float g = mix(.5, texture2D(tMat, vec2(vU.x * .38, vU.y * 2.3) + va * 7.).r, fk7), g2 = texture2D(tMat, vec2(vU.x * .09, vU.y * .7) + va * 3.).r, f = TRI(tMat, b, 1.7); kH = g * .7 + f * .3; c *= mix(.52, 1.36, g * .62 + g2 * .38) * mix(.88, 1.10, f); c = mix(c, vec3(dot(c, vec3(.33))) * vec3(1.04, 1., .95), .16 * smoothstep(.2, .9, nW.y)); kB = .010; }
  else if (kI == 2) { float h1 = TRI(tMat, g, .95), h2 = TRI(tMat, g, .27); kH = h1 * .65 + h2 * .35; c *= mix(.42, 1.42, kH); float mo = texture2D(tD1, vWP.xz * .43).g, gr = TRI(tD0, r, .9); c = mix(c, mix(vec3(.050, .080, .020), vec3(.225, .295, .080), gr), smoothstep(.56, .78, nW.y * .5 + mo * .7 + (gr - .5) * .3) * .75); kB = .035; }
  else if (kI == 3) { float h1 = TRI(tMat, b, 1.9), h2 = TRI(tMat, b, .45), h3 = TRI(tD0, b, .55); kH = h1 * .5 + h3 * .5; c *= mix(.60, 1.34, h1 * .35 + h2 * .30 + h3 * .35); float mo = texture2D(tD1, vWP.xz * .39 + vWP.y).g, gr = TRI(tD0, r, .8); c = mix(c, mix(vec3(.055, .085, .022), vec3(.23, .30, .085), gr), smoothstep(.60, .80, nW.y * .42 + mo * .75 + (gr - .5) * .3) * .62 * (1. - M5.g)); kB = .014; }
  else if (kI == 4) { float g = texture2D(tMat, vec2(vU.x * .10, vU.y * 2.6) + va * 5.).r, f = TRI(tMat, b, .7); c *= mix(.80, 1.16, g) * mix(.84, 1.12, f); kS = .20; kP = 30.; }
  else if (kI == 5) { float f = TRI(tMat, b, 1.1), g = texture2D(tMat, vec2(vU.x * .3, vU.y * 1.6)).r; c *= mix(.84, 1.12, f * .6 + g * .4); kS = .42; kP = 54.; }
  else if (kI == 6) { float g = mix(.5, texture2D(tMat, vec2(vU.x * .30, vU.y * 3.1) + va).r, smoothstep(.07, .012, fw7)), g2 = mix(.5, texture2D(tMat, vec2(vU.x * .09, vU.y * .9) + .3).r, smoothstep(.22, .05, fw7)); /* 茅草纹最密，早一点淡掉，檐口才没有网纹 */ kH = g; c *= mix(.42, 1.42, g * .65 + g2 * .35); float mo = texture2D(tD1, vWP.xz * .33).g; c = mix(c, vec3(.13, .19, .055) * (.6 + g), smoothstep(.56, .74, mo + (g - .5) * .3) * .55 * smoothstep(.2, .6, nW.y)); kB = .030; }
  else if (kI == 7) { float f = TRI(tMat, b, 2.3); c *= mix(.55, 1.05, f); kSC = pow(K5.rgb, vec3(1.4)) * 1.5; kS = 1.; kP = 38.; }
  else if (kI == 8) { float f = TRI(tMat, b, 1.3); c *= mix(.92, 1.05, f); kS = .02; }
  else if (kI == 9) { c = mix(c, uGlow.rgb, clamp(uGlow.a, 0., 1.) * M5.g); float f = TRI(tMat, b, .9); c *= mix(.80, 1.14, f); kS = 0.; ${fur ? `if (vSh > .01) { if (M5.b < .12) discard; vec3 p5 = mat3(.36, .48, -.8, -.8, .6, 0., .48, .64, .6) * vOP * 74.; vec3 ce = floor(p5); float r5 = hs3(ce); vec3 fr = fract(p5) - .5; float d5 = 1. - max(max(w3.x, w3.y), w3.z) > .6 ? length(fr) * .8 : length(fr - nO * dot(fr, nO)); float fw5 = smoothstep(.70, 1.35, length(fwidth(vOP)) * 74.); if (vSh > mix(.30 + .70 * r5, .55, fw5) || d5 > mix(.62 * (1.06 - vSh), 9., fw5)) discard; } c *= mix(mix(.66, 1.16, vSh), 1., smoothstep(.70, 1.35, length(fwidth(vOP)) * 74.));` : ''} }
  else if (kI == 10) { float f = TRI(tMat, b, 1.0), g = texture2D(tD1, vOP.xy * .5 + vOP.z * .3).g; c *= mix(.86, 1.08, f) * mix(.88, 1.06, g); kS = .10; kP = 24.; }
  else if (kI == 12) { vec2 w = sin(vU * 420.) * .5 + .5; float fd = smoothstep(5., 1.5, length(vViewPosition)); c *= 1. - fd * .16 * (w.x * w.y); c *= mix(.90, 1.08, TRI(tMat, b, .8)); kS = .01; }
  else if (kI == 13) { float gr = TRI(tD0, r, .85), g2 = TRI(tD0, r, .33); kH = gr; c *= mix(.42, 1.45, gr * .6 + g2 * .4); kB = .03; kS = 0.; }
  else if (kI == 14) { float g = texture2D(tMat, vec2(vU.x * .4, vU.y * 1.2)).r; c *= mix(.86, 1.12, g); kS = .10; kP = 22.; }
  else if (kI == 15 || kI == 11) { kS = .6; kP = 90.; }
  c *= mix(vec3(.52, .50, .53), vec3(1.), smoothstep(.15, .85, K5.a)); diffuseColor.rgb = c;`)
        .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); if (kB > 0.) { vec3 n0 = normal, px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, n0), r2 = cross(n0, px); float de = dot(px, r1); vec3 gd = sign(de) * (dFdx(kH) * r1 + dFdy(kH) * r2) * kB * smoothstep(16., 4., length(vViewPosition)); normal = normalize(max(abs(de), 1e-8) * n0 - gd); } vec3 nonPerturbedNormal = normal;')
        .replace('#include <lights_phong_fragment>', '#include <lights_phong_fragment>\nmaterial.specularColor = kSC * kS; material.specularShininess = kP; material.specularStrength = 1.;')
        .replace('#include <lights_fragment_end>', E.ambient('K5.a') + `
  { vec3 V = normalize(vViewPosition), sv = normalize((viewMatrix * vec4(uSun, 0.)).xyz); float nv = clamp(dot(normal, V), 0., 1.), bk = pow(clamp(dot(V, -sv) * .5 + .5, 0., 1.), 3.); reflectedLight.directSpecular *= (.35 + .65 * K5.a) * vCS; vec3 R = inverseTransformDirection(reflect(-V, normal), viewMatrix), sk = mix(${E.sky[0]}, ${E.sky[1]}, smoothstep(.0, .6, R.y)); sk = mix(vec3(.20, .24, .16), sk, smoothstep(-.12, .08, R.y));
    if (kI == 8) { reflectedLight.directDiffuse += diffuseColor.rgb * uSunC * (.16 + .55 * bk); totalEmissiveRadiance += diffuseColor.rgb * uGlow.rgb * (uGlow.a * .30 + .16) * M5.g; }
    else if (kI == 14) { reflectedLight.directDiffuse += diffuseColor.rgb * vec3(1., 1.15, .6) * uSunC * (.10 + .55 * bk); totalEmissiveRadiance += (diffuseColor.rgb + .1) * uGlow.rgb * uGlow.a * M5.g; }
    else if (kI == 11) { reflectedLight.indirectDiffuse *= .25; reflectedLight.directDiffuse *= .15; totalEmissiveRadiance += sk * .92 + vec3(.55, .75, .80) * uGlow.a * M5.g; }
    else if (kI == 9) { reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3(1.1, 1.0, .92) * pow(1. - nv, 2.2) * .55 * (nW.y * .5 + .6); }
    else { totalEmissiveRadiance += (diffuseColor.rgb * .8 + .12) * uGlow.rgb * uGlow.a * M5.g; if (kS > .15) totalEmissiveRadiance += sk * pow(1. - nv, 4.) * kS * .55 * K5.a; } }`);
    };
    return { m, glow, mul, lay };
  }
  has(n: string) { return this.geo.has(n); }
  /** 固定不动的大件（小路、茶亭、石板……）的网格：草坪用来避开它们 */
  flats() { return [...this.geo].filter(([n]) => n.startsWith('st_')).map(([, g]) => ({ p: g.attributes.position.array, i: g.index!.array })); }
  mesh(name: string, k: KitMat = this.base, shadow = true) { const g = this.geo.get(name); if (!g) { console.warn('第五章：没有道具', name); return null; } const o = new THREE.Mesh(g, k.m); o.name = 'k5_' + name; o.castShadow = shadow; o.receiveShadow = true; return o; }
  /** 毛茸茸的：同一个模型往外套 8 层，越外面毛越稀；影子只画一层 */
  fur(name: string, k: KitMat, layers = 9, two = false) {
    const g = this.geo.get(name); if (!g) return null; const o = new THREE.InstancedMesh(g, k.m, two ? 18 : 9), I = new THREE.Matrix4(); for (let i = 0; i < o.count; i++) o.setMatrixAt(i, I); if (two) { layers *= 2; o.frustumCulled = false; } o.name = 'k5_' + name; o.count = layers; o.castShadow = o.receiveShadow = true; o.computeBoundingSphere(); let keep = layers; o.onBeforeShadow = () => { keep = o.count; o.count = two ? 2 : 1; }; o.onAfterShadow = () => { o.count = keep; }; this.meshes.push(o); return o;
  }
  dispose() { for (const g of this.geo.values()) g.dispose(); for (const m of this.mats) m.dispose(); for (const o of this.meshes) o.dispose(); this.geo.clear(); this.mats = []; this.meshes = []; }
}
