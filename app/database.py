"""
Database Manager - Handles all JSON-based storage operations
"""

import json
import os
import sys
import shutil
from datetime import datetime, date
from pathlib import Path


def _get_base_dir() -> Path:
    """
    Return the application's base directory.
    - When frozen as a .exe (PyInstaller): directory that contains the .exe
    - When run as a Python script: project root (parent of app/)
    """
    if getattr(sys, "frozen", False):
        # sys.executable is the .exe path
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent


class DatabaseManager:
    """Manages JSON-based invoice database."""

    BASE_DIR      = _get_base_dir()
    DB_DIR        = BASE_DIR / "database"
    PDF_DIR       = BASE_DIR / "invoices_pdf"
    DB_FILE       = DB_DIR / "invoices.json"
    SETTINGS_FILE = DB_DIR / "settings.json"

    def __init__(self):
        self._ensure_directories()
        self._ensure_db_file()

    def _ensure_directories(self):
        """Create required directories if they don't exist."""
        self.DB_DIR.mkdir(parents=True, exist_ok=True)
        self.PDF_DIR.mkdir(parents=True, exist_ok=True)

    def _ensure_db_file(self):
        """Create the database file if it doesn't exist."""
        if not self.DB_FILE.exists():
            default_data = {
                "meta": {
                    "version": "1.0",
                    "created": datetime.now().isoformat(),
                    "last_updated": datetime.now().isoformat()
                },
                "invoices": [],
                "invoice_counter": 1000
            }
            self._write_db(default_data)

    def _read_db(self) -> dict:
        """Read the database file."""
        try:
            with open(self.DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            self._ensure_db_file()
            with open(self.DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)

    def _write_db(self, data: dict):
        """Write data to the database file."""
        data["meta"]["last_updated"] = datetime.now().isoformat()
        # Write to temp file first, then rename (atomic write)
        temp_file = str(self.DB_FILE) + ".tmp"
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        shutil.move(temp_file, self.DB_FILE)

    def get_next_invoice_number(self) -> str:
        """Get the next auto-incremented invoice number."""
        db = self._read_db()
        counter = db.get("invoice_counter", 1000) + 1
        db["invoice_counter"] = counter
        self._write_db(db)
        year = datetime.now().strftime("%Y")
        return f"INV-{year}-{counter:04d}"

    def save_invoice(self, invoice_data: dict) -> bool:
        """Save or update an invoice."""
        try:
            db = self._read_db()
            invoices = db.get("invoices", [])

            # Check if updating existing invoice
            existing_idx = None
            for i, inv in enumerate(invoices):
                if inv.get("invoice_number") == invoice_data.get("invoice_number"):
                    existing_idx = i
                    break

            invoice_data["saved_at"] = datetime.now().isoformat()

            if existing_idx is not None:
                invoices[existing_idx] = invoice_data
            else:
                invoices.insert(0, invoice_data)

            db["invoices"] = invoices
            self._write_db(db)
            return True
        except Exception as e:
            print(f"Error saving invoice: {e}")
            return False

    def get_all_invoices(self) -> list:
        """Return all invoices sorted by date (newest first)."""
        db = self._read_db()
        return db.get("invoices", [])

    def get_invoice_by_number(self, invoice_number: str) -> dict | None:
        """Find and return a specific invoice."""
        for inv in self.get_all_invoices():
            if inv.get("invoice_number") == invoice_number:
                return inv
        return None

    def delete_invoice(self, invoice_number: str) -> bool:
        """Delete an invoice by its number."""
        try:
            db = self._read_db()
            original_len = len(db.get("invoices", []))
            db["invoices"] = [
                inv for inv in db.get("invoices", [])
                if inv.get("invoice_number") != invoice_number
            ]
            if len(db["invoices"]) < original_len:
                self._write_db(db)
                return True
            return False
        except Exception as e:
            print(f"Error deleting invoice: {e}")
            return False

    def search_invoices(self, query: str) -> list:
        """Search invoices by number, customer name, or mobile."""
        query_lower = query.lower().strip()
        if not query_lower:
            return self.get_all_invoices()
        results = []
        for inv in self.get_all_invoices():
            if (
                query_lower in inv.get("invoice_number", "").lower()
                or query_lower in inv.get("customer", {}).get("name", "").lower()
                or query_lower in inv.get("customer", {}).get("mobile", "").lower()
            ):
                results.append(inv)
        return results

    # ── Settings ──────────────────────────────────────────────────────────────

    def get_settings(self) -> dict:
        """Load application/seller settings."""
        if not self.SETTINGS_FILE.exists():
            return {}
        try:
            with open(self.SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def save_settings(self, settings: dict) -> bool:
        """Persist application/seller settings."""
        try:
            with open(self.SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False
