from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from quotations.models import Quotation, QuotationActivity, QuotationItem


BLACK = colors.HexColor("#111111")
BLUE = colors.HexColor("#0ea5df")
RED = colors.HexColor("#d71920")
MUTED = colors.HexColor("#4b5563")
LINE = colors.HexColor("#222222")
SUMMARY_BG = colors.HexColor("#c9c49a")
LIGHT_BG = colors.HexColor("#f4f6f8")


def money(value, currency="TZS"):
    value = value or 0
    formatted = f"{value:,.0f}"
    return f"{formatted}/=" if currency.upper() == "TZS" else f"{currency} {formatted}"


def quantity_text(value):
    """Render 4.00 as 4 while preserving genuine fractional values."""
    value = value or 0
    if value == value.to_integral_value():
        return f"{value:,.0f}"
    return format(value.normalize(), "f")


def _paragraph(text, style, allow_markup=False):
    safe_text = str(text or "")
    if not allow_markup:
        safe_text = (
            safe_text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
    safe_text = safe_text.replace("\n", "<br/>")
    return Paragraph(safe_text, style)


def _logo_flowable(quotation):
    logo_path = quotation.logo_path
    if not logo_path:
        return Spacer(1, 1)

    try:
        path = Path(logo_path)
        if not path.exists():
            return Spacer(1, 1)

        image = Image(str(path))
        image._restrictSize(27 * mm, 24 * mm)
        return image
    except Exception:
        return Spacer(1, 1)


def _page_footer(canvas, doc, quotation):
    canvas.saveState()
    width, _ = A4
    canvas.setStrokeColor(colors.HexColor("#d1d5db"))
    canvas.setLineWidth(0.4)
    canvas.line(18 * mm, 12 * mm, width - 18 * mm, 12 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7)
    canvas.drawString(18 * mm, 8 * mm, quotation.number)
    canvas.drawRightString(
        width - 18 * mm,
        8 * mm,
        f"Page {doc.page}",
    )
    canvas.restoreState()


def build_quotation_pdf(quotation, actor=None):
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=12 * mm,
        bottomMargin=17 * mm,
        title=f"{quotation.number} - {quotation.customer_display_name}",
        author=quotation.company_name or "WorldLink Security Systems",
    )

    styles = getSampleStyleSheet()

    company_style = ParagraphStyle(
        "CompanyName",
        parent=styles["Normal"],
        fontName="Times-Bold",
        fontSize=19.5,
        leading=21,
        alignment=TA_CENTER,
        textColor=BLACK,
        spaceAfter=2,
    )
    tagline_style = ParagraphStyle(
        "Tagline",
        parent=styles["Normal"],
        fontName="Times-BoldItalic",
        fontSize=9,
        leading=11,
        alignment=TA_CENTER,
        textColor=RED,
    )
    document_title_style = ParagraphStyle(
        "DocumentTitle",
        parent=styles["Normal"],
        fontName="Times-Bold",
        fontSize=15,
        leading=17,
        alignment=TA_CENTER,
        textColor=BLACK,
        spaceBefore=4,
        spaceAfter=8,
    )
    tin_style = ParagraphStyle(
        "Tin",
        parent=styles["Normal"],
        fontName="Times-Bold",
        fontSize=15,
        leading=17,
        alignment=TA_CENTER,
        textColor=BLACK,
        spaceAfter=7,
    )
    contact_left_style = ParagraphStyle(
        "ContactLeft",
        parent=styles["Normal"],
        fontName="Times-Bold",
        fontSize=8.3,
        leading=11,
        alignment=TA_LEFT,
        textColor=BLACK,
    )
    contact_right_style = ParagraphStyle(
        "ContactRight",
        parent=contact_left_style,
        alignment=TA_RIGHT,
    )
    customer_style = ParagraphStyle(
        "Customer",
        parent=styles["Normal"],
        fontName="Times-Bold",
        fontSize=13,
        leading=16,
        alignment=TA_CENTER,
        textColor=BLACK,
    )
    customer_blue_style = ParagraphStyle(
        "CustomerBlue",
        parent=customer_style,
        textColor=BLUE,
    )
    project_style = ParagraphStyle(
        "ProjectTitle",
        parent=styles["Normal"],
        fontName="Times-Bold",
        fontSize=16,
        leading=19,
        alignment=TA_CENTER,
        textColor=BLACK,
        spaceBefore=8,
        spaceAfter=8,
    )
    table_header_style = ParagraphStyle(
        "TableHeader",
        parent=styles["Normal"],
        fontName="Times-Bold",
        fontSize=7.6,
        leading=8.5,
        alignment=TA_CENTER,
        textColor=BLACK,
    )
    table_cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Times-Roman",
        fontSize=8.3,
        leading=10,
        alignment=TA_LEFT,
        textColor=BLACK,
        wordWrap="CJK",
    )
    table_cell_center_style = ParagraphStyle(
        "TableCellCenter",
        parent=table_cell_style,
        alignment=TA_CENTER,
    )
    table_cell_right_style = ParagraphStyle(
        "TableCellRight",
        parent=table_cell_style,
        alignment=TA_RIGHT,
    )
    summary_label_style = ParagraphStyle(
        "SummaryLabel",
        parent=styles["Normal"],
        fontName="Times-Bold",
        fontSize=8.8,
        leading=10,
        alignment=TA_LEFT,
        textColor=BLACK,
    )
    summary_note_style = ParagraphStyle(
        "SummaryNote",
        parent=styles["Normal"],
        fontName="Times-Roman",
        fontSize=8.4,
        leading=10,
        alignment=TA_LEFT,
        textColor=BLACK,
    )
    terms_heading_style = ParagraphStyle(
        "TermsHeading",
        parent=styles["Normal"],
        fontName="Times-Bold",
        fontSize=10,
        leading=12,
        alignment=TA_LEFT,
        textColor=BLACK,
        spaceAfter=6,
    )
    term_style = ParagraphStyle(
        "Term",
        parent=styles["Normal"],
        fontName="Times-Roman",
        fontSize=8.8,
        leading=11,
        alignment=TA_LEFT,
        leftIndent=8 * mm,
        firstLineIndent=-5 * mm,
        textColor=BLACK,
    )
    approval_style = ParagraphStyle(
        "Approval",
        parent=styles["Normal"],
        fontName="Times-Bold",
        fontSize=9,
        leading=12,
        alignment=TA_LEFT,
        textColor=BLACK,
    )
    tiny_style = ParagraphStyle(
        "Tiny",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7,
        leading=9,
        textColor=MUTED,
    )

    story = []

    header_center = [
        _paragraph(quotation.company_name, company_style),
        _paragraph(quotation.company_tagline, tagline_style),
        _paragraph(f"<u>{quotation.document_title}</u>", document_title_style, allow_markup=True),
    ]

    header = Table(
        [[_logo_flowable(quotation), header_center, Spacer(1, 1)]],
        colWidths=[25 * mm, 135 * mm, 25 * mm],
    )
    header.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (0, 0), (0, 0), "LEFT"),
                ("ALIGN", (1, 0), (1, 0), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.append(header)

    if quotation.company_tin:
        story.append(_paragraph(f"TIN: {quotation.company_tin}", tin_style))

    left_contact_lines = [
        quotation.company_po_box,
        quotation.company_city,
        f"NO: {quotation.number}",
    ]
    right_contact_lines = [
        f"Cell: {quotation.company_primary_phone}" if quotation.company_primary_phone else "",
        quotation.company_secondary_phone,
        quotation.company_other_phone,
        f"E-mail: {quotation.company_email}" if quotation.company_email else "",
        quotation.company_address,
        f"Date: {quotation.issue_date:%d/%m/%Y}",
    ]

    contact_table = Table(
        [
            [
                _paragraph(
                    "<br/>".join(escape(str(value)) for value in left_contact_lines if value),
                    contact_left_style,
                    allow_markup=True,
                ),
                _paragraph(
                    "<br/>".join(escape(str(value)) for value in right_contact_lines if value),
                    contact_right_style,
                    allow_markup=True,
                ),
            ]
        ],
        colWidths=[92.5 * mm, 92.5 * mm],
    )
    contact_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.extend([contact_table, Spacer(1, 4 * mm)])

    customer_name = quotation.customer_display_name.upper()
    customer_phone = quotation.customer_phone or "Not provided"
    story.append(
        _paragraph(
            f"M/S: <font color='#0ea5df'>{escape(customer_name)}</font>",
            customer_style,
            allow_markup=True,
        )
    )
    story.append(
        _paragraph(
            f"CELL: {customer_phone}",
            customer_blue_style,
        )
    )
    if quotation.customer_email:
        story.append(_paragraph(quotation.customer_email, tiny_style))

    story.extend(
        [
            Spacer(1, 6 * mm),
            _paragraph(quotation.project_title.upper(), project_style),
        ]
    )

    items = list(quotation.items.all())
    if quotation.layout_type == Quotation.LAYOUT_SERVICE:
        table_data = [
            [
                _paragraph("S/N", table_header_style),
                _paragraph("SERVICE / MODULE", table_header_style),
                _paragraph("SCOPE / DESCRIPTION", table_header_style),
                _paragraph(f"AMOUNT\n({quotation.currency})", table_header_style),
            ]
        ]
        for index, item in enumerate(items, start=1):
            table_data.append(
                [
                    _paragraph(index, table_cell_center_style),
                    _paragraph(item.title, table_cell_style),
                    _paragraph(item.description, table_cell_style),
                    _paragraph(money(item.amount, quotation.currency), table_cell_right_style),
                ]
            )
        col_widths = [13 * mm, 47 * mm, 94 * mm, 31 * mm]
    else:
        table_data = [
            [
                _paragraph("S/N", table_header_style),
                _paragraph("ITEM / SERVICE NAME", table_header_style),
                _paragraph("DESCRIPTION", table_header_style),
                _paragraph("QTY", table_header_style),
                _paragraph(f"UNIT PRICE\n({quotation.currency})", table_header_style),
                _paragraph(f"TOTAL PRICE\n({quotation.currency})", table_header_style),
            ]
        ]
        for index, item in enumerate(items, start=1):
            is_service = item.line_type == QuotationItem.LINE_SERVICE
            table_data.append(
                [
                    _paragraph(index, table_cell_center_style),
                    _paragraph(item.title, table_cell_style),
                    _paragraph(item.description, table_cell_style),
                    _paragraph("-" if is_service else quantity_text(item.quantity), table_cell_center_style),
                    _paragraph("-" if is_service else money(item.unit_price, quotation.currency), table_cell_right_style),
                    _paragraph(money(item.amount, quotation.currency), table_cell_right_style),
                ]
            )
        col_widths = [11 * mm, 48 * mm, 58 * mm, 14 * mm, 27 * mm, 27 * mm]

    item_table = Table(
        table_data,
        colWidths=col_widths,
        repeatRows=1,
        hAlign="CENTER",
    )
    item_table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.55, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BACKGROUND", (0, 0), (-1, 0), colors.white),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, 0), 4),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 4),
                ("TOPPADDING", (0, 1), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 1), (-1, -1), 7),
            ]
        )
    )
    story.append(item_table)

    payment_label = _paragraph("PAYMENT RECEIVED", summary_label_style)
    balance_label = _paragraph("PAYMENT BALANCE DUE", summary_label_style)
    balance_note = _paragraph(quotation.payment_note, summary_note_style)
    total_label = _paragraph("TOTAL", summary_label_style)

    summary_data = [
        [
            _paragraph("N.B", summary_label_style),
            payment_label,
            _paragraph(money(quotation.payment_received, quotation.currency), table_cell_right_style),
        ],
        [
            "",
            Table([[balance_label, balance_note]], colWidths=[42 * mm, 96 * mm]),
            _paragraph(money(quotation.balance_due, quotation.currency), table_cell_right_style),
        ],
        [
            "",
            total_label,
            _paragraph(money(quotation.total, quotation.currency), table_cell_right_style),
        ],
    ]
    summary_table = Table(
        summary_data,
        colWidths=[13 * mm, 141 * mm, 31 * mm],
    )
    summary_table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.55, LINE),
                ("BACKGROUND", (0, 0), (-1, -1), SUMMARY_BG),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("ALIGN", (2, 0), (2, -1), "RIGHT"),
            ]
        )
    )
    story.extend([summary_table, Spacer(1, 8 * mm)])

    terms_flow = [_paragraph("Terms & Conditions", terms_heading_style)]
    for index, term in enumerate(quotation.terms_list, start=1):
        terms_flow.append(_paragraph(f"{index}. {term}", term_style))

    story.extend(terms_flow)
    story.append(Spacer(1, 5 * mm))

    approval_text = quotation.approval_statement or (
        "I have read the terms and conditions attached and approve this quotation."
    )
    approval_table = Table(
        [
            [_paragraph(approval_text, approval_style), ""],
            [
                _paragraph("Client Name:", approval_style),
                HRFlowable(width="100%", thickness=0.7, color=BLACK),
            ],
            [
                _paragraph("Signature:", approval_style),
                HRFlowable(width="100%", thickness=0.7, color=BLACK),
            ],
        ],
        colWidths=[32 * mm, 153 * mm],
    )
    approval_table.setStyle(
        TableStyle(
            [
                ("SPAN", (0, 0), (1, 0)),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    story.append(KeepTogether(approval_table))

    document.build(
        story,
        onFirstPage=lambda canvas, doc: _page_footer(canvas, doc, quotation),
        onLaterPages=lambda canvas, doc: _page_footer(canvas, doc, quotation),
    )

    pdf_bytes = buffer.getvalue()
    buffer.close()

    if actor and getattr(quotation, "pk", None):
        QuotationActivity.objects.create(
            quotation=quotation,
            actor=actor,
            activity_type=QuotationActivity.TYPE_PDF,
            title="PDF generated",
            detail="A4 quotation PDF was generated from the staff portal.",
        )

    return pdf_bytes
