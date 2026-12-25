// 从源码里抽出第四章会说出口的台词：node tools/audio/ch4/lines.cjs > 清单.md。只认「角色 + 一句话」的写法；带 ${…} 的单独列出来，要人看。
const ts = require('../../../node_modules/typescript'), fs = require('fs'), path = require('path'); const D = path.join(__dirname, '../../../src/level/');
const NAME = { tangtuan: '汤团', hanhan: '涵涵', paipai: '派派', youyou: '佑佑', beibei: '北北', oudi: '欧弟', jiaxun: '甲寻', jiashuo: '甲溯' };
const files = fs.readdirSync(D).filter((f) => /^ch4_|^chapter4_play/.test(f)); const out = [], odd = [], seen = new Set();
const lit = (n) => ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n) ? [n.text] : ts.isConditionalExpression(n) ? [...lit(n.whenTrue), ...lit(n.whenFalse)] : ts.isElementAccessExpression(n) && ts.isArrayLiteralExpression(n.expression) ? n.expression.elements.flatMap(lit) : ts.isParenthesizedExpression(n) ? lit(n.expression) : ts.isBinaryExpression(n) ? [...lit(n.left), ...lit(n.right)] : [];
const zh = (t) => /[\u4e00-\u9fff]/.test(t);
const who = (n) => { const w = lit(n).filter((x) => NAME[x]); return w.length ? w.map((x) => NAME[x]).join('或') : n.getText().replace(/\s+/g, ' ') === 'null' ? null : '当时操作的人'; };
for (const f of files) {
  const src = ts.createSourceFile(f, fs.readFileSync(D + f, 'utf8'), ts.ScriptTarget.ESNext, true);
  const put = (w, t, n) => { if (!w || !zh(t) || /^（.*）$/.test(t)) return; const k = w + '|' + t; if (seen.has(k)) return; seen.add(k); out.push([f.replace(/\.ts$/, ''), w, t, src.getLineAndCharacterOfPosition(n.pos).line + 1]); };
  const v = (n) => {
    if (ts.isCallExpression(n) && /(^|\.)(now|then|say)$/.test(n.expression.getText()) && n.arguments.length >= 2) { const w = who(n.arguments[0]), L = lit(n.arguments[1]); if (L.length) L.forEach((t) => put(w, t, n)); else if (w && ts.isTemplateExpression(n.arguments[1])) odd.push([f, w, n.arguments[1].getText().replace(/\s+/g, ' ')]); }
    if (ts.isArrayLiteralExpression(n) && n.elements.length >= 2 && ts.isStringLiteral(n.elements[0]) && NAME[n.elements[0].text]) lit(n.elements[1]).forEach((t) => put(NAME[n.elements[0].text], t, n));
    if (ts.isObjectLiteralExpression(n)) { const g = (k) => n.properties.find((p) => ts.isPropertyAssignment(p) && p.name.getText() === k)?.initializer; const w = g('who'), a = g('get'), b = g('tell'); if (w && a) lit(a).forEach((t) => put(who(w), t, n)); if (b) lit(b).forEach((t) => put('佑佑', t, n)); }
    ts.forEachChild(n, v);
  }; v(src);
}
const T = { chapter4_play: '主流程', ch4_gate: '打开温室的门', ch4_drain: '让水流走', ch4_valves: '转阀门、水位尺', ch4_seed: '找活种子、种下去', ch4_flower: '喷嚏花、会合', ch4_robot: '修机器人', ch4_belly: '机器人肚子里', ch4_tests: '两个实验', ch4_side: '支线：种子图书馆、喷水壶、碎片、三连弹', ch4_hints: '三级提示', ch4_ball: '足球', ch4_sneeze: '喷嚏花' };
const by = {}; for (const [f, w, t, l] of out) (by[f] ??= []).push([w, t, l]); const cnt = {}; for (const [, w] of out) cnt[w] = (cnt[w] ?? 0) + 1;
let s = `共 ${out.length} 句。` + Object.entries(cnt).sort((a, b) => b[1] - a[1]).map(([w, n]) => `${w} ${n}`).join('、') + '。\n';
for (const f of Object.keys(T).concat(Object.keys(by).filter((x) => !T[x]))) if (by[f]) { s += `\n### ${T[f] ?? f}（${f}.ts，${by[f].length} 句）\n\n| 谁 | 台词 |\n|---|---|\n` + by[f].map(([w, t]) => `| ${w} | ${t.replace(/\|/g, '/')} |`).join('\n') + '\n'; }
if (odd.length) s += `\n### 带变化的句子（要按实际情况各录一句，或改写）\n\n` + odd.map(([f, w, t]) => `- ${f} ${w}：${t}`).join('\n') + '\n';
process.stdout.write(s);
