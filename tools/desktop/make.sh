#!/bin/bash
# 打桌面安装包（在 Linux 上打，三个平台都行）。一步一步跑，每步几分钟以内：
#   make.sh tools            准备工具（只要一次）
#   make.sh site <提交号>     取公网那一版的 site
#   make.sh win|mac-arm64|mac-x64 <输出文件夹>
# 工作文件夹 $W（默认 ~/qhd_desktop），要 3 GB 空位。没有买证书，所以第一次打开系统会提醒，见 README.md
set -e
D=$(cd "$(dirname "$0")" && pwd); W=${W:-$HOME/qhd_desktop}; mkdir -p "$W/bin"; cd "$W"
EV=45.8.3; VER=$(node -p "require('$D/app/package.json').version"); N=v${VER%%.*}
A=$(uname -m); case $A in aarch64) DA=arm64; UB=http://ports.ubuntu.com/ubuntu-ports;; *) DA=amd64; UB=http://archive.ubuntu.com/ubuntu;; esac
export PATH="$W/bin:$PATH" NSISDIR="$W/deb/usr/share/nsis"
case $1 in
tools)
  npm init -y >/dev/null; npm i --no-audit --no-fund --silent @electron/packager@20.3.1
  curl -fsSL https://github.com/indygreg/apple-platform-rs/releases/download/apple-codesign%2F0.29.0/apple-codesign-0.29.0-$A-unknown-linux-musl.tar.gz | tar xz -C bin --strip-components=1
  mkdir -p deb; cd deb
  for f in n/nsis/nsis-common_3.08-2_all n/nsis/nsis_3.08-2_$DA h/hfsprogs/hfsprogs_540.1.linux3-5build1_$DA; do curl -fsSL "$UB/pool/universe/$f.deb" -o x.deb; dpkg -x x.deb .; done
  curl -fsSL "$UB/pool/main/b/bzip2/libbz2-dev_1.0.8-5build1_$DA.deb" -o x.deb; dpkg -x x.deb .; BZ=$(dirname "$(find $W/deb -name libbz2.a)"); rm -f "$BZ"/libbz2.so
  cd ..; ln -sf "$W/deb/usr/bin/makensis" bin/; ln -sf "$(find $W/deb -name 'mkfs.hfsplus' | head -1)" bin/
  rm -rf libdmg; git clone -q --depth 1 https://github.com/mozilla/libdmg-hfsplus.git libdmg
  which cmake >/dev/null || python3 -m pip install -q --user cmake; export PATH="$HOME/.local/bin:$PATH"
  (cd libdmg; cmake -S . -B b -DCMAKE_BUILD_TYPE=Release -DBZIP2_INCLUDE_DIR="$W/deb/usr/include" -DBZIP2_LIBRARIES="$BZ/libbz2.a" -DBZIP2_LIBRARY_RELEASE="$BZ/libbz2.a" -DCMAKE_EXE_LINKER_FLAGS="-L$BZ" -DCMAKE_POLICY_VERSION_MINIMUM=3.5 >/dev/null 2>&1; cmake --build b -j4 2>&1 | tail -2); cp libdmg/b/dmg/dmg libdmg/b/hfs/hfsplus bin/
  makensis -VERSION; rcodesign --version; ls bin;;
site)
  rm -rf site s.tmp; mkdir s.tmp; curl -fsSL https://codeload.github.com/kevinlin20219-cell/qihuandao-3d/tar.gz/$2 | tar xz -C s.tmp --strip-components=1 --wildcards '*/site'
  mv s.tmp/site site; rm -rf s.tmp; rm -f site/viewer.html; echo $2 > site.txt; grep -oh "$N · [0-9-]*" site/assets/main-*.js | head -1; du -sh site;;
win|mac-arm64|mac-x64)
  O=$2; P=win32; R=x64; [ $1 != win ] && { P=darwin; R=${1#mac-}; }
  rm -rf app out; cp -r "$D/app" app; cp "$D/icon.png" app/
  NODE_USE_ENV_PROXY=1 node --input-type=module -e "
import { packager } from '@electron/packager';
await packager({ dir:'app', out:'out', name:'QiHuanDao', executableName:'QiHuanDao', platform:'$P', arch:'$R', electronVersion:'$EV', asar:true, overwrite:true, quiet:true, prune:false,
  icon:'$D/icon.'+('$P'==='win32'?'ico':'icns'), appBundleId:'com.qihuandao.game', appCategoryType:'public.app-category.education', appCopyright:'奇幻岛', darwinDarkModeSupport:false,
  extendInfo:{ CFBundleDisplayName:'奇幻岛', LSHasLocalizedDisplayName:true },
  win32metadata:{ CompanyName:'奇幻岛', FileDescription:'奇幻岛', ProductName:'奇幻岛', InternalName:'QiHuanDao' } });"
  T=out/QiHuanDao-$P-$R; rm -rf "$HOME/.cache/electron"
  if [ $P = win32 ]; then
    cp -al site $T/resources/site
    (cd $T; find . -type f -printf 'Delete "$INSTDIR\\%P"\n' | tr / '\\'; find . -mindepth 1 -depth -type d -printf 'RMDir "$INSTDIR\\%P"\n' | tr / '\\') > un.nsh
    F=奇幻岛_${N}_Windows安装包.exe
    makensis -V2 -INPUTCHARSET UTF8 -DAPP="$W/$T" -DOUT="$W/o.exe" -DVER=$VER -DVER4=$VER.0 -DSRCDIR="$D" -DUNLIST="$W/un.nsh" -DKB=$(du -sk $T | cut -f1) "$D/installer.nsi"
    mv o.exe "$O/$F"
  else
    B=$T/QiHuanDao.app; cp -al site $B/Contents/Resources/site
    for l in en zh_CN zh_TW ja; do mkdir -p $B/Contents/Resources/$l.lproj; printf 'CFBundleDisplayName = "奇幻岛";\nCFBundleName = "奇幻岛";\n' > $B/Contents/Resources/$l.lproj/InfoPlist.strings; done
    rcodesign sign $B 2>&1 | tail -1
    F=奇幻岛_${N}_Mac_$([ $R = arm64 ] && echo 苹果芯片 || echo Intel芯片).dmg; S=dmgsrc; rm -rf $S chk i.hfs o.dmg; mkdir $S; mv $B $S/
    truncate -s $(($(du -sm $S | cut -f1) * 105 / 100 + 40))M i.hfs; mkfs.hfsplus -v QiHuanDao i.hfs >/dev/null
    hfsplus --symlinks clone_link i.hfs addall $S >/dev/null; # 链接要保留，不然签名失效、体积翻倍
    hfsplus i.hfs symlink Applications /Applications >/dev/null
    mkdir chk; (cd chk; hfsplus ../i.hfs extractall / . >/dev/null); rm -f chk/Applications # 解开来逐个比
    diff -r --no-dereference $S/QiHuanDao.app chk/QiHuanDao.app && echo "镜像和原文件一致，$(find chk -type f | wc -l) 个文件，$(find chk -type l | wc -l) 个链接"; rm -rf chk
    rm -rf $S; dmg build i.hfs o.dmg 2>&1 | tail -1; rm -f i.hfs; mv o.dmg "$O/$F"
  fi
  rm -rf out; ls -l "$O/$F"; sha256sum "$O/$F" | cut -c1-16;;
esac
