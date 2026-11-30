[CmdletBinding()]
param(
    [ValidateRange(1,15)]
    [int]$Width = 10
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$timestamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$jobDir = Join-Path $repoRoot ("artifacts/local-buda/{0}-width{1}" -f $timestamp, $Width)
$logDir = Join-Path $repoRoot 'logs'
$logPath = Join-Path $logDir ("buda-local-{0}.log" -f $timestamp)
$transcriptStarted = $false

function Invoke-Podman {
    param([string[]]$PodmanArgs)
    Write-Host ''
    Write-Host ('> podman ' + ($PodmanArgs -join ' ')) -ForegroundColor Cyan
    & podman @PodmanArgs 2>&1 | Tee-Object -FilePath $logPath -Append
    if ($LASTEXITCODE -ne 0) {
        throw ('Podman failed with exit code ' + $LASTEXITCODE)
    }
}

try {
    New-Item -ItemType Directory -Force -Path $logDir | Out-Null
    New-Item -ItemType Directory -Force -Path $jobDir | Out-Null
    Start-Transcript -Path $logPath -Append | Out-Null
    $transcriptStarted = $true

    Write-Host 'BOINC orbit worker - local test runner' -ForegroundColor Green
    Write-Host ('Project: ' + $repoRoot)
    Write-Host ('Width: ' + $Width)
    Write-Host 'This runs locally only. It does not submit BOINC jobs or access Bitcoin keys.'

    if (-not (Test-Path (Join-Path $repoRoot 'containers/buda-orbit/Dockerfile.local'))) {
        throw 'Could not find containers/buda-orbit/Dockerfile.local. Run this from the downloaded project copy.'
    }

    Push-Location $repoRoot
    try {
        Write-Host 'Checking Podman connection...'
        & podman info *> $null
        if ($LASTEXITCODE -ne 0) {
            Write-Host 'Podman machine is not responding. Starting it...'
            & podman machine start
            if ($LASTEXITCODE -ne 0) {
                throw 'Could not start the Podman machine.'
            }
        }

        Invoke-Podman -PodmanArgs @('build','-f','containers/buda-orbit/Dockerfile.local','-t','buda-orbit-worker','.')
        
        $total = [int64][math]::Pow(4, $Width)
        $task = @{
            schema_version = 1
            width = $Width
            start_index = 0
            stop_index = $total
        }
        $task | ConvertTo-Json -Compress | Set-Content -Encoding ASCII (Join-Path $jobDir 'task.json')

        $mountSpec = $jobDir + ':/data'
        Invoke-Podman -PodmanArgs @(
            'run','--rm','--security-opt=no-new-privileges',
            '-v',$mountSpec,
            'buda-orbit-worker',
            'python','worker.py',
            '--input','/data/task.json',
            '--output','/data/result.json'
        )

        $resultPath = Join-Path $jobDir 'result.json'
        if (-not (Test-Path $resultPath)) {
            throw 'Worker finished without creating result.json.'
        }
        $result = Get-Content $resultPath -Raw | ConvertFrom-Json
        $expectedSix = [int64](($total - 4) / 6)
        $hist = $result.orbit_size_histogram
        $one = if ($null -ne $hist.'1') { [int64]$hist.'1' } else { 0 }
        $three = if ($null -ne $hist.'3') { [int64]$hist.'3' } else { 0 }
        $six = if ($null -ne $hist.'6') { [int64]$hist.'6' } else { 0 }

        $checks = @(
            ($result.schema_version -eq 1),
            ($result.width -eq $Width),
            ($result.start_index -eq 0),
            ($result.stop_index -eq $total),
            ($result.residue_indices_processed -eq $total),
            ($result.classification -eq 'exact finite-ring orbit verification; no key search'),
            ($result.safety.private_key_search -eq $false),
            ($result.safety.secret_material -eq $false),
            ($result.safety.transaction_signing -eq $false),
            ($one -eq 1),
            ($three -eq 1),
            ($six -eq $expectedSix)
        )
        if ($checks -contains $false) {
            throw 'Result validation failed. Review result.json and the log before proceeding.'
        }

        Write-Host ''
        Write-Host 'LOCAL TEST PASSED' -ForegroundColor Green
        Write-Host ('Residue pairs checked: ' + $total)
        Write-Host ('Orbit histogram: size 1 = ' + $one + ', size 3 = ' + $three + ', size 6 = ' + $six)
        Write-Host ('Result: ' + $resultPath)
        Write-Host ('Log: ' + $logPath)
    }
    finally {
        Pop-Location
    }
}
catch {
    Write-Host ''
    Write-Host ('LOCAL TEST FAILED: ' + $_.Exception.Message) -ForegroundColor Red
    Write-Host ('Log, if created: ' + $logPath)
    exit 1
}
finally {
    if ($transcriptStarted) {
        Stop-Transcript | Out-Null
    }
}
