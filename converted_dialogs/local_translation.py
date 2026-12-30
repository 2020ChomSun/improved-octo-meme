"""Local Argos translation using bundled English-to-language model packages."""

from __future__ import annotations

from pathlib import Path
import sys

from translation_model_catalog import SUPPORTED_TRANSLATION_CODES, UNAVAILABLE_TARGETS


def translation_models_dir(app_root: Path) -> Path:
    """Find model archives under the writable installation or source root."""
    return Path(app_root) / "TranslationModels"


def translate_from_english(
    text: str,
    target_code: str,
    app_root: Path,
) -> str:
    """Translate English text locally, installing a bundled package on first use."""
    code = target_code.strip().lower()
    if code == "en":
        return text
    if code in UNAVAILABLE_TARGETS:
        raise ValueError(
            f"{UNAVAILABLE_TARGETS[code]} translation is not included in this release."
        )
    if code not in SUPPORTED_TRANSLATION_CODES:
        raise ValueError(f"No bundled English translation model is configured for {code!r}.")

    model_path = translation_models_dir(app_root) / f"en_{code}.argosmodel"
    if not model_path.is_file():
        raise FileNotFoundError(
            f"The bundled {code.upper()} translation model is missing: {model_path}"
        )
    try:
        import argostranslate.package
        import argostranslate.translate
    except ImportError as exc:
        missing_module = exc.name or "argostranslate"
        if getattr(sys, "frozen", False):
            guidance = (
                "The packaged app is missing a translation dependency. Rebuild it "
                "after installing the dependencies in requirements.txt."
            )
        else:
            requirements_path = Path(app_root) / "requirements.txt"
            install_command = (
                f'"{sys.executable}" -m pip install -r "{requirements_path}"'
            )
            guidance = (
                f"Install dependencies into this Python environment with:\n"
                f"{install_command}"
            )
        raise RuntimeError(
            f"Could not import Python module {missing_module!r} using "
            f"{sys.executable}.\n{guidance}"
        ) from exc

    installed = argostranslate.package.get_installed_packages()
    if not any(
        package.from_code == "en" and package.to_code == code
        for package in installed
    ):
        argostranslate.package.install_from_path(str(model_path))

    translated = argostranslate.translate.translate(text, "en", code)
    if text.strip() and not translated.strip():
        raise RuntimeError(f"The local {code.upper()} translation returned empty text.")
    return translated
