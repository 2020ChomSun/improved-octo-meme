"""Letter-template storage, language resolution, PDF text extraction, and HTML output."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
import hashlib
import html
import os
from pathlib import Path
import re
import tempfile
import uuid


LEGACY_TEMPLATE_HEADERS = [
    "Template ID",
    "Template Name",
    "Language Code",
    "Source File",
    "Updated At",
    "Body",
]
TEMPLATE_HEADERS = [
    *LEGACY_TEMPLATE_HEADERS,
    "Salutation",
    "Complimentary Close",
]
STANDARD_FORMAT_FIELDS = (
    "sender_address",
    "recipient_address",
    "salutation",
    "letter_body",
    "complimentary_close",
)

BUILTIN_TEMPLATES = (
    ("English", "EN", "English_Letter.txt"),
    ("Spanish", "ES", "Spanish_Letter.txt"),
    ("German", "DE", "German_Letter.txt"),
    ("Korean", "KR", "Korean_Letter.txt"),
)

LANGUAGE_ALIASES = {
    "E": "EN",
    "EN": "EN",
    "ENG": "EN",
    "ENGLISH": "EN",
    "EN-GB": "EN",
    "EN-US": "EN",
    "ES": "ES",
    "SPA": "ES",
    "SPANISH": "ES",
    "SPAIN": "ES",
    "MEXICO": "ES",
    "GUATEMALA": "ES",
    "COLOMBIA": "ES",
    "ARGENTINA": "ES",
    "ES-ES": "ES",
    "ES-MX": "ES",
    "DE": "DE",
    "GER": "DE",
    "GERMAN": "DE",
    "GERMANY": "DE",
    "AUSTRIA": "DE",
    "SWITZERLAND": "DE",
    "DE-DE": "DE",
    "KO": "KR",
    "KOR": "KR",
    "KR": "KR",
    "KOREAN": "KR",
    "KOREA": "KR",
    "SOUTH KOREA": "KR",
    "KO-KR": "KR",
}


@dataclass(frozen=True)
class LetterParts:
    salutation: str
    body: str
    complimentary_close: str


@dataclass(frozen=True)
class LetterTemplate:
    template_id: str
    name: str
    language_code: str
    source_file: str
    body: str
    builtin: bool = False
    salutation: str = ""
    complimentary_close: str = ""


@dataclass(frozen=True)
class LetterJob:
    recipient: list[str]
    return_profile: list[str]
    templates: tuple[LetterTemplate, ...]
    fallback_codes: tuple[str, ...] = ()


def normalize_language_codes(raw: str) -> list[str]:
    """Normalize one or more language names/codes from a mailing-list field."""
    codes: list[str] = []
    for token in re.split(r"[,/;]", raw.strip()):
        value = token.strip().upper()
        if not value:
            continue
        code = LANGUAGE_ALIASES.get(value, value)
        if code not in codes:
            codes.append(code)
    return codes or ["EN"]


def language_codes_for_recipient(row: list[str]) -> list[str]:
    """Resolve language override, then language code, then English."""
    override = row[9].strip() if len(row) > 9 else ""
    language = row[8].strip() if len(row) > 8 else ""
    return normalize_language_codes(override or language)


def _write_template_records(
    csv_path: Path,
    records: list[dict[str, str]],
) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            newline="",
            dir=csv_path.parent,
            prefix=f"{csv_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            temp_path = Path(file.name)
            writer = csv.DictWriter(file, fieldnames=TEMPLATE_HEADERS)
            writer.writeheader()
            writer.writerows(records)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_path, csv_path)
    except BaseException:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
        raise


def _write_text_atomically(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f"{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            temp_path = Path(file.name)
            file.write(content)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_path, path)
    except BaseException:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
        raise


def split_letter_sections(text: str) -> LetterParts:
    """Suggest the first paragraph as the salutation and the final section as close."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    paragraphs = [
        paragraph.strip()
        for paragraph in re.split(r"\n[ \t]*\n+", normalized)
        if paragraph.strip()
    ]
    if len(paragraphs) < 3:
        return LetterParts("", normalized, "")

    closing_start = len(paragraphs) - 1
    if re.search(
        r"\b(sincerely|yours|regards|respectfully|faithfully|cordially|"
        r"best wishes|in service|thank you|atentamente|sinceramente|"
        r"cordialmente|saludos|sincèrement|cordialement|"
        r"mit freundlichen grüßen|atenciosamente|"
        r"cordiali saluti|감사합니다)\b",
        paragraphs[-2],
        flags=re.IGNORECASE,
    ):
        closing_start -= 1

    body_paragraphs = paragraphs[1:closing_start]
    if not body_paragraphs:
        return LetterParts("", normalized, "")
    return LetterParts(
        paragraphs[0],
        "\n\n".join(body_paragraphs),
        "\n\n".join(paragraphs[closing_start:]),
    )


