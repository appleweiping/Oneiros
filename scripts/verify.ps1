$ErrorActionPreference = "Stop"
$py = if ($env:ONEIROS_VERIFY_PYTHON) { $env:ONEIROS_VERIFY_PYTHON } else { "python" }

function Invoke-Step([string]$Label, [scriptblock]$Action) {
    Write-Host "==> $Label"
    & $Action
    if ($LASTEXITCODE -ne 0) {
        throw "Step failed ($LASTEXITCODE): $Label"
    }
}

Invoke-Step "pytest"       { & $py -m pytest -q }
Invoke-Step "ruff check"   { & $py scripts/run_ruff.py check oneiros tests scripts }
Invoke-Step "ruff format"  { & $py scripts/run_ruff.py format --check oneiros tests scripts }
Invoke-Step "release scan" { & $py scripts/release_scan.py }
Invoke-Step "ui lint"      { npm --prefix ui run lint }
Invoke-Step "ui build"     { npm --prefix ui run build }
Invoke-Step "ui audit"     { npm --prefix ui audit --audit-level=low --registry=https://registry.npmjs.org }
Invoke-Step "pip check"    { & $py -m pip check }
Invoke-Step "pip-audit"    { & $py -m pip_audit --skip-editable }
Invoke-Step "git diff"     { git diff --check }
