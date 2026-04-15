"""
Main Window - Smart Billing Manager
Central application window with sidebar navigation.
"""

import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget, QStatusBar,
    QSizePolicy, QSpacerItem, QMessageBox
)
from PyQt5.QtCore import Qt, QSize, QTimer
from PyQt5.QtGui import QFont, QIcon, QColor, QPalette

from app.styles import APP_STYLESHEET, PRIMARY, ACCENT, WHITE
from app.database import DatabaseManager
from app.dashboard import DashboardWidget
from app.invoice_form import InvoiceFormWidget
from app.invoice_list import InvoiceListWidget
from app.settings_dialog import SettingsDialog


class SidebarButton(QPushButton):
    """A checkable sidebar navigation button."""
    def __init__(self, icon_text, label, parent=None):
        super().__init__(f"  {icon_text}  {label}", parent)
        self.setObjectName("sideBtn")
        self.setCheckable(True)
        self.setMinimumHeight(44)
        self.setFont(QFont("Segoe UI", 12))
        self.setCursor(Qt.PointingHandCursor)


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.setWindowTitle("Smart Billing Manager")
        self.setMinimumSize(1100, 720)
        self.resize(1280, 800)
        self.setStyleSheet(APP_STYLESHEET)
        self._build_ui()
        self._connect_signals()
        self._nav_to(0)

    # ── UI Construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        main_layout.addWidget(self._build_sidebar())

        # Content area
        self.stack = QStackedWidget()
        self.dashboard_widget = DashboardWidget(self.db)
        self.invoice_form     = InvoiceFormWidget(self.db)
        self.invoice_list     = InvoiceListWidget(self.db)

        self.stack.addWidget(self.dashboard_widget)   # index 0
        self.stack.addWidget(self.invoice_form)       # index 1
        self.stack.addWidget(self.invoice_list)       # index 2

        main_layout.addWidget(self.stack, 1)

        # Status bar
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status_msg = QLabel("  ✅  Smart Billing Manager  |  Ready")
        self.status.addWidget(self.status_msg)

        biz_name_lbl = QLabel()
        settings = self.db.get_settings()
        if settings.get("trade_name"):
            biz_name_lbl.setText(f"🏢  {settings['trade_name']}  ")
        self.status.addPermanentWidget(biz_name_lbl)
        self._biz_name_lbl = biz_name_lbl

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(10, 0, 10, 20)
        layout.setSpacing(4)

        # Logo / Branding
        logo_frame = QFrame()
        logo_frame.setFixedHeight(80)
        logo_layout = QVBoxLayout(logo_frame)
        logo_layout.setContentsMargins(10, 10, 10, 10)
        logo_layout.setSpacing(2)

        app_title = QLabel("💼 Smart Billing")
        app_title.setObjectName("appTitle")
        app_title.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        app_sub = QLabel("Manager v1.0")
        app_sub.setObjectName("appSubtitle")
        app_sub.setAlignment(Qt.AlignLeft)

        logo_layout.addWidget(app_title)
        logo_layout.addWidget(app_sub)
        layout.addWidget(logo_frame)

        # Divider
        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setStyleSheet("background-color: rgba(255,255,255,0.2); max-height: 1px;")
        layout.addWidget(div)
        layout.addSpacing(8)

        # Nav buttons
        self.btn_dashboard = SidebarButton("📊", "Dashboard")
        self.btn_new_inv   = SidebarButton("🆕", "New Invoice")
        self.btn_invoices  = SidebarButton("📋", "All Invoices")

        self._nav_buttons = [self.btn_dashboard, self.btn_new_inv, self.btn_invoices]
        for btn in self._nav_buttons:
            layout.addWidget(btn)

        layout.addStretch()

        # Bottom divider
        div2 = QFrame()
        div2.setFrameShape(QFrame.HLine)
        div2.setStyleSheet("background-color: rgba(255,255,255,0.2); max-height: 1px;")
        layout.addWidget(div2)
        layout.addSpacing(6)

        # Settings button
        self.btn_settings = QPushButton("⚙  Settings")
        self.btn_settings.setObjectName("sideBtn")
        self.btn_settings.setMinimumHeight(44)
        self.btn_settings.setFont(QFont("Segoe UI", 12))
        self.btn_settings.setCursor(Qt.PointingHandCursor)
        layout.addWidget(self.btn_settings)

        return sidebar

    # ── Signal Connections ────────────────────────────────────────────────────

    def _connect_signals(self):
        self.btn_dashboard.clicked.connect(lambda: self._nav_to(0))
        self.btn_new_inv.clicked.connect(lambda: self._new_invoice())
        self.btn_invoices.clicked.connect(lambda: self._nav_to(2))
        self.btn_settings.clicked.connect(self._open_settings)

        # Cross-widget signals
        self.invoice_form.invoice_saved.connect(self._on_invoice_saved)
        self.invoice_list.open_invoice_requested.connect(self._open_invoice_in_form)
        self.dashboard_widget.new_invoice_requested.connect(self._new_invoice)
        self.dashboard_widget.open_invoice_requested.connect(self._open_invoice_in_form)

    # ── Navigation ────────────────────────────────────────────────────────────

    def _nav_to(self, index: int):
        """Switch to a stacked page."""
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self._nav_buttons):
            btn.setChecked(i == index)

        # Refresh data when switching to list or dashboard
        if index == 0:
            self.dashboard_widget.refresh()
        elif index == 2:
            self.invoice_list.refresh()

    def _new_invoice(self):
        """Switch to invoice form and prepare new invoice."""
        self._nav_to(1)
        self.invoice_form.new_invoice()

    def _open_invoice_in_form(self, invoice_data: dict):
        """Load an invoice into the form for viewing/editing."""
        self._nav_to(1)
        self.invoice_form.load_invoice(invoice_data)

    def _on_invoice_saved(self, data: dict):
        """Called after an invoice is saved."""
        self.invoice_list.refresh()
        self.dashboard_widget.refresh()
        self.status_msg.setText(
            f"  ✅  Invoice {data.get('invoice_number', '')} saved successfully!"
        )
        QTimer.singleShot(4000, lambda: self.status_msg.setText(
            "  ✅  Smart Billing Manager  |  Ready"))

    def _open_settings(self):
        dlg = SettingsDialog(self.db, self)
        if dlg.exec_():
            # Update status bar business name
            s = self.db.get_settings()
            if s.get("trade_name"):
                self._biz_name_lbl.setText(f"🏢  {s['trade_name']}  ")


def run_app():
    """Entry point — create and show the main window."""
    app = QApplication(sys.argv)
    app.setApplicationName("Smart Billing Manager")
    app.setOrganizationName("SmartBilling")
    app.setStyle("Fusion")

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
