# Meetings uninstaller for Windows: unregisters the background jobs (Task Scheduler). It deletes nothing: your notes,
# the app folder, the logs and the `meetings` command stay, and their paths are printed so you can delete them yourself.
#   powershell -ExecutionPolicy Bypass -File .\uninstall.ps1        (MEETINGS_DRY_RUN=1: only show what would happen)
function Uninstall-Meetings {
    $ErrorActionPreference = 'Stop'
    $AppHome = if ($env:MEETINGS_HOME) { $env:MEETINGS_HOME } else { Join-Path $env:LOCALAPPDATA 'Meetings' }
    $Py = $null
    $PyFile = Join-Path $AppHome 'python-path.txt'
    if (Test-Path $PyFile) { $Py = (Get-Content -Path $PyFile -TotalCount 1).Trim() }
    if (-not $Py -or -not (Test-Path $Py)) { $c = Get-Command python -ErrorAction SilentlyContinue; if ($c) { $Py = $c.Source } }
    if (-not $Py) { throw 'no Python found to run service.py' }
    $AppDir = Join-Path $AppHome 'app'
    $AppPath = Join-Path $AppHome 'app-path.txt'
    if (-not (Test-Path (Join-Path $AppDir 'service.py')) -and (Test-Path $AppPath)) { $AppDir = (Get-Content -Path $AppPath -TotalCount 1).Trim() }
    $SvcArgs = @('uninstall', '--app-dir', $AppDir)
    if ($env:MEETINGS_DRY_RUN -eq '1' -or $env:MEETINGS_DRY_RUN -eq 'true') { $SvcArgs += '--dry-run' }
    & $Py -X utf8 -I (Join-Path $AppDir 'service.py') @SvcArgs
    $Bin = Join-Path $AppHome 'bin'
    Write-Host "  command   $Bin\meetings.cmd (on your user PATH)"
    Write-Host 'Nothing was deleted. To remove everything yourself (check the paths first): delete the folders above,'
    Write-Host "and remove $Bin from your user PATH (Settings > System > About > Advanced system settings > Environment Variables)."
}
Uninstall-Meetings