def _read_template_records(csv_path: Path) -> list[dict[str, str]]:
    if not csv_path.exists():
        return []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames not in (LEGACY_TEMPLATE_HEADERS, TEMPLATE_HEADERS):
            raise ValueError(
                f"{csv_path} has an unexpected header. "
                "Move or correct the file before loading letter templates."
            )
        legacy_format = reader.fieldnames == LEGACY_TEMPLATE_HEADERS
        records: list[dict[str, str]] = []
        seen_ids: set[str] = set()
        for line_number, record in enumerate(reader, start=2):
            normalized = {
                header: record.get(header) or ""
                for header in TEMPLATE_HEADERS
            }
            template_id = normalized["Template ID"].strip()
            name = normalized["Template Name"].strip()
            if not template_id or not name or template_id in seen_ids:
                raise ValueError(
                    f"Invalid or duplicate template entry in {csv_path} "
                    f"on line {line_number}."
                )
            seen_ids.add(template_id)
            if legacy_format:
                parts = split_letter_sections(normalized["Body"])
                normalized["Body"] = parts.body
                normalized["Salutation"] = parts.salutation
                normalized["Complimentary Close"] = parts.complimentary_close
            records.append(normalized)

    if legacy_format:
        _write_template_records(csv_path, records)
    return records


def _validate_standard_format(content: str, path: Path) -> None:
    missing = [
        field for field in STANDARD_FORMAT_FIELDS if f"{{{field}}}" not in content
    ]
    if missing:
        raise ValueError(
            f"{path} is missing required placeholders: "
            + ", ".join(f"{{{field}}}" for field in missing)
        )


