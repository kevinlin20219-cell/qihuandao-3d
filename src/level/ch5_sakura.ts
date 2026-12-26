// 第五章的樱花：一片一片地开。花团卡片在着色器里朝镜头展开（四个顶点都在花团中心），到了自己的先后就从花苞弹成一团花；树皮、地上和水上的落花也在这里。
// 模型和贴图由 tools/envart/ch5/sakura.py 生成；引擎 ch5_envbase.ts 负责摆放、剔除和影子。
import * as THREE from 'three';

export type U = Record<string, THREE.IUniform>;
type V3 = [number, number, number];
type Sh = { vertexShader: string; fragmentShader: string; uniforms: Record<string, THREE.IUniform> };
const f1 = (n: number) => { const t = String(+n.toFixed(5)); return /[.e]/.test(t) ? t : t + '.'; };
/** 每一片从哪里开始开（x、z、最远多少米），编号和灰盒的 ZONES 一致 */
const FROM: V3[] = [[0, 53, 24], [-8, 30, 17], [9, 24, 17], [-4, 16.5, 17], [-20, 1, 20], [19, 1, 20], [-5, -17.5, 20], [0, -30, 62], [0, -77, 28]];

export class Sakura {
  /** 每一片开了几成 */ readonly bloom = new Float32Array(9);
  Z: U = {}; mat!: THREE.MeshLambertMaterial; depth!: THREE.MeshDepthMaterial; bark!: THREE.MeshLambertMaterial; readonly glB: string;
  constructor(private map: { x0: number; z0: number; span: number }, uv: string, private pre: string) {
    this.glB = `uniform sampler2D tZone; uniform float uB[9]; uniform vec3 uZc[9]; float bloomAt(vec2 lp) { int i = int(textureLod(tZone, ${uv}, 0.).r * 255. + .5); return clamp(uB[i] * 1.7 - .7 * min(1., distance(lp, uZc[i].xy) / uZc[i].z), 0., 1.); }\nfloat bloomSoft(vec2 lp, vec2 w) { vec2 q = lp + w; return .25 * (bloomAt(q + vec2(1.1, .5)) + bloomAt(q + vec2(-.5, 1.1)) + bloomAt(q + vec2(-1.1, -.5)) + bloomAt(q + vec2(.5, -1.1))); }\n`;
  }
  /** 离哪棵树近就归哪一片；树底下落花多。T：x、z、大小、片区、是不是巨树 */
  trees: number[][] = [];
  zones(T: number[][]): THREE.Texture[] {
    this.trees = T;
    const { x0, z0, span } = this.map, N = 128, a = new Uint8Array(N * N * 4), b = new Uint8Array(N * N * 4), c = span / N;
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const x = x0 + (i + .5) * c, z = z0 + (j + .5) * c, o = (j * N + i) * 4; let m = 1e9, k = 0, d = 0;
      for (const [tx, tz, ts, zo, big] of T) { const q = (x - tx) ** 2 + (z - tz) ** 2; if (q < m) { m = q; k = zo; } const R = (big ? 8.2 : 3.4) * ts; if (q < R * R * 7) d += Math.exp(-q / (R * R)) * (big ? 1.1 : .85); }
      a[o] = k; b[o] = Math.min(255, d * 235);
    }
    const mk = (A: Uint8Array, f: THREE.MagnificationTextureFilter) => { const t = new THREE.DataTexture(A as unknown as Uint8Array<ArrayBuffer>, N, N, THREE.RGBAFormat); t.magFilter = f; t.minFilter = f; t.needsUpdate = true; return t; };
    const z = mk(a, THREE.NearestFilter), p = mk(b, THREE.LinearFilter); this.Z = { tZone: { value: z }, tPet: { value: p }, uB: { value: this.bloom }, uZc: { value: FROM.map((q) => new THREE.Vector3(...q)) } }; return [z, p];
  }
  private vert(s: Sh, dep: boolean, cloud: string) {
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute vec4 vcol; uniform sampler2D tD1; uniform float uT; uniform vec2 uO; varying vec4 vC; varying float vH, vCS, vOp; varying vec3 vWP; varying vec2 vSu, vLc; varying float vEar; ${this.glB}${dep ? '' : cloud + 'uniform vec3 uSun;'}`)
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normal.xyz;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
  vC = vcol; vec3 iw = (modelMatrix * instanceMatrix[3]).xyz - vec3(uO.x, 0., uO.y); vH = fract(sin(dot(iw.xz, vec2(12.9898, 78.233))) * 43758.5453); vCS = ${dep ? '1.' : 'cloudS(tD1, iw.xz, uT)'}; float isc = length(instanceMatrix[1].xyz);
  float ev = clamp((bloomAt(iw.xz) * 1.24 - vcol.b) / .24, 0., 1.); vOp = step(.42, ev);
  float pop = vOp > .5 ? .45 + .55 * (1. + .32 * sin(min(1., (ev - .42) / .58) * 3.1416)) * smoothstep(.42, .80, ev) : mix(length(iw.xz - vec2(0., -77.)) < .6 ? .92 : vcol.b < .46 ? .66 : .60, .45, ev / .42); vEar = vOp < .5 && (vcol.a > .5 || vcol.b < .46) ? 1. : 0.; /* 没开的时候花苞小小的，看得见枝条 */
  int ci = gl_VertexID & 3; vec2 co = vec2(ci == 1 || ci == 2 ? .5 : -.5, ci >= 2 ? .5 : -.5); bool rib = vcol.a > .97, hang = vcol.a > .5; float cs = vcol.g * 4. * isc * (hang ? mix(.62, 1., vOp) : pop);
  { float gw = smoothstep(.1, 1., sin(dot(iw.xz, vec2(.105, .060)) - uT * .85 + sin(iw.z * .09) * .9)) * 1.4 + .3, ph = uT * 1.25 + (hang ? position.x * 1.9 + position.z * 1.6 : position.x * .55 + position.z * .45); float am = hang ? .05 + .20 * vcol.b * vcol.b : .035;
    transformed.x += am * gw * (sin(ph) + .35 * sin(uT * 2.9 + position.y * 1.7)); transformed.z += am * gw * .7 * cos(ph * .83); }`)
      .replace('#include <project_vertex>', `vec4 mvPosition = modelViewMatrix * (instanceMatrix * vec4(transformed, 1.)); vec3 upV = mat3(viewMatrix) * vec3(0., 1., 0.), rV = normalize(vec3(upV.y, -upV.x, 1e-4)), offV;
  vLc = hang ? vec2(0.) : co; if (rib) offV = rV * co.x * cs; else if (hang) offV = rV * co.x * cs + upV * co.y * cs * 2. * (vOp > .5 ? 1. : 1.62); else { float an = (vcol.a / .46 - .5) * 1.1 + .06 * sin(uT * 1.6 + position.x * 5. + position.z * 3.); offV = vec3(mat2(cos(an), sin(an), -sin(an), cos(an)) * co * cs, 0.); }
  offV *= smoothstep(.8, 2.3, -mvPosition.z); mvPosition.xyz += offV; gl_Position = projectionMatrix * mvPosition; vWP = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz - vec3(uO.x, 0., uO.y); vSu = uv + vec2(vOp > .5 || vEar > .5 ? 0. : .5, 0.);`);
    // 每张卡像一个小球：四个角的法线往外张开；影子在花团中心、往太阳那边挪一点取
    if (!dep) s.vertexShader = s.vertexShader.replace('#include <defaultnormal_vertex>', '#include <defaultnormal_vertex>\n{ int c0 = gl_VertexID & 3; transformedNormal = normalize(transformedNormal) + vec3(c0 == 1 || c0 == 2 ? .20 : -.20, c0 >= 2 ? .22 : -.22, .10); }')
      .replace('#include <worldpos_vertex>', 'vec4 worldPosition = modelMatrix * (instanceMatrix * vec4(transformed, 1.)); worldPosition.xyz += uSun * .9 + transpose(mat3(viewMatrix)) * offV * .9;');
  }
  /** own = 登记要释放的材质；E = 引擎里共用的着色器片段 */
  build(t: THREE.Texture, own: <M extends THREE.Material>(m: M) => M, E: { U: U; T: U; cloud: string; amb: string; soft: (s: Sh, k?: number) => void; ambient: (ao: string, cs?: string) => string }) {
    const m = this.mat = own(new THREE.MeshLambertMaterial({ map: t, alphaTest: .42, alphaToCoverage: true, side: THREE.DoubleSide })); m.shadowSide = THREE.DoubleSide; m.customProgramCacheKey = () => this.pre + 'sak';
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, E.U, this.Z, { tD1: E.T.tD1 }); this.vert(s, false, E.cloud); E.soft(s, .60);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC;\n#define vC clamp(vC, 0., 1.)\nvarying float vH, vCS, vOp, vEar; varying vec3 vWP; varying vec2 vSu, vLc; ${E.amb} uniform vec3 uSun, uSunC;`)
        .replace('#include <map_fragment>', `  vec4 sx = texture2D(map, vSu); float a05 = sx.a; { vec2 du = dFdx(vSu) * vec2(2048., 2048.), dv = dFdy(vSu) * vec2(2048., 2048.); sx.a *= 1. + max(0., .5 * log2(max(dot(du, du), dot(dv, dv)))) * (vOp > .5 || vEar > .5 ? (vC.a > .5 ? .30 : .12) : vC.a > .5 ? .34 : .04); float lo5 = .5 * log2(max(dot(du, du), dot(dv, dv))); sx.a *= mix(1., smoothstep(.52, .41, length(vLc)), clamp(lo5 - 1.6, 0., 1.)); /* 远处贴图缩小以后，花图会糊满整张方片，把方片的直边和尖角收掉 */ }
  diffuseColor.a *= sx.a; sx.rgb = mix(textureLod(map, vSu, 5.).rgb, sx.rgb, mix(.80, .46, smoothstep(3., 9., length(vViewPosition)))); /* 一朵一朵的明暗压淡些，远看是一团云，不是一颗颗绒球 */ vec3 sc = pow(max(sx.rgb, vec3(.001)), vec3(.74, .84, .82)) * mix(vec3(.86, .70, .76), vec3(1.), smoothstep(.42, .96, a05)); /* 花团边上压深一点，不留一圈白边 */
  if (vEar > .5) { sc = mix(sc, vec3(dot(sc, vec3(.35, .5, .15))) * vec3(1.10, .97, .98), .45) * mix(vec3(.98, .84, .89), vec3(1.04), smoothstep(.20, .75, vC.r)); } /* 没开的树上也有几簇先开的，颜色浅；远看和开了的树是同一种花 */ else if (vOp > .5) { float deep = vC.a > .5 ? .50 : vH * vH * .60; sc = mix(sc, sc * vec3(1., .84, .905), deep); sc *= mix(vec3(1.03, .84, .88), vec3(1.05, 1.02, 1.01), smoothstep(.20, .75, vC.r)); } else { float lu = dot(sc, vec3(.35, .5, .15)); sc = mix(sc, vec3(1.16, .78, .83) * (.40 + 1.02 * lu), .62) * (.90 + .24 * vC.r); sc = mix(sc, vec3(.70, .84, .40) * (.56 + .90 * lu), vC.a > .5 ? .30 : .10); } /* 没开的：一树干净的浅粉花苞带一点嫩绿，整棵一个颜色；垂枝是嫩绿的细条 */
  diffuseColor.rgb = sc * .93;`)
        .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;')
        .replace('#include <lights_fragment_end>', E.ambient('(.60 + .66 * vC.r * vC.r)') + `
  { vec3 sv = normalize((viewMatrix * vec4(uSun, 0.)).xyz); float bk = pow(clamp(dot(normalize(vViewPosition), -sv) * .5 + .5, 0., 1.), 2.5); reflectedLight.indirectDiffuse *= vec3(1.24, 1.02, 1.03); /* 背阴的花是玫粉，不往灰里走 */ reflectedLight.directDiffuse += diffuseColor.rgb * vec3(1.18, .80, .86) * uSunC * (.20 + .72 * bk) * vC.r * (.3 + .7 * vOp); }`);
    };
    const d = this.depth = own(new THREE.MeshDepthMaterial({ map: t, alphaTest: .38, side: THREE.DoubleSide })); d.customProgramCacheKey = () => this.pre + 'sakd';
    d.onBeforeCompile = (s) => { Object.assign(s.uniforms, E.U, this.Z, { tD1: E.T.tD1 }); this.vert(s, true, ''); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vSu, vLc;').replace('#include <map_fragment>', 'diffuseColor.a *= texture2D(map, vSu).a * smoothstep(.52, .38, length(vLc)); /* 影子图很粗，花片会投出方方的影子，收成圆的 */'); };
    // 树干：深紫褐，横着一道道浅色皮孔，朝上和根部长青苔
    const b = this.bark = own(new THREE.MeshLambertMaterial({ color: 0xffffff })); b.customProgramCacheKey = () => this.pre + 'bark';
    b.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, E.U, E.T, { uB: this.Z.uB }); E.soft(s);
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 vcol; varying vec4 vC; varying float vH, vCS; varying vec3 vWP; uniform sampler2D tD1; uniform float uT; uniform vec2 uO; ${E.cloud}`).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normal.xyz;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvC = vcol; { vec3 iw = (modelMatrix * instanceMatrix[3]).xyz - vec3(uO.x, 0., uO.y); vH = fract(sin(dot(iw.xz, vec2(12.9898, 78.233))) * 43758.5453); vCS = cloudS(tD1, iw.xz, uT); float gw = smoothstep(.1, 1., sin(dot(iw.xz, vec2(.105, .060)) - uT * .85 + sin(iw.z * .09) * .9)) * 1.4 + .3; transformed.x += .10 * vcol.g * gw * sin(uT * 1.25 + position.x * .55 + position.z * .45); }')
        .replace('#include <project_vertex>', '#include <project_vertex>\nvWP = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz - vec3(uO.x, 0., uO.y);');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC;\n#define vC clamp(vC, 0., 1.)\nvarying float vH, vCS; varying vec3 vWP; uniform float uB[9]; ${E.amb} uniform sampler2D tMat, tBk, tD0, tD1; uniform vec3 uSun, uSunC;`)
        .replace('#include <map_fragment>', `vec3 nW = inverseTransformDirection(dot(vNormal, vNormal) > 1e-6 ? normalize(vNormal) : vec3(0., 0., 1.), viewMatrix), w3 = pow(abs(nW), vec3(7.)); w3 /= max(w3.x + w3.y + w3.z, 1e-6); vec3 q = vWP * (vC.a > .5 ? vec3(.70, .27, .70) : vec3(.62, .55, .62)), q2 = vWP * .19;
  bool big5 = vC.a > .5; if (!big5 && vWP.y > 2.) { if (length(vViewPosition) < 2.9) discard; } /* 镜头钻到枝条跟前时，花会收起来，枝条也跟着淡掉 */ float old5 = 0., bh = !big5 ? texture2D(tBk, q.zy * vec2(1.15, 1.)).r * w3.x + texture2D(tBk, q.xz).r * w3.y + texture2D(tBk, q.xy * vec2(1.15, 1.)).r * w3.z : old5 > .5 ? texture2D(tMat, q.yz * vec2(.42, 1.5)).g * w3.x + texture2D(tMat, q.xz).b * w3.y + texture2D(tMat, q.yx * vec2(.42, 1.5)).g * w3.z : texture2D(tMat, q.zy).g * w3.x + texture2D(tMat, q.xz).g * w3.y + texture2D(tMat, q.xy).g * w3.z, bl = !big5 ? .5 + (texture2D(tD1, vec2(vWP.x + vWP.z, vWP.y * .45) * .62).g - .5) * .55 : old5 > .5 ? texture2D(tMat, q2.yz * vec2(.5, 1.6)).g * w3.x + .5 * w3.y + texture2D(tMat, q2.yx * vec2(.5, 1.6)).g * w3.z : texture2D(tMat, q2.zy).g * w3.x + texture2D(tMat, q2.xz).g * w3.y + texture2D(tMat, q2.xy).g * w3.z, mo = texture2D(tD1, vWP.xz * .31 + vWP.y * .17).g, gr = texture2D(tD0, vec2(vWP.x + vWP.y * .6, vWP.z - vWP.y * .5) / 1.3).r;
  float bv = mix(bh * .62 + bl * .38, .5, .80 * step(.5, vC.a) * smoothstep(1.9, .7, vWP.y)); vec3 c = bv < .5 ? mix(vec3(.070, .046, .042), vec3(.215, .148, .128), bv * 2.) : mix(vec3(.215, .148, .128), vec3(.52, .41, .36), bv * 2. - 1.); c *= mix(.80, .95, step(.5, vC.a)) + mix(.42, .22, step(.5, vC.a)) * vC.r; if (!big5) c *= vec3(1.28, 1.22, 1.20);
  float mk5 = smoothstep(.52, .74, nW.y * .55 + mo * .62 + (gr - .5) * .35 + smoothstep(1.6, 0., vWP.y) * .22 - .02 - .30 * smoothstep(1.3, 2.4, vWP.y)); { float k6 = clamp(vC.b * 2. - 1., 0., 1.) * mix(.62, 1., big5 ? uB[8] : uB[3]); c = mix(c, vec3(.56, .325, .375) * (.60 + .80 * bv), k6 * .88 * mix(big5 ? .30 : .62, 1., smoothstep(3., 9., length(vViewPosition)))); } /* 伸进花里的枝条染上花的暗色 */ if (big5) c = mix(c, vec3(.78, .54, .615), smoothstep(10.0, 11.0, vWP.y) * mix(.55, 1., uB[8])); c = mix(c, mix(vec3(.045, .075, .018), vec3(.215, .285, .075), gr), mk5 * .85); diffuseColor.rgb = c;`)
        .replace('#include <normal_fragment_begin>', 'vec3 normal; { vec3 n0 = dot(vNormal, vNormal) > 1e-6 ? normalize(vNormal) : vec3(0., 0., 1.), px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, n0), r2 = cross(n0, px); float de = dot(px, r1); vec3 gd = sign(de) * (dFdx(bv) * r1 + dFdy(bv) * r2) * .060; normal = normalize(max(abs(de), 1e-8) * n0 - gd * smoothstep(26., 6., length(vViewPosition))); } vec3 nonPerturbedNormal = normal;')
        .replace('#include <lights_fragment_end>', E.ambient('mix(vC.r, max(vC.r, .62), step(.5, vC.a))'));
    };
  }
  /** 地面着色器里加的一段：开了的树底下一层花瓣，越靠近树越密 */
  ground(level: number, uv: string) { return `  { float pd5 = texture2D(tPet, ${uv}).r * bs5; if (pd5 > .01 && vP.y > ${f1(level)}) { float cd5 = length(vViewPosition), fw5 = max(length(dFdx(lp)), length(dFdy(lp))) * 260.; cd5 = max(cd5, fw5); pd5 = clamp(pd5 * mix(.72, 1., smoothstep(3., 14., cd5)) * smoothstep(.34, .14, gSl) * smoothstep(.06, .55, pd5) * (.42 + .95 * smoothstep(.30, .72, mac2 * .55 + mac * .45)) * mix(1., .38, sp.r), 0., .60) * (1. - st); vec3 p5 = texture2D(tPetal, rp / .80).rgb, p6 = texture2D(tPetal, lp / 1.13 + .37).rgb; float m5 = p5.r * smoothstep(p5.g - .02, p5.g + .02, pd5), m6 = p6.r * smoothstep(p6.g - .02, p6.g + .02, pd5 * .85), k5 = mix(max(m5, m6), pd5 * (.55 + .75 * smoothstep(.34, .62, texture2D(tD1, lp / 1.9).g)), smoothstep(5., 15., cd5)); c = mix(c, mix(mix(vec3(.56, .27, .33), vec3(.97, .73, .80), m5 > m6 ? p5.b : p6.b), vec3(.92, .62, .69), smoothstep(5., 15., cd5)), clamp(k5, 0., 1.) * .94); } }\n`; }
  /** 白砂：绕着石琴一圈圈耙过的沟，太阳那边亮、背面暗 */
  sand(x: number, z: number) { return `  { vec2 d5 = lp - vec2(${f1(x)}, ${f1(z)}); float r5 = length(d5), w5 = fwidth(r5) * 9., k5 = smoothstep(.55, .85, sp.b) * smoothstep(3.75, 3.45, r5) * smoothstep(.10, .28, r5); if (k5 > 0.) { float p5 = r5 * 25. + (texture2D(tD1, lp / 3.7).g - .5) * 1.6, fd = 1. - smoothstep(1.2, 3., w5 * 2.8); c = mix(c, mix(vec3(.60, .57, .52), vec3(.80, .775, .72), so) , k5 * .75); gN = normalize(gN + vec3(d5.x, 0., d5.y) / max(r5, .1) * cos(p5) * .36 * k5 * fd); c *= 1. + (sin(p5) * .11 - .02) * k5 * fd; } }\n`; }
  /** 水面着色器里加的一段：一条条漂着的花瓣带，岸边多 */
  lake() { return `  { vec2 dr = vec2(uT * .021, uT * .013); float bn = smoothstep(.46, .66, texture2D(tD1, lp / 23. + uT * .0011).g * .62 + texture2D(tD1, lp / 8.3 - uT * .0016).g * .38) * .60 + (1. - smoothstep(.04, .55, dep)) * .34; float pd5 = clamp(bn * (.20 + .80 * uB[7]), 0., .8); vec3 p5 = texture2D(tPetal, (lp - dr) / 1.35 + sl * .03).rgb, p6 = texture2D(tPetal, (lp.yx + dr * 1.3) / 1.9).rgb; float cd5 = length(vViewPosition), k5 = mix(max(p5.r * smoothstep(p5.g - .02, p5.g + .02, pd5), p6.r * smoothstep(p6.g - .02, p6.g + .02, pd5)), pd5 * .60, smoothstep(12., 34., cd5)); gPt = k5; gPc = mix(vec3(.62, .30, .38), vec3(.96, .72, .78), mix(max(p5.b, p6.b), .6, smoothstep(10., 28., cd5))); }\n`; }
}
