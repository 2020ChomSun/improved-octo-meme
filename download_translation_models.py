#!/usr/bin/env python3
"""Download the pinned-at-build Argos model packages used for offline translation."""

from __future__ import annotations

import concurrent.futures
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
from urllib.error import URLError
from urllib.request import Request, urlopen
import zipfile

from translation_model_catalog import SUPPORTED_TRANSLATION_CODES


ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "TranslationModels"
INDEX_URL = "https://raw.githubusercontent.com/argosopentech/argospm-index/main/index.json"
MANIFEST_FIELDS = (
    "Language Code",
    "Language Name",
    "Package Version",
    "Model License",
    "Model File",
    "Source URL",
    "SHA256",
    "Size Bytes",
)
ARGOS_TRAINED_CODES = frozenset({"es", "ga", "it", "ko", "sv"})
OPUS_MT_CODES = SUPPORTED_TRANSLATION_CODES - ARGOS_TRAINED_CODES
LICENSE_DISCUSSION_URL = (
    "https://community.libretranslate.com/t/model-licenses-for-argos-translate/2442"
)


def model_license(code: str) -> str:
    if code in ARGOS_TRAINED_CODES:
        return "CC0-1.0 (Argos-trained)"
    if code in OPUS_MT_CODES:
        return "CC-BY-4.0 (OPUS-MT)"
    raise ValueError(f"No model license is recorded for language code {code!r}.")


def load_model_sources() -> dict[str, dict[str, str]]:
    request = Request(INDEX_URL, headers={"User-Agent": "MailingListSystem-model-bundler"})
    with urlopen(request, timeout=60) as response:
        entries = json.load(response)

    sources: dict[str, dict[str, str]] = {}
    for entry in entries:
        code = entry.get("to_code")
        if entry.get("from_code") != "en" or code not in SUPPORTED_TRANSLATION_CODES:
            continue
        url = next(
            (link for link in entry.get("links", []) if link.startswith("https://")),
            "",
        )
        if not url:
            continue
        sources[code] = {
            "language_name": entry["to_name"],
            "package_version": entry["package_version"],
            "url": url,
            "filename": f"en_{code}.argosmodel",
        }

    missing = SUPPORTED_TRANSLATION_CODES - sources.keys()
    if missing:
        raise RuntimeError(
            "No English-to-target Argos model is listed for: "
            + ", ".join(sorted(missing))
        )
    return sources


def package_metadata(
    path: Path,
    expected_code: str,
    expected_version: str,
) -> dict[str, str]:
    try:
        with zipfile.ZipFile(path) as archive:
            metadata_name = next(
                name for name in archive.namelist() if name.endswith("/metadata.json")
            )
            with archive.open(metadata_name) as metadata_file:
                metadata = json.load(metadata_file)
    except (OSError, StopIteration, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        raise ValueError(f"{path.name} is not a valid Argos model package: {exc}") from exc
    if metadata.get("from_code") != "en" or metadata.get("to_code") != expected_code:
        raise ValueError(
            f"{path.name} contains {metadata.get('from_code')}→{metadata.get('to_code')}, "
            f"not en→{expected_code}."
        )
    if metadata.get("package_version") != expected_version:
        raise ValueError(
            f"{path.name} has package version {metadata.get('package_version')!r}, "
            f"not the indexed version {expected_version!r}."
        )
    return metadata


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_one(
    item: tuple[str, dict[str, str]],
) -> dict[str, str]:
    code, source = item
    target_path = MODEL_DIR / source["filename"]
    if not target_path.is_file():
        temporary_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                "wb",
                dir=MODEL_DIR,
                prefix=f"{target_path.name}.",
                suffix=".download",
                delete=False,
            ) as output:
                temporary_path = Path(output.name)
                request = Request(
                    source["url"],
                    headers={"User-Agent": "MailingListSystem-model-bundler"},
                )
                with urlopen(request, timeout=120) as response:
                    shutil.copyfileobj(response, output)
            package_metadata(temporary_path, code, source["package_version"])
            os.replace(temporary_path, target_path)
        except (OSError, URLError, ValueError):
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
            raise
    package_metadata(target_path, code, source["package_version"])
    return {
        "Language Code": code,
        "Language Name": source["language_name"],
        "Package Version": source["package_version"],
        "Model License": model_license(code),
        "Model File": target_path.name,
        "Source URL": source["url"],
        "SHA256": sha256_file(target_path),
        "Size Bytes": str(target_path.stat().st_size),
    }


def write_model_notices(rows: list[dict[str, str]]) -> None:
    codes_by_license: dict[str, list[str]] = {}
    for row in rows:
        codes_by_license.setdefault(row["Model License"], []).append(
            row["Language Code"].upper()
        )

    lines = [
        "Offline translation model third-party notices",
        "",
        "Argos Translate lists its software under the MIT License. The language-model",
        "license classifications below are from the Argos maintainer's model-license",
        f"statement: {LICENSE_DISCUSSION_URL}",
        "",
    ]
    for license_name, codes in sorted(codes_by_license.items()):
        lines.append(f"{license_name}: {', '.join(sorted(codes))}")
    lines.extend(
        [
            "",
            "Each .argosmodel archive is kept intact and contains its own README.md",
            "with model-specific training-data and embedded-component attribution.",
            "Review that README when redistributing or updating an individual model.",
            "CC-BY-4.0 license: https://creativecommons.org/licenses/by/4.0/",
            "Argos Translate MIT license: https://github.com/argosopentech/argos-translate/blob/master/LICENSE",
            "",
        ]
    )
    notice_path = MODEL_DIR / "THIRD_PARTY_NOTICES.txt"
    notice_path.write_text("\n".join(lines), encoding="utf-8")


def write_manifest(rows: list[dict[str, str]]) -> None:
    manifest_path = MODEL_DIR / "manifest.csv"
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            newline="",
            dir=MODEL_DIR,
            prefix="manifest.",
            suffix=".tmp",
            delete=False,
        ) as file:
            temporary_path = Path(file.name)
            writer = csv.DictWriter(file, fieldnames=MANIFEST_FIELDS)
            writer.writeheader()
            writer.writerows(sorted(rows, key=lambda row: row["Language Code"]))
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary_path, manifest_path)
    except BaseException:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise


def main() -> int:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    sources = load_model_sources()
    rows: list[dict[str, str]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        futures = {
            executor.submit(download_one, item): item[0]
            for item in sorted(sources.items())
        }
        for future in concurrent.futures.as_completed(futures):
            row = future.result()
            rows.append(row)
            print(
                f"Ready: {row['Language Name']} ({row['Language Code'].upper()}) "
                f"{int(row['Size Bytes']) / 1_000_000:.1f} MB"
            )

    write_manifest(rows)
    write_model_notices(rows)
    total_bytes = sum(int(row["Size Bytes"]) for row in rows)
    print(
        f"Downloaded and verified {len(rows)} offline models "
        f"({total_bytes / 1_000_000_000:.2f} GB)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
