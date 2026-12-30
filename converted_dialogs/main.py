"""Interactive launcher for all converted LibreOffice Tkinter dialogs."""

from __future__ import annotations

from datetime import date, datetime
from html import escape
from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, ttk
import shutil
from typing import Callable
import webbrowser

if __package__ in (None, ""):
    _pkg_parent = str(Path(__file__).resolve().parent.parent)
    if _pkg_parent not in sys.path:
        sys.path.insert(0, _pkg_parent)
    from converted_dialogs import DIALOG_CLASSES, DIALOG_REGISTRY
    from converted_dialogs.data_store import (
        DELETED_RECORDS_HEADERS,
        MAILING_LIST_HEADERS,
        MailingDataStore,
        RETURN_ADDRESS_HEADERS,
        STATUS_LOG_HEADERS,
    )
    from converted_dialogs.mailing_list_form import MailingListFormDialog
    from converted_dialogs.print_labels import PrintLabelsDialog
    from converted_dialogs.print_letters import PrintLettersDialog
    from converted_dialogs.return_address_dialog_form import ReturnAddressDialogFormDialog
    from converted_dialogs.retention_warning import RetentionWarningDialog
    from converted_dialogs.retention_vault_window import RetentionVaultWindow
    from converted_dialogs.shutdown_dialog_form import ShutdownDialogFormDialog
    from converted_dialogs.ui_theme import (
        APP_BACKGROUND,
        apply_dialog_theme,
        begin_dialog_activity,
        messagebox,
        simpledialog,
    )
else:
    from . import DIALOG_CLASSES, DIALOG_REGISTRY
    from .data_store import (
        DELETED_RECORDS_HEADERS,
        MAILING_LIST_HEADERS,
        MailingDataStore,
        RETURN_ADDRESS_HEADERS,
        STATUS_LOG_HEADERS,
    )
    from .full_setup_wizard import FullSetupWizardDialog
    from .mailing_list_form import MailingListFormDialog
    from .print_labels import PrintLabelsDialog
    from .print_letters import PrintLettersDialog
    from .preview_tabs_form import PreviewTabsFormDialog
    from .return_address_dialog_form import ReturnAddressDialogFormDialog
    from .retention_warning import RetentionWarningDialog
    from .retention_vault_window import RetentionVaultWindow
    from .shutdown_dialog_form import ShutdownDialogFormDialog
    from .setup_dialog_form import SetupDialogFormDialog
    from .ui_theme import (
        APP_BACKGROUND,
        apply_dialog_theme,
        begin_dialog_activity,
        messagebox,
        simpledialog,
    )


STATUS_CONTROL_IDS = (
    "LabelMsgBar",
    "lblStatusMsg",
    "lblStatusMsgShutdown",
    "lblPreviewNavMsg",
    "lblRunFullSetup",
    "lblStartUpWizardMsg",
    "lblWarningMessage",
)


def update_dialog_status(
    dialog: object | None,
    message: str,
    progress: int = 100,
) -> None:
    """Update the message and progress controls present on a working dialog."""
    if dialog is None or not hasattr(dialog, "set_form_values"):
        return
    window = getattr(dialog, "window", None)
    if window is None or not window.winfo_exists():
        return
    values: dict[str, object] = {}
    for control_id in STATUS_CONTROL_IDS:
        if control_id in dialog.vars:
            values[control_id] = message
            break
    progress_controls = [
        control_id for control_id in dialog.vars
        if control_id.lower().startswith("pb")
    ]
    if progress_controls:
        values[progress_controls[0]] = max(0, min(100, int(progress)))
    if values:
        dialog.set_form_values(values)
        window.update_idletasks()


def show_context_message(
    parent: tk.Misc,
    title: str,
    message: str,
    background: str,
    buttons: tuple[str, ...] = ("OK",),
    default: str | None = None,
) -> str:
    """Show a modal message with the background color of its invoking action."""
    window = tk.Toplevel(parent)
    window.title(title)
    restore_activity = begin_dialog_activity(parent)
    background = APP_BACKGROUND
    window.configure(bg=background)
    apply_dialog_theme(window)
    window.transient(parent)
    window.resizable(False, False)
    result = {"value": ""}

    tk.Label(
        window,
        text=title,
        bg="#000000",
        fg="#ffffff",
        font=("TkDefaultFont", 10, "bold"),
        anchor="w",
        padx=12,
        pady=6,
    ).pack(fill="x")

    def linear_channel(value: int) -> float:
        channel = value / 255
        return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4

    rgb = tuple(int(background[index:index + 2], 16) for index in (1, 3, 5))
    luminance = sum(
        weight * linear_channel(channel)
        for weight, channel in zip((0.2126, 0.7152, 0.0722), rgb)
    )
    text_color = "#000000" if luminance > 0.179 else "#ffffff"

    tk.Label(
        window,
        text=message,
        bg=background,
        fg=text_color,
        justify="left",
        wraplength=480,
        font=("TkDefaultFont", 10),
        padx=18,
        pady=18,
    ).pack(fill="both", expand=True)
    button_row = ttk.Frame(window, padding=(12, 0, 12, 12))
    button_row.pack(fill="x")

    def finish(value: str) -> None:
        result["value"] = value
        window.destroy()

    for label in reversed(buttons):
        ttk.Button(button_row, text=label, command=lambda value=label: finish(value)).pack(
            side="right", padx=(6, 0)
        )
    fallback = default or buttons[-1]
    window.protocol("WM_DELETE_WINDOW", lambda: finish(fallback))
    window.bind("<Return>", lambda event: finish(default or buttons[0]))
    window.bind("<Escape>", lambda event: finish(fallback))
    window.grab_set()
    try:
        window.wait_window()
    finally:
        restore_activity()
    return result["value"]


