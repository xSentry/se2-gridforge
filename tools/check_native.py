"""Compile generated simulation scripts and standalone probes without launching SE2."""

import argparse
import runpy
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("game", type=Path, help="SE2 installation root")
    parser.add_argument(
        "--probe-only",
        action="store_true",
        help="bootstrap before extracting a catalogue",
    )
    args = parser.parse_args()
    binary = args.game.resolve() / "Game2"
    if not (binary / "Game2.Simulation.dll").is_file():
        parser.error("Missing retail Game2 directory")
    compiler = ROOT / "tools" / "Compiler"
    subprocess.run(
        ["dotnet", "build", compiler, "-c", "Release", f"-p:GameDir={binary}"],
        check=True,
    )

    def check(folder):
        print(f"Checking {folder.name}", flush=True)
        subprocess.run(
            [
                "dotnet",
                "run",
                "--no-build",
                "--project",
                compiler,
                "-c",
                "Release",
                "--",
                binary,
                folder,
            ],
            check=True,
        )

    with TemporaryDirectory() as work:
        stage = Path(work)
        catalog = stage / "catalog"
        catalog.mkdir()
        shutil.copy(ROOT / "tools/probes/Catalog.cs", catalog)
        check(catalog)
        if args.probe_only:
            return
        example = runpy.run_path(str(ROOT / "examples/threshold.py"))["threshold"]()
        if len(example.parts) != 33 or len(example.cells) != 1629:
            raise ValueError("Threshold geometry differs from the reference catalogue")
        scripts = stage / "threshold"
        example.export(scripts)
        check(scripts)
        shutil.copy(ROOT / "tools/probes/ThresholdProbe.cs", scripts)
        check(scripts)


if __name__ == "__main__":
    main()
