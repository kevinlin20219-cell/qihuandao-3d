// 人物模型检查页（char-redesign 分支）：八个人排队、近景、动作、眨眼张嘴。灯光照游戏里人物的看法：人不接收影子，正面补光 + 轮廓光 + 室内环境反射。
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { loadGLB, initLoaders } from '../../src/assets';
const W: any = window; const cv = document.createElement('canvas'); document.body.style.margin = '0'; document.body.appendChild(cv);
const R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true }); initLoaders(R);
R.setPixelRatio(1); R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.12; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
const S = new THREE.Scene(); S.background = new THREE.Color(0xe9e2d0);
const env = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), 0.04).texture;
S.add(new THREE.HemisphereLight(0xe6efff, 0xcdbd98, 1.15));
const key = new THREE.DirectionalLight(0xfff0d8, 2.1); S.add(key, key.target); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -4, right: 4, top: 3, bottom: -2, near: .1, far: 20 }); key.shadow.radius = 6;
const rim = new THREE.DirectionalLight(0xffffff, 1.3); S.add(rim, rim.target);
const gnd = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({ color: 0xded4bb, roughness: 1 })); gnd.rotation.x = -Math.PI / 2; gnd.receiveShadow = true; S.add(gnd);
const cam = new THREE.PerspectiveCamera(24, 1, .05, 60); const M: Record<string, any> = {};
W.load = async (id: string, url: string, x = 0, z = 0) => { if (M[id]) { M[id].g.removeFromParent(); }
  const m = await loadGLB(url), g = new THREE.Group(); g.add(m.scene); g.position.set(x, 0, z); S.add(g);
  m.scene.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = false; o.frustumCulled = false; for (const t of [].concat(o.material) as any[]) if (t.isMeshStandardMaterial) { t.envMap = env; t.envMapIntensity = .45; } } });
  const rest: any[] = []; m.scene.traverse((o: any) => rest.push([o, o.position.clone(), o.quaternion.clone(), o.scale.clone()])); const mx = new THREE.AnimationMixer(m.scene); M[id] = { g, m, mx, rest, clips: m.animations }; g.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(m.scene, true); return { tri: m.triangles, meshes: m.meshes, clips: m.animations.map((c) => c.name), min: b.min.toArray(), max: b.max.toArray() }; };
W.pose = (id: string, clip: string | null, t = 0, from?: string) => { const a = M[id]; a.mx.stopAllAction(); for (const [o, p, q, c] of a.rest) { o.position.copy(p); o.quaternion.copy(q); o.scale.copy(c); } if (!clip) return; const c = (from ? M[from].clips : a.clips).find((k: any) => k.name === clip); if (!c) return 'no ' + clip; const ac = a.mx.clipAction(c); ac.reset().play(); a.mx.setTime(t * c.duration); };
W.morph = (id: string, name: string, v: number) => M[id].m.scene.traverse((o: any) => { const i = o.morphTargetDictionary?.[name]; if (i !== undefined) o.morphTargetInfluences[i] = v; });
W.vis = (ids: string[]) => { for (const k in M) M[k].g.visible = ids.includes(k); }; W.yaw = (id: string, y: number) => { M[id].g.rotation.y = y; }; W.at = (id: string, x: number, z: number) => M[id].g.position.set(x, 0, z);
W.shot = (w: number, h: number, pos: number[], look: number[], fov = 24, q = .92) => { R.setSize(w, h); cam.aspect = w / h; cam.fov = fov; cam.updateProjectionMatrix(); cam.position.fromArray(pos); cam.lookAt(new THREE.Vector3().fromArray(look));
  const d = cam.position.clone().sub(new THREE.Vector3().fromArray(look)).setY(0).normalize(), s = new THREE.Vector3(d.z, 0, -d.x), L = new THREE.Vector3().fromArray(look);
  key.target.position.copy(L); key.position.copy(L).addScaledVector(d, 4).addScaledVector(s, 3.2).add(new THREE.Vector3(0, 5, 0)); rim.target.position.copy(L); rim.position.copy(L).addScaledVector(d, -4).addScaledVector(s, -2.5).add(new THREE.Vector3(0, 4, 0));
  R.render(S, cam); return cv.toDataURL('image/jpeg', q); };
// 把压缩贴图解出来（颜色 / 法线 / 粗糙金属），改完再压回去
W.tex = (id: string, mi: number, slot: string, n = 2048) => { const ms: any[] = []; M[id].m.scene.traverse((o: any) => { if (o.isMesh) for (const t of [].concat(o.material) as any[]) if (!ms.includes(t)) ms.push(t); }); const m = ms[mi], t = m?.[slot]; if (!t) return null;
  const s = new THREE.Scene(), g = new THREE.PlaneGeometry(2, 2), uv = g.attributes.uv; for (let i = 0; i < 4; i++) uv.setY(i, 1 - uv.getY(i)); const q = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { t: { value: t } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position,1.);}', fragmentShader: slot === 'map' ? 'uniform sampler2D t;varying vec2 u;void main(){vec3 c=texture2D(t,u).rgb;gl_FragColor=vec4(mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c)),1.);}' : 'uniform sampler2D t;varying vec2 u;void main(){gl_FragColor=vec4(texture2D(t,u).rgb,1.);}' })); s.add(q); R.setSize(n, n); R.render(s, cam); return cv.toDataURL('image/png'); };
// 点一下画面，看是哪块面：材质名、贴图坐标、网格名
W.pick = (id: string, u: number, v: number) => { const rc = new THREE.Raycaster(); rc.setFromCamera(new THREE.Vector2(u * 2 - 1, 1 - v * 2), cam); M[id].g.updateMatrixWorld(true); M[id].m.scene.traverse((o: any) => { if (o.isSkinnedMesh) { o.skeleton.update(); o.boundingSphere = null; } }); const h = rc.intersectObject(M[id].g, true); return h.slice(0, 3).map((q: any) => ({ d: q.distance, mesh: q.object.name, mat: q.object.material.name, uv: q.uv?.toArray(), p: q.point.toArray(), f: q.faceIndex })); };
W.THREE = THREE; W.M = M; W.S = S; W.ready = true;
