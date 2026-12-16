# Starts the whole project on Windows: database, Redis-lite, Qdrant, Ollama check, backend and frontend.
# Usage: double-click start.bat, or: powershell -ExecutionPolicy Bypass -File scripts\windows\start.ps1 [-ServicesOnly] [-NoBrowser]
param([switch]$ServicesOnly, [switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path "$PSScriptRoot\..\..").Path
$Local = "$Root\.local"; $Logs = "$Local\logs"; $PidDir = "$Local\pids"
New-Item -ItemType Directory -Force $Logs, $PidDir | Out-Null
$Py = "$Root\.venv\Scripts\python.exe"
$env:PYTHONUTF8 = '1'   # Bangla files are UTF-8; Windows Python would otherwise use cp1252

function Test-Port([int]$Port) {
    $c = New-Object Net.Sockets.TcpClient
    try { return $c.ConnectAsync('127.0.0.1', $Port).Wait(700) -and $c.Connected } catch { return $false } finally { $c.Close() }
}
function Start-Part([string]$Name, [int]$Port, [string]$Exe, [string]$Arguments, [string]$Dir, [int]$Wait = 60) {
    if (Test-Port $Port) { Write-Host "  $Name already running (port $Port)"; return }
    $p = Start-Process -FilePath $Exe -ArgumentList $Arguments -WorkingDirectory $Dir -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput "$Logs\$Name.log" -RedirectStandardError "$Logs\$Name.err.log"
    "$($p.Id) $($p.StartTime.Ticks)" | Out-File "$PidDir\$Name.pid" -Encoding ascii
    for ($i = 0; $i -lt $Wait; $i++) {
        if (Test-Port $Port) { Write-Host "  $Name started (port $Port)"; return }
        if ($p.HasExited) { break }
        Start-Sleep 1
    }
    throw "$Name did not start. See $Logs\$Name.err.log"
}

Write-Host 'Starting Sonali Finance Assistant...'
# 1. PostgreSQL: the project's own data folder on port 5433 (the installed PostgreSQL service is not touched)
if (Test-Port 5433) { Write-Host '  postgres already running (port 5433)' }
else {
    $PgCtl = Get-ChildItem 'C:\Program Files\PostgreSQL\18\bin\pg_ctl.exe' -ErrorAction SilentlyContinue
    if (-not $PgCtl) { throw 'PostgreSQL 18 was not found in C:\Program Files\PostgreSQL\18' }
    $a = "start -w -D `"$Local\pgdata`" -l `"$Logs\postgres.log`" -o `"-p 5433 -c listen_addresses=127.0.0.1 -c shared_buffers=64MB -c max_connections=40`""
    $p = Start-Process $PgCtl.FullName -ArgumentList $a -WindowStyle Hidden -PassThru
    for ($i = 0; $i -lt 60 -and -not (Test-Port 5433); $i++) { Start-Sleep 1 }
    if (-not (Test-Port 5433)) { throw "PostgreSQL did not start. See $Logs\postgres.log" }
    Write-Host '  postgres started (port 5433)'
}
# 2. Redis-lite and Qdrant
Start-Part 'redis' 6379 $Py "`"$PSScriptRoot\redis_lite.py`"" $Root
$env:QDRANT__SERVICE__HOST = '127.0.0.1'
$env:QDRANT__STORAGE__STORAGE_PATH = "$Local\qdrant\storage"
$env:QDRANT__STORAGE__SNAPSHOTS_PATH = "$Local\qdrant\snapshots"
$env:QDRANT__TELEMETRY_DISABLED = 'true'
Start-Part 'qdrant' 6333 "$Local\qdrant\qdrant.exe" '--disable-telemetry' "$Local\qdrant"
# 3. Ollama (normally already running in the background)
if (-not (Test-Port 11434)) { Start-Part 'ollama' 11434 (Get-Command ollama).Source 'serve' $Root }
else { Write-Host '  ollama already running (port 11434)' }

if (-not $ServicesOnly) {
    # 4. Application
    Start-Part 'backend' 8000 $Py '-m uvicorn app.main:app --host 127.0.0.1 --port 8000' "$Root\backend" 120
    Start-Part 'frontend' 5173 (Get-Command node).Source 'node_modules\vite\bin\vite.js --host 127.0.0.1 --port 5173 --strictPort' "$Root\frontend"
    Write-Host "`nReady:`n  Chat:      http://localhost:5173/`n  Dashboard: http://localhost:5173/admin  (login: SBL_ADMIN_USERNAME / SBL_ADMIN_PASSWORD in .env)"
    Write-Host 'To stop: stop.bat'
    if (-not $NoBrowser) { Start-Process 'http://localhost:5173/' }
}