class LetterTemplateLibrary:
    """Load built-in text files and persist user templates in a CSV catalog."""

    def __init__(self, root_dir: Path) -> None:
        self.root_dir = Path(root_dir)
        self.translations_dir = self.root_dir / "Translations"
        self.csv_path = self.root_dir / "CSV" / "LetterTemplates.csv"
        self._pdf_templates: list[LetterTemplate] | None = None
        self.pdf_scan_errors: list[str] = []

    def load_standard_letter_format(self, language_code: str = "en") -> str:
        """Load or create the target language's standard letter layout."""
        code = language_code.strip().lower()
        source_path = self.translations_dir / "StandardLetterFormat.txt"
        source_format = source_path.read_text(encoding="utf-8-sig")
        if not source_format.strip():
            raise ValueError(f"The standard letter format is empty: {source_path}")
        _validate_standard_format(source_format, source_path)
        if code == "en":
            return source_format

        localized_path = self.translations_dir / f"StandardLetterFormat_{code}.txt"
        if localized_path.is_file():
            content = localized_path.read_text(encoding="utf-8-sig")
            _validate_standard_format(content, localized_path)
            return content

        protected_format = source_format
        replacements: list[tuple[str, str]] = []
        for index, field in enumerate(STANDARD_FORMAT_FIELDS):
            placeholder = f"{{{field}}}"
            marker = f"MLMSFORMATFIELD{index}TOKEN"
            protected_format = protected_format.replace(placeholder, marker)
            replacements.append((marker, placeholder))
        from .local_translation import translate_from_english

        translated = translate_from_english(
            protected_format,
            code,
            self.root_dir,
        )
        for marker, placeholder in replacements:
            if marker not in translated:
                raise ValueError(
                    "The standard format translation changed a protected field "
                    f"marker ({marker}). The localized format was not saved."
                )
            translated = translated.replace(marker, placeholder)
        _validate_standard_format(translated, localized_path)
        _write_text_atomically(localized_path, translated)
        return translated

    def load_templates(self) -> list[LetterTemplate]:
        templates: list[LetterTemplate] = []
        for name, language_code, filename in BUILTIN_TEMPLATES:
            path = self.translations_dir / filename
            if path.is_file():
                body = path.read_text(encoding="utf-8-sig")
                if body.strip():
                    parts = split_letter_sections(body)
                    templates.append(
                        LetterTemplate(
                            f"builtin:{language_code.lower()}",
                            name,
                            language_code,
                            filename,
                            parts.body,
                            True,
                            parts.salutation,
                            parts.complimentary_close,
                        )
                    )

        seen_ids: set[str] = set()
        for line_number, record in enumerate(
            _read_template_records(self.csv_path),
            start=2,
        ):
            template_id = (record.get("Template ID") or "").strip()
            name = (record.get("Template Name") or "").strip()
            if not template_id or not name or template_id in seen_ids:
                raise ValueError(
                    f"Invalid or duplicate template entry in "
                    f"{self.csv_path} on line {line_number}."
                )
            seen_ids.add(template_id)
            templates.append(
                LetterTemplate(
                    template_id,
                    name,
                    (record.get("Language Code") or "").strip().upper(),
                    (record.get("Source File") or "").strip(),
                    record.get("Body") or "",
                    False,
                    record.get("Salutation") or "",
                    record.get("Complimentary Close") or "",
                )
            )
        return templates

    def save_custom_template(
        self,
        name: str,
        language_code: str,
        source_file: str,
        body: str,
        template_id: str | None = None,
        salutation: str = "",
        complimentary_close: str = "",
    ) -> LetterTemplate:
        clean_name = name.strip()
        clean_body = body.strip()
        clean_code = language_code.strip().upper()
        clean_salutation = salutation.strip()
        clean_closing = complimentary_close.strip()
        if not clean_name:
            raise ValueError("Enter a name for the letter template.")
        if not clean_body:
            raise ValueError("The letter body cannot be empty.")
        if not clean_salutation:
            raise ValueError("The letter salutation cannot be empty.")
        if not clean_closing:
            raise ValueError("The complimentary close cannot be empty.")

        existing = _read_template_records(self.csv_path)

        selected_id = template_id or f"custom:{uuid.uuid4().hex}"
        updated_at = datetime.now().isoformat(timespec="seconds")
        new_record = {
            "Template ID": selected_id,
            "Template Name": clean_name,
            "Language Code": clean_code,
            "Source File": Path(source_file).name if source_file else "",
            "Updated At": updated_at,
            "Body": clean_body,
            "Salutation": clean_salutation,
            "Complimentary Close": clean_closing,
        }
        for index, record in enumerate(existing):
            if record["Template ID"] == selected_id:
                existing[index] = new_record
                break
        else:
            existing.append(new_record)

        _write_template_records(self.csv_path, existing)

        return LetterTemplate(
            selected_id,
            clean_name,
            clean_code,
            Path(source_file).name if source_file else "",
            clean_body,
            False,
            clean_salutation,
            clean_closing,
        )

    def find_template(self, template_id: str) -> LetterTemplate | None:
        return next(
            (
                template
                for template in self.load_templates()
                if template.template_id == template_id
            ),
            None,
        )

    def import_numbered_pdf_templates(self) -> int:
        """Append numbered PDF letters to the CSV catalog once, preserving saved rows."""
        existing = _read_template_records(self.csv_path)
        if any(":letter:" in (record.get("Template ID") or "") for record in existing):
            return 0

        imported = [
            template
            for template in self.discover_pdf_templates(refresh=True)
            if ":letter:" in template.template_id
        ]
        if not imported:
            return 0

        existing_ids = {record["Template ID"] for record in existing}
        updated_at = datetime.now().isoformat(timespec="seconds")
        added_count = 0
        for template in imported:
            if template.template_id in existing_ids:
                continue
            existing.append(
                {
                    "Template ID": template.template_id,
                    "Template Name": template.name,
                    "Language Code": template.language_code,
                    "Source File": Path(template.source_file).name,
                    "Updated At": updated_at,
                    "Body": template.body,
                    "Salutation": template.salutation,
                    "Complimentary Close": template.complimentary_close,
                }
            )
            existing_ids.add(template.template_id)
            added_count += 1
        if not added_count:
            return 0
        _write_template_records(self.csv_path, existing)
        return added_count

    def discover_pdf_templates(
        self, refresh: bool = False
    ) -> list[LetterTemplate]:
        """Index searchable PDFs under the project root for the template manager."""
        if self._pdf_templates is not None and not refresh:
            return list(self._pdf_templates)

        excluded_directories = {
            ".git",
            ".venv",
            "__pycache__",
            "backup",
            "backups",
            "build",
            "csv",
            "data",
            "dist",
            "recoveryvault",
            "translationmodels",
        }
        pdf_paths: list[Path] = []

        def raise_walk_error(error: OSError) -> None:
            raise error

        for directory, subdirectories, filenames in os.walk(
            self.root_dir,
            onerror=raise_walk_error,
        ):
            subdirectories[:] = [
                name
                for name in subdirectories
                if name.casefold() not in excluded_directories
            ]
            pdf_paths.extend(
                Path(directory) / filename
                for filename in filenames
                if Path(filename).suffix.casefold() == ".pdf"
            )

        templates: list[LetterTemplate] = []
        errors: list[str] = []
        seen_pdf_hashes: set[str] = set()
        for path in sorted(pdf_paths):
            try:
                pdf_hash = hashlib.sha256(path.read_bytes()).hexdigest()
                if pdf_hash in seen_pdf_hashes:
                    continue
                seen_pdf_hashes.add(pdf_hash)
                page_texts = extract_pdf_pages(path)
            except (OSError, RuntimeError, ValueError) as exc:
                errors.append(f"{path.name}: {exc}")
                continue

            contents = parse_pdf_contents(page_texts)
            if not contents:
                body = "\n\n".join(text.strip() for text in page_texts if text.strip())
                if not body:
                    errors.append(f"{path.name}: no searchable text was found.")
                    continue
                parts = split_letter_sections(body)
                templates.append(
                    LetterTemplate(
                        f"pdf:{pdf_hash[:20]}",
                        path.stem.replace("_", " "),
                        "EN",
                        str(path.resolve()),
                        parts.body,
                        False,
                        parts.salutation,
                        parts.complimentary_close,
                    )
                )
                continue

            for entry_index, (page_number, title) in enumerate(contents):
                if title.casefold().endswith("templates"):
                    continue
                end_page = (
                    contents[entry_index + 1][0]
                    if entry_index + 1 < len(contents)
                    else len(page_texts)
                )
                if page_number < 0 or page_number >= len(page_texts):
                    errors.append(
                        f"{path.name}: No. {page_number} - {title} points outside the PDF."
                    )
                    continue
                body = clean_pdf_letter_body(
                    page_texts[page_number:end_page],
                    page_number,
                    title,
                )
                if not body:
                    errors.append(
                        f"{path.name}: No. {page_number} - {title} has no searchable "
                        "letter text and was skipped."
                    )
                    continue
                parts = split_letter_sections(body)
                templates.append(
                    LetterTemplate(
                        f"pdf:{pdf_hash[:20]}:letter:{page_number}",
                        f"No. {page_number} - {title}",
                        "EN",
                        str(path.resolve()),
                        parts.body,
                        False,
                        parts.salutation,
                        parts.complimentary_close,
                    )
                )
        self._pdf_templates = templates
        self.pdf_scan_errors = errors
        return list(templates)

    def template_for_code(
        self,
        language_code: str,
        templates: list[LetterTemplate] | None = None,
    ) -> LetterTemplate | None:
        code = LANGUAGE_ALIASES.get(language_code.strip().upper(), language_code.strip().upper())
        available = templates if templates is not None else self.load_templates()
        matches = [
            template
            for template in available
            if template.language_code == code
        ]
        if not matches:
            return None
        custom_matches = [template for template in matches if not template.builtin]
        return (custom_matches or matches)[-1]

    def templates_for_recipient(
        self,
        row: list[str],
        templates: list[LetterTemplate] | None = None,
    ) -> tuple[tuple[LetterTemplate, ...], tuple[str, ...]]:
        selected: list[LetterTemplate] = []
        fallback_codes: list[str] = []
        for code in language_codes_for_recipient(row):
            template = self.template_for_code(code, templates)
            if template is None:
                template = self.template_for_code("EN", templates)
                fallback_codes.append(code)
            if template is None:
                raise LookupError(
                    "No English letter template is available. Add "
                    "Translations/English_Letter.txt or save an English template."
                )
            if template.template_id not in {item.template_id for item in selected}:
                selected.append(template)
        return tuple(selected), tuple(fallback_codes)

    def search_templates(
        self,
        query: str,
        include_pdf_sources: bool = False,
    ) -> list[LetterTemplate]:
        term = query.strip().casefold()
        templates = self.load_templates()
        if include_pdf_sources:
            existing_ids = {template.template_id for template in templates}
            templates.extend(
                template
                for template in self.discover_pdf_templates()
                if template.template_id not in existing_ids
            )
        if not term:
            return templates
        return [
            template
            for template in templates
            if term
            in " ".join(
                (
                    template.name,
                    template.language_code,
                    template.source_file,
                    template.body,
                    template.salutation,
                    template.complimentary_close,
                )
            ).casefold()
        ]


