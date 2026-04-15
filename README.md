# Smart Billing Manager

A professional, offline-capable desktop billing / invoice management application built with **Python**, **PyQt5**, and **ReportLab**.

---

## 🚀 How to Run

### Option 1 — Double-click launcher
```
Start Smart Billing Manager.bat
```

### Option 2 — From terminal
```bash
python smart_billing_manager.py
```

> **First run** automatically installs `PyQt5` and `reportlab` if missing.

---

## 📁 Project Structure

```
antigravity/
├── smart_billing_manager.py     ← Entry point (run this)
├── Start Smart Billing Manager.bat
├── README.md
├── app/
│   ├── __init__.py
│   ├── main_window.py           ← Main window & navigation
│   ├── dashboard.py             ← Dashboard / stats page
│   ├── invoice_form.py          ← Create & edit invoices
│   ├── invoice_list.py          ← Browse, search, delete invoices
│   ├── settings_dialog.py       ← Business/seller settings
│   ├── database.py              ← JSON database manager
│   ├── pdf_generator.py         ← ReportLab PDF engine
│   └── styles.py                ← QSS stylesheet & color tokens
├── database/
│   ├── invoices.json            ← Auto-created invoice database
│   └── settings.json            ← Auto-created seller settings
└── invoices_pdf/                ← Generated PDF invoices
```

---

## ✅ Features

| Feature | Status |
|---|---|
| Auto invoice numbering (INV-YYYY-XXXX) | ✅ |
| Customer details (name, address, mobile, GSTIN) | ✅ |
| Multi-item line table with add/delete | ✅ |
| Auto-calculate: GST per row, subtotal, total GST, grand total, round-off | ✅ |
| Save invoice to JSON database | ✅ |
| Search invoices by No/Name/Mobile | ✅ |
| Open & edit saved invoices | ✅ |
| Delete invoices | ✅ |
| Export PDF (professional layout) | ✅ |
| Print via PDF viewer | ✅ |
| Business/seller details in header | ✅ |
| Logo on invoice | ✅ |
| Bank details & declaration in footer | ✅ |
| Dashboard with revenue stats | ✅ |
| 100% offline | ✅ |
| Works as .exe (PyInstaller compatible) | ✅ |

---

## 🎨 Theme

- **Primary**: Deep Navy Blue `#1A3C6E`
- **Accent**: Professional Red `#C0392B`
- **Background**: Soft Blue-Grey `#F0F4F8`
- Font: Segoe UI (Windows system font)

---

## 📦 Build as .exe

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "SmartBillingManager" smart_billing_manager.py
```

The `.exe` will be in the `dist/` folder.

---

## 🛠 Dependencies

- `PyQt5` — GUI framework
- `reportlab` — PDF generation

Both are auto-installed on first run.
