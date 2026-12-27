param([ValidateSet('english','telugu','mixed')][string]$Edition='mixed', [ValidateSet('auto','cpu','cuda')][string]$Compute='auto')
$ErrorActionPreference = 'Stop'
try {
    $arch = if ($env:PROCESSOR_ARCHITEW6432) { $env:PROCESSOR_ARCHITEW6432 } else { $env:PROCESSOR_ARCHITECTURE }
    if ($arch -ne 'AMD64') { throw 'This beta targets AMD64 Windows only.' }
    $wsl = "$env:WINDIR\System32\wsl.exe"
    # A 32-bit installer may invoke a 32-bit PowerShell process.
    if (Test-Path "$env:WINDIR\Sysnative\wsl.exe") { $wsl = "$env:WINDIR\Sysnative\wsl.exe" }
    if (!(Test-Path $wsl)) { throw 'WSL unavailable. See README.md.' }
    $list = (& $wsl --list --verbose | Out-String).Replace([string][char]0,'')
    if ($LASTEXITCODE -ne 0 -or $list -notmatch '(?m)^\s*\*?\s*Ubuntu-24\.04\s+.+\s+2\s*$') { throw 'A configured Ubuntu-24.04 WSL2 distribution is required. See README.md.' }
    $linuxPath = (& $wsl -d Ubuntu-24.04 --exec wslpath -a -u $PSScriptRoot | Out-String).Trim()
    if ($LASTEXITCODE -ne 0 -or !$linuxPath.StartsWith('/')) { throw 'Cannot resolve the installation directory inside WSL.' }
    & $wsl -d Ubuntu-24.04 --exec bash "$linuxPath/install-runtime.sh" $Edition $Compute
    if ($LASTEXITCODE -ne 0) { throw "Runtime preparation failed ($LASTEXITCODE)." }
    exit 0
} catch {
    Write-Host $_ -ForegroundColor Red
    Read-Host 'Press Enter to close this console'
    exit 1
}
