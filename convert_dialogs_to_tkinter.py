#!/usr/bin/env python3
"""Convert LibreOffice dialog metadata and XML definitions into Python Tkinter GUI modules.

Reads ``Dialogs/dialog-lc.xml``, ``Dialogs/Standard/dialog-lb.xml``, and every
``Dialogs/Standard/*.xml`` dialog definition from a LibreOffice ``.ods`` / ``.odt``
archive (or an extracted ``Dialogs/`` directory) and generates a runnable Python
package of Tkinter window classes plus a shared runtime and launcher.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import zipfile


DLG_NS = "http://openoffice.org/2000/dialog"
SCRIPT_NS = "http://openoffice.org/2000/script"
LIB_NS = "http://openoffice.org/2000/library"


@dataclass
class DialogStyle:
    style_id: str
    background_color: str | None = None
    text_color: str | None = None
    border: str | None = None
    font_name: str | None = None
    font_height: int | None = None
    font_stylename: str | None = None


@dataclass
class DialogEvent:
    event_name: str
    macro_name: str
    language: str = "Script"


@dataclass
class DialogControl:
    tag: str
    control_id: str
    left: int = 0
    top: int = 0
    width: int = 0
    height: int = 0
    tab_index: int | None = None
    style_id: str | None = None
    attrs: dict[str, str] = field(default_factory=dict)
    items: list[str] = field(default_factory=list)
    events: list[DialogEvent] = field(default_factory=list)


@dataclass
class DialogSpec:
    name: str
    window_id: str
    title: str
    left: int
    top: int
    width: int
    height: int
    closeable: bool
    moveable: bool
    style_id: str | None
    image_src: str | None
    styles: dict[str, DialogStyle]
    controls: list[DialogControl]
    events: list[DialogEvent]


def normalize_hex_color(raw: str | None) -> str | None:
    """Convert LibreOffice hex colors like '0x0' or '0x52cc' to '#rrggbb'."""
    if not raw:
        return None
    val = raw.strip().lower()
    if val.startswith("0x"):
        val = val[2:]
    elif val.startswith("#"):
        val = val[1:]
    try:
        num = int(val, 16)
    except ValueError:
        return None
    return f"#{num & 0xFFFFFF:06x}"


def camel_to_snake(name: str) -> str:
    """Convert a dialog name like 'MailingListForm' to 'mailing_list_form'."""
    s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1).lower()


def sanitize_identifier(raw: str, prefix: str = "ctrl") -> str:
    """Convert an arbitrary XML id into a valid Python identifier."""
    cleaned = re.sub(r"[^0-9a-zA-Z_]", "_", raw)
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"{prefix}_{cleaned}"
    return cleaned


def local_tag(tag: str) -> str:
    return tag.split("}", 1)[-1]


def strip_ns_attrs(attrib: dict[str, str]) -> dict[str, str]:
    return {k.split("}", 1)[-1]: v for k, v in attrib.items()}


def parse_int(value: str | None, default: int = 0) -> int:
    if value is None:
        return default
    try:
        return int(float(value))
    except ValueError:
        return default


def parse_events(element: ET.Element) -> list[DialogEvent]:
    events: list[DialogEvent] = []
    for child in element:
        if local_tag(child.tag) == "event":
            attrs = strip_ns_attrs(child.attrib)
            events.append(
                DialogEvent(
                    event_name=attrs.get("event-name", ""),
                    macro_name=attrs.get("macro-name", ""),
                    language=attrs.get("language", "Script"),
                )
            )
    return events


def parse_dialog_xml(name: str, xml_bytes: bytes) -> DialogSpec:
    root = ET.fromstring(xml_bytes)
    w_attrs = strip_ns_attrs(root.attrib)

    styles: dict[str, DialogStyle] = {}
    controls: list[DialogControl] = []
    window_events = parse_events(root)

    for child in root:
        tag = local_tag(child.tag)
        if tag == "styles":
            for style_el in child:
                if local_tag(style_el.tag) != "style":
                    continue
                sa = strip_ns_attrs(style_el.attrib)
                sid = sa.get("style-id", "")
                styles[sid] = DialogStyle(
                    style_id=sid,
                    background_color=normalize_hex_color(sa.get("background-color")),
                    text_color=normalize_hex_color(sa.get("text-color")),
                    border=sa.get("border"),
                    font_name=sa.get("font-name"),
                    font_height=parse_int(sa.get("font-height")) if "font-height" in sa else None,
                    font_stylename=sa.get("font-stylename"),
                )
        elif tag == "bulletinboard":
            for ctrl_el in child:
                ctag = local_tag(ctrl_el.tag)
                ca = strip_ns_attrs(ctrl_el.attrib)
                ctrl_events = parse_events(ctrl_el)
                items: list[str] = []
                title_val = ca.get("value", "")

                for sub in ctrl_el:
                    stag = local_tag(sub.tag)
                    sub_attrs = strip_ns_attrs(sub.attrib)
                    if stag == "title" and "value" in sub_attrs:
                        title_val = sub_attrs["value"]
                    elif stag == "menuitem" and "value" in sub_attrs:
                        items.append(sub_attrs["value"])
                    elif stag == "menupopup":
                        for mi in sub:
                            if local_tag(mi.tag) == "menuitem":
                                mi_attrs = strip_ns_attrs(mi.attrib)
                                if "value" in mi_attrs:
                                    items.append(mi_attrs["value"])

                if title_val and "value" not in ca:
                    ca["value"] = title_val

                controls.append(
                    DialogControl(
                        tag=ctag,
                        control_id=ca.get("id", f"{ctag}_{len(controls)}"),
                        left=parse_int(ca.get("left"), 0),
                        top=parse_int(ca.get("top"), 0),
                        width=parse_int(ca.get("width"), 0),
                        height=parse_int(ca.get("height"), 0),
                        tab_index=parse_int(ca.get("tab-index")) if "tab-index" in ca else None,
                        style_id=ca.get("style-id"),
                        attrs=ca,
                        items=items,
                        events=ctrl_events,
                    )
                )

    return DialogSpec(
        name=name,
        window_id=w_attrs.get("id", name),
        title=w_attrs.get("title", name),
        left=parse_int(w_attrs.get("left"), 100),
        top=parse_int(w_attrs.get("top"), 100),
        width=parse_int(w_attrs.get("width"), 320),
        height=parse_int(w_attrs.get("height"), 200),
        closeable=w_attrs.get("closeable", "true").lower() != "false",
        moveable=w_attrs.get("moveable", "true").lower() != "false",
        style_id=w_attrs.get("style-id"),
        image_src=w_attrs.get("image-src"),
        styles=styles,
        controls=controls,
        events=window_events,
    )


def parse_library_metadata(
    lc_bytes: bytes | None, lb_bytes: bytes | None
) -> dict[str, object]:
    """Parse dialog-lc.xml and dialog-lb.xml into structured metadata."""
    libraries: list[dict[str, str]] = []
    if lc_bytes:
        lc_root = ET.fromstring(lc_bytes)
        for el in lc_root:
            if local_tag(el.tag) == "library":
                la = strip_ns_attrs(el.attrib)
                libraries.append(
                    {
                        "name": la.get("name", "Standard"),
                        "link": la.get("link", "false"),
                    }
                )

    elements: list[str] = []
    lib_info: dict[str, str] = {"name": "Standard", "readonly": "false", "passwordprotected": "false"}
    if lb_bytes:
        lb_root = ET.fromstring(lb_bytes)
        lba = strip_ns_attrs(lb_root.attrib)
        lib_info = {
            "name": lba.get("name", "Standard"),
            "readonly": lba.get("readonly", "false"),
            "passwordprotected": lba.get("passwordprotected", "false"),
        }
        for el in lb_root:
            if local_tag(el.tag) == "element":
                ea = strip_ns_attrs(el.attrib)
                if "name" in ea:
                    elements.append(ea["name"])

    return {
        "libraries": libraries,
        "standard_library": lib_info,
        "dialogs": elements,
    }


def load_dialogs_from_ods(ods_path: Path) -> tuple[dict[str, object], list[DialogSpec]]:
    with zipfile.ZipFile(ods_path, "r") as zf:
        names = set(zf.namelist())
        lc_bytes = zf.read("Dialogs/dialog-lc.xml") if "Dialogs/dialog-lc.xml" in names else None
        lb_bytes = (
            zf.read("Dialogs/Standard/dialog-lb.xml")
            if "Dialogs/Standard/dialog-lb.xml" in names
            else None
        )
        metadata = parse_library_metadata(lc_bytes, lb_bytes)

        ordered_names = list(metadata.get("dialogs") or [])
        discovered = [
            Path(n).stem
            for n in sorted(names)
            if n.startswith("Dialogs/Standard/")
            and n.endswith(".xml")
            and not n.endswith("dialog-lb.xml")
        ]
        for d in discovered:
            if d not in ordered_names:
                ordered_names.append(d)

        specs: list[DialogSpec] = []
        for dlg_name in ordered_names:
            xml_path = f"Dialogs/Standard/{dlg_name}.xml"
            if xml_path in names:
                specs.append(parse_dialog_xml(dlg_name, zf.read(xml_path)))
        return metadata, specs


def render_runtime_module() -> str:
    return '''"""Shared Tkinter runtime helpers for converted LibreOffice dialogs."""

from __future__ import annotations

from pathlib import Path
import re
import sys
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any, Callable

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
PICTURE_SEARCH_DIRS = [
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
    match = re.search(r"vnd\\.sun\\.star\\.script:([^?]+)", macro_name)
    return match.group(1) if match else macro_name


class BaseConvertedDialog:
    """Base class for converted LibreOffice dialog windows."""

    DIALOG_NAME: str = ""
    WINDOW_ID: str = ""
    WINDOW_TITLE: str = ""
    DEFAULT_WIDTH: int = 320
    DEFAULT_HEIGHT: int = 200
    DEFAULT_BG: str = "#dee6ef"

    def __init__(
        self,
        master: tk.Misc | None = None,
        action_handler: Callable[[str, str, dict[str, Any]], None] | None = None,
    ) -> None:
        self._owns_root = master is None
        self.window: tk.Tk | tk.Toplevel = tk.Tk() if master is None else tk.Toplevel(master)
        self.window.title(self.WINDOW_TITLE)
        self.window.geometry(f"{scale_x(self.DEFAULT_WIDTH)}x{scale_y(self.DEFAULT_HEIGHT)}")
        self.window.configure(bg=self.DEFAULT_BG)
        self.window.resizable(False, False)

        self.action_handler = action_handler
        self.controls: dict[str, tk.Widget] = {}
        self.vars: dict[str, tk.Variable] = {}
        self._images: list[Any] = []
        self._group_boxes: list[tk.LabelFrame] = []

        self._build_ui()
        for box in self._group_boxes:
            box.lower()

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
                f"Control: {control_id}\\nMacro: {target}",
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
        for cid, value in values.items():
            var = self.vars.get(cid)
            if var is not None:
                var.set("" if value is None else str(value))
                continue
            widget = self.controls.get(cid)
            if isinstance(widget, tk.Text):
                widget.delete("1.0", "end")
                if value is not None:
                    widget.insert("1.0", str(value))

    def clear_form_values(self) -> None:
        editable_types = (tk.Entry, ttk.Entry, ttk.Combobox)
        for cid, var in self.vars.items():
            if isinstance(self.controls.get(cid), editable_types):
                var.set("")
        for widget in self.controls.values():
            if isinstance(widget, tk.Text):
                widget.delete("1.0", "end")

    def run(self) -> None:
        if self._owns_root:
            self.window.mainloop()
'''


def _style_lookup(spec: DialogSpec, style_id: str | None) -> DialogStyle:
    if style_id and style_id in spec.styles:
        return spec.styles[style_id]
    return DialogStyle(style_id="")


def _anchor_from_align(align: str | None, valign: str | None) -> str:
    h = {"left": "w", "center": "", "right": "e"}.get((align or "left").lower(), "w")
    v = {"top": "n", "center": "", "bottom": "s"}.get((valign or "center").lower(), "")
    combined = f"{v}{h}"
    return combined or "center"


def _justify_from_align(align: str | None) -> str:
    return {"center": "center", "right": "right"}.get((align or "left").lower(), "left")


def render_dialog_module(spec: DialogSpec, package_name: str = "converted_dialogs") -> str:
    win_style = _style_lookup(spec, spec.style_id)
    win_bg = win_style.background_color or "#dee6ef"
    class_name = f"{sanitize_identifier(spec.name, 'Dlg')}Dialog"

    lines: list[str] = [
        f'"""Converted Tkinter UI for LibreOffice dialog ``{spec.name}``."""',
        "",
        "from __future__ import annotations",
        "",
        "from pathlib import Path",
        "import sys",
        "import tkinter as tk",
        "from tkinter import ttk",
        "",
        "if __package__ in (None, ''):",
        "    _pkg_parent = str(Path(__file__).resolve().parent.parent)",
        "    if _pkg_parent not in sys.path:",
        "        sys.path.insert(0, _pkg_parent)",
        f"    from {package_name}.dialog_runtime import (",
        "        BaseConvertedDialog,",
        "        load_scaled_photo,",
        "        make_font,",
        "        scale_x,",
        "        scale_y,",
        "    )",
        "else:",
        "    from .dialog_runtime import (",
        "        BaseConvertedDialog,",
        "        load_scaled_photo,",
        "        make_font,",
        "        scale_x,",
        "        scale_y,",
        "    )",
        "",
        "",
        f"class {class_name}(BaseConvertedDialog):",
        f'    """Tkinter form converted from ``Dialogs/Standard/{spec.name}.xml``."""',
        "",
        f"    DIALOG_NAME = {spec.name!r}",
        f"    WINDOW_ID = {spec.window_id!r}",
        f"    WINDOW_TITLE = {spec.title!r}",
        f"    DEFAULT_WIDTH = {spec.width}",
        f"    DEFAULT_HEIGHT = {spec.height}",
        f"    DEFAULT_BG = {win_bg!r}",
        "",
        "    def _build_ui(self) -> None:",
    ]

    if not spec.controls:
        lines.append("        pass")

    used_attrs: set[str] = set()
    for idx, ctrl in enumerate(spec.controls):
        attr_name = sanitize_identifier(ctrl.control_id, f"ctrl_{idx}")
        while attr_name in used_attrs:
            attr_name = f"{attr_name}_{idx}"
        used_attrs.add(attr_name)

        cstyle = _style_lookup(spec, ctrl.style_id)
        bg = cstyle.background_color or win_bg
        fg = cstyle.text_color or "#000000"
        font_tuple = (
            f"make_font({cstyle.font_name!r}, {cstyle.font_height!r}, {cstyle.font_stylename!r})"
        )
        no_border = (cstyle.border or "").lower() == "none"
        bd_expr = "0" if no_border else "1"

        if ctrl.width <= 0 or ctrl.height <= 0:
            lines.append(
                f"        # Hidden zero-sized control from XML: {ctrl.control_id!r} ({ctrl.tag}, {ctrl.width}x{ctrl.height})"
            )
            lines.append(f"        self.{attr_name} = None")
            continue

        x_expr = f"scale_x({ctrl.left})"
        y_expr = f"scale_y({ctrl.top})"
        w_expr = f"scale_x({ctrl.width})"
        h_expr = f"scale_y({ctrl.height})"

        val = ctrl.attrs.get("value", "")
        align = ctrl.attrs.get("align")
        valign = ctrl.attrs.get("valign")
        readonly = ctrl.attrs.get("readonly", "false").lower() == "true"
        multiline = ctrl.attrs.get("multiline", "false").lower() == "true"

        perform_macro = next(
            (ev.macro_name for ev in ctrl.events if ev.event_name == "on-performaction"),
            None,
        )

        lines.append(f"        # {ctrl.tag}: {ctrl.control_id}")

        if ctrl.tag == "titledbox":
            box_bg = cstyle.background_color or win_bg
            if box_bg == "#ffffff" and win_bg != "#ffffff":
                # LibreOffice titledbox often uses white style with transparent frame fill.
                box_bg = win_bg
            lines.append(f"        self.{attr_name} = tk.LabelFrame(")
            lines.append("            self.window,")
            lines.append(f"            text={val!r},")
            lines.append(f"            bg={box_bg!r},")
            lines.append(f"            fg={fg!r},")
            lines.append(f"            font={font_tuple},")
            lines.append("        )")
            lines.append(f"        self._group_boxes.append(self.{attr_name})")
            lines.append(
                f"        self.{attr_name}.place(x={x_expr}, y={y_expr}, width={w_expr}, height={h_expr})"
            )

        elif ctrl.tag == "text" or (
            ctrl.tag == "textfield"
            and ctrl.control_id.lower().startswith("lbl")
            and bool(val)
        ):
            anchor = _anchor_from_align(align, valign)
            justify = _justify_from_align(align)
            relief = "'flat'" if no_border else ("'sunken'" if (cstyle.border or "").lower() == "3d" else "'flat'")
            lines.append(f"        self.{attr_name}_var = tk.StringVar(value={val!r})")
            lines.append(f"        self.vars[{ctrl.control_id!r}] = self.{attr_name}_var")
            lines.append(f"        self.{attr_name} = tk.Label(")
            lines.append("            self.window,")
            lines.append(f"            textvariable=self.{attr_name}_var,")
            lines.append(f"            bg={bg!r},")
            lines.append(f"            fg={fg!r},")
            lines.append(f"            font={font_tuple},")
            lines.append(f"            anchor={anchor!r},")
            lines.append(f"            justify={justify!r},")
            lines.append(f"            bd={bd_expr},")
            lines.append(f"            relief={relief},")
            if multiline or ctrl.height >= 20:
                lines.append(f"            wraplength=max(1, scale_x({ctrl.width}) - 8),")
            lines.append("        )")
            lines.append(
                f"        self.{attr_name}.place(x={x_expr}, y={y_expr}, width={w_expr}, height={h_expr})"
            )

        elif ctrl.tag == "textfield":
            tf_bg = cstyle.background_color or "#ffffff"
            if multiline:
                lines.append(f"        self.{attr_name} = tk.Text(")
                lines.append("            self.window,")
                lines.append(f"            bg={tf_bg!r},")
                lines.append(f"            fg={fg!r},")
                lines.append(f"            font={font_tuple},")
                lines.append(f"            bd={bd_expr},")
                lines.append("            wrap='word',")
                lines.append("        )")
                if val:
                    lines.append(f"        self.{attr_name}.insert('1.0', {val!r})")
                if readonly:
                    lines.append(f"        self.{attr_name}.configure(state='disabled')")
            else:
                justify = _justify_from_align(align)
                lines.append(f"        self.{attr_name}_var = tk.StringVar(value={val!r})")
                lines.append(f"        self.vars[{ctrl.control_id!r}] = self.{attr_name}_var")
                lines.append(f"        self.{attr_name} = tk.Entry(")
                lines.append("            self.window,")
                lines.append(f"            textvariable=self.{attr_name}_var,")
                lines.append(f"            bg={tf_bg!r},")
                lines.append(f"            fg={fg!r},")
                lines.append(f"            readonlybackground={tf_bg!r},")
                lines.append(f"            font={font_tuple},")
                lines.append(f"            justify={justify!r},")
                lines.append(f"            bd={bd_expr},")
                if no_border:
                    lines.append("            highlightthickness=0,")
                if readonly:
                    lines.append("            state='readonly',")
                lines.append("        )")
            lines.append(
                f"        self.{attr_name}.place(x={x_expr}, y={y_expr}, width={w_expr}, height={h_expr})"
            )

        elif ctrl.tag == "numericfield":
            nf_bg = cstyle.background_color or "#ffffff"
            justify = _justify_from_align(align)
            lines.append(f"        self.{attr_name}_var = tk.StringVar(value={val!r})")
            lines.append(f"        self.vars[{ctrl.control_id!r}] = self.{attr_name}_var")
            lines.append(f"        self.{attr_name} = tk.Entry(")
            lines.append("            self.window,")
            lines.append(f"            textvariable=self.{attr_name}_var,")
            lines.append(f"            bg={nf_bg!r},")
            lines.append(f"            fg={fg!r},")
            lines.append(f"            readonlybackground={nf_bg!r},")
            lines.append(f"            font={font_tuple},")
            lines.append(f"            justify={justify!r},")
            lines.append(f"            bd={bd_expr},")
            if readonly:
                lines.append("            state='readonly',")
            lines.append("        )")
            lines.append(
                f"        self.{attr_name}.place(x={x_expr}, y={y_expr}, width={w_expr}, height={h_expr})"
            )

        elif ctrl.tag == "button":
            btn_bg = cstyle.background_color or "#e6e6e6"
            lines.append(f"        self.{attr_name} = tk.Button(")
            lines.append("            self.window,")
            lines.append(f"            text={val!r},")
            lines.append(f"            bg={btn_bg!r},")
            lines.append(f"            fg={fg!r},")
            lines.append(f"            activebackground={btn_bg!r},")
            lines.append(f"            activeforeground={fg!r},")
            lines.append(f"            highlightbackground={btn_bg!r},")
            lines.append(f"            font={font_tuple},")
            if perform_macro:
                lines.append(
                    f"            command=lambda cid={ctrl.control_id!r}, m={perform_macro!r}: "
                    "self.on_macro_event(cid, 'on-performaction', m),"
                )
            lines.append("        )")
            lines.append(
                f"        self.{attr_name}.place(x={x_expr}, y={y_expr}, width={w_expr}, height={h_expr})"
            )

        elif ctrl.tag == "progressmeter":
            init_val = parse_int(ctrl.attrs.get("value"), 0)
            lines.append(f"        self.{attr_name}_var = tk.IntVar(value={init_val})")
            lines.append(f"        self.vars[{ctrl.control_id!r}] = self.{attr_name}_var")
            lines.append(f"        self.{attr_name} = ttk.Progressbar(")
            lines.append("            self.window,")
            lines.append("            orient='horizontal',")
            lines.append("            mode='determinate',")
            lines.append("            maximum=100,")
            lines.append(f"            variable=self.{attr_name}_var,")
            lines.append("        )")
            lines.append(
                f"        self.{attr_name}.place(x={x_expr}, y={y_expr}, width={w_expr}, height={h_expr})"
            )

        elif ctrl.tag in ("menulist", "combobox"):
            is_dropdown = ctrl.tag == "combobox" or (
                ctrl.attrs.get("spin", "false").lower() == "true" and ctrl.height <= 18
            )
            lines.append(f"        self.{attr_name}_var = tk.StringVar()")
            lines.append(f"        self.vars[{ctrl.control_id!r}] = self.{attr_name}_var")
            if is_dropdown:
                state_val = "normal" if ctrl.tag == "combobox" else "readonly"
                lines.append(f"        self.{attr_name} = ttk.Combobox(")
                lines.append("            self.window,")
                lines.append(f"            textvariable=self.{attr_name}_var,")
                lines.append(f"            values={ctrl.items!r},")
                lines.append(f"            state={state_val!r},")
                lines.append(f"            font={font_tuple},")
                lines.append("        )")
            else:
                select_mode = "multiple" if ctrl.attrs.get("multiselection") == "true" else "browse"
                lines.append(f"        self.{attr_name} = tk.Listbox(")
                lines.append("            self.window,")
                lines.append(f"            selectmode={select_mode!r},")
                lines.append(f"            font={font_tuple},")
                lines.append("        )")
                if ctrl.items:
                    lines.append(f"        for _item in {ctrl.items!r}:")
                    lines.append(f"            self.{attr_name}.insert('end', _item)")
            lines.append(
                f"        self.{attr_name}.place(x={x_expr}, y={y_expr}, width={w_expr}, height={h_expr})"
            )

        elif ctrl.tag == "img":
            src_attr = ctrl.attrs.get("src")
            lines.append(
                f"        _photo_{attr_name} = load_scaled_photo({ctrl.control_id!r}, {w_expr}, {h_expr}, {src_attr!r})"
            )
            lines.append(f"        if _photo_{attr_name} is not None:")
            lines.append(f"            self._images.append(_photo_{attr_name})")
            lines.append(f"        self.{attr_name} = tk.Label(")
            lines.append("            self.window,")
            lines.append(f"            image=_photo_{attr_name} if _photo_{attr_name} is not None else '',")
            lines.append(f"            bg={bg!r},")
            lines.append("            bd=0,")
            lines.append("        )")
            lines.append(
                f"        self.{attr_name}.place(x={x_expr}, y={y_expr}, width={w_expr}, height={h_expr})"
            )

        else:
            lines.append(f"        self.{attr_name} = tk.Frame(self.window, bg={bg!r})")
            lines.append(
                f"        self.{attr_name}.place(x={x_expr}, y={y_expr}, width={w_expr}, height={h_expr})"
            )

        lines.append(f"        self.controls[{ctrl.control_id!r}] = self.{attr_name}")

    lines.extend(
        [
            "",
            "",
            "def main() -> None:",
            f"    app = {class_name}()",
            "    app.run()",
            "",
            "",
            "if __name__ == '__main__':",
            "    main()",
            "",
        ]
    )
    return "\n".join(lines)


def render_metadata_module(metadata: dict[str, object], specs: list[DialogSpec]) -> str:
    dialog_summaries = {
        spec.name: {
            "window_id": spec.window_id,
            "title": spec.title,
            "size_appfont": [spec.width, spec.height],
            "control_count": len(spec.controls),
            "module": camel_to_snake(spec.name),
            "class_name": f"{sanitize_identifier(spec.name, 'Dlg')}Dialog",
        }
        for spec in specs
    }
    return (
        '"""Converted LibreOffice dialog library metadata (from dialog-lc.xml & dialog-lb.xml)."""\n\n'
        "from __future__ import annotations\n\n"
        f"LIBRARY_METADATA = {metadata!r}\n\n"
        f"DIALOG_REGISTRY = {dialog_summaries!r}\n"
    )


def render_init_module(specs: list[DialogSpec]) -> str:
    imports: list[str] = [
        '"""Converted Tkinter GUI modules for LibreOffice dialogs."""',
        "",
        "from .metadata import DIALOG_REGISTRY, LIBRARY_METADATA",
    ]
    all_names = ["DIALOG_REGISTRY", "LIBRARY_METADATA", "DIALOG_CLASSES"]
    mapping_lines = ["DIALOG_CLASSES = {"]
    for spec in specs:
        mod_name = camel_to_snake(spec.name)
        cls_name = f"{sanitize_identifier(spec.name, 'Dlg')}Dialog"
        imports.append(f"from .{mod_name} import {cls_name}")
        all_names.append(cls_name)
        mapping_lines.append(f"    {spec.name!r}: {cls_name},")
    mapping_lines.append("}")
    return "\n".join(imports + ["", *mapping_lines, "", f"__all__ = {all_names!r}", ""])


def render_launcher_module(package_name: str = "converted_dialogs") -> str:
    return f'''"""Interactive launcher for all converted LibreOffice Tkinter dialogs."""

from __future__ import annotations

from pathlib import Path
import sys
import tkinter as tk
from tkinter import ttk

if __package__ in (None, ""):
    _pkg_parent = str(Path(__file__).resolve().parent.parent)
    if _pkg_parent not in sys.path:
        sys.path.insert(0, _pkg_parent)
    from {package_name} import DIALOG_CLASSES, DIALOG_REGISTRY
else:
    from . import DIALOG_CLASSES, DIALOG_REGISTRY


class DialogLauncher:
    """Launcher window to preview any converted LibreOffice dialog."""

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Converted LibreOffice Dialogs")
        self.root.geometry("480x460")
        self.root.configure(bg="#dee6ef")

        header = tk.Label(
            self.root,
            text="Converted LibreOffice Dialogs (Tkinter)",
            bg="#1b365d",
            fg="#ffffff",
            font=("Liberation Sans", 12, "bold"),
            pady=10,
        )
        header.pack(fill="x")

        container = ttk.Frame(self.root, padding=12)
        container.pack(fill="both", expand=True)

        for name, info in DIALOG_REGISTRY.items():
            row = ttk.Frame(container)
            row.pack(fill="x", pady=4)
            label_text = f"{{info['title']}} ({{info['control_count']}} controls)"
            ttk.Label(row, text=label_text).pack(side="left", expand=True, fill="x")
            ttk.Button(
                row,
                text="Open",
                command=lambda dlg_name=name: self.open_dialog(dlg_name),
            ).pack(side="right")

        footer = tk.Label(
            self.root,
            text="Original LibreOffice Project (c) 2026 Theodore Martinez Jr. | Converted to Python/Tkinter with AI assistance",
            bg="#dee6ef",
            fg="#334155",
            font=("TkDefaultFont", 8),
            pady=6,
        )
        footer.pack(side="bottom", fill="x")

    def open_dialog(self, name: str) -> None:
        cls = DIALOG_CLASSES[name]
        cls(master=self.root)

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    DialogLauncher().run()


if __name__ == "__main__":
    main()
'''


def render_package_main_module() -> str:
    return '''"""Package entry point allowing ``python3 -m converted_dialogs``."""

from __future__ import annotations

from .main import main

if __name__ == "__main__":
    main()
'''


def convert_ods_dialogs(ods_path: Path, out_dir: Path) -> list[Path]:
    metadata, specs = load_dialogs_from_ods(ods_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    package_name = sanitize_identifier(out_dir.resolve().name, "converted_dialogs")
    written: list[Path] = []

    runtime_path = out_dir / "dialog_runtime.py"
    runtime_path.write_text(render_runtime_module(), encoding="utf-8")
    written.append(runtime_path)

    for spec in specs:
        mod_path = out_dir / f"{camel_to_snake(spec.name)}.py"
        mod_path.write_text(render_dialog_module(spec, package_name), encoding="utf-8")
        written.append(mod_path)

    metadata_path = out_dir / "metadata.py"
    metadata_path.write_text(render_metadata_module(metadata, specs), encoding="utf-8")
    written.append(metadata_path)

    init_path = out_dir / "__init__.py"
    init_path.write_text(render_init_module(specs), encoding="utf-8")
    written.append(init_path)

    main_path = out_dir / "main.py"
    if main_path.exists():
        print(f"Preserved existing application controller: {main_path}")
    else:
        main_path.write_text(render_launcher_module(package_name), encoding="utf-8")
        written.append(main_path)

    pkg_main_path = out_dir / "__main__.py"
    pkg_main_path.write_text(render_package_main_module(), encoding="utf-8")
    written.append(pkg_main_path)

    return written


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert LibreOffice dialog metadata and XMLs inside an ODS file to Python Tkinter modules."
    )
    parser.add_argument(
        "ods_file",
        nargs="?",
        default="MalilingList_Console.ods",
        help="Path to the LibreOffice .ods file (default: MalilingList_Console.ods)",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default="converted_dialogs",
        help="Output package directory (default: converted_dialogs)",
    )
    args = parser.parse_args()
    written = convert_ods_dialogs(Path(args.ods_file), Path(args.output_dir))
    print(f"Generated {len(written)} files in {args.output_dir}/:")
    for p in written:
        print(f"  - {p}")


if __name__ == "__main__":
    main()
