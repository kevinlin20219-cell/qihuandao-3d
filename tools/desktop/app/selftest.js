// 自检：安装后带 --selftest 打开，逐章进去看有没有报错、缺文件，结果写到 QHD_OUT 文件夹。平时不会跑到。
const fs = require('fs'), path = require('path');
module.exports = async (app, win, ses) => {
  const out = process.env.QHD_OUT || app.getPath('temp'); fs.mkdirSync(out, { recursive: true });
  const R = { version: app.getVersion(), arch: process.arch, electron: process.versions.electron, errors: [], missing: [], chapters: [] };
  const save = () => fs.writeFileSync(path.join(out, 'result.json'), JSON.stringify(R, null, 1));
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), js = (c) => win.webContents.executeJavaScript(c, true);
  win.webContents.on('console-message', (e) => { if (e.level === 'error') R.errors.push(String(e.message).slice(0, 300)); });
  ses.webRequest.onCompleted((d) => { if (d.statusCode >= 400) R.missing.push(d.statusCode + ' ' + d.url); });
  win.webContents.on('render-process-gone', (_e, d) => { R.errors.push('页面崩了 ' + d.reason); save(); app.exit(2); });
  const shot = async (n) => { try { const i = await win.webContents.capturePage(); fs.writeFileSync(path.join(out, n + '.jpg'), i.resize({ width: 960 }).toJPEG(70)); } catch (e) { R.errors.push('截图 ' + e); } };
  const until = async (c, ms) => { const t = Date.now(); while (Date.now() - t < ms) { try { if (await js(c)) return true; } catch { /* 页面在换 */ } await wait(500); } return false; };
  try {
    await wait(9000); R.title = await js('document.title');
    R.video = await js(`(async()=>{const r=await fetch('film/opening.mp4',{headers:{range:'bytes=100-199'}});return [r.status,(await r.arrayBuffer()).byteLength,r.headers.get('content-range')]})()`);
    R.outside = await js(`fetch('https://example.com').then(()=>'连上了',()=>'连不上')`);
    R.gpu = await js(`(()=>{const g=document.createElement('canvas').getContext('webgl2');const x=g&&g.getExtension('WEBGL_debug_renderer_info');return g?String(x?g.getParameter(x.UNMASKED_RENDERER_WEBGL):'有'):'没有 WebGL2'})()`);
    await js(`localStorage.setItem('qhd_selftest','1')`); await shot('0'); save();
    // 下面和检查公网包一样：一帧一帧推，不等显卡（测试机没有真显卡）
    win.webContents.debugger.attach();
    await win.webContents.debugger.sendCommand('Page.enable');
    await win.webContents.debugger.sendCommand('Page.addScriptToEvaluateOnNewDocument', { source: 'window.__qhdManual=true;window.__qhdFixedDt=1/30;window.__qhdNoRender=true' });
    for (const n of (process.env.QHD_CH || '1,2,3,4,5,6,7').split(',').map(Number)) {
      const t = Date.now(); await win.loadURL('app://game/?film=0&t=' + n);
      await until(`!!document.querySelector('#start:not([disabled])')`, 200000);
      await js(`document.querySelector('${n === 1 ? '#start' : '#startCh' + n}').click()`);
      if (n === 1) { await wait(2500); await js(`(document.querySelector('.pi-skip')||{click(){}}).click()`); }
      const ok = await until(`(()=>{try{for(let i=0;i<4;i++)__qhdStep()}catch(e){return false}const g=__qhd.game;return g.chapter==='ch${n}'&&Object.values(g.actors).filter(a=>a.root.visible).every(a=>a.model)})()`, 300000);
      for (let i = 0; i < 12; i++) { await js('for(let i=0;i<8;i++)__qhdStep();0'); await wait(800); }
      await js('window.__qhdNoRender=false;__qhdStep();__qhdStep();window.__qhdNoRender=true;0'); await wait(500); await shot('ch' + n);
      R.chapters.push({ n, ok, sec: Math.round((Date.now() - t) / 1000) }); save();
    }
    R.kept = await js(`localStorage.getItem('qhd_selftest')`); R.done = true;
  } catch (e) { R.errors.push('自检 ' + (e && e.stack || e)); }
  save(); app.exit(R.done && R.chapters.every((c) => c.ok) && !R.missing.length && !R.errors.length ? 0 : 1);
};
