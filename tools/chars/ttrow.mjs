// 第二章划木筏的汤团：新模型（models/v2/tangtuan.wasm）+ 旧划桨动作（ttrow.wasm 里的 ANIM_tangtuan_raft_row）→ models/v2/tangtuan_row.wasm
// 汤团的模型以后再换，重跑一次：node tools/chars/ttrow.mjs
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'; import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'; import fs from 'node:fs';
const G = new URL('../../site/models/', import.meta.url).pathname; await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const rd = (p) => io.readBinary(new Uint8Array(fs.readFileSync(G + p))); const d = await rd('v2/tangtuan.wasm'), s = await rd('ch2_art_c12/ttrow.wasm'), R = d.getRoot(), buf = R.listBuffers()[0];
for (const a of R.listAnimations()) { for (const c of a.listChannels()) c.dispose(); for (const c of a.listSamplers()) c.dispose(); a.dispose(); }
const by = new Map(R.listNodes().map((n) => [n.getName(), n])); const rig = s.getRoot().listNodes().find((n) => n.getName() === 'tangtuan_rig'); by.get('tangtuan_rig').setTranslation(rig.getTranslation()).setRotation(rig.getRotation()).setScale(rig.getScale()); // 座位上的位置和大小照旧模型
for (const n of R.listNodes()) if (n.getName() === 'lids' && n.getMesh()) { n.getMesh().dispose(); n.setSkin(null); } // 木筏上不眨眼，眼皮不要，少画一次
const src = s.getRoot().listAnimations()[0], a = d.createAnimation(src.getName()), acc = new Map(); const cp = (x) => { if (!acc.has(x)) acc.set(x, d.createAccessor().setType(x.getType()).setArray(x.getArray().slice()).setNormalized(x.getNormalized()).setBuffer(buf)); return acc.get(x); };
for (const c of src.listChannels()) { const q = c.getSampler(), n = by.get(c.getTargetNode().getName()); if (!n) throw new Error('没有这根骨头：' + c.getTargetNode().getName()); const t = d.createAnimationSampler().setInput(cp(q.getInput())).setOutput(cp(q.getOutput())).setInterpolation(q.getInterpolation()); a.addSampler(t).addChannel(d.createAnimationChannel().setTargetNode(n).setTargetPath(c.getTargetPath()).setSampler(t)); }
for (const x of R.listAccessors()) if (!x.listParents().some((p) => p.propertyType !== 'Root')) x.dispose();
d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
const o = await io.writeBinary(d); fs.writeFileSync(G + 'v2/tangtuan_row.wasm', o); console.log('v2/tangtuan_row.wasm', (o.length / 1e6).toFixed(2), 'MB，通道', a.listChannels().length);