class MailingListController:
    """Connect the converted Mailing List form to the CSV/SQLite data store."""

    FIELD_COLUMNS = {
        "txtType": 1,
        "txtName": 2,
        "txtStreetNumber": 3,
        "txtStreetName": 4,
        "txtCityName": 5,
        "txtState": 6,
        "txtZipcode": 7,
        "txtLanguageCode": 8,
        "txtLanguageOverrideCode": 9,
        "txtHomeVisitDate": 10,
        "txtRecordUpdate": 11,
        "lstAtHome": 12,
        "lstDoNotCall": 13,
        "lstNotAtHome": 14,
        "lstNonEnglish": 15,
        "lstLetters": 16,
        "lstGender": 17,
        "txtRemarks": 18,
    }

    def __init__(
        self,
        master: tk.Misc,
        on_data_changed: Callable[[], None] | None = None,
    ) -> None:
        self.master = master
        self.on_data_changed = on_data_changed
        self.store = MailingDataStore()
        self.active_dialog: SetupDialogFormDialog | None = None
        self.rows = self.store.load_mailing_list()
        self.current_index = 0 if self.rows else -1
        self.new_record_mode = False
        self.filtered_indices: list[int] = []
        self.filtered_position = 0
        self.form: MailingListFormDialog | None = None
        self.retention_window: RetentionVaultWindow | None = None
        self.retention_warning: RetentionWarningDialog | None = None
        self.shutdown_dialog: ShutdownDialogFormDialog | None = None

    def open(self) -> MailingListFormDialog:
        self.form = MailingListFormDialog(
            master=self.master,
            action_handler=self.handle_action,
        )
        self.caution_icon_geometry = self.form.imgCautionSign.place_info()
        self.form.window.transient(self.master)
        self.refresh_form()
        self.form.window.after_idle(self.check_retention_vault)
        return self.form

    def check_retention_vault(self) -> None:
        if self.form is None or not self.form.window.winfo_exists():
            return
        stats = self.store.get_retention_stats()
        if stats["count"]:
            has_due_records = stats["due_count"] > 0
            try:
                reminder_due = self.store.retention_notice_due()
            except (OSError, ValueError) as exc:
                messagebox.showwarning(
                    "Retention Reminder",
                    f"The saved reminder date could not be read; the Retention Vault will be shown.\n{exc}",
                    parent=self.form.window,
                )
                reminder_due = True
            vault_is_open = (
                self.retention_window is not None
                and self.retention_window.window.winfo_exists()
            )
            warning_is_open = (
                self.retention_warning is not None
                and self.retention_warning.window.winfo_exists()
            )
            if (has_due_records or reminder_due) and not vault_is_open and not warning_is_open:
                self.open_retention_vault()
        self.form.window.after(60_000, self.check_retention_vault)

    def open_retention_vault(self) -> None:
        if self.form is None or not self.form.window.winfo_exists():
            return
        self.open_retention_warning()

    def open_retention_warning(self) -> None:
        if self.form is None or not self.form.window.winfo_exists():
            return
        if (
            self.retention_warning is not None
            and self.retention_warning.window.winfo_exists()
        ):
            self.retention_warning.window.lift()
            return
        try:
            self.store.mark_retention_notice_shown()
        except OSError as exc:
            messagebox.showwarning(
                "Retention Reminder",
                f"The reminder date could not be saved:\n{exc}",
                parent=self.form.window,
            )
        self.retention_warning = RetentionWarningDialog(
            self.form.window,
            action_handler=self.handle_retention_warning_action,
        )
        self.retention_warning.window.transient(self.form.window)
        self.refresh_retention_warning()
        self.retention_warning.window.grab_set()

    def refresh_retention_warning(self) -> None:
        if self.form is not None:
            self.refresh_form()
        if self.retention_warning is None or not self.retention_warning.window.winfo_exists():
            return
        stats = self.store.get_retention_stats()
        rows = stats["rows"]
        oldest_days = max(
            (max(0, (date.today() - date.fromisoformat(row[19])).days) for row in rows),
            default=0,
        )
        if not rows:
            heading = "Vault is currently empty (0 records held)."
            explanation = "INSTRUCTION: No records are available to restore or purge. Click 'Close Warning' to return to the Mailing List Console."
        elif stats["due_count"]:
            heading = f"RETENTION VAULT WARNING: {stats['due_count']} record(s) are due for deletion or purge."
            explanation = f"INSTRUCTION: Choose 'Restore Record(s)' to return records to the active list, or 'Purge Expired Record(s)' to review retention records. {len(rows)} record(s) held; oldest: {oldest_days} day(s)."
        else:
            heading = "RETENTION VAULT WARNING: Records are held under the 30-day retention period."
            explanation = f"INSTRUCTION: Choose 'Restore Record(s)' to reverse an accidental deletion, or 'Purge Expired Record(s)' to review records. {len(rows)} record(s) held; oldest: {oldest_days} day(s)."
        self.retention_warning.set_form_values({
            "lblWarningMessage": heading,
            "lblExplanation": explanation,
            "pbRetentionProgress": 100,
        })

    def handle_retention_warning_action(
        self,
        control_id: str,
        target: str,
        values: dict[str, object],
    ) -> None:
        if self.retention_warning is None:
            return
        cid = control_id.lower()
        if cid in ("btnrestore", "btnpurge"):
            stats = self.store.get_retention_stats()
            if not stats["count"]:
                update_dialog_status(
                    self.retention_warning,
                    "Retention Vault is empty — nothing to restore or purge.",
                    100,
                )
                messagebox.showinfo(
                    "Vault Empty",
                    "There are no deleted records in the Retention Vault.",
                    parent=self.retention_warning.window,
                )
                self.refresh_retention_warning()
                return
            if self.retention_window is not None and self.retention_window.window.winfo_exists():
                self.retention_window.window.lift()
                return
            update_dialog_status(
                self.retention_warning,
                "Opening Retention Vault records for review...",
                25,
            )
            self.retention_window = RetentionVaultWindow(
                self.retention_warning.window,
                self.store,
                self.refresh_retention_warning,
            )
        elif cid == "btnclosewarning":
            self.retention_warning.window.destroy()
            self.retention_warning = None
            self.refresh_form()

    def refresh_form(self) -> None:
        if self.form is None:
            return
        self.rows = self.store.load_mailing_list()
        self.update_caution_sign()
        if self.rows:
            if self.current_index < 0:
                self.current_index = 0
            self.current_index = min(self.current_index, len(self.rows) - 1)
            row = self.rows[self.current_index]
            values = {
                control_id: row[column]
                for control_id, column in self.FIELD_COLUMNS.items()
            }
            values["numRecordCount"] = str(len(self.rows))
            values["lblTotalRecords"] = "Total Records"
            if self.filtered_indices:
                values["LabelMsgBar"] = (
                    f"Filtered {self.filtered_position + 1} of {len(self.filtered_indices)} "
                    f"— Item #{row[0]}"
                )
            else:
                values["LabelMsgBar"] = f"Record {self.current_index + 1} of {len(self.rows)}"
            values["pbMailListProgress"] = 100
            self.form.set_form_values(values)
        else:
            self.current_index = -1
            self.form.clear_form_values()
            self.form.set_form_values({
                "numRecordCount": "0",
                "LabelMsgBar": "No mailing records",
                "pbMailListProgress": 0,
            })

    def update_caution_sign(self) -> None:
        if self.form is None:
            return
        icon = self.form.controls.get("imgCautionSign")
        if icon is None:
            return
        active_count = sum(any(value.strip() for value in row[1:]) for row in self.rows)
        baseline_count = max(self.store.get_baseline_count(), active_count)
        should_show = baseline_count == 0 or active_count * 100 < baseline_count
        if should_show:
            if not icon.winfo_manager():
                icon.place(**self.caution_icon_geometry)
        else:
            icon.place_forget()

    def open_next_record_dialog(self) -> None:
        if self.form is None or not self.rows:
            return
        if self.new_record_mode:
            messagebox.showinfo(
                "Next Record",
                "Save or cancel the new record before navigating the Mailing List.",
                parent=self.form.window,
            )
            return

        if self.filtered_indices:
            record_indices = [
                index for index in self.filtered_indices if 0 <= index < len(self.rows)
            ]
            if not record_indices:
                self.filtered_indices.clear()
                return
            try:
                current_position = record_indices.index(self.current_index)
            except ValueError:
                current_position = max(
                    0, min(self.filtered_position, len(record_indices) - 1)
                )
        else:
            record_indices = list(range(len(self.rows)))
            current_position = max(0, min(self.current_index, len(record_indices) - 1))

        current_row = self.rows[record_indices[current_position]]
        if self.filtered_indices:
            location = (
                f"Current record: {record_indices[current_position] + 1} of {len(self.rows)} "
                f"— Item #{current_row[0]}  |  Search result "
                f"{current_position + 1} of {len(record_indices)}"
            )
        else:
            location = (
                f"Current record: {record_indices[current_position] + 1} of {len(self.rows)} "
                f"— Item #{current_row[0]}"
            )

        restore_activity = begin_dialog_activity(self.form.window)
        dialog = tk.Toplevel(self.form.window)
        dialog.title("Next Record")
        dialog.geometry("560x230")
        dialog.resizable(False, False)
        dialog.transient(self.form.window)
        apply_dialog_theme(dialog)
        ttk.Label(
            dialog,
            text="NEXT RECORD",
            style="Title.TLabel",
            font=("TkDefaultFont", 11, "bold"),
            padding=6,
        ).pack(fill="x", padx=12, pady=(12, 8))
        tk.Label(
            dialog,
            text=location,
            bg="#ffff00",
            fg="#000000",
            font=("TkDefaultFont", 10, "bold"),
            anchor="w",
            padx=8,
            pady=6,
        ).pack(fill="x", padx=12, pady=(0, 8))
        ttk.Label(
            dialog,
            text="Choose the next record, jump 1–10 records forward, or go to the last record.",
            wraplength=520,
        ).pack(fill="x", padx=12, pady=(0, 8))

        jump_row = ttk.Frame(dialog, padding=(12, 0, 12, 8))
        jump_row.pack(fill="x")
        ttk.Label(jump_row, text="Jump forward:").pack(side="left")
        jump_var = tk.StringVar(master=dialog, value="1")
        jump_box = ttk.Spinbox(
            jump_row,
            from_=1,
            to=10,
            width=5,
            textvariable=jump_var,
            wrap=True,
        )
        jump_box.pack(side="left", padx=(8, 4))
        ttk.Label(jump_row, text="record(s)").pack(side="left")

        chosen: dict[str, int | None] = {"index": None}
        last_position = len(record_indices) - 1

        def choose_position(position: int) -> None:
            position = max(0, min(position, last_position))
            chosen["index"] = record_indices[position]
            chosen["position"] = position
            dialog.destroy()

        def jump_forward() -> None:
            try:
                steps = int(jump_var.get())
            except ValueError:
                jump_var.set("1")
                return
            if not 1 <= steps <= 10:
                jump_var.set(str(max(1, min(10, steps))))
                return
            choose_position(current_position + steps)

        action_row = ttk.Frame(dialog, padding=(12, 0, 12, 12))
        action_row.pack(fill="x")
        next_button = ttk.Button(
            action_row,
            text="Next Record",
            command=lambda: choose_position(current_position + 1),
        )
        next_button.pack(side="left")
        jump_button = ttk.Button(action_row, text="Jump Forward", command=jump_forward)
        jump_button.pack(side="left", padx=6)
        ttk.Button(
            action_row,
            text="Go to Last Record",
            command=lambda: choose_position(last_position),
        ).pack(side="right")
        ttk.Button(action_row, text="Cancel", command=dialog.destroy).pack(
            side="right", padx=6
        )
        if current_position >= last_position:
            next_button.state(["disabled"])
            jump_button.state(["disabled"])
        dialog.protocol("WM_DELETE_WINDOW", dialog.destroy)
        dialog.grab_set()
        if current_position < last_position:
            next_button.focus_set()
        try:
            dialog.wait_window()
        finally:
            restore_activity()

        target_index = chosen["index"]
        if target_index is None:
            return
        self.current_index = target_index
        if self.filtered_indices:
            self.filtered_position = chosen["position"] or 0
        self.new_record_mode = False
        self.refresh_form()

    def record_from_form(self, values: dict[str, object]) -> list[str]:
        row = [""] * 19
        for control_id, column in self.FIELD_COLUMNS.items():
            row[column] = str(values.get(control_id, "")).strip()
        row[0] = str(self.current_index + 1) if self.current_index >= 0 else str(len(self.rows) + 1)
        return row

    def open_shutdown_dialog(self) -> None:
        if self.form is None:
            return
        if (
            self.shutdown_dialog is not None
            and self.shutdown_dialog.window.winfo_exists()
        ):
            self.shutdown_dialog.window.lift()
            return
        self.shutdown_dialog = ShutdownDialogFormDialog(
            master=self.form.window,
            action_handler=self.handle_shutdown_action,
        )
        self.shutdown_dialog.window.transient(self.form.window)
        update_dialog_status(self.shutdown_dialog, "Ready. Choose an action.", 0)
        self.shutdown_dialog.window.grab_set()

    def handle_shutdown_action(
        self,
        control_id: str,
        target: str,
        values: dict[str, object],
    ) -> None:
        cid = control_id.lower()
        if cid in ("btnreturn_click", "btncancel_click", "btngomailinglist"):
            update_dialog_status(self.shutdown_dialog, "Returning to Mailing List Form...", 100)
            if self.shutdown_dialog is not None:
                self.shutdown_dialog.window.destroy()
                self.shutdown_dialog = None
            if self.form is not None and self.form.window.winfo_exists():
                self.form.window.deiconify()
                self.form.window.lift()
        elif cid == "btngoreturnaddress":
            update_dialog_status(self.shutdown_dialog, "Opening editable Return Address Console...", 60)
            if self.shutdown_dialog is not None:
                self.shutdown_dialog.window.destroy()
                self.shutdown_dialog = None
            if self.form is not None:
                ReturnAddressController(
                    self.form.window,
                    on_close=self.open_shutdown_dialog,
                ).open()
        elif cid == "btnsave":
            update_dialog_status(self.shutdown_dialog, "Synchronizing saved mailing records...", 35)
            try:
                self.store.sync_sqlite_cache()
            except OSError as exc:
                messagebox.showerror("Save Failed", str(exc), parent=self.shutdown_dialog.window)
                return
            update_dialog_status(self.shutdown_dialog, "Mailing records and cache are synchronized.", 100)
            messagebox.showinfo(
                "Document Saved",
                "Mailing records are saved to CSV as changes are committed. The local data cache is synchronized.",
                parent=self.shutdown_dialog.window,
            )
        elif cid == "btndontsave":
            update_dialog_status(self.shutdown_dialog, "Committed CSV changes are already saved.", 100)
            messagebox.showinfo(
                "Save Behavior",
                "Committed mailing-list changes are saved to CSV immediately and cannot be discarded from this dialog.",
                parent=self.shutdown_dialog.window,
            )
        elif cid in ("btnexit_exit", "btnexit"):
            update_dialog_status(self.shutdown_dialog, "Waiting for exit confirmation...", 35)
            if messagebox.askyesno(
                "Exit Mailing List System",
                "Close the Mailing List Management System?",
                parent=self.shutdown_dialog.window,
            ):
                if self.shutdown_dialog is not None:
                    self.shutdown_dialog.window.destroy()
                    self.shutdown_dialog = None
                if self.form is not None:
                    self.form.window.destroy()
                self.master.destroy()
        elif cid == "btnbackupreportsshutdown":
            update_dialog_status(self.shutdown_dialog, "Opening Reports Vault Manager...", 20)
            self.backup_or_restore_reports()
        else:
            update_dialog_status(self.shutdown_dialog, f"Selected: {control_id}", 100)
            messagebox.showinfo(
                "Shutdown Console",
                f"{control_id} is not connected in the Python application.",
                parent=self.shutdown_dialog.window,
            )

    def backup_or_restore_reports(self) -> None:
        parent = (
            self.shutdown_dialog.window
            if self.shutdown_dialog is not None and self.shutdown_dialog.window.winfo_exists()
            else self.form.window if self.form is not None else self.master
        )
        backup = messagebox.askyesnocancel(
            "Reports Vault Manager",
            "Yes: back up Reports to RecoveryVault/Records.\n"
            "No: restore missing report files from RecoveryVault/Records.\n"
            "Cancel: return to the Shutdown Console.",
            parent=parent,
        )
        if backup is None:
            update_dialog_status(self.shutdown_dialog, "Reports Vault action cancelled.", 0)
            return
        reports_dir = self.store.reports_dir
        vault_dir = self.store.vault_dir / "Records"
        try:
            update_dialog_status(self.shutdown_dialog, "Synchronizing Reports with RecoveryVault/Records...", 45)
            reports_dir.mkdir(parents=True, exist_ok=True)
            vault_dir.mkdir(parents=True, exist_ok=True)
            copied = 0
            if backup:
                for source in reports_dir.iterdir():
                    if source.is_file():
                        shutil.copy2(source, vault_dir / source.name)
                        copied += 1
                title = "Backup Complete"
                message = f"{copied} report file(s) backed up to RecoveryVault/Records/."
            else:
                for source in vault_dir.iterdir():
                    destination = reports_dir / source.name
                    if source.is_file() and not destination.exists():
                        shutil.copy2(source, destination)
                        copied += 1
                title = "Recovery Complete"
                message = f"{copied} missing report file(s) restored to Reports/."
        except OSError as exc:
            update_dialog_status(self.shutdown_dialog, f"Reports Vault operation failed: {exc}", 0)
            messagebox.showerror("Reports Vault Error", str(exc), parent=parent)
            return
        update_dialog_status(self.shutdown_dialog, message, 100)
        messagebox.showinfo(title, message, parent=parent)

    def show_search_dialog(self, mode: str = "search") -> None:
        if self.form is None:
            return

        accent = APP_BACKGROUND
        text_color = "#000000"
        dialog = tk.Toplevel(self.form.window)
        dialog.title("Find Records to Update" if mode == "update" else "Search Mailing List")
        dialog.geometry("700x500")
        dialog.transient(self.form.window)
        dialog.configure(bg=accent)
        apply_dialog_theme(dialog)
        dialog.resizable(False, False)
        dialog.grab_set()

        tk.Label(
            dialog,
            text="SELECT RECORDS TO UPDATE" if mode == "update" else "SEARCH MAILING LIST",
            bg="#000000",
            fg="#ffffff",
            font=("TkDefaultFont", 10, "bold"),
            justify="left",
        ).pack(fill="x", padx=12, pady=(10, 0))
        tk.Label(
            dialog,
            text=(
                "Enter a name, street number/name, city, ZIP, #1 or ITEM 1. "
                "Highlight one or more results, or use Select All Results."
            ),
            bg=accent,
            fg=text_color,
            justify="left",
        ).pack(fill="x", padx=12, pady=(0, 8))

        query_var = tk.StringVar(master=dialog)
        search_entry = ttk.Entry(dialog, textvariable=query_var)
        search_entry.pack(fill="x", padx=12, pady=(0, 8))
        search_entry.focus_set()

        selected_query_var = tk.StringVar(master=dialog, value="Search selection: (none)")
        tk.Label(
            dialog,
            textvariable=selected_query_var,
            bg="#ffff00",
            fg="#000000",
            font=("TkDefaultFont", 10, "bold"),
        ).pack(fill="x", padx=12, pady=(0, 6))

        result_frame = tk.Frame(dialog, bg=accent)
        result_frame.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        result_frame.rowconfigure(0, weight=1)
        result_frame.columnconfigure(0, weight=1)

        listbox = tk.Listbox(
            result_frame,
            height=16,
            font=("TkDefaultFont", 10),
            exportselection=False,
            selectmode=tk.EXTENDED,
        )
        listbox.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(result_frame, orient="vertical", command=listbox.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        listbox.configure(yscrollcommand=scrollbar.set)

        matches: list[int] = []
        searched_term = ""

        def update_selection_label() -> None:
            selected_positions = [position for position in listbox.curselection() if position < len(matches)]
            if not selected_positions:
                selected_query_var.set(
                    f"Search: {searched_term or '(none)'}  |  Highlight one or more results"
                )
                return
            row = self.rows[matches[selected_positions[0]]]
            selected_query_var.set(
                f"Search: {searched_term}  |  {len(selected_positions)} selected  |  "
                f"First: Item #{row[0]} — {row[2]}"
            )

        def run_search() -> None:
            nonlocal matches, searched_term
            query = query_var.get().strip()
            listbox.delete(0, "end")
            self.rows = self.store.load_mailing_list()
            if not query:
                matches = []
                searched_term = ""
                selected_query_var.set("Search selection: (none)")
                return
            if query.upper() in ("#", "ITEM"):
                matches = []
                searched_term = query
                selected_query_var.set(f"Search selection: {query}  |  Invalid item search")
                messagebox.showinfo(
                    "Invalid Item Search",
                    "Please enter an Item Number after # or ITEM (for example: #1 or ITEM 1).",
                    parent=dialog,
                )
                search_entry.focus_set()
                return
            candidate_indices = (
                list(range(len(self.rows)))
                if query.upper() == "ALL"
                else self.store.search_mailing_list(query)
            )
            matches = [
                index for index in candidate_indices
                if any(value.strip() for value in self.rows[index][1:])
            ]
            searched_term = query
            selected_query_var.set(
                f"Search: {query}  |  {len(matches)} result(s). Highlight the record(s) to load."
            )
            for index in matches:
                row = self.rows[index]
                listbox.insert(
                    "end",
                    f"Item #{row[0]} — {row[2]} ({row[3]} {row[4]}, {row[5]} {row[6]} {row[7]})",
                )
            if matches:
                listbox.activate(0)
            else:
                listbox.insert("end", f"No matching records found for '{query}'.")
                selected_query_var.set(f"Search selection: {query}  |  No matches")

        def choose_selected(event: object | None = None) -> None:
            if not matches:
                return
            positions = [position for position in listbox.curselection() if position < len(matches)]
            if not positions:
                messagebox.showinfo(
                    "Select Record",
                    "Highlight one or more mailing-list records first.",
                    parent=dialog,
                )
                return
            selected_items = [self.rows[matches[position]][0] for position in positions]
            if mode == "update":
                dialog.withdraw()
                MailingListRecordEditor(
                    self.form.window,
                    dialog,
                    self,
                    selected_items,
                )
                return
            latest_rows = self.store.load_mailing_list()
            latest_indices = {
                row[0]: index for index, row in enumerate(latest_rows)
            }
            selected_items = [item for item in selected_items if item in latest_indices]
            if not selected_items:
                messagebox.showwarning(
                    "Record Changed",
                    "The selected records are no longer in the Mailing List. Search again and select current records.",
                    parent=dialog,
                )
                self.rows = latest_rows
                return
            self.rows = latest_rows
            self.filtered_indices = [latest_indices[item] for item in selected_items]
            self.current_index = self.filtered_indices[0]
            self.filtered_position = 0
            self.new_record_mode = False
            self.refresh_form()
            self.form.window.update_idletasks()
            dialog.destroy()

        def reselect() -> None:
            listbox.selection_clear(0, "end")
            query_var.set("")
            matches.clear()
            selected_query_var.set("Search selection: (none)")
            listbox.delete(0, "end")
            search_entry.focus_set()

        def select_all_results() -> None:
            if matches:
                listbox.selection_set(0, "end")
                update_selection_label()

        def clear_selection() -> None:
            listbox.selection_clear(0, "end")
            update_selection_label()

        def close_search() -> None:
            dialog.destroy()

        listbox.bind("<Double-Button-1>", choose_selected)
        listbox.bind("<<ListboxSelect>>", lambda event: update_selection_label())
        search_entry.bind("<Return>", lambda event: run_search())

        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill="x", padx=12, pady=(0, 10))
        ttk.Button(button_frame, text="Search", command=run_search).pack(side="left")
        ttk.Button(
            button_frame,
            text="Select All Results",
            command=select_all_results,
        ).pack(side="left", padx=(6, 0))
        ttk.Button(
            button_frame,
            text="Clear Selection",
            command=clear_selection,
        ).pack(side="left", padx=(6, 0))
        ttk.Button(button_frame, text="Reselect", command=reselect).pack(
            side="left", padx=(6, 0)
        )
        ttk.Button(button_frame, text="Cancel", command=close_search).pack(
            side="right", padx=(6, 0)
        )
        ttk.Button(button_frame, text="Close", command=close_search).pack(side="right")
        ttk.Button(button_frame, text="Select", command=choose_selected).pack(side="right")
        dialog.protocol("WM_DELETE_WINDOW", close_search)

    def handle_action(self, control_id: str, target: str, values: dict[str, object]) -> None:
        if self.form is None:
            return
        cid = control_id.lower()

        if cid == "btnclose_click":
            self.open_shutdown_dialog()
        elif "close" in cid or "exit" in cid:
            self.form.window.destroy()
        elif cid in ("btnprevious_click", "btnprevious"):
            if self.rows:
                self.new_record_mode = False
                if self.filtered_indices:
                    if self.filtered_position <= 0:
                        show_context_message(
                            self.form.window,
                            "Start of Filtered Selection",
                            "You are already at the first record in your Search Filter.",
                            "#ff5429",
                        )
                        return
                    self.filtered_position -= 1
                    self.current_index = self.filtered_indices[self.filtered_position]
                else:
                    if self.current_index <= 0:
                        show_context_message(
                            self.form.window,
                            "Start of Records",
                            "You are already at the first record.",
                            "#ff5429",
                        )
                        return
                    self.current_index -= 1
                self.refresh_form()
        elif cid in ("btnnext_click", "btnnext"):
            if self.rows:
                self.open_next_record_dialog()
        elif cid == "btnclearform_click":
            self.new_record_mode = True
            self.form.clear_form_values()
            self.form.set_form_values({
                "numRecordCount": "",
                "lblTotalRecords": "",
                "LabelMsgBar": "New record mode",
                "pbMailListProgress": 0,
            })
        elif "search" in cid:
            self.show_search_dialog()
        elif cid == "btnadd_click":
            if not messagebox.askokcancel(
                "Add Record",
                "Go to the last row of the mailing list and prepare a new record?\n\n"
                "The record will be added when you select Save Record.",
                parent=self.form.window,
            ):
                return
            self.filtered_indices.clear()
            self.filtered_position = 0
            self.current_index = len(self.rows)
            self.new_record_mode = True
            values_to_clear = {field: "" for field in self.FIELD_COLUMNS}
            values_to_clear["txtRecordUpdate"] = date.today().isoformat()
            values_to_clear.update({
                "numRecordCount": str(len(self.rows)),
                "LabelMsgBar": f"Add Record Mode (Item #{self.current_index + 1})",
                "pbMailListProgress": 100,
            })
            self.form.set_form_values(values_to_clear)
            self.form.controls["txtType"].focus_set()
        elif cid in ("btnsave_click", "btnsave"):
            if not self.new_record_mode:
                messagebox.showinfo(
                    "Existing Record Guardrail",
                    "Select Add Record first to add a new record, or Update Record to save edits.",
                    parent=self.form.window,
                )
                return
            row = self.record_from_form(values)
            if not row[2]:
                messagebox.showerror(
                    "Required Field Missing",
                    "Please enter the recipient's name before saving the new record.",
                    parent=self.form.window,
                )
                return
            if not messagebox.askokcancel(
                "Confirm New Record",
                f"Save new record for '{row[2]}' ({row[3]} {row[4]})?",
                parent=self.form.window,
            ):
                return
            self.rows, self.current_index = self.store.add_mailing_record(row, sort_rows=True)
            self.new_record_mode = False
            self.filtered_indices.clear()
            self.filtered_position = 0
            self.refresh_form()
            if self.on_data_changed is not None:
                self.on_data_changed()
            messagebox.showinfo(
                "Mailing Record",
                "New mailing list record saved and sorted by street.",
                parent=self.form.window,
            )
        elif cid == "btnupdate_click":
            if self.new_record_mode or not 0 <= self.current_index < len(self.rows):
                messagebox.showinfo(
                    "Existing Record Guardrail",
                    "There is no saved record selected. Click Add Record first to create a new record.",
                    parent=self.form.window,
                )
                return
            self.show_search_dialog(mode="update")
        elif cid == "btnundeletterecord":
            self.open_retention_warning()
        elif "delete" in cid:
            if self.current_index < 0:
                messagebox.showinfo(
                    "Delete Record",
                    "There is no current record to delete.",
                    parent=self.form.window,
                )
                return
            choice = messagebox.askyesnocancel(
                "Delete Record",
                "Delete the current record and move it to the Retention Vault?\n\n"
                "Yes: delete this record\n"
                "No: keep it and select another record\n"
                "Cancel or close: do nothing",
                parent=self.form.window,
            )
            if choice is not True:
                return
            try:
                self.rows, _ = self.store.delete_to_retention_vault(self.current_index)
            except OSError as exc:
                messagebox.showerror(
                    "Delete Record Failed",
                    f"The record could not be moved to the Retention Vault:\n{exc}",
                    parent=self.form.window,
                )
                return
            self.current_index = min(self.current_index, len(self.rows) - 1)
            self.refresh_form()
            if self.on_data_changed is not None:
                self.on_data_changed()
            self.open_retention_vault()
        elif cid == "btnpopulatemaillist":
            if show_context_message(
                self.form.window,
                "Populate Mailing List",
                "Replace the current mailing list with records from CADsearchData.csv?\n\n"
                "This repopulates the list and clears current activity fields. "
                "No records will be replaced if the source is missing or invalid.",
                "#0052cc",
                buttons=("Yes", "No"),
                default="No",
            ) != "Yes":
                return
            try:
                count = self.store.import_cad_csv(self.store.cad_csv, merge=False)
            except (OSError, ValueError) as exc:
                show_context_message(
                    self.form.window,
                    "Populate Mailing List Failed",
                    f"The mailing list was not replaced:\n{exc}",
                    "#0052cc",
                )
                return
            self.current_index = 0
            self.new_record_mode = False
            self.filtered_indices.clear()
            self.filtered_position = 0
            self.refresh_form()
            if self.on_data_changed is not None:
                self.on_data_changed()
            show_context_message(
                self.form.window,
                "Populate Mailing List",
                f"Repopulated the mailing list with {count} record(s) from CADsearchData.csv.",
                "#0052cc",
            )
        elif "restoreoriginal" in cid:
            if not messagebox.askyesno(
                "Restore Original List",
                "Restore the mailing list from its original baseline snapshot?",
                parent=self.form.window,
            ):
                return
            try:
                count, source = self.store.restore_original_list()
            except (OSError, ValueError) as exc:
                messagebox.showerror(
                    "Restore Original List Failed",
                    f"The mailing list was not restored:\n{exc}",
                    parent=self.form.window,
                )
                return
            self.current_index = 0 if count else -1
            self.refresh_form()
            if self.on_data_changed is not None:
                self.on_data_changed()
            messagebox.showinfo(
                "Restore Original List",
                f"Restored {count} record(s) from {source}.",
                parent=self.form.window,
            )
        elif cid == "btnmailinglistpreview":
            PreviewController(self.form.window).open_table(
                "Mailing List Preview",
                MAILING_LIST_HEADERS,
                "mailing",
            )
        elif cid == "btnreturnaddresspreview":
            PreviewController(self.form.window).open_table(
                "Return Address Preview",
                RETURN_ADDRESS_HEADERS,
                "return_address",
            )
        elif cid == "btnreturnaddressconsole":
            ReturnAddressController(self.form.window).open()
        elif cid == "btnopensetup":
            SetupController(self.form.window, return_to_controller=self).open_setup_console()
        elif cid == "commandbutton2":
            self.generate_audit_report(print_after_open=False)
        elif cid == "btnprintreport":
            self.generate_audit_report(print_after_open=True)
        elif cid == "btnclearrecord":
            self.clear_records_or_activity()
        elif cid == "btnprintltrlbl_click":
            if self.new_record_mode or not 0 <= self.current_index < len(self.rows):
                messagebox.showinfo(
                    "Single Letter and Label",
                    "Save or select a mailing-list record before printing its letter and labels.",
                    parent=self.form.window,
                )
                return
            PrintLettersDialog(
                self.form.window,
                self.store,
                single_recipient_index=self.current_index,
                include_matching_labels=True,
            )
        elif cid == "btnprintbatchltr/lbl":
            PrintLettersDialog(
                self.form.window,
                self.store,
                include_matching_labels=True,
            )
        elif "printletters" in cid:
            PrintLettersDialog(self.form.window, self.store)
        elif cid == "btnprintlabels":
            PrintLabelsDialog(self.form.window, self.store)
        elif "territory" in cid:
            from .territory_notes_dialog_form import TerritoryNotesDialogFormDialog
            TerritoryNotesDialogFormDialog(master=self.form.window)
        elif "mailinglistpreview" in cid or "preview" in cid:
            PreviewController(self.form.window).open()
        elif "clearrecord" in cid:
            if self.current_index >= 0:
                self.rows = self.store.clear_record_activity(self.current_index)
                self.refresh_form()
                if self.on_data_changed is not None:
                    self.on_data_changed()
        else:
            messagebox.showinfo(
                self.form.WINDOW_TITLE,
                f"{control_id} is available in the converted menu but is not yet connected.",
                parent=self.form.window,
            )


    def clear_records_or_activity(self) -> None:
        if self.form is None:
            return
        choice = messagebox.askyesnocancel(
            "Clear Records / Append Blank Rows",
            "Yes: append 1–10 blank rows.\n"
            "No: clear activity/status fields for an Item #.\n"
            "Cancel: return without changes.",
            parent=self.form.window,
        )
        if choice is None:
            return
        if choice:
            count = simpledialog.askinteger(
                "Append Blank Rows",
                "Enter the number of blank rows to append (1 to 10):",
                parent=self.form.window,
                minvalue=1,
                maxvalue=10,
                initialvalue=1,
            )
            if count is None:
                return
            try:
                self.rows = self.store.append_blank_rows(count)
            except OSError as exc:
                messagebox.showerror("Append Rows Failed", str(exc), parent=self.form.window)
                return
            self.current_index = len(self.rows) - count
            self.new_record_mode = False
            self.filtered_indices.clear()
            self.refresh_form()
            if self.on_data_changed is not None:
                self.on_data_changed()
            messagebox.showinfo(
                "Rows Appended",
                f"{count} blank row(s) appended. Use Update Record to fill the selected blank row.",
                parent=self.form.window,
            )
            return

        item_number = simpledialog.askinteger(
            "Clear Record Inputs",
            "Enter the Item # whose activity/status fields should be cleared:",
            parent=self.form.window,
            minvalue=1,
            maxvalue=max(1, len(self.rows)),
            initialvalue=(self.current_index + 1 if self.current_index >= 0 else 1),
        )
        if item_number is None:
            return
        row_index = next(
            (index for index, row in enumerate(self.rows) if row[0] == str(item_number)),
            None,
        )
        if row_index is None:
            messagebox.showinfo(
                "Item Not Found",
                f"No mailing-list record has Item #{item_number}.",
                parent=self.form.window,
            )
            return
        try:
            self.rows = self.store.clear_record_activity(row_index)
        except OSError as exc:
            messagebox.showerror("Clear Record Failed", str(exc), parent=self.form.window)
            return
        self.current_index = row_index
        self.new_record_mode = False
        self.refresh_form()
        if self.on_data_changed is not None:
            self.on_data_changed()
        messagebox.showinfo(
            "Inputs Cleared",
            f"Cleared activity/status inputs for Item #{item_number}.",
            parent=self.form.window,
        )

    def generate_audit_report(self, print_after_open: bool) -> None:
        if self.form is None:
            return
        scope = simpledialog.askinteger(
            "Report Scope",
            "Select report scope:\n\n"
            "1: Deleted Records / Retention Vault\n"
            "2: System Activity & Status Log\n"
            "3: Complete Territory & Retention Audit",
            parent=self.form.window,
            minvalue=1,
            maxvalue=3,
            initialvalue=3,
        )
        if scope is None:
            return
        mailing = self.store.load_mailing_list()
        deleted = self.store.load_deleted_records()
        status_rows = self.store.get_status_log()
        sections: list[str] = []

        def table(title: str, headers: list[str], rows: list[list[str]]) -> str:
            head = "".join(f"<th>{escape(value)}</th>" for value in headers)
            body = "".join(
                "<tr>" + "".join(f"<td>{escape(value)}</td>" for value in row[:len(headers)]) + "</tr>"
                for row in rows
            )
            if not body:
                body = f'<tr><td colspan="{len(headers)}">No records.</td></tr>'
            return f"<h2>{escape(title)}</h2><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"

        if scope == 1:
            title = "Deleted Records / Retention Vault Report"
            sections.append(table(title, DELETED_RECORDS_HEADERS, deleted))
        elif scope == 2:
            title = "System Activity & Status Log Report"
            sections.append(table(title, STATUS_LOG_HEADERS, status_rows))
        else:
            title = "Territory & Mailing List Audit Report"
            yes = {"yes", "y", "true", "1"}
            letters = sum(row[16].strip().casefold() in yes for row in mailing)
            dnc = sum(row[13].strip().casefold() in yes for row in mailing)
            non_english = sum(row[15].strip().casefold() in yes for row in mailing)
            sections.append(
                "<h2>Active Mailing List Summary</h2><ul>"
                f"<li>Active records: {len(mailing)}</li><li>Letters marked yes: {letters}</li>"
                f"<li>Do not call: {dnc}</li><li>Non-English: {non_english}</li>"
                f"<li>Deleted / retained: {len(deleted)}</li><li>Status log entries: {len(status_rows)}</li>"
                "</ul>"
            )
            sections.append(table("Deleted Records / Retention Vault", DELETED_RECORDS_HEADERS, deleted))
            sections.append(table("System Activity & Status Log", STATUS_LOG_HEADERS, status_rows))

        try:
            self.store.reports_dir.mkdir(parents=True, exist_ok=True)
            report_path = self.store.reports_dir / (
                f"TerritoryAuditReport_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.html"
            )
            report_path.write_text(
                "<!doctype html><html><head><meta charset='utf-8'><title>"
                + escape(title)
                + "</title><style>"
                + "@page{size:letter landscape;margin:.3in}"
                + "body{font:10pt Arial;margin:24px;color:#111}"
                + "table{border-collapse:collapse;width:100%;table-layout:fixed;margin-bottom:24px}"
                + "th,td{border:1px solid #888;padding:3px;text-align:left;vertical-align:top;overflow-wrap:anywhere;word-break:break-word}"
                + "th{background:#e8edf4;font-size:8pt}td{font-size:7pt}"
                + "@media print{body{margin:0}h1{font-size:16pt}h2{font-size:12pt}thead{display:table-header-group}tr{break-inside:avoid}}"
                + "</style></head><body>"
                + f"<h1>{escape(title)}</h1><p>Generated {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>"
                + "".join(sections)
                + "</body></html>",
                encoding="utf-8",
            )
            opened = webbrowser.open(report_path.as_uri())
        except (OSError, webbrowser.Error) as exc:
            messagebox.showerror("Report Generation Failed", str(exc), parent=self.form.window)
            return
        action = "Print Report" if print_after_open else "Records Report"
        instruction = "Use your browser's Print command." if print_after_open else "The report is open for review."
        messagebox.showinfo(
            action,
            f"Report saved to:\n{report_path}\n\n{instruction}",
            parent=self.form.window,
        )


