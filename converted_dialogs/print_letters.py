"""Search recipients, choose letter bodies, and generate printable letter batches."""

from __future__ import annotations

import csv
from datetime import datetime
import hashlib
from pathlib import Path
import queue
import re
import tkinter as tk
from tkinter import filedialog, ttk
import threading
import webbrowser

from .data_store import MailingDataStore
from .label_output import recipient_label, render_avery5160_html, return_label
from .letter_templates import (
    LANGUAGE_ALIASES,
    LetterJob,
    LetterParts,
    LetterTemplate,
    LetterTemplateLibrary,
    extract_pdf_text,
    render_letter_batch_html,
    split_letter_sections,
)
from .local_translation import translate_from_english
from .ui_theme import apply_dialog_theme, messagebox
from translation_model_catalog import (
    TARGET_LANGUAGES,
    SUPPORTED_TRANSLATION_CODES,
    UNAVAILABLE_TARGETS,
)

TARGET_LANGUAGE_NAMES = {
    code: language_name for language_name, code in TARGET_LANGUAGES
}


class PrintLettersDialog:
    """Dialog for selecting recipients, return address, and letter templates."""

    def __init__(
        self,
        master: tk.Misc,
        store: MailingDataStore,
        single_recipient_index: int | None = None,
        include_matching_labels: bool = False,
    ) -> None:
        self.store = store
        self.single_recipient_index = single_recipient_index
        self.include_matching_labels = include_matching_labels
        self.library = LetterTemplateLibrary(store.root_dir)
        self.mailing_rows = store.load_mailing_list()
        self.return_rows = store.load_return_addresses()
        self.return_display_to_index: dict[str, int] = {}
        self.template_display_to_template: dict[str, LetterTemplate] = {}
        self.target_display_to_code: dict[str, str] = {}
        self.translation_queue: queue.Queue[LetterParts | str] = queue.Queue()
        self.translation_progress: tk.Toplevel | None = None
        self.translation_bar: ttk.Progressbar | None = None
        imported_template_count = 0

        self.window = tk.Toplevel(master)
        apply_dialog_theme(self.window)
        self.window.title(
            "Print Single Letter and Labels"
            if single_recipient_index is not None
            else "Print Batch Letters and Labels"
            if include_matching_labels
            else "Print Letters"
        )
        self.window.geometry("1040x740")
        self.window.minsize(850, 620)
        self.window.transient(master)
        self.window.protocol("WM_DELETE_WINDOW", self.window.destroy)

        try:
            self.library.load_templates()
            imported_template_count = self.library.import_numbered_pdf_templates()
            self.templates = self.library.load_templates()
        except (OSError, ValueError, csv.Error) as exc:
            messagebox.showerror(
                "Letter Templates Unavailable",
                f"The letter-template library could not be loaded:\n{exc}",
                parent=self.window,
            )
            self.window.destroy()
            return

        ttk.Label(
            self.window,
            text=(
                "Search and select recipients, choose an English source letter, a return "
                "address, and one target language for this batch. The local translation "
                "is shown for review before printing."
                + (
                    " A matching Avery 5160 sheet with return and recipient labels will also be saved."
                    if include_matching_labels
                    else ""
                )
            ),
            wraplength=1000,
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
        ttk.Button(search_frame, text="Search", command=self.search_recipients).pack(
            side="left"
        )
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
            text="Search supports names, addresses, cities, ZIP codes, item numbers, ranges, or ALL.",
        ).pack(anchor="w", padx=12, pady=(0, 4))

        recipients_frame = ttk.Frame(self.window)
        recipients_frame.pack(fill="both", expand=True, padx=12)
        recipients_frame.rowconfigure(0, weight=1)
        recipients_frame.columnconfigure(0, weight=1)
        self.recipient_tree = ttk.Treeview(
            recipients_frame,
            columns=("item", "name", "address", "language"),
            show="headings",
            selectmode="extended",
        )
        for column, heading, width in (
            ("item", "Item #", 75),
            ("name", "Recipient", 230),
            ("address", "Address", 480),
            ("language", "Language", 170),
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

        options = ttk.LabelFrame(self.window, text="Letter Setup")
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
        )
        self.return_box.grid(row=0, column=1, sticky="ew", padx=4, pady=6)
        self.return_box["values"] = self._load_return_profiles()

        ttk.Label(options, text="English source letter:").grid(
            row=1, column=0, sticky="w", padx=(8, 4), pady=6
        )
        self.template_var = tk.StringVar()
        self.template_box = ttk.Combobox(
            options,
            textvariable=self.template_var,
            state="readonly",
        )
        self.template_box.grid(row=1, column=1, sticky="ew", padx=4, pady=6)

        ttk.Label(options, text="Translate batch to:").grid(
            row=2, column=0, sticky="w", padx=(8, 4), pady=6
        )
        self.target_var = tk.StringVar()
        self.target_box = ttk.Combobox(
            options,
            textvariable=self.target_var,
            state="readonly",
        )
        self.target_box.grid(row=2, column=1, sticky="ew", padx=4, pady=6)
        target_options = []
        for language_name, code in TARGET_LANGUAGES:
            if code in UNAVAILABLE_TARGETS:
                continue
            display = f"{language_name} ({code.upper()})"
            target_options.append(display)
            self.target_display_to_code[display] = code
        self.target_box["values"] = target_options
        self.target_var.set(next(
            display for display, code in self.target_display_to_code.items()
            if code == "en"
        ))

        ttk.Button(
            options,
            text="Manage / Import Templates",
            command=self.open_template_manager,
        ).grid(row=0, column=2, rowspan=3, padx=8, pady=6)
        ttk.Label(
            options,
            text=(
                "German (DE), Estonian (ET), Croatian (HR), and Maltese (MT) "
                "are not included in this offline model bundle."
            ),
            wraplength=320,
        ).grid(row=3, column=0, columnspan=3, sticky="w", padx=8, pady=(0, 6))

        self.status_var = tk.StringVar(value="Search results are ready.")
        ttk.Label(
            self.window,
            textvariable=self.status_var,
            anchor="w",
            wraplength=1000,
            style="MessageBar.TLabel",
        ).pack(fill="x", padx=12, pady=(0, 8))

        actions = ttk.Frame(self.window)
        actions.pack(fill="x", padx=12, pady=(0, 12))
        self.create_button = ttk.Button(
            actions,
            text="Create Letter Preview",
            command=self.generate,
        )
        self.create_button.pack(side="left")
        ttk.Button(actions, text="Close", command=self.window.destroy).pack(
            side="right"
        )

        self.refresh_template_choices()
        self.search_recipients()
        if single_recipient_index is not None and 0 <= single_recipient_index < len(self.mailing_rows):
            iid = str(single_recipient_index)
            if self.recipient_tree.exists(iid):
                self.recipient_tree.selection_set(iid)
                self.recipient_tree.focus(iid)
                self.recipient_tree.see(iid)
                self.search_var.set(self.mailing_rows[single_recipient_index][0])
                self.status_var.set("The current mailing-list record is selected.")
        if imported_template_count:
            skipped_entries = self.library.pdf_scan_errors[:5]
            skipped_message = (
                "\n\nSkipped PDF sections:\n" + "\n".join(skipped_entries)
                if skipped_entries
                else ""
            )
            messagebox.showinfo(
                "Numbered Letter Templates Imported",
                f"Imported {imported_template_count} numbered letter(s) from the PDF "
                "table of contents into CSV/LetterTemplates.csv. Select a “No. - Title” "
                f"entry, then choose the target language.{skipped_message}",
                parent=self.window,
            )
        self.window.grab_set()

    def _load_return_profiles(self) -> list[str]:
        displays: list[str] = []
        for index, row in enumerate(self.return_rows):
            name = row[1].strip() or row[2].strip() or "Return Address"
            street = " ".join(
                value.strip() for value in (row[4], row[5], row[6]) if value.strip()
            )
            city = " ".join(
                value.strip() for value in (row[7], row[8], row[9]) if value.strip()
            )
            address = f"{street}, {city}" if street and city else street or city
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
        try:
            self.mailing_rows = self.store.load_mailing_list()
            matches = self.store.search_mailing_list(query)
        except (OSError, ValueError, csv.Error) as exc:
            messagebox.showerror(
                "Recipient Search Failed",
                f"The mailing list could not be searched:\n{exc}",
                parent=self.window,
            )
            return
        children = self.recipient_tree.get_children()
        if children:
            self.recipient_tree.delete(*children)
        for index in matches:
            row = self.mailing_rows[index]
            override = row[9].strip() if len(row) > 9 else ""
            language = override or (row[8].strip() if len(row) > 8 else "")
            display_language = language or "EN (default)"
            self.recipient_tree.insert(
                "",
                "end",
                iid=str(index),
                values=(row[0], row[2], self._recipient_address(row), display_language),
            )
        self.status_var.set(f"{len(matches)} recipient(s) match “{query}”.")

    def select_all_results(self) -> None:
        children = self.recipient_tree.get_children()
        if children:
            self.recipient_tree.selection_set(children)

    def refresh_template_choices(self) -> None:
        self.templates = self.library.load_templates()
        current_id = self.template_display_to_template.get(self.template_var.get())
        current_template_id = current_id.template_id if current_id else None
        self.template_display_to_template.clear()
        displays: list[str] = []
        for template in self.templates:
            code = template.language_code or "manual only"
            marker = (
                "PDF"
                if ":letter:" in template.template_id
                else "built-in"
                if template.builtin
                else "saved"
            )
            source_name = Path(template.source_file).name if template.source_file else marker
            display = (
                f"{template.name} [{code}] — {source_name} "
                f"({template.template_id[-6:]})"
            )
            self.template_display_to_template[display] = template
            displays.append(display)
        self.template_box["values"] = displays
        selected = next(
            (
                display
                for display, template in self.template_display_to_template.items()
                if template.template_id == current_template_id
            ),
            next(
                (
                    display
                    for display, template in self.template_display_to_template.items()
                    if ":letter:" in template.template_id
                    and template.language_code.upper() in ("EN", "ENGLISH")
                ),
                next(
                    (
                        display
                        for display, template in self.template_display_to_template.items()
                    if template.language_code.upper() in ("EN", "ENGLISH")
                    ),
                    displays[0] if displays else "",
                ),
            ),
        )
        self.template_var.set(selected)

    def open_template_manager(self) -> None:
        manager = LetterTemplateManagerDialog(self.window, self.library)
        self.window.wait_window(manager.window)
        try:
            self.refresh_template_choices()
        except (OSError, ValueError, csv.Error) as exc:
            messagebox.showerror(
                "Letter Templates Unavailable",
                f"The letter-template library could not be refreshed:\n{exc}",
                parent=self.window,
            )
        self.window.grab_set()

    @staticmethod
    def _translation_template_id(source: LetterTemplate, target_code: str) -> str:
        digest = hashlib.sha256(
            f"{source.template_id}\0{source.salutation}\0{source.body}\0"
            f"{source.complimentary_close}\0{target_code}".encode("utf-8")
        ).hexdigest()
        return f"translation:{digest}"

    def _start_translation(
        self,
        source: LetterTemplate,
        target_code: str,
        selected_indices: list[int],
        return_index: int,
    ) -> None:
        self.create_button.configure(state="disabled")
        self.status_var.set(
            "Translating locally. First use may take longer while the bundled "
            "language model is installed."
        )
        progress = tk.Toplevel(self.window)
        apply_dialog_theme(progress)
        progress.title("Local Translation")
        progress.transient(self.window)
        progress.resizable(False, False)
        progress.protocol("WM_DELETE_WINDOW", lambda: None)
        ttk.Label(
            progress,
            text=(
                f"Translating the salutation, letter body, and closing to "
                f"{TARGET_LANGUAGE_NAMES[target_code]}..."
            ),
            style="MessageBar.TLabel",
        ).pack(padx=18, pady=(16, 8))
        self.translation_bar = ttk.Progressbar(
            progress,
            mode="indeterminate",
            length=300,
        )
        self.translation_bar.pack(padx=18, pady=(0, 16))
        self.translation_bar.start(12)
        self.translation_progress = progress
        progress.grab_set()

        def translate_worker() -> None:
            try:
                def translate_part(text: str) -> str:
                    return (
                        translate_from_english(
                            text,
                            target_code,
                            self.store.root_dir,
                        )
                        if text.strip()
                        else ""
                    )

                self.translation_queue.put(
                    LetterParts(
                        translate_part(source.salutation),
                        translate_part(source.body),
                        translate_part(source.complimentary_close),
                    )
                )
            except Exception as exc:
                self.translation_queue.put(str(exc))

        threading.Thread(target=translate_worker, daemon=True).start()
        self.window.after(
            100,
            lambda: self._poll_translation(
                source,
                target_code,
                selected_indices,
                return_index,
            ),
        )

    def _poll_translation(
        self,
        source: LetterTemplate,
        target_code: str,
        selected_indices: list[int],
        return_index: int,
    ) -> None:
        try:
            result = self.translation_queue.get_nowait()
        except queue.Empty:
            if self.window.winfo_exists():
                self.window.after(
                    100,
                    lambda: self._poll_translation(
                        source,
                        target_code,
                        selected_indices,
                        return_index,
                    ),
                )
            return

        if self.translation_bar is not None:
            self.translation_bar.stop()
        if self.translation_progress is not None:
            self.translation_progress.destroy()
        self.translation_bar = None
        self.translation_progress = None
        self.create_button.configure(state="normal")
        if isinstance(result, str):
            self.status_var.set("Local translation failed.")
            messagebox.showerror(
                "Local Translation Failed",
                f"The selected letter was not translated:\n{result}",
                parent=self.window,
            )
            return
        self._review_translation(
            source,
            target_code,
            result,
            selected_indices,
            return_index,
        )

    def _review_translation(
        self,
        source: LetterTemplate,
        target_code: str,
        translated_parts: LetterParts,
        selected_indices: list[int],
        return_index: int,
    ) -> None:
        if (
            translated_parts.body.strip()
            and translated_parts.body.strip() == source.body.strip()
        ):
            self.status_var.set("Local translation returned the English source unchanged.")
            messagebox.showerror(
                "Translation Unchanged",
                f"The local {TARGET_LANGUAGE_NAMES[target_code]} translation returned "
                "the English source unchanged. No translation was saved or printed. "
                "Please retry; if this happens again, share the English source text "
                "and the selected template name.",
                parent=self.window,
            )
            return
        review = TranslationReviewDialog(
            self.window,
            TARGET_LANGUAGE_NAMES[target_code],
            translated_parts,
        )
        self.window.wait_window(review.window)
        if review.result is None:
            return
        translation_id = self._translation_template_id(source, target_code)
        translated_template_name = (
            f"{source.name} — {TARGET_LANGUAGE_NAMES[target_code]}"
        )
        try:
            translated_template = self.library.save_custom_template(
                translated_template_name,
                target_code.upper(),
                source.source_file,
                review.result.body,
                template_id=translation_id,
                salutation=review.result.salutation,
                complimentary_close=review.result.complimentary_close,
            )
            self.refresh_template_choices()
        except (OSError, ValueError, csv.Error) as exc:
            messagebox.showerror(
                "Translation Save Failed",
                f"The reviewed translation could not be saved to the template library:\n{exc}",
                parent=self.window,
            )
            return
        self._confirm_and_write(
            selected_indices,
            return_index,
            translated_template,
            target_code,
            translated=True,
        )

    def generate(self) -> None:
        selected_indices = [
            int(item) for item in self.recipient_tree.selection()
        ]
        if not selected_indices:
            messagebox.showinfo(
                "Print Letters",
                "Select one or more recipients before creating letters.",
                parent=self.window,
            )
            return
        if self.single_recipient_index is not None and selected_indices != [self.single_recipient_index]:
            messagebox.showinfo(
                "Single Letter and Label",
                "This action prints one letter and its matching labels for the current record. Select that record only.",
                parent=self.window,
            )
            return
        return_index = self.return_display_to_index.get(self.return_var.get())
        if return_index is None:
            messagebox.showerror(
                "Return Address Required",
                "Select a saved return-address profile before creating letters.",
                parent=self.window,
            )
            return
        source = self.template_display_to_template.get(self.template_var.get())
        if source is None:
            messagebox.showerror(
                "Source Letter Required",
                "Select an English source letter. Import a PDF or TXT template if needed.",
                parent=self.window,
            )
            return
        if not source.salutation.strip() or not source.complimentary_close.strip():
            messagebox.showerror(
                "Letter Sections Required",
                "This template is missing a salutation or complimentary close. "
                "Open Manage / Import Templates, review the suggested section split, "
                "and save the missing section before creating letters.",
                parent=self.window,
            )
            return
        target_code = self.target_display_to_code.get(self.target_var.get())
        if target_code is None:
            messagebox.showerror(
                "Target Language Required",
                "Select a supported target language for this batch.",
                parent=self.window,
            )
            return

        source_code = LANGUAGE_ALIASES.get(
            source.language_code.strip().upper(),
            source.language_code.strip().upper(),
        ).lower()
        if not source_code:
            messagebox.showerror(
                "Source Language Required",
                "Set the source letter's language code in Manage / Import Templates. "
                "PDF and TXT imports default to English.",
                parent=self.window,
            )
            return
        if source_code == target_code:
            self._confirm_and_write(
                selected_indices,
                return_index,
                source,
                target_code,
                translated=False,
            )
            return
        if source_code != "en":
            messagebox.showerror(
                "Source Language Mismatch",
                f"The selected source is {source_code.upper()}, but this offline translator "
                "translates from English. Select an English PDF or TXT source, or a "
                "template already written in the target language.",
                parent=self.window,
            )
            return
        if target_code not in SUPPORTED_TRANSLATION_CODES:
            messagebox.showerror(
                "Translation Model Unavailable",
                f"No bundled offline model is available for {TARGET_LANGUAGE_NAMES[target_code]}.",
                parent=self.window,
            )
            return

        translation_id = self._translation_template_id(source, target_code)
        try:
            cached_translation = self.library.find_template(translation_id)
        except (OSError, ValueError, csv.Error) as exc:
            messagebox.showerror(
                "Letter Template Lookup Failed",
                f"Saved translations could not be read:\n{exc}",
                parent=self.window,
            )
            return
        if cached_translation is not None:
            self._review_translation(
                source,
                target_code,
                LetterParts(
                    cached_translation.salutation,
                    cached_translation.body,
                    cached_translation.complimentary_close,
                ),
                selected_indices,
                return_index,
            )
            return
        self._start_translation(
            source,
            target_code,
            selected_indices,
            return_index,
        )

    def _confirm_and_write(
        self,
        selected_indices: list[int],
        return_index: int,
        template: LetterTemplate,
        target_code: str,
        translated: bool,
    ) -> None:
        target_name = TARGET_LANGUAGE_NAMES[target_code]
        translation_note = (
            "This is a local machine translation. Review it carefully before printing."
            if translated
            else "The selected source already uses the target language."
        )
        if not messagebox.askyesno(
            "Confirm Letter Batch",
                f"Create {len(selected_indices)} letter(s) in {target_name} using "
            "the selected return address?\n\n"
                f"Source: {template.name}\n{translation_note}"
                + ("\nA matching Avery 5160 label sheet will also be saved.\n" if self.include_matching_labels else "\n")
                + "\n"
            "The print-ready preview will open in your browser.",
            parent=self.window,
        ):
            return

        try:
            standard_format = self.library.load_standard_letter_format(target_code)
        except (OSError, RuntimeError, ValueError) as exc:
            messagebox.showerror(
                "Standard Letter Format Unavailable",
                f"The standard letter format could not be loaded:\n{exc}",
                parent=self.window,
            )
            return

        profile = self.return_rows[return_index]
        jobs = [
            LetterJob(self.mailing_rows[index], profile, (template,))
            for index in selected_indices
        ]
        try:
            html_text = render_letter_batch_html(
                jobs,
                "Mailing List Letters",
                standard_format,
            )
        except ValueError as exc:
            messagebox.showerror(
                "Letter Preview Failed",
                f"The selected letter body could not be prepared:\n{exc}",
                parent=self.window,
            )
            return
        filename = f"Letters_Batch_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.html"
        output_path: Path = self.store.letters_dir / filename
        try:
            self.store.letters_dir.mkdir(parents=True, exist_ok=True)
            output_path.write_text(html_text, encoding="utf-8")
        except OSError as exc:
            messagebox.showerror(
                "Letter Preview Failed",
                f"The letter preview could not be saved:\n{exc}",
                parent=self.window,
            )
            return

        label_path: Path | None = None
        if self.include_matching_labels:
            try:
                return_block = return_label(self.return_rows[return_index])
                label_blocks = [
                    label
                    for index in selected_indices
                    for label in (
                        return_block,
                        recipient_label(self.mailing_rows[index]),
                    )
                ]
                self.store.labels_dir.mkdir(parents=True, exist_ok=True)
                label_prefix = "Labels_Batch" if len(selected_indices) > 1 else "Single_Label"
                label_path = self.store.labels_dir / (
                    f"{label_prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.html"
                )
                label_path.write_text(
                    render_avery5160_html(label_blocks, "Matching Letter Labels"),
                    encoding="utf-8",
                )
            except (OSError, IndexError) as exc:
                messagebox.showerror(
                    "Matching Label Failed",
                    f"The letter was saved, but its matching label sheet could not be saved:\n{exc}\n\nLetter: {output_path}",
                    parent=self.window,
                )
                return

        try:
            opened = webbrowser.open(output_path.as_uri())
            if label_path is not None:
                webbrowser.open(label_path.as_uri())
        except webbrowser.Error as exc:
            messagebox.showwarning(
                "Letter Preview Saved",
                f"The preview was saved, but the browser could not be opened:\n"
                f"{output_path}\n{exc}",
                parent=self.window,
            )
            return
        if opened:
            messagebox.showinfo(
                "Letters Ready",
                f"Opened the print-ready letter batch:\n{output_path}"
                + (f"\nMatching Avery 5160 labels:\n{label_path}" if label_path else "")
                + "\n\nReview the pages, then use your browser's Print command.",
                parent=self.window,
            )
        else:
            messagebox.showwarning(
                "Letter Preview Saved",
                f"The preview was saved but could not be opened automatically:\n{output_path}",
                parent=self.window,
            )


