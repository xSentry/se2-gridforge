"""Start a user-scoped GridForge session from its dedicated Windows checkout."""

import argparse
import hashlib
import json
import os
import re
import runpy
import stat
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "https://github.com/xSentry/se2-gridforge"
RULE = """<!-- gridforge:begin -->
Always use the user-level $gridforge skill for Space Engineers 2 grid assets,
including structures, ships, rovers and encounter layouts. Keep authoring and
review files outside this project. Bring in only requested final assets.
<!-- gridforge:end -->"""


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(data)
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def read_regular(path):
    if path.is_symlink() or (
        path.exists()
        and getattr(path.lstat(), "st_file_attributes", 0)
        & stat.FILE_ATTRIBUTE_REPARSE_POINT
    ):
        raise ValueError(f"Refusing linked file {path}")
    return path.read_bytes() if path.exists() else b""


def register(project):
    if not project.is_dir():
        raise ValueError(f"Missing project {project}")
    path = project / "AGENTS.md"
    original = read_regular(path)
    text = original.decode("utf-8-sig").replace("\r\n", "\n")
    if RULE in text:
        return
    if "<!-- gridforge:" in text or "\0" in text:
        raise ValueError(f"Review existing instructions in {path}")
    newline = b"\r\n" if b"\r\n" in original else b"\n"
    addition = (RULE + "\n").encode().replace(b"\n", newline)
    write(path, original + (newline * 2 if original else b"") + addition)


def publish_skill(folder, home):
    if folder.exists() and folder.resolve() != folder.absolute():
        raise ValueError(f"Refusing linked skill {folder}")
    skill = folder / "SKILL.md"
    stamp = home / "skill.sha256"
    data = (ROOT / "tools/skill/gridforge/SKILL.md").read_bytes()
    if skill.exists() or skill.is_symlink():
        old = read_regular(skill)
        if old == data:
            return
        if not stamp.exists() or stamp.read_text() != hashlib.sha256(old).hexdigest():
            raise ValueError(f"Preserving existing skill {skill}")
    elif folder.exists() and any(folder.iterdir()):
        raise ValueError(f"Preserving existing folder {folder}")
    write(skill, data)
    write(stamp, hashlib.sha256(data).hexdigest().encode())


def git(*args):
    return subprocess.check_output(
        ["git", *args],
        cwd=ROOT,
        text=True,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"},
        timeout=30,
    ).strip()


def update():
    if git("branch", "--show-current") != "main" or git("status", "--porcelain"):
        raise ValueError(
            "Managed checkout changed. Preserve local edits and restore clean main first."
        )
    if git("remote", "get-url", "origin").removesuffix(".git") != UPSTREAM:
        raise ValueError("Unexpected GridForge origin")
    before = git("rev-parse", "HEAD")
    try:
        git("fetch", "--quiet", "--no-tags", "origin", "refs/heads/main")
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        print(
            f"Update unavailable. Using installed GridForge {before}.", file=sys.stderr
        )
        return "unavailable"
    target = git("rev-parse", "--verify", "FETCH_HEAD^{commit}")
    if target == before:
        return "current"
    if git("rev-list", "--count", f"{target}..{before}") != "0":
        raise ValueError(
            "Managed main has local commits absent from upstream. Preserving them."
        )
    git("merge", "--ff-only", target)
    if git("rev-parse", "HEAD") != target:
        raise ValueError("GridForge did not reach the fetched revision")
    return "updated"


def environment(home):
    folder = home / "venv"
    python = folder / "Scripts/python.exe"
    stamp = folder / "dependencies.sha256"
    key = hashlib.sha256((ROOT / "pyproject.toml").read_bytes()).hexdigest()
    rebuild = not python.is_file() or not (folder / "Scripts/pip.exe").exists()
    if rebuild:
        venv.EnvBuilder(with_pip=True).create(folder)
    if rebuild or not stamp.exists() or stamp.read_text() != key:
        subprocess.run(
            [python, "-m", "pip", "install", "-e", ".[render]"],
            cwd=ROOT,
            check=True,
            stdout=sys.stderr,
        )
        write(stamp, key.encode())
    return python


