#!/usr/bin/env python3
"""Install and start the matching Mailing List System payload for this OS."""

from __future__ import annotations

from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import ttk

from converted_dialogs.data_store import MailingDataStore
from converted_dialogs.ui_theme import apply_dialog_theme, messagebox


APP_FOLDER_NAME = "MAILINGLISTSYSTEM"
INSTALL_MARKER = ".mailinglistsystem-install"
INSTALLABLE_RESOURCE_DIRS = {"Pictures", "TranslationModels"}
USER_DATA_DIRS = {
    "Backups",
    "CSV",
    "Data",
    "Labels",
    "Letters",
    "Notes",
    "Records",
    "RecoveryVault",
    "Reports",
    "Translations",
}


def platform_key() -> str:
    system = platform.system()
    if system == "Windows":
        return "windows"
    if system == "Darwin":
        return "macos"
    if system == "Linux":
        return "linux"
    raise RuntimeError(f"This release does not support {system or sys.platform}.")


def find_bundle_root() -> Path:
    """Find the extracted ZIP root, including when this is a macOS .app launcher."""
    starts = [Path(sys.argv[0]).resolve().parent, Path(sys.executable).resolve().parent]
    seen: set[Path] = set()
    for start in starts:
        for candidate in (start, *start.parents):
            if candidate in seen:
                continue
            seen.add(candidate)
            if (candidate / "payload").is_dir():
                return candidate
    raise FileNotFoundError(
        "The release payload folder was not found. Extract the complete ZIP file, "
        "then open the loader from the extracted folder."
    )


def documents_directory() -> Path:
    """Return the user's Documents directory, creating it when needed."""
    documents = Path.home() / "Documents"
    documents.mkdir(parents=True, exist_ok=True)
    return documents


def copy_static_tree(source: Path, destination: Path) -> None:
    """Install runtime resources without deleting files added by the EU."""
    for source_file in source.rglob("*"):
        relative = source_file.relative_to(source)
        target = destination / relative
        if source_file.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_file():
            source_stat = source_file.stat()
            target_stat = target.stat()
            if (
                target_stat.st_size == source_stat.st_size
                and target_stat.st_mtime_ns == source_stat.st_mtime_ns
            ):
                continue
        shutil.copy2(source_file, target)


def install_payload(bundle_root: Path, key: str) -> Path:
    payload = bundle_root / "payload" / key
    entry_file = payload / "app_entry.txt"
    if not entry_file.is_file():
        raise FileNotFoundError(f"The {key} app payload is incomplete.")
    entry_relative = Path(entry_file.read_text(encoding="utf-8").strip())
    if entry_relative.is_absolute() or ".." in entry_relative.parts or len(entry_relative.parts) != 1:
        raise ValueError("The app entry-point path in the payload is invalid.")
    source_entry = (payload / entry_relative).resolve()
    if payload.resolve() not in source_entry.parents or not source_entry.exists():
        raise FileNotFoundError("The app executable listed in the payload is missing.")
    allowed_payload_names = INSTALLABLE_RESOURCE_DIRS | {entry_relative.name}
    for child in payload.iterdir():
        if child.name in USER_DATA_DIRS:
            raise ValueError(
                f"The release payload contains user data folder {child.name!r}; "
                "installation was stopped to protect mailing-list data."
            )
        if child.name != "app_entry.txt" and child.name not in allowed_payload_names:
            raise ValueError(f"Unexpected file in the app payload: {child.name!r}.")

    install_root = documents_directory() / APP_FOLDER_NAME
    install_root.mkdir(parents=True, exist_ok=True)

    for child in payload.iterdir():
        if child.name == "app_entry.txt":
            continue
        destination = install_root / child.name
        if child.is_dir() and child.name in INSTALLABLE_RESOURCE_DIRS:
            copy_static_tree(child, destination)
        elif child == source_entry and child.is_dir():
            if destination.exists():
                shutil.rmtree(destination)
            shutil.copytree(child, destination)
        elif child == source_entry and child.is_file():
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(child, destination)
        elif child.is_file() and child.name == source_entry.name:
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(child, destination)

    (install_root / INSTALL_MARKER).write_text(
        "Installed by the Mailing List System loader.\n",
        encoding="utf-8",
    )
    MailingDataStore(root_dir=install_root)
    for folder in (
        "CSV",
        "Translations",
        "Pictures",
        "Records",
        "Reports",
        "MailingListManuals",
    ):
        (install_root / "RecoveryVault" / folder).mkdir(parents=True, exist_ok=True)
    installed_entry = install_root / entry_relative
    if key == "linux":
        installed_entry.chmod(installed_entry.stat().st_mode | 0o111)
    return installed_entry