class MailingListRecordEditor:
    """Edit selected mailing records one at a time without leaving the search."""

    def __init__(
        self,
        master: tk.Misc,
        search_dialog: tk.Toplevel,
        controller: MailingListController,
        item_numbers: list[str],
    ) -> None:
        self.search_dialog = search_dialog
        self.controller = controller
        self.item_numbers = list(dict.fromkeys(item_numbers))
        self.position = 0
        self.vars: dict[int, tk.StringVar] = {}
        self.entries: dict[int, tk.Widget] = {}
        initial_rows = controller.store.load_mailing_list()
        initial_indices = {row[0]: index for index, row in enumerate(initial_rows)}
        controller.filtered_indices = [
            initial_indices[item] for item in self.item_numbers if item in initial_indices
        ]
        controller.filtered_position = 0
        self.window = tk.Toplevel(master)
        apply_dialog_theme(self.window)
        self.window.title("Update Mailing List Record")
        self.window.geometry("820x650")
        self.window.minsize(700, 540)
        self.window.transient(master)
        self.window.protocol("WM_DELETE_WINDOW", self.return_to_search)

        self.heading_var = tk.StringVar(master=self.window)
        ttk.Label(
            self.window,
            textvariable=self.heading_var,
            font=("TkDefaultFont", 12, "bold"),
            style="Title.TLabel",
        ).pack(fill="x", padx=14, pady=(12, 8))

        body = ttk.Frame(self.window, padding=(14, 4))
        body.pack(fill="both", expand=True)
        body.columnconfigure(1, weight=1)

        for column, label in enumerate(MAILING_LIST_HEADERS[1:], start=1):
            ttk.Label(body, text=label + ":").grid(
                row=column - 1, column=0, sticky="nw", padx=(0, 10), pady=3
            )
            if column == len(MAILING_LIST_HEADERS) - 1:
                widget = tk.Text(body, height=4, wrap="word")
                widget.grid(row=column - 1, column=1, sticky="nsew", pady=3)
            else:
                variable = tk.StringVar(master=self.window)
                self.vars[column] = variable
                widget = ttk.Entry(body, textvariable=variable)
                widget.grid(row=column - 1, column=1, sticky="ew", pady=3)
            self.entries[column] = widget

        buttons = ttk.Frame(self.window, padding=(14, 8, 14, 12))
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Previous Selected", command=lambda: self.move(-1)).pack(side="left")
        ttk.Button(buttons, text="Next Selected", command=lambda: self.move(1)).pack(side="left", padx=6)
        ttk.Button(buttons, text="Save Changes", command=self.save_current).pack(side="left", padx=6)
        ttk.Button(buttons, text="Return to Search", command=self.return_to_search).pack(side="right")
        ttk.Button(buttons, text="Cancel", command=self.cancel).pack(side="right", padx=6)

        self.window.grab_set()
        self.load_current()
        if self.window.winfo_exists():
            self.window.deiconify()
            self.window.lift()
            self.window.focus_set()

    def current_values(self) -> list[str]:
        row = [""] * len(MAILING_LIST_HEADERS)
        for column, variable in self.vars.items():
            row[column] = variable.get().strip()
        remarks = self.entries[len(MAILING_LIST_HEADERS) - 1]
        row[-1] = remarks.get("1.0", "end-1c").strip()  # type: ignore[attr-defined]
        return row

    def load_current(self) -> bool:
        rows = self.controller.store.load_mailing_list()
        by_item = {row[0]: row for row in rows}
        while self.position < len(self.item_numbers) and self.item_numbers[self.position] not in by_item:
            self.item_numbers.pop(self.position)
        if not self.item_numbers:
            messagebox.showwarning(
                "Records Changed",
                "The selected records are no longer in the Mailing List. Search again.",
                parent=self.window,
            )
            self.return_to_search(force=True)
            return False
        item_number = self.item_numbers[self.position]
        self.original_row = list(by_item[item_number])
        self.controller.rows = rows
        self.controller.current_index = next(
            index for index, row in enumerate(rows) if row[0] == item_number
        )
        current_filter = {row[0]: index for index, row in enumerate(rows)}
        self.controller.filtered_indices = [
            current_filter[item] for item in self.item_numbers if item in current_filter
        ]
        self.controller.filtered_position = self.position
        self.heading_var.set(
            f"Selected record {self.position + 1} of {len(self.item_numbers)} — "
            f"Item #{item_number} — {self.original_row[2]}"
        )
        for column, variable in self.vars.items():
            variable.set(self.original_row[column])
        remarks = self.entries[len(MAILING_LIST_HEADERS) - 1]
        remarks.delete("1.0", "end")  # type: ignore[attr-defined]
        remarks.insert("1.0", self.original_row[-1])  # type: ignore[attr-defined]
        return True

    def is_dirty(self) -> bool:
        current = self.current_values()
        return any(current[column] != self.original_row[column] for column in range(1, len(current)))

    def save_current(self, confirm: bool = True) -> bool:
        values = self.current_values()
        if not values[2]:
            messagebox.showerror(
                "Validation Warning",
                "Recipient Name cannot be left blank.",
                parent=self.window,
            )
            return False
        if not self.is_dirty():
            return True
        item_number = self.item_numbers[self.position]
        if confirm and not messagebox.askokcancel(
            "Confirm Record Update",
            f"Save changes to Item #{item_number} ({values[2]})?",
            parent=self.window,
        ):
            return False

        latest_rows = self.controller.store.load_mailing_list()
        index_by_item = {row[0]: index for index, row in enumerate(latest_rows)}
        if item_number not in index_by_item:
            messagebox.showwarning(
                "Record Changed",
                f"Item #{item_number} is no longer in the Mailing List. Search again.",
                parent=self.window,
            )
            return False
        index = index_by_item[item_number]
        row = list(latest_rows[index])
        row[1:] = values[1:]
        self.controller.rows = self.controller.store.update_mailing_record(index, row)
        self.controller.current_index = index
        self.controller.filtered_indices = [
            next(i for i, current in enumerate(self.controller.rows) if current[0] == selected)
            for selected in self.item_numbers
            if any(current[0] == selected for current in self.controller.rows)
        ]
        self.controller.filtered_position = self.position
        self.controller.new_record_mode = False
        self.controller.refresh_form()
        if self.controller.on_data_changed is not None:
            self.controller.on_data_changed()
        self.original_row = list(self.controller.rows[index])
        update_dialog_status(
            self.controller.form,
            f"Updated Item #{item_number} — {values[2]}",
            100,
        )
        self.heading_var.set(
            f"Selected record {self.position + 1} of {len(self.item_numbers)} — "
            f"Item #{self.original_row[0]} — {self.original_row[2]} (saved)"
        )
        return True

    def move(self, offset: int) -> None:
        if not self.item_numbers:
            return
        target = self.position + offset
        if target < 0 or target >= len(self.item_numbers):
            return
        if self.is_dirty():
            choice = messagebox.askyesnocancel(
                "Unsaved Changes",
                "Save changes to this record before moving to the next selected record?",
                parent=self.window,
            )
            if choice is None:
                return
            if choice and not self.save_current(confirm=False):
                return
        self.position = target
        self.load_current()

    def return_to_search(self, force: bool = False) -> None:
        if not force and self.is_dirty():
            choice = messagebox.askyesnocancel(
                "Unsaved Changes",
                "Save changes before returning to Search?",
                parent=self.window,
            )
            if choice is None:
                return
            if choice and not self.save_current(confirm=False):
                return
        if self.window.winfo_exists():
            self.window.destroy()
        if self.search_dialog.winfo_exists():
            self.search_dialog.deiconify()
            self.search_dialog.lift()
            self.search_dialog.grab_set()

    def cancel(self) -> None:
        if self.is_dirty() and not messagebox.askyesno(
            "Discard Changes",
            "Discard unsaved changes to this record and return to Search?",
            parent=self.window,
        ):
            return
        self.return_to_search(force=True)