def libraries(steam):
    yield steam
    config = steam / "steamapps/libraryfolders.vdf"
    if config.is_file():
        for path in re.findall(
            r'"path"\s+"([^"]+)"', config.read_text(encoding="utf-8-sig")
        ):
            yield Path(path.replace("\\\\", "\\"))


def steam_root():
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            return Path(winreg.QueryValueEx(key, "SteamPath")[0])
    except OSError:
        return Path(os.environ["ProgramFiles(x86)"]) / "Steam"


def discover(steam):
    common = [p / "steamapps/common" for p in dict.fromkeys(libraries(steam))]

    def find(variable, name, markers):
        override = os.getenv(variable)
        candidates = [Path(override)] if override else [p / name for p in common]
        for folder in candidates:
            if all((folder / marker).exists() for marker in markers):
                return folder.resolve()
        if override or variable == "GRIDFORGE_GAME":
            raise ValueError(
                f"Cannot locate {name}. Set {variable} to its installation folder."
            )

    game = find(
        "GRIDFORGE_GAME",
        "SpaceEngineers2",
        ["Game2/Game2.Simulation.dll", "GameData/Vanilla/Content/Blocks"],
    )
    sdk = find(
        "GRIDFORGE_SDK",
        "Space Engineers 2 - Mod SDK",
        ["GameData/Vanilla/Assets/Blocks", "GameData/Vanilla/Content/Blocks"],
    )
    return game, sdk


def game_version(game):
    return subprocess.check_output(
        [
            "pwsh",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            "(Get-Item -LiteralPath $env:GF_BINARY -ErrorAction Stop).VersionInfo.FileVersion",
        ],
        env={**os.environ, "GF_BINARY": str(game / "Game2/Game2.Simulation.dll")},
        text=True,
        timeout=8,
    ).strip()


def identity(game, version):
    digest = hashlib.sha256(version.encode())
    paths = [game / "Game2/Game2.Simulation.dll"]
    for group in ("Armors", "Blocks"):
        definitions = sorted(
            (game / "GameData/Vanilla/Content" / group).rglob("*_Server.def")
        )
        if not definitions:
            raise ValueError(f"Missing {group} definitions")
        paths.extend(definitions)
    for path in paths:
        digest.update(path.relative_to(game).as_posix().encode())
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    manifest = game.parent.parent / "appmanifest_1133870.acf"
    if manifest.is_file():
        match = re.search(
            r'"buildid"\s+"(\d+)"', manifest.read_text(encoding="utf-8-sig")
        )
        if match:
            digest.update(match[1].encode())
    return digest.hexdigest()


def probe(game, output, python):
    env = dict(os.environ)
    env.pop("GRIDFORGE_CATALOG", None)
    env["PATH"] = str(python.parent) + os.pathsep + env["PATH"]
    subprocess.run(
        [
            "pwsh",
            "-NoProfile",
            "-NonInteractive",
            "-File",
            ROOT / "tools/Invoke-NativeBatch.ps1",
            "-GameDir",
            game,
            "-CatalogOutput",
            output,
        ],
        cwd=ROOT,
        env=env,
        check=True,
        stdout=sys.stderr,
    )


def catalogue(home, game, python, seed=None, offline=False):
    from gridforge.catalog import load_catalog

    version = game_version(game)
    key = identity(game, version)
    target = home / "catalogs" / key / "catalog.json"
    if target.exists():
        if load_catalog(target).build != version:
            raise ValueError("Cached catalogue build mismatch")
        return target
    with tempfile.TemporaryDirectory(dir=home) as tmp:
        candidate = Path(tmp) / "catalog.json"
        if seed:
            candidate.write_bytes(seed.read_bytes())
        elif offline:
            raise ValueError(
                "No matching catalogue. Run again without --offline for a native probe."
            )
        else:
            probe(game, candidate, python)
        if (
            load_catalog(candidate).build != version
            or identity(game, game_version(game)) != key
        ):
            raise ValueError(
                "Game changed or catalogue build mismatch. Cache unchanged."
            )
        write(target, candidate.read_bytes())
    return target


