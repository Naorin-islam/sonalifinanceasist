# Shared helpers for setup.ps1, start.ps1 and stop.ps1.

function Test-Port([int]$Port) {
    $c = New-Object Net.Sockets.TcpClient
    try { return $c.ConnectAsync('127.0.0.1', $Port).Wait(700) -and $c.Connected } catch { return $false } finally { $c.Close() }
}

# The bin folder of an installed PostgreSQL (15 or newer). A data folder only opens with the major version that
# created it, so once .local\pgdata exists that version is required.
function Get-PgBin([string]$DataDir) {
    $need = $null
    if (Test-Path "$DataDir\PG_VERSION") { $need = (Get-Content "$DataDir\PG_VERSION" -TotalCount 1).Trim() }
    $found = Get-ChildItem "$env:ProgramFiles\PostgreSQL" -Directory -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match '^\d+$' -and [int]$_.Name -ge 15 -and (Test-Path "$($_.FullName)\bin\initdb.exe") } |
        Where-Object { -not $need -or $_.Name -eq $need } |
        Sort-Object { [int]$_.Name } -Descending | Select-Object -First 1
    if ($found) { return "$($found.FullName)\bin" }
    if ($need) { throw "PostgreSQL $need is needed to open .local\pgdata, but it was not found in $env:ProgramFiles\PostgreSQL" }
    throw "PostgreSQL 15 or newer was not found in $env:ProgramFiles\PostgreSQL. Install it from https://www.postgresql.org/download/windows/"
}
