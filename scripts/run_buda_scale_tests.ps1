[CmdletBinding()]
param(
    [ValidateRange(1,15)]
    [int[]]$Widths = @(11,12)
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$runner = Join-Path $PSScriptRoot 'run_buda_local.ps1'
$timestamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$logDir = Join-Path $repoRoot 'logs'
$summaryDir = Join-Path $repoRoot 'artifacts'
$summaryPath = Join-Path $summaryDir ("buda-scale-summary-{0}.json" -f $timestamp)
$logPath = Join-Path $logDir ("buda-scale-{0}.log" -f $timestamp)
$rows = [System.Collections.Generic.List[object]]::new()
$transcriptStarted = $false

try {
    if (-not (Test-Path $runner)) { throw "Missing local runner: $runner" }
    New-Item -ItemType Directory -Force -Path $logDir,$summaryDir | Out-Null
    Start-Transcript -Path $logPath -Append | Out-Null
    $transcriptStarted = $true

    Write-Host 'BOINC orbit worker - automated scale test' -ForegroundColor Green
    Write-Host ('Widths: ' + ($Widths -join ', '))
    Write-Host 'Local-only. No BOINC submission, cloud compute, wallet, or key search.'

    foreach ($width in $Widths) {
        $watch = [System.Diagnostics.Stopwatch]::StartNew()
        Write-Host ''
        Write-Host ('===== START WIDTH {0} =====' -f $width) -ForegroundColor Cyan
        & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $runner -Width $width
        $exitCode = $LASTEXITCODE
        $watch.Stop()

        $row = [ordered]@{
            width = $width
            exit_code = $exitCode
            elapsed_seconds = [math]::Round($watch.Elapsed.TotalSeconds, 2)
            status = if ($exitCode -eq 0) { 'passed' } else { 'failed' }
        }
        $rows.Add([pscustomobject]$row)
        if ($exitCode -ne 0) {
            throw "Width $width failed (exit code $exitCode). Stopping scale test."
        }
        Write-Host ('===== WIDTH {0} PASSED in {1:N2}s =====' -f $width,$watch.Elapsed.TotalSeconds) -ForegroundColor Green
    }

    $summary = [ordered]@{
        schema_version = 1
        generated_local = (Get-Date).ToString('o')
        purpose = 'local finite-ring orbit worker scale test; no key search'
        widths = @($rows)
        all_passed = (($rows | Where-Object status -ne 'passed').Count -eq 0)
        log = $logPath
    }
    $summary | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 $summaryPath
    Write-Host ''
    Write-Host 'SCALE TEST PASSED' -ForegroundColor Green
    Write-Host ('Summary: ' + $summaryPath)
    Write-Host ('Log: ' + $logPath)
}
catch {
    $summary = [ordered]@{
        schema_version = 1
        generated_local = (Get-Date).ToString('o')
        purpose = 'local finite-ring orbit worker scale test; no key search'
        widths = @($rows)
        all_passed = $false
        error = $_.Exception.Message
        log = $logPath
    }
    $summary | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 $summaryPath
    Write-Host ''
    Write-Host ('SCALE TEST FAILED: ' + $_.Exception.Message) -ForegroundColor Red
    Write-Host ('Summary: ' + $summaryPath)
    Write-Host ('Log: ' + $logPath)
    exit 1
}
finally {
    if ($transcriptStarted) { Stop-Transcript | Out-Null }
}
