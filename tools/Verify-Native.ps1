#Requires -Version 7.3
# The retail cold start exceeds the test budget. Only compile or replay archived evidence.
[CmdletBinding(DefaultParameterSetName='Compile')]
param(
    [Parameter(Mandatory, ParameterSetName='Compile')][string]$GameDir,
    [Parameter(ParameterSetName='Compile')]
    [ValidateSet('build','catalog','threshold','spawn','reload')][string]$Case='threshold',
    [Parameter(Mandatory, ParameterSetName='Replay')][string]$Replay
)
$ErrorActionPreference = 'Stop'
if ($PSCmdlet.ParameterSetName -eq 'Replay') {
    python "$PSScriptRoot/check_trial.py" $Replay
} else {
    python "$PSScriptRoot/check_native.py" $GameDir --case $Case
}
if ($LASTEXITCODE) { throw 'GridForge evidence check failed' }
