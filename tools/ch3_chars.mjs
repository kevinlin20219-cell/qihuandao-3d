// 第三章新角色（欧弟、甲寻、甲溯）的原始 GLB → 游戏用 GLB：去掉欧弟肩上的小鸟（用户 12-25 改成足球）、减面到约 2.2 万。之后再用 ktx2_compress.mjs 压贴图。
// 用法：node tools/ch3_chars.mjs <输入.glb> <输出.glb> [补洞数据.json]   补洞数据：{I: 新的三角索引, POSITION/NORMAL/TEXCOORD_0/JOINTS_0/WEIGHTS_0: 追加的顶点}
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { prune, simplify, weld } from '@gltf-transform/functions';
import { MeshoptSimplifier } from 'meshoptimizer';
import fs from 'node:fs';
const [inp, out, fix] = process.argv.slice(2); await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), doc = await io.read(inp), pr = doc.getRoot().listMeshes()[0].listPrimitives()[0];
if (fix) { const F = JSON.parse(fs.readFileSync(fix, 'utf8')); for (const s of pr.listSemantics()) { const a = pr.getAttribute(s), A = a.getArray(), N = new A.constructor(A.length + F[s].length); N.set(A); N.set(F[s], A.length); a.setArray(N); } const i = pr.getIndices(); i.setArray(new Uint32Array(F.I)); }
await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: .55, error: .0012 }), prune({ keepLeaves: true }));
await io.write(out, doc); console.log(out, pr.getIndices().getCount() / 3, '面', (fs.statSync(out).size / 1048576).toFixed(2), 'MB');
