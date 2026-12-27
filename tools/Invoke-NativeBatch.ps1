#Requires -Version 7.3
[CmdletBinding()]
param([Parameter(Mandatory)][string]$GameDir, [string]$IntegrationScripts, [string]$ConsumerRevision, [ref]$Evidence,
      [string]$CatalogOutput, [string[]]$ModProject=@(), [string]$PasteBlueprint, [string]$PasteCatalog)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$root = Split-Path $PSScriptRoot
$game = (Resolve-Path -LiteralPath $GameDir).Path
$bin = Join-Path $game Game2
$exe = Join-Path $bin SpaceEngineers2.exe
$se = Join-Path $env:APPDATA SpaceEngineers2
$saves = (Resolve-Path "$se/AppData/SaveGames").Path
$token = [guid]::NewGuid().ToString('N')
$stage = Join-Path $root "local/$token"
$version = (Get-Item "$bin/Game2.Simulation.dll").VersionInfo.FileVersion
$vanilla = Get-Content "$game/GameData/Vanilla/Vanilla.vrgproj" -Raw | ConvertFrom-Json
$projects = @()
$modSources = @()
if ($PasteCatalog -and !$PasteBlueprint) { throw 'PasteCatalog requires PasteBlueprint' }
if ($PasteBlueprint) {
    if ($CatalogOutput -or $IntegrationScripts) { throw 'Select only one native mode' }
    $PasteBlueprint = (Resolve-Path -LiteralPath $PasteBlueprint).Path
    if ($PasteCatalog) { $PasteCatalog = (Resolve-Path -LiteralPath $PasteCatalog).Path }
    $library = Get-Item -LiteralPath "$se/AppData/Blueprints"
    if ($library.LinkType -or !$library.PSIsContainer) { throw 'Expected local blueprint library' }
}
$dependencies = @($vanilla.'$Value'.ProjectID)
if ($ModProject.Count -and ($CatalogOutput -or $IntegrationScripts)) {
    throw 'Mod extraction requires a separate private log'
}
foreach ($item in $ModProject) {
    $file = Get-Item -LiteralPath $item
    if ($file.Extension -ne '.vrgproj' -or $file.FullName.Contains(';')) { throw 'Expected a mod project file' }
    $mod = (Get-Content -LiteralPath $file.FullName -Raw | ConvertFrom-Json).'$Value'
    if ($mod.Type -ne 'Mod' -or !$mod.ProjectID.Guid -or $mod.ProjectID.Guid -in $dependencies.Guid) {
        throw 'Invalid or duplicate mod project'
    }
    foreach ($required in $mod.ProjectDependencies) {
        if ($required.Guid -notin $dependencies.Guid) { throw 'List all project dependencies first' }
    }
    $modSources += [pscustomobject]@{ Project=$file.FullName; Folder=$file.DirectoryName; Id=([guid]$mod.ProjectID.Guid).ToString() }
    $dependencies += $mod.ProjectID
}
if ($IntegrationScripts) {
    if ($CatalogOutput) { throw 'Select only one native mode' }
    $IntegrationScripts=(Resolve-Path -LiteralPath $IntegrationScripts).Path
    if ($ConsumerRevision -notmatch '^[a-f0-9]{40}$') { throw 'Set the consumer revision' }
}
$previous = $env:GRIDFORGE_CATALOG
$oldPath = $env:PYTHONPATH
$revision = git -C $root rev-parse HEAD
if (git -C $root status --porcelain) { throw 'Commit the candidate before live verification' }
if ($version -ne '4.1.1.97') { throw 'Review build compatibility first' }

. "$PSScriptRoot/NativeGuard.ps1"
function Assert-Idle([switch]$CheckWorlds) {
    $prior=@()
    if ($CheckWorlds) {
        $prior=@(Get-ChildItem -LiteralPath $saves -Directory -Filter 'GF-*' -Name)
        if (Test-Path -LiteralPath "$se/AppData/Blueprints") {
            $prior+=@(Get-ChildItem -LiteralPath "$se/AppData/Blueprints" -Directory -Filter 'GF-Paste-*' -Name)
        }
    }
    Assert-ProbeStart ([bool](Get-Process SpaceEngineers2 -ErrorAction Ignore)) (
        [bool](Get-Process steam -ErrorAction Ignore)) $prior
}