class ReturnAddressController:
    """Connect the Return Address console to the ReturnAddress.csv table."""

    FORM_COLUMNS = {
        "txtOrganization": 1,
        "txtContactName": 2,
        "txtPhoneNumber": 3,
        "txtAptSuiteUnit": 6,
        "txtCity": 7,
        "txtState": 8,
        "txtZipcode": 9,
    }

    def __init__(
        self,
        master: tk.Misc,
        on_data_changed: Callable[[], None] | None = None,
        on_close: Callable[[], None] | None = None,
    ) -> None:
        self.master = master
        self.on_data_changed = on_data_changed
        self.on_close = on_close
        self.store = MailingDataStore()
        self.rows = self.store.load_return_addresses()
        self.current_index = 0 if self.rows else -1
        self.new_record_mode = not self.rows
        self.dialog: ReturnAddressDialogFormDialog | None = None

    def open(self) -> ReturnAddressDialogFormDialog:
        self.dialog = ReturnAddressDialogFormDialog(
            master=self.master,
            action_handler=self.handle_action,
        )
        self.dialog.window.transient(self.master)
        self.dialog.window.grab_set()
        self.refresh_form()
        return self.dialog

    def refresh_form(self) -> None:
        if self.dialog is None:
            return
        self.rows = self.store.load_return_addresses()
        if self.current_index < 0 or self.current_index >= len(self.rows):
            self.current_index = -1 if self.new_record_mode or not self.rows else 0
        if self.current_index < 0:
            self.dialog.set_form_values({
                "txtOrganization": "",
                "txtContactName": "",
                "txtPhoneNumber": "",
                "txtStreetAddress": "",
                "txtAptSuiteUnit": "",
                "txtCity": "",
                "txtState": "",
                "txtZipcode": "",
                "lblStatusMsg": (
                    "New Record Mode: Enter details and select Save Record."
                    if self.rows
                    else "No saved return addresses. Enter a new record."
                ),
                "pbReturnAddrProgress": 0,
            })
            return

        row = self.rows[self.current_index]
        street_address = " ".join(value for value in (row[4], row[5]) if value)
        values = {
            form_id: row[column]
            for form_id, column in self.FORM_COLUMNS.items()
        }
        values.update({
            "txtStreetAddress": street_address,
            "lblStatusMsg": (
                f"Viewing Item #{row[0]} — Return Address "
                f"{self.current_index + 1} of {len(self.rows)}"
            ),
            "pbReturnAddrProgress": 100,
        })
        self.dialog.set_form_values(values)

    @staticmethod
    def record_from_form(values: dict[str, object]) -> list[str]:
        row = [""] * len(RETURN_ADDRESS_HEADERS)
        for form_id, column in ReturnAddressController.FORM_COLUMNS.items():
            row[column] = str(values.get(form_id, "")).strip()

        primary = str(values.get("txtStreetAddress", "")).strip()
        if primary:
            first, separator, remainder = primary.partition(" ")
            if separator and first.isdecimal():
                row[4] = first
                row[5] = remainder.strip()
            else:
                row[5] = primary
        return row

    def handle_action(
        self,
        control_id: str,
        target: str,
        values: dict[str, object],
    ) -> None:
        if self.dialog is None:
            return
        cid = control_id.lower()
        if cid == "btnpreviousrecord":
            if not self.rows:
                messagebox.showinfo(
                    "Return Address",
                    "There are no saved return address records to view.",
                    parent=self.dialog.window,
                )
            elif self.new_record_mode or self.current_index < 0:
                self.new_record_mode = False
                self.current_index = len(self.rows) - 1
                self.refresh_form()
            elif self.current_index <= 0:
                messagebox.showinfo(
                    "First Record Reached",
                    "You are already viewing the first record in the return address list.",
                    parent=self.dialog.window,
                )
            else:
                self.new_record_mode = False
                self.current_index -= 1
                self.refresh_form()
        elif cid == "btnnextrecord":
            if not self.rows:
                messagebox.showinfo(
                    "Return Address",
                    "There are no saved return address records to view.",
                    parent=self.dialog.window,
                )
            elif self.current_index >= len(self.rows) - 1:
                messagebox.showinfo(
                    "Last Record Reached",
                    "You have reached the last record in the return address list.",
                    parent=self.dialog.window,
                )
            else:
                self.new_record_mode = False
                self.current_index += 1
                self.refresh_form()
        elif cid == "btnnewrecord":
            self.new_record_mode = True
            self.current_index = -1
            self.refresh_form()
            messagebox.showinfo(
                "Ready for New Entry",
                "Enter the new return address details, then select Save Record.",
                parent=self.dialog.window,
            )
        elif cid == "btnsaverecord":
            record = self.record_from_form(values)
            if not any(record[column] for column in (1, 2, 4, 5, 6)):
                messagebox.showinfo(
                    "Nothing to Save",
                    "Enter an organization, contact name, or address before saving.",
                    parent=self.dialog.window,
                )
                return
            updated_rows = [row.copy() for row in self.rows]
            if self.new_record_mode or self.current_index < 0:
                updated_rows.append(record)
                save_index = len(updated_rows) - 1
            else:
                updated_rows[self.current_index] = record
                save_index = self.current_index
            try:
                self.store.save_return_addresses(updated_rows)
            except OSError as exc:
                messagebox.showerror(
                    "Save Failure",
                    f"The return address could not be saved:\n{exc}",
                    parent=self.dialog.window,
                )
                return
            self.rows = self.store.load_return_addresses()
            self.current_index = save_index
            self.new_record_mode = False
            self.refresh_form()
            if self.on_data_changed is not None:
                self.on_data_changed()
            messagebox.showinfo(
                "Save Complete",
                f"Return address record saved as Item #{self.current_index + 1}.",
                parent=self.dialog.window,
            )
        elif cid == "btndeleterecord":
            if self.new_record_mode or not 0 <= self.current_index < len(self.rows):
                messagebox.showinfo(
                    "Action Unavailable",
                    "There is no saved return address record selected to delete.",
                    parent=self.dialog.window,
                )
                return
            current = self.rows[self.current_index]
            name = current[1] or current[2] or f"Item #{current[0]}"
            if not messagebox.askyesno(
                "Confirm Record Deletion",
                f"Are you sure you want to delete this return address record?\n\nRecord: {name}",
                parent=self.dialog.window,
            ):
                return
            remaining_rows = [
                row.copy()
                for index, row in enumerate(self.rows)
                if index != self.current_index
            ]
            try:
                self.store.save_return_addresses(remaining_rows)
            except OSError as exc:
                messagebox.showerror(
                    "Delete Failure",
                    f"The return address could not be deleted:\n{exc}",
                    parent=self.dialog.window,
                )
                return
            self.rows = self.store.load_return_addresses()
            self.new_record_mode = not self.rows
            self.current_index = (
                min(self.current_index, len(self.rows) - 1) if self.rows else -1
            )
            self.refresh_form()
            if self.on_data_changed is not None:
                self.on_data_changed()
            messagebox.showinfo(
                "Record Deleted",
                "The return address record has been successfully deleted.",
                parent=self.dialog.window,
            )
        elif cid == "btncloserecord":
            self.dialog.window.destroy()
            if self.on_close is not None:
                self.on_close()
            else:
                self.master.lift()
                self.master.focus_set()


