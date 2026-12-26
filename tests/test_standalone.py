import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gridforge.catalog import snapshot

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "standalone", ROOT / "tools/standalone.py"
)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


class Standalone(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.project = self.home / "Mod X"
        self.project.mkdir()
        self.game = self.home / "library/steamapps/common/SpaceEngineers2"
        self.dll = self.game / "Game2/Game2.Simulation.dll"
        tool.write(self.dll, b"simulation")
        for group in ("Armors", "Blocks"):
            self.definition = (
                self.game / f"GameData/Vanilla/Content/{group}/Sample_Server.def"
            )
            tool.write(self.definition, b"sample")
        self.seed = self.home / "seed.json"
        row = {
            "prefab": "00000000-0000-0000-0000-000000000001",
            "size": [1, 1, 1],
            "min": [0, 0, 0],
            "faces": [],
        }
        self.seed.write_text(json.dumps(snapshot({"Plate": row}, "1.2")))

    def test_only_project_change_and_conflict(self):
        marker = self.project / "AGENTS.md"
        original = b"\xef\xbb\xbf# Welcome\r\n"
        marker.write_bytes(original)
        tool.register(self.project)
        first = marker.read_bytes()
        self.assertTrue(first.startswith(original))
        self.assertIn(b"$gridforge", first)
        tool.register(self.project)
        self.assertEqual(first, marker.read_bytes())
        self.assertEqual([marker], list(self.project.iterdir()))
        marker.write_bytes(first.replace(b"$gridforge", b"edited"))
        with self.assertRaises(ValueError):
            tool.register(self.project)

    def test_preserve_modified_skill(self):
        folder = self.home / "skills/gridforge"
        tool.publish_skill(folder, self.home)
        skill = folder / "SKILL.md"
        skill.write_text("custom")
        with self.assertRaises(ValueError):
            tool.publish_skill(folder, self.home)
        self.assertEqual("custom", skill.read_text())

    def test_split_libraries(self):
        steam = self.home / "Steam"
        sdk = steam / "steamapps/common/Space Engineers 2 - Mod SDK"
        for kind in ("Assets", "Content"):
            (sdk / f"GameData/Vanilla/{kind}/Blocks").mkdir(parents=True)
        tool.write(
            steam / "steamapps/libraryfolders.vdf",
            ('"path" ' + json.dumps(str(self.home / "library"))).encode(),
        )
        with patch.dict(os.environ, GRIDFORGE_GAME="", GRIDFORGE_SDK=""):
            self.assertEqual((self.game, sdk), tool.discover(steam))
            with (
                patch.dict(os.environ, GRIDFORGE_GAME="nonexistent"),
                self.assertRaises(ValueError),
            ):
                tool.discover(steam)

    @patch.object(tool, "game_version", return_value="1.2")
    @patch.object(tool, "probe")
    def test_refresh_and_reject_failed_probe(self, probe, version):
        def collect(*args):
            return tool.catalogue(self.home, self.game, None, *args)

        first = collect(self.seed)
        self.assertEqual(first, collect())
        probe.assert_not_called()
        self.definition.write_bytes(b"edited")
        with self.assertRaises(ValueError):
            collect(None, True)
        probe.assert_not_called()
        probe.side_effect = lambda game, output, py: shutil.copyfile(self.seed, output)
        second = collect()
        self.assertNotEqual(first, second)
        probe.assert_called_once()
        self.dll.write_bytes(b"update")
        version.return_value = "1.3"
        with self.assertRaisesRegex(ValueError, "mismatch"):
            collect()
        self.assertEqual(2, len(list(self.home.glob("catalogs/*/catalog.json"))))
        self.assertEqual(self.seed.read_bytes(), first.read_bytes())

    @patch.object(tool, "game_version", return_value="1.2")
    @patch.object(tool, "probe")
    def test_update_during_extraction(self, probe, version):
        def changed(game, output, py):
            shutil.copyfile(self.seed, output)
            self.dll.write_bytes(b"changed")

        probe.side_effect = changed
        with self.assertRaisesRegex(ValueError, "changed"):
            tool.catalogue(self.home, self.game, None)
        self.assertFalse((self.home / "catalogs").exists())

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_fast_forward_and_refuse_edits(self):
        origin = self.home / "origin"
        clone = self.home / "source"

        def git(*args):
            subprocess.run(
                ["git", *args],
                cwd=self.home,
                env=dict(os.environ),
                check=True,
                timeout=3,
                stdout=subprocess.DEVNULL,
            )

        git("init", "-b", "main", origin)

        def commit(value):
            (origin / "file").write_text(value)
            git("-C", origin, "add", "file")
            git(
                "-C",
                origin,
                "-c",
                "user.name=Test",
                "-c",
                "user.email=t@example.org",
                "-c",
                "commit.gpgsign=false",
                "commit",
                "-m",
                "test: change file",
            )

        commit("old")
        git("clone", origin.as_uri(), clone)
        commit("new")
        with (
            patch.object(tool, "ROOT", clone),
            patch.object(tool, "UPSTREAM", origin.as_uri()),
        ):
            self.assertTrue(tool.update())
            self.assertEqual("new", (clone / "file").read_text())
            self.assertFalse(tool.update())
            (clone / "file").write_text("local")
            with self.assertRaisesRegex(ValueError, "changed"):
                tool.update()
            self.assertEqual("local", (clone / "file").read_text())

    @unittest.skipUnless(os.name == "nt", "Windows launcher")
    def test_private_wrapper(self):
        import venv

        venv.EnvBuilder(with_pip=False).create(self.home / "venv")
        tool.write(
            self.home / "source/tools/standalone.py", Path(tool.__file__).read_bytes()
        )
        shutil.copytree(ROOT / "src/gridforge", self.home / "source/src/gridforge")
        work = tool.workspace(self.home, self.project, self.seed, None)
        self.assertNotEqual(work, tool.workspace(self.home, None, self.seed, None))
        result = subprocess.check_output(
            [work / "gridforge.cmd", "query", "Plate"],
            cwd=self.project,
            text=True,
            timeout=5,
        )
        self.assertIn("Plate", json.loads(result))
        self.assertEqual([], list(self.project.iterdir()))
