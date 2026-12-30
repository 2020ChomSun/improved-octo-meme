#!/usr/bin/env python3
"""Assemble one easy-to-install ZIP for each supported operating system."""

from pathlib import Path
import shutil
import zipfile


ROOT = Path(__file__).resolve().parent
ARTIFACT_ROOT = ROOT / "release_artifacts"
PLATFORMS = {
    "windows": "START_HERE.exe",
    "macos": "START_HERE.app",
    "linux": "START_HERE",
}

README = """Mailing List System installation
================================

Extract this ZIP file, then open the launcher:

Windows: START_HERE.exe
macOS:   START_HERE.app
Linux:   START_HERE

Choose Install to install or update the app in Documents/MAILINGLISTSYSTEM,
or choose No to cancel. Your existing CSV records, backups, letters, and reports
in that installation folder are preserved. The release ZIP does not include
the developer's mailing-list data. Offline translation models are included.

The loader creates empty CSV tables and the clean working-folder layout. The
first release build may take longer because it includes offline translation
models. It installs only the application payload for the detected OS.
"""


def main() -> int:
    release_root = ROOT / "release_bundle"
    missing: list[str] = []
    for platform, launcher_name in PLATFORMS.items():
        artifact_dir = ARTIFACT_ROOT / platform
        launcher = artifact_dir / launcher_name
        payload = artifact_dir / "payload" / platform
        if not launcher.exists() or not payload.is_dir():
            missing.append(platform)

    if missing:
        print(
            "Missing platform artifacts: " + ", ".join(missing)
            + ". Run build_release.py on each operating system, then assemble again."
        )
        return 1

    if release_root.exists():
        shutil.rmtree(release_root)
    release_root.mkdir()
    for platform, launcher_name in PLATFORMS.items():
        artifact_dir = ARTIFACT_ROOT / platform
        launcher = artifact_dir / launcher_name
        payload = artifact_dir / "payload" / platform
        platform_bundle = release_root / platform
        platform_bundle.mkdir()
        if launcher.is_dir():
            shutil.copytree(launcher, platform_bundle / launcher_name)
        else:
            shutil.copy2(launcher, platform_bundle / launcher_name)
        shutil.copytree(payload, platform_bundle / "payload" / platform)
        (platform_bundle / "README_INSTALL.txt").write_text(
            README, encoding="utf-8"
        )

        zip_path = ROOT / f"MailingListSystem_{platform}_Installer.zip"
        if zip_path.exists():
            zip_path.unlink()
        with zipfile.ZipFile(
            zip_path, "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for path in sorted(platform_bundle.rglob("*")):
                if path.is_file():
                    compression = (
                        zipfile.ZIP_STORED
                        if path.suffix.casefold() == ".argosmodel"
                        else zipfile.ZIP_DEFLATED
                    )
                    archive.write(
                        path,
                        path.relative_to(platform_bundle),
                        compress_type=compression,
                    )
        print(f"Created {zip_path}")

    stale_combined_zip = ROOT / "MailingListSystem_Installer.zip"
    if stale_combined_zip.exists():
        stale_combined_zip.unlink()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
