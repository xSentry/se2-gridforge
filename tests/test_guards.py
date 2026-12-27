import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class NativeGuards(unittest.TestCase):
    @unittest.skipUnless(shutil.which("pwsh"), "Requires PowerShell 7")
    def test_content_only_staging(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Content").mkdir()
            (root / "Content/fixture.def").write_text("test")
            (root / "Scripts").mkdir()
            (root / "Scripts/foreign.cs").write_text("test")
            (root / "stage").mkdir()
            import os

            subprocess.run(
                [
                    "pwsh",
                    "-NoProfile",
                    "-NonInteractive",
                    "-Command",
                    "$ErrorActionPreference='Stop'; . ./tools/NativeGuard.ps1; Copy-ProbeContent $env:GF_TEMP (Join-Path $env:GF_TEMP 'stage/Content')",
                ],
                env={**os.environ, "GF_TEMP": tmp},
                cwd=Path(__file__).resolve().parents[1],
                timeout=6,
                check=True,
            )
            self.assertTrue((root / "stage/Content/fixture.def").is_file())
            self.assertFalse((root / "stage/Scripts").exists())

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
            $paste="GF-Paste-"+("b"*32)
            Reject {Assert-ProbeStart $false $true @($paste)} "Prior"
            $target.Name=$paste
            Assert-ProbeOwnership $target lab $paste $paste
            Reject {Assert-ProbeOwnership $target lab $paste $id} "Ownership"
            $target.Name=$id
            $target.LinkType="Junction"
            Reject {Assert-ProbeOwnership $target lab $id $id} "Ownership"
        """,
            ],
            cwd=Path(__file__).resolve().parents[1],
            timeout=6,
            check=True,
        )
