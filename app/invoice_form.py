"""
Invoice Form Widget - Create and edit invoices
"""

import math
from datetime import date, datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QFormLayout,
    QLabel, QLineEdit, QDateEdit, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QGroupBox,
    QDoubleSpinBox, QSpinBox, QAbstractItemView, QFrame,
    QSizePolicy, QScrollArea, QSplitter
)
from PyQt5.QtCore import Qt, QDate, pyqtSignal, QSize
from PyQt5.QtGui import QFont, QColor, QIcon

from app.styles import PRIMARY, ACCENT, WHITE, LIGHT_BLUE, BORDER, LIGHT_GREY, SUCCESS


class NumericTableItem(QTableWidgetItem):
    """Table item that sorts numerically."""
    def __lt__(self, other):
        try:
            return float(self.text().replace(",", "").replace("₹", "").strip()) < \
                   float(other.text().replace(",", "").replace("₹", "").strip())
        except ValueError:
            return super().__lt__(other)


class InvoiceFormWidget(QWidget):
    """Main invoice creation / editing form."""

    invoice_saved = pyqtSignal(dict)

    ITEM_COLUMNS = ["#", "Item Name", "Qty", "Rate (₹)", "GST %", "GST Amt (₹)", "Total (₹)", "Action"]
    COL_IDX      = 0
    COL_NAME     = 1
    COL_QTY      = 2
    COL_RATE     = 3
    COL_GST_PCT  = 4
    COL_GST_AMT  = 5
    COL_TOTAL    = 6
    COL_ACTION   = 7

    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self._editing_invoice_number = None
        self._build_ui()
        self.new_invoice()

    # ── UI Construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(12)

        # Top toolbar
        root.addWidget(self._build_toolbar())

        # Split: left = form fields, right = totals
        splitter = QSplitter(Qt.Vertical)
        splitter.addWidget(self._build_header_section())
        splitter.addWidget(self._build_items_section())
        splitter.addWidget(self._build_totals_section())
        splitter.setSizes([230, 350, 140])
        root.addWidget(splitter, 1)

    def _build_toolbar(self):
        frame = QFrame()
        frame.setObjectName("card")
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(8)

        title = QLabel("🧾  Invoice")
        title.setObjectName("sectionHeader")
        layout.addWidget(title)
        layout.addStretch()

        buttons = [
            ("🆕  New",       "btnOutline",  self.new_invoice),
            ("💾  Save",      "btnPrimary",  self.save_invoice),
            ("🖨  Print",     "btnOutline",  self.print_invoice),
            ("📄  Export PDF","btnSuccess",  self.export_pdf),
            ("🗑  Clear",     "btnDanger",   self.clear_form),
        ]
        for text, obj_name, slot in buttons:
            btn = QPushButton(text)
            btn.setObjectName(obj_name)
            btn.clicked.connect(slot)
            layout.addWidget(btn)

        return frame

    def _build_header_section(self):
        frame = QFrame()
        frame.setObjectName("card")
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(20)

        # ── Invoice Meta ──
        meta_group = QGroupBox("Invoice Details")
        meta_grid = QGridLayout(meta_group)
        meta_grid.setSpacing(8)

        self.inv_no_edit = QLineEdit()
        self.inv_no_edit.setReadOnly(True)
        self.inv_no_edit.setPlaceholderText("Auto-generated")

        self.inv_date_edit = QDateEdit()
        self.inv_date_edit.setCalendarPopup(True)
        self.inv_date_edit.setDate(QDate.currentDate())
        self.inv_date_edit.setDisplayFormat("dd-MM-yyyy")

        self.due_date_edit = QDateEdit()
        self.due_date_edit.setCalendarPopup(True)
        self.due_date_edit.setDate(QDate.currentDate())
        self.due_date_edit.setDisplayFormat("dd-MM-yyyy")

        meta_grid.addWidget(QLabel("Invoice No:"), 0, 0)
        meta_grid.addWidget(self.inv_no_edit, 0, 1)
        meta_grid.addWidget(QLabel("Invoice Date:"), 1, 0)
        meta_grid.addWidget(self.inv_date_edit, 1, 1)
        meta_grid.addWidget(QLabel("Due Date:"), 2, 0)
        meta_grid.addWidget(self.due_date_edit, 2, 1)
        meta_grid.setColumnStretch(1, 1)

        # ── Customer Details ──
        cust_group = QGroupBox("Customer Details")
        cust_grid = QGridLayout(cust_group)
        cust_grid.setSpacing(8)

        self.cust_name   = QLineEdit(); self.cust_name.setPlaceholderText("Customer Name *")
        self.cust_addr   = QLineEdit(); self.cust_addr.setPlaceholderText("Address")
        self.cust_mobile = QLineEdit(); self.cust_mobile.setPlaceholderText("Mobile Number")
        self.cust_gstin  = QLineEdit(); self.cust_gstin.setPlaceholderText("GSTIN (optional)")

        cust_grid.addWidget(QLabel("Name *:"),    0, 0); cust_grid.addWidget(self.cust_name, 0, 1, 1, 3)
        cust_grid.addWidget(QLabel("Address:"),   1, 0); cust_grid.addWidget(self.cust_addr, 1, 1, 1, 3)
        cust_grid.addWidget(QLabel("Mobile:"),    2, 0); cust_grid.addWidget(self.cust_mobile, 2, 1)
        cust_grid.addWidget(QLabel("GSTIN:"),     2, 2); cust_grid.addWidget(self.cust_gstin, 2, 3)
        cust_grid.setColumnStretch(1, 2)
        cust_grid.setColumnStretch(3, 2)

        layout.addWidget(meta_group, 1)
        layout.addWidget(cust_group, 2)
        return frame

    def _build_items_section(self):
        frame = QFrame()
        frame.setObjectName("card")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        # Header row
        hdr = QHBoxLayout()
        lbl = QLabel("Line Items")
        lbl.setFont(QFont("Segoe UI", 12, QFont.Bold))
        lbl.setStyleSheet(f"color: {PRIMARY};")
        hdr.addWidget(lbl)
        hdr.addStretch()
        add_btn = QPushButton("➕  Add Item")
        add_btn.setObjectName("btnPrimary")
        add_btn.clicked.connect(self._add_empty_row)
        hdr.addWidget(add_btn)
        layout.addLayout(hdr)

        # Table
        self.items_table = QTableWidget(0, len(self.ITEM_COLUMNS))
        self.items_table.setHorizontalHeaderLabels(self.ITEM_COLUMNS)
        self.items_table.setAlternatingRowColors(True)
        self.items_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.items_table.setEditTriggers(QAbstractItemView.AllEditTriggers)
        self.items_table.verticalHeader().setVisible(False)
        self.items_table.setShowGrid(True)
        self.items_table.setSortingEnabled(False)
        self.items_table.setMinimumHeight(180)

        hh = self.items_table.horizontalHeader()
        hh.setSectionResizeMode(self.COL_IDX,    QHeaderView.Fixed);        self.items_table.setColumnWidth(self.COL_IDX, 35)
        hh.setSectionResizeMode(self.COL_NAME,   QHeaderView.Stretch)
        hh.setSectionResizeMode(self.COL_QTY,    QHeaderView.Fixed);        self.items_table.setColumnWidth(self.COL_QTY, 60)
        hh.setSectionResizeMode(self.COL_RATE,   QHeaderView.Fixed);        self.items_table.setColumnWidth(self.COL_RATE, 100)
        hh.setSectionResizeMode(self.COL_GST_PCT,QHeaderView.Fixed);        self.items_table.setColumnWidth(self.COL_GST_PCT, 70)
        hh.setSectionResizeMode(self.COL_GST_AMT,QHeaderView.Fixed);        self.items_table.setColumnWidth(self.COL_GST_AMT, 100)
        hh.setSectionResizeMode(self.COL_TOTAL,  QHeaderView.Fixed);        self.items_table.setColumnWidth(self.COL_TOTAL, 110)
        hh.setSectionResizeMode(self.COL_ACTION, QHeaderView.Fixed);        self.items_table.setColumnWidth(self.COL_ACTION, 60)

        self.items_table.cellChanged.connect(self._on_cell_changed)
        layout.addWidget(self.items_table)
        return frame

    def _build_totals_section(self):
        frame = QFrame()
        frame.setObjectName("card")
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(20)

        # Notes
        notes_group = QGroupBox("Notes / Terms")
        notes_layout = QVBoxLayout(notes_group)
        self.notes_edit = QLineEdit()
        self.notes_edit.setPlaceholderText("Optional notes for this invoice...")
        notes_layout.addWidget(self.notes_edit)
        layout.addWidget(notes_group, 2)

        # Totals
        totals_frame = QFrame()
        totals_frame.setStyleSheet(
            f"background: {LIGHT_BLUE}; border-radius: 8px; border: 1px solid {BORDER};"
        )
        tl = QGridLayout(totals_frame)
        tl.setSpacing(6)
        tl.setContentsMargins(16, 12, 16, 12)

        def make_lbl(text, bold=False, color=PRIMARY):
            l = QLabel(text)
            if bold:
                l.setFont(QFont("Segoe UI", 11, QFont.Bold))
                l.setStyleSheet(f"color: {color};")
            else:
                l.setStyleSheet(f"color: {color}; font-size: 12px;")
            return l

        def make_val(bold=False):
            l = QLabel("₹ 0.00")
            l.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if bold:
                l.setFont(QFont("Segoe UI", 13, QFont.Bold))
                l.setStyleSheet(f"color: {PRIMARY};")
            else:
                l.setStyleSheet("font-size: 12px;")
            return l

        self.subtotal_lbl   = make_val()
        self.total_gst_lbl  = make_val()
        self.round_off_lbl  = make_val()
        self.grand_total_lbl= make_val(bold=True)

        tl.addWidget(make_lbl("Subtotal:"),    0, 0); tl.addWidget(self.subtotal_lbl,    0, 1)
        tl.addWidget(make_lbl("Total GST:"),   1, 0); tl.addWidget(self.total_gst_lbl,   1, 1)
        tl.addWidget(make_lbl("Round Off:"),   2, 0); tl.addWidget(self.round_off_lbl,   2, 1)

        sep = QFrame(); sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"color: {PRIMARY}; background: {PRIMARY}; max-height: 2px;")
        tl.addWidget(sep, 3, 0, 1, 2)

        tl.addWidget(make_lbl("GRAND TOTAL:", bold=True), 4, 0)
        tl.addWidget(self.grand_total_lbl, 4, 1)
        tl.setColumnStretch(0, 1)

        layout.addWidget(totals_frame, 1)
        return frame

    # ── Row Management ────────────────────────────────────────────────────────

    def _add_empty_row(self, data=None):
        """Append a new row, optionally pre-filled with data dict."""
        self.items_table.cellChanged.disconnect(self._on_cell_changed)
        row = self.items_table.rowCount()
        self.items_table.insertRow(row)

        # Serial number
        idx_item = QTableWidgetItem(str(row + 1))
        idx_item.setFlags(Qt.ItemIsEnabled)
        idx_item.setTextAlignment(Qt.AlignCenter)
        self.items_table.setItem(row, self.COL_IDX, idx_item)

        # Name
        name_item = QTableWidgetItem(data.get("name", "") if data else "")
        self.items_table.setItem(row, self.COL_NAME, name_item)

        # Qty
        qty_item = QTableWidgetItem(str(data.get("qty", 1) if data else 1))
        qty_item.setTextAlignment(Qt.AlignCenter)
        self.items_table.setItem(row, self.COL_QTY, qty_item)

        # Rate
        rate_item = QTableWidgetItem(str(data.get("rate", 0.0) if data else 0.0))
        rate_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.items_table.setItem(row, self.COL_RATE, rate_item)

        # GST %
        gst_item = QTableWidgetItem(str(data.get("gst_pct", 18) if data else 18))
        gst_item.setTextAlignment(Qt.AlignCenter)
        self.items_table.setItem(row, self.COL_GST_PCT, gst_item)

        # GST Amount (read-only)
        gst_amt_item = QTableWidgetItem("0.00")
        gst_amt_item.setFlags(Qt.ItemIsEnabled)
        gst_amt_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        gst_amt_item.setForeground(QColor(ACCENT))
        self.items_table.setItem(row, self.COL_GST_AMT, gst_amt_item)

        # Total (read-only)
        total_item = QTableWidgetItem("0.00")
        total_item.setFlags(Qt.ItemIsEnabled)
        total_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        total_item.setForeground(QColor(PRIMARY))
        self.items_table.setItem(row, self.COL_TOTAL, total_item)

        # Delete button
        del_btn = QPushButton("🗑")
        del_btn.setObjectName("btnDanger")
        del_btn.setFixedSize(QSize(40, 28))
        del_btn.setToolTip("Remove this item")
        del_btn.clicked.connect(lambda _, r=row: self._delete_row(r))
        self.items_table.setCellWidget(row, self.COL_ACTION, del_btn)

        self.items_table.cellChanged.connect(self._on_cell_changed)

        if data:
            self._recalculate_row(row)
        self._update_totals()

    def _delete_row(self, row):
        """Delete a row and renumber remaining rows."""
        self.items_table.removeRow(row)
        for r in range(self.items_table.rowCount()):
            # Renumber
            if self.items_table.item(r, self.COL_IDX):
                self.items_table.item(r, self.COL_IDX).setText(str(r + 1))
            # Reconnect delete button
            btn = self.items_table.cellWidget(r, self.COL_ACTION)
            if btn:
                try:
                    btn.clicked.disconnect()
                except Exception:
                    pass
                btn.clicked.connect(lambda _, rr=r: self._delete_row(rr))
        self._update_totals()

    # ── Calculations ──────────────────────────────────────────────────────────

    def _on_cell_changed(self, row, col):
        if col in (self.COL_QTY, self.COL_RATE, self.COL_GST_PCT):
            self._recalculate_row(row)
            self._update_totals()

    def _recalculate_row(self, row):
        """Recalculate GST amount and total for a row."""
        try:
            qty     = float(self.items_table.item(row, self.COL_QTY).text() or 0)
            rate    = float(self.items_table.item(row, self.COL_RATE).text() or 0)
            gst_pct = float(self.items_table.item(row, self.COL_GST_PCT).text() or 0)
        except (AttributeError, ValueError):
            return

        base    = qty * rate
        gst_amt = round(base * gst_pct / 100, 2)
        total   = round(base + gst_amt, 2)

        self.items_table.cellChanged.disconnect(self._on_cell_changed)
        self.items_table.item(row, self.COL_GST_AMT).setText(f"{gst_amt:.2f}")
        self.items_table.item(row, self.COL_TOTAL).setText(f"{total:.2f}")
        self.items_table.cellChanged.connect(self._on_cell_changed)

    def _update_totals(self):
        """Update subtotal, GST total, round-off, and grand total labels."""
        subtotal  = 0.0
        total_gst = 0.0
        for row in range(self.items_table.rowCount()):
            try:
                total   = float(self.items_table.item(row, self.COL_TOTAL).text() or 0)
                gst_amt = float(self.items_table.item(row, self.COL_GST_AMT).text() or 0)
                subtotal  += total - gst_amt
                total_gst += gst_amt
            except (AttributeError, ValueError):
                pass

        gross     = subtotal + total_gst
        rounded   = round(gross)
        round_off = round(rounded - gross, 2)

        self.subtotal_lbl.setText(f"₹ {subtotal:,.2f}")
        self.total_gst_lbl.setText(f"₹ {total_gst:,.2f}")
        self.round_off_lbl.setText(f"₹ {round_off:+.2f}")
        self.grand_total_lbl.setText(f"₹ {rounded:,.2f}")

    # ── Invoice Data <-> Form ─────────────────────────────────────────────────

    def _collect_invoice_data(self) -> dict | None:
        """Validate and collect all form data into a dict."""
        cust_name = self.cust_name.text().strip()
        if not cust_name:
            QMessageBox.warning(self, "Validation", "Customer Name is required.")
            return None

        if self.items_table.rowCount() == 0:
            QMessageBox.warning(self, "Validation", "Please add at least one item.")
            return None

        items = []
        for row in range(self.items_table.rowCount()):
            try:
                name    = (self.items_table.item(row, self.COL_NAME).text() or "").strip()
                qty     = float(self.items_table.item(row, self.COL_QTY).text() or 0)
                rate    = float(self.items_table.item(row, self.COL_RATE).text() or 0)
                gst_pct = float(self.items_table.item(row, self.COL_GST_PCT).text() or 0)
                gst_amt = float(self.items_table.item(row, self.COL_GST_AMT).text() or 0)
                total   = float(self.items_table.item(row, self.COL_TOTAL).text() or 0)
            except (AttributeError, ValueError):
                QMessageBox.warning(self, "Validation",
                    f"Row {row+1} has invalid numeric values.")
                return None

            if not name:
                QMessageBox.warning(self, "Validation",
                    f"Row {row+1}: Item name cannot be empty.")
                return None

            items.append({
                "name": name, "qty": qty, "rate": rate,
                "gst_pct": gst_pct, "gst_amount": gst_amt, "total": total
            })

        # Totals
        subtotal   = sum(i["total"] - i["gst_amount"] for i in items)
        total_gst  = sum(i["gst_amount"] for i in items)
        gross      = subtotal + total_gst
        rounded    = round(gross)
        round_off  = round(rounded - gross, 2)

        return {
            "invoice_number": self._editing_invoice_number or self.inv_no_edit.text(),
            "invoice_date":   self.inv_date_edit.date().toString("dd-MM-yyyy"),
            "due_date":       self.due_date_edit.date().toString("dd-MM-yyyy"),
            "notes":          self.notes_edit.text().strip(),
            "customer": {
                "name":    cust_name,
                "address": self.cust_addr.text().strip(),
                "mobile":  self.cust_mobile.text().strip(),
                "gstin":   self.cust_gstin.text().strip(),
            },
            "items": items,
            "totals": {
                "subtotal":    round(subtotal, 2),
                "total_gst":   round(total_gst, 2),
                "round_off":   round_off,
                "grand_total": rounded,
            }
        }

    def load_invoice(self, invoice_data: dict):
        """Populate the form from a saved invoice dict."""
        self.clear_form(silent=True)
        self._editing_invoice_number = invoice_data.get("invoice_number")

        self.inv_no_edit.setText(invoice_data.get("invoice_number", ""))

        inv_date = invoice_data.get("invoice_date", "")
        if inv_date:
            self.inv_date_edit.setDate(
                QDate.fromString(inv_date, "dd-MM-yyyy") or QDate.currentDate()
            )
        due_date = invoice_data.get("due_date", "")
        if due_date:
            self.due_date_edit.setDate(
                QDate.fromString(due_date, "dd-MM-yyyy") or QDate.currentDate()
            )

        cust = invoice_data.get("customer", {})
        self.cust_name.setText(cust.get("name", ""))
        self.cust_addr.setText(cust.get("address", ""))
        self.cust_mobile.setText(cust.get("mobile", ""))
        self.cust_gstin.setText(cust.get("gstin", ""))
        self.notes_edit.setText(invoice_data.get("notes", ""))

        for item in invoice_data.get("items", []):
            self._add_empty_row(data=item)

        self._update_totals()

    # ── Actions (toolbar buttons) ─────────────────────────────────────────────

    def new_invoice(self):
        """Prepare form for a fresh invoice."""
        self.clear_form(silent=True)
        next_no = self.db.get_next_invoice_number()
        self.inv_no_edit.setText(next_no)
        self._editing_invoice_number = None
        self._add_empty_row()

    def clear_form(self, silent=False):
        """Reset the form."""
        if not silent:
            reply = QMessageBox.question(
                self, "Clear Form",
                "Are you sure you want to clear the form? Unsaved changes will be lost.",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply != QMessageBox.Yes:
                return

        self.items_table.cellChanged.disconnect(self._on_cell_changed)
        self.items_table.setRowCount(0)
        self.items_table.cellChanged.connect(self._on_cell_changed)

        self.inv_no_edit.clear()
        self.inv_date_edit.setDate(QDate.currentDate())
        self.due_date_edit.setDate(QDate.currentDate())
        self.cust_name.clear()
        self.cust_addr.clear()
        self.cust_mobile.clear()
        self.cust_gstin.clear()
        self.notes_edit.clear()
        self._editing_invoice_number = None
        self._update_totals()

    def save_invoice(self):
        """Validate and save invoice to database."""
        data = self._collect_invoice_data()
        if data is None:
            return

        if self.db.save_invoice(data):
            QMessageBox.information(self, "Saved",
                f"Invoice {data['invoice_number']} saved successfully!")
            self._editing_invoice_number = data["invoice_number"]
            self.invoice_saved.emit(data)
        else:
            QMessageBox.critical(self, "Error", "Failed to save invoice.")

    def print_invoice(self):
        """Export to PDF then open it for printing."""
        data = self._collect_invoice_data()
        if data is None:
            return
        self._do_pdf_export(data, open_after=True, print_mode=True)

    def export_pdf(self):
        """Export invoice to PDF."""
        data = self._collect_invoice_data()
        if data is None:
            return
        self._do_pdf_export(data, open_after=True, print_mode=False)

    def _do_pdf_export(self, data, open_after=True, print_mode=False):
        """Generate PDF using PDFGenerator."""
        from app.pdf_generator import PDFGenerator
        import subprocess
        import os

        seller = self.db.get_settings()
        gen    = PDFGenerator()
        try:
            path = gen.generate(data, seller)
            msg_text = f"PDF saved:\n{path}"
            if open_after:
                os.startfile(path) if hasattr(os, "startfile") else \
                    subprocess.Popen(["xdg-open", path])
            QMessageBox.information(self, "PDF Exported", msg_text)
        except Exception as e:
            QMessageBox.critical(self, "PDF Error", f"Could not generate PDF:\n{e}")