function New-ProbeProject([string]$Name, [string]$ProjectGuid = [guid]::NewGuid().ToString()) {
    $project = "$stage/$Name/$Name.vrgproj"
    New-Item -ItemType Directory -Path "$stage/$Name/Scripts/Simulation" | Out-Null
    $bundles = $vanilla.'$Bundles'
    $bundles.VRage = $version
    # The retail reader expects the bundle metadata before the type and value.
    [ordered]@{
        '$Bundles' = $bundles
        '$Type' = $vanilla.'$Type'
        '$Value' = [ordered]@{
            Name=$Name; Version='0.1.0.0'; Type='Mod'
            ProjectID=[ordered]@{ Guid=$ProjectGuid; ModId=$null; ServiceId='' }
            ModSetup=$null
            ProjectDependencies=$dependencies
            ProjectDirectories=@(); UsedBuildStream=''
            DefinitionSetNames=@('World'); GameExecutable='SpaceEngineers2.exe'
            GameExecutableSearchPaths=@()
            ReferencedAssemblies=@(); ReferencedAssembliesSearchPaths=@()
            EditorExtensionAssemblies=@(); EditorExtensionAssembliesSearchPaths=@()
            SkipContentMounting=$false; EnableIgnoreProcessingErrorFlags=$false
        }
    } | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $project
    $data = Get-Content -LiteralPath $project -Raw | ConvertFrom-Json
    if (($data.psobject.Properties.Name -join ',') -cne '$Bundles,$Type,$Value' -or
        $data.'$Value'.Type -ne 'Mod' -or !$data.'$Value'.ProjectDependencies[0].Guid) {
        throw 'Invalid probe project envelope'
    }
    return (Get-Item -LiteralPath $project).FullName
}

function Invoke-Probe([string]$Phase, [string]$Project, [string]$Until, [string]$Source) {
    $id = "GF-$Phase-$token"
    $world = Join-Path $saves $id
    $log = $null
    $process = $null
    $fixture = $null
    $finished = $false
    $scripts = Join-Path (Split-Path $Project) Scripts/Simulation
    if ($Phase -eq 'Paste') {
        (Get-Content "$PSScriptRoot/probes/PasteProbe.cs" -Raw).Replace('LAB_TOKEN',$id) |
            Set-Content -LiteralPath "$scripts/PasteProbe.cs"
    }
    if ($Phase -in 'Threshold','Reload') {
        (Get-Content "$PSScriptRoot/probes/ThresholdProbe.cs" -Raw).Replace('LAB_TOKEN',$id) |
            Set-Content -LiteralPath "$scripts/ThresholdProbe.cs"
    }
    dotnet "$PSScriptRoot/Compiler/bin/Release/net9.0-windows/Compiler.dll" $bin $scripts
    if ((git -C $root rev-parse HEAD) -ne $revision -or (git -C $root status --porcelain)) {
        throw 'Candidate changed during batch'
    }
    Assert-Idle -CheckWorlds
    if (!(Test-Path -LiteralPath "$Source/savegame.vrb")) { throw "No source for $id" }
    $marker = "$stage/$Phase.id"
    $id | Set-Content -LiteralPath $marker
    New-Item -ItemType Directory -Path $world | Out-Null
    try {
        Get-ChildItem -LiteralPath $Source -Force | Where-Object Name -ne 'modlist.vrb' |
            Copy-Item -Destination $world -Recurse
        if ($Phase -eq 'Paste') {
            $fixture = New-Item -ItemType Directory -Path (Join-Path $library.FullName $id)
            foreach ($name in '.container-info','grid.json.vrb','snapshot.vrb','icon.png') {
                $part = "$stage/review/native/$name"
                if (Test-Path -LiteralPath $part) {
                    [IO.File]::Copy($part, (Join-Path $fixture.FullName $name), $false)
                }
            }
        }
        $projectPaths = ($projects + @($Project)) -join '";"'
        $options = @('-startupTag:HUB','-loadScripts',('-projectPaths:"'+$projectPaths+'"'),
            ('-globalProjectDirs:"'+$game+'\GameData";"'+$game+'\VRage\GameData"'),
            "-start:$id",'-nosplash','-forceDisableCrashReporting')
        $start = [Diagnostics.ProcessStartInfo]::new($exe,($options -join ' '))
        $start.WorkingDirectory = $game
        $start.UseShellExecute = $false
        $start.WindowStyle = 'Hidden'
        $start.Environment['SteamAppId'] = '1133870'
        $start.Environment['SteamGameId'] = '1133870'
        Assert-Idle
        $process = [Diagnostics.Process]::Start($start)
        Write-Host "Started $id launcher=$($process.Id)"
        $deadline = (Get-Date).AddMinutes(5)
        while ((Get-Date) -lt $deadline) {
            Start-Sleep 2
            Assert-ProbeRunning (Test-Path -LiteralPath "$stage/cancel") $process.HasExited $id
            if (!$log) {
                $log = Get-ChildItem "$se/Temp/Logs/SpaceEngineers2_*.log" |
                    Where-Object { $_.Name -match '_\d+\.log$' -and $_.LastWriteTime -ge $process.StartTime } |
                    Where-Object { (Get-Content $_.FullName -First 12) -like "*-start:$id *" } |
                    Select-Object -First 1
            }
            if (!$log) { continue }
            $text = Get-Content -LiteralPath $log.FullName -Raw
            if ($text -match '\[GridForge\] error|disabled for session|Compilation failed|Preparing Crash Report') { throw "Probe failed in $id" }
            if ($Phase -eq 'Integration') {
                if (!$text.Contains('[WalkLab] complete') -or $text -notmatch '\[DriveLab\] (done|error)') { continue }
            } elseif (!$text.Contains("[GridForge] $Until")) { continue }
            if ($Phase -eq 'Threshold' -and !(Test-Path "$world/.autosaves/0/savegame.vrb")) { continue }
            if ($Phase -eq 'Threshold' -and !$text.Contains("Finished autosave ${id}: Success")) { continue }
            $finished = $true
            Start-Sleep 2
            break
        }
        if (!$finished) { throw "Timeout for $id" }
    } finally {
        if ($process) {
            $owned = Get-CimInstance Win32_Process -Filter "Name='SpaceEngineers2.exe'" |
                Where-Object { $_.CommandLine.Contains("-start:$id ") -and $_.CommandLine.Contains($Project) -and $_.ExecutablePath -eq $exe }
            foreach ($item in $owned) {
                $p = Get-Process -Id $item.ProcessId -ErrorAction Ignore
                if ($p -and $p.StartTime -ge $process.StartTime -and $p.Path -eq $exe) {
                    $p.Kill()
                    if (!$p.WaitForExit(15000)) { throw "Verify closure before cleaning $world" }
                }
            }
            if (!$process.WaitForExit(15000)) { throw "Verify closure before cleaning $world" }
        }
        try {
            if ($log) { Copy-Item -LiteralPath $log.FullName -Destination "$stage/$Phase.log" }
            foreach ($frame in 440,570,900,1180,1420,1650,1900) {
                $file = "$se/Temp/$id-$frame.png"
                if (Test-Path -LiteralPath $file) { Move-Item -LiteralPath $file -Destination $stage }
            }
            if ($Phase -eq 'Threshold' -and (Test-Path "$world/.autosaves/0/savegame.vrb")) {
                Copy-Item -LiteralPath "$world/.autosaves/0" -Destination "$stage/checkpoint" -Recurse
            }
        } finally {
            $target = Get-Item -LiteralPath $world -Force
            Assert-ProbeOwnership $target $saves $id (Get-Content -LiteralPath $marker -Raw)
            Remove-Item -LiteralPath $target.FullName -Recurse -Force
            if (Test-Path -LiteralPath $world) { throw "Cleanup failed for $id" }
            if ($fixture) {
                $folder = Get-Item -LiteralPath $fixture.FullName -Force
                Assert-ProbeOwnership $folder $library.FullName $id (Get-Content -LiteralPath $marker -Raw)
                Remove-Item -LiteralPath $folder.FullName -Recurse -Force
                if (Test-Path -LiteralPath $fixture.FullName) { throw "Blueprint cleanup failed for $id" }
            }
            Write-Host "Cleaned $id"
        }
    }
    if ((Get-Content "$stage/$Phase.log" -Raw) -match '\[GridForge\] error|disabled for session') { throw "Late error in $id" }
}

