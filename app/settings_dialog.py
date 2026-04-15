"""
Settings Dialog - Seller/Business details configuration
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QTextEdit, QPushButton, QFileDialog,
    QGroupBox, QScrollArea, QWidget, QFrame, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QIcon

from app.styles import PRIMARY, ACCENT, WHITE, LIGHT_GREY, BORDER


class SettingsDialog(QDialog):
    """Dialog for configuring seller / business details."""

    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.settings = self.db.get_settings()
        self.setWindowTitle("Business / Seller Settings")
        self.setMinimumSize(700, 600)
        self.setModal(True)
        self._build_ui()
        self._load_settings()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Header
        header = QFrame()
        header.setFixedHeight(60)
        header.setStyleSheet(f"background-color: {PRIMARY}; border-radius: 0px;")
        h_layout = QHBoxLayout(header)
        title = QLabel("⚙  Business / Seller Settings")
        title.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        h_layout.addWidget(title)
        main_layout.addWidget(header)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 20, 24, 20)
        content_layout.setSpacing(16)

        # ── Business Identity ──
        biz_group = QGroupBox("Business Identity")
        biz_grid = QGridLayout(biz_group)
        biz_grid.setSpacing(10)

        self.trade_name   = self._add_field(biz_grid, "Trade Name *", 0, 0, placeholder="Your Business Name")
        self.tagline      = self._add_field(biz_grid, "Tagline / Slogan", 1, 0, placeholder="e.g. Quality You Can Trust")
        self.address      = self._add_field(biz_grid, "Address", 2, 0, placeholder="Street / Building")
        self.city         = self._add_field(biz_grid, "City", 3, 0)
        self.state        = self._add_field(biz_grid, "State", 3, 2)
        self.pin          = self._add_field(biz_grid, "PIN Code", 4, 0)
        self.phone        = self._add_field(biz_grid, "Phone / Mobile", 4, 2)
        self.email        = self._add_field(biz_grid, "Email", 5, 0, span=3)
        self.gstin        = self._add_field(biz_grid, "GSTIN", 6, 0, placeholder="22AAAAA0000A1Z5")
        self.pan          = self._add_field(biz_grid, "PAN", 6, 2)
        content_layout.addWidget(biz_group)

        # ── Logo ──
        logo_group = QGroupBox("Business Logo")
        logo_layout = QHBoxLayout(logo_group)
        self.logo_path_edit = QLineEdit()
        self.logo_path_edit.setPlaceholderText("Path to logo image (PNG/JPG)...")
        self.logo_path_edit.setReadOnly(True)

        self.logo_preview = QLabel()
        self.logo_preview.setFixedSize(80, 60)
        self.logo_preview.setAlignment(Qt.AlignCenter)
        self.logo_preview.setStyleSheet(
            f"border: 1px dashed {BORDER}; border-radius: 6px; "
            f"background: {LIGHT_GREY}; color: gray; font-size: 10px;"
        )
        self.logo_preview.setText("No Logo")

        browse_btn = QPushButton("Browse…")
        browse_btn.setObjectName("btnOutline")
        browse_btn.clicked.connect(self._browse_logo)

        clear_btn = QPushButton("Clear")
        clear_btn.setObjectName("btnDanger")
        clear_btn.clicked.connect(self._clear_logo)

        logo_layout.addWidget(self.logo_preview)
        logo_layout.addWidget(self.logo_path_edit)
        logo_layout.addWidget(browse_btn)
        logo_layout.addWidget(clear_btn)
        content_layout.addWidget(logo_group)

        # ── Bank Details ──
        bank_group = QGroupBox("Bank Details (shown on invoice footer)")
        bank_grid = QGridLayout(bank_group)
        bank_grid.setSpacing(10)
        self.bank_name  = self._add_field(bank_grid, "Bank Name", 0, 0)
        self.account_no = self._add_field(bank_grid, "Account Number", 0, 2)
        self.ifsc       = self._add_field(bank_grid, "IFSC Code", 1, 0)
        self.branch     = self._add_field(bank_grid, "Branch", 1, 2)
        content_layout.addWidget(bank_group)

        # ── Declaration ──
        decl_group = QGroupBox("Invoice Declaration (shown on footer)")
        decl_layout = QVBoxLayout(decl_group)
        self.declaration = QTextEdit()
        self.declaration.setPlaceholderText(
            "We declare that this invoice shows the actual price of the goods "
            "described and that all particulars are true and correct.")
        self.declaration.setMaximumHeight(70)
        decl_layout.addWidget(self.declaration)
        content_layout.addWidget(decl_group)

        content_layout.addStretch()
        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        # Footer buttons
        btn_frame = QFrame()
        btn_frame.setStyleSheet(f"background: {WHITE}; border-top: 1px solid {BORDER};")
        btn_layout = QHBoxLayout(btn_frame)
        btn_layout.setContentsMargins(20, 10, 20, 10)
        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("btnOutline")
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("💾  Save Settings")
        save_btn.setObjectName("btnPrimary")
        save_btn.clicked.connect(self._save)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        main_layout.addWidget(btn_frame)

    def _add_field(self, grid, label, row, col, placeholder="", span=1):
        grid.addWidget(QLabel(label), row, col)
        field = QLineEdit()
        field.setPlaceholderText(placeholder)
        grid.addWidget(field, row, col + 1, 1, span)
        return field

    def _browse_logo(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Logo", "", "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        if path:
            self.logo_path_edit.setText(path)
            self._update_logo_preview(path)

    def _clear_logo(self):
        self.logo_path_edit.clear()
        self.logo_preview.setText("No Logo")
        self.logo_preview.setPixmap(QPixmap())

    def _update_logo_preview(self, path):
        pix = QPixmap(path)
        if not pix.isNull():
            self.logo_preview.setPixmap(
                pix.scaled(80, 60, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
        else:
            self.logo_preview.setText("No Logo")

    def _load_settings(self):
        s = self.settings
        self.trade_name.setText(s.get("trade_name", ""))
        self.tagline.setText(s.get("tagline", ""))
        self.address.setText(s.get("address", ""))
        self.city.setText(s.get("city", ""))
        self.state.setText(s.get("state", ""))
        self.pin.setText(s.get("pin", ""))
        self.phone.setText(s.get("phone", ""))
        self.email.setText(s.get("email", ""))
        self.gstin.setText(s.get("gstin", ""))
        self.pan.setText(s.get("pan", ""))
        self.bank_name.setText(s.get("bank_name", ""))
        self.account_no.setText(s.get("account_no", ""))
        self.ifsc.setText(s.get("ifsc", ""))
        self.branch.setText(s.get("branch", ""))
        self.declaration.setPlainText(s.get("declaration", ""))
        logo = s.get("logo_path", "")
        if logo:
            self.logo_path_edit.setText(logo)
            self._update_logo_preview(logo)

    def _save(self):
        trade = self.trade_name.text().strip()
        if not trade:
            QMessageBox.warning(self, "Validation", "Trade Name is required.")
            return

        settings = {
            "trade_name": trade,
            "tagline":    self.tagline.text().strip(),
            "address":    self.address.text().strip(),
            "city":       self.city.text().strip(),
            "state":      self.state.text().strip(),
            "pin":        self.pin.text().strip(),
            "phone":      self.phone.text().strip(),
            "email":      self.email.text().strip(),
            "gstin":      self.gstin.text().strip(),
            "pan":        self.pan.text().strip(),
            "logo_path":  self.logo_path_edit.text().strip(),
            "bank_name":  self.bank_name.text().strip(),
            "account_no": self.account_no.text().strip(),
            "ifsc":       self.ifsc.text().strip(),
            "branch":     self.branch.text().strip(),
            "declaration":self.declaration.toPlainText().strip(),
        }
        if self.db.save_settings(settings):
            QMessageBox.information(self, "Saved", "Settings saved successfully!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to save settings.")
