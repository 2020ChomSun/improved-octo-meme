# Cross-platform installers

The release has three separate downloads, one for each operating system:
`MailingListSystem_windows_Installer.zip`,
`MailingListSystem_macos_Installer.zip`, and
`MailingListSystem_linux_Installer.zip`. The recipient downloads the ZIP for
their computer, extracts it, and opens its `START_HERE` launcher. The loader
asks whether to install or cancel, installs the app into
`Documents/MAILINGLISTSYSTEM`, and starts it.

## Automated GitHub build

The workflow in `.github/workflows/build-cross-platform-installer.yml`
downloads and verifies the offline translation models, builds each native app
on its matching GitHub Actions runner, and creates the three installer ZIPs.
The models are fetched during the workflow, so the 1.5 GB model bundle does
not need to be committed to the source repository. Each installer ZIP includes
the models, but recipients only need to download the ZIP for their OS.

To publish downloadable installers, push a version tag such as `v1.0.0`; the
workflow attaches all three ZIPs to the GitHub Release. A manual workflow run
uploads them as workflow artifacts without publishing a release. The repository
must contain the application source, `requirements.txt`, and
`download_translation_models.py`.

The macOS app built by the workflow is not signed or notarized. macOS may warn
the recipient when opening it; eliminating that warning requires signing and
notarization with the publisher's Apple Developer credentials. The app is
built for the architecture of the selected macOS runner.

## Build each platform artifact

PyInstaller builds for the platform it is running on. Build each artifact on a
machine or CI runner for that OS. Each build must have the complete
`TranslationModels/` directory.

```text
python -m pip install -r requirements.txt
python download_translation_models.py
python build_release.py
```

The build creates `release_artifacts/windows/`, `release_artifacts/macos/`, or
`release_artifacts/linux/` for the current OS. Transfer that platform's artifact
folder to the release workspace without modifying its contents.

## Assemble the delivery ZIP

Place all three platform artifact folders under one `release_artifacts/`
directory, then run:

```text
python assemble_release.py
```

The script creates one installer ZIP per platform. It requires all three
launchers and payloads and excludes this workspace's CSV, Data, RecoveryVault,
backups, reports, and letters. Installation updates replace the app executable
and static resources while leaving the recipient's data folders in place.

## Data location

The installed application keeps its writable files under
`Documents/MAILINGLISTSYSTEM` and locates that directory using the install
marker. During installation, the app creates these working folders:

```text
Backups/  CSV/  Data/  Labels/  Letters/  Notes/  Records/  Reports/  Translations/
RecoveryVault/CSV/
RecoveryVault/Translations/
RecoveryVault/Pictures/
RecoveryVault/Records/
RecoveryVault/Reports/
RecoveryVault/MailingListManuals/
```

It creates blank CSV tables with headers under `CSV/`. There is no need to
prepare empty CSV files inside `RecoveryVault/CSV/`; that folder starts empty.
The ZIP does not contain the developer's mailing-list records.

## macOS signing

The macOS launcher and app are not signed or notarized by these scripts. For
distribution outside a controlled environment, sign and notarize the macOS
artifacts with the publisher's Apple developer credentials.
