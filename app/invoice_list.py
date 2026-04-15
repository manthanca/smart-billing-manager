"""
Invoice List Widget - Browse, search, open, delete invoices
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView, QMessageBox, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QColor, QIcon

from app.styles import PRIMARY, ACCENT, WHITE, LIGHT_GREY, BORDER, SUCCESS


class InvoiceListWidget(QWidget):
    """Displays all saved invoices with search, open, and delete actions."""

    open_invoice_requested = pyqtSignal(dict)

    COLS = ["Invoice No", "Date", "Customer", "Mobile", "Grand Total (₹)", "Saved At", "Actions"]

    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(12)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("📋  Saved Invoices")
        title.setObjectName("sectionHeader")
        hdr.addWidget(title)
        hdr.addStretch()

        self.search_bar = QLineEdit()
        self.search_bar.setObjectName("searchBar")
        self.search_bar.setPlaceholderText("🔍  Search by invoice no, name, or mobile…")
        self.search_bar.setFixedWidth(320)
        self.search_bar.textChanged.connect(self._on_search)
        hdr.addWidget(self.search_bar)

        refresh_btn = QPushButton("🔄  Refresh")
        refresh_btn.setObjectName("btnOutline")
        refresh_btn.clicked.connect(self.refresh)
        hdr.addWidget(refresh_btn)

        root.addLayout(hdr)

        # Stats row
        self.stats_label = QLabel()
        self.stats_label.setStyleSheet(f"color: {PRIMARY}; font-size: 12px;")
        root.addWidget(self.stats_label)

        # Table
        self.table = QTableWidget(0, len(self.COLS))
        self.table.setHorizontalHeaderLabels(self.COLS)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True)
        self.table.setSortingEnabled(True)

        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Fixed);         self.table.setColumnWidth(0, 140)
        hh.setSectionResizeMode(1, QHeaderView.Fixed);         self.table.setColumnWidth(1, 100)
        hh.setSectionResizeMode(2, QHeaderView.Stretch)
        hh.setSectionResizeMode(3, QHeaderView.Fixed);         self.table.setColumnWidth(3, 120)
        hh.setSectionResizeMode(4, QHeaderView.Fixed);         self.table.setColumnWidth(4, 130)
        hh.setSectionResizeMode(5, QHeaderView.Fixed);         self.table.setColumnWidth(5, 150)
        hh.setSectionResizeMode(6, QHeaderView.Fixed);         self.table.setColumnWidth(6, 140)

        self.table.doubleClicked.connect(self._open_selected)
        root.addWidget(self.table, 1)

        # Bottom bar
        bottom = QHBoxLayout()
        self.total_label = QLabel()
        self.total_label.setStyleSheet(f"color: {PRIMARY}; font-weight: bold; font-size: 13px;")
        bottom.addWidget(self.total_label)
        bottom.addStretch()

        open_btn = QPushButton("📂  Open Selected")
        open_btn.setObjectName("btnPrimary")
        open_btn.clicked.connect(self._open_selected)

        del_btn = QPushButton("🗑  Delete Selected")
        del_btn.setObjectName("btnDanger")
        del_btn.clicked.connect(self._delete_selected)

        bottom.addWidget(open_btn)
        bottom.addWidget(del_btn)
        root.addLayout(bottom)

    def refresh(self):
        """Reload invoice list from database."""
        query = self.search_bar.text().strip() if hasattr(self, "search_bar") else ""
        self._load_invoices(query)

    def _on_search(self, text):
        self._load_invoices(text.strip())

    def _load_invoices(self, query=""):
        if query:
            invoices = self.db.search_invoices(query)
        else:
            invoices = self.db.get_all_invoices()

        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)

        total_amount = 0.0
        for inv in invoices:
            row = self.table.rowCount()
            self.table.insertRow(row)

            inv_no    = inv.get("invoice_number", "")
            inv_date  = inv.get("invoice_date", "")
            cust      = inv.get("customer", {})
            cust_name = cust.get("name", "")
            mobile    = cust.get("mobile", "")
            grand     = inv.get("totals", {}).get("grand_total", 0)
            saved_at  = inv.get("saved_at", "")[:16].replace("T", " ")

            total_amount += float(grand)

            def cell(text, align=Qt.AlignLeft | Qt.AlignVCenter, bold=False):
                item = QTableWidgetItem(str(text))
                item.setTextAlignment(align)
                if bold:
                    item.setFont(QFont("Segoe UI", 10, QFont.Bold))
                return item

            self.table.setItem(row, 0, cell(inv_no, Qt.AlignCenter, bold=True))
            self.table.setItem(row, 1, cell(inv_date, Qt.AlignCenter))
            self.table.setItem(row, 2, cell(cust_name))
            self.table.setItem(row, 3, cell(mobile, Qt.AlignCenter))

            amt_item = QTableWidgetItem(f"₹ {float(grand):,.2f}")
            amt_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            amt_item.setForeground(QColor(PRIMARY))
            amt_item.setFont(QFont("Segoe UI", 10, QFont.Bold))
            self.table.setItem(row, 4, amt_item)

            self.table.setItem(row, 5, cell(saved_at, Qt.AlignCenter))

            # Action buttons
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(4, 2, 4, 2)
            action_layout.setSpacing(4)

            open_btn = QPushButton("📂 Open")
            open_btn.setObjectName("btnPrimary")
            open_btn.setFixedHeight(26)
            open_btn.setStyleSheet(f"""
                QPushButton {{ background: {PRIMARY}; color: white; border-radius: 4px;
                               font-size: 11px; padding: 2px 8px; }}
                QPushButton:hover {{ background: #2A5298; }}
            """)
            open_btn.clicked.connect(lambda _, i=inv: self._emit_open(i))

            pdf_btn = QPushButton("📄 PDF")
            pdf_btn.setObjectName("btnSuccess")
            pdf_btn.setFixedHeight(26)
            pdf_btn.setStyleSheet(f"""
                QPushButton {{ background: {SUCCESS}; color: white; border-radius: 4px;
                               font-size: 11px; padding: 2px 8px; }}
                QPushButton:hover {{ background: #2ECC71; }}
            """)
            pdf_btn.clicked.connect(lambda _, i=inv: self._export_pdf(i))

            action_layout.addWidget(open_btn)
            action_layout.addWidget(pdf_btn)
            self.table.setCellWidget(row, 6, action_widget)

        self.table.setSortingEnabled(True)
        count = self.table.rowCount()
        self.stats_label.setText(
            f"Showing <b>{count}</b> invoice{'s' if count != 1 else ''}"
        )
        self.total_label.setText(f"Total Revenue: ₹ {total_amount:,.2f}")

    def _emit_open(self, invoice_data: dict):
        self.open_invoice_requested.emit(invoice_data)

    def _open_selected(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "No Selection", "Please select an invoice to open.")
            return
        inv_no = self.table.item(row, 0).text()
        inv = self.db.get_invoice_by_number(inv_no)
        if inv:
            self._emit_open(inv)

    def _delete_selected(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "No Selection", "Please select an invoice to delete.")
            return
        inv_no = self.table.item(row, 0).text()
        cust   = self.table.item(row, 2).text()

        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete invoice <b>{inv_no}</b> for <b>{cust}</b>?<br>"
            "This action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            if self.db.delete_invoice(inv_no):
                QMessageBox.information(self, "Deleted",
                    f"Invoice {inv_no} deleted successfully.")
                self.refresh()
            else:
                QMessageBox.critical(self, "Error", "Failed to delete the invoice.")

    def _export_pdf(self, invoice_data: dict):
        from app.pdf_generator import PDFGenerator
        import os
        seller = self.db.get_settings()
        gen    = PDFGenerator()
        try:
            path = gen.generate(invoice_data, seller)
            os.startfile(path) if hasattr(os, "startfile") else None
            QMessageBox.information(self, "PDF Exported", f"PDF saved:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "PDF Error", f"Could not generate PDF:\n{e}")
