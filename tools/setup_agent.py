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


def _junction(target, link):
    # Directory junctions work on Windows without developer mode. Never follow
    # a managed link while inspecting, replacing or rolling back an installation.
    import _winapi

    _winapi.CreateJunction(str(target.resolve(strict=True)), str(link))


def _linked(link, target):
    return getattr(
        link.lstat(), "st_reparse_tag", None
    ) == stat.IO_REPARSE_TAG_MOUNT_POINT and link.resolve(
        strict=True
    ) == target.resolve(strict=True)


def inventory(directory, *, live=False):
    files = {}
    for folder, dirs, names in os.walk(directory):
        for name in dirs + names:
            path = Path(folder) / name
            if live and path.parent == directory and name in ("docs", "examples"):
                # Older installs can have a dangling junction to retired assets.
                if name == "examples":
                    if (
                        getattr(path.lstat(), "st_reparse_tag", None)
                        != stat.IO_REPARSE_TAG_MOUNT_POINT
                        or path.resolve(strict=False) != ROOT / name
                    ):
                        raise ValueError(f"Unexpected legacy link: {path}")
                elif not _linked(path, ROOT / name):
                    raise ValueError(f"Unexpected shared directory: {path}")
                if name in dirs:
                    dirs.remove(name)
                files[name] = "shared"
                continue
            reject_link(path)
            if path != directory / MARKER:
                files[path.relative_to(directory).as_posix()] = (
                    None if path.is_dir() else digest(path)
                )
    return files


def prepare(directory, catalog, sdk=None, *, live=False):
    env = directory / "venv"
    venv.EnvBuilder(with_pip=False, symlinks=False).create(env)
    for name in ("LICENSE", "README.md", "ARCHITECTURE.md"):
        shutil.copyfile(ROOT / name, directory / name)
    if live:
        _junction(ROOT / "docs", directory / "docs")
        # A fresh interpreter reads the shared Python sources and C# runtime.
        # Fail explicitly if the checkout moves, even with a wheel installed.
        (env / "Lib/site-packages/gridforge.pth").write_text(
            f"import sys; sys.path.insert(0, {str(ROOT / 'src')!a})\n", encoding="ascii"
        )
    else:
        package = env / "Lib/site-packages/gridforge"
        for source in [
            *PACKAGE.glob("*.py"),
            PACKAGE / "runtime/Forge.cs",
            PACKAGE / "bridge/Bridge.csproj",
            PACKAGE / "bridge/Program.cs",
        ]:
            target = package / source.relative_to(PACKAGE)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        for asset in (
            "docs/blueprints.md",
            "docs/components.md",
            "docs/construction.md",
            "docs/contract.md",
            "docs/design.md",
            "docs/distribution.md",
            "docs/engineering.md",
            "docs/evidence.md",
            "docs/form.md",
            "docs/integration.md",
            "docs/landing-gear.md",
            "docs/mobility.md",
            "docs/mods.md",
            "docs/native.md",
            "docs/npc.md",
            "docs/operations.md",
            "docs/preview.md",
            "docs/quickstart.md",
            "docs/render.md",
            "docs/space.md",
            "docs/stations.md",
            "docs/workflows.md",
        ):
            target = directory / asset
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / asset, target)
    (directory / ".gitignore").write_bytes(b"*\n")
    # Keep private paths out of the command interpreter, including %, ! and Unicode.
    extra = ""
    if live:
        extra += (
            f"if not os.path.isfile({str(PACKAGE / '__init__.py')!a}):\n"
            "    raise SystemExit('Missing live GridForge checkout. Rerun setup.')\n"
        )
    if sdk:
        # Reuse the optional packages of the installing environment for
        # render and inspection. Keep the project's private copy of GridForge first.
        extra += (
            f"os.environ['GRIDFORGE_SDK'] = {str(sdk)!a}\n"
            "if {'render', 'view', 'inspect'}.intersection(sys.argv[1:4]):\n"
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


def install(project, catalog, sdk=None, *, live=False):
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
    blocks = runpy.run_path(str(PACKAGE / "catalog.py"))["load_catalog"](catalog)
    directory = project / ".gridforge"
    skill = project / SKILL
    for path in (directory, project / ".agents", project / ".agents/skills"):
        reject_link(path)
    source = ROOT / "skills/gridforge/SKILL.md"
    expected_skill = digest(source)
    managed = directory.exists()
    linked = False
    if managed:
        marker = directory / MARKER
        reject_link(marker)
        if not marker.is_file():
            raise ValueError(f"Unmanaged installation: {directory}")
        record = json.loads(marker.read_text(encoding="utf-8"))
        linked = isinstance(record, dict) and record.get("live") is True
        if (
            not isinstance(record, dict)
            or record.get("gridforge") != 1
            or record.get("files") != inventory(directory, live=linked)
        ):
            raise ValueError(f"Unmanaged or changed contents: {directory}")
        expected_skill = record.get("skill")
    if linked:
        if not _linked(skill.parent, source.parent):
            raise ValueError(f"Unexpected skill link: {skill.parent}")
    else:
        reject_link(skill.parent)
        reject_link(skill)
        if skill.exists() and digest(skill) not in (expected_skill, digest(source)):
            raise ValueError(f"Preserve the existing skill: {skill}")
        if (
            live
            and skill.parent.exists()
            and any(f != skill for f in skill.parent.iterdir())
        ):
            raise ValueError(f"Preserve additional skill files: {skill.parent}")

    with tempfile.TemporaryDirectory(dir=project, prefix=".gf-install-") as tmp:
        staged = Path(tmp) / "new"
        previous = Path(tmp) / "previous"
        prepare(staged, catalog, sdk, live=live)
        record = {
            "gridforge": 1,
            "files": inventory(staged, live=live),
            "live": live,
            "sdk": str(sdk) if sdk else None,
            "skill": None if live else digest(source),
        }
        (staged / MARKER).write_text(
            json.dumps(record, sort_keys=True), encoding="utf-8"
        )
        # Swap the directory only when transitioning to or from a junction.
        target = skill.parent if live or linked else skill
        new_skill = Path(tmp) / target.name
        old_skill = Path(tmp) / "old-skill"
        if live:
            _junction(source.parent, new_skill)
        elif linked:
            new_skill.mkdir()
            shutil.copyfile(source, new_skill / skill.name)
        else:
            shutil.copyfile(source, new_skill)
        target.parent.mkdir(parents=True, exist_ok=True)
        if managed:
            directory.rename(previous)
        try:
            if target.exists():
                target.rename(old_skill)
            staged.rename(directory)
            new_skill.rename(target)
        except OSError:
            if not staged.exists():
                directory.rename(staged)
            if old_skill.exists():
                old_skill.rename(target)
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
        "--sdk",
        type=Path,
        help="use this Mod SDK for logistics, mobility and rendering",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="use this shared checkout for code, skill and docs",
    )
    args = parser.parse_args()
    try:
        print(json.dumps(install(args.project, args.catalog, args.sdk, live=args.live)))
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