Assert-Idle
if ($CatalogOutput) {
    $CatalogOutput = [IO.Path]::GetFullPath($CatalogOutput, $PWD.Path)
    if (Test-Path -LiteralPath $CatalogOutput) { throw 'Use a fresh catalogue destination' }
}
New-Item -ItemType Directory -Path $stage | Out-Null
if ($Evidence) { $Evidence.Value = $stage }
Write-Host "SE2 $version evidence $stage"
Push-Location $stage
try {
    $env:PYTHONPATH = "$root/src"
    python -m unittest discover -s "$root/tests"
    foreach ($case in 'build','catalog','threshold','spawn','reload') {
        if ($case -in 'threshold','spawn','reload' -and ($CatalogOutput -or $PasteBlueprint -or $modSources.Count -or !$previous)) { continue }
        python "$PSScriptRoot/check_native.py" $game --case $case
    }
    $empty = "$game/GameData/Vanilla/Worlds/EmptyWorld"
    if ($IntegrationScripts) {
        $project = New-ProbeProject GridForgeIntegration
        $scripts = "$stage/GridForgeIntegration/Scripts/Simulation"
        foreach ($file in Get-ChildItem -LiteralPath $IntegrationScripts -File -Filter '*.cs') {
            $source = Get-Content -LiteralPath $file.FullName -Raw
            $source.Replace('LAB_TOKEN',"GF-Integration-$token") | Set-Content -LiteralPath "$scripts/$($file.Name)" -NoNewline
        }
        try {
            Invoke-Probe Integration $project '' $empty
        } finally {
            $hashes = @{}
            foreach ($path in @($stage, $scripts)) {
                foreach ($file in Get-ChildItem -LiteralPath $path -File) {
                    if ($file.Extension -in '.cs','.log','.png','.id') {
                        $hashes[[IO.Path]::GetRelativePath($stage,$file.FullName)] = (Get-FileHash -LiteralPath $file.FullName).Hash.ToLowerInvariant()
                    }
                }
            }
            @{build=$version; run=$token; revision=$revision; consumer=$ConsumerRevision; files=$hashes} |
                ConvertTo-Json | Set-Content -LiteralPath "$stage/integration.json"
        }
        return
    }
    if ($PasteBlueprint) {
        $inputs = @($modSources | ForEach-Object { $_.Project })
        if ($PasteCatalog) { $inputs += @('--catalog',$PasteCatalog) }
        python "$PSScriptRoot/check_paste.py" prepare $stage $game $PasteBlueprint @inputs
        $revision | Set-Content -LiteralPath "$stage/Paste.revision"
    }
    # Resolve each explicitly selected project locally. Workshop references can
    # trigger Steam lookup before UGC initialization during HUB startup.
    $dependencies = @($vanilla.'$Value'.ProjectID)
    $copies = @()
    try {
        foreach ($source in $modSources) {
            $name = 'GridForgeContent' + $projects.Count
            $projects += New-ProbeProject $name $source.Id
            $dependencies += [ordered]@{ Guid=$source.Id; ModId=$null; ServiceId='' }
            $destination = Join-Path $stage "$name/Content"
            $copies += $destination
            Copy-ProbeContent $source.Folder $destination
        }
        if ($PasteBlueprint) {
            $project = New-ProbeProject GridForgePaste
            Invoke-Probe Paste $project "paste sampled GF-Paste-$token" $empty
            Write-Host "Inspect both player views in $stage before running tools/check_paste.py verify."
            return
        }
        $catalog = New-ProbeProject GridForgeCatalog
        Copy-Item "$PSScriptRoot/probes/Catalog.cs" GridForgeCatalog/Scripts/Simulation
        Invoke-Probe Catalog $catalog done $empty
    } finally {
        foreach ($path in $copies) {
            if (!(Test-Path -LiteralPath $path)) { continue }
            $dir = Get-Item -LiteralPath $path -Force
            if ($dir.LinkType -or $dir.Name -cne 'Content' -or
                $dir.Parent.Name -cnotmatch '^GridForgeContent[0-9]+$' -or
                $dir.Parent.LinkType -or $dir.Parent.Parent.FullName -ne (Resolve-Path -LiteralPath $stage).Path) {
                throw 'Staged content ownership mismatch'
            }
            Remove-Item -LiteralPath $dir.FullName -Recurse -Force
            if (Test-Path -LiteralPath $path) { throw 'Staged content cleanup failed' }
        }
    }
    if ($projects.Count) {
        Write-Host "Private mod capture $stage/Catalog.log. Use mods build --log to verify the selected blocks."
        return
    }
    python -m gridforge extract Catalog.log "$game/GameData/Vanilla/Content" catalog.json --expect 361 --build $version
    if ($CatalogOutput) {
        [IO.File]::Copy((Resolve-Path catalog.json).Path, $CatalogOutput, $false)
        return
    }
    $env:GRIDFORGE_CATALOG = (Resolve-Path catalog.json).Path
    foreach ($case in 'threshold','spawn','reload') {
        python "$PSScriptRoot/check_native.py" $game --case $case
    }
    python "$PSScriptRoot/probes/threshold.py"
    $project = New-ProbeProject GridForgeThreshold
    Copy-Item generated/*.cs GridForgeThreshold/Scripts/Simulation
    Invoke-Probe Threshold $project 'autosave requested' $empty
    Invoke-Probe Reload $project 'reload verified' "$stage/checkpoint"
    $files = @{}
    foreach ($name in @('catalog.json','generated/Forge.cs','generated/Layout_Threshold.cs',
                         'Catalog.log','Threshold.log','Reload.log') + @(440,570,900,1180,1420 |
                         ForEach-Object { "GF-Threshold-$token-$_.png" })) {
        $files[$name] = (Get-FileHash -LiteralPath "$stage/$name").Hash.ToLowerInvariant()
    }
    @{build=$version; run=$token; revision=$revision; files=$files} |
        ConvertTo-Json | Set-Content -LiteralPath "$stage/manifest.json"
    python "$PSScriptRoot/check_trial.py" $stage
} finally {
    $env:GRIDFORGE_CATALOG = $previous
    $env:PYTHONPATH = $oldPath
    Pop-Location
}
