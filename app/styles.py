"""
Styles - Color palette and reusable QSS stylesheet for Smart Billing Manager
"""

# ── Color Constants ────────────────────────────────────────────────────────────
PRIMARY      = "#1A3C6E"   # Deep Navy Blue
PRIMARY_DARK = "#122B50"
PRIMARY_LIGHT= "#2A5298"
ACCENT       = "#C0392B"   # Professional Red
ACCENT_LIGHT = "#E74C3C"
BG           = "#F0F4F8"   # Page background
SIDEBAR_BG   = "#1A3C6E"
WHITE        = "#FFFFFF"
LIGHT_BLUE   = "#EBF0F8"
LIGHT_GREY   = "#F5F6FA"
MID_GREY     = "#BDC3C7"
DARK_GREY    = "#555555"
TEXT_PRIMARY = "#1A1A2E"
TEXT_MUTED   = "#7F8C8D"
SUCCESS      = "#27AE60"
WARNING      = "#F39C12"
ERROR        = "#E74C3C"
BORDER       = "#D5DCE8"

APP_STYLESHEET = f"""
/* ── Global ── */
QMainWindow, QDialog {{
    background-color: {BG};
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 13px;
    color: {TEXT_PRIMARY};
}}

QWidget {{
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 13px;
    color: {TEXT_PRIMARY};
}}

/* ── Sidebar ── */
#sidebar {{
    background-color: {PRIMARY};
    border-right: 2px solid {PRIMARY_DARK};
}}

#appTitle {{
    color: white;
    font-size: 16px;
    font-weight: bold;
    padding: 0 10px;
}}

#appSubtitle {{
    color: rgba(255,255,255,0.6);
    font-size: 10px;
    padding: 0 10px;
}}

/* ── Sidebar Buttons ── */
QPushButton#sideBtn {{
    background-color: transparent;
    color: rgba(255,255,255,0.85);
    text-align: left;
    padding: 10px 16px;
    border: none;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 500;
}}
QPushButton#sideBtn:hover {{
    background-color: rgba(255,255,255,0.15);
    color: white;
}}
QPushButton#sideBtn:checked {{
    background-color: {ACCENT};
    color: white;
    font-weight: bold;
}}

/* ── Cards / Panels ── */
QFrame#card {{
    background-color: {WHITE};
    border-radius: 10px;
    border: 1px solid {BORDER};
}}

/* ── Section Labels ── */
QLabel#sectionHeader {{
    font-size: 18px;
    font-weight: bold;
    color: {PRIMARY};
    padding: 4px 0;
}}

QLabel#fieldLabel {{
    font-size: 12px;
    color: {DARK_GREY};
    font-weight: 500;
}}

/* ── Input Fields ── */
QLineEdit, QTextEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {{
    background-color: {WHITE};
    border: 1.5px solid {BORDER};
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 13px;
    color: {TEXT_PRIMARY};
    selection-background-color: {PRIMARY_LIGHT};
}}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus,
QDateEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 1.5px solid {PRIMARY_LIGHT};
    background-color: {WHITE};
}}
QLineEdit:read-only {{
    background-color: {LIGHT_GREY};
    color: {DARK_GREY};
}}

/* ── Primary Buttons ── */
QPushButton#btnPrimary {{
    background-color: {PRIMARY};
    color: white;
    border: none;
    border-radius: 7px;
    padding: 9px 20px;
    font-size: 13px;
    font-weight: bold;
}}
QPushButton#btnPrimary:hover {{
    background-color: {PRIMARY_LIGHT};
}}
QPushButton#btnPrimary:pressed {{
    background-color: {PRIMARY_DARK};
}}

/* ── Danger Buttons ── */
QPushButton#btnDanger {{
    background-color: {ACCENT};
    color: white;
    border: none;
    border-radius: 7px;
    padding: 9px 20px;
    font-size: 13px;
    font-weight: bold;
}}
QPushButton#btnDanger:hover {{
    background-color: {ACCENT_LIGHT};
}}

/* ── Success Buttons ── */
QPushButton#btnSuccess {{
    background-color: {SUCCESS};
    color: white;
    border: none;
    border-radius: 7px;
    padding: 9px 20px;
    font-size: 13px;
    font-weight: bold;
}}
QPushButton#btnSuccess:hover {{
    background-color: #2ECC71;
}}

/* ── Outline Buttons ── */
QPushButton#btnOutline {{
    background-color: transparent;
    color: {PRIMARY};
    border: 2px solid {PRIMARY};
    border-radius: 7px;
    padding: 7px 18px;
    font-size: 13px;
    font-weight: bold;
}}
QPushButton#btnOutline:hover {{
    background-color: {LIGHT_BLUE};
}}

/* ── Table / Grid ── */
QTableWidget {{
    background-color: {WHITE};
    gridline-color: {BORDER};
    border: 1px solid {BORDER};
    border-radius: 6px;
    alternate-background-color: {LIGHT_GREY};
    selection-background-color: {LIGHT_BLUE};
    selection-color: {TEXT_PRIMARY};
}}
QTableWidget::item {{
    padding: 4px 8px;
}}
QHeaderView::section {{
    background-color: {PRIMARY};
    color: white;
    padding: 7px 8px;
    font-weight: bold;
    font-size: 12px;
    border: none;
    border-right: 1px solid rgba(255,255,255,0.2);
}}
QHeaderView::section:last {{
    border-right: none;
}}

/* ── Scroll Bars ── */
QScrollBar:vertical {{
    background: {LIGHT_GREY};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {MID_GREY};
    border-radius: 4px;
    min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

/* ── Tab Widget ── */
QTabWidget::pane {{
    border: 1px solid {BORDER};
    border-radius: 6px;
    background: {WHITE};
}}
QTabBar::tab {{
    background: {LIGHT_GREY};
    color: {DARK_GREY};
    padding: 8px 20px;
    border: 1px solid {BORDER};
    border-bottom: none;
    border-radius: 6px 6px 0 0;
    font-weight: 500;
    margin-right: 2px;
}}
QTabBar::tab:selected {{
    background: {PRIMARY};
    color: white;
    font-weight: bold;
}}
QTabBar::tab:hover {{
    background: {LIGHT_BLUE};
    color: {PRIMARY};
}}

/* ── Group Box ── */
QGroupBox {{
    font-weight: bold;
    font-size: 13px;
    color: {PRIMARY};
    border: 1.5px solid {BORDER};
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 8px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    padding: 0 8px;
    background-color: {BG};
}}

/* ── Status Bar ── */
QStatusBar {{
    background-color: {PRIMARY};
    color: white;
    font-size: 12px;
    padding: 3px 10px;
}}

/* ── Message Box ── */
QMessageBox {{
    background-color: {WHITE};
}}

/* ── Tool Tips ── */
QToolTip {{
    background-color: {PRIMARY};
    color: white;
    border: none;
    padding: 5px;
    border-radius: 4px;
    font-size: 12px;
}}

/* ── Search bar ── */
QLineEdit#searchBar {{
    border: 1.5px solid {PRIMARY_LIGHT};
    border-radius: 20px;
    padding: 7px 14px;
    font-size: 13px;
    background-color: {WHITE};
}}

/* ── Stat card labels ── */
QLabel#statValue {{
    font-size: 26px;
    font-weight: bold;
    color: {PRIMARY};
}}
QLabel#statLabel {{
    font-size: 11px;
    color: {TEXT_MUTED};
}}
"""
