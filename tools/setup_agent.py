"""Install a private GridForge environment and project skill without network access."""

import argparse
import hashlib
import json
import os
import runpy
import shutil
import stat
import sysconfig
import tempfile
import venv
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src/gridforge"
SKILL = Path(".agents/skills/gridforge/SKILL.md")
MARKER = "installation.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reject_link(path):
    if path.is_symlink() or (
        path.exists()
        and getattr(path.lstat(), "st_file_attributes", 0)
        & stat.FILE_ATTRIBUTE_REPARSE_POINT
    ):
        raise ValueError(f"Refusing a linked installation path: {path}")


def inventory(directory):
    files = {}
    for folder, dirs, names in os.walk(directory):
        for name in dirs + names:
            path = Path(folder) / name
            reject_link(path)
            if path != directory / MARKER:
                files[path.relative_to(directory).as_posix()] = (
                    None if path.is_dir() else digest(path)
                )
    return files


def prepare(directory, catalog, sdk=None):
    env = directory / "venv"
    venv.EnvBuilder(with_pip=False, symlinks=False).create(env)
    package = env / "Lib/site-packages/gridforge"
    for source in [*PACKAGE.glob("*.py"), PACKAGE / "runtime/Forge.cs"]:
        target = package / source.relative_to(PACKAGE)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    for asset in (
        "examples/shift.json",
        "examples/courier.py",
        "examples/dart.py",
        "examples/marmot.py",
        "examples/beacon.py",
        "docs/npc.md",
        "docs/preview.md",
        "docs/design.md",
        "docs/render.md",
        "docs/engineering.md",
        "docs/mobility.md",
        "docs/components.md",
    ):
        target = directory / asset
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / asset, target)
    (directory / ".gitignore").write_bytes(b"*\n")
    # Keep private paths out of the command interpreter, including %, ! and Unicode.
    extra = ""
    if sdk:
        # Reuse the optional packages of the installing environment for
        # render only. Keep the project's private copy of GridForge first.
        extra = (
            f"os.environ['GRIDFORGE_SDK'] = {str(sdk)!a}\n"
            "if 'render' in sys.argv[1:4]:\n"
            f"    sys.path.append({sysconfig.get_path('purelib')!a})\n"
        )
    (directory / "run.py").write_text(
        "import os, runpy, sys\n"
        f"os.environ['GRIDFORGE_CATALOG'] = {str(catalog)!a}\n"
        + extra
        + "runpy.run_module('gridforge', run_name='__main__', alter_sys=True)\n",
        encoding="ascii",
    )
    (directory / "gridforge.cmd").write_bytes(
        b"@echo off\r\nsetlocal DisableDelayedExpansion\r\n"
        b'"%~dp0venv\\Scripts\\python.exe" -I -B "%~dp0run.py" %*\r\n'
        b"exit /b %errorlevel%\r\n"
    )


def install(project, catalog, sdk=None):
    if os.name != "nt":
        raise ValueError("Project setup currently requires Windows")
    project = project.resolve(strict=True)
    if not project.is_dir():
        raise ValueError("Choose an existing project directory")
    catalog = catalog.resolve(strict=True)
    if sdk:
        sdk = sdk.resolve(strict=True)
        if not (sdk / "GameData/Vanilla/Assets/Blocks").is_dir():
            raise ValueError(
                "Choose the Mod SDK folder containing GameData/Vanilla/Assets/Blocks"
            )
        if not all(
            find_spec(name) for name in ("assimp_py", "numpy", "moderngl", "PIL")
        ):
            raise ValueError(
                "Run setup with the environment containing GridForge's render extra"
            )
    blocks = runpy.run_path(str(PACKAGE / "catalog.py"))["load_catalog"](catalog)
    directory = project / ".gridforge"
    skill = project / SKILL
    for path in [
        directory,
        *(project / part for part in reversed(SKILL.parents)),
        skill,
    ]:
        reject_link(path)
    source = ROOT / "skills/gridforge/SKILL.md"
    expected_skill = digest(source)
    managed = directory.exists()
    if managed:
        marker = directory / MARKER
        reject_link(marker)
        if not marker.is_file():
            raise ValueError(f"Unmanaged installation: {directory}")
        record = json.loads(marker.read_text(encoding="utf-8"))
        if (
            not isinstance(record, dict)
            or record.get("gridforge") != 1
            or record.get("files") != inventory(directory)
        ):
            raise ValueError(f"Unmanaged or changed contents: {directory}")
        expected_skill = record.get("skill")
    if skill.exists() and digest(skill) not in (expected_skill, digest(source)):
        raise ValueError(f"Preserve the existing skill: {skill}")

    with tempfile.TemporaryDirectory(dir=project, prefix=".gf-install-") as tmp:
        staged = Path(tmp) / "new"
        previous = Path(tmp) / "previous"
        prepare(staged, catalog, sdk)
        record = {"gridforge": 1, "files": inventory(staged), "skill": digest(source)}
        (staged / MARKER).write_text(
            json.dumps(record, sort_keys=True), encoding="utf-8"
        )
        new_skill = Path(tmp) / "SKILL.md"
        shutil.copyfile(source, new_skill)
        skill.parent.mkdir(parents=True, exist_ok=True)
        if managed:
            directory.rename(previous)
        try:
            staged.rename(directory)
            new_skill.replace(skill)
        except OSError:
            if not staged.exists():
                directory.rename(staged)
            if previous.exists():
                previous.rename(directory)
            raise
    return {
        "command": str(directory / "gridforge.cmd"),
        "skill": str(skill),
        "blocks": len(blocks),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument(
        "--sdk", type=Path, help="enable optional rendering from this installed Mod SDK"
    )
    args = parser.parse_args()
    try:
        print(json.dumps(install(args.project, args.catalog, args.sdk)))
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
