# First-time setup on Windows. No Docker, WSL or GPU needed. Safe to run again: finished steps are skipped.
# Usage: double-click setup.bat, or: powershell -ExecutionPolicy Bypass -File scripts\windows\setup.ps1 [-Python C:\path\python.exe]
param([string]$Python)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"
$Root = (Resolve-Path "$PSScriptRoot\..\..").Path
$Local = "$Root\.local"; $PgData = "$Local\pgdata"; $Py = "$Root\.venv\Scripts\python.exe"
$QdrantExe = "$Local\qdrant\qdrant.exe"
$QdrantUrl = 'https://github.com/qdrant/qdrant/releases/download/v1.20.4/qdrant-x86_64-pc-windows-msvc.zip'
$QdrantSha256 = 'd3a99b435a0f17292f93d2b7a6b953ce3529f9bc93cbfa488830bde29c08f3dc'   # of qdrant.exe
$Models = 'qwen2.5:3b', 'bge-m3'
$env:PYTHONUTF8 = '1'

function Step([string]$Text) { Write-Host "`n== $Text" -ForegroundColor Cyan }
function Confirm-Ok([string]$What) { if ($LASTEXITCODE -ne 0) { throw "$What failed (exit code $LASTEXITCODE)" } }
function New-Hex([int]$Bytes) {
    $b = New-Object byte[] $Bytes
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create(); $rng.GetBytes($b); $rng.Dispose()
    return -join ($b | ForEach-Object { $_.ToString('x2') })
}
function Get-Setting([string]$Name) {
    $line = Get-Content "$Root\.env" | Where-Object { $_ -match "^$Name=" } | Select-Object -Last 1
    if ($line) { return ($line -split '=', 2)[1].Trim() }
}

# --------------------------------------------------------------------------------------------------------------
Step '1/8 Checking required programs'
$missing = @()
try { $PgBin = Get-PgBin $PgData } catch { $missing += $_.Exception.Message }
if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) { $missing += 'Node.js 22 or newer: https://nodejs.org/' }
elseif ([int]((& node --version).TrimStart('v').Split('.')[0]) -lt 22) { $missing += 'Node.js is too old, 22 or newer is needed: https://nodejs.org/' }
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) { $missing += 'Ollama: https://ollama.com/download' }
if (-not (Test-Path $Py)) {
    if (-not $Python -and (Get-Command py.exe -ErrorAction SilentlyContinue)) {
        if ((& py.exe --list) -match '3\.12') { $Python = & py.exe -3.12 -c 'import sys; print(sys.executable)' }
    }
    if (-not $Python) {
        $Python = Get-Command python.exe -All -ErrorAction SilentlyContinue |
            Where-Object { $_.Source -notmatch 'WindowsApps' -and "$($_.Version)" -like '3.12*' } |
            Select-Object -First 1 -ExpandProperty Source
    }
    if (-not $Python) { $missing += 'Python 3.12 (not 3.13 or newer): https://www.python.org/downloads/release/python-31210/' }
}
if ($missing) { throw "Please install these first, then run setup.bat again:`n  - " + ($missing -join "`n  - ") }
# Another copy of the project on the same ports would be filled with this copy's data, so stop here instead.
if (-not (Test-Path $PgData)) {
    $busy = 5433, 6379, 6333, 8000, 5173 | Where-Object { Test-Port $_ }
    if ($busy) { throw "Port(s) $($busy -join ', ') are already in use. Stop the program using them (or the other copy of this project, with its stop.bat) and try again." }
}
Write-Host '  ok'

Step '2/8 Settings (.env)'
if (Test-Path "$Root\.env") { Write-Host '  .env already exists, not changed' }
else {
    # Values that suit a laptop with 8 GB RAM and no GPU; everything else keeps the .env.example value.
    $set = [ordered]@{
        JWT_SECRET = New-Hex 32; POSTGRES_PASSWORD = New-Hex 16; REDIS_PASSWORD = New-Hex 16
        DATABASE_URL = 'postgresql+asyncpg://sbl_app:${POSTGRES_PASSWORD}@127.0.0.1:5433/sbl_kb'
        TEST_DATABASE_URL = 'postgresql+asyncpg://sbl_app:${POSTGRES_PASSWORD}@127.0.0.1:5433/sbl_test'
        REDIS_URL = 'redis://127.0.0.1:6379/0'; QDRANT_URL = 'http://127.0.0.1:6333'; OLLAMA_BASE_URL = 'http://127.0.0.1:11434'
        LLM_MODEL = $Models[0]; LLM_NUM_CTX = 4096; LLM_MAX_TOKENS = 400; LLM_KEEP_ALIVE = '10m'
        LLM_TIMEOUT_SECONDS = 300; LLM_MAX_CONCURRENCY = 1; RERANKER_ENABLED = 'false'; RERANK_TOP_K = 3
        CONTEXT_TOKEN_BUDGET = 1200; ANSWER_CACHE_TTL = 86400; DIRECTORY_DIRECT_ANSWERS = 'true'; EXTRACTIVE_LANGUAGES = 'bn'
    }
    $lines = Get-Content "$Root\.env.example" -Encoding UTF8 | ForEach-Object {
        $name = ($_ -split '=', 2)[0]
        if ($_ -match '^[A-Z_]+=' -and $set.Contains($name)) { "$name=$($set[$name])" } else { $_ }
    }
    $lines += '', '# First dashboard account, created by setup.ps1', 'SBL_ADMIN_USERNAME=admin', "SBL_ADMIN_PASSWORD=Sbl-$(New-Hex 8)"
    [IO.File]::WriteAllLines("$Root\.env", [string[]]$lines)   # UTF-8 without BOM
    Write-Host '  .env created with new random secrets'
}