class TranslationReviewDialog:
    """Let the user review and edit an offline translation before it is saved."""

    def __init__(
        self,
        master: tk.Misc,
        target_language: str,
        translated_parts: LetterParts,
    ) -> None:
        self.result: LetterParts | None = None
        self.window = tk.Toplevel(master)
        apply_dialog_theme(self.window)
        self.window.title(f"Review {target_language} Translation")
        self.window.geometry("900x650")
        self.window.minsize(700, 500)
        self.window.transient(master)
        self.window.protocol("WM_DELETE_WINDOW", self.window.destroy)

        ttk.Label(
            self.window,
            text=(
                f"Review the salutation, letter body, and complimentary close "
                f"translated into {target_language}. Edit any section before saving. "
                "The body is stored separately; the salutation and close are inserted "
                "into the language-specific StandardLetterFormat."
            ),
            wraplength=860,
            justify="left",
        ).pack(fill="x", padx=12, pady=10)
        editor_frame = ttk.Frame(self.window)
        editor_frame.pack(fill="both", expand=True, padx=12)
        editor_frame.columnconfigure(0, weight=1)
        editor_frame.rowconfigure(1, weight=1)

        def add_text_field(
            row: int,
            title: str,
            value: str,
            height: int,
        ) -> tk.Text:
            frame = ttk.LabelFrame(editor_frame, text=title)
            frame.grid(row=row, column=0, sticky="nsew", pady=(0, 6))
            frame.columnconfigure(0, weight=1)
            frame.rowconfigure(0, weight=1)
            text = tk.Text(frame, wrap="word", undo=True, height=height)
            text.grid(row=0, column=0, sticky="nsew")
            scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
            scrollbar.grid(row=0, column=1, sticky="ns")
            text.configure(yscrollcommand=scrollbar.set)
            text.insert("1.0", value)
            return text

        self.salutation_text = add_text_field(
            0,
            "Salutation",
            translated_parts.salutation,
            3,
        )
        self.body_text = add_text_field(
            1,
            "Letter Body",
            translated_parts.body,
            12,
        )
        self.closing_text = add_text_field(
            2,
            "Complimentary Close",
            translated_parts.complimentary_close,
            3,
        )

        actions = ttk.Frame(self.window)
        actions.pack(fill="x", padx=12, pady=12)
        ttk.Button(
            actions,
            text="Save Translation and Continue",
            command=self.save_and_close,
        ).pack(side="left")
        ttk.Button(actions, text="Cancel", command=self.window.destroy).pack(
            side="right"
        )
        self.window.grab_set()

    def save_and_close(self) -> None:
        salutation = self.salutation_text.get("1.0", "end-1c").strip()
        body = self.body_text.get("1.0", "end-1c").strip()
        closing = self.closing_text.get("1.0", "end-1c").strip()
        if not salutation:
            messagebox.showerror(
                "Empty Salutation",
                "The translated salutation cannot be empty.",
                parent=self.window,
            )
            return
        if not body:
            messagebox.showerror(
                "Empty Translation",
                "The translated letter body cannot be empty.",
                parent=self.window,
            )
            return
        if not closing:
            messagebox.showerror(
                "Empty Complimentary Close",
                "The translated complimentary close cannot be empty.",
                parent=self.window,
            )
            return
        self.result = LetterParts(salutation, body, closing)
        self.window.destroy()


