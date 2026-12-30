"""Recipient search and Avery 5160 label-sheet generation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk
import webbrowser

from .data_store import MailingDataStore
from .label_output import recipient_label, render_avery5160_html, return_label
from .ui_theme import apply_dialog_theme, messagebox


RECIPIENT_LABELS = "Recipient labels"
RETURN_LABELS = "Return address labels"
PAIRED_LABELS = "Recipient + return labels"


@dataclass
class LabelAssignment:
    recipient_indices: tuple[int, ...]
    return_index: int | None
    mode: str


class PrintLabelsDialog:
    """Collect recipient groups and return-address assignments for label printing."""

    def __init__(self, master: tk.Misc, store: MailingDataStore) -> None:
        self.store = store
        self.mailing_rows = store.load_mailing_list()
        self.return_rows = store.load_return_addresses()
        self.assignments: list[LabelAssignment] = []
        self.return_display_to_index: dict[str, int] = {}

        self.window = tk.Toplevel(master)
        apply_dialog_theme(self.window)
        self.window.title("Print Address Labels")
        self.window.geometry("980x720")
        self.window.minsize(800, 600)
        self.window.transient(master)
        self.window.protocol("WM_DELETE_WINDOW", self.window.destroy)

        ttk.Label(
            self.window,
            text=(
                "Search and select recipients, then assign each group a return address "
                "and label type. A return label is printed once per recipient."
            ),
            wraplength=940,
            justify="left",
            font=("TkDefaultFont", 10, "bold"),
        ).pack(fill="x", padx=12, pady=(12, 8))

        search_frame = ttk.Frame(self.window)
        search_frame.pack(fill="x", padx=12, pady=(0, 6))
        ttk.Label(search_frame, text="Recipient search:").pack(side="left")
        self.search_var = tk.StringVar(value="ALL")
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side="left", fill="x", expand=True, padx=6)
        search_entry.bind("<Return>", lambda _event: self.search_recipients())
        ttk.Button(
            search_frame,
            text="Search",
            command=self.search_recipients,
        ).pack(side="left")
        ttk.Button(
            search_frame,
            text="Select All Results",
            command=self.select_all_results,
        ).pack(side="left", padx=(6, 0))
        ttk.Button(
            search_frame,
            text="Clear Selection",
            command=lambda: self.recipient_tree.selection_remove(
                self.recipient_tree.selection()
            ),
        ).pack(side="left", padx=(6, 0))

        ttk.Label(
            self.window,
            text="Search supports name, street, city, ZIP, item number, ranges, or ALL.",
        ).pack(anchor="w", padx=12, pady=(0, 4))

        recipients_frame = ttk.Frame(self.window)
        recipients_frame.pack(fill="both", expand=True, padx=12)
        recipients_frame.rowconfigure(0, weight=1)
        recipients_frame.columnconfigure(0, weight=1)
        self.recipient_tree = ttk.Treeview(
            recipients_frame,
            columns=("item", "name", "address"),
            show="headings",
            selectmode="extended",
        )
        for column, heading, width in (
            ("item", "Item #", 75),
            ("name", "Recipient", 230),
            ("address", "Address", 560),
        ):
            self.recipient_tree.heading(column, text=heading)
            self.recipient_tree.column(column, width=width, minwidth=70, stretch=True)
        self.recipient_tree.grid(row=0, column=0, sticky="nsew")
        recipient_scroll = ttk.Scrollbar(
            recipients_frame,
            orient="vertical",
            command=self.recipient_tree.yview,
        )
        recipient_scroll.grid(row=0, column=1, sticky="ns")
        self.recipient_tree.configure(yscrollcommand=recipient_scroll.set)

        options = ttk.LabelFrame(self.window, text="Label Assignment")
        options.pack(fill="x", padx=12, pady=8)
        options.columnconfigure(1, weight=1)
        ttk.Label(options, text="Return address:").grid(
            row=0, column=0, sticky="w", padx=(8, 4), pady=6
        )
        self.return_var = tk.StringVar()
        self.return_box = ttk.Combobox(
            options,
            textvariable=self.return_var,
            state="readonly",
            width=70,
        )
        self.return_box.grid(row=0, column=1, sticky="ew", padx=4, pady=6)
        self.return_box["values"] = self._load_return_profiles()

        ttk.Label(options, text="Label type:").grid(
            row=1, column=0, sticky="w", padx=(8, 4), pady=6
        )
        self.mode_var = tk.StringVar(value=PAIRED_LABELS)
        ttk.Combobox(
            options,
            textvariable=self.mode_var,
            state="readonly",
            values=(RECIPIENT_LABELS, RETURN_LABELS, PAIRED_LABELS),
        ).grid(row=1, column=1, sticky="w", padx=4, pady=6)
        ttk.Button(
            options,
            text="Add Selected Recipients as Group",
            command=self.add_group,
        ).grid(row=0, column=2, rowspan=2, padx=8, pady=6)

        groups_frame = ttk.LabelFrame(self.window, text="Print Groups")
        groups_frame.pack(fill="x", padx=12, pady=(0, 8))
        groups_frame.columnconfigure(0, weight=1)
        self.group_tree = ttk.Treeview(
            groups_frame,
            columns=("group", "recipients", "return", "mode"),
            show="headings",
            selectmode="extended",
            height=4,
        )
        for column, heading, width in (
            ("group", "Group", 70),
            ("recipients", "Recipients", 100),
            ("return", "Return Address", 420),
            ("mode", "Labels", 260),
        ):
            self.group_tree.heading(column, text=heading)
            self.group_tree.column(column, width=width, minwidth=70, stretch=True)
        self.group_tree.grid(row=0, column=0, sticky="ew", padx=6, pady=6)
        ttk.Button(
            groups_frame,
            text="Remove Selected Group",
            command=self.remove_group,
        ).grid(row=0, column=1, padx=6, pady=6)

        self.status_var = tk.StringVar(value="Search results are ready.")
        ttk.Label(
            self.window,
            textvariable=self.status_var,
            anchor="w",
            wraplength=940,
            style="MessageBar.TLabel",
        ).pack(fill="x", padx=12, pady=(0, 8))

        actions = ttk.Frame(self.window)
        actions.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(
            actions,
            text="Generate Label Sheet",
            command=self.generate,
        ).pack(side="left")
        ttk.Button(actions, text="Close", command=self.window.destroy).pack(
            side="right"
        )

        self.search_recipients()
        self.window.grab_set()

    def _load_return_profiles(self) -> list[str]:
        displays: list[str] = []
        for index, row in enumerate(self.return_rows):
            name = row[1].strip() or row[2].strip() or "Return Address"
            address = " ".join(
                value.strip() for value in (row[4], row[5], row[6]) if value.strip()
            )
            city = " ".join(
                value.strip() for value in (row[7], row[8], row[9]) if value.strip()
            )
            if city:
                address = f"{address}, {city}" if address else city
            display = f"#{row[0]} — {name}"
            if address:
                display += f" — {address}"
            displays.append(display)
            self.return_display_to_index[display] = index
        if displays:
            self.return_var.set(displays[0])
        return displays

    @staticmethod
    def _recipient_address(row: list[str]) -> str:
        street = " ".join(value.strip() for value in (row[3], row[4]) if value.strip())
        city = " ".join(value.strip() for value in (row[5], row[6], row[7]) if value.strip())
        return f"{street}, {city}" if street and city else street or city

    def search_recipients(self) -> None:
        query = self.search_var.get().strip()
        if not query:
            messagebox.showinfo(
                "Recipient Search",
                "Enter a search term or ALL to list every recipient.",
                parent=self.window,
            )
            return
        self.mailing_rows = self.store.load_mailing_list()
        matches = self.store.search_mailing_list(query)
        children = self.recipient_tree.get_children()
        if children:
            self.recipient_tree.delete(*children)
        for index in matches:
            row = self.mailing_rows[index]
            self.recipient_tree.insert(
                "",
                "end",
                iid=str(index),
                values=(row[0], row[2], self._recipient_address(row)),
            )
        self.status_var.set(f"{len(matches)} recipient(s) match “{query}”.")

    def select_all_results(self) -> None:
        children = self.recipient_tree.get_children()
        if children:
            self.recipient_tree.selection_set(children)

    def add_group(self) -> None:
        indices = tuple(int(item) for item in self.recipient_tree.selection())
        if not indices:
            messagebox.showinfo(
                "Print Groups",
                "Select one or more recipients before adding a group.",
                parent=self.window,
            )
            return

        mode = self.mode_var.get()
        return_index = None
        if mode != RECIPIENT_LABELS:
            return_index = self.return_display_to_index.get(self.return_var.get())
            if return_index is None:
                messagebox.showerror(
                    "Return Address Required",
                    "Select a saved return-address profile for this label group.",
                    parent=self.window,
                )
                return

        assigned = {
            index
            for group in self.assignments
            for index in group.recipient_indices
        }
        if assigned.intersection(indices):
            messagebox.showerror(
                "Recipient Already Assigned",
                "A recipient can only belong to one print group. Remove the earlier group before reassigning that recipient.",
                parent=self.window,
            )
            return

        self.assignments.append(LabelAssignment(indices, return_index, mode))
        self._refresh_groups()
        self.recipient_tree.selection_remove(self.recipient_tree.selection())
        self.status_var.set(
            f"Added group {len(self.assignments)} with {len(indices)} recipient(s)."
        )

    def _refresh_groups(self) -> None:
        children = self.group_tree.get_children()
        if children:
            self.group_tree.delete(*children)
        for index, group in enumerate(self.assignments):
            if group.return_index is None:
                return_name = "Not selected"
            else:
                return_name = self.return_box["values"][group.return_index]
            self.group_tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    f"Group {index + 1}",
                    len(group.recipient_indices),
                    return_name,
                    group.mode,
                ),
            )

    def remove_group(self) -> None:
        indices = sorted(
            (int(item) for item in self.group_tree.selection()),
            reverse=True,
        )
        for index in indices:
            del self.assignments[index]
        self._refresh_groups()

    def generate(self) -> None:
        if not self.assignments:
            messagebox.showinfo(
                "Print Labels",
                "Add at least one recipient group before generating labels.",
                parent=self.window,
            )
            return

        labels: list[list[str]] = []
        recipient_count = 0
        return_count = 0
        for group in self.assignments:
            recipient_count += len(group.recipient_indices)
            for index in group.recipient_indices:
                if group.mode in (RETURN_LABELS, PAIRED_LABELS):
                    if group.return_index is None:
                        messagebox.showerror(
                            "Return Address Required",
                            "A print group is missing its return-address profile.",
                            parent=self.window,
                        )
                        return
                    return_block = return_label(self.return_rows[group.return_index])
                    if not return_block:
                        messagebox.showerror(
                            "Return Address Incomplete",
                            "A selected return-address profile has no printable address information.",
                            parent=self.window,
                        )
                        return
                    labels.append(return_block)
                    return_count += 1
                if group.mode in (RECIPIENT_LABELS, PAIRED_LABELS):
                    labels.append(recipient_label(self.mailing_rows[index]))

        if not labels:
            messagebox.showerror(
                "Print Labels",
                "The selected groups did not produce any labels.",
                parent=self.window,
            )
            return
        if not messagebox.askyesno(
            "Confirm Label Sheet",
            f"Generate {len(labels)} Avery 5160 label(s) for {recipient_count} recipient(s)?\n"
            f"Return-address labels: {return_count}\n"
            "The print-ready sheet will open in your browser.",
            parent=self.window,
        ):
            return

        title = "Mailing Labels"
        html_text = render_avery5160_html(labels, title)
        filename = f"Labels_Batch_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.html"
        output_path: Path = self.store.labels_dir / filename
        try:
            self.store.labels_dir.mkdir(parents=True, exist_ok=True)
            output_path.write_text(html_text, encoding="utf-8")
        except OSError as exc:
            messagebox.showerror(
                "Label Sheet Failed",
                f"The label sheet could not be saved:\n{exc}",
                parent=self.window,
            )
            return

        try:
            opened = webbrowser.open(output_path.as_uri())
        except webbrowser.Error as exc:
            messagebox.showwarning(
                "Label Sheet Saved",
                f"The print-ready sheet was saved, but the browser could not be opened:\n{output_path}\n{exc}",
                parent=self.window,
            )
            return
        if opened:
            messagebox.showinfo(
                "Label Sheet Ready",
                f"Opened the print-ready Avery 5160 sheet:\n{output_path}\n\n"
                "Review the preview, then use your browser's Print command.",
                parent=self.window,
            )
        else:
            messagebox.showwarning(
                "Label Sheet Saved",
                f"The print-ready sheet was saved but could not be opened automatically:\n{output_path}",
                parent=self.window,
            )
