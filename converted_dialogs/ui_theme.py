"""Shared background and modal message boxes for converted dialogs."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any


APP_BACKGROUND = "#dee6ef"
APP_FOREGROUND = "#000000"
MESSAGE_BAR_BACKGROUND = "#ffff00"
PROGRESS_GREEN = "#00a933"
TITLE_BACKGROUND = "#000000"
TITLE_FOREGROUND = "#ffffff"


def apply_dialog_theme(window: tk.Misc) -> None:
    """Set a window and its ttk surfaces to the Mailing List Form background."""
    window.configure(bg=APP_BACKGROUND)
    style = ttk.Style(window)
    style.configure("TFrame", background=APP_BACKGROUND)
    style.configure("TLabel", background=APP_BACKGROUND, foreground=APP_FOREGROUND)
    style.configure("TLabelframe", background=APP_BACKGROUND)
    style.configure("TLabelframe.Label", background=APP_BACKGROUND, foreground=APP_FOREGROUND)
    style.configure("Title.TLabel", background=TITLE_BACKGROUND, foreground=TITLE_FOREGROUND)
    style.configure(
        "MessageBar.TLabel",
        background=MESSAGE_BAR_BACKGROUND,
        foreground=APP_FOREGROUND,
    )


def begin_dialog_activity(parent: tk.Misc) -> Any:
    """Show Loading and progress on the owning form while a modal dialog is open."""
    status_ids = (
        "LabelMsgBar",
        "lblStatusMsg",
        "lblStatusMsgShutdown",
        "lblPreviewNavMsg",
        "lblRunFullSetup",
        "lblStartUpWizardMsg",
        "lblWarningMessage",
    )
    owner = None
    current: Any = parent
    while current is not None:
        owner = getattr(current, "_converted_dialog_owner", None)
        if owner is not None:
            break
        current = getattr(current, "master", None)

    restore_actions: list[Any] = []
    if owner is not None:
        status_id = next((cid for cid in status_ids if cid in owner.vars), None)
        progress_id = next(
            (cid for cid in owner.vars if cid.lower().startswith("pb")),
            None,
        )
        values: dict[str, Any] = {}
        previous: dict[str, Any] = {}
        if status_id is not None:
            previous[status_id] = owner.vars[status_id].get()
            values[status_id] = "Loading..................."
        if progress_id is not None:
            try:
                previous[progress_id] = int(owner.vars[progress_id].get())
            except (TypeError, ValueError, tk.TclError):
                previous[progress_id] = 0
            values[progress_id] = 25
        if values:
            owner.set_form_values(values)
            owner.window.update_idletasks()
            restore_actions.append(lambda: owner.set_form_values(previous))

    direct_status = getattr(parent, "status_var", None)
    if direct_status is not None and all(
        direct_status is not getattr(owner, "vars", {}).get(cid)
        for cid in status_ids
    ):
        previous_status = direct_status.get()
        direct_status.set("Loading...................")
        parent.update_idletasks()
        restore_actions.append(lambda: direct_status.set(previous_status))

    if owner is None or not any(cid.lower().startswith("pb") for cid in owner.vars):
        top = parent.winfo_toplevel()
        stack = list(top.winfo_children())
        while stack:
            widget = stack.pop()
            stack.extend(widget.winfo_children())
            if not isinstance(widget, ttk.Progressbar):
                continue
            if str(widget.cget("mode")) == "indeterminate":
                widget.start(12)
                restore_actions.append(widget.stop)
                continue
            variable_name = str(widget.cget("variable"))
            try:
                if variable_name:
                    previous_value = top.tk.globalgetvar(variable_name)
                    top.tk.globalsetvar(variable_name, 25)
                    restore_actions.append(
                        lambda name=variable_name, value=previous_value: top.tk.globalsetvar(name, value)
                    )
                else:
                    previous_value = widget.cget("value")
                    widget.configure(value=25)
                    restore_actions.append(
                        lambda bar=widget, value=previous_value: bar.configure(value=value)
                    )
            except tk.TclError:
                continue
        top.update_idletasks()

    def restore() -> None:
        for action in reversed(restore_actions):
            try:
                action()
            except (tk.TclError, RuntimeError):
                pass

    return restore
    style.configure(
        "Horizontal.TProgressbar",
        background=PROGRESS_GREEN,
        troughcolor="#ffffff",
        lightcolor=PROGRESS_GREEN,
        darkcolor=PROGRESS_GREEN,
    )


class _ThemedMessageBox:
    """Small API-compatible subset of tkinter.messagebox with a shared background."""

    @staticmethod
    def _show(
        title: str,
        message: str,
        labels: tuple[str, ...],
        values: dict[str, Any],
        close_value: Any,
        options: dict[str, Any],
    ) -> Any:
        parent = options.get("parent") or tk._default_root
        if parent is None:
            raise RuntimeError("A Tk root must exist before showing a message box.")

        restore_activity = begin_dialog_activity(parent)
        window = tk.Toplevel(parent)
        window.title(title)
        window.transient(parent)
        window.resizable(False, False)
        apply_dialog_theme(window)
        result: dict[str, Any] = {"value": close_value}

        tk.Label(
            window,
            text=title,
            bg=TITLE_BACKGROUND,
            fg=TITLE_FOREGROUND,
            font=("TkDefaultFont", 10, "bold"),
            anchor="w",
            padx=12,
            pady=6,
        ).pack(fill="x")
        tk.Label(
            window,
            text=message,
            bg=APP_BACKGROUND,
            fg=APP_FOREGROUND,
            justify="left",
            anchor="w",
            wraplength=520,
            font=("TkDefaultFont", 10),
            padx=18,
            pady=18,
        ).pack(fill="both", expand=True)
        button_row = ttk.Frame(window, padding=(12, 0, 12, 12))
        button_row.pack(fill="x")

        def finish(value: Any) -> None:
            result["value"] = value
            window.destroy()

        buttons: dict[str, ttk.Button] = {}
        for label in reversed(labels):
            button = ttk.Button(
                button_row,
                text=label,
                command=lambda key=label: finish(values[key]),
            )
            button.pack(side="right", padx=(6, 0))
            buttons[label] = button

        default_option = options.get("default")
        default_label = str(default_option).capitalize() if default_option else labels[0]
        if default_label not in buttons:
            default_label = labels[0]
        window.protocol("WM_DELETE_WINDOW", lambda: finish(close_value))
        window.bind("<Return>", lambda event: finish(values[default_label]))
        window.bind("<Escape>", lambda event: finish(close_value))
        window.grab_set()
        buttons[default_label].focus_set()
        try:
            window.wait_window()
        finally:
            restore_activity()
        return result["value"]

    @classmethod
    def showinfo(cls, title: str, message: str, **options: Any) -> str:
        return cls._show(title, message, ("OK",), {"OK": "ok"}, "ok", options)

    @classmethod
    def showwarning(cls, title: str, message: str, **options: Any) -> str:
        return cls._show(title, message, ("OK",), {"OK": "ok"}, "ok", options)

    @classmethod
    def showerror(cls, title: str, message: str, **options: Any) -> str:
        return cls._show(title, message, ("OK",), {"OK": "ok"}, "ok", options)

    @classmethod
    def askyesno(cls, title: str, message: str, **options: Any) -> bool:
        return bool(cls._show(
            title, message, ("Yes", "No"), {"Yes": True, "No": False}, False, options
        ))

    @classmethod
    def askokcancel(cls, title: str, message: str, **options: Any) -> bool:
        return bool(cls._show(
            title, message, ("OK", "Cancel"), {"OK": True, "Cancel": False}, False, options
        ))

    @classmethod
    def askyesnocancel(cls, title: str, message: str, **options: Any) -> bool | None:
        return cls._show(
            title,
            message,
            ("Yes", "No", "Cancel"),
            {"Yes": True, "No": False, "Cancel": None},
            None,
            options,
        )


messagebox = _ThemedMessageBox()


class _ThemedSimpleDialog:
    """The integer prompt used by reports, styled with the shared window color."""

    @staticmethod
    def askinteger(
        title: str,
        prompt: str,
        **options: Any,
    ) -> int | None:
        parent = options.get("parent") or tk._default_root
        if parent is None:
            raise RuntimeError("A Tk root must exist before showing a dialog.")
        minimum = options.get("minvalue")
        maximum = options.get("maxvalue")
        value: dict[str, int | None] = {"value": None}

        restore_activity = begin_dialog_activity(parent)
        window = tk.Toplevel(parent)
        window.title(title)
        window.transient(parent)
        window.resizable(False, False)
        apply_dialog_theme(window)
        if "initialvalue" in options and options["initialvalue"] is not None:
            initial = str(options["initialvalue"])
        else:
            initial = ""
        entry_var = tk.StringVar(master=window, value=initial)
        tk.Label(
            window,
            text=title,
            bg=TITLE_BACKGROUND,
            fg=TITLE_FOREGROUND,
            font=("TkDefaultFont", 10, "bold"),
            anchor="w",
            padx=12,
            pady=6,
        ).pack(fill="x")
        tk.Label(
            window,
            text=prompt,
            bg=APP_BACKGROUND,
            fg=APP_FOREGROUND,
            justify="left",
            wraplength=500,
            padx=16,
            pady=14,
        ).pack(fill="x")
        entry = ttk.Entry(window, textvariable=entry_var, width=24)
        entry.pack(fill="x", padx=16, pady=(0, 12))
        status_var = tk.StringVar(master=window)
        tk.Label(
            window,
            textvariable=status_var,
            bg=MESSAGE_BAR_BACKGROUND,
            fg=APP_FOREGROUND,
            anchor="w",
        ).pack(fill="x", padx=16, pady=(0, 8))
        buttons = ttk.Frame(window, padding=(12, 0, 12, 12))
        buttons.pack(fill="x")

        def cancel() -> None:
            if window.winfo_exists():
                window.destroy()

        def accept() -> None:
            try:
                parsed = int(entry_var.get().strip())
            except ValueError:
                status_var.set("Enter a whole number to continue.")
                entry.focus_set()
                return
            if minimum is not None and parsed < minimum:
                status_var.set(f"Enter a number of at least {minimum}.")
                entry.focus_set()
                return
            if maximum is not None and parsed > maximum:
                status_var.set(f"Enter a number no greater than {maximum}.")
                entry.focus_set()
                return
            value["value"] = parsed
            window.destroy()

        ttk.Button(buttons, text="Cancel", command=cancel).pack(side="right")
        ttk.Button(buttons, text="OK", command=accept).pack(side="right", padx=(0, 6))
        window.protocol("WM_DELETE_WINDOW", cancel)
        window.bind("<Return>", lambda event: accept())
        window.bind("<Escape>", lambda event: cancel())
        window.grab_set()
        entry.focus_set()
        entry.selection_range(0, "end")
        try:
            window.wait_window()
        finally:
            restore_activity()
        return value["value"]


simpledialog = _ThemedSimpleDialog()