def workspace(home, project, catalog, sdk):
    name = (
        hashlib.sha256(os.path.normcase(str(project.resolve())).encode()).hexdigest()
        if project
        else "standalone"
    )
    work = home / "work" / name
    config = {"catalog": str(catalog), "sdk": str(sdk) if sdk else None}
    write(work / "session.json", json.dumps(config).encode())
    write(
        work / "gridforge.cmd",
        (
            b"@echo off\r\nsetlocal DisableDelayedExpansion\r\n"
            b'"%~dp0..\\..\\venv\\Scripts\\python.exe" -I -B '
            b'"%~dp0..\\..\\source\\tools\\standalone.py" run "%~dp0session.json" %*\r\n'
            b"exit /b %errorlevel%\r\n"
        ),
    )
    return work


def run(session, args):
    from gridforge.cli import main

    config = json.loads(session.read_text())
    os.environ["GRIDFORGE_CATALOG"] = config["catalog"]
    os.environ.pop("GRIDFORGE_SDK", None)
    if config["sdk"]:
        os.environ["GRIDFORGE_SDK"] = config["sdk"]
    os.chdir(session.parent)
    sys.argv = ["gridforge", *args]
    return main()


def start():
    import msvcrt

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project", type=Path, help="Register this SE2 project in AGENTS.md"
    )
    parser.add_argument(
        "--catalog",
        type=Path,
        help="Seed a missing cache with a trusted same-build snapshot",
    )
    parser.add_argument(
        "--offline", action="store_true", help="Skip Git fetch and never launch SE2"
    )
    parser.add_argument(
        "--update-only",
        action="store_true",
        help="Refresh GridForge, dependencies and the user skill without accessing SE2 or a project",
    )
    args = parser.parse_args()
    if args.update_only and (args.offline or args.project or args.catalog):
        parser.error("Use --update-only on its own")
    home = Path(os.environ["LOCALAPPDATA"]) / "GridForge"
    if ROOT != (home / "source").resolve():
        parser.error(f"Install in {home / 'source'} first. See README.md.")
    with (home / "setup.lock").open("a+b") as lock:
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        args.update_status = "offline" if args.offline else update()
        if args.update_status == "updated":
            # Re-enter the new code without a second fetch while holding the lock.
            return runpy.run_path(__file__)["prepare"](home, args)
        return prepare(home, args)


def prepare(home, args):
    # Older launchers also enter prepare() immediately after a fast-forward.
    status = getattr(args, "update_status", "updated")
    only = getattr(args, "update_only", False)
    if only and status == "unavailable":
        raise ValueError("Could not check GitHub for updates")
    python = environment(home)
    publish_skill(Path.home() / ".agents/skills/gridforge", home)
    result = {"revision": git("rev-parse", "HEAD"), "update": status}
    if only:
        print(json.dumps(result))
        return
    game, sdk = discover(steam_root())
    catalog = catalogue(home, game, python, args.catalog, args.offline)
    write(
        home / "current.json",
        json.dumps(
            {
                "catalog": str(catalog),
                "sdk": str(sdk) if sdk else None,
                "game": str(game),
                "python": str(python),
            }
        ).encode(),
    )
    work = workspace(home, args.project, catalog, sdk)
    if args.project:
        register(args.project)
    print(
        json.dumps(
            {
                "workspace": str(work),
                "command": str(work / "gridforge.cmd"),
                "python": str(python),
                "catalog": str(catalog),
                "sdk": str(sdk) if sdk else None,
                **result,
            }
        )
    )


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "src"))
    try:
        if sys.argv[1:2] == ["run"]:
            sys.exit(run(Path(sys.argv[2]), sys.argv[3:]))
        sys.exit(start())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
