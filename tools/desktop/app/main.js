// 奇幻岛桌面版外壳：把 site 文件夹里的游戏放进一个窗口。不联网，存档在系统的用户数据文件夹里。
const { app, BrowserWindow, Menu, protocol, session } = require('electron');
const fs = require('fs'), path = require('path'), { Readable } = require('stream');

const SELFTEST = process.argv.includes('--selftest');
const ROOT = path.join(process.resourcesPath, 'site');
const HOME = 'app://game/';
const MIME = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', css: 'text/css; charset=utf-8', json: 'application/json', wasm: 'application/wasm',
  mp3: 'audio/mpeg', ogg: 'audio/ogg', m4a: 'audio/mp4', wav: 'audio/wav', mp4: 'video/mp4', webm: 'video/webm', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg',
  webp: 'image/webp', svg: 'image/svg+xml', woff2: 'font/woff2', txt: 'text/plain; charset=utf-8' };

app.setName('奇幻岛');
// 存档位置固定用英文名，以后换显示名字也不会丢进度
app.setPath('userData', path.join(app.getPath('appData'), SELFTEST ? 'QiHuanDao-selftest' : 'QiHuanDao'));
app.commandLine.appendSwitch('force_high_performance_gpu'); // 双显卡的电脑用独立显卡
if (SELFTEST) { app.commandLine.appendSwitch('enable-unsafe-swiftshader'); if (process.env.QHD_SOFT) { app.commandLine.appendSwitch('use-angle', 'swiftshader'); app.commandLine.appendSwitch('ignore-gpu-blocklist'); } } // 测试机没有显卡，用软件画
protocol.registerSchemesAsPrivileged([{ scheme: 'app', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true, corsEnabled: true } }]);

/** 从 site 文件夹取文件；开场动画要能分段读（Range），不然不能跳着播 */
async function serve(req) {
  const u = new URL(req.url); let rel; try { rel = decodeURIComponent(u.pathname); } catch { return new Response('', { status: 400 }); }
  const file = path.normalize(path.join(ROOT, rel.endsWith('/') ? rel + 'index.html' : rel));
  if (u.host !== 'game' || !file.startsWith(ROOT + path.sep)) return new Response('', { status: 403 });
  let st; try { st = await fs.promises.stat(file); } catch { return new Response('', { status: 404 }); }
  if (!st.isFile()) return new Response('', { status: 404 });
  const h = { 'content-type': MIME[path.extname(file).slice(1).toLowerCase()] || 'application/octet-stream', 'accept-ranges': 'bytes', 'cache-control': 'no-cache' };
  let a = 0, b = st.size - 1, status = 200;
  const m = /^bytes=(\d*)-(\d*)$/.exec(req.headers.get('range') || '');
  if (m && (m[1] || m[2])) {
    if (m[1]) { a = +m[1]; if (m[2]) b = Math.min(b, +m[2]); } else a = Math.max(0, st.size - +m[2]);
    if (a > b) return new Response('', { status: 416, headers: { 'content-range': `bytes */${st.size}` } });
    status = 206; h['content-range'] = `bytes ${a}-${b}/${st.size}`;
  }
  h['content-length'] = String(st.size ? b - a + 1 : 0);
  if (req.method === 'HEAD' || !st.size) return new Response(null, { status, headers: h });
  return new Response(Readable.toWeb(fs.createReadStream(file, { start: a, end: b })), { status, headers: h });
}

let win = null;
function open() {
  win = new BrowserWindow({ width: 1440, height: 900, minWidth: 960, minHeight: 600, show: false, backgroundColor: '#0c1812', title: '奇幻岛', autoHideMenuBar: true,
    icon: process.platform === 'win32' ? undefined : path.join(__dirname, 'icon.png'),
    webPreferences: { contextIsolation: true, sandbox: true, nodeIntegration: false, spellcheck: false, devTools: SELFTEST } });
  win.once('ready-to-show', () => { if (!SELFTEST) win.maximize(); win.show(); });
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  win.webContents.on('will-navigate', (e) => { if (!e.url.startsWith(HOME)) e.preventDefault(); });
  win.webContents.on('before-input-event', (e, i) => { // F11 全屏（Mac 用菜单里的全屏）；网页缩放快捷键不要
    if (i.type === 'keyDown' && i.key === 'F11') { win.setFullScreen(!win.isFullScreen()); e.preventDefault(); }
    if ((i.control || i.meta) && ['+', '-', '=', '0'].includes(i.key)) e.preventDefault();
  });
  // 显卡或页面崩了就重新打开，存档还在
  win.webContents.on('render-process-gone', (_e, d) => { if (!SELFTEST && d.reason !== 'clean-exit' && win && !win.isDestroyed()) win.loadURL(HOME); });
  win.on('closed', () => { win = null; });
  win.loadURL(HOME);
  if (SELFTEST) require('./selftest.js')(app, win, session.defaultSession);
}

if (!app.requestSingleInstanceLock()) app.quit();
else {
  app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
  app.whenReady().then(() => {
    protocol.handle('app', SELFTEST ? require('./selftest.js').watch(serve) : serve);
    // 游戏全在本机，外面的地址一律不连；权限只给锁鼠标和全屏
    session.defaultSession.webRequest.onBeforeRequest((d, cb) => cb({ cancel: /^(https?|wss?|ftp):/i.test(d.url) }));
    session.defaultSession.setPermissionRequestHandler((_w, p, cb) => cb(p === 'pointerLock' || p === 'fullscreen'));
    Menu.setApplicationMenu(process.platform === 'darwin' ? Menu.buildFromTemplate([
      { label: '奇幻岛', submenu: [{ role: 'hide', label: '隐藏奇幻岛' }, { type: 'separator' }, { role: 'quit', label: '退出奇幻岛' }] },
      { label: '窗口', submenu: [{ role: 'togglefullscreen', label: '全屏' }, { role: 'minimize', label: '最小化' }] }]) : null);
    open();
    app.on('activate', () => { if (!win) open(); });
  });
  app.on('window-all-closed', () => app.quit());
}
