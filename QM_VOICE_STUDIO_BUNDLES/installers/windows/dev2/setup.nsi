Unicode True
!include "MUI2.nsh"
!include "nsDialogs.nsh"
!include "LogicLib.nsh"
Name "QM Voice Studio V2 - Windows development beta"
OutFile "QM_Voice_Studio_V2_Windows_Dev2_Setup.exe"
InstallDir "$LOCALAPPDATA\QMVoiceStudioV2"
RequestExecutionLevel user
Icon "icon.ico"
ShowInstDetails show
Var EditionBox
Var ComputeBox
Var Edition
Var Compute
!insertmacro MUI_PAGE_WELCOME
Page custom OptionsCreate OptionsLeave
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Function OptionsCreate
  nsDialogs::Create 1018
  Pop $0
  ${If} $0 == error
    Abort
  ${EndIf}
  ${NSD_CreateLabel} 0 0 100% 23u "Setup prepares Ubuntu WSL2 and Docker automatically. Internet and administrator approval may be required."
  Pop $0
  ${NSD_CreateLabel} 0 30u 100% 12u "Language edition"
  Pop $0
  ${NSD_CreateDropList} 0 44u 100% 60u ""
  Pop $EditionBox
  ${NSD_CB_AddString} $EditionBox "english"
  ${NSD_CB_AddString} $EditionBox "telugu"
  ${NSD_CB_AddString} $EditionBox "mixed"
  ${NSD_CB_SelectString} $EditionBox "mixed"
  ${NSD_CreateLabel} 0 70u 100% 12u "Compute mode (auto recommended)"
  Pop $0
  ${NSD_CreateDropList} 0 84u 100% 60u ""
  Pop $ComputeBox
  ${NSD_CB_AddString} $ComputeBox "auto"
  ${NSD_CB_AddString} $ComputeBox "cpu"
  ${NSD_CB_AddString} $ComputeBox "cuda"
  ${NSD_CB_SelectString} $ComputeBox "auto"
  nsDialogs::Show
FunctionEnd
Function OptionsLeave
  ${NSD_GetText} $EditionBox $Edition
  ${NSD_GetText} $ComputeBox $Compute
FunctionEnd
Section
  SetOutPath "$INSTDIR"
  File "qm-voice-studio-portable-v2-dev1.tar.gz"
  File "qm-voice-studio-portable-v2-dev1.tar.gz.sha256"
  File "setup.ps1"
  File "bootstrap.sh"
  File "launch.ps1"
  File "launch.vbs"
  File "install-runtime.sh"
  File "windows-run.sh"
  File "icon.ico"
  File "README.md"
  DetailPrint "Preparing common runtime inside WSL. Follow the console prompts."
  ClearErrors
  ExecWait '"$SYSDIR\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy RemoteSigned -File "$INSTDIR\setup.ps1" -Edition $Edition -Compute $Compute' $0
  ${If} ${Errors}
  ${OrIf} $0 != 0
    MessageBox MB_ICONSTOP "Runtime preparation did not complete. See setup.log and README in $INSTDIR. Retry Setup after resolving the prerequisite."
    SetErrorLevel 1
    Abort
  ${EndIf}
  SetShellVarContext current
  CreateDirectory "$SMPROGRAMS\QM Voice Studio V2"
  CreateShortCut "$DESKTOP\QM Voice Studio V2.lnk" "$SYSDIR\wscript.exe" '"$INSTDIR\launch.vbs"' "$INSTDIR\icon.ico" 0
  CreateShortCut "$SMPROGRAMS\QM Voice Studio V2\QM Voice Studio V2.lnk" "$SYSDIR\wscript.exe" '"$INSTDIR\launch.vbs"' "$INSTDIR\icon.ico" 0
  DetailPrint "Runtime preparation passed. Launch QM Voice Studio V2 from your desktop."
SectionEnd
