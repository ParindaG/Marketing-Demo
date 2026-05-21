# Register a Windows Scheduled Task to run the data generator daily at 12:05
# Usage: run this script from an elevated PowerShell prompt if needed.

$projDir = (Resolve-Path (Join-Path $PSScriptRoot "..") ).Path
try {
    $python = (Get-Command python -ErrorAction Stop).Source
} catch {
    Write-Error "Python not found in PATH. Please provide the full path to python.exe and re-run the script."
    exit 1
}

$script = Join-Path $projDir "data\generate_data.py"
$taskName = "Demo1_GenerateMarketingData"
$time = "12:05"

# Build the action; use quoted paths to be safe
$action = "\"$python\" \"$script\""

Write-Output "Registering scheduled task '$taskName' to run: $action at $time daily"

# Create or replace the scheduled task
schtasks /Create /SC DAILY /TN $taskName /TR $action /ST $time /F

if ($LASTEXITCODE -eq 0) {
    Write-Output "Scheduled task '$taskName' created successfully."
} else {
    Write-Error "Failed to create scheduled task. Exit code: $LASTEXITCODE"
}
