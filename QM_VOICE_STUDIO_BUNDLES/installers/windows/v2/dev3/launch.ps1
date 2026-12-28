$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms

function Alert([string]$Text) {
    [void][Windows.Forms.MessageBox]::Show(
        $Text, 'QM Voice Studio V2'
    )
}

$url = 'http://127.0.0.1:8770'
$log = Join-Path $PSScriptRoot 'runtime.log'
$errLog = Join-Path $PSScriptRoot 'runtime-error.log'
$launcherLog = Join-Path $PSScriptRoot 'launcher.log'

$mutex = New-Object System.Threading.Mutex(
    $false,'Local\QMVoiceStudioV2Launcher'
)

$locked = $false
$failure = $null

try {
    try {
        $h = Invoke-RestMethod -Uri "$url/api/health" -TimeoutSec 2
        if ($h.status -eq 'ready') {
            Start-Process $url
            return
        }
    } catch {}

    try {
        $locked = $mutex.WaitOne(0)
    } catch [System.Threading.AbandonedMutexException] {
        $locked = $true
    }

    if (!$locked) {
        $failure = 'Another launcher is active. Please wait for startup to complete.'
        return
    }

    Set-Content $launcherLog "Startup: $(Get-Date)"

    $client = New-Object Net.Sockets.TcpClient

    try {
        $client.Connect('127.0.0.1',8770)
        $occupied = $true
    } catch {
        $occupied = $false
    } finally {
        $client.Dispose()
    }

    if ($occupied) {
        throw 'Port 8770 is already in use.'
    }

    $wsl = "$env:WINDIR\System32\wsl.exe"

    if (Test-Path "$env:WINDIR\Sysnative\wsl.exe") {
        $wsl = "$env:WINDIR\Sysnative\wsl.exe"
    }

    Add-Content $launcherLog 'Checking Docker'

    $oldPreference = $ErrorActionPreference

    try {
        $ErrorActionPreference = 'Continue'

        & $wsl -d Ubuntu-24.04 -u root --exec docker info 2>$null | Out-Null

        $dockerCode = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $oldPreference
    }

    if ($dockerCode -ne 0) {
        Add-Content $launcherLog 'Starting Docker'

        $path = ((& $wsl -d Ubuntu-24.04 --exec wslpath -a -u $PSScriptRoot | Out-String).Replace([string][char]0,'')).Trim()

        if (!$path.StartsWith('/')) {
            throw 'Invalid WSL setup path.'
        }

        & $wsl -d Ubuntu-24.04 -u root --exec bash "$path/start-docker.sh"

        if ($LASTEXITCODE -ne 0) {
            throw 'Docker startup failed.'
        }
    }

    Add-Content $launcherLog 'Starting Studio runtime'

    $p = Start-Process `
        -FilePath $wsl `
        -ArgumentList '-d Ubuntu-24.04 --cd ~ --exec bash .local/share/qm-voice-studio-v2/windows-run.sh' `
        -WindowStyle Hidden `
        -RedirectStandardOutput $log `
        -RedirectStandardError $errLog `
        -PassThru

    $ready = $false
    $deadline = (Get-Date).AddMinutes(10)

    while (!$ready) {
        $p.Refresh()

        if ($p.HasExited) {
            throw "Studio exited. See $log and $errLog"
        }

        try {
            $h = Invoke-RestMethod `
                -Uri "$url/api/health" `
                -TimeoutSec 2 `
                -ErrorAction Stop

            if ($h.status -eq 'ready' -and
                (Select-String -Path $log -SimpleMatch 'STUDIO READY:' -Quiet)) {

                $ready = $true
                break
            }
        } catch {}

        if ((Get-Date) -ge $deadline) {
            throw "Studio startup timed out. See $log and $errLog. If the runtime is still starting, wait before retrying."
        }

        Start-Sleep -Seconds 1
    }

    Add-Content $launcherLog 'Studio ready'
    Start-Process $url

    $p.WaitForExit()

    if ($p.ExitCode -ne 0) {
        throw "Studio exited with code $($p.ExitCode). See $log and $errLog"
    }

    Add-Content $launcherLog 'Studio stopped normally'

} catch {
    $failure = [string]$_

    try {
        Add-Content $launcherLog $failure
    } catch {}

} finally {
    if ($locked) {
        $mutex.ReleaseMutex()
    }

    $mutex.Dispose()

    if ($failure) {
        Alert $failure
    }
}