class LetterTemplateManagerDialog:
    """Search, import, edit, and save reusable letter bodies."""

    def __init__(self, master: tk.Misc, library: LetterTemplateLibrary) -> None:
        self.library = library
        self.templates: list[LetterTemplate] = []
        self.visible_templates: list[LetterTemplate] = []
        self.current_template: LetterTemplate | None = None
        self.source_file = ""
        self.pdf_scan_errors_shown = False

        self.window = tk.Toplevel(master)
        apply_dialog_theme(self.window)
        self.window.title("Manage Letter Templates")
        self.window.geometry("1000x700")
        self.window.minsize(780, 560)
        self.window.transient(master)
        self.window.protocol("WM_DELETE_WINDOW", self.window.destroy)

        try:
            self.templates = self.library.load_templates()
        except (OSError, ValueError, csv.Error) as exc:
            messagebox.showerror(
                "Template Library Unavailable",
                f"The letter-template library could not be loaded:\n{exc}",
                parent=self.window,
            )
            self.window.destroy()
            return

        body = ttk.Frame(self.window)
        body.pack(fill="both", expand=True, padx=12, pady=12)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(1, weight=1)

        ttk.Label(
            body,
            text=(
                "Search saved templates and PDF letter choices. Numbered entries follow "
                "the PDF table of contents (No. - Letter Title)."
            ),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 4))
        self.search_var = tk.StringVar()
        search_frame = ttk.Frame(body)
        search_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        search_frame.rowconfigure(1, weight=1)
        search_frame.columnconfigure(0, weight=1)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        search_entry.bind("<KeyRelease>", lambda _event: self.refresh_list())
        self.template_list = tk.Listbox(search_frame, exportselection=False)
        self.template_list.grid(row=1, column=0, sticky="nsew")
        self.template_list.bind("<<ListboxSelect>>", self.select_template)
        list_scroll = ttk.Scrollbar(
            search_frame,
            orient="vertical",
            command=self.template_list.yview,
        )
        list_scroll.grid(row=1, column=1, sticky="ns")
        self.template_list.configure(yscrollcommand=list_scroll.set)

        editor = ttk.LabelFrame(body, text="Letter Sections Editor")
        editor.grid(row=1, column=1, sticky="nsew")
        editor.columnconfigure(1, weight=1)
        editor.rowconfigure(4, weight=1)
        ttk.Label(editor, text="Template name:").grid(
            row=0, column=0, sticky="w", padx=6, pady=5
        )
        self.name_var = tk.StringVar()
        ttk.Entry(editor, textvariable=self.name_var).grid(
            row=0, column=1, sticky="ew", padx=6, pady=5
        )
        ttk.Label(editor, text="Language code:").grid(
            row=1, column=0, sticky="w", padx=6, pady=5
        )
        self.language_var = tk.StringVar()
        ttk.Entry(editor, textvariable=self.language_var, width=14).grid(
            row=1, column=1, sticky="w", padx=6, pady=5
        )
        ttk.Label(
            editor,
            text=(
                "Imports suggest the first section as the salutation and the final "
                "section as the close. Review and edit all three sections. The "
                "translation keeps the salutation, body, and close separate. "
                "PDF and TXT imports default to EN."
            ),
            wraplength=600,
        ).grid(row=2, column=0, columnspan=2, sticky="w", padx=6, pady=(0, 5))

        ttk.Label(editor, text="Salutation:").grid(
            row=3, column=0, sticky="nw", padx=6, pady=5
        )
        self.salutation_text = tk.Text(editor, wrap="word", undo=True, height=3)
        self.salutation_text.grid(row=3, column=1, columnspan=2, sticky="ew", padx=6, pady=5)

        ttk.Label(editor, text="Letter body:").grid(
            row=4, column=0, sticky="nw", padx=6, pady=5
        )
        self.body_text = tk.Text(editor, wrap="word", undo=True)
        self.body_text.grid(row=4, column=1, columnspan=2, sticky="nsew", padx=6, pady=5)
        body_scroll = ttk.Scrollbar(
            editor,
            orient="vertical",
            command=self.body_text.yview,
        )
        body_scroll.grid(row=4, column=3, sticky="ns", pady=5)
        self.body_text.configure(yscrollcommand=body_scroll.set)

        ttk.Label(editor, text="Complimentary close:").grid(
            row=5, column=0, sticky="nw", padx=6, pady=5
        )
        self.closing_text = tk.Text(editor, wrap="word", undo=True, height=3)
        self.closing_text.grid(row=5, column=1, columnspan=2, sticky="ew", padx=6, pady=5)

        self.source_var = tk.StringVar(value="Source: built-in or saved template")
        ttk.Label(editor, textvariable=self.source_var, wraplength=650).grid(
            row=6, column=0, columnspan=4, sticky="w", padx=6, pady=5
        )

        actions = ttk.Frame(self.window)
        actions.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(
            actions,
            text="Import PDF or TXT...",
            command=self.import_source,
        ).pack(side="left")
        ttk.Button(
            actions,
            text="Save to Library",
            command=self.save_template,
        ).pack(side="left", padx=6)
        ttk.Button(
            actions,
            text="Export Edited TXT...",
            command=self.export_text,
        ).pack(side="left")
        ttk.Button(actions, text="Close", command=self.window.destroy).pack(
            side="right"
        )
        self.refresh_list()
        self.window.grab_set()

    def refresh_list(self) -> None:
        try:
            self.templates = self.library.search_templates(
                self.search_var.get(),
                include_pdf_sources=True,
            )
        except (OSError, ValueError, csv.Error) as exc:
            messagebox.showerror(
                "Template Search Failed",
                f"The templates could not be searched:\n{exc}",
                parent=self.window,
            )
            return
        if self.library.pdf_scan_errors and not self.pdf_scan_errors_shown:
            messagebox.showwarning(
                "Some PDF Sections Were Skipped",
                "The following PDF sections have no searchable letter text or could not "
                "be read. Scanned sections may need OCR; empty sections need a TXT source:\n\n"
                + "\n".join(self.library.pdf_scan_errors[:10]),
                parent=self.window,
            )
            self.pdf_scan_errors_shown = True
        self.visible_templates = self.templates
        self.template_list.delete(0, "end")
        for template in self.visible_templates:
            language = template.language_code or "manual only"
            marker = (
                "PDF source"
                if ":letter:" in template.template_id
                else "built-in"
                if template.builtin
                else "saved"
            )
            self.template_list.insert(
                "end",
                f"{template.name} [{language}] — {marker}",
            )

    def select_template(self, _event: object | None = None) -> None:
        selection = self.template_list.curselection()
        if not selection:
            return
        template = self.visible_templates[selection[0]]
        self.current_template = template
        self.source_file = template.source_file
        self.name_var.set(template.name)
        self.language_var.set(template.language_code)
        self.salutation_text.delete("1.0", "end")
        self.salutation_text.insert("1.0", template.salutation)
        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", template.body)
        self.closing_text.delete("1.0", "end")
        self.closing_text.insert("1.0", template.complimentary_close)
        self.source_var.set(f"Source: {template.source_file or 'saved template'}")

    def import_source(self) -> None:
        filename = filedialog.askopenfilename(
            parent=self.window,
            title="Select a letter PDF or text file",
            filetypes=(
                ("PDF files", "*.pdf"),
                ("Text files", "*.txt"),
                ("All files", "*"),
            ),
        )
        if not filename:
            return
        path = Path(filename)
        try:
            if path.suffix.casefold() == ".pdf":
                body = extract_pdf_text(path)
            elif path.suffix.casefold() == ".txt":
                body = path.read_text(encoding="utf-8-sig")
            else:
                raise ValueError("Select a PDF or UTF-8 text file.")
        except (OSError, RuntimeError, ValueError) as exc:
            messagebox.showerror(
                "Letter Source Could Not Be Imported",
                str(exc),
                parent=self.window,
            )
            return
        if not body.strip():
            messagebox.showerror(
                "Empty Letter Body",
                "The selected source contains no usable text.",
                parent=self.window,
            )
            return

        parts = split_letter_sections(body)
        self.current_template = None
        self.source_file = path.name
        self.name_var.set(path.stem.replace("_", " ").strip() or "Imported Letter")
        self.language_var.set("EN")
        self.salutation_text.delete("1.0", "end")
        self.salutation_text.insert("1.0", parts.salutation)
        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", parts.body)
        self.closing_text.delete("1.0", "end")
        self.closing_text.insert("1.0", parts.complimentary_close)
        self.source_var.set(
            f"Source: {path.name} (review the suggested section split before saving)"
        )

    def save_template(self) -> None:
        template_id = (
            self.current_template.template_id
            if self.current_template is not None
            and not self.current_template.builtin
            else None
        )
        body = self.body_text.get("1.0", "end-1c")
        salutation = self.salutation_text.get("1.0", "end-1c")
        closing = self.closing_text.get("1.0", "end-1c")
        try:
            saved = self.library.save_custom_template(
                self.name_var.get(),
                self.language_var.get(),
                self.source_file,
                body,
                template_id,
                salutation=salutation,
                complimentary_close=closing,
            )
        except (OSError, ValueError, csv.Error) as exc:
            messagebox.showerror(
                "Template Save Failed",
                f"The letter template was not saved:\n{exc}",
                parent=self.window,
            )
            return
        self.current_template = saved
        self.source_file = saved.source_file
        self.refresh_list()
        self.source_var.set(
            f"Saved in CSV/LetterTemplates.csv from {saved.source_file or 'edited text'}"
        )
        messagebox.showinfo(
            "Template Saved",
            f"Saved “{saved.name}” for language code “{saved.language_code or 'manual only'}”. "
            "It is now available in the Print Letters dialog.",
            parent=self.window,
        )

    def export_text(self) -> None:
        body = self.body_text.get("1.0", "end-1c")
        if not body.strip():
            messagebox.showinfo(
                "Export Letter Text",
                "There is no letter body to export.",
                parent=self.window,
            )
            return
        safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", self.name_var.get().strip())
        filename = filedialog.asksaveasfilename(
            parent=self.window,
            title="Save edited letter body as text",
            initialdir=self.library.translations_dir,
            initialfile=f"{safe_name or 'Letter'}.txt",
            defaultextension=".txt",
            filetypes=(("Text files", "*.txt"),),
        )
        if not filename:
            return
        try:
            Path(filename).write_text(body, encoding="utf-8")
        except OSError as exc:
            messagebox.showerror(
                "Text Export Failed",
                f"The edited letter body could not be saved:\n{exc}",
                parent=self.window,
            )
            return
        messagebox.showinfo(
            "Text Exported",
            f"Saved the edited letter body to:\n{filename}",
            parent=self.window,
        )
