param(
    [string]$BindHost = "127.0.0.1",
    [int]$Port = 8000,
    [string]$AllowedHosts = "127.0.0.1,localhost,.trycloudflare.com",
    [string]$CsrfTrustedOrigins = "https://*.trycloudflare.com",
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

function Test-RedisConnection {
    try {
        $nativeErrPrefSupported = Get-Variable -Name PSNativeCommandUseErrorActionPreference -ErrorAction SilentlyContinue
        if ($nativeErrPrefSupported) {
            $oldNativeErrPref = $PSNativeCommandUseErrorActionPreference
            $global:PSNativeCommandUseErrorActionPreference = $false
        }

        & $pythonPath -c "import redis; redis.Redis(host='127.0.0.1', port=6379, db=0, socket_connect_timeout=1).ping()" *> $null
        return $LASTEXITCODE -eq 0
    }
    catch {
        return $false
    }
    finally {
        if ($nativeErrPrefSupported) {
            $global:PSNativeCommandUseErrorActionPreference = $oldNativeErrPref
        }
    }
}

if ($ChannelLayer -ieq "redis") {
    Write-Host "[1/5] Checking Redis on 127.0.0.1:6379..."
    if (-not (Test-RedisConnection)) {
        Write-Host "Redis is not running. Trying to start Docker container koohat-redis..."

        if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
            throw "Redis is not running and Docker is not installed. Install/start Redis first."
        }

        $containerExists = (docker ps -a --format "{{.Names}}" | Where-Object { $_ -eq "koohat-redis" })
        if ($containerExists) {
            docker start koohat-redis | Out-Null
        }
        else {
            docker run -d --name koohat-redis -p 6379:6379 redis:7 | Out-Null
        }

        $connected = $false
        for ($i = 0; $i -lt 10; $i++) {
            Start-Sleep -Milliseconds 800
            if (Test-RedisConnection) {
                $connected = $true
                break
            }
        }

        if (-not $connected) {
            throw "Redis did not start successfully. Check Docker/Redis logs."
        }
    }
    Write-Host "Redis is available."
}
else {
    Write-Host "[1/5] Using in-memory channel layer (Redis not required)."
}

Write-Host "[2/5] Checking cloudflared..."
 $cloudflaredExe = ""
 $cloudflaredCmd = Get-Command cloudflared -ErrorAction SilentlyContinue
 if ($cloudflaredCmd) {
    $cloudflaredExe = $cloudflaredCmd.Source
 }

if (-not $cloudflaredExe) {
    $wingetLinkPath = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Links\cloudflared.exe"
    if (Test-Path $wingetLinkPath) {
        $cloudflaredExe = $wingetLinkPath
    }
}

if (-not $cloudflaredExe) {
    $wingetPackagePath = Get-ChildItem -Path (Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Packages") -Recurse -Filter "cloudflared.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($wingetPackagePath) {
        $cloudflaredExe = $wingetPackagePath.FullName
    }
}

if (-not $cloudflaredExe) {
    $standardPath = "C:\Program Files (x86)\cloudflared\cloudflared.exe"
    if (Test-Path $standardPath) {
        $cloudflaredExe = $standardPath
    }
}

if (-not $cloudflaredExe) {
    throw "cloudflared is not installed. Install Cloudflare Tunnel client and retry."
}

Write-Host "[3/5] Starting Daphne ASGI server..."
$env:DJANGO_SETTINGS_MODULE = 'koohat_site.settings'
$env:DJANGO_DEBUG = 'True'
$env:DJANGO_ALLOWED_HOSTS = $AllowedHosts
$env:DJANGO_CSRF_TRUSTED_ORIGINS = $CsrfTrustedOrigins
$env:DJANGO_CHANNEL_LAYER = $ChannelLayer
$env:REDIS_HOST = '127.0.0.1'
$env:REDIS_PORT = '6379'

$serverProcess = Start-Process -FilePath $pythonPath -ArgumentList "-m", "daphne", "-b", $BindHost, "-p", $Port, "koohat_site.asgi:application" -WorkingDirectory $projectRoot -PassThru
$serverProcess.Id | Out-File -FilePath $pidFile -Encoding utf8

Start-Sleep -Seconds 2
if ($serverProcess.HasExited) {
    throw "Daphne failed to start. Check server logs."
}

Write-Host "[4/5] Server started (PID: $($serverProcess.Id))."
Write-Host "[5/5] Starting Cloudflare tunnel..."
Write-Host "Share the HTTPS URL shown by cloudflared with players."
Write-Host "To stop everything later run: .\scripts\stop_public_server.ps1"

try {
    & $cloudflaredExe tunnel --url "http://$BindHost`:$Port"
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
