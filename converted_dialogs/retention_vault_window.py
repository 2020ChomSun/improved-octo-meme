"""Selectable Tkinter view for deleted mailing-list records."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from .data_store import MailingDataStore
from .ui_theme import apply_dialog_theme, messagebox


class RetentionVaultWindow:
    """Display, restore, extend, and purge records held in DeletedRecords.csv."""

    def __init__(
        self,
        master: tk.Misc,
        store: MailingDataStore,
        on_records_changed: Callable[[], None],
    ) -> None:
        self.store = store
        self.on_records_changed = on_records_changed
        self.window = tk.Toplevel(master)
        apply_dialog_theme(self.window)
        self.window.title("Retention Vault")
        self.window.geometry("900x500")
        self.window.minsize(720, 360)
        self.window.transient(master)
        self.window.protocol("WM_DELETE_WINDOW", self.close)

        ttk.Label(
            self.window,
            text="Deleted Mailing List Records — 30-day retention; eligible records may be extended 10 days",
            font=("TkDefaultFont", 11, "bold"),
            style="Title.TLabel",
        ).pack(fill="x", padx=12, pady=(12, 8))

        table_frame = ttk.Frame(self.window)
        table_frame.pack(fill="both", expand=True, padx=12)
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)
        columns = ("item", "name", "address", "deleted", "remaining", "status")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="extended",
        )
        headings = {
            "item": ("Item #", 65),
            "name": ("First and Last Name", 180),
            "address": ("Address", 300),
            "deleted": ("Date Deleted", 100),
            "remaining": ("Days Remaining", 100),
            "status": ("Retention Status", 150),
        }
        for column, (heading, width) in headings.items():
            self.tree.heading(column, text=heading)
            self.tree.column(column, width=width, minwidth=65, stretch=True)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.update_button_states)

        self.status_var = tk.StringVar()
        ttk.Label(
            self.window,
            textvariable=self.status_var,
            wraplength=860,
            justify="left",
            style="MessageBar.TLabel",
        ).pack(fill="x", padx=12, pady=8)

        buttons = ttk.Frame(self.window)
        buttons.pack(fill="x", padx=12, pady=(0, 12))
        self.restore_selected_button = ttk.Button(
            buttons,
            text="Restore Selected",
            command=lambda: self.restore(all_records=False),
        )
        self.restore_selected_button.pack(side="left")
        ttk.Button(
            buttons,
            text="Restore All",
            command=lambda: self.restore(all_records=True),
        ).pack(side="left", padx=(6, 0))
        self.extend_button = ttk.Button(
            buttons,
            text="Extend Selected 10 Days",
            command=self.extend_selected,
        )
        self.extend_button.pack(side="left", padx=(6, 0))
        self.purge_button = ttk.Button(
            buttons,
            text="Purge Selected Record(s)",
            command=self.purge_selected,
        )
        self.purge_button.pack(side="left", padx=(6, 0))
        ttk.Button(buttons, text="Close", command=self.close).pack(side="right")

        self.refresh()
        self.update_button_states()
        self.window.grab_set()

    def refresh(self) -> None:
        stats = self.store.get_retention_stats()
        rows = stats["rows"]
        children = self.tree.get_children()
        if children:
            self.tree.delete(*children)
        for index, row in enumerate(rows):
            address = " ".join(
                value for value in (row[3], row[4]) if value.strip()
            )
            locality = ", ".join(value for value in (row[5], row[6]) if value.strip())
            postal = row[7].strip()
            if locality and postal:
                locality = f"{locality} {postal}"
            elif postal:
                locality = postal
            if locality:
                address = f"{address}, {locality}" if address else locality
            self.tree.insert(
                "",
                "end",
                iid=str(index),
                values=(row[0], row[2], address, row[19], row[20], row[21]),
            )

        date_counts = stats["retention_dates"]
        date_summary = "; ".join(
            f"{retention_date}: {date_counts[retention_date]}"
            for retention_date in sorted(date_counts)[:4]
        )
        summary = (
            f"{stats['due_count']} record(s) due for deletion; "
            f"{stats['due_within_ten_days']} record(s) due within the next 10 days."
        )
        if date_summary:
            summary += f" Retention dates (date: count): {date_summary}."
        if not rows:
            summary = "The Retention Vault is empty."
        self.status_var.set(summary)
        self.update_button_states()

    def update_button_states(self, _event: tk.Event | None = None) -> None:
        selected = self.tree.selection()
        self.restore_selected_button.configure(
            state="normal" if selected else "disabled"
        )
        self.purge_button.configure(state="normal" if selected else "disabled")
        extendable = any(
            self.tree.set(item, "status") == "Due for Deletion"
            for item in selected
        )
        self.extend_button.configure(state="normal" if extendable else "disabled")

    def selected_indices(self) -> list[int]:
        return [int(item) for item in self.tree.selection()]

    def restore(self, all_records: bool) -> None:
        rows = self.store.load_deleted_records()
        indices = list(range(len(rows))) if all_records else self.selected_indices()
        if not indices:
            messagebox.showinfo(
                "Retention Vault",
                "Select one or more records to restore.",
                parent=self.window,
            )
            return
        count = len(indices)
        if not messagebox.askyesno(
            "Confirm Restore",
            f"Restore {'all' if all_records else str(count)} selected record(s) to the Mailing List?",
            parent=self.window,
        ):
            return
        try:
            restored = self.store.restore_from_vault(indices)
        except OSError as exc:
            messagebox.showerror(
                "Restore Failed",
                f"The selected record(s) could not be restored:\n{exc}",
                parent=self.window,
            )
            return
        self.refresh()
        self.on_records_changed()
        messagebox.showinfo(
            "Retention Vault",
            f"Restored {restored} record(s) to the Mailing List.",
            parent=self.window,
        )

    def extend_selected(self) -> None:
        indices = self.selected_indices()
        if not indices:
            return
        if not messagebox.askyesno(
            "Extend Retention",
            "Extend the selected due record(s) for 10 more days?",
            parent=self.window,
        ):
            return
        try:
            extended = self.store.extend_vault_retention(indices, 10)
        except OSError as exc:
            messagebox.showerror(
                "Retention Extension Failed",
                f"The selected record(s) could not be extended:\n{exc}",
                parent=self.window,
            )
            return
        self.refresh()
        self.on_records_changed()
        messagebox.showinfo(
            "Retention Vault",
            f"Extended {extended} record(s) for 10 more days.",
            parent=self.window,
        )

    def purge_selected(self) -> None:
        indices = self.selected_indices()
        if not indices:
            return
        if not messagebox.askyesno(
            "Confirm Permanent Deletion",
            f"Permanently delete {len(indices)} selected record(s) from the Retention Vault?",
            parent=self.window,
        ):
            return
        try:
            purged = self.store.purge_from_vault(indices)
        except OSError as exc:
            messagebox.showerror(
                "Purge Failed",
                f"The selected record(s) could not be purged:\n{exc}",
                parent=self.window,
            )
            return
        self.refresh()
        self.on_records_changed()
        messagebox.showinfo(
            "Retention Vault",
            f"Permanently deleted {purged} record(s).",
            parent=self.window,
        )

    def close(self) -> None:
        try:
            purged = self.store.purge_expired_records()
        except OSError as exc:
            messagebox.showerror(
                "Automatic Retention Purge Failed",
                f"Expired records could not be automatically deleted:\n{exc}",
                parent=self.window,
            )
            return
        if purged:
            messagebox.showinfo(
                "Automatic Retention Purge",
                f"Permanently deleted {purged} record(s) whose retention period ended.",
                parent=self.window,
            )
        self.on_records_changed()
        self.window.destroy()
