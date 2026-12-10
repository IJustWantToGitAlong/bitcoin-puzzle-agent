[CmdletBinding()]
param(
    [ValidateRange(1,10000)]
    [int]$Shots = 512
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

Write-Host "F17 IonQ simulator runner"
Write-Host "Target: ionq_simulator only (no QPU / no paid fallback)"
Write-Host "Shots: $Shots"

$secureKey = $null
$keyPointer = [IntPtr]::Zero
$plainKey = $null
$createdProcessKey = $false

try {
    if ([string]::IsNullOrWhiteSpace($env:IONQ_API_KEY)) {
        $secureKey = Read-Host "Enter IonQ API key (input hidden; it will not be saved)" -AsSecureString
        $keyPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureKey)
        $plainKey = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($keyPointer)
        if ([string]::IsNullOrWhiteSpace($plainKey)) {
            throw "No API key was entered."
        }
        $env:IONQ_API_KEY = $plainKey
        $createdProcessKey = $true
    }

    $python = Get-Command py -ErrorAction SilentlyContinue
    if (-not $python) {
        throw "Python launcher 'py' was not found. Install Python and enable the Windows Python launcher."
    }

    & py -c "import qiskit, qiskit_ionq" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Installing Qiskit and IonQ provider packages..."
        & py -m pip install --upgrade "qiskit>=2,<3" "qiskit-ionq>=1,<2"
        if ($LASTEXITCODE -ne 0) { throw "Package installation failed." }
    }

    New-Item -ItemType Directory -Force -Path "reports" | Out-Null
    $report = "reports/ionq_f17_oracle_benchmark_ionq.json"
    Write-Host "Submitting the fixed toy circuit to IonQ's simulator..."
    & py "scripts/ionq_f17_oracle_benchmark.py" --submit-ionq-simulator --shots $Shots --output $report
    if ($LASTEXITCODE -ne 0) {
        throw "IonQ simulator run did not pass. Inspect the error above; no QPU fallback is attempted."
    }

    Write-Host ""
    Write-Host "PASS: IonQ simulator job completed and report saved to $report"
    Write-Host "The report contains the actual simulator job ID, counts, and transpiled operation inventory."
}
finally {
    if ($createdProcessKey) {
        Remove-Item Env:IONQ_API_KEY -ErrorAction SilentlyContinue
    }
    if ($keyPointer -ne [IntPtr]::Zero) {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($keyPointer)
    }
    $plainKey = $null
    $secureKey = $null
}
