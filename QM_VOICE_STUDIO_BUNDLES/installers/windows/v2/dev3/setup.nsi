Unicode True
!include "MUI2.nsh"
!include "nsDialogs.nsh"
!include "LogicLib.nsh"
Name "QM Voice Studio V2 - Windows Dev3"
OutFile "QM_Voice_Studio_V2_Windows_Dev3_Setup.exe"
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
  CreateDirectory "$INSTDIR"
  GetTempFileName $1 "$INSTDIR"
  Delete "$1"
  CreateDirectory "$1"
  SetOutPath "$1"
  File "qm-voice-studio-portable-v2-dev3.tar.gz"
  File "qm-voice-studio-portable-v2-dev3.tar.gz.sha256"
  File "setup.ps1"
  File "bootstrap.sh"
  File "create-user.sh"
  File "check-telugu.sh"
  File "start-docker.sh"
  File "launch.ps1"
  File "launch.vbs"
  File "install-runtime.sh"
  File "windows-run.sh"
  File "icon.ico"
  File "README.md"
  DetailPrint "Preparing common runtime inside WSL. Follow the console prompts."
  ClearErrors
  ExecWait '"$SYSDIR\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy RemoteSigned -File "$1\setup.ps1" -Edition $Edition -Compute $Compute' $0
  ${If} ${Errors}
    MessageBox MB_ICONSTOP "Could not start setup. See $1."
    SetErrorLevel 1
    Abort
  ${EndIf}
  ${If} $0 == 3010
    DetailPrint "Restart Windows and sign in to continue setup automatically."
  ${ElseIf} $0 != 0
    MessageBox MB_ICONSTOP "Runtime preparation did not complete. See setup.log in $1. Existing launcher files are preserved."
    SetErrorLevel 1
    Abort
  ${Else}
    DetailPrint "Runtime preparation passed. Launch QM Voice Studio V2 from your desktop."
  ${EndIf}
SectionEnd
