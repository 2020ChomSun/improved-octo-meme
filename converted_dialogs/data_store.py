"""CSV-backed data store and business operations for Mailing List Management System."""

from __future__ import annotations

import csv
import sqlite3
from datetime import date, datetime
from pathlib import Path
import re
import shutil
import os
import sys
from typing import Any


MAILING_LIST_HEADERS = [
    "Item #",
    "Type",
    "Name",
    "Street Number",
    "Street Name",
    "City Name",
    "State",
    "Zipcode",
    "Language Code",
    "Language Override Code",
    "Home Visit Date",
    "Records Updated",
    "At Home",
    "Do Not Call",
    "Not At Home",
    "Non English",
    "Letters",
    "Gender",
    "Remarks",
]

RETURN_ADDRESS_HEADERS = [
    "Item #",
    "Organization/Facility",
    "Name",
    "Telephone Number",
    "Street Number",
    "Street Name",
    "Apt/PO Box/Suite",
    "City Name",
    "State",
    "Zip code",
]

DELETED_RECORDS_HEADERS = [
    *MAILING_LIST_HEADERS,
    "Deleted Date",
    "Days Remaining",
    "Retention Status",
    "Retention Extended",
]

TERRITORY_NOTES_HEADERS = [
    "Note ID",
    "Date",
    "Item #",
    "Recipient Name",
    "Street Address",
    "Type of Contact",
    "Language Preference",
    "Literature Placed",
    "Follow-Up Date",
    "Publisher",
    "Field Notes",
]

STATUS_LOG_HEADERS = [
    "Timestamp",
    "Action",
    "Details",
]

CAD_HEADERS = ["Type", "Owner Name", "Address", "Territory"]

DEFAULT_TRANS_DIRS = ("Translations",)


def resolve_app_root() -> Path:
    """Resolve the writable application root containing CSV/, Translations/, Pictures/."""
    configured_root = os.environ.get("MAILINGLISTSYSTEM_HOME")
    if configured_root:
        return Path(configured_root).expanduser().resolve()

    if getattr(sys, "frozen", False):
        executable_dir = Path(sys.executable).resolve().parent
        for candidate in (executable_dir, *executable_dir.parents):
            if (candidate / ".mailinglistsystem-install").is_file():
                return candidate
            if (candidate / "TranslationModels").is_dir() and (candidate / "Pictures").is_dir():
                return candidate
        return executable_dir

    pkg_dir = Path(__file__).resolve().parent
    parent = pkg_dir.parent
    if (parent / "RecoveryVault").is_dir() or (parent / "CSV").is_dir() or (parent / "Pictures").is_dir():
        return parent
    return pkg_dir


def _read_csv_rows(path: Path) -> tuple[list[str], list[list[str]]]:
    if not path.is_file():
        return [], []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    if not rows:
        return [], []
    return rows[0], rows[1:]


