// 光和倒影（art-light）：整帧只多一次全屏后期，不多画一遍场景。
// 第二、三章：水面上能看见岸上的树、石头、人的真倒影（在已经画好的画面里找）；第四章：太阳穿过玻璃穹顶，地上有铁架的影子和一块块光斑。
// ?light=0 关掉，看原来的样子。低画质、设备吃力时自动关。只改颜色，不碰碰撞、坐标和玩法。
import * as THREE from 'three';
import { Pass, FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';
import type { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';

/** 每章的配方。water：[强度, 保留原色的下限, 上限, 只看红色通道 = 1]；glass：[影子里多暗, 光斑多亮]；deep：水本身压深多少（乘上去）；wood（第七章结尾，太阳穿过树林）：[树影里多暗, 光斑多亮, 光柱多浓] */
const LOOK: Record<string, { water?: [number, number, number, number]; tint?: [number, number, number]; glass?: [number, number]; deep?: [number, number, number]; wood?: [number, number, number] }> = {
  ch2: { water: [.76, .34, .62, 1], tint: [.88, .95, .97] },
  ch3: { water: [.88, .085, .19, 0], tint: [.86, .94, 1] },
  ch7: { water: [.88, .80, 1.25, 1], tint: [.80, .92, .92], deep: [.30, .52, .58], wood: [.62, 1.50, .009] },
  /* 第六章两处水面：广场的冰（冰上的数字、风车是题目，倒影要轻，几乎不起波纹），夜里的水源池 */
  ch6: { water: [1.15, .62, .95, 1], tint: [.62, .78, .92] }, ch6pool: { water: [.58, .45, .90, 1], tint: [.80, .92, 1] },
  ch4: { glass: [.60, 1.30] },
};
/** 第四章的太阳方向和穹顶尺寸，和 ch4_fx.ts 的 SUN4、tools/envart/ch4/arch4.py 的 CX/CZ/R0/Y0/HH/HOLES 一致，改那边要一起改 */
const SUN = new THREE.Vector3(-24, 30, 14).normalize();
/** 第七章朝阳的方向，和 ch7_mat.ts 的 SUN7 一致 */
const SUN7 = new THREE.Vector3(-0.62, 0.6, 0.36).normalize();
const FS = `varying vec2 vUv; uniform sampler2D tC, tD; uniform mat4 uPI, uP, uV, uIV; uniform vec2 uPx; uniform vec4 uW; uniform float uWY, uT, uRip; uniform vec4 uWB; uniform vec3 uTint, uO, uS; uniform vec3 uG; uniform float uOpen; uniform vec3 uDeep; uniform float uMk, uTg, uPy; uniform vec4 uWd;
float dz(vec2 u) { return texture2D(tD, u).r; }
vec3 vp(vec2 u, float d) { vec4 p = uPI * vec4(vec3(u, d) * 2. - 1., 1.); return p.xyz / p.w; }
vec3 nrm(vec2 u, vec3 p) { vec2 x = vec2(uPx.x, 0.), y = vec2(0., uPx.y); vec3 r = vp(u + x, dz(u + x)) - p, l = p - vp(u - x, dz(u - x)), t = vp(u + y, dz(u + y)) - p, b = p - vp(u - y, dz(u - y)); return normalize(cross(abs(r.z) < abs(l.z) ? r : l, abs(t.z) < abs(b.z) ? t : b)); }
float hs(vec2 p) { p = fract(p * vec2(.1031, .1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 7.13); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hs(i), hs(i + vec2(1., 0.)), f.x), mix(hs(i + vec2(0., 1.)), hs(i + vec2(1., 1.)), f.x), f.y); }
/* 从这一点朝太阳走到穹顶，看碰到的是玻璃还是铁架。返回 0 = 影子里，1 = 晒得到，-1 = 在温室外面 */
float glass(vec3 w) {
  vec3 q = w - uO - vec3(-5.2, 7., 3.); if (dot(q.xz, q.xz) > 29.1 * 29.1 || q.y > 9.) return -1.;
  vec3 k = vec3(1., 29.5 / 10.5, 1.), a = q * k, d = uS * k; float A = dot(d, d), B = dot(a, d), C = dot(a, a) - 29.5 * 29.5, D = B * B - A * C; if (D < 0.) return -1.;
  vec3 h = q + uS * ((-B + sqrt(D)) / A); float wall = 0.;
  if (h.y < 0.) { float a2 = dot(uS.xz, uS.xz), b2 = dot(q.xz, uS.xz), c2 = dot(q.xz, q.xz) - 29.5 * 29.5; h = q + uS * ((-b2 + sqrt(max(b2 * b2 - a2 * c2, 0.))) / a2); wall = 1.; }
  float th = asin(clamp(h.y / 10.5, 0., 1.)) / 1.5707963, r = length(h.xz), az = atan(h.z, h.x) / 6.2831853 * 24., soft = .13;
  float m = abs(fract(az + .5) - .5) * 6.2831853 / 24. * r, f = abs(fract(az * 2. + .5) - .5) * 6.2831853 / 48. * r; /* 主肋 24 根、细肋 48 根 */
  float bar = smoothstep(.10, .10 + soft * 1.6, m) * mix(.55, 1., smoothstep(.03, .03 + soft, f + step(.60, th)));
  float el = wall > .5 ? h.y / 2. : th / .10028; /* 九圈横杆 */
  bar *= mix(.42, 1., smoothstep(.03, .03 + soft, abs(fract(el + .5) - .5) * (wall > .5 ? 2. : 2.9)));
  vec2 g = vec2(h.x - 5.2, h.z + 3.); float big = smoothstep(6.1, 5.3, distance(g, vec2(-10.6, 7.))), hole = max(smoothstep(5.4, 4.7, distance(g, vec2(-22.8, -6.6))), smoothstep(3.5, 3., distance(g, vec2(9.5, 15.)))); /* 破洞：没有铁架 */
  float tr = .35 + .65 * smoothstep(.27, .47, vn(h.xz * .20 + 7.3) * .72 + vn(h.xz * .62 + 1.7) * .28); /* 外面的树冠、玻璃上的落叶：一片亮一片暗 */
  return mix(mix(bar * tr, 1., hole * .85), mix(.34, 1., uOpen), big); /* 正中的大洞：遮光帘拉开以后才亮 */
}
/* 从这一点朝太阳看，被树冠挡住没有：0 = 树影，1 = 晒得到。两个方向上粗细不同，漏下来的光是一道一道的 */
float wood(vec3 w) { vec3 a = normalize(vec3(uS.z, 0., -uS.x)), b = cross(uS, a), q = w - uO; vec2 g = vec2(dot(q, a), dot(q, b)); return smoothstep(.40, .62, vn(g * vec2(.34, .15) + vec2(5.2, 1.4) + uT * .012) * .68 + vn(g * vec2(1.05, .60) + 9.3) * .32); }
/* 光柱用的：只留大块的明暗，边缘放软，不出硬边和网点 */
float beam(vec3 w) { vec3 a = normalize(vec3(uS.z, 0., -uS.x)), b = cross(uS, a), q = w - uO; return smoothstep(.36, .74, vn(vec2(dot(q, a), dot(q, b)) * vec2(.34, .15) + vec2(5.2, 1.4) + uT * .012)); }
void main() {
  vec4 c0 = texture2D(tC, vUv); vec3 c = c0.rgb; float d = dz(vUv);
  if (d < .99999) { vec3 p = vp(vUv, d), w = (uIV * vec4(p, 1.)).xyz;
    if (uG.x > 0.) { float g = glass(w), und = 0.; vec3 e4 = uIV[3].xyz;
      /* 第四章的池水不写深度，读到的是水底：比水位低就是隔着水看。影子改落在水面上，取五处平均、跟着波纹晃，再减淡一半，免得几条直直的黑带横穿水面 */
      if (g >= 0. && w.y < uPy && e4.y > uPy) { vec3 v4 = w - e4, s4 = e4 + v4 * ((uPy - e4.y) / v4.y); und = smoothstep(.0, .07, uPy - w.y); vec2 q4 = vec2(vn(s4.xz * vec2(.9, 1.5) + uT * .35), vn(s4.xz * vec2(1.4, 1.) - uT * .28 + 17.)) - .5; s4.xz += q4 * .9; float a4 = 0.; for (int i = 0; i < 5; i++) { float k4 = float(i) * 2.4; a4 += max(glass(s4 + vec3(cos(k4), 0., sin(k4)) * .16 * float(i)), 0.); } g = mix(g, a4 * .2, und); }
      if (g >= 0.) { vec3 n = mat3(uIV) * nrm(vUv, p); float nm = dot(n, uS); for (int i = 0; i < 4; i++) { vec2 o = vUv + (i < 2 ? vec2(float(i) * 4. - 2., 1.) : vec2(1., float(i - 2) * 4. - 2.)) * uPx; nm = max(nm, dot(mat3(uIV) * nrm(o, vp(o, dz(o))), uS)); } /* 碎石、草上单个像素的朝向会乱跳，只看自己会出一粒粒黑点；连旁边四点一起看，取最朝太阳的 */ float nl = mix(.30, 1., smoothstep(-.10, .55, nm)); g *= nl; float l = dot(c, vec3(.3, .59, .11));
      vec3 lo = mix(vec3(uG.x) * vec3(.93, 1., 1.09), vec3(1.), max(smoothstep(.9, 2.2, l), smoothstep(.09, .01, l))), hi = mix(vec3(1.), vec3(uG.y) * vec3(1.05, 1., .90), smoothstep(1.1, .28, l)); /* 本来就很亮的不再加，免得发白 */ c *= mix(vec3(1.), mix(lo, hi, g), uG.z * clamp(c0.a, 0., 1.) * (1. - .5 * und)); /* 水柱、水花、雾自己不写深度，透明度里记着它们有多厚：越厚，后面东西的影子越不画上来 */ } }
    if (uW.x > 0. && (uMk > .5 ? abs(c0.a - .5) < .2 : abs(w.y - uWY) < .05 + .0008 * -p.z) && all(lessThan(abs(w.xz - uWB.xy), uWB.zw))) { vec3 n = mat3(uIV) * nrm(vUv, p);
      if (n.y > (uMk > .5 ? .5 : .96)) { float far = uMk * smoothstep(18., 55., -p.z); vec3 c1 = c * mix(uDeep, vec3(1.), far * .35); float own = smoothstep(uW.y + far * .6, uW.z + far * .6, uW.w > .5 ? c.r : max(c.r, c.g)); /* 白沫、灯影、水里发亮的东西留着自己的颜色 */ if (uMk < .5) own = max(own, smoothstep(.62, .35, c0.a)); /* 牌子挡在水面前面：牌子上不画倒影 */ c = mix(c1, c, own); vec3 e = uIV[3].xyz, v = normalize(w - e); float dist = -p.z;
        vec2 r2 = vec2(vn(w.xz * vec2(1.3, 3.1) + vec2(uT * .5, uT * .22)), vn(w.xz * vec2(1.7, 2.7) - vec2(uT * .31, uT * .44) + 31.)) + .5 * vec2(vn(w.xz * 5.3 + uT * .8), vn(w.xz * 4.7 - uT * .7 + 9.)) - .75; r2 *= mix(1., .35, smoothstep(12., 60., dist)) * uRip;
        vec3 rn = normalize(vec3(r2.x * .060, 1., r2.y * .075)), rd = mat3(uV) * reflect(v, rn); float t = .15, s = .22, hit = 0.; vec2 hu = vec2(0.);
        for (int i = 0; i < 44; i++) { t += s; vec3 q = p + rd * t; if (q.z > -.2) break; vec4 k = uP * vec4(q, 1.); vec2 u = k.xy / k.w * .5 + .5; if (u.x < 0. || u.x > 1. || u.y > 1. || u.y < 0.) break; float sd = dz(u); if (sd < .99999) { float sz = -vp(u, sd).z, z = -q.z; if (z > sz + .04 && z < sz + s * 1.25 + .12) { /* 往回折半三次，倒影的边才不会一截一截 */ float lo = t - s, hi = t; for (int j = 0; j < 4; j++) { float m = (lo + hi) * .5; vec3 y = p + rd * m; vec4 o = uP * vec4(y, 1.); vec2 g = o.xy / o.w * .5 + .5; if (-y.z > -vp(g, dz(g)).z + .02) { hi = m; u = g; } else lo = m; } hu = u; hit = 1.; break; } } s *= 1.10; }
        /* 提示牌、名牌不写深度，会贴着后面的石壁被一起映下来：碰到有记号的地方，就往左右找最近一处没被挡住的颜色补上 */
        if (hit > .5 && texture2D(tC, hu).a < uTg) { hit = 0.; for (int i = 1; i < 25 && hit < .5; i++) for (int j = 0; j < 2; j++) { vec2 u = hu + vec2((j < 1 ? 1. : -1.) * float(i) * 6. * uPx.x, 0.); if (hit < .5 && u.x > 0. && u.x < 1. && texture2D(tC, u + vec2(0., uPx.y * 2.5)).a > uTg && texture2D(tC, u - vec2(0., uPx.y * 2.5)).a > uTg && texture2D(tC, u).a > uTg && dz(u) < .99999) { hu = u; hit = 1.; } } }
        if (hit > .5) { vec3 rc = min((texture2D(tC, hu).rgb * 2. + texture2D(tC, hu + vec2(0., uPx.y * 2.5)).rgb + texture2D(tC, hu - vec2(0., uPx.y * 2.5)).rgb) * .25, vec3(2.2)) * uTint; float ed = smoothstep(0., .07, hu.x) * smoothstep(1., .93, hu.x) * smoothstep(1., .90, hu.y);
          float fr = mix(.26, 1., pow(1. - clamp(-v.y, 0., 1.), 2.6)); ed *= 1. - far; /* 第七章的河：远处倒影慢慢淡掉，不在弯道那里突然断开 */ if (uW.w < .5) ed *= smoothstep(5., 11., dist); /* 第三章：脚边太近的水不映人，免得人影和脚脱开 */ c = mix(c, rc, clamp(fr * uW.x, 0., .84) * ed * (1. - own)); } } }
  }
  if (uWd.w > 0.) { vec3 p = vp(vUv, d), w = (uIV * vec4(p, 1.)).xyz, e = uIV[3].xyz, v = w - e; float L = length(v); v /= L;
    if (d < .99999) { float k = wood(w), l = dot(c, vec3(.3, .59, .11)), far = smoothstep(70., 35., L); vec3 lo = uWd.x * vec3(.88, 1., 1.16), hi = mix(vec3(1.), uWd.y * vec3(1.12, 1., .74), smoothstep(1.3, .35, l)); c *= mix(vec3(1.), mix(lo, hi, k), uWd.w * far); }
    /* 光柱：沿着视线走二十四步，看经过几道漏下来的光 */ float R = min(L, 34.), j = fract(52.9829 * fract(dot(gl_FragCoord.xy, vec2(.06711, .00584)))), s = 0.; for (int i = 0; i < 24; i++) { float t = R * (float(i) + j) / 24.; vec3 q = e + v * t; s += beam(q) * smoothstep(2., 8., t) * smoothstep(13., 2., q.y - uO.y); } s = max(0., s / 24. - .20) * R * 1.35; /* 减掉平均那一层，只留一道一道的，树身不蒙白 */
    c += vec3(1., .80, .48) * s * uWd.z * uWd.w * (.45 + 1.1 * pow(max(dot(v, uS), 0.), 2.)); }
  /* 坏点：算不出来的值，或者孤零零一个亮得离谱的像素。放过去会被泛光抹成一团白光，用旁边四点里正常的颜色盖掉 */
  float al = uMk > .5 || uG.x > 0. || uW.x > 0. ? 1. : c0.a; float su = c.r + c.g + c.b;
  if (!(su < 24.)) { vec3 m = vec3(0.); float k = 0., hot = 0.; for (int i = 0; i < 4; i++) { vec3 t = texture2D(tC, vUv + (i < 2 ? vec2(float(i) * 6. - 3., 0.) : vec2(0., float(i - 2) * 6. - 3.)) * uPx).rgb; float q = t.r + t.g + t.b; if (q < 24.) { m += t; k += 1.; } else if (q < 400.) hot += 1.; } c = hot > 1.5 && su < 400. ? c : k > 0. ? m / k : vec3(0.); }
  gl_FragColor = vec4(max(c, vec3(0.)), al); }`;

export class LightPass extends Pass {
  private q: FullScreenQuad; private m: THREE.ShaderMaterial; private water: THREE.Object3D | null = null; private ch = ''; private seen = 0; private V = new THREE.Vector3(); private rt: THREE.WebGLRenderTarget | null = null;
  private readonly allow = new URLSearchParams(location.search).get('light') !== '0';
  constructor(private cam: THREE.PerspectiveCamera, private composer: EffectComposer) {
    super(); this.enabled = false;
    this.m = new THREE.ShaderMaterial({ name: 'light_pass', depthTest: false, depthWrite: false, toneMapped: false, vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: FS,
      uniforms: { tC: { value: null }, tD: { value: null }, uPI: { value: cam.projectionMatrixInverse }, uP: { value: cam.projectionMatrix }, uV: { value: cam.matrixWorldInverse }, uIV: { value: cam.matrixWorld }, uPx: { value: new THREE.Vector2() }, uW: { value: new THREE.Vector4() }, uWY: { value: 0 }, uT: { value: 0 }, uTg: { value: .8 }, uPy: { value: -1e6 }, uTint: { value: new THREE.Vector3(1, 1, 1) }, uO: { value: new THREE.Vector3() }, uS: { value: SUN }, uG: { value: new THREE.Vector3() }, uOpen: { value: 1 }, uDeep: { value: new THREE.Vector3(1, 1, 1) }, uWd: { value: new THREE.Vector4() }, uMk: { value: 0 }, uRip: { value: 1 }, uWB: { value: new THREE.Vector4(0, 0, 1e6, 1e6) } } });
    this.q = new FullScreenQuad(this.m);
  }
  /** 每帧画之前叫一次：看在哪一章、该不该开 */
  update(scene: THREE.Scene, ch: string, world: ((x: number, y: number, z: number) => THREE.Vector3) | null, open: number, ok: boolean, dt: number, /** 第七章：现在是不是结尾的草地 */ dawn = false, /** 第四章的水位（世界高度），没水给很低的数 */ pondY = -1e6) {
    const u = this.m.uniforms; if (ch !== this.ch) { this.ch = ch; this.water = null; this.seen = 0; this.six = []; }
    if (ch === 'ch6') this.pick6(scene); const L = LOOK[ch === 'ch6' && this.water === this.six[1]?.o ? 'ch6pool' : ch];
    if (this.water && !inside(this.water, scene)) { this.water = null; this.seen = 0; } // 离开这一章马上又回来：旧水面已经不在场景里了，重新找
    if (L?.water && ok && this.allow && ch !== 'ch6' && !this.water && this.seen-- <= 0) { this.seen = 8; this.water = null; scene.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.Material | undefined; if (!this.water && m && !Array.isArray(m) && (ch === 'ch7' ? !!(m as THREE.ShaderMaterial).fragmentShader?.includes('vU.x * 3.8') : mine(ch, m.customProgramCacheKey()))) this.water = o; }); }
    const wet = !!(L?.water && this.water?.parent && shown(this.water)), sunny = !!(L?.glass && world), woods = !!(L?.wood && world && (dawn || u.uWd.value.w > .01)), on = this.allow && ok && (wet || sunny || woods);
    if (on && !this.rt) { this.rt = this.composer.renderTarget2; this.rt.depthTexture = new THREE.DepthTexture(this.rt.width, this.rt.height, THREE.UnsignedIntType); this.rt.dispose(); }
    if (!on && this.rt) { this.rt.depthTexture?.dispose(); this.rt.depthTexture = null; this.rt.dispose(); this.rt = null; } // 不用的章把深度图还回去
    if (this.composer.readBuffer !== this.composer.renderTarget2) this.composer.swapBuffers(); // 多了一次后期，两张缓冲会轮流用；固定从同一张开始，另一张就不用开多重采样；关掉以后也换回来
    this.veil(scene, on && sunny); this.enabled = on; mirror.on = on && wet; u.uTg.value = ch === 'ch7' ? .3 : .5; u.uMk.value = on && wet && ch === 'ch7' ? 1 : 0; this.mark.value = u.uMk.value ? .5 : 1; if (!on) return;
    u.uT.value = (u.uT.value + dt) % 1000; if (wet) { u.uW.value.set(...L.water!); u.uTint.value.set(...L.tint!); u.uDeep.value.set(...(L.deep ?? [1, 1, 1])); u.uWY.value = this.water!.getWorldPosition(this.V).y; u.uRip.value = 1; u.uWB.value.set(0, 0, 1e6, 1e6); if (ch === 'ch6') { const q = this.six.find((k) => k.o === this.water)!; u.uWY.value = q.y; u.uWB.value.copy(q.b); if (q === this.six[0]) u.uRip.value = .16; } if (ch === 'ch7') this.tag(); } else u.uW.value.x = 0;
    if (sunny) { u.uG.value.set(...L.glass!, 1); u.uO.value.copy(world!(0, 0, 0)); u.uOpen.value = open; u.uPy.value = pondY; } else u.uG.value.x = 0; u.uS.value = ch === 'ch7' ? SUN7 : SUN;
    if (woods) { const w = u.uWd.value; w.set(...L.wood!, w.w + ((dawn ? 1 : 0) - w.w) * Math.min(1, dt)); u.uO.value.copy(world!(0, 0, 0)); } else u.uWd.value.w = 0;
  }
  render(R: THREE.WebGLRenderer, wb: THREE.WebGLRenderTarget, rb: THREE.WebGLRenderTarget) {
    const u = this.m.uniforms; u.tC.value = rb.texture; u.tD.value = rb.depthTexture; u.uPx.value.set(1 / rb.width, 1 / rb.height); R.setRenderTarget(this.renderToScreen ? null : wb); this.q.render(R);
  }
  /** 第七章的河是斜的，没有一个固定水位：让它在透明度里写个 .5 当记号，这里认出来以后再写回 1。没开这一步时它照旧写 1 */
  private mark = { value: 1 };
  private tag() { const m = (this.water as THREE.Mesh).material as THREE.ShaderMaterial; if (m.uniforms.uMark === this.mark) return; m.uniforms.uMark = this.mark; m.fragmentShader = 'uniform float uMark;\n' + m.fragmentShader.replace('vec4(fogged(c, vW), 1.)', 'vec4(fogged(c, vW), uMark)'); m.needsUpdate = true; }
  /** 第六章：冰面和水源池各量一次多高、多大，镜头离谁近就映谁（只在自己的框里映，旁边的雪不映） */
  private six: { o: THREE.Object3D; y: number; b: THREE.Vector4 }[] = []; private box = new THREE.Box3(); private age = 0; private M4 = new THREE.Matrix4();
  private measure(q: { o: THREE.Object3D; y: number; b: THREE.Vector4 }) {
    const m = q.o as THREE.InstancedMesh, B = this.box.makeEmpty(), g = m.geometry; g.boundingBox ?? g.computeBoundingBox(); m.updateWorldMatrix(true, false); let y = 1e9;
    for (let i = 0; i < (m.isInstancedMesh ? m.count : 1); i++) { if (m.isInstancedMesh) { m.getMatrixAt(i, this.M4); this.M4.premultiply(m.matrixWorld); } else this.M4.copy(m.matrixWorld); const b = new THREE.Box3().copy(g.boundingBox!).applyMatrix4(this.M4); B.union(b); y = Math.min(y, b.max.y); } // 正在翻的格子会翘起来，取最低的那块当冰面
    if (B.isEmpty()) { q.b.set(0, 0, 0, 0); return; } q.y = y; q.b.set((B.min.x + B.max.x) / 2, (B.min.z + B.max.z) / 2, (B.max.x - B.min.x) / 2, (B.max.z - B.min.z) / 2);
  }
  private pick6(scene: THREE.Scene) {
    if (this.six.length && !inside(this.six[0].o, scene)) { this.six = []; this.water = null; this.seen = 0; }
    if (this.six.length < 2 && this.seen-- <= 0) { this.seen = 8; let ice: THREE.InstancedMesh | null = null, pool: THREE.Mesh | null = null; scene.traverse((o) => { if (o.name === 'tiles' || /ch6.*tiles$/.test(o.name)) ice = o as THREE.InstancedMesh; else if (((o as THREE.Mesh).material as THREE.ShaderMaterial | undefined)?.fragmentShader?.includes('vec3 lp[6]')) { const m = o as THREE.Mesh; if ((m.geometry as THREE.CircleGeometry).type === 'CircleGeometry') pool = m; } });
      if (ice && pool) this.six = [ice as THREE.Object3D, pool as THREE.Object3D].map((o) => ({ o, y: 0, b: new THREE.Vector4() })); this.age = 0; }
    if (this.six.length && this.age-- <= 0) { this.age = 20; for (const q of this.six) this.measure(q); } // 冰面的格子数每一关不一样，隔一会儿重量一次
    let d = 1e9; for (const q of this.six) { const k = Math.hypot(this.cam.position.x - q.b.x, this.cam.position.z - q.b.y); if (k < d) { d = k; this.water = q.o; } } if (d > 60) this.water = null;
  }
  /** 第四章的水柱、水花、雾：透明度里写「剩下多少没被它挡住」。只在这一步开着时这样写，关掉就还原 */
  private veils: THREE.Material[] = []; private veilOn = false;
  private veil(scene: THREE.Scene, on: boolean) {
    if (on && !this.veils.length && this.seen-- <= 0) { this.seen = 8; scene.traverse((o) => { if (!/^ch4_fx_(mist|drip|mud|surge|jet|splash)/.test(o.name)) return; o.traverse((x) => { for (const m of ([] as THREE.Material[]).concat((x as THREE.Mesh).material ?? [])) if (m.transparent && !m.depthWrite && m.blending === THREE.NormalBlending && !this.veils.includes(m)) this.veils.push(m); }); }); this.veilOn = false; }
    if (on === this.veilOn) return; this.veilOn = on && this.veils.length > 0;
    for (const m of this.veils) { m.blending = on ? THREE.CustomBlending : THREE.NormalBlending; m.blendSrc = THREE.SrcAlphaFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = on ? THREE.ZeroFactor : null; m.blendDstAlpha = on ? THREE.OneMinusSrcAlphaFactor : null; }
    if (!on) this.veils = [];
  }
  dispose() { this.m.dispose(); this.q.dispose(); }
}
const mirror = { on: false };
/** 画面上的牌子（头顶提示、名牌、浮着的小牌）：水里不映它。有倒影的时候，画它的同时在透明度里记一笔，没倒影时和原来一样 */
export function noMirror<T extends THREE.Sprite>(o: T): T {
  o.onBeforeRender = () => { const m = o.material; m.blending = mirror.on ? THREE.CustomBlending : THREE.NormalBlending; m.blendSrc = THREE.SrcAlphaFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneMinusSrcAlphaFactor; };
  return o;
}
/** 只认本章自己的水：第一章的河一直留在场景里（开头 ch1w_），不挡掉会先找到它，第二、三章的倒影就开不起来 */
const mine = (ch: string, k: string) => /water_(heroFoam|$)/.test(k) && (/^ch\d+w_/.exec(k)?.[0] ?? ch + 'w_') === ch + 'w_';
const inside = (o: THREE.Object3D, scene: THREE.Object3D) => { let p: THREE.Object3D | null = o; while (p?.parent) p = p.parent; return p === scene; };
const shown = (o: THREE.Object3D | null) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
