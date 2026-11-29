param(
    [string]$BindHost = "127.0.0.1",
    [int]$Port = 8000,
    [string]$AllowedHosts = "127.0.0.1,localhost,.ngrok-free.app,.ngrok.io",
    [string]$CsrfTrustedOrigins = "https://*.ngrok-free.app,https://*.ngrok.io",
    [string]$RedisHost = "127.0.0.1",
    [int]$RedisPort = 6379,
    [string]$ChannelLayer = "inmemory"
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$runDir = Join-Path $projectRoot ".run"
$pidFile = Join-Path $runDir "daphne.pid"

if (-not (Test-Path $runDir)) {
    New-Item -ItemType Directory -Path $runDir | Out-Null
}

Set-Location $projectRoot

$pythonPath = Join-Path $projectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $pythonPath)) {
    throw "Python virtual environment not found at .venv. Create and activate .venv first."
}

$ngrokExe = ""
$ngrokCmd = Get-Command ngrok -ErrorAction SilentlyContinue
if ($ngrokCmd) {
    $ngrokExe = $ngrokCmd.Source
}

if (-not $ngrokExe) {
    $wingetLinkPath = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Links\ngrok.exe"
    if (Test-Path $wingetLinkPath) {
        $ngrokExe = $wingetLinkPath
    }
}

if (-not $ngrokExe) {
    $wingetPackagePath = Get-ChildItem -Path (Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Packages") -Recurse -Filter "ngrok.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($wingetPackagePath) {
        $ngrokExe = $wingetPackagePath.FullName
    }
}

if (-not $ngrokExe) {
    throw "ngrok is not installed or not in PATH. Install ngrok and run: ngrok config add-authtoken <TOKEN>"
}

if ($ChannelLayer -ieq "redis") {
    Write-Host "[1/4] Checking Redis on $RedisHost`:$RedisPort..."
    & $pythonPath -c "import redis; redis.Redis(host='$RedisHost', port=$RedisPort, db=0, socket_connect_timeout=2).ping(); print('REDIS_OK')"
    if ($LASTEXITCODE -ne 0) {
        throw "Redis is not reachable. Start Redis locally (or set RedisHost/RedisPort to your Redis server)."
    }
}
else {
    Write-Host "[1/4] Using in-memory channel layer (Redis not required)."
}

Write-Host "[2/4] Starting Daphne ASGI server..."
$env:DJANGO_SETTINGS_MODULE = 'koohat_site.settings'
$env:DJANGO_DEBUG = 'True'
$env:DJANGO_ALLOWED_HOSTS = $AllowedHosts
$env:DJANGO_CSRF_TRUSTED_ORIGINS = $CsrfTrustedOrigins
$env:DJANGO_CHANNEL_LAYER = $ChannelLayer
$env:REDIS_HOST = $RedisHost
$env:REDIS_PORT = [string]$RedisPort

$serverProcess = Start-Process -FilePath $pythonPath -ArgumentList "-m", "daphne", "-b", $BindHost, "-p", $Port, "koohat_site.asgi:application" -WorkingDirectory $projectRoot -PassThru
$serverProcess.Id | Out-File -FilePath $pidFile -Encoding utf8

Start-Sleep -Seconds 2
if ($serverProcess.HasExited) {
    throw "Daphne failed to start. Check server logs."
}

Write-Host "[3/4] Server started (PID: $($serverProcess.Id))."
Write-Host "[4/4] Starting ngrok tunnel..."
Write-Host "Share the HTTPS URL shown by ngrok with players."
Write-Host "To stop everything later run: .\scripts\stop_public_server.ps1"

try {
    & $ngrokExe http "http://$BindHost`:$Port"
}
finally {
    if (Test-Path $pidFile) {
        $pidValue = Get-Content $pidFile -ErrorAction SilentlyContinue
        if ($pidValue) {
            Stop-Process -Id ([int]$pidValue) -Force -ErrorAction SilentlyContinue
        }
        Remove-Item $pidFile -Force -ErrorAction SilentlyContinue
    }
}
