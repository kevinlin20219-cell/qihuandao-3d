; 奇幻岛 Windows 安装程序：装在当前用户名下，不用管理员密码
Unicode true
!include MUI2.nsh
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\QiHuanDao"
Name "奇幻岛"
OutFile "${OUT}"
InstallDir "$LOCALAPPDATA\Programs\QiHuanDao"
InstallDirRegKey HKCU "${KEY}" "InstallLocation"
RequestExecutionLevel user
SetCompressor lzma ; 不能用 zlib：ARM 版 makensis 压出来的数据是坏的（12-31 拆包核对发现）
BrandingText "奇幻岛 ${VER}"
VIProductVersion "${VER4}"
VIAddVersionKey /LANG=2052 "ProductName" "奇幻岛"
VIAddVersionKey /LANG=2052 "FileDescription" "奇幻岛 安装程序"
VIAddVersionKey /LANG=2052 "FileVersion" "${VER}"
VIAddVersionKey /LANG=2052 "ProductVersion" "${VER}"
VIAddVersionKey /LANG=2052 "LegalCopyright" "奇幻岛"
!define MUI_ICON "${SRCDIR}/icon.ico"
!define MUI_UNICON "${SRCDIR}/icon.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\QiHuanDao.exe"
!define MUI_FINISHPAGE_RUN_TEXT "现在就打开奇幻岛"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "SimpChinese"

Section
  SetOutPath "$INSTDIR"
  ClearErrors
  File /r /x site "${APP}/*"
  SetOutPath "$INSTDIR\resources\site"
  SetCompress off ; 游戏文件本来就压过，原样存
  File /r "${APP}/resources/site/*"
  SetCompress auto
  SetOutPath "$INSTDIR"
  IfErrors 0 +3
    MessageBox MB_ICONSTOP "没装完整。请先关掉正在运行的奇幻岛，看看磁盘还有没有 1.5 GB 空位，再装一次。" /SD IDOK
    Abort
  WriteUninstaller "$INSTDIR\uninstall.exe"
  CreateShortCut "$DESKTOP\奇幻岛.lnk" "$INSTDIR\QiHuanDao.exe"
  CreateShortCut "$SMPROGRAMS\奇幻岛.lnk" "$INSTDIR\QiHuanDao.exe"
  WriteRegStr HKCU "${KEY}" "DisplayName" "奇幻岛"
  WriteRegStr HKCU "${KEY}" "DisplayVersion" "${VER}"
  WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\QiHuanDao.exe"
  WriteRegStr HKCU "${KEY}" "Publisher" "奇幻岛"
  WriteRegStr HKCU "${KEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\uninstall.exe"'
  WriteRegStr HKCU "${KEY}" "QuietUninstallString" '"$INSTDIR\uninstall.exe" /S'
  WriteRegDWORD HKCU "${KEY}" "EstimatedSize" ${KB}
  WriteRegDWORD HKCU "${KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${KEY}" "NoRepair" 1
SectionEnd

Section "Uninstall" ; 只删自己装的文件（清单打包时生成），不整夹删；存档留着
  !include "${UNLIST}"
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$DESKTOP\奇幻岛.lnk"
  Delete "$SMPROGRAMS\奇幻岛.lnk"
  DeleteRegKey HKCU "${KEY}"
SectionEnd
