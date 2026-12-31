import json
import os
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
setup = runpy.run_path(str(ROOT / "tools/setup_agent.py"))
install = setup["install"]


@unittest.skipUnless(os.name == "nt", "Windows project wrapper")
class ProjectSetup(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        self.project = base / "Example Mod"
        self.project.mkdir()
        self.managed = self.project / ".gridforge"
        self.skill = self.project / setup["SKILL"]
        self.catalog = base / "mock ! %USERNAME% Ã¤.json"
        self.row = {
            "prefab": "00000000-0000-0000-0000-000000000001",
            "min": [0, 0, 0],
            "size": [1, 1, 1],
            "faces": [],
        }
        self.catalog.write_text(json.dumps({"Plate": self.row}), encoding="utf-8")

    def invoke(self, *args, status=0):
        result = subprocess.run(
            [str(self.managed / "gridforge.cmd"), *args],
            cwd=self.project,
            check=False,
            env=dict(os.environ, GRIDFORGE_CATALOG="wrong.json"),
            capture_output=True,
            timeout=4,
        )
        self.assertEqual(result.returncode, status, result.stderr)
        return json.loads(result.stderr if status else result.stdout)

    def test_isolated_install_inspect_export_and_refresh(self):
        info = install(self.project, self.catalog)
        self.assertEqual(info["blocks"], 1)
        self.assertEqual(
            self.skill.read_bytes(), (ROOT / "skills/gridforge/SKILL.md").read_bytes()
        )
        self.assertEqual(self.invoke("query", "Plate"), {"Plate": self.row})
        plan = {"name": "Lab", "blocks": [{"kind": "Plate", "x": 0, "y": 0, "z": 0}]}
        (self.project / "plan.json").write_text(json.dumps(plan))
        self.invoke("inspect", "plan.json", "--output", "review")
        self.invoke("compare", "plan.json", "--output", "choices.png")
        self.assertTrue((self.project / "choices.png").is_file())
        guides = sorted(path.relative_to(ROOT) for path in (ROOT / "docs").rglob("*.md"))
        self.assertTrue(guides)
        for guide in guides:
            self.assertIn(f"`{guide.name}`", self.skill.read_text(encoding="utf-8"))
        for name in ("LICENSE", "README.md", "ARCHITECTURE.md", *guides):
            self.assertEqual(
                (self.managed / name).read_bytes(), (ROOT / name).read_bytes()
            )
        for name in ("Program.cs", "Bridge.csproj"):
            self.assertEqual(
                (
                    self.managed / "venv/Lib/site-packages/gridforge/bridge" / name
                ).read_bytes(),
                (ROOT / "src/gridforge/bridge" / name).read_bytes(),
            )
        self.assertFalse((self.managed / "examples").exists())
        self.assertTrue((self.project / "review/sheet.png").is_file())
        self.invoke("export", "plan.json")
        self.assertTrue((self.project / "generated/Forge.cs").is_file())
        self.assertEqual(
            self.invoke("validate", "absent.json", status=1)["error"]["code"], "input"
        )
        other = self.project / "next.json"
        other.write_text(json.dumps({"Beam": self.row}))
        install(self.project, other)
        self.assertEqual(self.invoke("query", "Beam"), {"Beam": self.row})

    def test_live_and_snapshot_transitions(self):
        install(self.project, self.catalog)
        for _ in range(2):
            install(self.project, self.catalog, live=True)
            self.assertEqual(
                (self.managed / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes()
            )
            self.assertTrue(self.skill.samefile(ROOT / "skills/gridforge/SKILL.md"))
            self.assertTrue((self.managed / "docs").samefile(ROOT / "docs"))
            self.assertFalse((self.managed / "examples").exists())
            self.assertFalse(
                (self.managed / "venv/Lib/site-packages/gridforge").exists()
            )
            self.assertEqual(self.invoke("query", "Plate"), {"Plate": self.row})
            code = "import gridforge;print(gridforge.__file__)"
            found = subprocess.check_output(
                [self.managed / "venv/Scripts/python.exe", "-I", "-B", "-c", code],
                text=True,
            )
            self.assertTrue(
                Path(found.strip()).samefile(ROOT / "src/gridforge/__init__.py")
            )
        install(self.project, self.catalog)
        self.assertFalse(self.skill.samefile(ROOT / "skills/gridforge/SKILL.md"))
        self.assertEqual(
            self.skill.read_bytes(), (ROOT / "skills/gridforge/SKILL.md").read_bytes()
        )

    def test_live_preserves_extra_files(self):
        install(self.project, self.catalog)
        extra = self.skill.with_name("custom.md")
        extra.write_text("mine")
        with self.assertRaisesRegex(ValueError, "Preserve"):
            install(self.project, self.catalog, live=True)
        self.assertEqual(extra.read_text(), "mine")

    def test_preserve_edits(self):
        install(self.project, self.catalog)
        previous = self.skill.read_bytes()
        self.skill.write_bytes(b"my custom instructions")
        with self.assertRaises(ValueError):
            install(self.project, self.catalog)
        self.assertEqual(self.skill.read_bytes(), b"my custom instructions")
        self.skill.write_bytes(previous)
        custom = self.managed / "local.txt"
        custom.write_bytes(b"mine")
        with self.assertRaises(ValueError):
            install(self.project, self.catalog)
        self.assertEqual(custom.read_bytes(), b"mine")

    def test_reject_unmanaged_target_and_invalid_catalog(self):
        self.managed.mkdir()
        with self.assertRaises(ValueError):
            install(self.project, self.catalog)
        self.assertFalse(self.skill.exists())
        self.managed.rmdir()
        self.catalog.write_bytes(b"{}")
        with self.assertRaises(ValueError):
            install(self.project, self.catalog)
        self.assertFalse(self.managed.exists())
