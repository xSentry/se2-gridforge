"""One bounded compiler operation per invocation. Never starts the game."""

import argparse
import hashlib
import json
import runpy
import shutil
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
COMPILER = ROOT / "tools/Compiler"
DLL = COMPILER / "bin/Release/net9.0-windows/Compiler.dll"


def fingerprint(directory):
    return {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(directory.glob("*.cs"))
    }


def stage(case, destination):
    probes = ROOT / "tools/probes"
    if case == "catalog":
        shutil.copy(probes / "Catalog.cs", destination)
    else:
        example = runpy.run_path(str(ROOT / "examples/threshold.py"))["threshold"]()
        if len(example.parts) != 33 or len(example.cells) != 1629:
            raise ValueError("Threshold geometry differs from the reference catalogue")
        if case == "builder":
            from gridforge import export

            export("Threshold", [example], destination, target="builder")
        else:
            example.export(destination)
        if case in ("spawn", "reload"):
            source = (probes / "ThresholdProbe.cs").read_text(encoding="utf-8")
            token = "GF-" + ("Reload" if case == "reload" else "Threshold") + "-Offline"
            (destination / "ThresholdProbe.cs").write_text(
                source.replace("LAB_TOKEN", token), encoding="utf-8", newline="\n"
            )


def main():
    start = time.monotonic()
    parser = argparse.ArgumentParser()
    parser.add_argument("game", type=Path)
    parser.add_argument(
        "--case",
        choices=["builder", "build", "catalog", "threshold", "spawn", "reload"],
        default="threshold",
    )
    parser.add_argument(
        "--probe-only", dest="case", action="store_const", const="catalog"
    )
    parser.add_argument("--playtest", action="store_true")
    args = parser.parse_args()
    dll = (
        COMPILER / "bin/Release/net10.0-windows/Compiler.dll" if args.playtest else DLL
    )
    binary = args.game.resolve() / "Game2"
    if not (binary / "Game2.Simulation.dll").is_file():
        parser.error("Missing retail Game2 directory")
    with TemporaryDirectory() as work:
        folder = Path(work)
        if args.case == "build":
            cmd = ["dotnet", "build", COMPILER, "-c", "Release", f"-p:GameDir={binary}"]
            if args.playtest:
                cmd.append("-p:Playtest=true")
        else:
            if not dll.exists():
                parser.error("First run --case build")
            stage(args.case, folder)
            cmd = ["dotnet", dll, binary, folder]
        manifest = fingerprint(folder)
        subprocess.run(cmd, check=True, timeout=max(0, 9 - (time.monotonic() - start)))
    print(
        json.dumps(
            {
                "case": args.case,
                "source_sha256": manifest,
                "seconds": round(time.monotonic() - start, 3),
                "launches": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
