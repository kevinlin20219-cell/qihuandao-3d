const ts=require('/home/claude/qihuandao-3d/node_modules/typescript'),fs=require('fs');const D='/home/claude/qihuandao-3d/src/level/';
const files=fs.readdirSync(D).filter(f=>/^ch4_|chapter4/.test(f));const out=[];
for(const f of files){const src=ts.createSourceFile(f,fs.readFileSync(D+f,'utf8'),ts.ScriptTarget.ESNext,true);
 const v=n=>{const lit=ts.isStringLiteral(n)||ts.isNoSubstitutionTemplateLiteral(n)||ts.isTemplateExpression(n);if(lit&&/[\u4e00-\u9fff]/.test(n.getText())){let p=n.parent,ctx='';for(let i=0;i<7&&p;i++,p=p.parent){if(ts.isCallExpression(p)){ctx=p.expression.getText().slice(-24)+'('+(p.arguments[0]?p.arguments[0].getText().slice(0,40):'')+')';break}if(ts.isArrayLiteralExpression(p)&&p.elements.length>=2&&ts.isStringLiteral(p.elements[0])&&p.elements[0]!==n){ctx='['+p.elements[0].text+']';break}if(ts.isPropertyAssignment(p)&&!ctx)ctx='.'+p.name.getText();}
  out.push(f.replace('.ts','')+':'+(src.getLineAndCharacterOfPosition(n.pos).line+1)+'\t'+ctx.replace(/\s+/g,' ')+'\t'+n.getText());return}ts.forEachChild(n,v)};v(src)}
fs.writeFileSync('/home/claude/tts/strings4.tsv',out.join('\n'));console.log(out.length)
