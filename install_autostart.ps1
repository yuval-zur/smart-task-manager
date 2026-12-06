# Registers a Windows scheduled task that starts the app when you log in.
# Run once from the project folder:  .\install_autostart.ps1

$project = $PSScriptRoot
$python = Join-Path $project ".venv\Scripts\pythonw.exe"
$script = Join-Path $project "run_app.py"

if (-not (Test-Path $python)) {
    Write-Error "Could not find $python. Create the virtual environment first."
    exit 1
}

$action = New-ScheduledTaskAction -Execute $python -Argument "`"$script`"" -WorkingDirectory $project
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero)

Register-ScheduledTask -TaskName "SmartTaskManager" -Action $action -Trigger $trigger -Settings $settings -Description "Starts the Smart Task Manager server at logon" -Force

Write-Host "Done. The server will start the next time you log in."