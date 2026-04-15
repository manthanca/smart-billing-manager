"""
PDF Generator - Professional invoice PDF using ReportLab
"""

import os
import sys
from datetime import datetime
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, HRFlowable, Image as RLImage, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def _get_pdf_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent / "invoices_pdf"
    return Path(__file__).resolve().parent.parent / "invoices_pdf"



# ── Color Palette ─────────────────────────────────────────────────────────────
PRIMARY      = colors.HexColor("#1A3C6E")   # Deep Navy Blue
ACCENT       = colors.HexColor("#C0392B")   # Professional Red
ACCENT_LIGHT = colors.HexColor("#E74C3C")
LIGHT_BLUE   = colors.HexColor("#EBF0F8")
LIGHT_GREY   = colors.HexColor("#F5F6FA")
MID_GREY     = colors.HexColor("#BDC3C7")
DARK_GREY    = colors.HexColor("#555555")
WHITE        = colors.white
BLACK        = colors.black


class PDFGenerator:
    """Generates professional invoice PDFs using ReportLab."""

    PDF_DIR = _get_pdf_dir()

    def __init__(self):
        self.PDF_DIR.mkdir(parents=True, exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._build_styles()

    def _build_styles(self):
        """Define custom paragraph styles."""
        self.style_title = ParagraphStyle(
            "InvTitle",
            fontSize=22, textColor=PRIMARY, alignment=TA_CENTER,
            fontName="Helvetica-Bold", spaceAfter=2
        )
        self.style_subtitle = ParagraphStyle(
            "InvSubtitle",
            fontSize=9, textColor=WHITE, alignment=TA_CENTER,
            fontName="Helvetica"
        )
        self.style_heading = ParagraphStyle(
            "InvHeading",
            fontSize=11, textColor=PRIMARY, fontName="Helvetica-Bold",
            spaceAfter=2
        )
        self.style_normal = ParagraphStyle(
            "InvNormal",
            fontSize=9, textColor=DARK_GREY, fontName="Helvetica",
            leading=13
        )
        self.style_small = ParagraphStyle(
            "InvSmall",
            fontSize=8, textColor=DARK_GREY, fontName="Helvetica",
            leading=11
        )
        self.style_center = ParagraphStyle(
            "InvCenter",
            fontSize=9, textColor=DARK_GREY, fontName="Helvetica",
            alignment=TA_CENTER
        )
        self.style_right = ParagraphStyle(
            "InvRight",
            fontSize=9, textColor=DARK_GREY, fontName="Helvetica",
            alignment=TA_RIGHT
        )
        self.style_bold = ParagraphStyle(
            "InvBold",
            fontSize=9, textColor=BLACK, fontName="Helvetica-Bold"
        )
        self.style_footer = ParagraphStyle(
            "InvFooter",
            fontSize=7.5, textColor=DARK_GREY, fontName="Helvetica",
            alignment=TA_CENTER, leading=11
        )

    def generate(self, invoice_data: dict, seller_settings: dict) -> str:
        """Generate a PDF invoice and return the file path."""
        inv_no = invoice_data.get("invoice_number", "INV-0000")
        filename = f"Invoice_{inv_no.replace('/', '-')}.pdf"
        filepath = self.PDF_DIR / filename

        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=A4,
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm,
        )

        story = []
        story += self._build_header(seller_settings)
        story.append(Spacer(1, 4 * mm))
        story += self._build_invoice_info(invoice_data)
        story.append(Spacer(1, 4 * mm))
        story += self._build_customer_block(invoice_data)
        story.append(Spacer(1, 5 * mm))
        story += self._build_items_table(invoice_data)
        story.append(Spacer(1, 4 * mm))
        story += self._build_totals(invoice_data)
        story.append(Spacer(1, 6 * mm))
        story += self._build_footer(seller_settings)

        doc.build(story)
        return str(filepath)

    # ── Header ────────────────────────────────────────────────────────────────

    def _build_header(self, s: dict) -> list:
        """Company / seller header block."""
        flowables = []
        page_w = A4[0] - 30 * mm  # usable width

        # Top colored banner
        logo_path = s.get("logo_path", "").strip()
        has_logo = logo_path and os.path.isfile(logo_path)

        # Build text portion
        trade_name = s.get("trade_name", "Your Business Name")
        tagline    = s.get("tagline", "")
        address    = s.get("address", "")
        city_state = ", ".join(filter(None, [s.get("city", ""), s.get("state", "")]))
        pin        = s.get("pin", "")
        phone      = s.get("phone", "")
        email      = s.get("email", "")
        gstin      = s.get("gstin", "")
        pan        = s.get("pan", "")

        addr_parts = [address]
        if city_state:
            addr_parts.append(city_state)
        if pin:
            addr_parts.append(f"PIN: {pin}")
        full_addr = ", ".join(filter(None, addr_parts))

        contact_parts = []
        if phone:
            contact_parts.append(f"📞 {phone}")
        if email:
            contact_parts.append(f"✉ {email}")

        gst_pan = " | ".join(filter(None, [
            f"GSTIN: {gstin}" if gstin else "",
            f"PAN: {pan}" if pan else ""
        ]))

        # Header table: [logo | company details]
        if has_logo:
            try:
                logo_img = RLImage(logo_path, width=30 * mm, height=20 * mm,
                                   kind="proportional")
                left_cell = logo_img
            except Exception:
                left_cell = Paragraph("", self.style_normal)
        else:
            left_cell = Paragraph("", self.style_normal)

        name_para = Paragraph(
            f'<font size="18"><b><font color="#1A3C6E">{trade_name}</font></b></font>',
            self.style_normal
        )
        tag_para = Paragraph(
            f'<font size="9" color="#C0392B"><i>{tagline}</i></font>',
            self.style_normal
        ) if tagline else Spacer(1, 2)

        addr_para = Paragraph(
            f'<font size="8" color="#555555">{full_addr}</font>',
            self.style_normal
        )
        contact_para = Paragraph(
            f'<font size="8" color="#555555">{" | ".join(contact_parts)}</font>',
            self.style_normal
        ) if contact_parts else Spacer(1, 2)
        gst_para = Paragraph(
            f'<font size="8" color="#555555">{gst_pan}</font>',
            self.style_normal
        ) if gst_pan else Spacer(1, 2)

        right_content = [name_para, tag_para, addr_para, contact_para, gst_para]

        header_data = [[left_cell, right_content]]
        col_widths = [35 * mm, page_w - 35 * mm] if has_logo else [0, page_w]

        header_tbl = Table(header_data, colWidths=col_widths)
        header_tbl.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        flowables.append(header_tbl)

        # Divider line
        flowables.append(HRFlowable(width="100%", thickness=2,
                                    color=PRIMARY, spaceAfter=2))
        flowables.append(HRFlowable(width="100%", thickness=1,
                                    color=ACCENT, spaceAfter=0))
        return flowables

    # ── Invoice Info ──────────────────────────────────────────────────────────

    def _build_invoice_info(self, inv: dict) -> list:
        """Invoice number, date, due date row."""
        page_w = A4[0] - 30 * mm
        inv_no   = inv.get("invoice_number", "")
        inv_date = inv.get("invoice_date", "")
        due_date = inv.get("due_date", "")

        # Large "TAX INVOICE" label
        label = Table(
            [[Paragraph('<font size="14"><b>TAX INVOICE</b></font>',
                        ParagraphStyle("L", textColor=WHITE, fontName="Helvetica-Bold",
                                       fontSize=14, alignment=TA_CENTER))]],
            colWidths=[page_w]
        )
        label.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), PRIMARY),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("ROUNDEDCORNERS", [4]),
        ]))

        info_data = [
            [
                Paragraph(f"<b>Invoice No:</b>  {inv_no}", self.style_bold),
                Paragraph(f"<b>Date:</b>  {inv_date}", self.style_bold),
                Paragraph(f"<b>Due Date:</b>  {due_date}" if due_date else "", self.style_bold),
            ]
        ]
        info_tbl = Table(info_data, colWidths=[page_w / 3] * 3)
        info_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ]))
        return [label, Spacer(1, 3 * mm), info_tbl]

    # ── Customer Block ────────────────────────────────────────────────────────

    def _build_customer_block(self, inv: dict) -> list:
        """Bill To section."""
        page_w = A4[0] - 30 * mm
        cust = inv.get("customer", {})
        name    = cust.get("name", "")
        address = cust.get("address", "")
        mobile  = cust.get("mobile", "")
        gstin   = cust.get("gstin", "")

        lines = [Paragraph("BILL TO", ParagraphStyle(
            "BT", fontSize=8, textColor=WHITE, fontName="Helvetica-Bold"))]

        inner = [Paragraph(f"<b>{name}</b>", self.style_bold)]
        if address:
            inner.append(Paragraph(address, self.style_small))
        if mobile:
            inner.append(Paragraph(f"Mobile: {mobile}", self.style_small))
        if gstin:
            inner.append(Paragraph(f"GSTIN: {gstin}", self.style_small))

        data = [
            [Paragraph("BILL TO", ParagraphStyle(
                "BT2", fontSize=8, textColor=WHITE, fontName="Helvetica-Bold",
                alignment=TA_CENTER))],
            [inner],
        ]
        tbl = Table(data, colWidths=[page_w / 2])
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
            ("BACKGROUND", (0, 1), (-1, -1), LIGHT_GREY),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("BOX", (0, 0), (-1, -1), 0.5, MID_GREY),
        ]))
        return [tbl]

    # ── Items Table ───────────────────────────────────────────────────────────

    def _build_items_table(self, inv: dict) -> list:
        """Line items grid."""
        page_w = A4[0] - 30 * mm
        items  = inv.get("items", [])

        headers = ["#", "Item / Description", "Qty", "Rate (₹)", "GST %", "GST Amt (₹)", "Amount (₹)"]
        col_w   = [8*mm, 65*mm, 15*mm, 22*mm, 15*mm, 25*mm, 25*mm]

        make_hdr = lambda t: Paragraph(f"<b>{t}</b>", ParagraphStyle(
            "TH", fontSize=8, textColor=WHITE, fontName="Helvetica-Bold",
            alignment=TA_CENTER))

        table_data = [[make_hdr(h) for h in headers]]

        for idx, item in enumerate(items, start=1):
            name    = item.get("name", "")
            qty     = item.get("qty", 0)
            rate    = item.get("rate", 0)
            gst_pct = item.get("gst_pct", 0)
            gst_amt = item.get("gst_amount", 0)
            amount  = item.get("total", 0)

            row_style = LIGHT_GREY if idx % 2 == 0 else WHITE
            row = [
                Paragraph(str(idx), self.style_center),
                Paragraph(name, self.style_normal),
                Paragraph(str(qty), self.style_center),
                Paragraph(f"{float(rate):,.2f}", self.style_right),
                Paragraph(f"{gst_pct}%", self.style_center),
                Paragraph(f"{float(gst_amt):,.2f}", self.style_right),
                Paragraph(f"{float(amount):,.2f}", self.style_right),
            ]
            table_data.append(row)

        tbl = Table(table_data, colWidths=col_w, repeatRows=1)
        style = TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_GREY]),
            ("GRID", (0, 0), (-1, -1), 0.4, MID_GREY),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ])
        tbl.setStyle(style)
        return [tbl]

    # ── Totals ────────────────────────────────────────────────────────────────

    def _build_totals(self, inv: dict) -> list:
        """Summary totals block aligned to the right."""
        page_w = A4[0] - 30 * mm
        totals = inv.get("totals", {})
        subtotal   = totals.get("subtotal", 0)
        total_gst  = totals.get("total_gst", 0)
        round_off  = totals.get("round_off", 0)
        grand_total= totals.get("grand_total", 0)

        def row(label, value, bold=False, bg=None):
            ls = self.style_right if not bold else ParagraphStyle(
                "TB", fontSize=10, textColor=WHITE if bg else BLACK,
                fontName="Helvetica-Bold", alignment=TA_RIGHT)
            vs = ls
            return [Paragraph(f"<b>{label}</b>" if bold else label, ls),
                    Paragraph(f"₹ {float(value):,.2f}", vs)]

        data = [
            row("Subtotal:", subtotal),
            row("Total GST:", total_gst),
        ]
        if round(round_off, 2) != 0:
            data.append(row(f"Round Off:", round_off))
        data.append(row("GRAND TOTAL", grand_total, bold=True))

        col_w = [50 * mm, 35 * mm]
        tbl = Table(data, colWidths=col_w)
        n = len(data)
        tbl.setStyle(TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("LINEABOVE", (0, n - 1), (-1, n - 1), 1.5, PRIMARY),
            ("BACKGROUND", (0, n - 1), (-1, n - 1), PRIMARY),
            ("TEXTCOLOR", (0, n - 1), (-1, n - 1), WHITE),
            ("FONTNAME", (0, n - 1), (-1, n - 1), "Helvetica-Bold"),
            ("FONTSIZE", (0, n - 1), (-1, n - 1), 11),
            ("BOX", (0, 0), (-1, -1), 0.5, MID_GREY),
        ]))

        # Right-align the block
        wrap = Table([[Spacer(page_w - 85 * mm, 1), tbl]],
                     colWidths=[page_w - 85 * mm, 85 * mm])
        wrap.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ]))
        return [wrap]

    # ── Footer ────────────────────────────────────────────────────────────────

    def _build_footer(self, s: dict) -> list:
        """Bank details, declaration, and signature."""
        flowables = []
        page_w = A4[0] - 30 * mm

        bank_name   = s.get("bank_name", "")
        account_no  = s.get("account_no", "")
        ifsc        = s.get("ifsc", "")
        branch      = s.get("branch", "")
        declaration = s.get("declaration",
            "We declare that this invoice shows the actual price of the goods "
            "described and that all particulars are true and correct.")

        flowables.append(HRFlowable(width="100%", thickness=1,
                                    color=MID_GREY, spaceAfter=4))

        # Bank | Declaration | Signature — three columns
        bank_lines = ["<b>Bank Details:</b>"]
        if bank_name:
            bank_lines.append(f"Bank: {bank_name}")
        if account_no:
            bank_lines.append(f"A/C No: {account_no}")
        if ifsc:
            bank_lines.append(f"IFSC: {ifsc}")
        if branch:
            bank_lines.append(f"Branch: {branch}")

        bank_para = Paragraph("<br/>".join(bank_lines),
                              self.style_small) if len(bank_lines) > 1 else Spacer(1, 1)

        decl_para = Paragraph(
            f"<b>Declaration:</b><br/>{declaration}", self.style_small)

        trade_name = s.get("trade_name", "")
        sig_para = Paragraph(
            f"<br/><br/>________________________<br/><b>Authorised Signatory</b><br/>"
            f"<i>{trade_name}</i>", self.style_small)

        footer_data = [[bank_para, decl_para, sig_para]]
        footer_tbl = Table(footer_data, colWidths=[page_w / 3] * 3)
        footer_tbl.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT_GREY),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("BOX", (0, 0), (-1, -1), 0.5, MID_GREY),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, MID_GREY),
        ]))

        flowables.append(footer_tbl)
        flowables.append(Spacer(1, 3 * mm))
        flowables.append(Paragraph(
            "This is a computer-generated invoice. No signature required unless stated.",
            self.style_footer))
        return flowables