def launch_app(entry: Path, key: str) -> None:
    if key == "macos" and entry.suffix == ".app":
        subprocess.Popen(["open", str(entry)], cwd=entry.parent)
    else:
        subprocess.Popen([str(entry)], cwd=entry.parent)


def main() -> int:
    key = platform_key()
    root = tk.Tk()
    root.title("Mailing List System Loader")
    root.geometry("510x205")
    root.resizable(False, False)
    apply_dialog_theme(root)
    tk.Label(
        root,
        text="MAILING LIST SYSTEM",
        bg="#000000",
        fg="#ffffff",
        font=("TkDefaultFont", 11, "bold"),
        anchor="w",
        padx=12,
        pady=7,
    ).pack(fill="x", padx=12, pady=(12, 8))
    tk.Label(
        root,
        text=(
            f"Detected operating system: {key}. Install the matching app in "
            "Documents/MAILINGLISTSYSTEM? Choose Install to continue or Cancel to exit."
        ),
        bg="#dee6ef",
        fg="#000000",
        justify="left",
        wraplength=475,
    ).pack(fill="x", padx=18, pady=(0, 12))
    selection: dict[str, bool] = {"install": False}
    buttons = ttk.Frame(root, padding=(12, 0, 12, 12))
    buttons.pack(fill="x")

    def install_choice() -> None:
        selection["install"] = True
        root.quit()

    def cancel_choice() -> None:
        root.quit()

    ttk.Button(buttons, text="Cancel", command=cancel_choice).pack(side="right")
    ttk.Button(buttons, text="Install", command=install_choice).pack(
        side="right", padx=(0, 6)
    )
    root.protocol("WM_DELETE_WINDOW", cancel_choice)
    root.mainloop()
    if not selection["install"]:
        root.destroy()
        return 0

    try:
        bundle_root = find_bundle_root()
        payload_dir = bundle_root / "payload" / key
        if not (payload_dir / "app_entry.txt").is_file():
            raise FileNotFoundError(
                f"The ZIP does not include a complete {key} app."
            )
        destination = documents_directory() / APP_FOLDER_NAME
        root.title("Installing Mailing List System")
        for child in root.winfo_children():
            child.destroy()
        tk.Label(
            root,
            text="INSTALLING",
            bg="#000000",
            fg="#ffffff",
            font=("TkDefaultFont", 11, "bold"),
            anchor="w",
            padx=12,
            pady=7,
        ).pack(fill="x", padx=12, pady=(12, 8))
        status = tk.Label(
            root,
            text="Loading................... Copying app files and offline translation models.",
            bg="#ffff00",
            fg="#000000",
            anchor="w",
            padx=8,
            pady=6,
        )
        status.pack(fill="x", padx=12, pady=8)
        progress = ttk.Progressbar(root, mode="indeterminate", length=470)
        progress.pack(padx=12, pady=(0, 12))
        progress.start(12)
        root.update_idletasks()
        entry = install_payload(bundle_root, key)
        progress.stop()
        launch_app(entry, key)
        messagebox.showinfo(
            "Installation Complete",
            f"Mailing List System was installed in:\n{destination}\n\nThe app is opening now.",
            parent=root,
        )
        return 0
    except Exception as exc:
        messagebox.showerror(
            "Mailing List System Loader",
            f"The app could not be installed or started:\n{exc}",
            parent=root,
        )
        return 1
    finally:
        root.destroy()


if __name__ == "__main__":
    raise SystemExit(main())