class PreviewController:
    """Connect the preview console to editable spreadsheet-style Tkinter views."""

    def __init__(self, master: tk.Misc) -> None:
        self.master = master
        self.store = MailingDataStore()
        self.dialog: PreviewTabsFormDialog | None = None

    def open(self) -> PreviewTabsFormDialog:
        self.dialog = PreviewTabsFormDialog(
            master=self.master,
            action_handler=self.handle_action,
        )
        update_dialog_status(self.dialog, "Ready. Select a preview tab.", 0)
        return self.dialog

    def open_table(
        self,
        title: str,
        headers: list[str],
        table_kind: str,
    ) -> None:
        window = tk.Toplevel(self.master)
        apply_dialog_theme(window)
        window.title(title)
        window.geometry("1280x720")
        window.transient(self.master)
        update_dialog_status(self.dialog, f"Loading {title}...", 20)

        header = ttk.Label(
            window,
            text=title,
            font=("TkDefaultFont", 12, "bold"),
            style="Title.TLabel",
        )
        header.pack(fill="x", padx=10, pady=(8, 6))

        toolbar = ttk.Frame(window)
        toolbar.pack(fill="x", padx=10, pady=(0, 8))
        count_var = tk.StringVar()
        ttk.Label(toolbar, textvariable=count_var).pack(side="left")

        frame = ttk.Frame(window)
        frame.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        tree = ttk.Treeview(
            frame,
            columns=headers,
            show="headings",
            height=20,
            selectmode="extended",
        )
        for header_name in headers:
            tree.heading(header_name, text=header_name)
            tree.column(header_name, width=120, minwidth=70, stretch=True)
        tree.grid(row=0, column=0, sticky="nsew")

        vertical = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        horizontal.grid(row=1, column=0, sticky="ew")
        tree.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set,
        )

        def load_rows() -> list[list[str]]:
            if table_kind == "mailing":
                return self.store.load_mailing_list()
            if table_kind == "return_address":
                return self.store.load_return_addresses()
            if table_kind == "status_log":
                return self.store.get_status_log()
            return self.store.load_deleted_records()

        def refresh_table() -> None:
            current_rows = load_rows()
            children = tree.get_children()
            if children:
                tree.delete(*children)
            for index, row in enumerate(current_rows):
                padded = (row + [""] * len(headers))[:len(headers)]
                tree.insert("", "end", iid=str(index), values=padded)
            count_var.set(f"{len(current_rows)} record(s)")
            update_dialog_status(
                self.dialog,
                f"Loaded {len(current_rows)} record(s) in {title}.",
                100,
            )
            update_delete_button()

        def update_delete_button(_event: tk.Event | None = None) -> None:
            if table_kind in ("mailing", "return_address"):
                delete_button.configure(
                    state="normal" if tree.selection() else "disabled"
                )

        def add_record() -> None:
            if table_kind == "mailing":
                controller = MailingListController(window, refresh_table)
                form = controller.open()
                controller.handle_action(
                    "btnAdd_Click",
                    "",
                    form.get_form_values(),
                )
            elif table_kind == "return_address":
                controller = ReturnAddressController(window, refresh_table)
                dialog = controller.open()
                controller.handle_action(
                    "btnNewRecord",
                    "",
                    dialog.get_form_values(),
                )

        def delete_selected() -> None:
            selected = sorted((int(item) for item in tree.selection()), reverse=True)
            if not selected:
                return
            selected_set = set(selected)
            if table_kind == "mailing":
                if not messagebox.askyesno(
                    "Move to Retention Vault",
                    f"Move {len(selected)} selected mailing record(s) to the Retention Vault?",
                    parent=window,
                ):
                    return
                try:
                    for index in selected:
                        self.store.delete_to_retention_vault(index)
                except OSError as exc:
                    messagebox.showerror(
                        "Delete Failed",
                        f"The selected record(s) could not be moved to the Retention Vault:\n{exc}",
                        parent=window,
                    )
                    refresh_table()
                    RetentionVaultWindow(window, self.store, refresh_table)
                    return
                refresh_table()
                RetentionVaultWindow(window, self.store, refresh_table)
            else:
                if not messagebox.askyesno(
                    "Delete Return Address",
                    f"Permanently delete {len(selected)} selected return address record(s)?",
                    parent=window,
                ):
                    return
                rows_to_keep = [
                    row
                    for index, row in enumerate(self.store.load_return_addresses())
                    if index not in selected_set
                ]
                try:
                    self.store.save_return_addresses(rows_to_keep)
                except OSError as exc:
                    messagebox.showerror(
                        "Delete Failed",
                        f"The selected return address record(s) could not be deleted:\n{exc}",
                        parent=window,
                    )
                    return
                refresh_table()

        delete_button = ttk.Button(
            toolbar,
            text="Delete Selected",
            command=delete_selected,
            state="disabled",
        )
        if table_kind in ("mailing", "return_address"):
            ttk.Button(toolbar, text="Add Record", command=add_record).pack(
                side="right", padx=(6, 0)
            )
            delete_button.pack(side="right", padx=(6, 0))
            tree.bind("<<TreeviewSelect>>", update_delete_button)
        ttk.Button(toolbar, text="Refresh", command=refresh_table).pack(
            side="right", padx=(6, 0)
        )
        refresh_table()

        ttk.Button(window, text="Close Preview", command=window.destroy).pack(
            pady=(0, 8)
        )

    def handle_action(
        self,
        control_id: str,
        target: str,
        values: dict[str, object],
    ) -> None:
        cid = control_id.lower()
        if cid == "btnmailinglist":
            self.open_table(
                "Mailing List Preview",
                MAILING_LIST_HEADERS,
                "mailing",
            )
        elif cid == "btnreturnaddr":
            self.open_table(
                "Return Address Preview",
                RETURN_ADDRESS_HEADERS,
                "return_address",
            )
        elif cid == "btnstatuslog":
            self.open_table(
                "Status Log Preview",
                STATUS_LOG_HEADERS,
                "status_log",
            )
        elif cid == "btnpreviewdelrecords":
            self.open_table(
                "Deleted Records Preview",
                DELETED_RECORDS_HEADERS,
                "deleted",
            )
        elif cid == "btnhelp":
            messagebox.showinfo(
                "Preview Console",
                "Preview tables are generated from the working CSV files. "
                "Use the mailing or setup controls to edit and save records.",
                parent=self.master,
            )
        elif cid == "btnreturntosetup":
            if self.dialog is not None:
                self.dialog.window.destroy()
            SetupController(self.master).open_setup_console()
        else:
            messagebox.showinfo(
                "Preview Console",
                f"{control_id} is not yet connected.",
                parent=self.master,
            )