def parse_pdf_contents(page_texts: list[str]) -> list[tuple[int, str]]:
    """Read numbered title/page entries from a PDF's opening contents pages."""
    entry_pattern = re.compile(r"^\s*(.+?)\s+(\d{1,3})\s*$")
    entries: list[tuple[int, str]] = []
    contents_started = False
    for text in page_texts[:12]:
        page_entries = []
        for line in text.splitlines():
            match = entry_pattern.fullmatch(line)
            if match:
                page_entries.append((int(match.group(2)), match.group(1).strip()))
        if "table of contents" in text.casefold():
            contents_started = True
            entries.extend(page_entries)
        elif contents_started:
            if not page_entries:
                break
            entries.extend(page_entries)
    return [
        (page_number, title)
        for page_number, title in entries
        if title and page_number > 0
    ]


def clean_pdf_letter_body(
    page_texts: list[str],
    first_page_number: int,
    title: str,
) -> str:
    """Remove printed page numbers and repeated headings from a selected letter."""
    cleaned_pages: list[str] = []
    for page_offset, text in enumerate(page_texts):
        lines = text.splitlines()
        expected_page = str(first_page_number + page_offset)
        while lines and (
            not lines[0].strip()
            or lines[0].strip() == expected_page
            or (
                page_offset == 0
                and (
                    lines[0].strip().casefold() == title.casefold()
                    or lines[0].strip().casefold().endswith(
                        " - scripture only template"
                    )
                )
            )
        ):
            lines.pop(0)
        if page_offset == 0:
            lines = [
                line
                for line in lines
                if line.strip().casefold() != title.casefold()
            ]
        cleaned_pages.append("\n".join(lines).strip())
    return "\n\n".join(page for page in cleaned_pages if page).strip()


