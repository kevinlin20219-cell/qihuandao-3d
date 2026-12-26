import * as THREE from 'three';
// 人物清晰度（用户 12-26 15:17：「人物的形象在游戏中的清晰度不够，往上调一点」）。只作用在八个人自己的材质上，场景不变，贴图和模型文件也不变。
// 平时镜头离人 3.9 米，2048 的贴图被缩小显示，默认的过滤取得太糊；深色被环境光冲淡，白衣服和脸又过亮发光。四个数：
//   LOD   取更清楚一级的贴图（负数越大越清楚，太大走动时会闪）
//   SHARP 贴图细节加强（眼睛、拉链、迷彩、格子）
//   DARK  深色压一点（瞳孔、头发、背带不再发灰）
//   LIGHT 最亮的地方收一点（白领子、脸不再过曝发光）
// 网址加 ?crisp=0 看原来的样子。每个像素只多取一次贴图。试过再开斜视角过滤（anisotropy 8）：看不出更清楚，云端软件渲染却慢一半，所以没开。
const f = (v: number) => v.toFixed(3);
export const CRISP = { LOD: -0.6, SHARP: 0.6, DARK: 0.25, LIGHT: 0.13 };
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
  { vec4 c0 = texture2D(map, vMapUv, ${f(CRISP.LOD)}); vec3 a = sqrt(c0.rgb), b = sqrt(texture2D(map, vMapUv, ${f(CRISP.LOD + 1.8)}).rgb);
    a = clamp(a + clamp((a - b) * ${f(CRISP.SHARP)}, -.16, .12), 0., 1.);
    a *= 1. - ${f(CRISP.DARK)} * (1. - smoothstep(0., .45, dot(a, vec3(.333))));
    a *= 1. - ${f(CRISP.LIGHT)} * smoothstep(.72, 1., max(a.r, max(a.g, a.b)));
    diffuseColor *= vec4(a * a, c0.a); }
#endif`);
      };
      m.customProgramCacheKey = () => key() + '|crisp'; m.needsUpdate = true;
    }
  });
}
