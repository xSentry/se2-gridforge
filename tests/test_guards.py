import shutil
import subprocess
import unittest
from pathlib import Path


class NativeGuards(unittest.TestCase):
    @unittest.skipUnless(shutil.which("pwsh"), "Requires PowerShell 7")
    def test_refusal_and_cleanup_boundaries(self):
        # No process enumeration, actual saves, launches or deletions.
        subprocess.run(
            [
                "pwsh",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                r"""
            $ErrorActionPreference='Stop'
            . ./tools/NativeGuard.ps1
            function Reject([scriptblock]$Run, [string]$Reason) {
                try { & $Run } catch {
                    if ($_.Exception.Message -like "$Reason*") { return }
                    throw
                }
                throw "Expected $Reason"
            }
            $id="GF-Integration-"+("a"*32)
            $target=@{Parent=@{FullName="lab"};Name=$id;LinkType=$null}
            Assert-ProbeStart $false $true @("foreign")
            Assert-ProbeRunning $false $false $id
            Assert-ProbeOwnership $target lab $id $id
            Reject {Assert-ProbeStart $true $true @()} "Another"
            Reject {Assert-ProbeStart $false $false @()} "Start Steam"
            Reject {Assert-ProbeStart $false $true @("foreign",$id)} "Prior"
            Reject {Assert-ProbeRunning $true $false $id} "Cancelled"
            Reject {Assert-ProbeRunning $false $true $id} "Early exit"
            Reject {Assert-ProbeOwnership $target lab $id stale} "Ownership"
            Reject {Assert-ProbeOwnership $target other $id $id} "Ownership"
            $target.LinkType="Junction"
            Reject {Assert-ProbeOwnership $target lab $id $id} "Ownership"
        """,
            ],
            cwd=Path(__file__).resolve().parents[1],
            timeout=6,
            check=True,
        )