def extract_pdf_pages(path: Path) -> list[str]:
    """Extract searchable text page by page from an unencrypted PDF."""
    try:
        from pypdf import PdfReader
        from pypdf.errors import PdfReadError
    except ImportError as exc:
        raise RuntimeError(
            "PDF import requires pypdf. Install the project dependencies from "
            "requirements.txt and try again."
        ) from exc

    password_protected = False
    try:
        with Path(path).open("rb") as pdf_file:
            reader = PdfReader(pdf_file)
            password_protected = reader.is_encrypted
            pages = (
                []
                if password_protected
                else [page.extract_text() or "" for page in reader.pages]
            )
    except (OSError, PdfReadError, ValueError) as exc:
        raise ValueError(f"Could not read searchable text from {path.name}: {exc}") from exc

    if password_protected:
        raise ValueError("This PDF is password-protected. Unlock it before importing.")
    return pages


def extract_pdf_text(path: Path) -> str:
    """Extract embedded PDF text; scanned image-only PDFs need OCR and are rejected."""
    pages = extract_pdf_pages(path)
    body = "\n\n".join(text.strip() for text in pages if text.strip())
    if not body:
        raise ValueError(
            f"No searchable text was found in {path.name}. "
            "Image-only PDFs must be OCR-processed before importing."
        )
    return body


def _recipient_name(raw_name: str) -> str:
    name = raw_name.strip()
    if name.upper() in {
        "",
        "UNKNOWN",
        "OWNER",
        "RESIDENT",
        "OWNERSHIP NOT LISTED",
        "NOT LISTED",
        "N/A",
        "CURRENT RESIDENT",
    }:
        return "Current Resident"
    parts: list[str] = []
    for person in name.split("&"):
        person = person.strip()
        if "," in person:
            last, first = (part.strip() for part in person.split(",", 1))
            person = " ".join(part for part in (first, last) if part)
        if person:
            parts.append(person)
    return " & ".join(parts) or "Current Resident"


