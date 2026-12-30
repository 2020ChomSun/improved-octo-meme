"""Shared Tkinter runtime helpers for converted LibreOffice dialogs."""

from __future__ import annotations

from pathlib import Path
import re
import sys
import tkinter as tk
from tkinter import ttk
from typing import Any, Callable

from .data_store import resolve_app_root
from .ui_theme import (
    APP_BACKGROUND,
    MESSAGE_BAR_BACKGROUND,
    TITLE_BACKGROUND,
    TITLE_FOREGROUND,
    apply_dialog_theme,
    messagebox,
)

try:
    from PIL import Image, ImageTk
except ImportError:  # pragma: no cover - optional fallback
    Image = None
    ImageTk = None

# LibreOffice Dialog XML coordinates use AppFont units (~2.0 px on 96 DPI).
APPFONT_SCALE_X = 2.0
APPFONT_SCALE_Y = 2.0
FONT_POINT_SCALE = 0.72

PACKAGE_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = PACKAGE_DIR.parent
APP_ROOT = resolve_app_root()
PICTURE_SEARCH_DIRS = [
    APP_ROOT / "Pictures",
    APP_ROOT / "RecoveryVault" / "Pictures",
    PACKAGE_DIR / "Pictures",
    WORKSPACE_ROOT / "Pictures",
    WORKSPACE_ROOT / "RecoveryVault" / "Pictures",
    WORKSPACE_ROOT / "Images",
]

# Explicit mapping ported from Standard.modDialogFormGraphics.BindAllFormGraphics.
EXPLICIT_IMAGE_MAP: dict[str, str] = {
    "imgMailingEnvelopeLeft": "MailingEnvelopeLeft",
    "imgMailingEnvelopeRight": "MailingEnvelopeRight",
    "imgGmailEnvelopeLeft": "GmailEnvelopeLeft",
    "imgGmailEnvelopeRight": "GmailEnvelopeRight",
    "imgGmailEnvelopRight": "GmailEnvelopeRight",
    "imgGmailEnvelope": "GmailEnvelope",
    "imgGmailStartupLeft": "GmailStartUpLeft",
    "imgGmailStartupRight": "GmailStartUpRight",
    "imgGmailStartUpLeft": "GmailStartUpLeft",
    "imgGmailStartUpRight": "GmailStartUpRight",
    "imgSymbolAlertLeft": "SymbolAlertLeft",
    "imgSymbolAlertRight": "SymbolAlertRight",
    "imgGreenGmailEnvelope": "GreenGmailEnvelope",
    "imgBlueWhiteLeft": "BlueWhiteRight",
    "imgBlueWhiteRight": "BlueWhiteRight",
    "imgExitLeft": "ExitLeft",
    "imgExistLeft": "ExitLeft",
    "imgExitRight": "ExitRight",
    "imgExistRight": "ExitRight",
    "imgBuildingConstructionLeft": "BuildingContructionLeft",
    "imgBuildingConstructionRight": "BuildingContructionRight",
    "imgNotepadLeft": "NotePad",
    "imgNotepad_Left": "Notepad_Left",
    "imgNotepadRight": "Notepad_Right",
    "imgNotepad_Right": "Notepad_Right",
    "imgCautionSign": "CautionSign",
    "imgWarningSign": "WarningSign",
    "imgHandWarningSign": "HandWarningSign",
}


def scale_x(val: int | float) -> int:
    return round(val * APPFONT_SCALE_X)


def scale_y(val: int | float) -> int:
    return round(val * APPFONT_SCALE_Y)


def _platform_font_family(font_name: str | None) -> str:
    family = font_name or "Liberation Sans"
    if family.lower() == "liberation sans":
        if sys.platform.startswith("win"):
            return "Arial"
        if sys.platform == "darwin":
            return "Helvetica"
    return family


def make_font(
    font_name: str | None = None,
    font_height: int | None = None,
    font_stylename: str | None = None,
) -> tuple[str, int, str]:
    family = _platform_font_family(font_name)
    size = max(8, round((font_height or 13) * FONT_POINT_SCALE))
    weight = "bold" if (font_stylename or "").lower() == "bold" else "normal"
    return (family, size, weight)


