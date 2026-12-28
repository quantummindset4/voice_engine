param([ValidateSet('english','telugu','mixed')][string]$Edition='mixed', [ValidateSet('auto','cpu','cuda')][string]$Compute='auto', [switch]$Resume)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
function Ask($message) { return [Windows.Forms.MessageBox]::Show($message,'QM Voice Studio',[Windows.Forms.MessageBoxButtons]::YesNo) -eq 'Yes' }
function Notice($message) { [void][Windows.Forms.MessageBox]::Show($message,'QM Voice Studio') }
function Clean($value) { return (($value | Out-String).Replace([string][char]0,'')).Trim() }
function Check($stage) { if ($LASTEXITCODE -ne 0) { throw "$stage failed (exit $LASTEXITCODE)." } }
function TokenDialog {
 $f=New-Object Windows.Forms.Form; $f.Text='Telugu model access'; $f.Width=490; $f.Height=210; $f.StartPosition='CenterScreen'
 $l=New-Object Windows.Forms.Label; $l.Text='Request access to ai4bharat/IndicF5, then enter your Hugging Face read token.'; $l.SetBounds(15,15,440,40); $f.Controls.Add($l)
 $t=New-Object Windows.Forms.TextBox; $t.UseSystemPasswordChar=$true; $t.SetBounds(15,60,440,25); $f.Controls.Add($t)
 $b=New-Object Windows.Forms.Button; $b.Text='Continue'; $b.SetBounds(350,100,105,30); $b.DialogResult='OK'; $f.Controls.Add($b); $f.AcceptButton=$b
 $link=New-Object Windows.Forms.LinkLabel; $link.Text='Request model access'; $link.SetBounds(15,105,200,25); $link.add_LinkClicked({Start-Process 'https://huggingface.co/ai4bharat/IndicF5'}); $f.Controls.Add($link)
 try { if ($f.ShowDialog() -ne 'OK' -or $t.Text -notmatch '^hf_[A-Za-z0-9]+$') { throw 'A valid Hugging Face read token is required.' }; return $t.Text } finally { $f.Dispose() }
}
function RequestRestart {
 if ($Resume) { throw 'WSL still requires a restart after automatic continuation. Restart and rerun Setup manually.' }
 $key='HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce'
 $exe="$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe"
 $cmd='"{0}" -NoProfile -ExecutionPolicy RemoteSigned -File "{1}" -Edition {2} -Compute {3} -Resume' -f $exe,$PSCommandPath,$Edition,$Compute
 if ($cmd.Length -gt 260) { throw 'Automatic restart command exceeds Windows RunOnce limit. Restart and rerun Setup.' }
 if (!(Ask 'Windows must restart. Resume this setup automatically at your next sign-in?')) { throw 'Restart Windows and rerun Setup manually.' }
 New-Item -Path $key -Force | Out-Null
 New-ItemProperty -Path $key -Name 'QMVoiceStudioV2Resume' -Value $cmd -PropertyType String -Force | Out-Null
 Notice 'Setup will continue at your next sign-in. Save your work and restart Windows.'
 exit 3010
}
function PublishShortcuts {
 $shell=New-Object -ComObject WScript.Shell
 $desktop=[Environment]::GetFolderPath('DesktopDirectory')
 $menu=Join-Path ([Environment]::GetFolderPath('Programs')) 'QM Voice Studio V2'
 New-Item -ItemType Directory -Path $menu -Force | Out-Null
 foreach ($dir in @($desktop,$menu)) {
   $link=$shell.CreateShortcut((Join-Path $dir 'QM Voice Studio V2.lnk'))
   $link.TargetPath="$env:WINDIR\System32\wscript.exe"
   $link.Arguments='"' + (Join-Path $PSScriptRoot 'launch.vbs') + '"'
   $link.IconLocation=(Join-Path $PSScriptRoot 'icon.ico') + ',0'
   $link.WorkingDirectory=$PSScriptRoot
   $link.Save()
 }
}
$log=Join-Path $PSScriptRoot 'setup.log'
$transcribing=$false
try {
 Start-Transcript -Path $log -Append | Out-Null; $transcribing=$true
 $arch=if ($env:PROCESSOR_ARCHITEW6432) {$env:PROCESSOR_ARCHITEW6432} else {$env:PROCESSOR_ARCHITECTURE}
 if ($arch -ne 'AMD64') { throw 'AMD64 Windows required.' }
 $os=Get-CimInstance Win32_OperatingSystem
 if ([int]$os.BuildNumber -lt 22000) { throw 'Windows 11 required for this beta.' }
 $ram=(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory
 if ($ram -lt 15GB) { throw 'This beta requires a 16 GB class computer.' }
 $drive=Get-PSDrive -Name ([IO.Path]::GetPathRoot($env:LOCALAPPDATA).Substring(0,1))
 $need=if ($Edition -eq 'mixed') {60GB} else {35GB}
 if ($drive.Free -lt $need -and !(Ask 'Free space is below the fresh-install budget. Continue only if reusing existing resources?')) { throw 'Insufficient installation storage.' }
 $wsl="$env:WINDIR\System32\wsl.exe"; if (Test-Path "$env:WINDIR\Sysnative\wsl.exe") {$wsl="$env:WINDIR\Sysnative\wsl.exe"}
 if (!(Ask 'Setup will prepare Ubuntu and Docker, grant the Linux user Docker administrative access, and download missing resources. Continue?')) { throw 'Setup cancelled.' }
 $list=''; if (Test-Path $wsl) { $list=Clean (& $wsl --list --verbose) }
 if ($list -notmatch '(?m)^\s*\*?\s*Ubuntu-24\.04\s+.+\s+2\s*$') {
   if ($list -match '(?m)^\s*\*?\s*Ubuntu-24\.04\s+.+\s+1\s*$') { & $wsl --set-version Ubuntu-24.04 2; Check 'WSL2 conversion' }
   else {
     $p=Start-Process -FilePath $wsl -ArgumentList '--install --no-distribution' -Verb RunAs -Wait -PassThru
     if ($p.ExitCode -notin @(0,3010)) { throw "WSL installation failed ($($p.ExitCode))." }
     if ($p.ExitCode -eq 3010) { RequestRestart }
     & $wsl --install -d Ubuntu-24.04 --no-launch; if ($LASTEXITCODE -eq 3010) { RequestRestart }; Check 'Ubuntu installation (restart Windows and retry if required)'
   }
 }
 $list=Clean (& $wsl --list --verbose); Check 'WSL listing'
 if ($list -notmatch '(?m)^\s*\*?\s*Ubuntu-24\.04\s+.+\s+2\s*$') { throw 'Ubuntu WSL2 is not ready. Restart Windows and retry Setup.' }
 $path=Clean (& $wsl -d Ubuntu-24.04 --exec wslpath -a -u $PSScriptRoot); Check 'Setup path resolution'
 if (!$path.StartsWith('/')) { throw 'Invalid WSL path.' }
 $u=Clean (& $wsl -d Ubuntu-24.04 --exec id -un); Check 'Ubuntu initialization'
 if ($u -eq 'root') {
   & $wsl -d Ubuntu-24.04 -u root --exec bash "$path/create-user.sh"; Check 'Linux user creation'
   & $wsl --manage Ubuntu-24.04 --set-default-user qmstudio; Check 'Default Linux user configuration (current WSL required)'
   $u=Clean (& $wsl -d Ubuntu-24.04 --exec id -un); Check 'Linux user verification'
 }
 if ($u -notmatch '^[a-z_][a-z0-9_-]*$' -or $u -eq 'root') { throw 'A normal Linux user is required.' }
 & $wsl -d Ubuntu-24.04 -u root --exec bash "$path/bootstrap.sh" $u; Check 'Docker preparation'
 & $wsl -d Ubuntu-24.04 --exec docker info; Check 'Docker user access'
 & $wsl -d Ubuntu-24.04 --exec free -h
 $gpu=@(Get-CimInstance Win32_VideoController | Where-Object {$_.Name -match 'NVIDIA'})
 if ($Compute -eq 'auto' -and $gpu.Count -eq 0) { $Compute='cpu' }
 if ($Compute -eq 'cuda' -and $gpu.Count -eq 0) { throw 'No NVIDIA GPU detected. Select CPU or Auto.' }
 if ($Edition -ne 'english') {
   $previousPreference = $ErrorActionPreference
   try {
     $ErrorActionPreference = 'Continue'
     & $wsl -d Ubuntu-24.04 --exec bash "$path/check-telugu.sh"
     $teluguCode = $LASTEXITCODE
   } finally {
     $ErrorActionPreference = $previousPreference
   }
   if ($teluguCode -ne 0) { $env:HF_TOKEN=TokenDialog; $env:WSLENV=(@($env:WSLENV,'HF_TOKEN/u') | Where-Object {$_}) -join ':' }
 }
 & $wsl -d Ubuntu-24.04 --exec bash "$path/install-runtime.sh" $Edition $Compute; Check 'AI runtime preparation'
 PublishShortcuts
 if ($Resume) { Notice 'Setup completed. Launch QM Voice Studio V2 from your desktop.' }
 exit 0
} catch { Notice ("Setup did not complete: " + $_.Exception.Message + "`nLog: $log"); exit 1 }
finally { Remove-Item Env:HF_TOKEN -ErrorAction SilentlyContinue; if ($transcribing) {Stop-Transcript | Out-Null} }
