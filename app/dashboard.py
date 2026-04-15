"""
Dashboard Widget - Summary stats and quick actions
"""

from datetime import datetime, date
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QScrollArea, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor

from app.styles import PRIMARY, ACCENT, WHITE, LIGHT_BLUE, LIGHT_GREY, BORDER, SUCCESS, TEXT_MUTED


class StatCard(QFrame):
    """A single statistic card widget."""

    def __init__(self, title, value, icon, color=PRIMARY, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setMinimumWidth(160)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(6)

        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"font-size: 26px;")
        layout.addWidget(icon_lbl)

        self.value_lbl = QLabel(str(value))
        self.value_lbl.setObjectName("statValue")
        self.value_lbl.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {color};")
        layout.addWidget(self.value_lbl)

        title_lbl = QLabel(title)
        title_lbl.setObjectName("statLabel")
        title_lbl.setStyleSheet(f"font-size: 11px; color: {TEXT_MUTED};")
        layout.addWidget(title_lbl)

    def set_value(self, value):
        self.value_lbl.setText(str(value))


class DashboardWidget(QWidget):
    """Dashboard page with summary stats."""

    new_invoice_requested = pyqtSignal()
    open_invoice_requested = pyqtSignal(dict)

    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(16)

        # Welcome header
        hdr = QHBoxLayout()
        title = QLabel("📊  Dashboard")
        title.setObjectName("sectionHeader")
        hdr.addWidget(title)
        hdr.addStretch()

        today = datetime.now().strftime("%A, %d %B %Y")
        date_lbl = QLabel(today)
        date_lbl.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 12px;")
        hdr.addWidget(date_lbl)

        new_btn = QPushButton("🆕  New Invoice")
        new_btn.setObjectName("btnPrimary")
        new_btn.clicked.connect(self.new_invoice_requested)
        hdr.addWidget(new_btn)
        root.addLayout(hdr)

        # Stat Cards Row
        cards_frame = QFrame()
        cards_layout = QHBoxLayout(cards_frame)
        cards_layout.setSpacing(14)
        cards_layout.setContentsMargins(0, 0, 0, 0)

        self.card_total_inv = StatCard("Total Invoices",     "0",      "🧾", PRIMARY)
        self.card_today     = StatCard("Today's Invoices",   "0",      "📅", ACCENT)
        self.card_revenue   = StatCard("Total Revenue",      "₹ 0",    "💰", SUCCESS)
        self.card_month     = StatCard("This Month Revenue", "₹ 0",    "📈", "#8E44AD")

        for card in [self.card_total_inv, self.card_today, self.card_revenue, self.card_month]:
            cards_layout.addWidget(card)
        root.addWidget(cards_frame)

        # Recent Invoices
        recent_frame = QFrame()
        recent_frame.setObjectName("card")
        recent_layout = QVBoxLayout(recent_frame)
        recent_layout.setContentsMargins(16, 14, 16, 14)
        recent_layout.setSpacing(10)

        rec_hdr = QHBoxLayout()
        rec_title = QLabel("Recent Invoices")
        rec_title.setFont(QFont("Segoe UI", 13, QFont.Bold))
        rec_title.setStyleSheet(f"color: {PRIMARY};")
        rec_hdr.addWidget(rec_title)
        rec_hdr.addStretch()
        recent_layout.addLayout(rec_hdr)

        self.recent_table = QTableWidget(0, 5)
        self.recent_table.setHorizontalHeaderLabels(
            ["Invoice No", "Date", "Customer", "Grand Total", "Action"])
        self.recent_table.setAlternatingRowColors(True)
        self.recent_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.recent_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.recent_table.verticalHeader().setVisible(False)
        self.recent_table.setMaximumHeight(280)

        hh = self.recent_table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Fixed);  self.recent_table.setColumnWidth(0, 140)
        hh.setSectionResizeMode(1, QHeaderView.Fixed);  self.recent_table.setColumnWidth(1, 100)
        hh.setSectionResizeMode(2, QHeaderView.Stretch)
        hh.setSectionResizeMode(3, QHeaderView.Fixed);  self.recent_table.setColumnWidth(3, 130)
        hh.setSectionResizeMode(4, QHeaderView.Fixed);  self.recent_table.setColumnWidth(4, 100)

        recent_layout.addWidget(self.recent_table)
        root.addWidget(recent_frame, 1)

        # Quick actions
        qa_frame = QFrame()
        qa_frame.setObjectName("card")
        qa_layout = QHBoxLayout(qa_frame)
        qa_layout.setContentsMargins(16, 12, 16, 12)
        qa_layout.setSpacing(14)

        qa_title = QLabel("⚡ Quick Actions:")
        qa_title.setFont(QFont("Segoe UI", 11, QFont.Bold))
        qa_title.setStyleSheet(f"color: {PRIMARY};")
        qa_layout.addWidget(qa_title)

        actions = [
            ("🆕 New Invoice",   "btnPrimary",  self.new_invoice_requested),
        ]
        for text, obj, slot in actions:
            btn = QPushButton(text)
            btn.setObjectName(obj)
            btn.clicked.connect(slot)
            qa_layout.addWidget(btn)
        qa_layout.addStretch()
        root.addWidget(qa_frame)

    def refresh(self):
        """Reload all stats from the database."""
        invoices = self.db.get_all_invoices()
        today_str = datetime.now().strftime("%d-%m-%Y")
        month_str = datetime.now().strftime("%m-%Y")

        total_rev   = 0.0
        month_rev   = 0.0
        today_count = 0

        for inv in invoices:
            grand = float(inv.get("totals", {}).get("grand_total", 0))
            total_rev += grand
            inv_date = inv.get("invoice_date", "")
            if inv_date == today_str:
                today_count += 1
            if len(inv_date) >= 7 and inv_date[3:] == month_str[0:]:
                # month check: dd-MM-YYYY → month in positions 3-5
                if inv_date[3:5] == month_str[0:2] and inv_date[6:] == month_str[3:]:
                    month_rev += grand

        self.card_total_inv.set_value(str(len(invoices)))
        self.card_today.set_value(str(today_count))
        self.card_revenue.set_value(f"₹ {total_rev:,.0f}")
        self.card_month.set_value(f"₹ {month_rev:,.0f}")

        # Recent 10
        self.recent_table.setRowCount(0)
        for inv in invoices[:10]:
            row = self.recent_table.rowCount()
            self.recent_table.insertRow(row)

            inv_no  = inv.get("invoice_number", "")
            date_s  = inv.get("invoice_date", "")
            cust    = inv.get("customer", {}).get("name", "")
            grand   = inv.get("totals", {}).get("grand_total", 0)

            def c(text, align=Qt.AlignLeft | Qt.AlignVCenter):
                item = QTableWidgetItem(str(text))
                item.setTextAlignment(align)
                return item

            self.recent_table.setItem(row, 0, c(inv_no, Qt.AlignCenter))
            self.recent_table.setItem(row, 1, c(date_s, Qt.AlignCenter))
            self.recent_table.setItem(row, 2, c(cust))

            amt_item = QTableWidgetItem(f"₹ {float(grand):,.2f}")
            amt_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            amt_item.setForeground(QColor(PRIMARY))
            amt_item.setFont(QFont("Segoe UI", 10, QFont.Bold))
            self.recent_table.setItem(row, 3, amt_item)

            open_btn = QPushButton("📂 Open")
            open_btn.setFixedHeight(26)
            open_btn.setStyleSheet(f"""
                QPushButton {{ background: {PRIMARY}; color: white; border-radius: 4px;
                               font-size: 11px; padding: 2px 8px; }}
                QPushButton:hover {{ background: #2A5298; }}
            """)
            open_btn.clicked.connect(lambda _, i=inv: self.open_invoice_requested.emit(i))
            self.recent_table.setCellWidget(row, 4, open_btn)
