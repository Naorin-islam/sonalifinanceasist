# Stops only the processes that start.ps1 started. Ollama and the installed PostgreSQL service keep running.
$Root = (Resolve-Path "$PSScriptRoot\..\..").Path
. "$PSScriptRoot\common.ps1"
$PidDir = "$Root\.local\pids"
foreach ($n in 'frontend', 'backend', 'qdrant', 'redis') {
    $f = "$PidDir\$n.pid"
    if (-not (Test-Path $f)) { continue }
    $id, $ticks = (Get-Content $f).Trim() -split ' '
    $p = Get-Process -Id $id -ErrorAction SilentlyContinue
    if ($p -and "$($p.StartTime.Ticks)" -eq $ticks) {   # same process, not a reused id
        & taskkill.exe /PID $id /T /F | Out-Null
        Write-Host "  $n stopped"
    }
    Remove-Item $f
}
if (Test-Path "$Root\.local\pgdata\postmaster.pid") { & "$(Get-PgBin "$Root\.local\pgdata")\pg_ctl.exe" stop -D "$Root\.local\pgdata" -m fast | Out-Null; Write-Host '  postgres stopped' }
Write-Host 'Done.'