class SetupController:
    """Run the setup and verification operations converted from LibreOffice Basic."""

    def __init__(
        self,
        master: tk.Misc,
        return_to_controller: MailingListController | None = None,
    ) -> None:
        self.master = master
        self.return_to_controller = return_to_controller
        self.store = MailingDataStore()
        self.active_dialog: SetupDialogFormDialog | None = None

    def open_full_setup(self) -> None:
        wizard = FullSetupWizardDialog(master=self.master)
        created = self.store.ensure_environment()
        self.store.sync_sqlite_cache()
        steps = (
            ("Synchronizing sub-directories from RecoveryVault...", 10),
            ("Creating working CSV and translation directories...", 30),
            ("Importing and validating the mailing baseline...", 50),
            ("Finalizing layouts and system records...", 75),
            ("System setup successfully completed. Ready.", 100),
        )
        for message, progress in steps:
            wizard.set_form_values({
                "lblRunFullSetup": message,
                "pbRunFullSetup": progress,
            })
            wizard.window.update()
            wizard.window.after(300)
        messagebox.showinfo(
            "Setup Complete",
            "Mailing List Management System environment successfully provisioned.",
            parent=wizard.window,
        )
        wizard.window.destroy()
        self.open_setup_console()

    def open_setup_console(self) -> SetupDialogFormDialog:
        dialog = SetupDialogFormDialog(
            master=self.master,
            action_handler=self.handle_action,
        )
        self.active_dialog = dialog
        verification = self.store.verify_system_setup()
        status = "Setup ready" if verification["ok"] else "Setup needs attention"
        update_dialog_status(dialog, status, 100 if verification["ok"] else 50)
        return dialog

    def manage_disaster_recovery(self) -> None:
        update_dialog_status(self.active_dialog, "Choose backup or restore, then select a folder.", 10)
        backup = messagebox.askyesnocancel(
            "Disaster Recovery — MailingListRecoveryFile",
            "Yes: create a complete recovery package.\n"
            "No: restore a recovery package into this project.\n"
            "Cancel: return to Setup.",
            parent=self.active_dialog.window if self.active_dialog else self.master,
        )
        if backup is None:
            return
        parent = self.active_dialog.window if self.active_dialog else self.master
        folder = filedialog.askdirectory(
            parent=parent,
            title="Choose backup destination" if backup else "Choose recovery package or its parent folder",
            mustexist=True,
        )
        if not folder:
            update_dialog_status(self.active_dialog, "Disaster Recovery cancelled.", 0)
            return
        selected = Path(folder)
        package = selected if selected.name == "MailingListRecoveryFile" else selected / "MailingListRecoveryFile"

        if backup:
            update_dialog_status(self.active_dialog, "Creating Disaster Recovery package...", 20)
            try:
                package.mkdir(parents=True, exist_ok=True)
                source_root = self.store.root_dir
                for dirname in ("RecoveryVault", "CSV", "Reports", "Notes", "Mailing_List_Backup", "Backup"):
                    source = source_root / dirname
                    if source.is_dir():
                        shutil.copytree(source, package / dirname, dirs_exist_ok=True)
                workbooks = list(source_root.glob("*.ods"))
                if not workbooks:
                    messagebox.showwarning(
                        "Workbook Not Found",
                        "The recovery package was created, but no .ods workbook was found in the project folder.",
                        parent=parent,
                    )
                for workbook in workbooks:
                    shutil.copy2(workbook, package / workbook.name)
            except OSError as exc:
                messagebox.showerror(
                    "Disaster Backup Failed",
                    f"The recovery package could not be completed:\n{exc}\n\nDestination: {package}",
                    parent=parent,
                )
                return
            update_dialog_status(self.active_dialog, f"Disaster Recovery backup complete: {package}", 100)
            messagebox.showinfo(
                "Disaster Backup Complete",
                f"The recovery package was saved to:\n{package}",
                parent=parent,
            )
            return

        if not package.is_dir():
            update_dialog_status(self.active_dialog, "Recovery package was not found.", 0)
            messagebox.showerror(
                "Recovery Package Not Found",
                f"Could not find a MailingListRecoveryFile folder here:\n{selected}",
                parent=parent,
            )
            return
        if not messagebox.askyesno(
            "Confirm Disaster Restore",
            "Restore project files from this recovery package? Existing files with the same names may be replaced.\n\n"
            f"Source: {package}\n\nWorkbook files will be saved with a _Restored suffix.",
            parent=parent,
        ):
            update_dialog_status(self.active_dialog, "Disaster Recovery restore cancelled.", 0)
            return
        update_dialog_status(self.active_dialog, "Restoring Disaster Recovery package...", 25)
        try:
            destination_root = self.store.root_dir
            for dirname in ("RecoveryVault", "CSV", "Reports", "Notes", "Mailing_List_Backup", "Backup"):
                source = package / dirname
                if source.is_dir():
                    shutil.copytree(source, destination_root / dirname, dirs_exist_ok=True)
            for workbook in package.glob("*.ods"):
                restored_name = f"{workbook.stem}_Restored{workbook.suffix}"
                shutil.copy2(workbook, destination_root / restored_name)
            self.store.sync_sqlite_cache()
        except OSError as exc:
            messagebox.showerror(
                "Disaster Restore Failed",
                f"The recovery package could not be fully restored:\n{exc}",
                parent=parent,
            )
            return
        update_dialog_status(self.active_dialog, "Disaster Recovery restore complete.", 100)
        messagebox.showinfo(
            "Disaster Restore Complete",
            "RecoveryVault, CSV, Reports, Notes, Mailing_List_Backup, Backup, and workbook copies were restored.",
            parent=parent,
        )

    def handle_action(
        self,
        control_id: str,
        target: str,
        values: dict[str, object],
    ) -> None:
        cid = control_id.lower()
        if cid == "btnrunsetup":
            update_dialog_status(self.active_dialog, "Starting full system setup...", 10)
            self.open_full_setup()
        elif cid == "btndisaterrecovery":
            self.manage_disaster_recovery()
        elif cid == "btnverifysystem":
            verification = self.store.verify_system_setup()
            count = verification["mailing_count"]
            status = (
                f"Verified: {count} mailing records, "
                f"{verification['return_count']} return addresses."
            )
            if self.active_dialog is not None:
                self.active_dialog.set_form_values({
                    "lblStatusMsg": status,
                    "pbSetupProgress": 100 if verification["ok"] else 50,
                })
            messagebox.showinfo(
                "System Verification",
                status,
                parent=self.master,
            )
        elif cid == "btnsystempreviewtabs":
            if self.active_dialog is None:
                messagebox.showerror(
                    "Setup Console",
                    "The Setup Console is not available.",
                    parent=self.master,
                )
                return
            update_dialog_status(self.active_dialog, "Opening system data previews...", 25)
            PreviewController(self.active_dialog.window).open()
        elif cid in ("btnclose", "btnclosesetup"):
            if self.active_dialog is not None:
                self.active_dialog.window.destroy()
                self.active_dialog = None
            if (
                self.return_to_controller is not None
                and self.return_to_controller.form is not None
                and self.return_to_controller.form.window.winfo_exists()
            ):
                self.return_to_controller.form.window.deiconify()
                self.return_to_controller.form.window.lift()
            else:
                MailingListController(self.master).open()
        elif cid == "btnexportcsv":
            update_dialog_status(self.active_dialog, "Exporting and merging CSV records...", 25)
            try:
                merged_count, output = self.store.export_and_merge_csv()
            except (OSError, ValueError) as exc:
                update_dialog_status(self.active_dialog, f"CSV export failed: {exc}", 0)
                messagebox.showerror("CSV Export Failed", str(exc), parent=self.master)
                return
            update_dialog_status(self.active_dialog, f"Exported {merged_count} merged record(s).", 100)
            messagebox.showinfo(
                "CSV Export",
                f"Exported {merged_count} merged record(s) to:\n{output}",
                parent=self.master,
            )
        elif cid in ("brnimportcad", "btnimportexternal", "btnimportreturnaddr"):
            update_dialog_status(self.active_dialog, "Importing and validating source data...", 25)
            source = None
            try:
                if cid == "brnimportcad":
                    source = self.store.cad_csv
                    count = self.store.import_cad_csv(source, merge=True)
                elif cid == "btnimportexternal":
                    source = self.store.ext_csv
                    count = self.store.import_cad_csv(source, merge=True)
                else:
                    count = self.store.import_return_address_csv()
            except (OSError, ValueError) as exc:
                update_dialog_status(self.active_dialog, f"Data import failed: {exc}", 0)
                messagebox.showerror("Data Import Failed", str(exc), parent=self.master)
                return
            update_dialog_status(self.active_dialog, f"Imported {count} record(s).", 100)
            messagebox.showinfo(
                "Data Import",
                f"Imported {count} record(s).",
                parent=self.master,
            )
        else:
            messagebox.showinfo(
                "Setup Console",
                f"{control_id} is not yet connected.",
                parent=self.master,
            )


