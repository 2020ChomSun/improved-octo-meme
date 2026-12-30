#!/usr/bin/env python3
"""Build the current-platform app and its static runtime resources."""

from pathlib import Path
import importlib.util
import shutil
import subprocess
import sys

from translation_model_catalog import SUPPORTED_TRANSLATION_CODES


ROOT = Path(__file__).resolve().parent


def validate_translation_models() -> Path:
    model_dir = ROOT / "TranslationModels"
    missing = [
        f"en_{code}.argosmodel"
        for code in sorted(SUPPORTED_TRANSLATION_CODES)
        if not (model_dir / f"en_{code}.argosmodel").is_file()
    ]
    if missing:
        raise FileNotFoundError(
            "The offline translation model bundle is incomplete. Run "
            f"{sys.executable} download_translation_models.py first. Missing: "
            + ", ".join(missing)
        )
    return model_dir


def main() -> int:
    if importlib.util.find_spec("PyInstaller") is None:
        print(f"PyInstaller is not installed. Run: {sys.executable} -m pip install pyinstaller")
        return 1

    try:
        model_dir = validate_translation_models()
    except FileNotFoundError as exc:
        print(exc)
        return 1

    dist_dir = ROOT / "dist"
    dist_dir.mkdir(exist_ok=True)
    for stale_name in (
        "MailingListSystem",
        "MailingListSystem.exe",
        "MailingListSystem.app",
        "TranslationModels",
        "Pictures",
        "RecoveryVault",
    ):
        stale_path = dist_dir / stale_name
        if stale_path.is_dir():
            shutil.rmtree(stale_path)
        elif stale_path.exists():
            stale_path.unlink()

    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--clean",
        "--noconfirm",
        "--onefile",
        "--name",
        "MailingListSystem",
        "--collect-all",
        "argostranslate",
        "--collect-all",
        "ctranslate2",
        "--collect-all",
        "sentencepiece",
    ]
    command.append("--windowed")
    command.append(str(ROOT / "mailing_list_system.py"))

    subprocess.run(command, cwd=ROOT, check=True)
    for resource_name, source in (
        ("TranslationModels", model_dir),
        ("Pictures", ROOT / "Pictures"),
    ):
        destination = dist_dir / resource_name
        if destination.exists():
            shutil.rmtree(destination)
        if source.is_dir():
            shutil.copytree(source, destination)

    stale_vault = dist_dir / "RecoveryVault"
    if stale_vault.exists():
        shutil.rmtree(stale_vault)
    app_bundle = dist_dir / "MailingListSystem.app"
    executable = dist_dir / ("MailingListSystem.exe" if sys.platform.startswith("win") else "MailingListSystem")
    if not app_bundle.exists() and not executable.is_file():
        raise FileNotFoundError("PyInstaller completed without producing the expected app executable.")
    print("Current-platform build complete in dist/. User data is not included.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
