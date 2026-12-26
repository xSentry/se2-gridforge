#Requires -Version 7.3
# Offline compilation and replay only. Live checks use Invoke-NativeBatch.ps1.
[CmdletBinding(DefaultParameterSetName='Compile')]
param(
    [Parameter(Mandatory, ParameterSetName='Compile')][string]$GameDir,
    [Parameter(ParameterSetName='Compile')]
    [ValidateSet('builder','build','catalog','threshold','spawn','reload')][string]$Case='threshold',
    [Parameter(Mandatory, ParameterSetName='Replay')][string]$Replay
)
$ErrorActionPreference = 'Stop'
if ($PSCmdlet.ParameterSetName -eq 'Replay') {
    python "$PSScriptRoot/check_trial.py" $Replay
} else {
    $flags=@()
    $build=(Get-Item -LiteralPath "$GameDir/Game2/Game2.Simulation.dll").VersionInfo.FileVersion
    if ($build -eq '4.2.0.1565') { $flags+='--playtest' }
    python "$PSScriptRoot/check_native.py" $GameDir --case $Case @flags
}
if ($LASTEXITCODE) { throw 'GridForge evidence check failed' }