Step '3/8 Python packages'
if (-not (Test-Path $Py)) { & $Python -m venv "$Root\.venv"; Confirm-Ok 'Creating .venv' }
& $Py -m pip install --disable-pip-version-check -q -r "$Root\backend\requirements.txt" -r "$Root\backend\requirements-dev.txt" -c "$Root\backend\requirements.lock"
Confirm-Ok 'Installing Python packages'
Write-Host '  ok'

Step '4/8 Frontend packages'
if (Test-Path "$Root\frontend\node_modules\vite") { Write-Host '  already installed' }
else {
    Push-Location "$Root\frontend"
    try { & npm.cmd ci --no-audit --no-fund; Confirm-Ok 'npm ci' } finally { Pop-Location }
}

Step '5/8 Qdrant (vector database)'
if (Test-Path $QdrantExe) { Write-Host '  already installed' }
else {
    $tmp = "$Local\qdrant-download"
    New-Item -ItemType Directory -Force $tmp, "$Local\qdrant" | Out-Null
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $ProgressPreference = 'SilentlyContinue'   # the progress bar makes downloads very slow in PowerShell 5
    Invoke-WebRequest $QdrantUrl -OutFile "$tmp\qdrant.zip" -UseBasicParsing
    Expand-Archive "$tmp\qdrant.zip" $tmp -Force
    if ((Get-FileHash "$tmp\qdrant.exe" -Algorithm SHA256).Hash -ne $QdrantSha256) { throw 'The downloaded qdrant.exe does not have the expected checksum, so it was not installed.' }
    Move-Item "$tmp\qdrant.exe" $QdrantExe
    Remove-Item $tmp -Recurse -Force -Confirm:$false
    Write-Host '  ok'
}

Step '6/8 Database'
$pw = Get-Setting 'POSTGRES_PASSWORD'
if (-not (Test-Path "$PgData\PG_VERSION")) {
    $pwFile = "$Local\pw.tmp"
    New-Item -ItemType Directory -Force $Local | Out-Null
    [IO.File]::WriteAllText($pwFile, $pw)
    try { & "$PgBin\initdb.exe" -D $PgData -U postgres -A scram-sha-256 "--pwfile=$pwFile" -E UTF8 --locale=C | Out-Null; Confirm-Ok 'initdb' }
    finally { Remove-Item $pwFile -Force -Confirm:$false }
}
& "$PSScriptRoot\start.ps1" -ServicesOnly
$env:PGPASSWORD = $pw
$psql = "$PgBin\psql.exe"; $conn = '-h', '127.0.0.1', '-p', '5433', '-X', '-q', '-w'
$ErrorActionPreference = 'Continue'   # a failed login is expected here on the first run
$ready = "$(& $psql @conn -U sbl_app -d sbl_test -tAc 'select 1' 2>$null)"
$ErrorActionPreference = 'Stop'
if ($ready -ne '1') {
    @"
SELECT 'CREATE ROLE sbl_app LOGIN' WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'sbl_app') \gexec
ALTER ROLE sbl_app PASSWORD '$pw';
SELECT 'CREATE DATABASE sbl_kb OWNER sbl_app' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'sbl_kb') \gexec
SELECT 'CREATE DATABASE sbl_test OWNER sbl_app' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'sbl_test') \gexec
"@ | & $psql @conn -U postgres -d postgres -v ON_ERROR_STOP=1
    Confirm-Ok 'Creating the databases'
}
Push-Location "$Root\backend"
try { & $Py -m alembic upgrade head; Confirm-Ok 'Creating the tables' } finally { Pop-Location }
$admin = Get-Setting 'SBL_ADMIN_USERNAME'
$users = "$(& $psql @conn -U sbl_app -d sbl_kb -tAc 'select count(*) from admin_users')"
if ($users -eq '0') {
    if (-not $admin) { throw 'Add SBL_ADMIN_USERNAME and SBL_ADMIN_PASSWORD to .env and run setup.bat again.' }
    $env:SBL_ADMIN_PASSWORD = Get-Setting 'SBL_ADMIN_PASSWORD'
    & $Py "$Root\scripts\create_admin.py" --username $admin --role super_admin; Confirm-Ok 'Creating the dashboard account'
}
$env:PGPASSWORD = $null; $env:SBL_ADMIN_PASSWORD = $null

Step '7/8 AI models (about 3 GB the first time)'
foreach ($m in $Models) {
    if ((& ollama list) -match "^$([regex]::Escape($m))") { Write-Host "  $m already there" }
    else { & ollama pull $m; Confirm-Ok "Downloading $m" }
}

Step '8/8 Bank information (about 10 minutes without a GPU)'
if ($admin) { & $Py "$Root\scripts\load_structured_data.py" --approve $admin; Confirm-Ok 'Loading the bundled data' }

Write-Host "`nSetup finished. Double-click start.bat to open the chatbot." -ForegroundColor Green
Write-Host 'Dashboard login: SBL_ADMIN_USERNAME and SBL_ADMIN_PASSWORD at the end of the .env file.'
