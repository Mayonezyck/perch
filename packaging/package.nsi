Unicode True
Target amd64-unicode
RequestExecutionLevel user
!include "MUI2.nsh"
!include "LogicLib.nsh"
Name "Perch"
OutFile "..\dist\Perch-Windows.exe"
InstallDir "$LOCALAPPDATA\Programs\Perch"
BrandingText "Perch   /   Desktop birdwatching"
VIProductVersion "0.2.0.0"
VIAddVersionKey /LANG=1033 "ProductName" "Perch"
VIAddVersionKey /LANG=1033 "FileDescription" "Perch desktop birdwatching playtest"
VIAddVersionKey /LANG=1033 "ProductVersion" "0.2.0"
VIAddVersionKey /LANG=1033 "FileVersion" "0.2.0"
VIAddVersionKey /LANG=1033 "LegalCopyright" "Perch and its contributors"
SetCompressor /SOLID lzma
SetCompressorDictSize 16
!define MUI_WELCOMEFINISHPAGE_BITMAP "wizard.bmp"
!define MUI_UNWELCOMEFINISHPAGE_BITMAP "wizard.bmp"
!define MUI_ICON "win\Perch.ico"
!define MUI_UNICON "win\Perch.ico"
!define MUI_ABORTWARNING
!define MUI_WELCOMEPAGE_TITLE "Perch  0.2.0"
!define MUI_WELCOMEPAGE_TEXT "A tiny birdwatching widget for your desktop.$\r$\n$\r$\nThis preview installs for your Windows account and adds Perch to the Start menu. It includes its own runtime. No Perch account or administrator access is required.$\r$\n$\r$\nChoose a city, allow approximate location, or try an offline morning in Rochester. Live watches use public map, bird and weather services.$\r$\n$\r$\nYour journal stays on this device."
!define MUI_WELCOMEPAGE_BUTTON "Install"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_TITLE "Ready to watch"
!define MUI_FINISHPAGE_TEXT "Try Practice offline for a quick visit. Click a bird to log it, drag the scene to move it, or right-click for controls.$\r$\n$\r$\nPerch is available from the Start menu. To quit, right-click the habitat and open Settings."
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "Open Perch"
!define MUI_FINISHPAGE_RUN_FUNCTION OpenPerch
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define APPKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\PerchWidget"
Function OpenPerch
  SetOutPath "$INSTDIR"
  ExecShell "open" "$SMPROGRAMS\Perch.lnk"
FunctionEnd
Section "Perch" main
  SetShellVarContext current
  SetOutPath "$INSTDIR"
  File /r "win\*.*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortCut "$SMPROGRAMS\Perch.lnk" "$INSTDIR\bin\pythonw.exe" '-B "$INSTDIR\game\launch.py"' "$INSTDIR\Perch.ico" 0 SW_SHOWNORMAL "" "Watch birds on your desktop"
  WriteRegStr HKCU "${APPKEY}" "DisplayName" "Perch"
  WriteRegStr HKCU "${APPKEY}" "DisplayVersion" "0.2.0"
  WriteRegStr HKCU "${APPKEY}" "DisplayIcon" "$INSTDIR\Perch.ico"
  WriteRegStr HKCU "${APPKEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${APPKEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${APPKEY}" "NoModify" 1
  WriteRegDWORD HKCU "${APPKEY}" "NoRepair" 1
  SectionGetSize ${main} $0
  WriteRegDWORD HKCU "${APPKEY}" "EstimatedSize" $0
SectionEnd
Section "Uninstall"
  SetShellVarContext current
  Delete "$SMPROGRAMS\Perch.lnk"
  DeleteRegKey HKCU "${APPKEY}"
  !include "remove.nsh"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
SectionEnd
