$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
function Alert([string]$Text) { [void][Windows.Forms.MessageBox]::Show($Text,'QM Voice Studio V2') }
$mutex = New-Object System.Threading.Mutex($false,'Local\QMVoiceStudioV2Launcher')
$locked = $false
try {
    try { $locked = $mutex.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $locked = $true }
    if (!$locked) { Alert 'Studio is already starting or running. Open http://127.0.0.1:8770 when ready.'; return }
    $url = 'http://127.0.0.1:8770'
    $client = New-Object Net.Sockets.TcpClient
    try { $client.Connect('127.0.0.1',8770); $occupied = $true } catch { $occupied = $false } finally { $client.Dispose() }
    if ($occupied) { throw 'Port 8770 is already in use. Close the other service before launching.' }
    $wsl = "$env:WINDIR\System32\wsl.exe"
    if (Test-Path "$env:WINDIR\Sysnative\wsl.exe") { $wsl = "$env:WINDIR\Sysnative\wsl.exe" }
    & $wsl -d Ubuntu-24.04 -u root --exec bash -c 'if ! docker info >/dev/null 2>&1; then if test "$(ps -p 1 -o comm=)" = systemd; then systemctl start docker; else service docker start; fi; fi'
    if ($LASTEXITCODE -ne 0) { throw 'Docker startup failed.' }
    $log = Join-Path $PSScriptRoot 'runtime.log'
    $errLog = Join-Path $PSScriptRoot 'runtime-error.log'
    $p = Start-Process -FilePath $wsl -ArgumentList '-d Ubuntu-24.04 --cd ~ --exec bash .local/share/qm-voice-studio-v2/windows-run.sh' -WindowStyle Hidden -RedirectStandardOutput $log -RedirectStandardError $errLog -PassThru
    $ready = $false
    for ($i=0; $i -lt 180; $i++) {
        $p.Refresh()
        if ($p.HasExited) { throw "Studio exited. See $log and $errLog" }
        try {
            $h = Invoke-RestMethod -Uri "$url/api/health" -TimeoutSec 2 -ErrorAction Stop
            if ($h.status -eq 'ready' -and (Select-String -Path $log -SimpleMatch 'STUDIO READY:' -Quiet)) { $ready = $true; break }
        } catch { }
        Start-Sleep -Seconds 1
    }
    if ($ready) { Start-Process $url } else { Alert "Startup is taking longer than expected. Review $log and $errLog. No containers were forcibly stopped. Use Exit Studio when ready." }
    $p.WaitForExit()
    if ($p.ExitCode -ne 0) { Alert "Studio exited with code $($p.ExitCode). See $log and $errLog" }
} catch { Alert ([string]$_) } finally { if ($locked) { $mutex.ReleaseMutex() }; $mutex.Dispose() }
