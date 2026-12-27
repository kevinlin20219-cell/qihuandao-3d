// 从第一、二章的源码里抽出会说出口的台词，和配音索引对一遍，列出还没有配音的：node tools/audio/ch12/extract.cjs [all] > 清单.json
// 每条：文件、行号、说话人（null = 当时操作的人）、台词。带 ${…} 的单独放在 odd 里，要人看。
const ts = require('../../../node_modules/typescript'), fs = require('fs'), path = require('path'), R = path.join(__dirname, '../../../'), D = R + 'src/';
const IDS = ['tangtuan', 'hanhan', 'paipai', 'youyou', 'beibei'], J = JSON.parse(fs.readFileSync(R + 'site/voice/voice_v005/voice_index.json', 'utf8')).lines;
const key = (t) => t.replace(/[（(][^）)]*[）)]/g, '').replace(/[\s，。、；：！？…—,.;:!?“”"'（）()《》「」·~～]/g, ''), zh = (t) => /[\u4e00-\u9fff]/.test(t), out = [], odd = [], seen = new Set();
const files = ['game.ts', ...fs.readdirSync(D + 'level').filter((f) => /^(ch1_|chapter1|ch2_|chapter2)/.test(f)).map((f) => 'level/' + f)];
const lit = (n) => { if (!n) return []; if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) return [n.text]; if (ts.isParenthesizedExpression(n)) return lit(n.expression); if (ts.isConditionalExpression(n)) return [...lit(n.whenTrue), ...lit(n.whenFalse)]; if (ts.isElementAccessExpression(n)) return lit(n.expression); if (ts.isArrayLiteralExpression(n)) return n.elements.flatMap(lit); if (ts.isBinaryExpression(n)) return [...lit(n.left), ...lit(n.right)].filter(zh); return []; };
for (const f of files) {
  const s = ts.createSourceFile(f, fs.readFileSync(D + f, 'utf8'), ts.ScriptTarget.ESNext, true), at = (n) => s.getLineAndCharacterOfPosition(n.getStart()).line + 1;
  const put = (w, t, n, how) => { if (!zh(t) || !key(t)) return; const k = f + w + '|' + t; if (seen.has(k)) return; seen.add(k); out.push({ f, l: at(n), who: w, t, how }); };
  const v = (n) => {
    if (ts.isCallExpression(n) && n.arguments.length >= 2 && /(^|\.)(say|then|sayOnce|line|talk|hintSay|tell|speak)$/.test(n.expression.getText())) { const a = n.arguments, w = lit(a[0]).filter((x) => IDS.includes(x)), L = lit(a[1]); const dyn = !w.length; if (L.length) for (const t of L) (dyn ? [null] : w).forEach((q) => put(q, t, n, dyn ? a[0].getText().slice(0, 60) : w.length > 1 ? a[0].getText().slice(0, 60) : '')); else if (ts.isTemplateExpression(a[1]) && zh(a[1].getText())) odd.push([f, at(n), a[0].getText(), a[1].getText()]); }
    if (ts.isArrayLiteralExpression(n) && n.elements.length >= 2 && ts.isStringLiteral(n.elements[0]) && IDS.includes(n.elements[0].text)) lit(n.elements[1]).forEach((t) => put(n.elements[0].text, t, n, '[]'));
    if (ts.isObjectLiteralExpression(n)) { const g = (k) => n.properties.find((p) => ts.isPropertyAssignment(p) && p.name.getText() === k)?.initializer, w = lit(g('who')).filter((x) => IDS.includes(x)), t = lit(g('text') ?? g('say') ?? g('line')); w.forEach((q) => t.forEach((x) => put(q, x, n, '{}'))); }
    ts.forEachChild(n, v);
  }; v(s);
}
const need = out.filter((o) => (o.who ? !J[o.who + '|' + key(o.t)] : true)); if (process.argv[2] !== 'all') for (const o of need) if (!o.who) o.has = IDS.filter((w) => J[w + '|' + key(o.t)]);
console.log(JSON.stringify({ lines: process.argv[2] === 'all' ? out : need, odd }));
