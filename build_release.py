#!/usr/bin/env python3
"""Build one OS-specific installer artifact for a combined release ZIP."""

from pathlib import Path
import importlib.util
import shutil
import subprocess
import sys

import build_app


ROOT = Path(__file__).resolve().parent


def current_platform_key() -> str:
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    if sys.platform.startswith("linux"):
        return "linux"
    raise RuntimeError(f"Unsupported build platform: {sys.platform}")


def find_app_entry(dist_dir: Path) -> Path:
    bundle = dist_dir / "MailingListSystem.app"
    if bundle.is_dir():
        return bundle
    executable = dist_dir / (
        "MailingListSystem.exe" if sys.platform.startswith("win") else "MailingListSystem"
    )
    if executable.is_file():
        return executable
    raise FileNotFoundError(f"Could not find the built app in {dist_dir}.")


def main() -> int:
    if importlib.util.find_spec("PyInstaller") is None:
        print(f"PyInstaller is not installed. Run: {sys.executable} -m pip install pyinstaller")
        return 1

    if build_app.main() != 0:
        return 1
    key = current_platform_key()
    dist_dir = ROOT / "dist"
    artifact_dir = ROOT / "release_artifacts" / key
    if artifact_dir.exists():
        shutil.rmtree(artifact_dir)
    payload_dir = artifact_dir / "payload" / key
    payload_dir.mkdir(parents=True)

    app_entry = find_app_entry(dist_dir)
    destination = payload_dir / app_entry.name
    if app_entry.is_dir():
        shutil.copytree(app_entry, destination)
    else:
        shutil.copy2(app_entry, destination)
    for resource_name in ("Pictures", "TranslationModels"):
        source = dist_dir / resource_name
        if source.is_dir():
            shutil.copytree(source, payload_dir / resource_name)
    (payload_dir / "app_entry.txt").write_text(app_entry.name + "\n", encoding="utf-8")

    work_dir = artifact_dir / "loader_build"
    launcher_dist = artifact_dir / "loader_dist"
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--clean",
        "--noconfirm",
        "--onefile",
        "--name",
        "START_HERE",
        "--distpath",
        str(launcher_dist),
        "--workpath",
        str(work_dir),
        "--specpath",
        str(work_dir),
    ]
    if sys.platform in ("darwin",) or sys.platform.startswith("win"):
        command.append("--windowed")
    command.append(str(ROOT / "installer_loader.py"))
    subprocess.run(command, cwd=ROOT, check=True)

    launcher = launcher_dist / "START_HERE.app"
    if not launcher.exists():
        launcher = launcher_dist / ("START_HERE.exe" if sys.platform.startswith("win") else "START_HERE")
    if not launcher.exists():
        raise FileNotFoundError("PyInstaller did not produce the platform installer launcher.")
    shutil.copytree(launcher, artifact_dir / launcher.name) if launcher.is_dir() else shutil.copy2(
        launcher, artifact_dir / launcher.name
    )
    shutil.rmtree(launcher_dist, ignore_errors=True)
    shutil.rmtree(work_dir, ignore_errors=True)
    print(f"Built {key} release artifact in {artifact_dir}.")
    print("Build on Windows, macOS, and Linux, then run assemble_release.py.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
