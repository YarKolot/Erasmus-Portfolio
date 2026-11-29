$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$pidFile = Join-Path (Join-Path $projectRoot ".run") "daphne.pid"

if (Test-Path $pidFile) {
    $pidValue = Get-Content $pidFile -ErrorAction SilentlyContinue
    if ($pidValue) {
        try {
            Stop-Process -Id ([int]$pidValue) -Force -ErrorAction Stop
            Write-Host "Stopped Daphne process PID=$pidValue"
        }
        catch {
            Write-Host "Could not stop PID=$pidValue (already stopped or no access)."
        }
    }
    Remove-Item $pidFile -Force -ErrorAction SilentlyContinue
}
else {
    Write-Host "No pid file found."
}

$runningDaphne = Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'powershell(\.exe)?' -and $_.CommandLine -match 'koohat_site\.asgi:application' }
foreach ($process in $runningDaphne) {
    try {
        Stop-Process -Id $process.ProcessId -Force -ErrorAction Stop
        Write-Host "Stopped extra Daphne wrapper process PID=$($process.ProcessId)"
    }
    catch {
        Write-Host "Could not stop wrapper process PID=$($process.ProcessId)"
    }
}

$cloudflaredProcesses = Get-Process -Name "cloudflared" -ErrorAction SilentlyContinue
foreach ($process in $cloudflaredProcesses) {
    try {
        Stop-Process -Id $process.Id -Force -ErrorAction Stop
        Write-Host "Stopped Cloudflare tunnel process PID=$($process.Id)"
    }
    catch {
        Write-Host "Could not stop Cloudflare process PID=$($process.Id)"
    }
}

Write-Host "Public server stop script completed."
