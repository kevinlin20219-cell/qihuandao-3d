// 自检：安装后带 --selftest 打开，逐章进去看有没有报错、缺文件，结果写到 QHD_OUT 文件夹。平时不会跑到。
const fs = require('fs'), path = require('path');
let count = 0, last = Date.now(); const bad = [];
/** 外壳取文件的函数包一层：数取了几个、哪些没找到 */
const watch = (serve) => async (req) => { count++; last = Date.now(); const r = await serve(req); if (r.status >= 400) bad.push(r.status + ' ' + req.url); return r; };
module.exports = Object.assign(async (app, win, ses) => {
  const out = process.env.QHD_OUT || app.getPath('temp'); fs.mkdirSync(out, { recursive: true });
  const R = { version: app.getVersion(), arch: process.arch, electron: process.versions.electron, errors: [], missing: [], chapters: [] };
  const save = () => fs.writeFileSync(path.join(out, 'result.json'), JSON.stringify(R, null, 1));
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), js = (c) => win.webContents.executeJavaScript(c, true);
  win.webContents.on('console-message', (e) => { if (e.level === 'error') (leaving && /Failed to (fetch|load)/.test(e.message) ? R.cut : R.errors).push('['+stage+'] '+String(e.message).slice(0, 300)); });
  R.missing = bad;
  win.webContents.on('render-process-gone', (_e, d) => { R.errors.push('页面崩了 ' + d.reason); save(); app.exit(2); });
  let stage = '开头', next = '', leaving = false; R.cut = []; // cut：换页那一刻旧页面被打断的下载，不算错
  win.webContents.on('did-navigate', () => { stage = next || stage; leaving = false; });
  // 等文件都取完：8 秒没有新的请求。没等就换页，会把正在取的打断，报假的「加载失败」
  const idle = async () => { const t0 = Date.now(); while (Date.now() - last < 8000 && Date.now() - t0 < 300000) await wait(500); return count; };
  const shot = async (n) => { try { const i = await win.webContents.capturePage(); fs.writeFileSync(path.join(out, n + '.jpg'), i.resize({ width: 960 }).toJPEG(70)); } catch (e) { R.errors.push('截图 ' + e); } };
  const until = async (c, ms) => { const t = Date.now(); while (Date.now() - t < ms) { try { if (await js(c)) return true; } catch { /* 页面在换 */ } await wait(500); } return false; };
  try {
    await wait(9000); R.title = await js('document.title');
    R.video = await js(`(async()=>{const r=await fetch('film/opening.mp4',{headers:{range:'bytes=100-199'}});return [r.status,(await r.arrayBuffer()).byteLength,r.headers.get('content-range')]})()`);
    R.outside = await js(`fetch('https://example.com').then(()=>'连上了',()=>'连不上')`);
    R.gpu = await js(`(()=>{const g=document.createElement('canvas').getContext('webgl2');const x=g&&g.getExtension('WEBGL_debug_renderer_info');return g?String(x?g.getParameter(x.UNMASKED_RENDERER_WEBGL):'有'):'没有 WebGL2'})()`);
    if (/没有/.test(R.gpu)) { R.errors = R.errors.slice(0, 3); save(); return app.exit(3); }
    await js(`localStorage.setItem('qhd_selftest','1')`); await shot('0'); R.files0 = await idle(); save();
    // 下面和检查公网包一样：一帧一帧推，不等显卡（测试机没有真显卡）
    win.webContents.debugger.attach();
    await win.webContents.debugger.sendCommand('Page.enable');
    await win.webContents.debugger.sendCommand('Page.addScriptToEvaluateOnNewDocument', { source: 'window.__qhdManual=true;window.__qhdFixedDt=1/30;window.__qhdNoRender=true' });
    for (const n of (process.env.QHD_CH || '1,2,3,4,5,6,7').split(',').map(Number)) {
      leaving = true; next = '第' + n + '章'; const t = Date.now(); await win.loadURL('app://game/?film=0&t=' + n);
      await until(`!!document.querySelector('#start:not([disabled])')`, 200000);
      await js(`document.querySelector('${n === 1 ? '#start' : '#startCh' + n}').click()`);
      if (n === 1) { await wait(2500); await js(`(document.querySelector('.pi-skip')||{click(){}}).click()`); }
      const ok = await until(`(()=>{try{for(let i=0;i<4;i++)__qhdStep()}catch(e){return false}const g=__qhd.game;return g.chapter==='ch${n}'&&Object.values(g.actors).filter(a=>a.root.visible).every(a=>a.model)})()`, 300000);
      const inside = Math.round((Date.now() - t) / 1000);
      await until(`(()=>{for(let i=0;i<6;i++)__qhdStep();return !document.querySelector('.qveil')})()`, 240000);
      // 真画几帧，在同一步里把画布读回来：亮度和明暗起伏，全黑或一片平色就是没画出来
      const draw = `(()=>{window.__qhdNoRender=false;const t=performance.now();__qhdStep();window.__qhdNoRender=true;const c=document.querySelector('#view canvas'),d=document.createElement('canvas');d.width=96;d.height=60;const x=d.getContext('2d');x.drawImage(c,0,0,96,60);const p=x.getImageData(0,0,96,60).data;let s=0,q=0;for(let i=0;i<p.length;i+=4){const v=(p[i]+p[i+1]+p[i+2])/3;s+=v;q+=v*v}const m=s/5760;return [Math.round(m),Math.round(Math.sqrt(q/5760-m*m)),Math.round(performance.now()-t),d.width&&c.width+'x'+c.height]})()`;
      let pic; for (let i = 0; i < 40; i++) { pic = await js(draw); if (pic[0] > 12 && pic[1] > 10 && i > 5) break; await wait(700); }
      await js(`(()=>{const c=document.querySelector('#view canvas');window.__qhdNoRender=false;__qhdStep();window.__qhdNoRender=true;const i=new Image();i.id='qhdshot';i.style.cssText='position:fixed;inset:0;width:100%;height:100%;z-index:1';i.src=c.toDataURL('image/jpeg',.8);document.querySelector('#view').appendChild(i);return i.decode().then(()=>0)})()`);
      await wait(800); await shot('ch' + n); const files = await idle();
      R.chapters.push({ n, ok: ok && pic[0] > 12 && pic[1] > 10, inside, pic, files, sec: Math.round((Date.now() - t) / 1000) }); save();
    }
    R.kept = await js(`localStorage.getItem('qhd_selftest')`); R.done = true;
  } catch (e) { R.errors.push('自检 ' + (e && e.stack || e)); }
  save(); app.exit(R.done && R.chapters.every((c) => c.ok) && !R.missing.length && !R.errors.length ? 0 : 1);
}, { watch });