def _normalize_stem(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def resolve_image_path(control_id: str, src_attr: str | None = None) -> Path | None:
    """Resolve a dialog image control ID or src attribute to an image on disk."""
    candidates: list[str] = []
    if control_id in EXPLICIT_IMAGE_MAP:
        candidates.append(EXPLICIT_IMAGE_MAP[control_id])
    if src_attr:
        candidates.append(Path(src_attr).stem)
    stripped = control_id[3:] if control_id.lower().startswith("img") else control_id
    candidates.append(stripped)
    candidates.append(control_id)

    for folder in PICTURE_SEARCH_DIRS:
        if not folder.is_dir():
            continue
        files = sorted(p for p in folder.iterdir() if p.is_file())
        stem_map = {_normalize_stem(p.stem): p for p in files}
        for cand in candidates:
            key = _normalize_stem(cand)
            if key in stem_map:
                return stem_map[key]
            for suffix in ("left", "right"):
                if key.endswith(suffix) and key[:-len(suffix)] in stem_map:
                    return stem_map[key[:-len(suffix)]]
    return None


def load_scaled_photo(
    control_id: str, width_px: int, height_px: int, src_attr: str | None = None
) -> Any | None:
    """Load and resize an image to fit (width_px, height_px) isotropically."""
    if Image is None or ImageTk is None or width_px <= 0 or height_px <= 0:
        return None
    img_path = resolve_image_path(control_id, src_attr)
    if img_path is None:
        return None
    try:
        resampling = getattr(Image, "Resampling", Image)
        with Image.open(img_path) as im:
            im_rgba = im.convert("RGBA")
            im_rgba.thumbnail((max(1, width_px), max(1, height_px)), resampling.LANCZOS)
            return ImageTk.PhotoImage(im_rgba)
    except Exception:
        return None


def parse_macro_target(macro_name: str) -> str:
    """Extract 'Module.Sub' from a LibreOffice script URI."""
    match = re.search(r"vnd\.sun\.star\.script:([^?]+)", macro_name)
    return match.group(1) if match else macro_name


class BaseConvertedDialog:
    """Base class for converted LibreOffice dialog windows."""

    DIALOG_NAME: str = ""
    WINDOW_ID: str = ""
    WINDOW_TITLE: str = ""
    DEFAULT_WIDTH: int = 320
    DEFAULT_HEIGHT: int = 200
    DEFAULT_BG: str = APP_BACKGROUND
    TITLE_CONTROL_IDS = {
        "lblConsoleTitle",
        "lblDialogTitle",
        "SystemShutdown",
        "lblReturnAddressActionsConsole",
        "lblSysPreviewNav",
        "lblStartUpWizard",
        "lblFullSetupConsole",
        "TxtTerritoryNotes",
        "lblRetentionWarning",
    }
    MESSAGE_BAR_CONTROL_IDS = {
        "LabelMsgBar",
        "lblStatusMsg",
        "lblStatusMsgShutdown",
        "lblPreviewNavMsg",
        "lblRunFullSetup",
        "lblStartUpWizardMsg",
        "lblWarningMessage",
    }

    def __init__(
        self,
        master: tk.Misc | None = None,
        action_handler: Callable[[str, str, dict[str, Any]], None] | None = None,
    ) -> None:
        self._owns_root = master is None
        self.window: tk.Tk | tk.Toplevel = tk.Tk() if master is None else tk.Toplevel(master)
        self.window._converted_dialog_owner = self
        self.window.title(self.WINDOW_TITLE)
        self.window.geometry(f"{scale_x(self.DEFAULT_WIDTH)}x{scale_y(self.DEFAULT_HEIGHT)}")
        apply_dialog_theme(self.window)
        self.window.resizable(False, False)

        self.action_handler = action_handler
        self.controls: dict[str, tk.Widget] = {}
        self.vars: dict[str, tk.Variable] = {}
        self._images: list[Any] = []
        self._group_boxes: list[tk.LabelFrame] = []

        self._build_ui()
        self._apply_shared_surface_color(self.window)
        self._apply_control_status_colors()
        for box in self._group_boxes:
            box.lower()

    def _apply_shared_surface_color(self, parent: tk.Misc) -> None:
        """Apply shared form, title, message-bar, and progress colors."""
        for child in parent.winfo_children():
            if isinstance(child, (tk.Label, tk.LabelFrame, tk.Message)):
                child.configure(bg=APP_BACKGROUND)
                child.configure(fg="#000000")
            self._apply_shared_surface_color(child)

    def _apply_control_status_colors(self) -> None:
        for control_id, widget in self.controls.items():
            if control_id in self.TITLE_CONTROL_IDS:
                widget.configure(bg=TITLE_BACKGROUND, fg=TITLE_FOREGROUND)
                if isinstance(widget, tk.Entry):
                    widget.configure(readonlybackground=TITLE_BACKGROUND)
            elif control_id in self.MESSAGE_BAR_CONTROL_IDS:
                widget.configure(bg=MESSAGE_BAR_BACKGROUND, fg="#000000")
            if isinstance(widget, ttk.Progressbar):
                widget.configure(style="Horizontal.TProgressbar")

    def _build_ui(self) -> None:
        raise NotImplementedError

    def on_macro_event(self, control_id: str, event_name: str, macro_name: str) -> None:
        """Default dispatcher for LibreOffice Basic macro callbacks."""
        target = parse_macro_target(macro_name)
        if self.action_handler is not None:
            self.action_handler(control_id, target, self.get_form_values())
            return
        if event_name == "on-performaction":
            if "close" in control_id.lower() or "cancel" in control_id.lower() or "exit" in control_id.lower():
                self.window.destroy()
                return
            messagebox.showinfo(
                self.WINDOW_TITLE,
                f"Control: {control_id}\nMacro: {target}",
                parent=self.window,
            )

    def get_form_values(self) -> dict[str, Any]:
        values: dict[str, Any] = {}
        for cid, var in self.vars.items():
            values[cid] = var.get()
        for cid, widget in self.controls.items():
            if isinstance(widget, tk.Text):
                values[cid] = widget.get("1.0", "end-1c")
        return values

    def set_form_values(self, values: dict[str, Any]) -> None:
        """Set dialog values by LibreOffice control ID."""
        for cid, value in values.items():
            var = self.vars.get(cid)
            if var is not None:
                if cid.lower().startswith("pb"):
                    try:
                        value = max(0, min(100, int(value)))
                    except (TypeError, ValueError):
                        continue
                var.set("" if value is None else str(value))
                continue
            widget = self.controls.get(cid)
            if isinstance(widget, tk.Text):
                widget.delete("1.0", "end")
                if value is not None:
                    widget.insert("1.0", str(value))

    def clear_form_values(self) -> None:
        """Clear editable data widgets without clearing labels or status text."""
        editable_types = (tk.Entry, ttk.Entry, ttk.Combobox)
        for cid, var in self.vars.items():
            widget = self.controls.get(cid)
            if isinstance(widget, editable_types):
                var.set("")
        for widget in self.controls.values():
            if isinstance(widget, tk.Text):
                widget.delete("1.0", "end")

    def run(self) -> None:
        if self._owns_root:
            self.window.mainloop()
