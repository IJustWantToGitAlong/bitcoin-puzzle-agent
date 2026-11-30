[CmdletBinding()]
param(
    [ValidateRange(1,15)]
    [int]$Width = 12,
    [ValidateRange(1,16777216)]
    [int]$ChunkSize = 1048576
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$timestamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$runDir = Join-Path $repoRoot ("artifacts/local-buda-batch/{0}-width{1}" -f $timestamp,$Width)
$taskRoot = Join-Path $runDir 'tasks'
$resultDir = Join-Path $runDir 'results'
$logDir = Join-Path $repoRoot 'logs'
$logPath = Join-Path $logDir ("buda-batch-{0}.log" -f $timestamp)
$summaryPath = Join-Path $runDir 'aggregate.json'
$transcriptStarted = $false
$completed = 0
$total = [int64][math]::Pow(4,$Width)
$jobCount = [int][math]::Ceiling($total / [double]$ChunkSize)

function Invoke-Podman {
    param([string[]]$PodmanArgs)
    Write-Host ''
    Write-Host ('> podman ' + ($PodmanArgs -join ' ')) -ForegroundColor Cyan
    & podman @PodmanArgs
    if ($LASTEXITCODE -ne 0) { throw ('Podman failed with exit code ' + $LASTEXITCODE) }
}

try {
    New-Item -ItemType Directory -Force -Path $taskRoot,$resultDir,$logDir | Out-Null
    Start-Transcript -Path $logPath -Append | Out-Null
    $transcriptStarted = $true
    Write-Host 'BOINC orbit worker - partition and aggregate test' -ForegroundColor Green
    Write-Host ("Width: {0}; residue pairs: {1}; chunk size: {2}; jobs: {3}" -f $Width,$total,$ChunkSize,$jobCount)
    Write-Host 'Local-only simulation of independent BOINC jobs. No volunteer submission or key search.'

    Push-Location $repoRoot
    try {
        & podman info *> $null
        if ($LASTEXITCODE -ne 0) {
            Write-Host 'Starting Podman machine...'
            & podman machine start
            if ($LASTEXITCODE -ne 0) { throw 'Could not start Podman machine.' }
        }
        Invoke-Podman -PodmanArgs @('build','-f','containers/buda-orbit/Dockerfile.local','-t','buda-orbit-worker','.')

        for ($start = [int64]0; $start -lt $total; $start += $ChunkSize) {
            $stop = [math]::Min($start + $ChunkSize,$total)
            $jobName = 'job-{0:D5}' -f $completed
            $jobDir = Join-Path $taskRoot $jobName
            New-Item -ItemType Directory -Force -Path $jobDir | Out-Null
            $task = @{
                schema_version = 1
                width = $Width
                start_index = $start
                stop_index = $stop
            }
            $task | ConvertTo-Json -Compress | Set-Content -Encoding ASCII (Join-Path $jobDir 'task.json')
            Write-Host ("[{0}/{1}] Processing [{2}, {3})" -f ($completed+1),$jobCount,$start,$stop) -ForegroundColor Cyan
            $mountSpec = $jobDir + ':/data'
            Invoke-Podman -PodmanArgs @('run','--rm','--security-opt=no-new-privileges','-v',$mountSpec,'buda-orbit-worker','python','worker.py','--input','/data/task.json','--output','/data/result.json')
            $resultPath = Join-Path $jobDir 'result.json'
            if (-not (Test-Path $resultPath)) { throw "Worker produced no result for $jobName." }
            $result = Get-Content $resultPath -Raw | ConvertFrom-Json
            if ($result.width -ne $Width -or $result.start_index -ne $start -or $result.stop_index -ne $stop -or $result.residue_indices_processed -ne ($stop-$start)) {
                throw "Worker result metadata mismatch for $jobName."
            }
            Copy-Item $resultPath (Join-Path $resultDir ($jobName + '.json'))
            $completed++
        }

        $aggregateMount = $runDir + ':/data'
        Invoke-Podman -PodmanArgs @('run','--rm','--security-opt=no-new-privileges','-v',$aggregateMount,'buda-orbit-worker','python','/app/aggregate.py','--input-dir','/data/results','--output','/data/aggregate.json')
        if (-not (Test-Path $summaryPath)) { throw 'Aggregator did not create aggregate.json.' }
        $aggregate = Get-Content $summaryPath -Raw | ConvertFrom-Json
        if ($aggregate.all_checks_passed -ne $true -or $aggregate.intervals_cover_exactly_once -ne $true -or $aggregate.residue_space_size -ne $total -or $aggregate.jobs_aggregated -ne $jobCount) {
            throw 'Aggregate validation failed.'
        }
        Write-Host ''
        Write-Host 'PARTITIONED BATCH TEST PASSED' -ForegroundColor Green
        Write-Host ("Jobs aggregated: {0}" -f $aggregate.jobs_aggregated)
        Write-Host ("Orbit histogram: {0}" -f ($aggregate.orbit_size_histogram | ConvertTo-Json -Compress))
        Write-Host ('Aggregate: ' + $summaryPath)
        Write-Host ('Log: ' + $logPath)
    }
    finally { Pop-Location }
}
catch {
    Write-Host ''
    Write-Host ('PARTITIONED BATCH TEST FAILED: ' + $_.Exception.Message) -ForegroundColor Red
    Write-Host ('Completed jobs before failure: ' + $completed)
    Write-Host ('Log: ' + $logPath)
    exit 1
}
finally {
    if ($transcriptStarted) { Stop-Transcript | Out-Null }
}
