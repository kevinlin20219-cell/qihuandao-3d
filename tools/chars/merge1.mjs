// 八个人每人合成「一块网格 + 一张材质」：几张贴图拼成一张大图，一个人只画一次（眼皮另算，只在眨眼时画）。
// 用法：node tools/chars/merge1.mjs 原模型目录 输出目录 [人物…]   —— 原模型 = 没合并过的 models/v2（提交 712fdcb 那一版，git show 712fdcb:site/models/v2/x.wasm）
// 骨骼、动作、顶点位置一个数都不改；贴图解开后按原尺寸拼好重新压。人物窗口以后重做模型，pack.sh 之后再跑这一步。
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'; import { prune } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'; import { encodeToKTX2 } from 'ktx2-encoder'; import fs from 'node:fs'; import { createRequire } from 'node:module';
const [SRC, OUT, ...only] = process.argv.slice(2), rq = createRequire(import.meta.url), sharp = rq('sharp');
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const BT = process.env.BASIS || new URL('../../node_modules/three/examples/jsm/libs/basis/', import.meta.url).pathname;
fs.writeFileSync('/tmp/_basis.cjs', fs.readFileSync(BT + 'basis_transcoder.js')); const B = rq('/tmp/_basis.cjs');
const M = await new Promise((r) => { const o = { wasmBinary: fs.readFileSync(BT + 'basis_transcoder.wasm') }, p = B(o); if (p.then) p.then(r); else o.onRuntimeInitialized = () => r(o); }); M.initializeBasis();
const dec = (b) => { const k = new M.KTX2File(new Uint8Array(b)), w = k.getWidth(), h = k.getHeight(); k.startTranscoding(); const d = new Uint8Array(k.getImageTranscodedSizeInBytes(0, 0, 0, 13)); k.transcodeImage(d, 0, 0, 0, 13, 0, -1, -1); k.close(); k.delete(); return { w, h, d }; };
const fit = async (t, n) => (t.w === n && t.h === n ? t : { w: n, h: n, d: new Uint8Array(await sharp(Buffer.from(t.d), { raw: { width: t.w, height: t.h, channels: 4 } }).resize(n, n, { kernel: 'lanczos3' }).raw().toBuffer()) });
const quiet = async (f) => { const w = process.stdout.write.bind(process.stdout), l = console.log; process.stdout.write = () => true; console.log = () => {}; try { return await f(); } finally { process.stdout.write = w; console.log = l; } };
const enc = (t, o) => quiet(() => encodeToKTX2(t.d, { generateMipmap: true, imageDecoder: async () => ({ data: t.d, width: t.w, height: t.h }), log: false, enableDebug: false, ...o }));
const psnr = (a, b, x0, y0) => { let s = 0; for (let y = 0; y < a.h; y++) for (let x = 0; x < a.w; x++) for (let c = 0; c < 3; c++) { const e = a.d[(y * a.w + x) * 4 + c] - b.d[((y + y0) * b.w + x + x0) * 4 + c]; s += e * e; } return s ? 10 * Math.log10(65025 * 3 * a.w * a.h / s) : 99; };
for (const id of only.length ? only : ['tangtuan', 'hanhan', 'jiaxun', 'paipai', 'youyou', 'beibei', 'oudi', 'jiashuo']) {
  const src = fs.readFileSync(`${SRC}/${id}.wasm`), d = await io.readBinary(new Uint8Array(src)), R = d.getRoot(), buf = R.listBuffers()[0], mats = R.listMaterials();
  // ---- 拼图：身体 2048 放最上面，其余每格 1024，两格一排 ----
  const tex = mats.filter((m) => m.getBaseColorTexture()), body = tex.find((m) => m.getBaseColorTexture().getSize()?.[0] === 2048 || /_tex_0_/.test(m.getBaseColorTexture().getName())), rest = tex.filter((m) => m !== body), solid = mats.filter((m) => !m.getBaseColorTexture());
  const cell = new Map([[body, [0, 0, 2048]]]); rest.forEach((m, i) => cell.set(m, [(i % 2) * 1024, 2048 + (i >> 1) * 1024, 1024]));
  const H = 2048 + Math.ceil(rest.length / 2) * 1024, W = 2048;
  // 色块放哪：有空格子就放空格子；没有就放在某一格右边没用到的窄条里
  const strip = () => { for (const m of rest) { let u = 0; for (const p of R.listMeshes().flatMap((h) => h.listPrimitives())) if (p.getMaterial() === m) u = Math.max(u, p.getAttribute('TEXCOORD_0').getMaxNormalized([])[0]); const [x, y] = cell.get(m); if (u < 0.945) return [x + 1024 - 48, y]; } throw new Error('没地方放色块'); };
  const free = rest.length % 2 ? [1024, 2048 + (rest.length >> 1) * 1024] : solid.length ? strip() : [0, 0];
  const canvas = (k, fill) => { const w = W / k, h = H / k, a = new Uint8Array(w * h * 4); for (let i = 0; i < a.length; i += 4) a.set(fill, i); return { w, h, d: a }; };
  const put = (C, t, x0, y0) => { for (let y = 0; y < t.h; y++) C.d.set(t.d.subarray(y * t.w * 4, (y + 1) * t.w * 4), ((y + y0) * C.w + x0) * 4); };
  const block = (C, x0, y0, s, c) => { for (let y = y0; y < y0 + s; y++) for (let x = x0; x < x0 + s; x++) C.d.set(c, (y * C.w + x) * 4); };
  const col = canvas(1, [200, 160, 140, 255]), orm = canvas(2, [255, 230, 0, 255]), nor = canvas(2, [128, 128, 255, 255]);
  for (const [m, [x, y, s]] of cell) {
    const c = await fit(dec(m.getBaseColorTexture().getImage()), s); put(col, c, x, y);
    if (m.getMetallicRoughnessTexture()) put(orm, await fit(dec(m.getMetallicRoughnessTexture().getImage()), s / 2), x / 2, y / 2);
    if (m.getNormalTexture()) put(nor, await fit(dec(m.getNormalTexture().getImage()), s / 2), x / 2, y / 2);
  }
  // 没有贴图、只有顶点色的小补丁：平均色画成 64×64 的色块
  const toS = (v) => Math.round(255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055)), dot = new Map();
  solid.forEach((m, i) => { const s = [0, 0, 0], q = [0, 0, 0]; let k = 0; for (const p of R.listMeshes().flatMap((h) => h.listPrimitives())) if (p.getMaterial() === m) { const a = p.getAttribute('COLOR_0'); for (let v = 0; v < a.getCount(); v++) { const e = a.getElement(v, []); for (let c = 0; c < 3; c++) { s[c] += e[c]; q[c] += e[c] * e[c]; } k++; } }
    const f = m.getBaseColorFactor(), c = s.map((v, j) => toS(v / k * f[j])), x = free[0], y = free[1] + i * 48; block(col, x, y, 48, [...c, 255]); block(orm, x / 2, y / 2, 24, [255, Math.round(m.getRoughnessFactor() * 255), Math.round(m.getMetallicFactor() * 255), 255]); block(nor, x / 2, y / 2, 24, [128, 128, 255, 255]); dot.set(m, [(x + 24) / W, (y + 24) / H]);
    console.log('  色块', id, m.getName(), c, '顶点色起伏', q.map((v, j) => Math.sqrt(Math.max(0, v / k - (s[j] / k) ** 2)).toFixed(3)).join(',')); });
  // ---- 网格：同一个节点里的几块接成一块；顶点原始数值照抄，只换贴图坐标 ----
  const uvOf = (p) => { const m = p.getMaterial(), N = p.getAttribute('POSITION').getCount(), o = new Uint16Array(N * 2), a = p.getAttribute('TEXCOORD_0'), c = cell.get(m), e = []; for (let i = 0; i < N; i++) { let u, v; if (c && a) { a.getElement(i, e); u = (c[0] + e[0] * c[2]) / W; v = (c[1] + e[1] * c[2]) / H; } else [u, v] = dot.get(m); o[i * 2] = Math.round(u * 65535); o[i * 2 + 1] = Math.round(v * 65535); } return o; };
  const mat = body.clone().setName(`${id}_all`).setDoubleSided(true), A = (type, arr, norm) => d.createAccessor().setType(type).setArray(arr).setNormalized(!!norm).setBuffer(buf);
  const cat = (L) => { const T = L[0].constructor, o = new T(L.reduce((s, x) => s + x.length, 0)); let k = 0; for (const x of L) { if (x.constructor !== T) throw new Error('数值类型不一样'); o.set(x, k); k += x.length; } return o; };
  const rigid = []; // 挂在骨头上的小件（派派的挂件）：变成跟着那根骨头走的顶点，并进身体
  const main = R.listNodes().find((x) => x.getMesh() && x.getSkin() && !x.getMesh().listPrimitives()[0].listTargets().length), skin = main.getSkin(), joints = skin.listJoints();
  const mul = (a, b) => { const o = new Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
  const inv = (m) => { const [a, b, c, , e, f, g, , i, j, k, , x, y, z] = m, D = a * (f * k - g * j) - e * (b * k - c * j) + i * (b * g - c * f), q = [(f * k - g * j) / D, (c * j - b * k) / D, (b * g - c * f) / D, 0, (g * i - e * k) / D, (a * k - c * i) / D, (c * e - a * g) / D, 0, (e * j - f * i) / D, (b * i - a * j) / D, (a * f - b * e) / D, 0, 0, 0, 0, 1]; q[12] = -(q[0] * x + q[4] * y + q[8] * z); q[13] = -(q[1] * x + q[5] * y + q[9] * z); q[14] = -(q[2] * x + q[6] * y + q[10] * z); return q; };
  for (const nd of R.listNodes()) if (nd.getMesh() && !nd.getSkin()) { let L = nd.getMatrix(), p = nd.getParentNode(); const ch = [nd.getName()]; while (p && !joints.includes(p)) { L = mul(p.getMatrix(), L); ch.push(p.getName()); p = p.getParentNode(); } if (p) { const ji = joints.indexOf(p); rigid.push({ nd, ji, X: mul(inv(skin.getInverseBindMatrices().getElement(ji, [])), L) }); console.log('  小件', ch.join(' ← '), '→ 骨头', p.getName()); continue; }
    // 不在骨头下面、自己有动作的小件：把它的父节点登记成一根新骨头，动作照旧，顶点数值照抄
    const top = nd.getParentNode(), ibm = skin.getInverseBindMatrices(), all = new Float32Array((joints.length + 1) * 16); all.set(ibm.getArray()); all.set(nd.getMatrix(), joints.length * 16); skin.setInverseBindMatrices(d.createAccessor().setType('MAT4').setArray(all).setBuffer(buf)); skin.addJoint(top); rigid.push({ nd, ji: joints.length, X: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1] }); joints.push(top); console.log('  小件', ch.join(' ← '), '→ 新骨头', top.getName()); }
  const parts = main.getMesh().listPrimitives(), pos0 = parts[0].getAttribute('POSITION'), P = { POSITION: [], NORMAL: [], JOINTS_0: [], WEIGHTS_0: [], uv: [], idx: [] }; let base = 0;
  const addIdx = (p) => { const a = p.getIndices().getArray(), o = new Uint16Array(a.length); for (let i = 0; i < a.length; i++) o[i] = a[i] + base; P.idx.push(o); P.uv.push(uvOf(p)); base += p.getAttribute('POSITION').getCount(); if (base > 65535) throw new Error('顶点太多'); };
  for (const p of parts) { for (const k of ['POSITION', 'NORMAL', 'JOINTS_0', 'WEIGHTS_0']) P[k].push(p.getAttribute(k).getArray()); addIdx(p); }
  for (const { nd, ji, X } of rigid) for (const p of nd.getMesh().listPrimitives()) {
    const a = p.getAttribute('POSITION'), nn = p.getAttribute('NORMAL'), N = a.getCount(), e = [], w0 = parts[0].getAttribute('WEIGHTS_0'), po = new (pos0.getArray().constructor)(N * pos0.getArray().length / pos0.getCount()), st = po.length / N, no = new (parts[0].getAttribute('NORMAL').getArray().constructor)(N * parts[0].getAttribute('NORMAL').getArray().length / pos0.getCount()), sn = no.length / N, jo = new (P.JOINTS_0[0].constructor)(N * 4), we = new (w0.getArray().constructor)(N * 4), mx = { Int16Array: 32767, Int8Array: 127, Uint8Array: 255, Uint16Array: 65535, Float32Array: 1 };
    for (let i = 0; i < N; i++) { a.getElement(i, e); const [x, y, z] = e, q = [0, 1, 2].map((r) => X[r] * x + X[4 + r] * y + X[8 + r] * z + X[12 + r]); if (q.some((v) => Math.abs(v) > 1)) throw new Error('小件超出范围'); q.forEach((v, r) => (po[i * st + r] = Math.round(v * mx[po.constructor.name])));
      nn.getElement(i, e); let m = [0, 1, 2].map((r) => X[r] * e[0] + X[4 + r] * e[1] + X[8 + r] * e[2]); const l = Math.hypot(...m) || 1; m.forEach((v, r) => (no[i * sn + r] = Math.round(v / l * mx[no.constructor.name]))); jo[i * 4] = ji; we[i * 4] = mx[we.constructor.name]; }
    P.POSITION.push(po); P.NORMAL.push(no); P.JOINTS_0.push(jo); P.WEIGHTS_0.push(we); addIdx(p);
  }
  const ref = parts[0], one = d.createPrimitive().setMaterial(mat).setIndices(A('SCALAR', cat(P.idx)));
  for (const k of ['POSITION', 'NORMAL', 'JOINTS_0', 'WEIGHTS_0']) one.setAttribute(k, A(ref.getAttribute(k).getType(), cat(P[k]), ref.getAttribute(k).getNormalized()));
  one.setAttribute('TEXCOORD_0', A('VEC2', cat(P.uv), true));
  for (const p of parts) p.dispose(); main.getMesh().addPrimitive(one); for (const { nd } of rigid) { const h = nd.getMesh(); nd.setMesh(null); h.dispose(); }
  for (const nd of R.listNodes()) if (nd.getMesh() && nd !== main) for (const p of nd.getMesh().listPrimitives()) { p.setAttribute('TEXCOORD_0', A('VEC2', uvOf(p), true)); p.setMaterial(mat); }
  // ---- 填空隙：没有三角形用到的地方，全换成最近那一块的颜色。不填的话，远看时贴图缩小，旁边的皮肤、白边、黑底会混进头发，出现亮点和杂点 ----
  const tris = [[cat(P.uv), cat(P.idx)], ...R.listNodes().filter((x) => x.getMesh() && x !== main).flatMap((x) => x.getMesh().listPrimitives().map((p) => [p.getAttribute('TEXCOORD_0').getArray(), p.getIndices().getArray()]))];
  const pad = (C) => { const { w, h, d: px } = C, own = new Int32Array(w * h).fill(-1); let used = 0;
    for (const [uv, ix] of tris) for (let t = 0; t < ix.length; t += 3) { const q = [0, 1, 2].map((k) => [uv[ix[t + k] * 2] / 65535 * w - 0.5, uv[ix[t + k] * 2 + 1] / 65535 * h - 0.5]), [A0, B0, C0] = q, D = (B0[0] - A0[0]) * (C0[1] - A0[1]) - (B0[1] - A0[1]) * (C0[0] - A0[0]);
      const x0 = Math.max(0, Math.ceil(Math.min(A0[0], B0[0], C0[0]))), x1 = Math.min(w - 1, Math.floor(Math.max(A0[0], B0[0], C0[0]))), y0 = Math.max(0, Math.ceil(Math.min(A0[1], B0[1], C0[1]))), y1 = Math.min(h - 1, Math.floor(Math.max(A0[1], B0[1], C0[1]))); let hit = 0;
      if (Math.abs(D) > 1e-9) for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const u = ((x - A0[0]) * (C0[1] - A0[1]) - (y - A0[1]) * (C0[0] - A0[0])) / D, v = ((B0[0] - A0[0]) * (y - A0[1]) - (B0[1] - A0[1]) * (x - A0[0])) / D; if (u >= 0 && v >= 0 && u + v <= 1) { const i = y * w + x; if (own[i] < 0) { own[i] = i; used++; } hit = 1; } }
      if (!hit) { const x = Math.min(w - 1, Math.max(0, Math.round((A0[0] + B0[0] + C0[0]) / 3))), y = Math.min(h - 1, Math.max(0, Math.round((A0[1] + B0[1] + C0[1]) / 3))), i = y * w + x; if (own[i] < 0) { own[i] = i; used++; } } } // 比一个像素还小的三角形
    let F = new Int32Array(w * h), n = 0; for (let i = 0; i < own.length; i++) if (own[i] === i) F[n++] = i; // 从用到的地方一圈一圈往外铺
    for (let k = 0; k < n; k++) { const i = F[k], x = i % w, y = (i / w) | 0; for (const [ax, ay] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const X = x + ax, Y = y + ay; if (X < 0 || Y < 0 || X >= w || Y >= h) continue; const j = Y * w + X; if (own[j] < 0) { own[j] = own[i]; F[n++] = j; } } }
    const o = new Uint8Array(px.length), a32 = new Uint32Array(px.buffer, px.byteOffset, w * h), b32 = new Uint32Array(o.buffer); for (let i = 0; i < own.length; i++) b32[i] = own[i] < 0 ? a32[i] : a32[own[i]]; C.d = o; return used / (w * h); };
  const useP = pad(col); pad(orm); pad(nor);
  // ---- 压贴图 ----
  const T = (name, bin) => d.createTexture(`${id}_${name}`).setImage(new Uint8Array(bin)).setMimeType('image/ktx2');
  const cb = await enc(col, { isUASTC: false, needSupercompression: true, qualityLevel: 255, isPerceptual: true, isSetKTX2SRGBTransferFunc: true });
  mat.setBaseColorTexture(T('all_color', cb)).setMetallicRoughnessTexture(T('all_orm', await enc(orm, { isUASTC: true, needSupercompression: true, isPerceptual: false, isSetKTX2SRGBTransferFunc: false }))).setNormalTexture(T('all_normal', await enc(nor, { isUASTC: true, needSupercompression: true, isNormalMap: true, isPerceptual: false, isSetKTX2SRGBTransferFunc: false })));
  const back = dec(cb), q = [psnr(col, back, 0, 0).toFixed(1)];
  for (const m of mats) m.dispose(); await d.transform(prune({ keepLeaves: true, keepAttributes: true }));
  d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  const o = await io.writeBinary(d); fs.mkdirSync(OUT, { recursive: true }); fs.writeFileSync(`${OUT}/${id}.wasm`, o);
  console.log(id, `${W}×${H}`, '顶点', base, '用到的面积', Math.round(useP * 100) + '%', '压缩前后差（dB，越大越像）', q.join(' '), '大小', (src.length / 1e6).toFixed(2), '→', (o.length / 1e6).toFixed(2), 'MB');
}
