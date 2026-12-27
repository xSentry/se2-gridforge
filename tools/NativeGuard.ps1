# Only copy built content into a fresh, owned staging directory.
function Copy-ProbeContent([string]$SourceRoot, [string]$Destination) {
    $source = Get-Item -LiteralPath (Join-Path $SourceRoot 'Content') -Force -ErrorAction Stop
    if (!$source.PSIsContainer -or $source.LinkType -or
        (Get-ChildItem -LiteralPath $source.FullName -Force -Recurse | Where-Object LinkType)) {
        throw 'Expected regular compiled content'
    }
    if (Test-Path -LiteralPath $Destination) { throw 'Expected a fresh content folder' }
    Copy-Item -LiteralPath $source.FullName -Destination $Destination -Recurse -ErrorAction Stop
}

# Pure decisions used by the live operator and offline counterexamples.
function Assert-ProbeStart([bool]$Occupied, [bool]$SteamReady, [string[]]$Worlds) {
    if ($Occupied) { throw 'Another SE2 session is open' }
    if (!$SteamReady) { throw 'Start Steam first' }
    if ($Worlds -match '^GF-(Catalog|Threshold|Reload|Integration|Paste)-[0-9a-f]{32}$') {
        throw 'Prior probe world remains. Reconcile ownership before starting.'
    }
}

function Assert-ProbeRunning([bool]$Cancelled, [bool]$Exited, [string]$Id) {
    if ($Cancelled) { throw "Cancelled $Id" }
    if ($Exited) { throw "Early exit in $Id" }
}

function Assert-ProbeOwnership($Target, [string]$Saves, [string]$Id, [string]$Marker) {
    if ($Target.Parent.FullName -ne $Saves -or $Target.Name -cne $Id -or $Target.LinkType -or
        $Marker.Trim() -cne $Id -or $Id -cnotmatch '^GF-(Catalog|Threshold|Reload|Integration|Paste)-[0-9a-f]{32}$') {
        throw "Ownership mismatch for $Id"
    }
}
