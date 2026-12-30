# Mailing List System Agent Instructions

## Project overview

- This is a cross-platform Python desktop application for managing mailing lists, return addresses, territory notes, labels, letters, translations, backups, and retention records.
- The GUI is Tkinter; converted LibreOffice dialog modules live in `converted_dialogs/`.
- `mailing_list_system.py` is the normal application entry point. `converted_dialogs/main.py` contains the launcher and controllers.
- User data is CSV-backed. `Data/mailing_list.sqlite3` is a rebuildable SQLite cache, not the source of truth.
- Offline Argos translation models are runtime resources under `TranslationModels/`.

## Working rules

- Prefer small, surgical changes that preserve existing UI control IDs, macro targets, CSV headers, and installer behavior.
- Use Python 3.12 as the CI/build baseline. Keep code compatible with the existing 3.12 and 3.14 environments.
- Put GUI widgets and control wiring in `converted_dialogs/`; put persistence and business operations in `converted_dialogs/data_store.py`.
- Keep controllers in `converted_dialogs/main.py` thin enough to connect dialogs to `MailingDataStore`.
- Reuse `BaseConvertedDialog`, `dialog_runtime.py`, `ui_theme.py`, and themed message-box helpers instead of creating new Tkinter conventions.
- Preserve package-relative and standalone-script imports. Many modules support both forms.
- Use `pathlib.Path` for filesystem work and `encoding="utf-8"` or `"utf-8-sig"` where CSV files are read.

## Data and privacy

- Never overwrite or delete real records in `CSV/`, `Data/`, `RecoveryVault/`, `Backups/`, `Labels/`, `Letters/`, or `Reports/` during validation.
- Do not copy, summarize, or expose the contents of real mailing-list data unless the user explicitly requests it.
- Use `MAILINGLISTSYSTEM_HOME` to isolate tests in a temporary application root.
- Treat `CSV/` and the Recovery Vault as potentially sensitive data. Backups and restore operations must be non-destructive and preserve existing user files.
- Preserve the fixed mailing-list and return-address CSV schemas. Update header constants and storage code together.
- SQLite changes must be a cache mirror of CSV data; do not make SQLite the primary source of truth.

## Running locally

- Install dependencies with `python -m pip install -r requirements.txt`.
- Run the app with `python mailing_list_system.py`.
- Run the converted-dialog preview with `python -m converted_dialogs`.
- When testing against isolated data, set `MAILINGLISTSYSTEM_HOME` to a temporary writable directory before starting Python.
- The environment may require a graphical display and `python3-tk`; do not assume headless GUI tests are available.

## Storage architecture

- `MailingDataStore` owns working directories, CSV access, SQLite cache synchronization, backups, imports, and retention-vault operations.
- `resolve_app_root()` resolves an installed app directory, a configured `MAILINGLISTSYSTEM_HOME`, or the source workspace.
- Keep static resources separate from writable data:
  - Static: `Pictures/`, `TranslationModels/`
  - Writable: `CSV/`, `Data/`, `Translations/`, `Labels/`, `Letters/`, `Reports/`, `Notes/`, `Records/`, `Backups/`, `RecoveryVault/`
- Release installers must not include developer/user data. Preserve the payload validation in `installer_loader.py`.

## UI conventions

- Dialog classes end in `Dialog` or `DialogFormDialog` and are registered in `converted_dialogs/__init__.py` and `converted_dialogs/metadata.py` when a new launcher-visible dialog is added.
- Control IDs come from converted LibreOffice dialogs. Preserve the existing IDs and dispatch actions through `on_macro_event()` or the controller `handle_action()` methods.
- Reuse `set_form_values()`, `get_form_values()`, `clear_form_values()`, and themed message helpers for dialog state.
- Keep the current fixed, no-resize dialog behavior unless a change explicitly requires resizing.
- For labels and letters, keep HTML/PDF generation and print paths working with the existing output folders.

## Translation support

- Supported offline translation codes are centralized in `translation_model_catalog.py`.
- Download models with `python download_translation_models.py`; model downloads can require significant bandwidth and disk space.
- Build validation requires every model listed by `SUPPORTED_TRANSLATION_CODES` under `TranslationModels/`.
- Do not commit generated or downloaded `.argosmodel` bundles unless the user explicitly requests it; `.gitignore` excludes them.

## Builds and release

- Build the current OS app with `python build_app.py`.
- Build a platform release artifact with `python build_release.py`.
- Build artifacts only on their matching OS. GitHub Actions performs Windows, macOS, and Linux builds in `.github/workflows/build-cross-platform-installer.yml`.
- Assemble complete three-platform artifacts with `python assemble_release.py`.
- Before packaging, verify that static resources are included and user-data directories are excluded.
- Updating release behavior requires matching changes in `build_app.py`, `build_release.py`, `installer_loader.py`, `assemble_release.py`, and `CROSS_PLATFORM_RELEASE.md`.
- PyInstaller builds may take substantial time and may require GUI libraries or a display.

## Testing and validation

- There is currently no project-owned automated test suite or configured test runner. Do not claim tests passed unless commands were actually run.
- For Python-only edits, at minimum run:
  - `python -m compileall -q mailing_list_system.py converted_dialogs translation_model_catalog.py installer_loader.py build_app.py build_release.py assemble_release.py download_translation_models.py`
- For data-store or schema changes, run focused read/write smoke tests only in a temporary `MAILINGLISTSYSTEM_HOME`; verify CSV headers and that `Data/mailing_list.sqlite3` is rebuilt as a cache.
- For GUI changes, start the app or relevant dialog in a graphical environment and verify normal, cancel, and error paths.
- For installer changes, validate with the current platform build scripts and inspect the ZIP/artifact contents; do not run a destructive installer against real data.
- For workflow changes, confirm the workflow's Python, model, artifact, and release steps remain consistent.

