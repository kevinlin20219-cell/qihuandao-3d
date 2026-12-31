# 桌面安装包（Windows、Mac）

- 外壳是 Electron，游戏就是公网那一版的 `site`，一行没改。完全离线，不连外网。
- `app/main.js` 外壳，`app/selftest.js` 自检（带 `--selftest` 打开才跑），`installer.nsi` Windows 安装程序，`make.sh` 打包，`icon.*` 图标（第七章的岛图拼的）。
- 打包：`make.sh tools` → `make.sh site <公网 main 的提交号>` → `make.sh win|mac-arm64|mac-x64 <输出文件夹>`。云端下不了 Electron，要在用户电脑的隔离环境（device_bash）里跑，后台任务会被中断，每步要前台跑。
- 出新版：先改 `app/package.json` 的 version（v188 = 188.0.0），再改 `.github/workflows/installer-test.yml` 里的提交号。
- 试装：推 `installer` 分支，GitHub 会用同一个脚本打一遍，在真 Windows、苹果芯片 Mac、Intel Mac 上装好、七章逐个打开、再卸载。
- 存档：Windows 在 `%APPDATA%\QiHuanDao`，Mac 在 `~/Library/Application Support/QiHuanDao`。卸载、装新版都不会动它。和网页版的进度不通用。
- 没有买开发者证书，所以第一次打开系统会拦一下。Windows：点「更多信息」→「仍要运行」。Mac：点「完成」，再去「系统设置 → 隐私与安全性」点「仍要打开」。
- SSD 上不能覆盖、不能删旧安装包：重打同一版前，先把旧的挪到 `_claude_临时/可以删掉/`。