def _recipient_address(row: list[str]) -> list[str]:
    street = " ".join(part.strip() for part in (row[3], row[4]) if part.strip())
    city = " ".join(part.strip() for part in (row[5], row[6], row[7]) if part.strip())
    return [part for part in (_recipient_name(row[2]), street, city) if part]


def _return_address(row: list[str]) -> list[str]:
    organization = row[1].strip()
    contact = row[2].strip()
    lines: list[str] = []
    if organization:
        lines.append(organization)
        if contact and contact.casefold() not in organization.casefold():
            lines.append(contact)
    elif contact:
        lines.append(contact)
    street = " ".join(part.strip() for part in (row[4], row[5]) if part.strip())
    if street:
        lines.append(street)
    if row[6].strip():
        lines.append(row[6].strip())
    city = " ".join(part.strip() for part in (row[7], row[8], row[9]) if part.strip())
    if city:
        lines.append(city)
    return lines


def render_letter_batch_html(
    jobs: list[LetterJob],
    title: str,
    standard_format: str,
) -> str:
    """Create one printable Letter-size page for each recipient."""
    if not jobs:
        raise ValueError("At least one letter is required.")

    missing_fields = [
        field for field in STANDARD_FORMAT_FIELDS if f"{{{field}}}" not in standard_format
    ]
    if missing_fields:
        raise ValueError(
            "Translations/StandardLetterFormat.txt must include these placeholders: "
            + ", ".join(f"{{{field}}}" for field in missing_fields)
        )

    pages: list[str] = []
    document_language = "en"
    for job in jobs:
        if not job.templates:
            raise ValueError("A letter job has no selected template.")
        format_template = job.templates[0]
        if not format_template.salutation.strip():
            raise ValueError(
                f"The {format_template.name} template has no salutation. "
                "Edit the template and add one before creating letters."
            )
        if not format_template.complimentary_close.strip():
            raise ValueError(
                f"The {format_template.name} template has no complimentary close. "
                "Edit the template and add one before creating letters."
            )
        document_language = (
            format_template.language_code.strip().lower() or "en"
        )
        sender = _return_address(job.return_profile)
        recipient = _recipient_address(job.recipient)
        body = "\n\n".join(template.body.strip() for template in job.templates).strip()
        if not body:
            raise ValueError("A selected letter template has an empty body.")
        closing = [
            format_template.complimentary_close.strip(),
            job.return_profile[1].strip(),
            job.return_profile[2].strip(),
            job.return_profile[3].strip(),
        ]
        closing = [line for line in closing if line]
        try:
            letter_text = standard_format.format_map(
                {
                    "sender_address": "\n".join(sender),
                    "recipient_address": "\n".join(recipient),
                    "salutation": format_template.salutation.strip(),
                    "letter_body": body,
                    "complimentary_close": "\n".join(closing),
                }
            )
        except (KeyError, ValueError) as exc:
            raise ValueError(
                "Translations/StandardLetterFormat.txt contains an invalid "
                f"placeholder: {exc}"
            ) from exc
        pages.append(
            '<section class="letter">'
            f'<div class="letter-text">{html.escape(letter_text)}</div>'
            "</section>"
        )

    return f"""<!doctype html>
<html lang="{html.escape(document_language)}">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
@page {{ size: letter; margin: 0.65in; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; }}
body {{ color: #111; font: 11pt/1.45 Georgia, "Times New Roman", serif; }}
.letter {{ min-height: 9.7in; position: relative; break-after: page; }}
.letter:last-child {{ break-after: auto; }}
.letter-text {{ white-space: pre-wrap; overflow-wrap: anywhere; }}
@media screen {{
  body {{ background: #e5e7eb; }}
  .letter {{
    width: 7.2in;
    min-height: 9.7in;
    margin: 0.35in auto;
    padding: 0.65in;
    background: white;
    box-shadow: 0 1px 5px #777;
  }}
}}
</style>
</head>
<body>
{"".join(pages)}
</body>
</html>
"""