def _write_csv_rows(path: Path, headers: list[str], rows: list[list[str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        writer.writerows(rows)


def _pad_row(row: list[str], width: int) -> list[str]:
    cleaned = [str(c).strip() if c is not None else "" for c in row[:width]]
    if len(cleaned) < width:
        cleaned.extend([""] * (width - len(cleaned)))
    return cleaned


def _parse_iso_date(raw: str) -> date | None:
    text = (raw or "").strip()
    if not text:
        return None
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%Y/%m/%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def _parse_cad_address(raw_addr: str) -> tuple[str, str, str, str, str]:
    """Parse '123 Main St, City, TX 78626' into (st_num, st_name, city, state, zip)."""
    st_num = st_name = city = state = zipcode = ""
    parts = [p.strip() for p in (raw_addr or "").split(",")]
    if parts and parts[0]:
        street_part = parts[0]
        if " " in street_part:
            first, rest = street_part.split(" ", 1)
            if any(ch.isdigit() for ch in first):
                st_num = first.strip()
                st_name = rest.strip()
            else:
                st_name = street_part
        else:
            st_name = street_part
    if len(parts) >= 2:
        city = parts[1]
    if len(parts) >= 3:
        state_zip = parts[2]
        tokens = state_zip.split()
        if len(tokens) >= 2:
            state = tokens[0]
            zipcode = " ".join(tokens[1:])
        elif tokens:
            state = tokens[0]
    return st_num, st_name, city, state, zipcode


class MailingDataStore:
    """Manages CSV tables, sorting, retention vault, notes, imports, and backups."""

    def __init__(self, root_dir: Path | None = None) -> None:
        self.root_dir = Path(root_dir) if root_dir else resolve_app_root()
        self.csv_dir = self.root_dir / "CSV"
        self.vault_dir = self.root_dir / "RecoveryVault"
        self.translations_dir = self.root_dir / "Translations"
        self.letters_dir = self.root_dir / "Letters"
        self.labels_dir = self.root_dir / "Labels"
        self.reports_dir = self.root_dir / "Reports"
        self.notes_dir = self.root_dir / "Notes"
        self.records_dir = self.root_dir / "Records"
        self.backups_dir = self.root_dir / "Backups"
        self.data_dir = self.root_dir / "Data"
        self.sqlite_cache = self.data_dir / "mailing_list.sqlite3"
        self.retention_notice_file = self.data_dir / "RetentionVaultLastShown.txt"

        self.mailing_csv = self.csv_dir / "MailingList.csv"
        self.mailing_orig_csv = self.csv_dir / "MailingList_Original.csv"
        self.return_csv = self.csv_dir / "ReturnAddress.csv"
        self.cad_csv = self.csv_dir / "CADsearchData.csv"
        self.ext_csv = self.csv_dir / "ImportedExternalData.csv"
        self.deleted_csv = self.csv_dir / "DeletedRecords.csv"
        self.notes_csv = self.csv_dir / "TerritoryNotes.csv"
        self.status_log_csv = self.csv_dir / "StatusLog.csv"
        self.prefix_csv = self.csv_dir / "Prefix.csv"
        self.country_csv = self.csv_dir / "CountryCodedata.csv"

        self.dirty = False
        self.ensure_environment()

    def ensure_environment(self) -> list[str]:
        """Ensure required working directories, translations, and CSV headers exist."""
        created: list[str] = []
        for folder in (
            self.csv_dir,
            self.translations_dir,
            self.letters_dir,
            self.labels_dir,
            self.reports_dir,
            self.notes_dir,
            self.records_dir,
            self.backups_dir,
            self.data_dir,
        ):
            if not folder.exists():
                folder.mkdir(parents=True, exist_ok=True)
                created.append(folder.name)

        # Sync missing CSV / Translation baselines from RecoveryVault if present in workspace.
        vault_csv = self.vault_dir / "CSV"
        if vault_csv.is_dir():
            for src in vault_csv.glob("*.csv"):
                dst = self.csv_dir / src.name
                if not dst.exists() and src.stat().st_size > 10:
                    shutil.copy2(src, dst)

        vault_trans = self.vault_dir / "Translations"
        if vault_trans.is_dir():
            for src in vault_trans.iterdir():
                if src.is_file():
                    dst = self.translations_dir / src.name
                    if not dst.exists():
                        shutil.copy2(src, dst)

        defaults: list[tuple[Path, list[str]]] = [
            (self.mailing_csv, MAILING_LIST_HEADERS),
            (self.mailing_orig_csv, MAILING_LIST_HEADERS),
            (self.return_csv, RETURN_ADDRESS_HEADERS),
            (self.cad_csv, CAD_HEADERS),
            (self.ext_csv, CAD_HEADERS),
            (self.deleted_csv, DELETED_RECORDS_HEADERS),
            (self.notes_csv, TERRITORY_NOTES_HEADERS),
            (self.status_log_csv, STATUS_LOG_HEADERS),
        ]
        for path, headers in defaults:
            if not path.exists() or path.stat().st_size == 0:
                _write_csv_rows(path, headers, [])
                created.append(path.name)

        self.sync_sqlite_cache()
        return created

    def sync_sqlite_cache(self) -> int:
        """Rebuild the SQLite search/cache mirror from the CSV source."""
        rows = self.load_mailing_list()
        self.data_dir.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.sqlite_cache) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS mailing_records (
                    row_index INTEGER PRIMARY KEY,
                    item_number TEXT,
                    type TEXT,
                    name TEXT,
                    street_number TEXT,
                    street_name TEXT,
                    city_name TEXT,
                    state TEXT,
                    zipcode TEXT,
                    language_code TEXT,
                    language_override_code TEXT,
                    home_visit_date TEXT,
                    records_updated TEXT,
                    at_home TEXT,
                    do_not_call TEXT,
                    not_at_home TEXT,
                    non_english TEXT,
                    letters TEXT,
                    gender TEXT,
                    remarks TEXT
                )
                """
            )
            connection.execute("DELETE FROM mailing_records")
            connection.executemany(
                "INSERT INTO mailing_records VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    (index, *[_pad_row(row, len(MAILING_LIST_HEADERS))[column] for column in range(len(MAILING_LIST_HEADERS))])
                    for index, row in enumerate(rows, start=1)
                ],
            )
        return len(rows)

    def log_status(self, action: str, details: str) -> None:
        _, rows = _read_csv_rows(self.status_log_csv)
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rows.append([stamp, action, details])
        _write_csv_rows(self.status_log_csv, STATUS_LOG_HEADERS, rows)

    def get_status_log(self) -> list[list[str]]:
        _, rows = _read_csv_rows(self.status_log_csv)
        return [_pad_row(r, len(STATUS_LOG_HEADERS)) for r in rows]

    # ------------------------------------------------------------------
    # Mailing List (19-column schema)
    # ------------------------------------------------------------------
    def load_mailing_list(self) -> list[list[str]]:
        _, rows = _read_csv_rows(self.mailing_csv)
        result: list[list[str]] = []
        for idx, raw in enumerate(rows, start=1):
            padded = _pad_row(raw, len(MAILING_LIST_HEADERS))
            if any(padded[1:]) or padded[0].strip():
                if not padded[0]:
                    padded[0] = str(idx)
                result.append(padded)
        return result

    def save_mailing_list(self, rows: list[list[str]], renumber: bool = True) -> None:
        cleaned: list[list[str]] = []
        for raw in rows:
            padded = _pad_row(raw, len(MAILING_LIST_HEADERS))
            if any(padded[1:]) or padded[0]:
                cleaned.append(padded)
        if renumber:
            for idx, row in enumerate(cleaned, start=1):
                row[0] = str(idx)
        _write_csv_rows(self.mailing_csv, MAILING_LIST_HEADERS, cleaned)
        self.sync_sqlite_cache()
        self.dirty = True

    def get_baseline_count(self) -> int:
        for path in (self.mailing_orig_csv, self.cad_csv):
            _, rows = _read_csv_rows(path)
            non_empty = [r for r in rows if any(c.strip() for c in r)]
            if non_empty:
                return len(non_empty)
        return 0

    def sort_mailing_list_by_street(self, rows: list[list[str]]) -> list[list[str]]:
        def _street_num_key(val: str) -> tuple[int, str]:
            m = re.match(r"^(\d+)", (val or "").strip())
            return (int(m.group(1)), val.strip().upper()) if m else (10**9, (val or "").strip().upper())

        sorted_rows = sorted(
            rows,
            key=lambda r: (
                (r[4] or "").strip().upper(),
                _street_num_key(r[3]),
                (r[2] or "").strip().upper(),
            ),
        )
        for idx, row in enumerate(sorted_rows, start=1):
            row[0] = str(idx)
        return sorted_rows

    def search_mailing_list(self, query: str) -> list[int]:
        """Return row indices matching an item-number or household search."""
        rows = self.load_mailing_list()
        term = (query or "").strip().upper()
        if not term or term == "ALL":
            return list(range(len(rows)))

        range_match = re.fullmatch(
            r"(?:ITEM\s*|#\s*)?(\d+)\s*-\s*(?:(?:ITEM\s*|#\s*)?)(\d+)",
            term,
        )
        if range_match:
            first_item, last_item = (int(value) for value in range_match.groups())
            if first_item > last_item:
                return []
            return [
                index
                for index, row in enumerate(rows)
                if row[0].strip().isdigit()
                and first_item <= int(row[0].strip()) <= last_item
            ]

        if term.startswith("#"):
            item_q = term[1:].strip()
            if not item_q:
                return []
            return [i for i, r in enumerate(rows) if item_q in r[0].strip().upper()]
        if term.startswith("ITEM "):
            item_q = term[5:].strip()
            if item_q.startswith("#"):
                item_q = item_q[1:].strip()
            if not item_q:
                return []
            return [i for i, r in enumerate(rows) if item_q in r[0].strip().upper()]

        words = [w for w in term.split() if w]
        matches: list[int] = []
        for idx, r in enumerate(rows):
            blob = " ".join(r[1:10] + r[17:19]).upper()
            if all(w in blob for w in words):
                matches.append(idx)
        return matches

    def add_mailing_record(self, record_fields: list[str], sort_rows: bool = True) -> tuple[list[list[str]], int]:
        rows = self.load_mailing_list()
        new_row = _pad_row(record_fields, len(MAILING_LIST_HEADERS))
        if not new_row[11]:
            new_row[11] = date.today().isoformat()
        rows.append(new_row)
        if sort_rows:
            rows = self.sort_mailing_list_by_street(rows)
            try:
                new_idx = rows.index(new_row)
            except ValueError:
                new_idx = len(rows) - 1
        else:
            new_idx = len(rows) - 1
        self.save_mailing_list(rows, renumber=True)
        self.log_status("Add Mailing Record", f"Added '{new_row[2]}' ({new_row[3]} {new_row[4]}).")
        return rows, new_idx

    def update_mailing_record(self, index: int, record_fields: list[str]) -> list[list[str]]:
        rows = self.load_mailing_list()
        if 0 <= index < len(rows):
            updated = _pad_row(record_fields, len(MAILING_LIST_HEADERS))
            updated[0] = str(index + 1)
            updated[11] = date.today().isoformat()
            rows[index] = updated
            self.save_mailing_list(rows, renumber=True)
            self.log_status("Update Mailing Record", f"Updated Item #{index + 1} ({updated[2]}).")
        return rows

    def append_blank_rows(self, count: int) -> list[list[str]]:
        rows = self.load_mailing_list()
        for _ in range(max(1, min(10, count))):
            blank = [""] * len(MAILING_LIST_HEADERS)
            blank[0] = str(len(rows) + 1)
            rows.append(blank)
        _write_csv_rows(self.mailing_csv, MAILING_LIST_HEADERS, rows)
        self.dirty = True
        self.log_status("Append Blank Rows", f"Appended {count} blank row(s).")
        return rows

    def clear_record_activity(self, index: int) -> list[list[str]]:
        rows = self.load_mailing_list()
        if 0 <= index < len(rows):
            for col in range(10, len(MAILING_LIST_HEADERS)):
                rows[index][col] = ""
            self.save_mailing_list(rows, renumber=True)
            self.log_status("Clear Record Activity", f"Cleared activity fields for Item #{index + 1}.")
        return rows

    def delete_to_retention_vault(self, index: int) -> tuple[list[list[str]], str]:
        rows = self.load_mailing_list()
        if not (0 <= index < len(rows)):
            return rows, ""
        removed = rows.pop(index)

        vault_rows = self.load_deleted_records()
        del_row = _pad_row(removed, len(DELETED_RECORDS_HEADERS))
        del_row[0] = str(len(vault_rows) + 1)
        del_row[19] = date.today().isoformat()
        del_row[20] = "30"
        del_row[21] = "Active Retention"
        del_row[22] = "No"
        vault_rows.append(del_row)
        self.save_deleted_records(vault_rows)
        self.save_mailing_list(rows, renumber=True)

        summary = f"Item #{removed[0]} — {removed[2]} ({removed[3]} {removed[4]})"
        self.log_status("Delete to Retention Vault", summary)
        return rows, summary

    def restore_original_list(self) -> tuple[int, str]:
        """Restore MailingList from MailingList_Original.csv or CADsearchData.csv."""
        _, orig_rows = _read_csv_rows(self.mailing_orig_csv)
        valid_orig = [_pad_row(r, len(MAILING_LIST_HEADERS)) for r in orig_rows if any(c.strip() for c in r)]
        if valid_orig:
            self.save_mailing_list(valid_orig, renumber=True)
            self.log_status("Restore Original List", f"Restored {len(valid_orig)} records from MailingList_Original.csv.")
            return len(valid_orig), "MailingList_Original.csv"
        return self.import_cad_csv(self.cad_csv), "CADsearchData.csv"

    # ------------------------------------------------------------------
    # Retention Vault (DeletedRecords.csv)
    # ------------------------------------------------------------------
    def load_deleted_records(self) -> list[list[str]]:
        _, rows = _read_csv_rows(self.deleted_csv)
        cleaned: list[list[str]] = []
        today = date.today()
        for idx, raw in enumerate(rows, start=1):
            r = _pad_row(raw, len(DELETED_RECORDS_HEADERS))
            if not any(r[1:19]):
                continue
            r[0] = str(idx)
            del_dt = _parse_iso_date(r[19])
            if del_dt is None:
                del_dt = today
                r[19] = del_dt.isoformat()
            days_in = max(0, (today - del_dt).days)
            extended = r[22].strip().lower() in ("yes", "true", "1")
            r[22] = "Yes" if extended else "No"
            retention_days = 40 if extended else 30
            days_left = max(0, retention_days - days_in)
            r[20] = str(days_left)
            if (extended and days_in >= 40) or (not extended and days_in > 30):
                r[21] = "Expired (Purge Ready)"
            elif extended:
                r[21] = "Extended Retention"
            elif days_in == 30:
                r[21] = "Due for Deletion"
            else:
                r[21] = "Active Retention"
            cleaned.append(r)
        return cleaned

    def save_deleted_records(self, rows: list[list[str]]) -> None:
        for idx, r in enumerate(rows, start=1):
            r[0] = str(idx)
        _write_csv_rows(self.deleted_csv, DELETED_RECORDS_HEADERS, rows)
        self.dirty = True

    def get_retention_stats(self) -> dict[str, Any]:
        rows = self.load_deleted_records()
        today = date.today()
        due_count = 0
        due_within_ten_days = 0
        retention_dates: dict[str, int] = {}
        for r in rows:
            dt = _parse_iso_date(r[19]) or today
            days_in = max(0, (today - dt).days)
            extended = r[22].strip().lower() in ("yes", "true", "1")
            retention_date = dt.fromordinal(dt.toordinal() + (40 if extended else 30))
            days_left = max(0, (retention_date - today).days)
            if days_left == 0:
                due_count += 1
            elif days_left <= 10:
                due_within_ten_days += 1
            date_label = retention_date.isoformat()
            retention_dates[date_label] = retention_dates.get(date_label, 0) + 1
        return {
            "count": len(rows),
            "due_count": due_count,
            "due_within_ten_days": due_within_ten_days,
            "retention_dates": retention_dates,
            "rows": rows,
        }

    def retention_notice_due(self) -> bool:
        try:
            raw_date = self.retention_notice_file.read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            return True
        last_shown = _parse_iso_date(raw_date)
        if last_shown is None:
            raise ValueError(f"Invalid retention reminder date in {self.retention_notice_file}.")
        return (date.today() - last_shown).days >= 10

    def mark_retention_notice_shown(self) -> None:
        self.retention_notice_file.parent.mkdir(parents=True, exist_ok=True)
        self.retention_notice_file.write_text(date.today().isoformat(), encoding="utf-8")

    def restore_from_vault(self, indices: list[int]) -> int:
        vault = self.load_deleted_records()
        mailing = self.load_mailing_list()
        restored = 0
        keep: list[list[str]] = []
        idx_set = set(indices)
        for i, row in enumerate(vault):
            if i in idx_set:
                mailing.append(_pad_row(row[:19], len(MAILING_LIST_HEADERS)))
                restored += 1
            else:
                keep.append(row)
        if restored:
            mailing = self.sort_mailing_list_by_street(mailing)
            self.save_mailing_list(mailing, renumber=True)
            self.save_deleted_records(keep)
            self.log_status("Restore From Vault", f"Restored {restored} record(s) to MailingList.")
        return restored

    def purge_from_vault(self, indices: list[int]) -> int:
        vault = self.load_deleted_records()
        idx_set = set(indices)
        keep = [r for i, r in enumerate(vault) if i not in idx_set]
        purged = len(vault) - len(keep)
        if purged:
            self.save_deleted_records(keep)
            self.log_status("Purge Retention Vault", f"Permanently purged {purged} record(s).")
        return purged

    def purge_expired_records(self) -> int:
        """Permanently remove records whose 30-day or extended 40-day retention ended."""
        vault = self.load_deleted_records()
        today = date.today()
        keep: list[list[str]] = []
        purged = 0
        for row in vault:
            deleted_date = _parse_iso_date(row[19]) or today
            days_in = max(0, (today - deleted_date).days)
            extended = row[22].strip().lower() in ("yes", "true", "1")
            retention_days = 40 if extended else 30
            if days_in >= retention_days:
                purged += 1
            else:
                keep.append(row)
        if purged:
            self.save_deleted_records(keep)
            self.log_status(
                "Automatic Retention Purge",
                f"Automatically deleted {purged} expired record(s) from the Retention Vault.",
            )
        return purged

    def extend_vault_retention(self, indices: list[int], extra_days: int) -> int:
        vault = self.load_deleted_records()
        today = date.today()
        updated = 0
        for i in indices:
            if not 0 <= i < len(vault):
                continue
            deleted_date = _parse_iso_date(vault[i][19]) or today
            days_in = max(0, (today - deleted_date).days)
            extended = vault[i][22].strip().lower() in ("yes", "true", "1")
            if extra_days == 10 and days_in == 30 and not extended:
                vault[i][22] = "Yes"
                vault[i][20] = str(40 - days_in)
                vault[i][21] = "Extended Retention"
                updated += 1
        if updated:
            self.save_deleted_records(vault)
            self.log_status("Extend Retention", f"Extended {updated} record(s) by 10 days.")
        return updated

    # ------------------------------------------------------------------
    # Return Address (10-column schema)
    # ------------------------------------------------------------------
    def load_return_addresses(self) -> list[list[str]]:
        _, rows = _read_csv_rows(self.return_csv)
        result: list[list[str]] = []
        for idx, raw in enumerate(rows, start=1):
            r = _pad_row(raw, len(RETURN_ADDRESS_HEADERS))
            if any(r[1:]):
                r[0] = str(idx)
                result.append(r)
        return result

    def save_return_addresses(self, rows: list[list[str]]) -> None:
        cleaned = [_pad_row(r, len(RETURN_ADDRESS_HEADERS)) for r in rows if any(c.strip() for c in r[1:])]
        for idx, r in enumerate(cleaned, start=1):
            r[0] = str(idx)
        _write_csv_rows(self.return_csv, RETURN_ADDRESS_HEADERS, cleaned)
        self.dirty = True

    # ------------------------------------------------------------------
    # Territory Notes (11-column schema)
    # ------------------------------------------------------------------
    def load_territory_notes(self) -> list[list[str]]:
        _, rows = _read_csv_rows(self.notes_csv)
        result: list[list[str]] = []
        for idx, raw in enumerate(rows, start=1):
            r = _pad_row(raw, len(TERRITORY_NOTES_HEADERS))
            if any(r[1:]):
                if not r[0]:
                    r[0] = f"{idx:02d}"
                result.append(r)
        return result

    def save_territory_notes(self, rows: list[list[str]]) -> None:
        cleaned = [_pad_row(r, len(TERRITORY_NOTES_HEADERS)) for r in rows if any(c.strip() for c in r[1:])]
        for idx, r in enumerate(cleaned, start=1):
            r[0] = f"{idx:02d}"
        _write_csv_rows(self.notes_csv, TERRITORY_NOTES_HEADERS, cleaned)
        self.dirty = True

    # ------------------------------------------------------------------
    # Importers, Merge & Backup
    # ------------------------------------------------------------------
    def import_cad_csv(self, source_path: Path | None = None, merge: bool = False) -> int:
        src = Path(source_path) if source_path else self.cad_csv
        if not src.is_file():
            if merge:
                return 0
            raise FileNotFoundError(f"CAD import source does not exist: {src}")
        headers, raw_rows = _read_csv_rows(src)
        existing = self.load_mailing_list() if merge else []
        seen = {
            (r[2].strip().upper(), r[3].strip().upper(), r[4].strip().upper())
            for r in existing
        }

        added = 0
        header_upper = " ".join(h.upper() for h in headers)
        is_19col = "STREET NAME" in header_upper or len(headers) >= 8
        for raw in raw_rows:
            if not any(c.strip() for c in raw):
                continue
            if is_19col:
                row19 = _pad_row(raw, len(MAILING_LIST_HEADERS))
                if not row19[2] and not row19[4]:
                    continue
            else:
                if (
                    len(raw) < 3
                    or not raw[2].strip()
                    or raw[0].strip().isdigit()
                    or (
                        raw[0].strip().upper() == "TYPE"
                        and "OWNER" in " ".join(raw).upper()
                    )
                ):
                    continue
                rec_type = raw[0].strip() or "Residential"
                name = raw[1].strip() or "Unknown"
                st_num, st_name, city, state, zipcode = _parse_cad_address(raw[2])
                row19 = [""] * len(MAILING_LIST_HEADERS)
                row19[1] = rec_type
                row19[2] = name
                row19[3] = st_num
                row19[4] = st_name
                row19[5] = city
                row19[6] = state
                row19[7] = zipcode

            if not merge:
                row19[8:] = [""] * (len(MAILING_LIST_HEADERS) - 8)
            key = (row19[2].strip().upper(), row19[3].strip().upper(), row19[4].strip().upper())
            if merge and key in seen:
                continue
            seen.add(key)
            existing.append(row19)
            added += 1

        if not merge and not added:
            raise ValueError(f"No valid mailing records were found in {src}.")
        if added or not merge:
            sorted_rows = self.sort_mailing_list_by_street(existing)
            self.save_mailing_list(sorted_rows, renumber=True)
            if not self.mailing_orig_csv.exists() or len(_read_csv_rows(self.mailing_orig_csv)[1]) == 0:
                _write_csv_rows(self.mailing_orig_csv, MAILING_LIST_HEADERS, sorted_rows)
            self.log_status("Import CAD/External CSV", f"Imported {added} record(s) from {src.name}.")
        return added

    def import_return_address_csv(self, source_path: Path | None = None) -> int:
        src = Path(source_path) if source_path else self.return_csv
        if not src.is_file():
            return 0
        _, raw_rows = _read_csv_rows(src)
        valid = [_pad_row(r, len(RETURN_ADDRESS_HEADERS)) for r in raw_rows if any(c.strip() for c in r[1:])]
        if valid:
            self.save_return_addresses(valid)
            self.log_status("Import Return Address", f"Imported {len(valid)} return address profile(s) from {src.name}.")
        return len(valid)

    def export_and_merge_csv(self) -> tuple[int, Path]:
        """Deduplicate CADsearchData.csv + ImportedExternalData.csv and write OtherSourceExternalData.csv."""
        merged_rows: list[list[str]] = []
        seen_addrs: set[str] = set()
        for src in (self.cad_csv, self.ext_csv):
            if not src.is_file():
                continue
            _, rows = _read_csv_rows(src)
            for raw in rows:
                if len(raw) < 3 or not raw[2].strip() or raw[0].strip().isdigit():
                    continue
                key = raw[2].strip().upper()
                if key not in seen_addrs:
                    seen_addrs.add(key)
                    merged_rows.append(_pad_row(raw, 4))

        merged_path = self.csv_dir / "OtherSourceExternalData.csv"
        _write_csv_rows(merged_path, CAD_HEADERS, merged_rows)
        if merged_rows:
            _write_csv_rows(self.cad_csv, CAD_HEADERS, merged_rows)

        # Ensure MailingList.csv is clean and renumbered.
        mailing = self.load_mailing_list()
        self.save_mailing_list(mailing, renumber=True)
        self.log_status("Export & Merge CSV", f"Merged {len(merged_rows)} unique addresses and exported MailingList.csv.")
        return len(merged_rows), merged_path

    def verify_system_setup(self) -> dict[str, Any]:
        missing_dirs = [
            d.name
            for d in (
                self.csv_dir,
                self.translations_dir,
                self.letters_dir,
                self.labels_dir,
                self.reports_dir,
                self.notes_dir,
            )
            if not d.is_dir()
        ]
        mailing_count = len(self.load_mailing_list())
        return_count = len(self.load_return_addresses())
        vault_count = len(self.load_deleted_records())
        notes_count = len(self.load_territory_notes())
        trans_files = sorted(p.name for p in self.translations_dir.glob("*.txt")) if self.translations_dir.is_dir() else []
        return {
            "ok": not missing_dirs,
            "missing_dirs": missing_dirs,
            "mailing_count": mailing_count,
            "return_count": return_count,
            "vault_count": vault_count,
            "notes_count": notes_count,
            "translations": trans_files,
            "root_dir": str(self.root_dir),
        }

    def create_backup(self, dest_parent: Path | None = None, prefix: str = "Backup") -> Path:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        target_parent = Path(dest_parent) if dest_parent else self.backups_dir
        backup_dir = target_parent / f"{prefix}_{stamp}"
        backup_dir.mkdir(parents=True, exist_ok=True)
        for folder in ("CSV", "Translations", "Letters", "Labels", "Reports", "Notes", "Records"):
            src = self.root_dir / folder
            if src.is_dir():
                shutil.copytree(src, backup_dir / folder, dirs_exist_ok=True)
        self.log_status("Backup Created", f"Saved {prefix} snapshot to {backup_dir}")
        return backup_dir