class DialogLauncher:
    """Launcher window to preview any converted LibreOffice dialog."""

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Converted LibreOffice Dialogs")
        self.root.geometry("480x460")
        apply_dialog_theme(self.root)

        header = tk.Label(
            self.root,
            text="Converted LibreOffice Dialogs (Tkinter)",
            bg="#000000",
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
            label_text = f"{info['title']} ({info['control_count']} controls)"
            ttk.Label(row, text=label_text).pack(side="left", expand=True, fill="x")
            ttk.Button(
                row,
                text="Open",
                command=lambda dlg_name=name: self.open_dialog(dlg_name),
            ).pack(side="right")

        footer = tk.Label(
            self.root,
            text="Original LibreOffice Project (c) 2026 Theodore Martinez Jr. | Converted to Python/Tkinter with AI assistance",
            bg=APP_BACKGROUND,
            fg="#334155",
            font=("TkDefaultFont", 8),
            pady=6,
        )
        footer.pack(side="bottom", fill="x")

    def open_dialog(self, name: str) -> None:
        if name == "MailingListForm":
            controller = MailingListController(self.root)
            controller.open()
            return
        if name == "FullSetupWizard":
            SetupController(self.root).open_full_setup()
            return
        if name == "SetupDialogForm":
            SetupController(self.root).open_setup_console()
            return
        if name == "PreviewTabsForm":
            PreviewController(self.root).open()
            return
        if name == "ReturnAddressDialogForm":
            ReturnAddressController(self.root).open()
            return
        if name == "RetentionWarning":
            RetentionVaultWindow(
                self.root,
                MailingDataStore(),
                lambda: None,
            )
            return
        cls = DIALOG_CLASSES[name]
        cls(master=self.root)

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    DialogLauncher().run()


if __name__ == "__main__":
    main()
