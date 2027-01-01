import * as THREE from 'three';
// 人物清晰度（用户 12-26 15:17：「人物的形象在游戏中的清晰度不够，往上调一点」）。只作用在八个人自己的材质上，场景不变，贴图和模型文件也不变。
// 平时镜头离人 3.9 米，2048 的贴图被缩小显示，默认的过滤取得太糊；深色被环境光冲淡，白衣服和脸又过亮发光。六个数：
//   LOD   取更清楚一级的贴图（负数越大越清楚，太大走动时会闪）
//   SHARP 贴图细节加强（眼睛、拉链、迷彩、格子）
//   DARK  深色压一点（瞳孔、头发、背带不再发灰）
//   MAX   贴图最多缩小到这一级。再往上缩，头发会混进隔壁衣服的紫色，远看就是一颗颗紫点、白点（12-26 评审点名涵涵的头发，根子在这里）
//   HAIR  站远了看，深色头发上的阳光最亮只到这里（细发丝不再闪成橙色亮点；衣服和脸不受影响）
//   LIGHT 最亮的地方收一点（白领子、脸不再过曝发光）
//   KNEE  打完光以后，超过这个亮度的慢慢压平，最多到 KNEE + ROOF（大太阳下的白挂件、白鞋底不再糊成一团光）
// 网址加 ?crisp=0 看原来的样子。每个像素只多取一次贴图。试过再开斜视角过滤（anisotropy 8）：看不出更清楚，云端软件渲染却慢一半，所以没开。
const f = (v: number) => v.toFixed(3);
export const CRISP = { LOD: -0.6, SHARP: 0.6, DARK: 0.25, LIGHT: 0.13, MAX: 1.5, HAIR: 0.03, KNEE: 0.62, ROOF: 0.34 };
const on = () => new URLSearchParams(location.search).get('crisp') !== '0';

export function crispChar(root: THREE.Object3D) {
  if (!on()) return;
  root.traverse((o) => {
    const mesh = o as THREE.Mesh; if (!mesh.isMesh) return;
    for (const mt of ([] as THREE.Material[]).concat(mesh.material)) {
      const m = mt as THREE.MeshStandardMaterial; if (!m.isMeshStandardMaterial || !m.map || m.userData.crisp) continue; m.userData.crisp = true;
      const prev = m.onBeforeCompile, key = m.customProgramCacheKey.bind(m);
      m.onBeforeCompile = (s, r) => {
        prev.call(m, s, r);
        s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', `#ifdef USE_MAP
  { vec2 sz = vec2(textureSize(map, 0)), dx = dFdx(vMapUv) * sz, dy = dFdy(vMapUv) * sz; float lod = clamp(.5 * log2(max(dot(dx, dx), dot(dy, dy)) + 1e-8) + ${f(CRISP.LOD)}, 0., ${f(CRISP.MAX)});
    vec4 c0 = textureLod(map, vMapUv, lod); vec3 a = sqrt(c0.rgb), b = sqrt(textureLod(map, vMapUv, lod + 1.2).rgb);
    a = clamp(a + clamp((a - b) * ${f(CRISP.SHARP)}, -.16, .12), 0., 1.);
    a *= 1. - ${f(CRISP.DARK)} * (1. - smoothstep(0., .45, dot(a, vec3(.333))));
    a *= 1. - ${f(CRISP.LIGHT)} * smoothstep(.72, 1., max(a.r, max(a.g, a.b)));
    diffuseColor *= vec4(a * a, c0.a); }
#endif`);
        // 深色头发站远了看：一根发丝比一个像素还细，被太阳照到就是一颗亮点，给它一个上限
        s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
  { vec3 sun = reflectedLight.directDiffuse + reflectedLight.directSpecular; float lum = dot(sun, vec3(.333)), dark = 1. - smoothstep(.02, .12, dot(diffuseColor.rgb, vec3(.333)));
    float cap = mix(1., ${f(CRISP.HAIR)}, dark * smoothstep(2.5, 6., vViewPosition.z)), k = lum > cap ? cap * (1. + (lum - cap) / (lum + cap)) / lum : 1.; reflectedLight.directDiffuse *= k; reflectedLight.directSpecular *= k; }`);
        s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `{ const float K0 = ${f(CRISP.KNEE)}, K1 = ${f(CRISP.ROOF)}; vec3 lo = min(outgoingLight, vec3(K0)), ov = max(outgoingLight - K0, 0.), each = lo + K1 * (1. - exp(-ov / K1)); float pk = max(outgoingLight.r, max(outgoingLight.g, outgoingLight.b));
    vec3 hue = pk > K0 ? outgoingLight * (K0 + K1 * (1. - exp(-(pk - K0) / K1))) / pk : outgoingLight; outgoingLight = mix(hue, each, .6); } // 全按颜色比例压，脸会发橙；全分开压，衣服会发白：各取一点
#include <opaque_fragment>`);
      };
      m.customProgramCacheKey = () => key() + '|crisp'; m.needsUpdate = true;
    }
  });
}
